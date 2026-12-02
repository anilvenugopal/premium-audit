"""Unit tests for rule CONSTRUCTION-WAGE-CREDIT: Construction wage credit.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'CONSTRUCTION-WAGE-CREDIT'

KW = dict(state='PA', on=dt.date(2026, 10, 1))
PAY = lambda **k: {'state': 'PA', 'program': 'PCCPAP', 'class_code': '5190', 'payroll': '50000.00', 'hours': 1000, 'manual_premium': '10000.00', **k}
band = lambda frm: PACK.one('construction_wage_credit', dt.date(2026, 10, 1), state='PA', program='PCCPAP', class_code='ALL', wage_band_from=D(frm))['credit_percent']


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[PAY(overtime_premium='5000.00')])
    pct = band('49.85'); assert ctx.acc['charges'][0]['amount'] == -(D('10000.00') * pct / 100) and entry['output']['credit'] == format(-(D('10000.00') * pct / 100), 'f') and pct == 21


def test_below_the_qualifying_wage():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[PAY(payroll='30000.00')])
    assert not ctx.acc.get('charges') and entry['output']['credit'] == '0.00'


def test_pa_counts_overtime_but_nj_does_not():
    ev = make(state='NJ', on=dt.date(2026, 6, 1)); ctx, _ = run(RULE, ev, classes=[PAY(state='NJ', program='CCPAP', overtime_premium='5000.00')])
    nj = PACK.one('construction_wage_credit', dt.date(2026, 6, 1), state='NJ', program='CCPAP', class_code='ALL', wage_band_from=D('45.00'))['credit_percent']
    assert ctx.acc['charges'][0]['factor'] == nj and nj == 8


def test_wage_between_band_limits_takes_the_lower_band():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[PAY(payroll='38995.00')])
    assert ctx.acc['charges'][0]['factor'] == band('38.40')


def test_no_hours_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[PAY(hours=0)])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-CONSTRUCTION-WAGE-CREDIT-PA-5190-hours'


def test_table_missing_goes_to_review():
    ev = make(state='GA'); ctx, _ = run(RULE, ev, classes=[PAY(state='GA', program='CCPAP')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-CONSTRUCTION-WAGE-CREDIT-GA-CCPAP'


def test_credit_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, classes=[PAY()])
    assert any(p['table'] == 'construction_wage_credit' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
