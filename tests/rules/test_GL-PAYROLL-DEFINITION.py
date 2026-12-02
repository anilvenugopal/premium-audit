"""Unit tests for rule GL-PAYROLL-DEFINITION: General liability payroll.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GL-PAYROLL-DEFINITION'

KW = dict(cls=E.GLEvaluation, state='MO', carrier='Prairie Shield Casualty Company', on=dt.date(2025, 6, 1))
EM = lambda gross, ot='0': {'kind': 'employee', 'gross': gross, 'overtime_premium': ot}
flat = lambda kind: D(PACK.one('rule_parameters', dt.date(2025, 6, 1), rule_id=f'gl_flat_amount_{kind}')['value'])
SL = lambda sub, prem, state='MO': {'subline': sub, 'state': state, 'class_code': '10100', 'premium': prem}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, payroll=[EM('50000.00', '4000.00'), EM('30000.00')])
    assert entry['output']['payroll'] == '76000.00' and ctx.acc['gl_payroll'][0]['payroll'] == D('76000.00')


def test_officer_counts_at_the_flat_amount():
    ev = make(**KW); _, entry = run(RULE, ev, payroll=[{'kind': 'executive_officer', 'gross': '200000.00'}])
    assert D(entry['output']['payroll']) == flat('executive_officer').quantize(D('0.01'))


def test_partner_for_part_of_the_year():
    weeks = D(PACK.one('rule_parameters', dt.date(2025, 6, 1), rule_id='weeks_per_year')['value'])
    ev = make(**KW); _, entry = run(RULE, ev, payroll=[{'kind': 'partner', 'gross': '0', 'weeks_served': 26}])
    assert D(entry['output']['payroll']) == (flat('partner') * 26 / weeks).quantize(D('0.01'))


def test_minimum_premium_applies_to_each_subline():
    mn = PACK.one('carrier_rating_values', dt.date(2025, 6, 1), carrier='Prairie Shield Casualty Company', state='MO', item='gl_minimum_premium')['value']
    ev = make(**KW); ctx, entry = run(RULE, ev, payroll=[EM('1000')], sublines=[SL('premises_operations', '300.00'), SL('products_completed_operations', '100.00')])
    assert [c['amount'] for c in ctx.acc['charges']] == [mn - D('300.00'), mn - D('100.00')] and entry['output']['minimum_added'] == format(2 * mn - D('400.00'), '.2f')


def test_minimum_premium_not_needed_above_the_minimum():
    ev = make(**KW); ctx, entry = run(RULE, ev, payroll=[EM('1000')], sublines=[SL('premises_operations', '9000.00')])
    assert not ctx.acc.get('charges') and entry['output']['minimum_added'] == '0.00'


def test_carrier_without_a_minimum_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, payroll=[EM('1000')], sublines=[SL('premises_operations', '100.00', state='ZZ')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-GL-PAYROLL-DEFINITION-ZZ-premises_operations'


def test_amounts_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, payroll=[{'kind': 'sole_proprietor', 'gross': '0'}])
    assert any(p['key']['rule_id'] == 'gl_flat_amount_sole_proprietor' for p in entry['parameters'] if p['table'] == 'rule_parameters')

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('charges', 'gl_sales', 'gl_exposure', 'gl_payroll'))
