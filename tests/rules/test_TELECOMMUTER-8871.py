"""Unit tests for rule TELECOMMUTER-8871: Clerical telecommuters in code 8871.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'TELECOMMUTER-8871'

KW = dict(state='WI', on=dt.date(2026, 8, 1))
TC = lambda **k: {'state': 'WI', 'amount': '40000.00', 'telecommute_share_percent': '80', 'basic_class_includes_clerical': False, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, telecommuters=[TC()])
    assert [(a['class_code'], a['amount']) for a in ctx.acc['adjustments']] == [('8810', D('-40000.00')), ('8871', D('40000.00'))] and entry['output']['moved'] == '40000.00'


def test_texas_before_adoption():
    ev = make(state='TX', on=dt.date(2026, 6, 30)); ctx, _ = run(RULE, ev, telecommuters=[TC(state='TX')])
    assert not ctx.acc['adjustments']


def test_texas_at_least_half():
    ev = make(state='TX', on=dt.date(2026, 7, 1)); ctx, _ = run(RULE, ev, telecommuters=[TC(state='TX', telecommute_share_percent='50')])
    assert len(ctx.acc['adjustments']) == 2


def test_texas_exactly_half_elsewhere_is_not_enough():
    ev = make(**KW); ctx, _ = run(RULE, ev, telecommuters=[TC(telecommute_share_percent='50')])
    assert not ctx.acc['adjustments']


def test_basic_class_includes_clerical():
    ev = make(**KW); ctx, _ = run(RULE, ev, telecommuters=[TC(basic_class_includes_clerical=True)])
    assert not ctx.acc['adjustments']


def test_share_comes_from_the_table():
    ev = make(state='TX', on=dt.date(2026, 7, 1)); _, entry = run(RULE, ev, telecommuters=[TC(state='TX')])
    floor = PACK.one('telecommuter_rules', dt.date(2026, 7, 1), state='TX', rule_id='minimum_telecommute_share_percent')['value']
    assert floor == '50' and any(p['key'].get('rule_id') == 'minimum_telecommute_share_percent' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
