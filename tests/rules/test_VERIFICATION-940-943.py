"""Unit tests for rule VERIFICATION-940-943: Verification against Forms 940 and 943.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'VERIFICATION-940-943'

KW = dict(state='GA')
VF = lambda **k: {'form': '940', 'year': '2025', 'audited_payroll': '500000.00', 'form_total': '499500.00', **k}
floor = lambda: PACK.one('rule_parameters', ON, rule_id='federal_form_difference_floor')['value']
pct = lambda: PACK.one('rule_parameters', ON, rule_id='federal_form_difference_percent')['value']


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, verifications=[VF()])
    assert ctx.acc['reconciliations'][0]['within'] is True and entry['output']['over_tolerance'] == 0


def test_difference_over_the_tolerance_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, verifications=[VF(audited_payroll='560000.00')])
    assert entry['output']['over_tolerance'] == 1 and ctx.acc['review_items'][0]['item_id'] == 'RV-VERIFICATION-940-943-940-2025'


def test_form_943_for_farm_payroll():
    ev = make(**KW); ctx, _ = run(RULE, ev, verifications=[VF(form='943', audited_payroll='80000.00', form_total='80000.00')])
    assert ctx.acc['reconciliations'][0]['form'] == '943'


def test_percentage_tolerance_for_a_large_form():
    big = D('1000000.00'); allowed = big * pct() / 100; assert allowed > floor()
    ev = make(**KW); ctx, _ = run(RULE, ev, verifications=[VF(form_total='1000000.00', audited_payroll=str(big + allowed))])
    assert ctx.acc['reconciliations'][0]['within'] is True


def test_tolerance_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, verifications=[VF()])
    assert {p['key']['rule_id'] for p in entry['parameters'] if p['table'] == 'rule_parameters'} == {'federal_form_difference_floor', 'federal_form_difference_percent'}

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
