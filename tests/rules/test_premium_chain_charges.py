"""Tests of the charges the premium chain adds between the experience modification and the standard premium: employers liability increased limits and waiver of subrogation.

The expected values come from the reference tables, not from numbers typed here."""
from decimal import Decimal as D
from harness import *
from common import m

LIMITS = {'each_accident': 500000, 'policy_limit': 500000, 'each_employee': 500000}


def priced(ev, exp):
    steps = []; std, fin = ev.premium(exp, steps); return std, fin, steps


def test_policy_without_the_fact_has_no_charge():
    ev = make(); _, _, steps = priced(ev, {('GA', '8292'): D(100000)})
    assert not [s for s in steps if s['step'] in ('increased_limits', 'waiver_of_subrogation')]


def test_increased_limits_enter_the_standard_premium():
    exp = {('GA', '8292'): D(100000)}; base, _, _ = priced(make(), exp)
    ev = make(); ev.spec['policy']['employers_liability_limits'] = LIMITS
    std, _, steps = priced(ev, exp); man = next(s['output'] for s in steps if s['step'] == 'manual_premium')
    row = PACK.one('el_increased_limits', ON, state='GA', limits='500000/500000/500000')
    charge = max(m(D(str(man)) * row['factor']), m(row['minimum_premium']))
    assert std == base + charge
    names = [s['step'] for s in steps]; assert names.index('experience_mod') < names.index('increased_limits') < names.index('standard_premium')
    assert next(s for s in steps if s['step'] == 'standard_premium')['output'] == float(std)


def test_blanket_waiver_is_charged_on_manual_premium():
    exp = {('FL', '5645'): D(100000)}; base, _, _ = priced(make(state='FL'), exp)
    ev = make(state='FL'); ev.spec['policy']['endorsements'] = [{'endorsement_id': 'END-1', 'change_type': 'waiver_of_subrogation', 'waiver_type': 'blanket'}]
    std, _, steps = priced(ev, exp); man = next(s['output'] for s in steps if s['step'] == 'manual_premium')
    row = PACK.one('waiver_of_subrogation', ON, carrier=CARRIER, state='FL', type='blanket')
    assert std == base + max(m(D(str(man)) * row['percent'] / 100), m(row['minimum']))
    assert [s['step'] for s in steps].count('waiver_of_subrogation') == 1


def test_a_quiet_recomputation_gives_the_same_premium():
    ev = make(); ev.spec['policy']['employers_liability_limits'] = LIMITS; exp = {('GA', '8292'): D(100000)}
    primary = ev.premium(exp, []); quiet = ev.premium(exp)
    assert primary == quiet


def test_schedule_credit_set_at_inception_enters_the_standard_premium_after_the_experience_modification():
    exp = {('GA', '8292'): D(100000)}; base, _, _ = priced(make(), exp)
    ev = make(); ev.spec['policy']['schedule_rating'] = {'inception_percent': -5}
    std, _, steps = priced(ev, exp); modified = next(s['output'] for s in steps if s['step'] == 'experience_mod')
    assert std == base + m(D(str(modified)) * D(-5) / 100)
    names = [s['step'] for s in steps]; assert names.index('experience_mod') < names.index('schedule_rating') < names.index('standard_premium')


def test_vehicle_without_coverage_adds_a_third_of_the_price_and_the_fuel_as_payroll():
    ev = make(state='TX', on=dt.date(2025, 7, 1)); v = {'id': 'V1', 'name': 'A Hauler', 'state': 'TX', 'class_code': '7380', 'contract_price': 48000, 'fuel_maintenance': 7200}
    ctx, entry = run('VEHICLES-UNDER-CONTRACT', ev, vehicles=[ev.vehicle_item(v)])
    div = D(PACK.one('rule_parameters', dt.date(2025, 7, 1), rule_id='vehicle_contract_payroll_divisor')['value'])
    assert ctx.acc['adjustments'][0]['amount'] == m(D(55200) / div) and entry['output']['added'] == f"{m(D(55200) / div):.2f}"


GL_CARRIER = 'Allegheny Atlantic Insurance Company'


def _gl(**policy):
    ev = make(cls=E.GLEvaluation, state='NY', carrier=GL_CARRIER, on=dt.date(2025, 6, 1)); ev.spec['policy'].update(policy); return ev


def test_additional_insureds_add_the_table_charge_after_the_class_premium():
    exp = {('NY', '91342'): D(500000)}; base, _, _ = priced(_gl(), exp)
    ev = _gl(additional_insureds=3); std, _, steps = priced(ev, exp)
    row = PACK.one('gl_coverage_charges', dt.date(2025, 6, 1), state='ALL', coverage='additional_insured')
    assert std == base + m(row['value'] * 3)
    names = [s['step'] for s in steps]; assert names.index('gl_class_premium') < names.index('gl_factors') < names.index('minimum_premium')


def test_a_subline_below_the_carrier_minimum_is_brought_up_to_it():
    ev = _gl(); std, fin, steps = priced(ev, {('NY', '91585'): D(1000)})
    minimum = PACK.one('carrier_rating_values', dt.date(2025, 6, 1), carrier=GL_CARRIER, state='NY', item='gl_minimum_premium')['value']
    assert abs(fin - 2 * minimum) <= D('0.01') and fin == std      # the class premium rounds its rate once, the sublines round each, so the sum can differ by a cent


def test_gl_payroll_excludes_the_premium_part_of_double_time_and_counts_an_officer_at_the_flat_amount():
    ev = _gl(); p = {'id': '1', 'gl_kind': 'executive_officer'}
    rows = [{'gross': D('9000.00'), 'ot_pay': D('0.00'), 'bonus': D('0.00')}]
    flat = PACK.one('rule_parameters', dt.date(2025, 6, 1), rule_id='gl_flat_amount_executive_officer')['value']
    assert ev.gl_payroll_amount(p, rows) == m(D(str(flat)))
    emp = {'id': '2'}; rows = [{'gross': D('1000.00'), 'ot_pay': D('300.00'), 'bonus': D('0.00')}, {'gross': D('600.00'), 'ot_pay': D('0.00'), 'bonus': D('600.00'), 'component': 'double_time'}]
    divisor = D(str(PACK.one('rule_parameters', dt.date(2025, 6, 1), rule_id='overtime_premium_divisor')['value'])); dd = D(str(PACK.one('overtime_rules', dt.date(2025, 6, 1), state='ALL', rule_id='double_time_divisor')['value']))
    assert ev.gl_payroll_amount(emp, rows) == m(D('1600.00') - m(D('300.00') / divisor + D('600.00') / dd))
