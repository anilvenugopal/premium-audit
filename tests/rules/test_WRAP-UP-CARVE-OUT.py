"""Unit tests for rule WRAP-UP-CARVE-OUT: Wrap-up project carve-out.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'WRAP-UP-CARVE-OUT'

KW = dict(state='GA')
JS = lambda **k: {'jobsite_id': 'J1', 'name': 'Harbor tower', 'state': 'GA', 'class_code': '5551', 'period_start': '2025-04-01', 'period_end': '2025-09-30', 'payroll': '40000.00', 'subcontract_cost': '15000.00', 'project_payroll_records': True,
                  'wrap_up': {'program': 'ocip', 'enrolled_from': '2025-03-01', 'enrolled_to': '2025-12-31', 'certificate': True}, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, jobsites=[JS()])
    assert [a['amount'] for a in ctx.acc['adjustments']] == [D('-40000.00'), D('-15000.00')] and entry['output']['removed'] == '55000.00'


def test_no_certificate_keeps_the_project_in():
    ev = make(**KW); ctx, _ = run(RULE, ev, jobsites=[JS(wrap_up={'program': 'ocip', 'enrolled_from': '2025-03-01', 'enrolled_to': '2025-12-31', 'certificate': False})])
    assert not ctx.acc['adjustments'] and ctx.acc['wrap_up_included'][0]['reason'] == 'No certificate for the period'


def test_certificate_does_not_cover_the_period():
    ev = make(**KW); ctx, _ = run(RULE, ev, jobsites=[JS(period_end='2026-02-28')])
    assert not ctx.acc['adjustments'] and ctx.acc['wrap_up_included']


def test_no_project_records_keeps_the_project_in():
    ev = make(**KW); ctx, _ = run(RULE, ev, jobsites=[JS(project_payroll_records=False)])
    assert not ctx.acc['adjustments'] and ctx.acc['wrap_up_included'][0]['reason'] == 'No project payroll records'


def test_project_without_a_wrap_up_is_ignored():
    ev = make(**KW); ctx, entry = run(RULE, ev, jobsites=[JS(wrap_up=None)])
    assert not ctx.acc['adjustments'] and not ctx.acc.get('wrap_up_included') and entry['output']['removed'] == '0.00'

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
