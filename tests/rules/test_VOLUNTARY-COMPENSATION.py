"""Unit tests for rule VOLUNTARY-COMPENSATION: Voluntary compensation.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'VOLUNTARY-COMPENSATION'

KW = dict(state='GA')
VG = lambda **k: {'group': 'volunteers', 'state_law': 'GA', 'class_code': '5551', 'payroll': '100000.00', **k}
lc = lambda st, cc: D(str(PACK.lookup('loss_costs', ON, state=st, class_code=cc)[0]['value']))


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, groups=[VG()])
    assert ctx.acc['charges'][0]['amount'] == (D('100000.00') / 100 * lc('GA', '5551')).quantize(D('0.01')) and entry['output']['premium'] == '11500.00'


def test_named_state_decides():
    ev = make(state='TN'); ctx, _ = run(RULE, ev, groups=[VG(state_law='TN', class_code='8810')])
    assert ctx.acc['charges'][0]['state'] == 'TN'


def test_class_without_a_loss_cost_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, groups=[VG(class_code='9999')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-VOLUNTARY-COMPENSATION-GA-9999'


def test_loss_cost_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, groups=[VG()])
    assert any(p['table'] == 'loss_costs' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
