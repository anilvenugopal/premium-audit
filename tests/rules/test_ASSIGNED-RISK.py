"""Unit tests for rule ASSIGNED-RISK: Assigned risk policies.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'ASSIGNED-RISK'

KW = dict(state='GA')
AR = lambda **k: {'state': 'GA', 'policy_end': '2026-02-28', 'audit_completed_on': '2026-05-01', **k}


def test_normal():
    ev = make(**KW); _, entry = run(RULE, ev, assigned=AR())
    assert entry['output']['deadline'] == '2026-05-29' and entry['output']['on_time'] is True


def test_audit_after_the_deadline():
    ev = make(**KW); _, entry = run(RULE, ev, assigned=AR(audit_completed_on='2026-06-15'))
    assert entry['output']['on_time'] is False


def test_surcharge_factor_is_applied():
    ev = make(**KW); ctx, _ = run(RULE, ev, assigned=AR(surcharge_factor='1.10', premium='10000.00'))
    assert ctx.acc['charges'][0]['amount'] == D('1000.00')


def test_state_without_a_deadline_goes_to_review():
    ev = make(state='TN'); ctx, _ = run(RULE, ev, assigned=AR(state='TN'))
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-ASSIGNED-RISK-TN-clock'


def test_loss_sensitive_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, assigned=AR(loss_sensitive=True))
    assert any(i['item_id'].endswith('loss-sensitive') for i in ctx.acc['review_items'])


def test_deadline_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, assigned=AR())
    assert any(p['table'] == 'audit_clock' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
