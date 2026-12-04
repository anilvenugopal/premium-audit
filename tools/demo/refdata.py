"""The reference tables, read from reference/data on each request: the schema that describes a table, and its rows.

Nothing is copied or stored. The rows are parsed from the CSV file where it lives, and kept in memory only until the file changes."""
import os, csv, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, 'reference', 'data')
_cache = {}


def names(): return sorted(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(DATA, 'schemas', '*.json')))


def _load(name):
    sp, cp = os.path.join(DATA, 'schemas', name + '.json'), os.path.join(DATA, name + '.csv')
    stamp = (os.path.getmtime(sp), os.path.getmtime(cp) if os.path.exists(cp) else 0)
    if _cache.get(name, (None,))[0] != stamp:
        schema = json.load(open(sp))
        rows, header = [], [c['name'] for c in schema.get('columns', [])]
        if os.path.exists(cp):
            with open(cp, newline='', encoding='utf-8-sig') as f:
                rd = csv.DictReader(f); header = list(rd.fieldnames or header); rows = [dict(r) for r in rd]
        docs = {c['name']: c for c in schema.get('columns', [])}
        cols = [{'name': h, **{k: v for k, v in (docs.get(h) or {}).items() if k != 'name'}} for h in header]
        _cache[name] = (stamp, {'name': name, 'description': schema.get('description', ''), 'grain': schema.get('grain', ''), 'key': schema.get('key', []), 'effective_dated': bool(schema.get('effective_dated')),
                                'lookup': (schema.get('lookup') or {}).get('kind'), 'licensed_equivalent': schema.get('licensed_equivalent'), 'columns': cols, 'rows': rows})
    return _cache[name][1]


def listing():
    out = []
    for n in names():
        t = _load(n); out.append({k: t[k] for k in ('name', 'description', 'grain', 'key', 'effective_dated', 'lookup')} | {'rows': len(t['rows']), 'columns': len(t['columns'])})
    return out


def table(name): return _load(name) if name in names() else None
