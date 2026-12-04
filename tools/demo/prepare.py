"""Prepares the case library for the demonstration. Run it once after a clone, and again after a change to a rule, the builder or a payload.

python tools/demo/prepare.py [--force]

1. For each case with an answer sheet, writes the answer key's result after the sheet's decisions (cases/<folder>/expected/after_hitl/result.json). The key rebuilds the case in a scratch
   copy, as tools/hitl_demo.py does, so the committed case does not change. This takes about ten seconds a case.
2. Checks that every case has the stored results the matching memory is made from (cases/<folder>/engine/). If one is missing it runs python tools/run_pipeline.py.
3. Builds the method page and the examples viewer into dist/ (python site/build.py), which the server shows at /method and /examples.
"""
import os, sys, json, shutil, tempfile, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(HERE))
import apply_hitl
from demo import library as LIB


def key_after_hitl(it, force=False):
    out = it.key_after_hitl_path
    if os.path.exists(out) and not force: return 'kept'
    tmp = tempfile.mkdtemp()
    try:
        dst = os.path.join(tmp, os.path.basename(it.folder)); shutil.copytree(it.folder, dst, ignore=shutil.ignore_patterns('engine'))
        apply_hitl.apply(dst, build=True, quiet=True)
        os.makedirs(os.path.dirname(out), exist_ok=True); shutil.copy(os.path.join(dst, 'expected', 'result.json'), out)
    finally: shutil.rmtree(tmp)
    return 'written'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--force', action='store_true'); a = ap.parse_args()
    for it in LIB.items():
        if it.kind == 'audit' and it.has_sheet: print(f'{it.id}: key after the decisions {key_after_hitl(it, a.force)}')
    missing = [it.id for it in LIB.items() if it.kind == 'audit' and not os.path.exists(os.path.join(it.folder, 'engine', 'result.json'))]
    if missing:
        print('stored audit results missing for', ', '.join(missing), '. Running the pipeline')
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'run_pipeline.py')], check=True)
    subprocess.run([sys.executable, os.path.join(ROOT, 'site', 'build.py')], check=True)
    print('the library is ready')


if __name__ == '__main__': main()
