"""The human in the loop step: an auditor's decisions are applied to a case configuration and a rebuild reflects them."""
import os, sys, json, shutil, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import pytest
import apply_hitl

def scratch(case):
    tmp = tempfile.mkdtemp(); dst = os.path.join(tmp, case); shutil.copytree(os.path.join(ROOT, 'cases', case), dst); return tmp, dst

def decide(dst, decisions): json.dump({'decisions': decisions}, open(os.path.join(dst, 'hitl.json'), 'w'))
def result(dst): return json.load(open(os.path.join(dst, 'expected', 'result.json')))
def payload(dst): return json.load(open(os.path.join(dst, 'expected', 'payload.json')))

D = {'decided_by': 'Dana Whitaker, premium auditor', 'decided_on': '2026-12-01'}

def test_an_undated_record_gets_the_period_an_auditor_decides():
    tmp, dst = scratch('c17-landscaping-mi')
    try:
        before = result(dst); assert 'RV-DATE-crewlist' in [i['item_id'] for i in before['outcome']['review_items']] and before['date_check']['counts']['unknown_period'] == 4
        decide(dst, [dict(D, item_id='RV-DATE-crewlist', decision='assign_period', period={'from': '2025-05-02', 'to': '2025-10-31'}, reason='The owner confirmed the list covers the cash crew weeks from May to October')])
        apply_hitl.apply(dst, build=True); after = result(dst)
        assert 'RV-DATE-crewlist' not in [i['item_id'] for i in after['outcome']['review_items']]          # the item is answered
        assert after['date_check']['counts']['unknown_period'] == 0 and after['date_check']['counts']['used'] > before['date_check']['counts']['used']
        assert after['premium']['final_premium'] == before['premium']['final_premium']                     # the decision is about dates, so premium does not move
        o = after['overrides'][0]
        assert (o['rule_id'], o['item_id'], o['auditor']) == ('DATE-CHECK', 'RV-DATE-crewlist', D['decided_by']) and '2025-05-02' in o['new_output']
        assert after['review']['decision'] == 'amended' and after['review']['reviewer'] == D['decided_by']
        v = next(x for x in payload(dst)['casual_labor'] if 'period' not in x)['amount']['valid']
        assert v['basis'] == 'auditor_decision' and (v['from'], v['to']) == ('2025-05-02', '2025-10-31')
        assert before['outcome']['code'] == after['outcome']['code']
    finally: shutil.rmtree(tmp)

def test_conflicting_statements_resolve_to_the_statement_an_auditor_chooses():
    tmp, dst = scratch('c13-holding-company-wi')
    try:
        before = result(dst); item = next(i for i in before['outcome']['review_items'] if i['item_id'].startswith('RV-CONFLICT-')); assert before['date_check']['counts']['conflicts'] == 1
        decide(dst, [dict(D, item_id=item['item_id'], decision='resolve_conflict', use='later', reason='Badger confirmed in writing that its new manager signed from 27 March')])
        apply_hitl.apply(dst, build=True); after = result(dst)
        assert after['date_check']['counts']['conflicts'] == 0 and item['item_id'] not in [i['item_id'] for i in after['outcome']['review_items']]
        tl = next(t for t in payload(dst)['timelines'] if t['subject'] == 'E2' and t['attribute'] == 'title')
        assert [i['value']['holder'] for i in tl['intervals']][-1] == 'Dale Hartmann' and after['overrides'][0]['new_output'].startswith('The later statement holds')
    finally: shutil.rmtree(tmp)

def test_confirm_closes_an_item_and_changes_nothing_else():
    tmp, dst = scratch('c17-landscaping-mi')
    try:
        before = result(dst)
        decide(dst, [dict(D, item_id='RV-DATE-crewlist', decision='confirm', reason='Seen. The list stays unused until dated crew records arrive')])
        apply_hitl.apply(dst, build=True); after = result(dst)
        assert after['date_check']['counts'] == before['date_check']['counts'] and after['overrides'][0]['item_id'] == 'RV-DATE-crewlist'
        assert 'RV-DATE-crewlist' not in [i['item_id'] for i in after['outcome']['review_items']]   # answered, so no longer open
        assert after['premium'] == before['premium']
    finally: shutil.rmtree(tmp)

def test_a_decision_for_an_item_that_does_not_exist_is_refused(capsys):
    tmp, dst = scratch('c17-landscaping-mi')
    try:
        decide(dst, [dict(D, item_id='RV-DATE-nothing', decision='confirm', reason='x')])
        plan = apply_hitl.apply(dst); assert plan['decisions'] == [] and 'no such review item' in capsys.readouterr().out
    finally: shutil.rmtree(tmp)

def test_a_decision_file_that_breaks_the_schema_is_refused():
    tmp, dst = scratch('c17-landscaping-mi')
    try:
        decide(dst, [dict(D, item_id='RV-DATE-crewlist', decision='assign_period', reason='no period given')])
        with pytest.raises(SystemExit): apply_hitl.apply(dst)
    finally: shutil.rmtree(tmp)
