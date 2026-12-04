"""The rule records, for the explanations in the explorer: what a rule is, where it comes from, what it reads and what it writes. Read from reference/rules/*.yaml, so the page says what the engine's own catalogue says."""
import os, glob
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_C = {}


def load():
    if not _C:
        for f in sorted(glob.glob(os.path.join(ROOT, 'reference', 'rules', '*.yaml'))):
            r = yaml.safe_load(open(f)); _C[r['id']] = r
    return _C


def index():
    return [{'id': r['id'], 'title': r['title'], 'kind': r['kind'], 'line': r['line'], 'layer': r['layer'], 'status': r['status'], 'owner': r.get('owner'), 'sequence': r.get('sequence'),
             'states': (r.get('jurisdiction') or {}).get('states', 'all'), 'bureau': (r.get('jurisdiction') or {}).get('bureau'), 'carrier_option': bool(r.get('carrier_option')),
             'versions': len(r.get('versions') or []), 'tables': sorted({p['table'] for v in r.get('versions') or [] for p in v.get('parameters', [])})} for r in load().values()]


def record(rule_id):
    r = load().get(rule_id)
    if r is None: return None
    versions = []
    for v in r['versions']:
        versions.append({'version': v['version'], 'effective_from': str(v['effective_from']), 'effective_to': str(v['effective_to']) if v.get('effective_to') else None, 'basis': v['effective_basis'], 'operator': v['operator'],
                         'inputs': [{'name': i.get('name'), 'path': i['path'], 'type': i.get('type'), 'required': i.get('required'), 'when_missing': i.get('when_missing')} for i in v.get('inputs', [])],
                         'parameters': [{'table': p['table'], 'key': p.get('key', []), 'columns': p.get('columns', [])} for p in v.get('parameters', [])],
                         'outputs': v.get('outputs', []), 'rounding': v.get('rounding'),
                         'authority': [{k: (str(x) if k == 'retrieved_on' else x) for k, x in a.items()} for a in v.get('authority', [])], 'tests': v.get('tests', [])})
    return {'id': r['id'], 'title': r['title'], 'kind': r['kind'], 'line': r['line'], 'function': r['function'], 'jurisdiction': r['jurisdiction'], 'layer': r['layer'], 'depends_on': r.get('depends_on', []),
            'overrides': r.get('overrides', []), 'sequence': r['sequence'], 'explanation': r['explanation'], 'owner': r['owner'], 'status': r['status'], 'carrier_option': r.get('carrier_option'),
            'versions': versions, 'history': [{k: (str(x) if k == 'date' else x) for k, x in h.items()} for h in r.get('history', [])]}
