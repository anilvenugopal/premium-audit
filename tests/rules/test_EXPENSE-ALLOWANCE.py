"""Unit tests for rule EXPENSE-ALLOWANCE: Expense allowances and per diem.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'EXPENSE-ALLOWANCE'

KW = dict(state='GA')
EX = lambda **k: {'state': 'GA', 'class_code': '5551', 'amount': '1000.00', 'documented': False, 'overnight_days': 10, 'period': '2025-Q2', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, expenses=[EX(documented=True)])
    assert ctx.acc['adjustments'][0]['amount'] == D('-1000.00') and entry['output']['excluded'] == '1000.00'


def test_daily_cap_applies():
    cap = row('expense_allowance', state='ALL')['per_day_undocumented']
    ev = make(**KW); ctx, _ = run(RULE, ev, expenses=[EX()])
    assert ctx.acc['adjustments'][0]['amount'] == -(10 * cap)


def test_substantiated_only_state():
    ev = make(state='PA'); ctx, _ = run(RULE, ev, expenses=[EX(state='PA')])
    assert not ctx.acc['adjustments'] and not ctx.acc['review_items']


def test_open_state_goes_to_review():
    ev = make(state='TX'); ctx, _ = run(RULE, ev, expenses=[EX(state='TX')])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-EXPENSE-ALLOWANCE-TX-2025-Q2'


def test_documented_expense_is_excluded():
    ev = make(state='PA'); ctx, _ = run(RULE, ev, expenses=[EX(state='PA', documented=True, amount='250.00')])
    assert ctx.acc['adjustments'][0]['amount'] == D('-250.00')

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
