"""The review panel: the items, one decision at a time, taking a decision back, and the answer sheet as a suggestion."""
from conftest import call, ok

D = dict(decided_by='Presenter', decided_on='2026-12-04', reason='Decided in the demonstration')


def test_the_review_lists_each_item_with_what_may_be_decided_and_the_sheet_suggestion(server):
    ok(call(server, 'POST', '/api/runs/w13/audit')); r = ok(call(server, 'GET', '/api/runs/w13/review'))
    by = {i['item_id']: i for i in r['items']}
    assert set(by) == {'RV-CONFLICT-E2-title-1', 'RV-E2-GAP'}
    c = by['RV-CONFLICT-E2-title-1']; assert c['allowed'] == ['resolve_conflict', 'confirm', 'decline'] and c['sheet']['use'] == 'later' and c['decision'] is None
    assert c['context']['earlier']['value']['holder'] == 'Robert Lindqvist' and c['context']['later']['value']['holder'] == 'Dale Hartmann'
    assert by['RV-E2-GAP']['allowed'] == ['confirm', 'decline'] and r['effect'] is None and r['applied'] == 0


def test_a_dated_item_shows_the_record_and_the_policy_period(server):
    ok(call(server, 'POST', '/api/runs/w17/audit')); r = ok(call(server, 'GET', '/api/runs/w17/review'))
    d = next(i for i in r['items'] if i['kind'] == 'date'); assert d['allowed'] == ['assign_period', 'confirm', 'decline'] and d['context']['policy_period']['from'] and d['context']['document_id']


def test_decisions_are_taken_one_at_a_time_and_can_be_taken_back(server):
    ok(call(server, 'POST', '/api/runs/w13/audit'))
    st = ok(call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-E2-GAP', decision='confirm', **D))); assert st['steps']['hitl']['applied'] == 1
    r = ok(call(server, 'GET', '/api/runs/w13/review')); assert r['effect']['items_left'] == ['RV-CONFLICT-E2-title-1'] and r['applied'] == 1
    ok(call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-CONFLICT-E2-title-1', decision='resolve_conflict', use='earlier', **D)))
    r = ok(call(server, 'GET', '/api/runs/w13/review')); assert r['effect']['items_left'] == []
    ok(call(server, 'POST', '/api/runs/w13/hitl/undo')); assert ok(call(server, 'GET', '/api/runs/w13/review'))['applied'] == 1
    ok(call(server, 'POST', '/api/runs/w13/hitl/undo', {'item_id': 'RV-E2-GAP'}))
    st = ok(call(server, 'GET', '/api/runs/w13')); assert 'hitl' not in st['steps'] and 'hitl_result' not in st['artifacts']
    assert call(server, 'POST', '/api/runs/w13/hitl/undo')[0] == 400


def test_a_decision_the_item_does_not_allow_is_refused(server):
    ok(call(server, 'POST', '/api/runs/w13/audit'))
    r = call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-E2-GAP', decision='resolve_conflict', use='later', **D)); assert r[0] == 400 and 'can be answered with confirm or decline' in r[1]['error']
    assert call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-NONE', decision='confirm', **D))[0] == 400
    assert call(server, 'POST', '/api/runs/w17/audit') and call(server, 'POST', '/api/runs/w17/hitl/decide', dict(item_id='RV-F2', decision='confirm', **D))[0] == 200


def test_the_sheet_is_played_one_decision_at_a_time_and_a_manual_decision_is_not_repeated(server):
    ok(call(server, 'POST', '/api/runs/w13/audit'))
    ok(call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-E2-GAP', decision='confirm', **D)))
    ok(call(server, 'POST', '/api/runs/w13/hitl/sheet')); r = ok(call(server, 'GET', '/api/runs/w13/review')); assert r['applied'] == 2 and r['effect']['items_left'] == []
    assert call(server, 'POST', '/api/runs/w13/hitl/sheet')[0] == 400


def test_the_comparison_says_whether_the_run_followed_the_sheet(server):
    ok(call(server, 'POST', '/api/runs/w13/audit')); ok(call(server, 'POST', '/api/runs/w13/hitl/sheet', {'all': True})); ok(call(server, 'POST', '/api/runs/w13/reveal'))
    assert ok(call(server, 'GET', '/api/runs/w13/compare/hitl'))['follows_sheet'] is True
    ok(call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-CONFLICT-E2-title-1', decision='resolve_conflict', use='earlier', **D)))
    c = ok(call(server, 'GET', '/api/runs/w13/compare/hitl')); assert c['follows_sheet'] is False


def test_an_uploaded_payload_gets_manual_decisions_only(server):
    import json, os
    doc = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'cases', 'c13-holding-company-wi', 'expected', 'payload.json')))
    rid = ok(call(server, 'POST', '/api/runs/upload', doc))['id']; ok(call(server, 'POST', f'/api/runs/{rid}/audit'))
    r = ok(call(server, 'GET', f'/api/runs/{rid}/review')); assert r['has_sheet'] is False and all(i['sheet'] is None for i in r['items'])
    assert call(server, 'POST', f'/api/runs/{rid}/hitl/sheet')[0] == 400
    ok(call(server, 'POST', f'/api/runs/{rid}/hitl/decide', dict(item_id='RV-E2-GAP', decision='confirm', **D)))
    assert ok(call(server, 'GET', f'/api/runs/{rid}/review'))['effect']['items_left'] == ['RV-CONFLICT-E2-title-1']


def test_an_item_can_be_declined_and_then_it_stays_open_with_the_reason_kept(server):
    ok(call(server, 'POST', '/api/runs/w13/audit'))
    ok(call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-E2-GAP', decision='decline', **dict(D, reason='Underwriting has not decided'))))
    r = ok(call(server, 'GET', '/api/runs/w13/review')); item = next(i for i in r['items'] if i['item_id'] == 'RV-E2-GAP')
    assert item['decision']['decision'] == 'decline' and 'RV-E2-GAP' in r['effect']['items_left']
    assert r['effect']['premium_before'] == r['effect']['premium_after'] and r['effect']['outcome_before'] == r['effect']['outcome_after']
    after = ok(call(server, 'GET', '/api/runs/w13/output/hitl_result'))
    assert after['review']['decision'] == 'rejected' and after['review']['reason'] == 'Underwriting has not decided'
    assert [o['item_id'] for o in after['overrides']] == ['RV-E2-GAP'] and after['overrides'][0]['new_output'].startswith('Not confirmed')
    ok(call(server, 'POST', '/api/runs/w13/hitl/decide', dict(item_id='RV-E2-GAP', decision='confirm', **D)))
    r = ok(call(server, 'GET', '/api/runs/w13/review')); assert 'RV-E2-GAP' not in r['effect']['items_left']
