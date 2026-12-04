"""Compares the engine result of a case with the answer key's result.

python tools/compare_to_key.py cases/<folder> [--all] [--detail]

Money is compared to the cent. Run ids, fingerprints, trace text, reason codes and data quality are not compared: the reason code is
a label the case author wrote, and the data quality list is the author's record of the defects planted in the documents.
A difference listed in tools/engine/accepted/<case>.json with a written reason is reported as accepted. Each note also says its kind: input_gap (the payload lacks a fact the key had), design_choice (the engine and the key follow different rules by design) or key_limitation (the key does not recompute something after an auditor's decision).
"""
import os, sys, json, glob, argparse, fnmatch, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACCEPTED = os.path.join(ROOT, 'tools', 'engine', 'accepted')   # one file per case: c01.json holds a list of {path, reason}


def money(x): return None if x is None else round(float(x), 2)


def view(res, keymap=None):
    """The parts of a result that are compared. They include which rules ran and how many times, so a rule that runs in one route and writes nothing is still a difference."""
    keymap = keymap or {}
    pr = res['premium']
    items = {}
    for i in res['outcome']['review_items']:
        iid = i['item_id']
        for k, d in keymap.items():
            if iid == f'RV-DATE-{k}': iid = f'RV-DATE-{d}'
        items[iid] = i['who_confirms']
    return {
        'premium': {k: money(pr[k]) for k in ('standard_premium', 'final_premium', 'deposit', 'interim_billed', 'adjustment')},
        'outcome': res['outcome']['code'],
        'review_items': items,
        'findings': {f['instance_id']: {'status': f['status'], 'direction': f.get('direction'), 'exposure_change': money(f.get('exposure_change')), 'premium_change': money(f.get('premium_change'))} for f in res['findings']},
        'checks': {c['check_id']: c['result'] for c in res['checks']},
        'exposure': {f"{e['state']}-{e['class_code']}": money(e['audited']) for e in res['exposure_by_state_class']},
        'flags': sorted(f['flag'] for f in res['flags']),
        'requests': sorted(r['record_type'] for r in res['records_requests']),
        'steps': [(s['step'], money(s.get('output'))) for s in res['premium']['steps']],
        'collectability': res.get('collectability'),
        'audit_period': (res.get('date_check') or {}).get('audit_period'),
        'cancellation': res.get('cancellation'),
        'rules': dict(collections.Counter(t['rule_id'] for t in res['trace'])),         # which rules ran, and how many times
    }


def diff(a, b, path=''):
    """The differences between the key view a and the engine view b, as (path, key value, engine value)."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a: out.append((f'{path}/{k}', None, b[k]))
            elif k not in b: out.append((f'{path}/{k}', a[k], None))
            else: out += diff(a[k], b[k], f'{path}/{k}')
    elif a != b: out.append((path, a, b))
    return out


def compare_paths(key_path, eng_path, labels_path, case):
    """The rows of difference between a key result file and an engine result file. labels_path gives the document keys the key's review items use. case is c01, c02 and so on."""
    key = json.load(open(key_path)); eng = json.load(open(eng_path))
    labels = json.load(open(labels_path))['labels']
    keymap = {l['document_key']: l['document_id'] for l in labels}
    d = diff(view(key, keymap), view(eng))
    af = os.path.join(ACCEPTED, case + '.json')
    accepted = json.load(open(af)) if os.path.exists(af) else []
    note = lambda p: next((a for a in accepted if fnmatch.fnmatchcase(p, a['path'])), None)   # a path may end in * to accept everything under it
    return [{'path': p, 'key': k, 'engine': e, 'accepted': (note(p) or {}).get('reason'), 'kind': (note(p) or {}).get('kind')} for p, k, e in d]


def compare(folder):
    eng_path = os.path.join(folder, 'engine', 'result.json')
    if not os.path.exists(eng_path): return None
    return compare_paths(os.path.join(folder, 'expected', 'result.json'), eng_path, os.path.join(folder, 'labels', 'documents.json'), os.path.basename(folder).split('-')[0])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('folders', nargs='*'); ap.add_argument('--all', action='store_true'); ap.add_argument('--detail', action='store_true'); ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()
    folders = sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*'))) if a.all or not a.folders else [os.path.abspath(f) for f in a.folders]
    bad = 0
    for f in folders:
        rows = compare(f); name = os.path.basename(f)[:3]
        if rows is None: print(f'{name}: no engine result'); bad += 1; continue
        open_ = [r for r in rows if not r['accepted']]
        print(f'{name}: {"match" if not rows else str(len(open_)) + " differences" + (", " + str(len(rows) - len(open_)) + " accepted" if len(rows) != len(open_) else "")}')
        if open_: bad += 1
        if a.detail or (len(folders) == 1):
            for r in rows: print(f"   {r['path']}: key {r['key']}  engine {r['engine']}" + (f"  [accepted: {r['accepted']}]" if r['accepted'] else ''))
    sys.exit(1 if bad and a.strict else 0)


if __name__ == '__main__': main()
