"""Unit tests for rule UNCLASSIFIED-BUSINESS: Business no class describes.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'UNCLASSIFIED-BUSINESS'

KW = dict(state='GA')
B = lambda *c: {'state': 'GA', 'candidates': [{'class_code': k, 'score': s} for k, s in c]}


def test_normal():
    ev = make(**KW); _, entry = run(RULE, ev, business=B(('8017', '0.5'), ('8292', '0.9')))
    assert entry['output']['class_code'] == '8292' and entry['output']['wording'] == row('class_codes', state='GA', class_code='8292')['phraseology']


def test_tie_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, business=B(('8017', '0.5'), ('8292', '0.5')))
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-UNCLASSIFIED-BUSINESS-tie' and 'class_code' not in entry['output']


def test_no_candidate_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, business=B())
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-UNCLASSIFIED-BUSINESS-none'


def test_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, business=B(('1234', '0.9')))
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-UNCLASSIFIED-BUSINESS-GA-1234'


def test_wording_is_read():
    ev = make(**KW); _, entry = run(RULE, ev, business=B(('8292', '0.9')))
    assert any(p['table'] == 'class_codes' and p['key']['class_code'] == '8292' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
