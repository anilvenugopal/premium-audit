"""Unit tests for rule GENERAL-INCLUSION-EXCLUSION: General inclusions and new construction.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GENERAL-INCLUSION-EXCLUSION'

KW = dict(state='GA')
OP = lambda **k: {'state': 'GA', 'operation': 'employee_cafeteria', 'amount': '2000.00', 'current_class': '8810', 'basic_class': '5551', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, operations=[OP()])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8810', D('-2000.00')), ('5551', D('2000.00'))] and entry['output']['moved'] == '2000.00'


def test_new_construction_is_classified_separately():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(operation='new_construction', current_class='8292', construction_class='5551')])
    assert ctx.acc['adjustments'][1]['class_code'] == '5551'


def test_new_construction_without_a_class_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(operation='new_construction')])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-GENERAL-INCLUSION-EXCLUSION-GA-new_construction'


def test_other_operations_are_ignored():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(operation='aviation')])
    assert not ctx.acc['adjustments']


def test_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(basic_class='1234')])
    assert not ctx.acc['adjustments'] and len(ctx.acc['review_items']) == 1

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
