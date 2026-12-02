"""Unit tests for rule NON-PAYROLL-BASIS: Payroll set by a count of vehicles, volunteers or athlete weeks.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'NON-PAYROLL-BASIS'

KW = dict(state='FL', on=dt.date(2026, 7, 1))
UN = lambda **k: {'state': 'FL', 'class_code': '7370', 'unit': 'vehicle', 'count': 4, **k}


def test_normal():
    per = PACK.one('state_misc_values', dt.date(2026, 7, 1), state='FL', item='payroll_per_vehicle_7370')['value']
    ev = make(**KW); ctx, entry = run(RULE, ev, units=[UN()])
    assert ctx.acc['adjustments'][0]['amount'] == (4 * per).quantize(D('0.01')) and entry['output']['added'] == format((4 * per).quantize(D('0.01')), 'f')


def test_athlete_week_capped_by_pay():
    ev = make(state='CT', on=dt.date(2025, 6, 1)); cap = PACK.one('state_misc_values', dt.date(2025, 6, 1), state='CT', item='athlete_weekly_maximum')['value']
    ctx, _ = run(RULE, ev, units=[UN(state='CT', unit='athlete_week', count=10, weekly_pay='1000.00')])
    assert ctx.acc['adjustments'][0]['amount'] == D('10000.00') and cap > D('1000.00')


def test_seat_has_no_amount_loaded():
    ev = make(**KW); ctx, _ = run(RULE, ev, units=[UN(unit='passenger_seat')])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-NON-PAYROLL-BASIS-FL-passenger_seat'


def test_state_without_row_goes_to_review():
    ev = make(state='GA', on=dt.date(2026, 7, 1)); ctx, _ = run(RULE, ev, units=[UN(state='GA')])
    assert not ctx.acc['adjustments'] and len(ctx.acc['review_items']) == 1


def test_amount_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, units=[UN()])
    assert any(p['table'] == 'state_misc_values' and p['key']['item'] == 'payroll_per_vehicle_7370' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
