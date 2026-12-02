"""Unit tests for rule WAIVER-OF-SUBROGATION-CHARGE: Waiver of subrogation charge.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'WAIVER-OF-SUBROGATION-CHARGE'

KW = dict(state='FL')
WV = lambda **k: {'state': 'FL', 'type': 'blanket', 'premium': '10000.00', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, waivers=[WV()])
    assert ctx.acc['charges'][0]['amount'] == D('200.00') and entry['output']['charge'] == '200.00'


def test_minimum_charge_applies():
    ev = make(**KW); ctx, _ = run(RULE, ev, waivers=[WV(premium='2000.00')])
    assert ctx.acc['charges'][0]['amount'] == D('100.00')


def test_specific_waiver():
    ev = make(**KW); ctx, _ = run(RULE, ev, waivers=[WV(type='specific', premium='4000.00')])
    assert ctx.acc['charges'][0]['amount'] == D('200.00')


def test_carrier_without_a_row_goes_to_review():
    ev = make(state='GA'); ctx, _ = run(RULE, ev, waivers=[WV(state='GA')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-WAIVER-OF-SUBROGATION-CHARGE-GA-blanket'


def test_north_carolina_charge_of_its_carrier():
    ev = make(state='NC', carrier='Allegheny Atlantic Insurance Company'); ctx, _ = run(RULE, ev, waivers=[WV(state='NC', premium='50000.00')])
    assert ctx.acc['charges'][0]['amount'] == D('1000.00')


def test_charge_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, waivers=[WV()])
    assert any(p['table'] == 'waiver_of_subrogation' and p['key']['type'] == 'blanket' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
