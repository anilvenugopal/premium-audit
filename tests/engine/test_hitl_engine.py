"""The answer sheets, run through the engine: before the decisions the engine lists the review items, after them it lists none, records each decision as an override, and gives the same
premium and outcome. The state after the decisions matches the answer key's state after the same decisions."""
import os, sys, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import pytest
import hitl_demo
from engine.guard import guarded
from engine.run import run_case
from engine.evaluation import Profile
import run_engine

SHEETS = sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*', 'hitl.json')))


@pytest.mark.parametrize('sheet', SHEETS, ids=lambda f: os.path.basename(os.path.dirname(f))[:3])
def test_the_engine_after_the_decisions_matches_the_key_after_the_decisions(sheet):
    folder = os.path.dirname(sheet); name = os.path.basename(folder)
    pf = os.path.join(folder, 'profile.json'); prof = Profile(json.load(open(pf))) if os.path.exists(pf) else None
    decisions = run_engine.translate(folder, json.load(open(sheet))['decisions'])
    with guarded(folder, extra=[pf] if os.path.exists(pf) else []):
        before, _ = run_case(folder, prof)
        after, _ = run_case(folder, prof, decisions)
    kb, ka = hitl_demo.demo(name)
    assert [i['item_id'] for i in before['outcome']['review_items']] and after['outcome']['review_items'] == []
    assert len(after['overrides']) == len(before['outcome']['review_items']) == ka['overrides']
    # a decision changes no figure, in the engine or in the key. The engine and the key may differ before the decisions (a difference listed in tools/engine/accepted)
    assert after['premium']['final_premium'] == before['premium']['final_premium'] and ka['premium'] == kb['premium']
    assert after['outcome']['code'] == before['outcome']['code'] and ka['outcome'] == kb['outcome']
    if not os.path.exists(os.path.join(ROOT, 'tools', 'engine', 'accepted', name[:3] + '.json')):
        assert after['premium']['final_premium'] == ka['premium'] and after['outcome']['code'] == ka['outcome']
    assert after['review']['decision'] == ka['review']['decision'] and after['review']['reviewer'] == ka['review']['reviewer']


def test_a_declined_item_stays_open_and_the_review_is_rejected():
    folder = os.path.join(ROOT, 'cases', 'c02-restaurant-group')
    decisions = run_engine.translate(folder, json.load(open(os.path.join(folder, 'hitl.json')))['decisions'])
    decisions[0] = dict(decisions[0], decision='decline', reason='Underwriting has not decided')
    pf = os.path.join(folder, 'profile.json'); prof = Profile(json.load(open(pf)))
    with guarded(folder, extra=[pf]):
        before, _ = run_case(folder, prof)
        after, _ = run_case(folder, prof, decisions)
    assert [i['item_id'] for i in after['outcome']['review_items']] == [i['item_id'] for i in before['outcome']['review_items']]
    assert after['review']['decision'] == 'rejected' and after['review']['reason'] == 'Underwriting has not decided'
    assert after['overrides'][0]['new_output'].startswith('Not confirmed')
    assert after['premium']['final_premium'] == before['premium']['final_premium'] and after['outcome']['code'] == before['outcome']['code']
