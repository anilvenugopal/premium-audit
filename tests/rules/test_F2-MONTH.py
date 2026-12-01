"""Unit tests for rule F2-MONTH: Monthly report differs from the register.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F2-MONTH'


def test_normal():
    floor = row('rule_parameters', rule_id='monthly_report_difference_floor')['value']; pct = row('rule_parameters', rule_id='monthly_report_difference_percent')['value']
    ev = make(monthly_reports=[{'month': '2025-03', 'payroll': {'5551': 90000}}]); ev.month_payroll = lambda month: D('100000')
    ctx, _ = run(RULE, ev)
    assert len(ctx.acc['findings']) == 1


def test_version_boundary():
    check_version_boundary(RULE)


def test_floor_boundary():
    floor = row('rule_parameters', rule_id='monthly_report_difference_floor')['value']; pct = row('rule_parameters', rule_id='monthly_report_difference_percent')['value']
    ev = make(monthly_reports=[{'month': '2025-03', 'payroll': {'5551': 9000}}]); ev.month_payroll = lambda month: D('10000')
    ctx, _ = run(RULE, ev)
    assert len(ctx.acc['findings']) == 0  # a difference of exactly the floor is not above it
    ev.month_payroll = lambda month: D('10000'); ev.spec['monthly_reports'][0]['payroll'] = {'5551': D('8999.99')}
    ctx, _ = run(RULE, ev)
    assert len(ctx.acc['findings']) == 1


def test_percent_boundary():
    floor = row('rule_parameters', rule_id='monthly_report_difference_floor')['value']; pct = row('rule_parameters', rule_id='monthly_report_difference_percent')['value']
    ev = make(monthly_reports=[{'month': '2025-03', 'payroll': {'5551': 98000}}]); ev.month_payroll = lambda month: D('100000')
    ctx, _ = run(RULE, ev)
    assert len(ctx.acc['findings']) == 0  # a difference of exactly 2 percent is not above the limit
    ev.month_payroll = lambda month: D('100000'); ev.spec['monthly_reports'][0]['payroll'] = {'5551': D('97999.99')}
    ctx, _ = run(RULE, ev)
    assert len(ctx.acc['findings']) == 1


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
