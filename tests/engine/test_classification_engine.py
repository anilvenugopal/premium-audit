"""The payload engine reproduces the answer key's classification outcomes from the payload alone (work package 4, classification)."""
import os, sys, json
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from engine.guard import guarded
from engine.run import run_case

CASES = {'c01': 'c01-summit-roofing', 'c02': 'c02-restaurant-group', 'c04': 'c04-electrical-california', 'c09': 'c09-office-services', 'c10': 'c10-manufacturer-staffing-il',
         'c12': 'c12-framing-florida', 'c14': 'c14-retail-to-warehouse-ga', 'c18': 'c18-software-mn'}
RESULTS = {}


def folder(c): return os.path.join(ROOT, 'cases', CASES[c])


def engine(c):
    if c not in RESULTS:
        with guarded(folder(c)): RESULTS[c] = run_case(folder(c))[0]
    return RESULTS[c]


def key(c): return json.load(open(os.path.join(folder(c), 'expected', 'result.json')))


def reclass(res): return {f['instance_id']: f for f in res['findings'] if f['finding_id'] in ('F3', 'F4')}


@pytest.mark.parametrize('c', [c for c in CASES if c != 'c18'])
def test_classification_finding_ids_match_the_key(c):
    assert sorted(reclass(engine(c))) == sorted(reclass(key(c)))


@pytest.mark.parametrize('c', ['c01', 'c02', 'c09', 'c10', 'c14'])
def test_classification_finding_amounts_match_the_key(c):
    e, k = reclass(engine(c)), reclass(key(c))
    for iid in k:
        assert e[iid]['exposure_change'] == pytest.approx(k[iid]['exposure_change'], abs=0.005), iid
        assert e[iid]['status'] == k[iid]['status'] and e[iid]['direction'] == k[iid]['direction']


@pytest.mark.parametrize('c', ['c01', 'c02', 'c09', 'c14'])
def test_exposure_by_class_matches_the_key(c):
    e = {(x['state'], x['class_code']): x['audited'] for x in engine(c)['exposure_by_state_class']}
    k = {(x['state'], x['class_code']): x['audited'] for x in key(c)['exposure_by_state_class']}
    assert e == pytest.approx(k, abs=0.005)


def test_w18_raises_a_review_item_instead_of_the_technician_finding():
    res = engine('c18')
    assert not reclass(res)
    assert any(i['item_id'].startswith('RV-GOVERNING-CLASS-ASSIGNMENT') for i in res['outcome']['review_items'])
    assert res['outcome']['code'] == 'complete_auditor_review'
    assert res['premium']['final_premium'] == key('c18')['premium']['final_premium']


def test_the_payload_states_the_class_change_of_w14_and_the_field_duties_of_w18():
    p = json.load(open(os.path.join(folder('c14'), 'expected', 'payload.json')))
    e = p['policy']['endorsements'][0]
    assert (e['class_from']['value'], e['class_to']['value']) == ('8017', '8292') and e['class_from']['source']['parts']
    p = json.load(open(os.path.join(folder('c18'), 'expected', 'payload.json')))
    w = next(x for x in p['workers'] if x['worker_id'] == '300')
    assert w['exception_support']['field_duties']['value'] is True and w['division_support']['records_by_class']['value'] is False
    p = json.load(open(os.path.join(folder('c02'), 'expected', 'payload.json')))
    w = next(x for x in p['workers'] if x['worker_id'] == '190')
    assert w['duties'][0]['activity']['value'] == 'miscellaneous_employee'


@pytest.mark.parametrize('c', ['c12'])
def test_interchange_amounts_match_the_key(c):
    e, k = reclass(engine(c)), reclass(key(c))
    for iid in k: assert e[iid]['exposure_change'] == pytest.approx(k[iid]['exposure_change'], abs=0.005), iid


def test_the_amounts_of_w4_differ_from_the_key_only_as_the_accepted_file_says():
    """The key sizes W4's reclassifications on pay that still holds the double time half that another finding removes. The difference is accepted, with its reason, in tools/engine/accepted/c04.json."""
    import json
    e, k = reclass(engine('c04')), reclass(key('c04'))
    accepted = {a['path'] for a in json.load(open(os.path.join(ROOT, 'tools', 'engine', 'accepted', 'c04.json')))}
    for iid in k:
        if e[iid]['exposure_change'] != pytest.approx(k[iid]['exposure_change'], abs=0.005): assert f'/findings/{iid}/exposure_change' in accepted, iid
