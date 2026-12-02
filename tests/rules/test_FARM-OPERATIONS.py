"""Unit tests for rule FARM-OPERATIONS: Farm operations.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'FARM-OPERATIONS'

KW = dict(state='GA')
FARM = lambda **k: {'state': 'GA', 'payroll': '90000.00', 'reported_class': '8017', 'operations': [{'operation': 'crops', 'class_code': '5551', 'acres': 30}, {'operation': 'livestock', 'class_code': '8292', 'acres': 60}], **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, farm=FARM())
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments'] if a['amount'] > 0] == [('5551', D('30000.00')), ('8292', D('60000.00'))] and entry['output']['divided'] == '90000.00'


def test_by_records():
    ev = make(**KW); ctx, _ = run(RULE, ev, farm=FARM(records={'crops': '40000.00', 'livestock': '50000.00'}))
    assert [a['amount'] for a in ctx.acc['adjustments'] if a['amount'] > 0] == [D('40000.00'), D('50000.00')]


def test_migrant_workers_go_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, farm=FARM(migrant_seasonal=True))
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-FARM-OPERATIONS-GA-migrant' and ctx.acc['adjustments']


def test_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, farm=FARM(operations=[{'operation': 'crops', 'class_code': '1234', 'acres': 10}]))
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-FARM-OPERATIONS-GA-1234'


def test_acreage_remainder_keeps_the_total():
    ev = make(**KW); ctx, _ = run(RULE, ev, farm=FARM(payroll='100.00', operations=[{'operation': 'a', 'class_code': '5551', 'acres': 1}, {'operation': 'b', 'class_code': '8292', 'acres': 1}, {'operation': 'c', 'class_code': '7380', 'acres': 1}]))
    assert sum(a['amount'] for a in ctx.acc['adjustments'] if a['amount'] > 0) == D('100.00')

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
