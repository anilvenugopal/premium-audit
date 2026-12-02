"""Unit tests for rule AUDIT-PERIOD: Audit period.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'AUDIT-PERIOD'

KW = dict(state='GA')
P = lambda frm, to: {'policy_start': '2025-03-01', 'policy_end': '2026-03-01', 'audit_from': frm, 'audit_to': to}
tol = lambda: int(PACK.one('date_rules', ON, rule_id='audit_period_tolerance_days')['value'])


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, period=P('2025-03-10', '2026-02-20'))
    assert ctx.acc['audit_period'] == {'from': '2025-03-10', 'to': '2026-02-20'} and entry['output']['used'] == 'audit' and not ctx.acc.get('dq')


def test_period_outside_the_tolerance_uses_the_policy_period():
    ev = make(**KW); ctx, entry = run(RULE, ev, period=P('2025-06-01', '2026-03-01'))
    assert ctx.acc['audit_period'] == {'from': '2025-03-01', 'to': '2026-03-01'} and entry['output']['used'] == 'policy'
    assert ctx.acc['dq'][0]['rule'] == 2 and ctx.acc['dq'][0]['affects_premium'] is True


def test_exactly_at_the_tolerance():
    start = dt.date(2025, 3, 1) + dt.timedelta(days=tol()); ev = make(**KW); ctx, _ = run(RULE, ev, period=P(start.isoformat(), '2026-03-01'))
    assert ctx.acc['audit_period']['from'] == start.isoformat()


def test_one_end_outside_the_tolerance():
    over = dt.date(2026, 3, 1) + dt.timedelta(days=tol() + 1); ev = make(**KW); ctx, _ = run(RULE, ev, period=P('2025-03-01', over.isoformat()))
    assert ctx.acc['audit_period']['to'] == '2026-03-01' and ctx.acc['dq']


def test_tolerance_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, period=P('2025-03-01', '2026-03-01'))
    assert any(p['table'] == 'date_rules' and p['key']['rule_id'] == 'audit_period_tolerance_days' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
