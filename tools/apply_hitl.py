"""Applies an auditor's decisions to a case configuration.

Usage: python tools/apply_hitl.py cases/<folder> [--build]

An audit result lists review items for what the engine could not conclude: a record with no date, or two statements that disagree. An auditor
decides each one. The decisions go in cases/<folder>/hitl.json, in the format of schemas/hitl.decisions.v0.1.schema.json. This script

1. checks every decision against the review items in the case's current expected result,
2. writes the effect into the case's spec.json, under "hitl", which the builder reads, and
3. with --build, rebuilds the case, so the result shows the decision as an override and no longer lists the item.

The script can be run again. It replaces what it wrote before. A decision never changes a rule record or a reference table.
"""
import os, sys, json, subprocess
from jsonschema import Draft202012Validator
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

def fmt_spec(path, spec):
    raw = open(path).read()
    for ea in (True, False):
        if json.dumps(json.loads(raw), indent=1, ensure_ascii=ea) in (raw, raw.rstrip('\n')): return json.dumps(spec, indent=1, ensure_ascii=ea) + ('\n' if raw.endswith('\n') else '')
    return json.dumps(spec, indent=1, ensure_ascii=False)

def apply(folder, build=False, quiet=False):
    folder = folder.rstrip('/'); hp = os.path.join(folder, 'hitl.json'); sp = os.path.join(folder, 'spec.json'); rp = os.path.join(folder, 'expected', 'result.json')
    if not os.path.exists(hp): raise SystemExit(f'{hp} does not exist. Write the decisions there first')
    schema = json.load(open(os.path.join(ROOT, 'schemas', 'hitl.decisions.v0.1.schema.json'))); data = json.load(open(hp))
    errs = [f"{'/'.join(str(p) for p in e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(data)]
    if errs: raise SystemExit('hitl.json is not valid:\n  ' + '\n  '.join(errs))
    result = json.load(open(rp)); spec = json.load(open(sp))
    # the items an auditor can answer: those the result lists now, and those this script answered before
    items = {i['item_id']: i for i in result['outcome']['review_items']}
    answered = {d['item_id']: d for d in (spec.get('hitl') or {}).get('decisions', [])}
    plan, out = {'date_overrides': [], 'conflict_resolutions': [], 'decisions': []}, []
    labels = {l['document_id']: l['document_key'] for l in json.load(open(os.path.join(folder, 'labels', 'documents.json')))['labels']}
    for d in data['decisions']:
        iid = d['item_id']; item = items.get(iid) or (answered.get(iid) and {'text': answered[iid]['original_output']})
        if not item: out.append(f'  {iid}: no such review item. The result lists {sorted(items)}'); continue
        if d['decision'] == 'decline': out.append(f'  {iid}: the answer key has no decline. Only the demonstration records one'); continue
        rec = {'item_id': iid, 'decision': d['decision'], 'decided_by': d['decided_by'], 'decided_on': d['decided_on'], 'reason': d['reason'], 'original_output': item['text']}
        if d['decision'] == 'assign_period':
            if not iid.startswith('RV-DATE-'): out.append(f'  {iid}: assign_period answers an item about a record with no date'); continue
            key = iid[len('RV-DATE-'):]; key = labels.get(key, key)
            if d['period']['from'] > d['period']['to']: out.append(f'  {iid}: the period ends before it starts'); continue
            plan['date_overrides'].append({'document': key, **d['period']}); rec.update(rule_id='DATE-CHECK', new_output=f"The record covers {d['period']['from']} to {d['period']['to']}, as decided by {d['decided_by']}")
        elif d['decision'] == 'resolve_conflict':
            if not iid.startswith('RV-CONFLICT-'): out.append(f'  {iid}: resolve_conflict answers an item about conflicting statements'); continue
            subject, attribute = iid[len('RV-CONFLICT-'):].rsplit('-', 1)[0].rsplit('-', 1)
            plan['conflict_resolutions'].append({'subject': subject, 'attribute': attribute, 'use': d['use']}); rec.update(rule_id='DATE-CHECK', new_output=f"The {d['use']} statement holds, as decided by {d['decided_by']}")
        else: rec.update(rule_id='DATE-CHECK', new_output='Confirmed as it stands, with no change to the result')
        plan['decisions'].append(rec); out.append(f"  {iid}: {d['decision']} recorded")
    spec['hitl'] = plan; text = fmt_spec(sp, spec)
    with open(sp, 'w') as f: f.write(text)
    if not quiet: print(f"{folder}: {len(plan['decisions'])} of {len(data['decisions'])} decisions applied to spec.json"); [print(x) for x in out]
    if build: subprocess.run([sys.executable, os.path.join(HERE, 'builder', 'build.py'), folder], check=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), stdout=subprocess.DEVNULL if quiet else None)
    return plan

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    apply(sys.argv[1], '--build' in sys.argv)
