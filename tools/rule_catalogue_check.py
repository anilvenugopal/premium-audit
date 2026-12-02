"""Checks the rule catalogue. Reports:

- any record failing its schema
- any function without a record, and any record without a function
- any input path that does not exist in payload 0.4
- any parameter table or column that does not exist
- versions of one rule that overlap in dates
- rules of the same layer applying to the same facts with no override
- any cycle in depends_on
- any version that produces money without rounding
- any version without an authority, or without unit tests that exist
- any authority that cites the primer with a hash that does not match the primer extract
- any parameter table row that breaks the conventions
- any decision table without a final true row

Usage: python tools/rule_catalogue_check.py
Exit status 0 when nothing is reported.
"""
import os, sys, re, json, csv, ast, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(HERE, 'builder'), HERE, os.path.join(ROOT, 'reference')]
import rules as R, evaluate, primer, rule_record_docs, table_docs
from loader import ReferencePack

def schema_has_path(schema, path):
    """True when a path such as workers[*].pay_components[*].amount exists in a payload schema."""
    defs = schema.get('$defs', {})
    def resolve(node):
        while isinstance(node, dict):
            if '$ref' in node: node = defs[node['$ref'].split('/')[-1]]
            elif 'allOf' in node and 'properties' not in node: node = node['allOf'][0]
            else: return node
        return {}
    node = resolve(schema)
    for part in path.split('.'):
        m = re.fullmatch(r'([A-Za-z_0-9]+)(\[\*\])?', part)
        if not m: return False
        node = resolve(node)
        props = node.get('properties', {})
        if m[1] not in props: return False
        node = resolve(props[m[1]])
        if m[2]:
            if node.get('type') != 'array': return False
            node = resolve(node['items'])
    return True

def run():
    cat = R.Catalogue(); out = []
    out += [f'schema: {e}' for e in cat.errors]
    missing = sorted(set(cat.records) - set(R.REGISTRY)); extra = sorted(set(R.REGISTRY) - set(cat.records))
    out += [f'{r}: the record has no function' for r in missing] + [f'{r}: the function has no record' for r in extra]
    payload = json.load(open(os.path.join(ROOT, 'schemas', 'premium_audit.payload.v0.4.schema.json')))
    pack = ReferencePack(os.path.join(ROOT, 'reference')); sections = primer.sections()
    for rid, rec in sorted(cat.records.items()):
        fn = R.REGISTRY.get(rid)
        if fn and rec.get('function') != f'tools/builder/{fn.__module__}.py::{fn.__name__}': out.append(f"{rid}: the record names {rec.get('function')} but the function bound to it is {fn.__qualname__}")
        if open(rec['_file']).read() != rule_record_docs.render(rec): out.append(f'{rid}: the file is not in canonical form. Run python tools/rule_record_docs.py {rid}')
        spans = []
        for v in rec['versions']:
            tag = f"{rid} {v['version']}"
            for i in v['inputs']:
                if not schema_has_path(payload, i['path']): out.append(f"{tag}: input path {i['path']} is not in payload 0.4")
            for p in v['parameters']:
                if p['table'] not in pack.tables: out.append(f"{tag}: table {p['table']} does not exist"); continue
                cols = {c['name'] for c in pack.tables[p['table']]['columns']}
                for c in list(p['key']) + list(p['columns']):
                    if c not in cols: out.append(f"{tag}: column {c} is not in table {p['table']}")
            if any(o['kind'] == 'premium_step' for o in v['outputs']) or rec['kind'] == 'finding':
                if not v.get('rounding'): out.append(f'{tag}: produces money and has no rounding')
            if not v['authority']: out.append(f'{tag}: no authority')
            if not v['tests']: out.append(f'{tag}: no unit tests')
            for t in v['tests']:
                f, _, name = t.partition('::'); fp = os.path.join(ROOT, f)
                if not os.path.exists(fp): out.append(f'{tag}: test file {f} does not exist'); continue
                names = {n.name for n in ast.walk(ast.parse(open(fp).read())) if isinstance(n, ast.FunctionDef)}
                if f'test_{name}' not in names: out.append(f'{tag}: test {name} is not in {f}')
            for a in v['authority']:
                mo = re.match(r'Section (\d+(?:\.\d+)?)', a['citation'])
                if a['source'].startswith('Premium audit primer'):
                    if not mo or mo[1] not in sections: out.append(f"{tag}: the primer extract has no section for {a['citation']!r}")
                    elif a['text_hash'] != primer.section_hash(mo[1]): out.append(f"{tag}: the hash for primer section {mo[1]} does not match the extract")
            if v['operator'] == 'decision_table':
                dtp = os.path.join(R.RULES_DIR, v.get('decision_table', ''))
                if not os.path.exists(dtp): out.append(f'{tag}: decision table {v.get("decision_table")} does not exist')
            spans.append((dt.date.fromisoformat(str(v['effective_from'])), dt.date.fromisoformat(str(v['effective_to'])) if v.get('effective_to') else dt.date.max, v['effective_basis'], v['version']))
        for i, a in enumerate(spans):
            for b in spans[i + 1:]:
                if a[2] == b[2] and a[0] < b[1] and b[0] < a[1]: out.append(f'{rid}: versions {a[3]} and {b[3]} overlap in dates')
    # depends_on: unknown ids and cycles
    for rid, rec in cat.records.items():
        for d in rec.get('depends_on', []):
            if d not in cat.records: out.append(f'{rid}: depends_on names {d}, which has no record')
    try:
        for kind in R.STAGES: cat.order(kind)
    except R.RuleError as e: out.append(str(e))
    # two rules of one layer on the same facts, with the same output, and no override
    keys = {}
    for rid, rec in cat.records.items():
        for v in rec['versions']:
            k = (rec['kind'], rec['layer'], tuple(sorted(o['id'] for o in v['outputs'])), tuple(sorted(i['path'] for i in v['inputs'])))
            keys.setdefault(k, []).append(rid)
    for k, ids in keys.items():
        if len(set(ids)) > 1 and k[2] and not any(cat.records[a].get('overrides') for a in ids): out.append(f"{', '.join(sorted(set(ids)))}: apply to the same facts in one layer with no override")
    # parameter tables
    allowed = {'public_fact', 'needs_licensed_confirmation', 'design_decision'}
    for t, m in pack.tables.items():
        cols = {c['name'] for c in m['columns']}
        for need in ('state', 'effective_from', 'effective_to', 'source', 'verified'):
            if need not in cols: out.append(f'table {t}: required column {need} is missing')
        for i, r in enumerate(pack.rows[t], start=2):
            if r.get('verified') not in allowed: out.append(f"table {t} row {i}: verified {r.get('verified')!r} is not allowed")
            if not r.get('source'): out.append(f'table {t} row {i}: no source')
    out += [f'pack: {e}' for e in pack.validate()]
    rp = os.path.join(R.RULES_DIR, 'README.md')
    if not os.path.exists(rp) or open(rp).read() != rule_record_docs.render_readme(): out.append('reference/rules/README.md is out of date. Run python tools/rule_record_docs.py')
    cp = os.path.join(R.RULES_DIR, 'CUSTOM.md')
    if not os.path.exists(cp) or open(cp).read() != rule_record_docs.render_custom(): out.append('reference/rules/CUSTOM.md is out of date. Run python tools/rule_record_docs.py')
    out += [f'table docs: {e}' for e in table_docs.check()]
    # decision tables
    for f in sorted(x for x in os.listdir(os.path.join(R.RULES_DIR, 'tables')) if x.endswith('.csv')):
        rows = list(csv.DictReader(open(os.path.join(R.RULES_DIR, 'tables', f))))
        if not rows or rows[-1]['condition'].strip() != 'true': out.append(f'decision table {f}: the last row must have the condition true')
        for r in rows:
            if r['verified'] not in allowed or not r['source']: out.append(f"decision table {f} row {r['row_id']}: needs a source and a verified value")
    return cat, out

if __name__ == '__main__':
    cat, problems = run()
    print(f'{len(cat.records)} rule records, {sum(len(r["versions"]) for r in cat.records.values())} versions, {len(problems)} problems')
    for p in problems: print('  ', p)
    sys.exit(1 if problems else 0)
