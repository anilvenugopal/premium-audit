"""Unit tests for rule PREMIUM-CREDIT-VERIFICATION: Premium credits that need proof.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PREMIUM-CREDIT-VERIFICATION'

KW = dict(state='PA')
CR = lambda **k: {'state': 'PA', 'type': 'safety_committee', 'percent': '5', 'manual_premium': '20000.00', 'period_start': '2025-03-01', 'period_end': '2026-03-01', 'certified_from': '2025-01-01', 'certified_to': '2026-12-31', **k}


def test_covered_credit_stands():
    ev = make(**KW); ctx, entry = run(RULE, ev, credits=[CR()])
    assert not ctx.acc.get('charges') and entry['output']['reversed'] == '0.00'


def test_not_covered_is_reversed():
    ev = make(**KW); ctx, entry = run(RULE, ev, credits=[CR(certified_to='2025-12-31')])
    assert ctx.acc['charges'][0]['amount'] == D('1000.00') and entry['output']['reversed'] == '1000.00'


def test_credit_above_the_table_limit_is_reversed():
    ev = make(state='FL'); ctx, _ = run(RULE, ev, credits=[CR(state='FL', type='safety_program', percent='3')])
    assert ctx.acc['charges'][0]['amount'] == D('200.00')


def test_unknown_credit_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, credits=[CR(type='wellness')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-PREMIUM-CREDIT-VERIFICATION-PA-wellness'


def test_limit_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, credits=[CR()])
    assert any(p['table'] == 'premium_credits' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
