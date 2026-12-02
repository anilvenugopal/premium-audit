"""Unit tests for rule OFFICER-EDGE-CASES: Officer limits for part years, unpaid officers and several corporations.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OFFICER-EDGE-CASES'

KW = dict(state='GA')
OF = lambda **k: {'officer_id': 'O1', 'state': 'GA', 'owner_type': 'executive_officer', 'class_code': '8810', 'weeks_served': 52, 'payments': [{'entity': 'E1', 'amount': '500000.00'}], **k}


def test_normal():
    lim = row('officer_limits', state='GA', owner_type='executive_officer')
    ev = make(**KW); ctx, entry = run(RULE, ev, officers=[OF()])
    assert ctx.acc['adjustments'][0]['amount'] == (lim['weekly_maximum'] * 52).quantize(D('0.01')) - D('500000.00')


def test_unpaid_officer_at_minimum():
    lim = row('officer_limits', state='GA', owner_type='executive_officer')
    ev = make(**KW); ctx, _ = run(RULE, ev, officers=[OF(unpaid=True, payments=[])])
    assert ctx.acc['adjustments'][0]['amount'] == (lim['weekly_minimum'] * 52).quantize(D('0.01'))


def test_several_corporations_added_up():
    lim = row('officer_limits', state='GA', owner_type='executive_officer')
    ev = make(**KW); ctx, _ = run(RULE, ev, officers=[OF(payments=[{'entity': 'E1', 'amount': '150000.00'}, {'entity': 'E2', 'amount': '150000.00'}])])
    cap = (lim['weekly_maximum'] * 52).quantize(D('0.01'))
    assert ctx.acc['adjustments'][0]['amount'] == cap - D('300000.00')


def test_part_year_limits():
    lim = row('officer_limits', state='GA', owner_type='executive_officer'); wy = row('rule_parameters', rule_id='weeks_per_year')['value']
    ev = make(**KW); ctx, _ = run(RULE, ev, officers=[OF(weeks_served=26)])
    assert ctx.acc['adjustments'][0]['amount'] == (lim['weekly_maximum'] * 26).quantize(D('0.01')) - D('500000.00')


def test_partner_flat_amount():
    flat = row('officer_limits', state='GA', owner_type='partner')['annual_payroll']; wy = row('rule_parameters', rule_id='weeks_per_year')['value']
    ev = make(**KW); ctx, _ = run(RULE, ev, officers=[OF(owner_type='partner', weeks_served=52, payments=[{'entity': 'E1', 'amount': '10000.00'}])])
    assert ctx.acc['adjustments'][0]['amount'] == (flat * 52 / wy).quantize(D('0.01')) - D('10000.00')


def test_limits_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, officers=[OF()])
    assert {'table': 'officer_limits', 'key': {'state': 'GA', 'owner_type': 'executive_officer', 'effective_from': '2025-03-01'}} in entry['parameters']

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
