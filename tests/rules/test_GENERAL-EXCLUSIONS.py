"""Unit tests for rule GENERAL-EXCLUSIONS: General exclusions classified separately.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GENERAL-EXCLUSIONS'


def with_class(code, phrase, state='GA', exception=False):
    """Adds a class to the class table for one test and returns what to remove."""
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state=state, class_code=code, phraseology=phrase, standard_exception=exception); rows.append(extra); return rows, extra
KW = dict(state='GA')
OP = lambda **k: {'state': 'GA', 'operation': 'sawmill', 'amount': '3000.00', 'current_class': '8292', 'basic_class': '5551', 'separate_class': '8017', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, operations=[OP()])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8292', D('-3000.00')), ('8017', D('3000.00'))] and entry['output']['moved'] == '3000.00'


def test_wording_includes_it():
    rows, extra = with_class('2802', 'Sawmill Operations Including Planing Mill')
    try: ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(basic_class='2802')])
    finally: rows.remove(extra)
    assert ctx.acc['adjustments'][1]['class_code'] == '2802'


def test_no_separate_class_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(separate_class=None)])
    assert not ctx.acc['adjustments'] and len(ctx.acc['review_items']) == 1


def test_other_operations_are_ignored():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(operation='own_clinic')])
    assert not ctx.acc['adjustments']


def test_basic_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, operations=[OP(basic_class='1234')])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-GENERAL-EXCLUSIONS-GA-1234'


def test_wording_is_read():
    ev = make(**KW); _, entry = run(RULE, ev, operations=[OP()])
    assert any(p['table'] == 'class_codes' and p['key']['class_code'] == '5551' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
