"""The definitions behind the information popups, made from files that already exist.

Three sources, in this order for a field:
1. The field guide (site/knowledge.json): a definition, why it matters, what happens when it is stated and when it is not. It covers the fields the guide's authors wrote up.
2. The description in the payload schema (schemas/premium_audit.payload.v0.4.schema.json) or the result schema (schemas/premium_audit.result.v0.3.schema.json).
3. The rule records (reference/rules/*.yaml): the rules that read the field, from the inputs each record declares. This is not a definition. It says where the field is used.

A path is written without indexes: workers[].pay_components[].amount. The answer says which source each entry came from, so the page can show how much of the data is defined and how much is not."""
import os, re, json, glob
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_CACHE = {}


def norm(path): return re.sub(r'\[[^\]]*\]', '[]', path)


def _schema_descriptions(file, prefix=''):
    schema = json.load(open(os.path.join(ROOT, 'schemas', file))); defs = schema.get('$defs', {}); out = {}
    def resolve(n):
        seen = 0
        while isinstance(n, dict) and '$ref' in n and seen < 20: n = defs.get(n['$ref'].split('/')[-1], {}); seen += 1
        return n if isinstance(n, dict) else {}
    def walk(node, path, depth):
        if depth > 12: return
        node = resolve(node)
        for sub in node.get('allOf', []) + node.get('oneOf', []) + node.get('anyOf', []): walk(sub, path, depth + 1)
        for k, v in (node.get('properties') or {}).items():
            p = f'{path}.{k}' if path else k; r = resolve(v)
            d = (v.get('description') if isinstance(v, dict) else None) or r.get('description')
            if d: out.setdefault(p, d)
            walk(r, p, depth + 1)
        items = node.get('items')
        if items is not None: walk(items, path + '[]', depth + 1)
    walk(schema, prefix, 0)
    return out


def build():
    know = json.load(open(os.path.join(ROOT, 'site', 'knowledge.json')))
    fields = {}
    for f in know['fields']:
        for p in re.split(r'\s+and\s+', f['path']):
            fields.setdefault(norm(p.strip()), {'label': f['label'], 'definition': f['definition'], 'why': f.get('why'), 'stated': f.get('stated'), 'not_stated': f.get('not_stated'),
                                                'role': f.get('role'), 'needed': f.get('needed'), 'guidance': f.get('guidance') or None, 'source': 'field guide'})
    for p, d in _schema_descriptions('premium_audit.payload.v0.4.schema.json').items():
        fields.setdefault(norm(p), {'definition': d, 'source': 'payload schema'})
    result = {p: {'definition': d, 'source': 'result schema'} for p, d in _schema_descriptions('premium_audit.result.v0.3.schema.json').items()}
    rules = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'reference', 'rules', '*.yaml'))):
        rec = yaml.safe_load(open(f))
        for v in rec['versions']:
            for i in v.get('inputs', []):
                rules.setdefault(norm(i['path'].replace('[*]', '[]')), set()).add(rec['id'])
    rule_titles = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'reference', 'rules', '*.yaml'))):
        rec = yaml.safe_load(open(f)); rule_titles[rec['id']] = rec['title']
    return {'payload': fields, 'result': result, 'rules_reading': {p: sorted(r) for p, r in rules.items()}, 'rule_titles': rule_titles}


def get():
    if 'd' not in _CACHE: _CACHE['d'] = build()
    return _CACHE['d']
