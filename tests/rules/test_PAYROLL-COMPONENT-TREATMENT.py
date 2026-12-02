"""Unit tests for rule PAYROLL-COMPONENT-TREATMENT: Treatment of each pay component.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PAYROLL-COMPONENT-TREATMENT'

KW = dict(state='GA')

def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, components=[{'component': 'commission', 'state': 'GA', 'class_code': '5551', 'amount': '1000.00'}, {'component': 'group_insurance', 'state': 'GA', 'class_code': '5551', 'amount': '500.00'}])
    assert [a['amount'] for a in ctx.acc['adjustments']] == [D('-500.00')]
    assert entry['output']['excluded'] == '500.00' and entry['output']['kept'] == '1000.00'


def test_excluded_component_leaves_payroll():
    ev = make(**KW); ctx, _ = run(RULE, ev, components=[{'component': 'military_pay', 'state': 'GA', 'class_code': '5551', 'amount': '250.00'}])
    assert ctx.acc['adjustments'][0]['amount'] == D('-250.00') and ctx.acc['adjustments'][0]['class_code'] == '5551'


def test_state_row_overrides_all_states():
    gen = row('payroll_rules', state='ALL', rule_id='store_certificate_included')['value']
    ev = make(state='AZ'); ctx, _ = run(RULE, ev, components=[{'component': 'store_certificate', 'state': 'AZ', 'class_code': '5551', 'amount': '400.00'}])
    assert gen == 'true' and ctx.acc['adjustments'][0]['amount'] == D('-400.00')


def test_severance_by_detail():
    ev = make(**KW); ctx, _ = run(RULE, ev, components=[{'component': 'severance', 'state': 'GA', 'amount': '900.00', 'detail': 'time_worked'}, {'component': 'severance', 'state': 'GA', 'amount': '2000.00', 'detail': 'release_payment'}])
    assert [a['amount'] for a in ctx.acc['adjustments']] == [D('-2000.00')]


def test_perquisite_needs_detail():
    ev = make(**KW); ctx, _ = run(RULE, ev, components=[{'component': 'perquisite', 'state': 'GA', 'amount': '300.00'}])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-PAYROLL-COMPONENT-TREATMENT-GA-perquisite'


def test_unsettled_component_goes_to_review():
    ev = make(state='KS'); ctx, entry = run(RULE, ev, components=[{'component': 'holiday_vacation_sick', 'state': 'KS', 'amount': '700.00'}])
    assert not ctx.acc['adjustments'] and entry['output']['held'] == 1 and ctx.acc['review_items'][0]['who_confirms'] == 'auditor'


def test_per_diem_is_left_alone():
    ev = make(**KW); ctx, entry = run(RULE, ev, components=[{'component': 'per_diem', 'state': 'GA', 'amount': '600.00', 'detail': 'overnight_undocumented'}])
    assert not ctx.acc['adjustments'] and entry['output']['kept'] == '0.00'


def test_table_row_is_read():
    ev = make(**KW); _, entry = run(RULE, ev, components=[{'component': 'commission', 'state': 'GA', 'amount': '10.00'}])
    assert {'table': 'payroll_rules', 'key': {'state': 'ALL', 'rule_id': 'commission_included', 'effective_from': '2024-01-01'}} in entry['parameters']

def test_included_component_missing_from_payroll_is_added():
    ev = make(**KW); ctx, entry = run(RULE, ev, components=[{'component': 'store_certificate', 'state': 'GA', 'class_code': '5551', 'amount': '400.00', 'in_payroll': False}])
    assert [a['amount'] for a in ctx.acc['adjustments']] == [D('400.00')] and entry['output']['added'] == '400.00'


def test_excluded_component_missing_from_payroll_changes_nothing():
    ev = make(**KW); ctx, entry = run(RULE, ev, components=[{'component': 'military_pay', 'state': 'GA', 'class_code': '5551', 'amount': '250.00', 'in_payroll': False}])
    assert not ctx.acc.get('adjustments') and entry['output']['excluded'] == '0.00'


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
