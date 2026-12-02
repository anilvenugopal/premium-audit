"""Unit tests for rule GOVERNING-CLASS-ASSIGNMENT: Governing class for miscellaneous employees.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GOVERNING-CLASS-ASSIGNMENT'

KW = dict(state='GA')
LOC = lambda classes, misc=(): {'state': 'GA', 'location': 'Main plant', 'classes': classes, 'miscellaneous': list(misc)}
MISC = {'reported_class': '8017', 'amount': '1000.00'}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, locations=[LOC([{'class_code': '5551', 'payroll': '50000'}, {'class_code': '8810', 'payroll': '80000'}, {'class_code': '8292', 'payroll': '20000'}], [MISC])])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8017', D('-1000.00')), ('5551', D('1000.00'))] and entry['output']['moved'] == '1000.00'


def test_standard_exception_never_governs():
    ev = make(**KW); ctx, _ = run(RULE, ev, locations=[LOC([{'class_code': '8810', 'payroll': '80000'}], [MISC])])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-GOVERNING-CLASS-ASSIGNMENT-Main plant-none'


def test_tie_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, locations=[LOC([{'class_code': '5551', 'payroll': '50000'}, {'class_code': '8292', 'payroll': '50000'}], [MISC])])
    assert not ctx.acc['adjustments'] and 'tie' in ctx.acc['review_items'][0]['item_id']


def test_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, locations=[LOC([{'class_code': '1234', 'payroll': '50000'}], [MISC])])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-GOVERNING-CLASS-ASSIGNMENT-GA-1234'


def test_rule_row_is_read():
    ev = make(**KW); _, entry = run(RULE, ev, locations=[LOC([{'class_code': '5551', 'payroll': '50000'}], [MISC])])
    assert any(p['table'] == 'classification_rules' and p['key']['rule_id'] == 'miscellaneous_employees_take_governing_class' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
