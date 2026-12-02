"""Unit tests for rule USLH-LOADING: USL&H loading.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'USLH-LOADING'

KW = dict(state='NJ')
CL = lambda **k: {'state': 'NJ', 'class_code': '5551', 'plan': 'voluntary', 'manual_premium': '10000.00', 'federal_share': '0.1', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[CL()])
    assert ctx.acc['charges'][0]['amount'] == D('500.00') and entry['output']['loading'] == '500.00'


def test_factor_state():
    ev = make(state='CO', on=dt.date(2026, 3, 1)); ctx, _ = run(RULE, ev, classes=[CL(state='CO')])
    assert ctx.acc['charges'][0]['amount'] == D('750.00')


def test_non_f_class_only():
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state='NJ', class_code='7001', federal_flag='F'); rows.append(extra)
    try: ev = make(**KW); ctx, _ = run(RULE, ev, classes=[CL(class_code='7001')])
    finally: rows.remove(extra)
    assert not ctx.acc.get('charges')


def test_plan_without_a_row_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[CL(plan='facility')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-USLH-LOADING-NJ-facility'


def test_loading_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, classes=[CL()])
    assert any(p['table'] == 'uslh_percentages' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
