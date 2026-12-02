"""Unit tests for rule ZERO-EXPOSURE: No exposure in any class.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'ZERO-EXPOSURE'

KW = dict(state='GA')
CL = lambda *ex, state='GA': [{'state': state, 'class_code': str(5551 + i), 'exposure': e} for i, e in enumerate(ex)]


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=CL(0, '0.00'))
    assert entry['output']['outcome'] == 'complete_zero_exposure' and ctx.acc['outcome_override']['code'] == 'complete_zero_exposure'


def test_some_exposure_is_not_zero_exposure():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=CL(0, 1000))
    assert not ctx.acc.get('outcome_override') and 'outcome' not in entry['output']


def test_no_classes_is_not_zero_exposure():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[])
    assert not ctx.acc.get('outcome_override')


def test_state_without_a_minimum_step_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=CL(0, state='ZZ'))
    assert not ctx.acc.get('outcome_override') and ctx.acc['review_items'][0]['item_id'] == 'RV-ZERO-EXPOSURE-ZZ'


def test_step_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, classes=CL(0))
    assert any(p['table'] == 'premium_algorithm' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
