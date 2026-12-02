"""Shows a case before and after an auditor's decisions, without changing the committed case.

Usage: python tools/hitl_demo.py <case folder name> [--keep]
       python tools/hitl_demo.py --all

A case with review items has an answer sheet, hitl.json, in its folder. The sheet holds one decision for each review item. The demo copies the case
to a scratch folder, applies the sheet with tools/apply_hitl.py, rebuilds the case there and prints the difference. --keep leaves the scratch copy so
its files can be read. The committed result always shows the audit before the decisions.

A decision that assigns a period or settles a conflict changes the facts the date check reads. Every other decision is recorded and answers its
item, and it changes no figure, because the rules that would price a held finding are not built yet.
"""
import os, sys, json, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import apply_hitl

def summary(folder):
    r = json.load(open(os.path.join(folder, 'expected', 'result.json'))); dc = r.get('date_check', {}).get('counts', {})
    return {'items': [i['item_id'] for i in r['outcome']['review_items']], 'unknown': dc.get('unknown_period', 0), 'conflicts': dc.get('conflicts', 0), 'used': dc.get('used', 0),
            'outcome': r['outcome']['code'], 'premium': r['premium']['final_premium'], 'overrides': len(r.get('overrides', [])), 'review': r['review']}

def demo(case, keep=False):
    src = os.path.join(ROOT, 'cases', case)
    if not os.path.exists(os.path.join(src, 'hitl.json')): print(f'{case}: no answer sheet (hitl.json)'); return None
    tmp = tempfile.mkdtemp(); dst = os.path.join(tmp, case); shutil.copytree(src, dst)
    before = summary(dst); sheet = json.load(open(os.path.join(dst, 'hitl.json')))['decisions']
    apply_hitl.apply(dst, build=True, quiet=True); after = summary(dst)
    print(f'\n{case}')
    print(f"  before   open review items: {', '.join(before['items']) or 'none'}. Facts with no period: {before['unknown']}. Conflicts: {before['conflicts']}. Outcome: {before['outcome']}. Final premium: {before['premium']:.2f}")
    for d in sheet:
        extra = f" {d['period']['from']} to {d['period']['to']}" if d['decision'] == 'assign_period' else f" (use the {d['use']} statement)" if d['decision'] == 'resolve_conflict' else ''
        print(f"  decision {d['item_id']}: {d['decision']}{extra}, by {d['decided_by']}. {d['reason']}")
    print(f"  after    open review items: {', '.join(after['items']) or 'none'}. Facts with no period: {after['unknown']}. Conflicts: {after['conflicts']}. Overrides recorded: {after['overrides']}. Review: {after['review']['decision']} by {after['review']['reviewer']}. Final premium: {after['premium']:.2f}")
    if keep: print(f'  scratch copy kept at {dst}')
    else: shutil.rmtree(tmp)
    return before, after

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--all' in sys.argv: args = sorted(c for c in os.listdir(os.path.join(ROOT, 'cases')) if os.path.exists(os.path.join(ROOT, 'cases', c, 'hitl.json')))
    if not args: sys.exit(__doc__)
    for c in args: demo(c, '--keep' in sys.argv)
