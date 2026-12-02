"""Unit tests for rule CANCELLATION-METHOD: Pro rata or short rate cancellation.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'CANCELLATION-METHOD'

KW = dict(state='GA')
CN = lambda **k: {'state': 'GA', 'cancelled_by': 'carrier', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, cancellation=CN())
    assert ctx.acc['cancellation']['method'] == 'pro_rata' and entry['output']['reason'] == 'carrier_cancels' and not ctx.acc['review_items']


def test_insured_cancels_goes_to_short_rate_and_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, cancellation=CN(cancelled_by='insured'))
    assert ctx.acc['cancellation']['method'] == 'short_rate' and ctx.acc['review_items'][0]['item_id'] == 'RV-CANCELLATION-METHOD-GA-short-rate'


def test_alaska_pro_rata_with_a_fee_limit():
    ev = make(state='AK'); ctx, _ = run(RULE, ev, cancellation=CN(state='AK', cancelled_by='insured'))
    assert ctx.acc['cancellation']['method'] == 'pro_rata' and ctx.acc['cancellation']['fee_percent_maximum'] == D('7.5')


def test_north_carolina_expense_constant_minimum():
    ev = make(state='NC'); ctx, _ = run(RULE, ev, cancellation=CN(state='NC'))
    assert ctx.acc['cancellation']['expense_constant_minimum'] == D('15.00')


def test_pro_rata_endorsement():
    ev = make(**KW); ctx, _ = run(RULE, ev, cancellation=CN(cancelled_by='insured', pro_rata_endorsement=True))
    assert ctx.acc['cancellation']['method'] == 'pro_rata'


def test_retires_from_business():
    ev = make(**KW); ctx, _ = run(RULE, ev, cancellation=CN(cancelled_by='insured', reason='retires_from_business'))
    assert ctx.acc['cancellation']['method'] == 'pro_rata'


def test_california_short_rate_table():
    ev = make(state='CA'); ctx, _ = run(RULE, ev, cancellation=CN(state='CA', cancelled_by='insured'))
    assert ctx.acc['cancellation']['short_rate_table'] == 'california_short_rate_table'

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
