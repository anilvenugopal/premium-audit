"""Unit tests for rule ADD-CLASS-OR-STATE-AT-AUDIT: A class or state found at audit.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'ADD-CLASS-OR-STATE-AT-AUDIT'

KW = dict(state='GA')
AD = lambda kind, **k: {'kind': kind, 'state': 'GA', 'class_code': '5551', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, additions=[AD('class', operations_support=True)])
    assert entry['output']['allowed'] == 1 and ctx.acc['additions'][0]['class_code'] == '5551' and not ctx.acc['review_items']


def test_class_not_supported_is_held():
    ev = make(**KW); ctx, entry = run(RULE, ev, additions=[AD('class', operations_support=False)])
    assert entry['output']['held'] == 1 and ctx.acc['review_items'][0]['item_id'] == 'RV-ADD-CLASS-OR-STATE-AT-AUDIT-class-GA-5551'


def test_state_in_item_3c_is_allowed():
    ev = make(**KW); ctx, _ = run(RULE, ev, additions=[AD('state', state='TX', in_item_3c=True)])
    assert ctx.acc['additions'][0]['state'] == 'TX'


def test_state_not_in_item_3c_is_held():
    ev = make(**KW); ctx, _ = run(RULE, ev, additions=[AD('state', state='TX', in_item_3c=False)])
    assert not ctx.acc.get('additions') and 'not in Item 3C' in ctx.acc['review_items'][0]['text']


def test_mixed_additions():
    ev = make(**KW); _, entry = run(RULE, ev, additions=[AD('class', operations_support=True), AD('state', state='TX', in_item_3c=False)])
    assert (entry['output']['allowed'], entry['output']['held']) == (1, 1)

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))


def test_a_held_state_is_listed_for_the_finding_that_reports_it():
    ev = make(**KW); ctx, _ = run(RULE, ev, additions=[AD('state', state='TN', class_code=None, in_item_3c=False)])
    assert ctx.acc['held_additions'] == [{'kind': 'state', 'state': 'TN', 'class_code': None}]
