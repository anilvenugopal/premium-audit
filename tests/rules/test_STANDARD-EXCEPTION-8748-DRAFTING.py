"""Unit tests for rule STANDARD-EXCEPTION-8748-DRAFTING: Automobile salespersons and draftsmen.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'STANDARD-EXCEPTION-8748-DRAFTING'


def with_class(code, phrase, state='GA', exception=False):
    """Adds a class to the class table for one test and returns what to remove."""
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state=state, class_code=code, phraseology=phrase, standard_exception=exception); rows.append(extra); return rows, extra
KW = dict(state='GA')
EM = lambda **k: {'employee_id': 'W1', 'state': 'GA', 'role': 'automobile_salesperson', 'amount': '1000.00', 'current_class': '8742', 'records_support': True, **k}


def test_normal():
    rows, extra = with_class('8748', 'Automobile Salespersons')
    try: ev = make(**KW); ctx, entry = run(RULE, ev, employees=[EM()])
    finally: rows.remove(extra)
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8742', D('-1000.00')), ('8748', D('1000.00'))] and entry['output']['moved'] == '1000.00'


def test_draftsman_goes_to_8810():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EM(role='draftsman', current_class='5551')])
    assert [a['class_code'] for a in ctx.acc['adjustments']] == ['5551', '8810']


def test_records_do_not_support_it():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EM(records_support=False)])
    assert not ctx.acc['adjustments'] and len(ctx.acc['review_items']) == 1


def test_class_not_loaded_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, employees=[EM()])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-STANDARD-EXCEPTION-8748-DRAFTING-GA-8748'


def test_other_roles_are_ignored():
    ev = make(**KW); ctx, entry = run(RULE, ev, employees=[EM(role='clerk')])
    assert not ctx.acc['adjustments'] and not ctx.acc['review_items'] and entry['output']['moved'] == '0.00'


def test_class_table_is_read():
    ev = make(**KW); _, entry = run(RULE, ev, employees=[EM(role='draftsman')])
    assert any(p['table'] == 'class_codes' and p['key']['class_code'] == '8810' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
