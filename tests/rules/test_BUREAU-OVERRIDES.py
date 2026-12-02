"""Unit tests for rule BUREAU-OVERRIDES: Independent bureau rules.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'BUREAU-OVERRIDES'

KW = dict(state='GA')


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, states=['GA'])
    assert ctx.acc['bureaus'] == [{'state': 'GA', 'rules_of': 'GA'}] and entry['output']['overridden'] == 0


def test_delaware_follows_pennsylvania():
    ev = make(**KW); ctx, entry = run(RULE, ev, states=['GA', 'DE'])
    assert {'state': 'DE', 'rules_of': 'PA'} in ctx.acc['bureaus'] and entry['output']['overridden'] == 1


def test_independent_bureau_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, states=['CA'])
    assert not ctx.acc.get('bureaus') and ctx.acc['review_items'][0]['item_id'].startswith('RV-BUREAU-OVERRIDES-CA-')


def test_unknown_state_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, states=['ZZ'])
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-BUREAU-OVERRIDES-ZZ'


def test_variant_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, states=['DE'])
    assert any(p['table'] == 'classification_rules' and p['key']['rule_id'] == 'bureau_variant_of' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
