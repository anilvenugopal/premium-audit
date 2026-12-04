"""The explorer's page code, run against a live server with node and a small stand-in for the page, and its renderers, run on every payload and result of the library."""
import os, sys, json, shutil, subprocess
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='node is not installed')


def test_every_payload_and_result_renders(tmp_path):
    from demo import definitions as D
    f = tmp_path / 'defs.json'; f.write_text(json.dumps(D.get()))
    r = subprocess.run(['node', os.path.join(HERE, 'render_check.mjs'), ROOT, str(f)], capture_output=True, text=True)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out['errors'] == [] and out['cases'] == 23 and out['tree_nodes'] > 10000, r.stdout[-800:]


def test_the_page_script_drives_the_steps_and_draws_each_tab(server):
    r = subprocess.run(['node', os.path.join(HERE, 'ui_check.mjs'), server], capture_output=True, text=True, timeout=240)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]
