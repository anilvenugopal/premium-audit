"""Unit tests for rule DEDUCTIBLE-POLICY: Deductible credit.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'DEDUCTIBLE-POLICY'

KW = dict(state='GA')
DD = lambda **k: {'state': 'GA', 'amount': 500, 'hazard_group': 'A', 'premium': '20000.00', **k}
ler = lambda hg, amt: PACK.one('deductible_ler', ON, state='GA', hazard_group=hg, deductible_amount=D(amt))['loss_elimination_ratio']


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, deductible=DD())
    assert ctx.acc['charges'][0]['amount'] == -(D('20000.00') * ler('A', 500) / 100).quantize(D('0.01')) and entry['output']['credit'].startswith('-')


def test_amount_not_in_table_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, deductible=DD(amount=750))
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-DEDUCTIBLE-POLICY-GA-750'


def test_other_hazard_group():
    ev = make(**KW); ctx, _ = run(RULE, ev, deductible=DD(hazard_group='B'))
    assert ctx.acc['charges'][0]['factor'] == ler('B', 500)


def test_ratio_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, deductible=DD())
    assert any(p['table'] == 'deductible_ler' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
