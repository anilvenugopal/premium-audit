"""Unit tests for rule DIVISION-OF-PAYROLL: Division of the pay of an employee reported in several classes.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'DIVISION-OF-PAYROLL'

KW = dict(state='GA')
EMP = lambda **k: {'employee_id': 'W1', 'state': 'GA', 'time_records': True, 'reported_pay': {'5551': '2000.00', '8292': '2000.00'}, 'hours': {'5551': 30, '8292': 10}, **k}
MOVES = lambda ctx: [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']]


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, employees=[EMP()])
    assert MOVES(ctx) == [('5551', D('1000.00')), ('8292', D('-1000.00'))] and entry['output']['moved'] == '4000.00'


def test_the_last_class_takes_the_rounding_remainder():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(reported_pay={'5551': '1000.00', '8292': '1000.01'}, hours={'5551': 1, '8292': 2})])
    assert sum((a['amount'] for a in ctx.acc['adjustments']), D(0)) == D('0.00')


def test_no_time_records_highest_rated_class():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(time_records=False)])
    assert MOVES(ctx) == [('5551', D('2000.00')), ('8292', D('-2000.00'))]


def test_hours_in_one_class_only_move_all_pay_there():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(hours={'5551': 0, '8292': 40})])
    assert MOVES(ctx) == [('5551', D('-2000.00')), ('8292', D('2000.00'))]


def test_no_hours_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(hours={})])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'].endswith('W1-hours')


def test_missing_loss_cost_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(time_records=False, reported_pay={'5551': '2000.00', '9999': '2000.00'})])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'].endswith('W1-rate')


def test_an_employee_in_one_class_is_left_alone():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(reported_pay={'5551': '4000.00'})])
    assert not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_loss_costs_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, employees=[EMP(time_records=False)])
    assert any(p['table'] == 'loss_costs' for p in entry['parameters'])


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
