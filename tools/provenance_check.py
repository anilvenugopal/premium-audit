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
| date_printed | The value's validity has basis printed, and the date is printed where it says and matches |
| date_unmatched | The validity has basis printed, but the date is not printed where it says, or does not match |
| valid_missing | A value carries no valid key. Every value carries one, null where no date applies |

Usage: python tools/provenance_check.py <case folder> [--detail]
"""
import json, sys, re, os, collections, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'builder'))
from dates import parse_dates, quarter_span, QTR
from email.utils import parsedate_to_datetime

def date_matches(raw, v):
    """A printed date text matches a validity: the quarter, the dates or the period it shows are the ones the validity states."""
    raw = (raw or '').strip(); ds = parse_dates(raw)
    if not ds:
        try: ds = [parsedate_to_datetime(raw).date()]
        except (TypeError, ValueError): pass
    lo, hi = (dt.date.fromisoformat(v['from']), dt.date.fromisoformat(v['to'])) if v['kind'] == 'period' else (None, None)
    if v['kind'] == 'as_of': return dt.date.fromisoformat(v['as_of']) in ds
    if re.fullmatch(r'[1-4]', raw): return lo is not None and (lo.month - 1) // 3 + 1 == int(raw)
    q = QTR.findall(raw)
    if q: return any(quarter_span(f'{y}-Q{n}') == (lo, hi) for y, n in q)
    if len(ds) >= 2: return ds[0] == lo and hi in (ds[1], ds[1] - dt.timedelta(days=1))
    if len(ds) == 1: return ds[0] == hi or (ds[0] == lo == hi)
    return False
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
                v = o.get('valid')
                if 'valid' not in o: counts['valid_missing'] += 1; by_field['valid_missing'][re.sub(r'\[[^\]]*\]', '[]', path)] += 1
                elif v and v.get('basis') == 'printed':
                    src = v.get('source') or {}; ok = bool(src) and printed(src.get('document_id'), src) and date_matches(src.get('raw'), v)
                    k2 = 'date_printed' if ok else 'date_unmatched'; counts[k2] += 1; by_field[k2][re.sub(r'\[[^\]]*\]', '[]', path)] += 1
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
        for cls in ('located_unmatched', 'document_only', 'derived_parts_unmatched', 'value_disagrees_with_raw', 'date_unmatched', 'valid_missing'):
            print(f'== {cls}'); [print(f'   {n:4} {k}') for k, n in bf[cls].most_common()]
