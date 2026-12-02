"""Unit tests for rule DISEASE-LOADING: Disease loadings.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'DISEASE-LOADING'

KW = dict(state='GA')
CL = lambda code, pay: {'state': 'GA', 'class_code': code, 'payroll': pay}


def test_normal():
    per = row('disease_loadings', state='ALL', class_code='5551', kind='supplemental')['loading']
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[CL('5551', '100000.00')])
    assert ctx.acc['loadings'][0]['amount'] == (D('100000.00') / 100 * per).quantize(D('0.01')) and ctx.acc['loadings'][0]['kind'] == 'supplemental'


def test_specific_loading():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[CL('8292', '10000.00')])
    assert ctx.acc['loadings'][0]['kind'] == 'specific'


def test_no_loading_adds_nothing():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[CL('8810', '10000.00')])
    assert not ctx.acc.get('loadings') and entry['output']['loadings'] == '0.00'


def test_loading_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, classes=[CL('5551', '100.00')])
    assert any(p['table'] == 'disease_loadings' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
