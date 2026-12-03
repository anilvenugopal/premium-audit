"""Unit tests for rule PRINCIPAL-BUSINESS: Principal business.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PRINCIPAL-BUSINESS'

KW = dict(state='GA')
C = lambda code, pay: {'state': 'GA', 'class_code': code, 'payroll': pay}


def test_normal():
    ev = make(**KW); _, entry = run(RULE, ev, classes=[C('5551', '40000'), C('8292', '30000'), C('8810', '90000')])
    assert entry['output']['principal_class'] == '5551' and entry['output']['payroll'] == '40000.00'


def test_tie_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[C('5551', '40000'), C('8292', '40000')])
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-PRINCIPAL-BUSINESS-tie' and 'principal_class' not in entry['output']


def test_only_standard_exceptions():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[C('8810', '90000')])
    assert 'principal_class' not in entry['output'] and not ctx.acc['review_items']


def test_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[C('1234', '40000')])
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-PRINCIPAL-BUSINESS-GA-1234'


def test_payroll_adds_up_by_class():
    ev = make(**KW); _, entry = run(RULE, ev, classes=[C('5551', '20000'), C('5551', '25000'), C('8292', '30000')])
    assert entry['output']['principal_class'] == '5551' and entry['output']['payroll'] == '45000.00'

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_case_facts_add_the_payroll_held_for_an_unnamed_entity():
    ev = make(state='GA'); ctx = E.Ctx(ev, {('GA', '5551'): D('100.00'), ('GA', '8810'): D('50.00')}, {'E2': {('GA', '5551'): D('25.00'), ('GA', '5403'): D('5.00')}}, work())
    got = {(c['state'], c['class_code']): c['payroll'] for c in ev.principal_classes(ctx)}
    assert got == {('GA', '5551'): D('125.00'), ('GA', '8810'): D('50.00'), ('GA', '5403'): D('5.00')}
    ev.engine.trace = []; ev.engine.run(RULE, ctx, classes=ev.principal_classes(ctx)); assert ev.engine.trace[-1]['output']['principal_class'] == '5551'
