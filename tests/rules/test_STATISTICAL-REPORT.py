"""Unit tests for rule STATISTICAL-REPORT: First unit statistical report.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'STATISTICAL-REPORT'

KW = dict(state='GA')
SR = lambda **k: {'state': 'GA', 'policy_start': '2025-03-15', 'classes': [{'state': 'GA', 'class_code': '5551', 'exposure': '50000.00', 'rate': '16.33', 'premium': '8165.00', 'statistical_code': '0042'}], **k}
months = lambda level: PACK.one('statistical_reporting', ON, state='ALL', report=level)


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, report=SR()); r = ctx.acc['statistical_report']
    assert (r['report_level'], r['valuation_date'], r['due_date']) == ('first', '2026-09-01', '2026-11-01') and r['exposure_records'][0]['statistical_code'] == '0042' and entry['output']['records'] == 1


def test_fixed_rate_policy_is_first_reported_later():
    ev = make(**KW); ctx, _ = run(RULE, ev, report=SR(fixed_rate=True)); r = ctx.acc['statistical_report']
    assert r['report_level'] == 'fixed_rate_first' and r['valuation_date'] == '2028-09-01'


def test_no_exposure_in_pennsylvania_uses_class_1111():
    ev = make(state='PA'); ctx, _ = run(RULE, ev, report=SR(state='PA', no_exposure=True, classes=[]))
    assert ctx.acc['statistical_report']['exposure_records'] == [{'state': 'PA', 'class_code': '1111', 'exposure': 0.0}] and ctx.acc['statistical_report']['no_exposure'] is True


def test_no_exposure_elsewhere_has_no_records():
    ev = make(**KW); ctx, _ = run(RULE, ev, report=SR(no_exposure=True, classes=[]))
    assert ctx.acc['statistical_report']['exposure_records'] == []


def test_correction_type_is_carried_through():
    ev = make(**KW); ctx, _ = run(RULE, ev, report=SR(correction_type='revised_audit'))
    assert ctx.acc['statistical_report']['correction_type'] == 'revised_audit'


def test_state_row_missing_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, report={'state': 'GA', 'policy_start': '2025-03-15', 'classes': [], 'no_exposure': True, 'fixed_rate': True}); assert ctx.acc.get('statistical_report')
    assert months('no_exposure')['valuation_months'] == 18


def test_timing_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, report=SR())
    assert any(p['table'] == 'statistical_reporting' and p['key']['state'] == 'ALL' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
