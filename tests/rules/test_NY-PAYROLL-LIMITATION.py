"""Unit tests for rule NY-PAYROLL-LIMITATION: New York weekly payroll limitation.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'NY-PAYROLL-LIMITATION'

KW = dict(state='NY', on=dt.date(2026, 7, 1))
WK = lambda **k: {'class_code': '5183', 'amount': '3000.00', 'week_ending': '2026-07-10', 'project_type': 'commercial', **k}


def _with_class(code, group):
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state='NY', class_code=code, industry_group=group, effective_from=dt.date(2024, 10, 1), effective_to=None); rows.append(extra); return rows, extra


def test_normal():
    cap = PACK.one('ny_payroll_limitation', dt.date(2026, 7, 1), state='NY')['weekly_cap']; rows, extra = _with_class('5183', 'Contracting')
    try: ev = make(**KW); ctx, entry = run(RULE, ev, weekly_pay=[WK()])
    finally: rows.remove(extra)
    assert ctx.acc['adjustments'][0]['amount'] == -(D('3000.00') - cap) and entry['output']['weekly_cap'] == str(cap)


def test_under_the_cap_is_unchanged():
    rows, extra = _with_class('5183', 'Contracting')
    try: ev = make(**KW); ctx, _ = run(RULE, ev, weekly_pay=[WK(amount='1000.00')])
    finally: rows.remove(extra)
    assert not ctx.acc['adjustments']


def test_residential_work_is_not_capped():
    ev = make(**KW); ctx, _ = run(RULE, ev, weekly_pay=[WK(project_type='one_two_family_residential')])
    assert not ctx.acc['adjustments'] and not ctx.acc['review_items']


def test_class_not_in_table_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, weekly_pay=[WK(class_code='5190')])
    assert not ctx.acc['adjustments'] and ctx.acc['review_items'][0]['item_id'] == 'RV-NY-PAYROLL-LIMITATION-5190'


def test_non_construction_class_is_not_capped():
    ev = make(**KW); ctx, _ = run(RULE, ev, weekly_pay=[WK(class_code='8810')])
    assert not ctx.acc['adjustments'] and not ctx.acc['review_items']


def test_cap_comes_from_the_table():
    rows, extra = _with_class('5183', 'Contracting')
    try: ev = make(**KW); _, entry = run(RULE, ev, weekly_pay=[WK()])
    finally: rows.remove(extra)
    assert any(p['table'] == 'ny_payroll_limitation' for p in entry['parameters'])

def test_version_boundary():
    sel = lambda d: E.catalogue().select(RULE, 'NY', {'policy_effective_date': d})[0]
    first = dt.date.fromisoformat(str(E.catalogue().records[RULE]['versions'][0]['effective_from']))
    assert sel(first - dt.timedelta(days=1)) is None and sel(first)['version'] == '1.0'


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
