"""Unit tests for rule STANDARD-EXCEPTION-FIELD-DUTIES: A standard exception class that does not hold for an employee with field duties.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'STANDARD-EXCEPTION-FIELD-DUTIES'

KW = dict(state='GA')
LOC = [{'class_code': '5551', 'payroll': '50000.00'}, {'class_code': '8810', 'payroll': '90000.00'}]
EMP = lambda **k: {'employee_id': 'W1', 'state': 'GA', 'class_code': '8810', 'field_duties': True, 'separate_work_area': True, 'time_records': False, 'pay': '30000.00', 'location': 'L1', 'location_classes': LOC, **k}
MOVES = lambda ctx: [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']]


def test_field_duties_take_the_governing_class():
    ev = make(**KW); ctx, entry = run(RULE, ev, employees=[EMP()])
    assert MOVES(ctx) == [('8810', D('-30000.00')), ('5551', D('30000.00'))] and entry['output']['moved'] == '30000.00'


def test_no_separate_work_area_takes_the_governing_class():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(field_duties=False, separate_work_area=False)])
    assert MOVES(ctx) == [('8810', D('-30000.00')), ('5551', D('30000.00'))]


def test_the_exception_holds_without_field_duties():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(field_duties=False)])
    assert not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_time_records_leave_the_pay_to_the_division_rules():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(time_records=True)])
    assert not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_no_governing_class_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(location_classes=[{'class_code': '8810', 'payroll': '90000.00'}])])
    assert not ctx.acc.get('adjustments') and ctx.acc['review_items'][0]['item_id'] == 'RV-GOVERNING-CLASS-ASSIGNMENT-L1-none'


def test_a_class_that_is_not_an_exception_is_left_alone():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(class_code='5551')])
    assert not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_class_not_loaded_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EMP(class_code='9999')])
    assert not ctx.acc.get('adjustments') and ctx.acc['review_items'][0]['item_id'].endswith('GA-9999')


def test_class_table_is_read():
    ev = make(**KW); _, entry = run(RULE, ev, employees=[EMP()])
    assert any(p['table'] == 'class_codes' for p in entry['parameters'])


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
