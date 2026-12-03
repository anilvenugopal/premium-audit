"""Unit tests for rule MULTIPLE-BASIC-CLASSES: More than one basic class.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'MULTIPLE-BASIC-CLASSES'

KW = dict(state='GA')
OP = lambda **k: {'state': 'GA', 'class_code': '8292', 'amount': '2000.00', 'principal_class': '5551', 'separate_and_distinct': True, 'not_incidental': True, 'separate_payroll_records': False, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, operations=[OP()])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8292', D('-2000.00')), ('5551', D('2000.00'))] and entry['output']['moved'] == '2000.00'


def test_all_three_conditions_hold():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(separate_payroll_records=True)])
    assert not ctx.acc['adjustments']


def test_insured_subcontractor_by_own_work():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(insured_subcontractor=True)])
    assert not ctx.acc['adjustments']


def test_construction_without_records_highest_rated():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(class_code='8017', construction=True, job_classes=['8292', '5551'])])
    assert ctx.acc['adjustments'][1]['class_code'] == '5551'


def test_rate_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(construction=True, job_classes=['5551', '9999'])])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'].endswith('8292-rate')


def test_conditions_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, operations=[OP()])
    assert any(p['table'] == 'classification_rules' and p['key']['rule_id'] == 'second_basic_class_conditions' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_case_facts_hold_only_the_subcontractors_whose_payments_were_all_covered():
    ev = make(state='GA'); ev.spec['subcontractors'] = [
        {'state': 'GA', 'class_code': '5551', 'payments': [{'amount': 100, 'covered': True}, {'amount': 50.5, 'covered': True}]},
        {'state': 'GA', 'class_code': '5551', 'payments': [{'amount': 10, 'covered': True}, {'amount': 20, 'covered': False}]}]
    ops = ev.insured_subcontractor_operations()
    assert len(ops) == 1 and ops[0]['amount'] == D('150.50') and ops[0]['insured_subcontractor'] is True
    ctx, entry = run(RULE, ev, operations=ops); assert entry['output']['moved'] == '0.00' and not ctx.acc['adjustments']
