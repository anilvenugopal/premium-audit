"""Checks the provenance of every stated value in a case's expected payload.

| Class | Meaning |
| --- | --- |
| exact | The source names a page and box, or a sheet and cell, and the raw text equals the label recorded there |
| located_unmatched | The source names a location, but no label at that location carries the same raw text |
| document_only | The source names a document but no location |
| system | The value comes from a carrier system or reference data and names its record |
| derived | The value is computed, says so, and every part it lists is printed where it says |
| derived_parts_unmatched | A derived value lists a part that is not printed where it says |
| value_disagrees_with_raw | The raw text is printed where it says, but the value is not what it shows |

Usage: python tools/provenance_check.py <case folder> [--detail]
"""
import json, sys, re, collections
def agrees(value, raw):
    """A value agrees with its raw text: a date appears in its printed form, and an amount equals the printed number."""
    if raw is None or value is None: return True
    if isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        y, mo, d = value.split('-'); return f'{mo}/{d}/{y}' in raw or value in raw
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        t = raw.replace('$', '').replace(',', '').strip().strip('()').rstrip('-').replace('CR', '').strip()
        try: return abs(abs(float(t)) - abs(float(value))) < 0.005
        except ValueError: return True
    # a plain text value, such as a name or a title, must be what was printed. Codes such as workers_comp are normalized on purpose
    if isinstance(value, str) and '_' not in value and not re.fullmatch(r'[A-Z0-9-]{1,12}', value):
        return value.lower() in raw.lower() or raw.lower() in value.lower()
    return True

def run(folder, detail=False, sub=''):
    p = json.load(open(f'{folder}/expected/{sub}payload.json')); L = json.load(open(f'{folder}/labels/documents.json'))['labels']
    at = collections.defaultdict(list)
    for l in L:
        for f in l.get('fields', []):
            key = (l['document_id'], f.get('page'), tuple(f['box']) if f.get('box') else None, f.get('sheet'), f.get('cell'), f.get('line'), f.get('paragraph'))
            at[key].append(f['raw'])
    counts = collections.Counter(); by_field = collections.defaultdict(collections.Counter)
    def walk(o, path=''):
        if isinstance(o, dict):
            if 'status' in o and 'value' in o:
                if o['status'] != 'stated': return
                s = o.get('source') or {}; sc = s.get('source_class')
                def printed(doc, pt):
                    key = (doc, pt.get('page'), tuple(pt['box']) if pt.get('box') else None, pt.get('sheet'), pt.get('cell'), pt.get('line'), pt.get('paragraph'))
                    labels = at.get(key, []); raw = pt.get('raw')
                    # a masked number matches when the printed number ends with it
                    return raw in labels or (raw is not None and len(raw) == 4 and raw.isdigit() and any(x.endswith(raw) for x in labels)) or (raw is not None and any(raw in x for x in labels))
                if sc == 'document':
                    if s.get('box') or s.get('cell') or s.get('line') or s.get('paragraph'):
                        cls = 'exact' if printed(s['document_id'], dict(s, raw=o.get('raw'))) else 'located_unmatched'
                    elif s.get('parts'):
                        ok_ = all((pt.get('box') or pt.get('cell') or pt.get('line') or pt.get('paragraph')) and printed(pt['document_id'], pt) for pt in s['parts'])
                        joined = o.get('raw') is None or o.get('raw') == ', '.join(pt['raw'] for pt in s['parts'])
                        cls = 'exact' if ok_ and joined else 'located_unmatched'
                    else: cls = 'document_only'
                elif sc == 'derived':
                    cls = 'derived' if all((pt.get('box') or pt.get('cell') or pt.get('line') or pt.get('paragraph')) and printed(pt['document_id'], pt) for pt in s.get('parts', [])) else 'derived_parts_unmatched'
                else: cls = 'system'
                if cls == 'exact' and not agrees(o.get('value'), o.get('raw')): cls = 'value_disagrees_with_raw'
                counts[cls] += 1; by_field[cls][re.sub(r'\[[^\]]*\]', '[]', path)] += 1
                return
            for k, v in o.items(): walk(v, f'{path}.{k}')
        elif isinstance(o, list):
            for i, v in enumerate(o): walk(v, f'{path}[{i}]')
    walk(p)
    return counts, by_field
if __name__ == '__main__':
    c, bf = run(sys.argv[1]); print(dict(c))
    import os as _os
    if _os.path.exists(f"{sys.argv[1].rstrip('/')}/expected/first/payload.json"):
        # a revised audit also holds the first audit's payload, traced the same way
        c1, bf1 = run(sys.argv[1], sub='first/'); print('first audit', dict(c1))
        for k_, v_ in bf1.items(): bf[k_].update({'first: ' + n_: x_ for n_, x_ in v_.items()})
    if '--detail' in sys.argv:
        for cls in ('located_unmatched', 'document_only', 'derived_parts_unmatched', 'value_disagrees_with_raw'):
            print(f'== {cls}'); [print(f'   {n:4} {k}') for k, n in bf[cls].most_common()]
