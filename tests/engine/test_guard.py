"""The engine reads a payload and the reference pack. It must not read a case specification, the truth, the labels or the answer key."""
import os, re, sys, json, glob, shutil, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import pytest
from engine.guard import guarded, GuardError

ENGINE_FILES = sorted(glob.glob(os.path.join(ROOT, 'tools', 'engine', '*.py')))
FORBIDDEN = [r'^\s*(import|from)\s+truth\b', r"spec\.json", r'payroll_rows', r'facts\.json', r"['\"]labels['\"]", r'result\.json']
CASE = os.path.join(ROOT, 'cases', 'c17-landscaping-mi')


def code_lines(path):
    """The lines of a module without comments and docstrings."""
    text = open(path).read(); text = re.sub(r'""".*?"""', '', text, flags=re.S)
    return [l for l in text.splitlines() if not l.strip().startswith('#')]


@pytest.mark.parametrize('path', [f for f in ENGINE_FILES if not f.endswith('guard.py')], ids=os.path.basename)
def test_engine_module_does_not_name_a_forbidden_file_or_import_truth(path):
    for l in code_lines(path):
        for pat in FORBIDDEN: assert not re.search(pat, l), f'{os.path.basename(path)}: {l.strip()}'


def test_the_guard_stops_a_read_of_the_specification_and_the_answer_key():
    with guarded(CASE):
        for name in ('spec.json', os.path.join('expected', 'result.json'), os.path.join('truth', 'payroll_rows.csv'), os.path.join('labels', 'documents.json')):
            with pytest.raises(GuardError): open(os.path.join(CASE, name))
        open(os.path.join(CASE, 'expected', 'payload.json')).close()


def test_the_engine_result_does_not_depend_on_the_other_files_of_the_case():
    """The engine runs on a copy of the case that holds the payload and nothing else, and gives the result it gives on the full case."""
    tmp = tempfile.mkdtemp()
    try:
        dst = os.path.join(tmp, 'c17'); os.makedirs(os.path.join(dst, 'expected'))
        shutil.copy(os.path.join(CASE, 'expected', 'payload.json'), os.path.join(dst, 'expected', 'payload.json'))
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'run_engine.py'), dst], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]
        alone = json.load(open(os.path.join(dst, 'engine', 'result.json'))); full = json.load(open(os.path.join(CASE, 'engine', 'result.json')))
        for k in ('premium', 'outcome', 'findings', 'checks', 'exposure_by_state_class'): assert alone[k] == full[k], k
    finally: shutil.rmtree(tmp)
