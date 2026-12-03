"""The payload engine reproduces the answer key for subcontractors, 1099 payees, leased labor, vehicles under contract, the split of payroll by state,
stop gap payroll and federal maritime exposure. Only the parts that belong to those features are compared."""
import os, sys, json, glob
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from engine.guard import guarded

CASES = {
    'c01': {'prefix': ('F5',), 'exposure': []},
    'c06': {'prefix': ('F6', 'F10'), 'exposure': ['AL-7229', 'MS-7229']},
    'c10': {'prefix': ('F9',), 'exposure': []},
    'c11': {'prefix': ('F10',), 'exposure': ['NJ-5403', 'NJ-8810']},
    'c15': {'prefix': ('F5',), 'exposure': ['MO-7380']},
    'c21': {'prefix': ('F10',), 'exposure': ['OR-5403']},
    'c22': {'prefix': ('F6',), 'exposure': ['TX-9014']},
    'c23': {'prefix': ('F9',), 'exposure': []},
    'c19': {'prefix': ('F5',), 'exposure': []},
}


def folder(c): return glob.glob(os.path.join(ROOT, 'cases', c + '-*'))[0]


@pytest.fixture(scope='module')
def results():
    out = {}
    from engine.run import run_case
    for c in CASES:
        f = folder(c)
        with guarded(f): res, ev = run_case(f)
        out[c] = (res, json.load(open(os.path.join(f, 'expected', 'result.json'))))
    return out


def findings(res, prefix): return {x['instance_id']: x for x in res['findings'] if x['instance_id'].startswith(prefix)}


@pytest.mark.parametrize('c', list(CASES))
def test_finding_ids_and_amounts(results, c):
    eng, key = results[c]
    for pre in CASES[c]['prefix']:
        a, b = findings(key, pre), findings(eng, pre)
        assert sorted(a) == sorted(b), f'{c} {pre}: key {sorted(a)} engine {sorted(b)}'
        for k in a:
            assert (round(a[k]['exposure_change'], 2), a[k]['status']) == (round(b[k]['exposure_change'], 2), b[k]['status']), k
            if a[k].get('premium_change') is not None: assert round(a[k]['premium_change'], 2) == round(b[k]['premium_change'], 2), k


@pytest.mark.parametrize('c', list(CASES))
def test_exposure_of_affected_classes(results, c):
    eng, key = results[c]
    ex = lambda r: {f"{e['state']}-{e['class_code']}": round(e['audited'], 2) for e in r['exposure_by_state_class']}
    for k in CASES[c]['exposure']:
        assert ex(key).get(k) == ex(eng).get(k), k


def test_stop_gap_step_and_deposit(results):
    eng, key = results['c21']
    sg = lambda r: [s for s in r['premium']['steps'] if s['step'] == 'stop_gap']
    assert sg(key) and sg(eng) and sg(key)[0]['output'] == sg(eng)[0]['output']
    assert round(key['premium']['deposit'], 2) == round(eng['premium']['deposit'], 2)
    assert round(key['premium']['final_premium'], 2) == round(eng['premium']['final_premium'], 2)


def test_final_premium_where_only_these_features_differ(results):
    for c in ('c06', 'c11', 'c21', 'c22', 'c19'):
        eng, key = results[c]
        assert round(key['premium']['final_premium'], 2) == round(eng['premium']['final_premium'], 2), c
