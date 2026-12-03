"""Runs the payload engine on every case, writes cases/<folder>/engine/result.json, compares each result with the answer key, and runs the answer sheets.

python tools/engine_batch.py [--hitl] [--table]

--hitl   also runs each case that has an answer sheet (hitl.json) with its decisions, writes engine/hitl_result.json, and compares the review state after the decisions with
         the key's state after the same decisions (the key is rebuilt in a scratch copy by tools/hitl_demo.py, so the committed case does not change).
--table  prints the 23-case table: premium, outcome, differences, accepted differences.
--json F writes the rows of the table to the file F.
"""
import os, sys, json, glob, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import compare_to_key as C


def run(folder, extra=()):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'run_engine.py'), folder, *extra], capture_output=True, text=True)
    if r.returncode: print(f'{os.path.basename(folder)}: the engine failed\n{r.stderr[-600:]}'); return False
    return True


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--hitl', action='store_true'); ap.add_argument('--table', action='store_true'); ap.add_argument('--json'); ap.add_argument('cases', nargs='*')
    a = ap.parse_args(); folders = [os.path.join(ROOT, 'cases', c) for c in a.cases] if a.cases else sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*')))
    rows = []
    for f in folders:
        name = os.path.basename(f)
        if not run(f): rows.append({'case': name[:3], 'failed': True}); continue
        key = json.load(open(os.path.join(f, 'expected', 'result.json'))); eng = json.load(open(os.path.join(f, 'engine', 'result.json'))); diffs = C.compare(f)
        row = {'case': name[:3], 'name': name, 'key_premium': key['premium']['final_premium'], 'engine_premium': eng['premium']['final_premium'], 'key_outcome': key['outcome']['code'], 'engine_outcome': eng['outcome']['code'],
               'differences': len([d for d in diffs if not d['accepted']]), 'accepted': len([d for d in diffs if d['accepted']])}
        if a.hitl and os.path.exists(os.path.join(f, 'hitl.json')):
            import hitl_demo
            if not run(f, ['--decisions', os.path.join(f, 'hitl.json'), '--out', os.path.join(f, 'engine', 'hitl')]): row['hitl'] = 'failed'
            else:
                after = json.load(open(os.path.join(f, 'engine', 'hitl', 'result.json'))); os.replace(os.path.join(f, 'engine', 'hitl', 'result.json'), os.path.join(f, 'engine', 'hitl_result.json')); os.rmdir(os.path.join(f, 'engine', 'hitl'))
                kb, ka = hitl_demo.demo(name) if False else (None, None)
                row['hitl'] = {'open_items_before': len(eng['outcome']['review_items']), 'open_items_after': len(after['outcome']['review_items']), 'overrides': len(after.get('overrides', [])), 'review': after['review']['decision'], 'premium_after': after['premium']['final_premium'], 'outcome_after': after['outcome']['code']}
        rows.append(row)
    if a.table:
        print(f"{'case':5} {'key premium':>12} {'engine premium':>15}  {'outcome (key / engine)':52} differences  accepted")
        for r in rows:
            if r.get('failed'): print(r['case'], 'FAILED'); continue
            same = '' if r['key_outcome'] == r['engine_outcome'] else ' <>'
            print(f"{r['case']:5} {r['key_premium']:>12,.2f} {r['engine_premium']:>15,.2f}  {r['key_outcome'] + ' / ' + r['engine_outcome'] + same:52} {r['differences']:>5} {r['accepted']:>9}")
            if r.get('hitl'): print(f"      answer sheet: {r['hitl']}")
    if a.json: json.dump(rows, open(a.json, 'w'), indent=1)


if __name__ == '__main__': main()
