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
