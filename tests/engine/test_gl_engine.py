"""The payload engine reproduces the answer key for the general liability cases, from the payload and the reference pack only."""
import os, sys, json, glob
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'builder'), os.path.join(ROOT, 'reference')):
    if p not in sys.path: sys.path.insert(0, p)
import compare_to_key as C
from engine.guard import guarded
from engine.run import run_case
from engine.evaluation import Profile

CASES = {'c05': 'c05-general-contractor-ny-gl', 'c07': 'c07-retailer-mail-audit', 'c16': 'c16-food-manufacturer-nc-gl'}


def engine_and_key(case):
    folder = os.path.join(ROOT, 'cases', CASES[case])
    pf = os.path.join(folder, 'profile.json'); prof = Profile(json.load(open(pf))) if os.path.exists(pf) else None      # a case's rule set profile is part of its input
    with guarded(folder, extra=[pf] if os.path.exists(pf) else []): res, _ = run_case(folder, prof)
    key = json.load(open(os.path.join(folder, 'expected', 'result.json')))
    keymap = {l['document_key']: l['document_id'] for l in json.load(open(os.path.join(folder, 'labels', 'documents.json')))['labels']}
    return res, key, C.diff(C.view(key, keymap), C.view(res)), folder


@pytest.mark.parametrize('case', sorted(CASES))
def test_no_unexplained_difference(case):
    res, key, rows, folder = engine_and_key(case)
    af = os.path.join(ROOT, 'tools', 'engine', 'accepted', case + '.json')
    accepted = {a['path']: a['reason'] for a in (json.load(open(af)) if os.path.exists(af) else [])}
    assert all(accepted.get(p) for p, _, _ in rows), [r for r in rows if not accepted.get(r[0])]


@pytest.mark.parametrize('case', sorted(CASES))
def test_outcome_final_premium_and_findings(case):
    res, key, _, _ = engine_and_key(case)
    assert res['outcome']['code'] == key['outcome']['code']
    assert round(res['premium']['final_premium'], 2) == round(key['premium']['final_premium'], 2)
    assert {f['instance_id']: round(f['exposure_change'], 2) for f in res['findings']} == {f['instance_id']: round(f['exposure_change'], 2) for f in key['findings']}


def test_w5_uninsured_trades_and_request():
    res, key, _, _ = engine_and_key('c05')
    assert {f['instance_id'] for f in res['findings'] if f['finding_id'] == 'F5'} == {'F5-S04', 'F5-S05'}
    assert [r['record_type'] for r in res['records_requests']] == ['certificate_of_insurance']
    assert {e['class_code']: e['audited'] for e in res['exposure_by_state_class']}['92338'] == 312400.0


def test_w16_sales_exclusions_come_from_ledger_lines():
    res, _, _, _ = engine_and_key('c16')
    assert res['exposure_by_state_class'][0]['audited'] == 4729137.54


def test_w7_gaps_in_sales_records_block_the_audit():
    res, _, _, _ = engine_and_key('c07')
    assert res['outcome']['code'] == 'incomplete_records_requested'
    assert [r['record_type'] for r in res['records_requests']] == ['sales_record', 'sales_record']
    assert res['premium']['final_premium'] == res['premium']['deposit']


def test_w7_register_report_period_is_read_from_its_header():
    folder = os.path.join(ROOT, 'cases', CASES['c07'])
    rec = {r['document_id']: r for r in json.load(open(os.path.join(folder, 'expected', 'payload.json')))['records']['received']}
    assert (rec['D007']['period_start']['value'], rec['D007']['period_end']['value']) == ('2026-01-01', '2026-01-31')
