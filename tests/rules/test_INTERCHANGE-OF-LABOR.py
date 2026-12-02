"""Unit tests for rule INTERCHANGE-OF-LABOR: Interchange of labor between classes.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'INTERCHANGE-OF-LABOR'

KW = dict(state='GA')
EMP = lambda **k: {'employee_id': 'W1', 'state': 'GA', 'business': 'construction', 'time_records': True, 'pay': '4000.00', 'reported_class': '5551', 'hours': {'5551': 30, '8292': 10}, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, employees=[EMP()])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('5551', D('-1000.00')), ('8292', D('1000.00'))] and entry['output']['moved'] == '4000.00'


def test_no_time_records_highest_rated_class():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(time_records=False, reported_class='8292')])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8292', D('-4000.00')), ('5551', D('4000.00'))]


def test_business_not_allowed_by_scope():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(business='retail', reported_class='8292')])
    assert ctx.acc['adjustments'][1]['class_code'] == '5551'


def test_missing_loss_cost_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(time_records=False, hours={'5551': 10, '9999': 10})])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'].endswith('W1-rate')


def test_scope_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, employees=[EMP()])
    assert any(p['table'] == 'classification_rules' and p['key']['rule_id'] == 'interchange_of_labor_scope' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
