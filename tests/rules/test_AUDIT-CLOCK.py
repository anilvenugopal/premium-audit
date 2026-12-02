"""Unit tests for rule AUDIT-CLOCK: Audit and notice deadlines.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'AUDIT-CLOCK'

KW = dict(state='NY')
CK = lambda **k: {'state': 'NY', 'policy_end': '2026-02-28', 'audit_completed_on': '2026-08-01', **k}
LA = dict(state='LA', on=dt.date(2025, 7, 1))


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, clock=CK())
    c = ctx.acc['collectability']; assert c['collectable'] == 'yes' and c['completed_on_time'] is True and c['audit_deadline'] == '2026-08-27' and entry['output']['collectable'] == 'yes'


def test_late_audit_is_refund_only():
    ev = make(**KW); ctx, _ = run(RULE, ev, clock=CK(audit_completed_on='2026-09-15'))
    assert ctx.acc['collectability']['collectable'] == 'refund_only' and ctx.acc['collectability']['completed_on_time'] is False


def test_notice_after_the_deadline_is_refund_only():
    ev = make(**LA); ctx, _ = run(RULE, ev, clock=CK(state='LA', notice_given_on='2026-09-01'))
    c = ctx.acc['collectability']; assert c['notice_deadline'] == '2026-10-30' and c['collectable'] == 'yes'
    ctx2, _ = run(RULE, make(**LA), clock=CK(state='LA', notice_given_on='2026-11-15'))[0], None
    assert ctx2.acc['collectability']['collectable'] == 'refund_only'


def test_no_notice_is_refund_only():
    ev = make(**LA); ctx, _ = run(RULE, ev, clock=CK(state='LA'))
    assert ctx.acc['collectability']['notice_given'] is False and ctx.acc['collectability']['collectable'] == 'refund_only'


def test_audit_after_the_lookback_limit_is_not_collectable():
    ev = make(**LA); ctx, _ = run(RULE, ev, clock=CK(state='LA', audit_completed_on='2029-06-01', notice_given_on='2029-06-10'))
    assert ctx.acc['collectability']['collectable'] == 'no' and ctx.acc['collectability']['lookback_limit'] == '2029-02-28'


def test_assigned_risk_row_is_used():
    ev = make(state='GA'); ctx, _ = run(RULE, ev, clock=CK(state='GA', assigned_risk=True, audit_completed_on='2026-06-15'))
    assert ctx.acc['collectability']['audit_deadline'] == '2026-05-29' and ctx.acc['collectability']['collectable'] == 'refund_only'
    ctx2, _ = run(RULE, make(state='GA'), clock=CK(state='GA', audit_completed_on='2026-06-15'))
    assert ctx2.acc['collectability']['audit_deadline'] is None


def test_state_without_a_deadline_is_collectable():
    ev = make(state='TN'); ctx, _ = run(RULE, ev, clock=CK(state='TN'))
    assert ctx.acc['collectability']['collectable'] == 'yes'


def test_deadlines_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, clock=CK())
    assert any(p['table'] == 'audit_clock' and p['key']['state'] == 'NY' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
