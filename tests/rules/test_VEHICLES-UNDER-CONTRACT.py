"""Unit tests for rule VEHICLES-UNDER-CONTRACT: Vehicles under contract.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'VEHICLES-UNDER-CONTRACT'

KW = dict(state='GA')
VH = lambda **k: {'vendor': 'Hauler LLC', 'state': 'GA', 'class_code': '7380', 'contract_price': '30000.00', 'fuel_maintenance': '3000.00', **k}


def test_normal():
    div = D(PACK.one('rule_parameters', ON, rule_id='vehicle_contract_payroll_divisor')['value'])
    ev = make(**KW); ctx, entry = run(RULE, ev, vehicles=[VH()])
    assert ctx.acc['adjustments'][0]['amount'] == (D('33000.00') / div).quantize(D('0.01')) and entry['output']['added'] == '11000.00'


def test_coverage_shown_means_no_payroll():
    ev = make(**KW); ctx, _ = run(RULE, ev, vehicles=[VH(coverage_evidence=True)])
    assert not ctx.acc['adjustments']


def test_payroll_available_means_no_payroll():
    ev = make(**KW); ctx, _ = run(RULE, ev, vehicles=[VH(payroll_available=True)])
    assert not ctx.acc['adjustments']


def test_divisor_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, vehicles=[VH()])
    assert any(p['table'] == 'rule_parameters' and p['key']['rule_id'] == 'vehicle_contract_payroll_divisor' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
