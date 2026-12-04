"""For every case, the engine result matches the answer key, apart from the differences listed and justified in tools/engine/accepted."""
import os, sys, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import pytest
import compare_to_key as C
from engine.guard import guarded

CASES = sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*')))


@pytest.mark.parametrize('folder', CASES, ids=lambda f: os.path.basename(f)[:3])
def test_the_committed_engine_result_has_no_open_difference_from_the_key(folder):
    rows = C.compare(folder)
    assert rows is not None, 'run tools/engine_batch.py first'
    open_ = [r for r in rows if not r['accepted']]
    assert not open_, open_[:5]


@pytest.mark.parametrize('folder', CASES, ids=lambda f: os.path.basename(f)[:3])
def test_every_accepted_difference_has_a_reason_and_still_occurs(folder):
    af = os.path.join(C.ACCEPTED, os.path.basename(folder)[:3] + '.json')
    if not os.path.exists(af): return
    rows = C.compare(folder); accepted = json.load(open(af))
    after = os.path.join(folder, 'expected', 'after_hitl', 'result.json'); hp = os.path.join(folder, 'engine', 'hitl_result.json')
    rows_after = C.compare_paths(after, hp, os.path.join(folder, 'labels', 'documents.json'), os.path.basename(folder)[:3]) if os.path.exists(after) and os.path.exists(hp) else []
    for a in accepted:
        assert len(a['reason']) > 40 and '—' not in a['reason'], a
        assert a.get('kind') in ('input_gap', 'design_choice', 'key_limitation'), a
        # a note with stage hitl describes a difference that shows only after the answer sheet's decisions
        assert any(r['accepted'] == a['reason'] for r in (rows_after if a.get('stage') == 'hitl' else rows)), f"accepted difference no longer occurs: {a['path']}"


@pytest.mark.parametrize('folder', CASES, ids=lambda f: os.path.basename(f)[:3])
def test_a_fresh_run_equals_the_committed_engine_result(folder):
    from engine.run import run_case
    from engine.evaluation import Profile
    pf = os.path.join(folder, 'profile.json')
    with guarded(folder, extra=[pf] if os.path.exists(pf) else []):
        res, _ = run_case(folder, Profile(json.load(open(pf))) if os.path.exists(pf) else None)
    old = json.load(open(os.path.join(folder, 'engine', 'result.json')))
    for k in ('premium', 'outcome', 'findings', 'checks', 'exposure_by_state_class', 'flags'): assert res[k] == old[k], k
