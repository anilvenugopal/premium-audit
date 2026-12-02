"""Unit tests for rule INCREASED-LIMITS-CHARGE: Employers liability increased limits.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'INCREASED-LIMITS-CHARGE'

KW = dict(state='GA')
LM = lambda **k: {'state': 'GA', 'each_accident': 500000, 'policy_limit': 500000, 'each_employee': 500000, 'manual_premium': '20000.00', **k}


def test_normal():
    f = PACK.one('el_increased_limits', ON, state='GA', limits='500000/500000/500000')['factor']
    ev = make(**KW); ctx, entry = run(RULE, ev, limits=LM())
    assert ctx.acc['charges'][0]['amount'] == (D('20000.00') * f).quantize(D('0.01')) and entry['output']['limits'] == '500000/500000/500000'


def test_minimum_premium_applies():
    minimum = PACK.one('el_increased_limits', ON, state='GA', limits='500000/500000/500000')['minimum_premium']
    ev = make(**KW); ctx, _ = run(RULE, ev, limits=LM(manual_premium='1000.00'))
    assert ctx.acc['charges'][0]['amount'] == minimum


def test_standard_limits_carry_no_charge():
    ev = make(**KW); ctx, entry = run(RULE, ev, limits=LM(each_accident=100000, policy_limit=500000, each_employee=100000))
    assert not ctx.acc.get('charges') and entry['output']['charge'] == '0.00'


def test_limits_not_in_table_go_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, limits=LM(each_accident=250000, policy_limit=500000, each_employee=250000))
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-INCREASED-LIMITS-CHARGE-GA-250000/500000/250000'


def test_louisiana_test_row_is_read():
    ev = make(state='LA'); ctx, _ = run(RULE, ev, limits=LM(state='LA', each_accident=1000000, policy_limit=1000000, each_employee=1000000))
    assert ctx.acc['charges'][0]['amount'] == (D('20000.00') * D('0.011')).quantize(D('0.01'))


def test_factor_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, limits=LM())
    assert any(p['table'] == 'el_increased_limits' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
