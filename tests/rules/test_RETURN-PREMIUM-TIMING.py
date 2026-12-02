"""Unit tests for rule RETURN-PREMIUM-TIMING: Deadline to return premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'RETURN-PREMIUM-TIMING'

KW = dict(state='CA')
days = lambda: int(PACK.one('audit_clock', ON, state='CA')['refund_deadline_business_days'])


def expected(start, n):
    d = start
    while n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5: n -= 1
    return d


def test_normal():
    ev = make(**KW); _, entry = run(RULE, ev, refund={'state': 'CA', 'audit_completed_on': '2026-03-02'})
    assert entry['output']['refund_deadline'] == expected(dt.date(2026, 3, 2), days()).isoformat() and entry['output']['business_days'] == days()


def test_over_a_weekend():
    ev = make(**KW); _, entry = run(RULE, ev, refund={'state': 'CA', 'audit_completed_on': '2026-03-06'})
    assert dt.date.fromisoformat(entry['output']['refund_deadline']).weekday() < 5


def test_state_without_a_deadline_goes_to_review():
    ev = make(state='GA'); ctx, entry = run(RULE, ev, refund={'state': 'GA', 'audit_completed_on': '2026-03-02'})
    assert 'refund_deadline' not in entry['output'] and ctx.acc['review_items'][0]['item_id'] == 'RV-RETURN-PREMIUM-TIMING-GA'


def test_deadline_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, refund={'state': 'CA', 'audit_completed_on': '2026-03-02'})
    assert any(p['table'] == 'audit_clock' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
