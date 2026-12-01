"""Lists the cases a rule touches and whether a change to it would change them.

Usage:
  python tools/rule_impact.py <rule_id>            cases whose result ran the rule, with the version and the rows it read,
                                                   and whether the result was produced under a different rule set from the current one
  python tools/rule_impact.py <rule_id> --rebuild  also rebuilds each such case in a scratch copy and lists those whose premium,
                                                   outcome or findings differ from the committed result

A correction to a published version that changes results is a new version, with a history entry that says it applies to the past.
The cases listed here are the audits to rerun as revised audits with the reason code revised_after_rule_correction.
"""
import os, sys, json, glob, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(HERE, 'builder')]
import rules as R

def key(r):
    return {'premium': r['premium']['final_premium'], 'outcome': r['outcome']['code'], 'findings': [(f['instance_id'], f['status'], f['direction'], f.get('premium_change'), f.get('exposure_change')) for f in r['findings']]}

def touched(rule_id):
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*', 'expected', 'result.json')) + glob.glob(os.path.join(ROOT, 'cases', 'c*', 'expected', 'first', 'result.json'))):
        r = json.load(open(f)); runs = [e for e in r.get('trace', []) if e['rule_id'] == rule_id]
        if runs: out.append((os.path.relpath(f, os.path.join(ROOT, 'cases')), r, runs))
    return out

def main(argv):
    if not argv or argv[0] not in R.Catalogue().records:
        sys.exit(f'usage: rule_impact.py <rule_id> [--rebuild]. Rule ids: {", ".join(sorted(R.Catalogue().records))}')
    rule_id = argv[0]; cur = R.Catalogue().ruleset()['content_hash']; hits = touched(rule_id)
    print(f'{rule_id}: {len(hits)} results ran the rule. Current rule set {cur[:19]}')
    for rel, r, runs in hits:
        e = runs[0]; stale = r['ruleset']['content_hash'] != cur
        print(f"  {rel}: version {e['version']}, {len(e['parameters'])} rows read, output {e['output']}" + ('  (produced under another rule set)' if stale else ''))
    if '--rebuild' in argv:
        changed = []
        for rel, r, runs in hits:
            case = rel.split(os.sep)[0]; tmp = tempfile.mkdtemp(); dst = os.path.join(tmp, case); shutil.copytree(os.path.join(ROOT, 'cases', case), dst)
            subprocess.run([sys.executable, os.path.join(HERE, 'builder', 'build.py'), dst], capture_output=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
            new = json.load(open(os.path.join(dst, 'expected', *rel.split(os.sep)[1:]))); shutil.rmtree(tmp)
            if key(new) != key(r): changed.append(rel)
        print(f'{len(changed)} of {len(hits)} results would change:'); [print('  ', c) for c in changed]

if __name__ == '__main__': main(sys.argv[1:])
