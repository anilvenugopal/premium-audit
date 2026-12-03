"""The payload carries the facts the rules read, each with a source. These tests read the committed payloads.

Work packages E1 to E4 of the specification: a fact that exists only in the builder's record is a defect, because no engine can read it."""
import json, os, glob, pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CASES = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'cases', 'c[0-9]*')))


def load(case, sub=''): return json.load(open(os.path.join(ROOT, 'cases', case, 'expected', sub, 'payload.json')))
def val(e): return e['value'] if isinstance(e, dict) and 'value' in e else e
def case_of(prefix): return next(c for c in CASES if c.startswith(prefix))
def worker(p, wid): return next(w for w in p['workers'] if w['worker_id'] == wid)


def envelopes(o, path=''):
    if isinstance(o, dict):
        if 'status' in o and 'value' in o and 'source' in o: yield path, o; return
        for k, v in o.items(): yield from envelopes(v, f'{path}.{k}')
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from envelopes(v, f'{path}[{i}]')


@pytest.mark.parametrize('case', CASES)
def test_every_stated_value_has_a_source(case):
    p = load(case); bad = [path for path, e in envelopes(p) if e['status'] == 'stated' and not e['source']]
    assert not bad, bad[:5]


@pytest.mark.parametrize('case', CASES)
def test_every_payload_names_its_carrier_and_the_day_the_audit_was_completed(case):
    p = load(case); assert val(p['policy']['carrier']) and val(p['audit_workflow']['completed_on'])


def test_a_revised_audit_carries_the_dispute_date_and_the_first_audit_does_not():
    c = case_of('c19'); assert val(load(c)['audit_workflow']['dispute_date']) == '2026-09-10' and 'dispute_date' not in load(c, 'first')['audit_workflow']


def test_w15_the_hauler_and_the_missouri_hours_are_in_the_payload():
    p = load(case_of('c15')); v = p['contract_vehicles'][0]
    assert (val(v['contract_price']), val(v['fuel_maintenance']), val(v['coverage_shown'])) == (48000.0, 7200.0, False)
    assert {(a['state'], val(a['hours'])) for a in worker(p, 'OK07')['class_assignments'] if a.get('hours')} == {('MO', 120.0), ('OK', 1880.0)}


def test_w14_receipts_by_merchandise_and_the_job_log_duties():
    p = load(case_of('c14')); assert sum(val(r['amount']) for r in p['operations']['mercantile_receipts']) == 406000.0
    assert val(worker(p, '105')['duties'][0]['activity']) == 'new_construction'


def test_w16_the_sales_journal_gives_the_audited_gross_sales():
    p = load(case_of('c16')); items = {}
    for x in p['gl']['sales_ledger']: items[val(x['item'])] = items.get(val(x['item']), 0) + val(x['amount'])
    assert round(items['Total charged for goods, operations performed, product rentals'] - items['Credits for returns and repossessions, and allowances for damaged goods'], 2) == 4729137.54


def test_w11_hours_at_work_locations_are_in_the_payload():
    p = load(case_of('c11')); w = worker(p, '100')
    assert {val(x['kind']) for x in w['work_locations']} == {'land', 'piers_and_vessels'}


def test_w6_drivers_and_payees_carry_their_split_by_state():
    p = load(case_of('c06')); w = worker(p, '110')
    assert {a['state'] for a in w['class_assignments'] if a.get('share')} == {'MS', 'AL', 'TN'}
    assert all(x.get('state_split') for x in p['payees_1099'])


def test_w21_hours_by_state_are_in_the_payload():
    w = worker(load(case_of('c21')), '100'); assert {a['state'] for a in w['class_assignments'] if a.get('hours')} == {'OR', 'WA'}


def test_w4_and_w12_hours_by_class_are_in_the_payload():
    for prefix, wid in (('c04', '1101'), ('c12', '105')):
        w = worker(load(case_of(prefix)), wid); assert len({a['class_code'] for a in w['class_assignments'] if a.get('hours')}) >= 2


def test_w2_location_and_the_duties_of_the_maintenance_technician():
    p = load(case_of('c02')); w = worker(p, '190'); assert val(w['location_id']) == 'L1' and 'maintenance technician' in val(w['duties'][0]['description'])


def test_w9_w10_and_w18_position_descriptions_are_in_the_payload():
    assert val(worker(load(case_of('c09')), '120')['duties'][0]['activity']) == 'day_care'
    p = load(case_of('c10')); assert val(worker(p, '190')['duties'][0]['activity']) == 'own_maintenance' and val(worker(p, '192')['duties'][0]['role']) == 'draftsman'
    assert 'hardware' in val(worker(load(case_of('c18')), '300')['duties'][0]['description'])


def test_w10_and_w23_leased_labor_amounts_are_in_the_payload():
    l = load(case_of('c10'))['leased_labor'][0]; assert (val(l['pay_rate']), val(l['bill_rate'])) == (19.0, 27.55) and val(l['invoices'][0]['hours'])
    assert val(load(case_of('c23'))['leased_labor'][0]['invoices'][0]['wages'])


def test_w5_endorsement_count_and_the_work_each_subcontractor_did():
    p = load(case_of('c05')); assert val(p['policy']['endorsements'][0]['count']) == 3.0 and all(x.get('work_performed') for x in p['gl']['subcontract_cost'])


def test_w12_waiver_type_and_w13_acquisition_date():
    assert val(load(case_of('c12'))['policy']['endorsements'][0]['waiver_type']) == 'blanket'
    assert any(e.get('acquired_on') and val(e['acquired_on']) == '2025-03-03' for e in load(case_of('c13'))['records']['entities_in_records'])


def test_w20_pay_outside_the_register_is_flagged():
    p = load(case_of('c20')); flagged = [c for w in p['workers'] for c in w['pay_components'] if c.get('in_payroll_records')]
    assert len(flagged) == 10 and not any(val(c['in_payroll_records']) for c in flagged)


def test_pay_rows_are_cut_at_the_dates_the_payload_names():
    p = load(case_of('c14')); w = worker(p, '100'); starts = {c['period_start'] for c in w['pay_components'] if c['component'] == 'regular'}
    assert any(s >= '2025-08-04' for s in starts) and not any(c['period_start'] < '2025-08-04' < c['period_end'] for c in w['pay_components'])
