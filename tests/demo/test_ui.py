"""The explorer's page code, run against a live server with node and a small stand-in for the page, and its renderers, run on every payload and result of the library."""
import os, sys, json, glob, shutil, subprocess
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='node is not installed')


def test_every_payload_and_result_renders(tmp_path):
    from demo import definitions as D
    from demo import rules as RU
    f = tmp_path / 'defs.json'; f.write_text(json.dumps(D.get())); g = tmp_path / 'rules.json'; g.write_text(json.dumps({r['id']: RU.record(r['id']) for r in RU.index()}))
    r = subprocess.run(['node', os.path.join(HERE, 'render_check.mjs'), ROOT, str(f), str(g)], capture_output=True, text=True)
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out['errors'] == [] and not out.get('undefined_kinds') and out['cases'] == len(glob.glob(os.path.join(ROOT, 'cases', 'c*'))) and out['tree_nodes'] > 10000 and out['rule_panels'] > 800 and out['rule_buttons'] > 1000, r.stdout[-800:]


def test_the_page_script_drives_the_steps_and_draws_each_tab(server):
    r = subprocess.run(['node', os.path.join(HERE, 'ui_check.mjs'), server], capture_output=True, text=True, timeout=240)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def test_the_markdown_reader_renders_the_documents():
    r = subprocess.run(['node', os.path.join(HERE, 'md_check.mjs'), ROOT], capture_output=True, text=True)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1200:]


def test_the_viewer_functions():
    r = subprocess.run(['node', os.path.join(HERE, 'viewer_check.mjs')], capture_output=True, text=True)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1200:]


def test_every_section_and_example_of_the_method_page_draws():
    import sys
    page = os.path.join(ROOT, 'dist', 'premium-audit.html')
    subprocess.run([sys.executable, os.path.join(ROOT, 'site', 'build.py')], check=True, capture_output=True)
    r = subprocess.run(['node', os.path.join(HERE, 'site_check.mjs'), page], capture_output=True, text=True, timeout=240)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]
