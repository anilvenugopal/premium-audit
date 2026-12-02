"""Unit tests for rule NONCOMPLIANCE-BY-STATE: Audit noncompliance charge by state.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'NONCOMPLIANCE-BY-STATE'

KW = dict(state='GA')
NC = lambda **k: {'state': 'GA', 'estimated_premium': '30000.00', 'estimated_payroll': '1000000.00', 'audit_cost': '800.00', 'endorsement_at_inception': True, 'attempts': 2, **k}


def test_normal():
    f = PACK.one('noncompliance', ON, state='ALL')['factor']; ev = make(**KW); ctx, entry = run(RULE, ev, noncompliance=NC())
    assert ctx.acc['noncompliance']['amount'] == D('30000.00') * f and ctx.acc['noncompliance']['conditions_met'] is True and entry['output']['method'] == 'multiple_of_premium'


def test_endorsement_missing_means_no_charge():
    ev = make(**KW); ctx, _ = run(RULE, ev, noncompliance=NC(endorsement_at_inception=False))
    assert ctx.acc['noncompliance']['amount'] == 0 and ctx.acc['noncompliance']['conditions_met'] is False


def test_one_attempt_is_not_enough():
    ev = make(**KW); ctx, _ = run(RULE, ev, noncompliance=NC(attempts=1))
    assert ctx.acc['noncompliance']['conditions_met'] is False


def test_multiple_of_payroll_state():
    ev = make(state='SC'); ctx, _ = run(RULE, ev, noncompliance=NC(state='SC'))
    assert ctx.acc['noncompliance']['method'] == 'multiple_of_payroll' and ctx.acc['noncompliance']['amount'] == D('3000000.00')


def test_audit_cost_state():
    ev = make(state='CA'); ctx, _ = run(RULE, ev, noncompliance=NC(state='CA'))
    assert ctx.acc['noncompliance']['amount'] == D('800.00')


def test_basis_missing_goes_to_review():
    ev = make(state='SC'); ctx, _ = run(RULE, ev, noncompliance=NC(state='SC', estimated_payroll=None))
    assert not ctx.acc.get('noncompliance') and ctx.acc['review_items'][0]['item_id'] == 'RV-NONCOMPLIANCE-BY-STATE-SC-multiple_of_payroll'


def test_state_row_overrides_the_countrywide_row():
    ev = make(state='NC'); ctx, _ = run(RULE, ev, noncompliance=NC(state='NC'))
    assert ctx.acc['noncompliance']['factor'] == 3 and ctx.acc['noncompliance']['amount'] == D('90000.00')


def test_method_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, noncompliance=NC())
    assert any(p['table'] == 'noncompliance' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
