"""Unit tests for rule SCHEDULE-RATING-AT-AUDIT: Schedule rating at audit.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'SCHEDULE-RATING-AT-AUDIT'

KW = dict(state='GA')
SC = lambda **k: {'state': 'GA', 'premium': '50000.00', 'inception_percent': '-10', 'filing_allows_change': False, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, schedule=SC())
    assert ctx.acc['charges'][0]['amount'] == D('-5000.00') and entry['output']['schedule'] == '-5000.00'


def test_filing_allows_a_change():
    ev = make(**KW); ctx, _ = run(RULE, ev, schedule=SC(filing_allows_change=True, audit_percent='-5'))
    assert ctx.acc['charges'][0]['amount'] == D('-2500.00')


def test_filing_does_not_allow_a_change():
    ev = make(**KW); ctx, _ = run(RULE, ev, schedule=SC(audit_percent='-5'))
    assert ctx.acc['charges'][0]['amount'] == D('-5000.00')


def test_state_without_a_step_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, schedule=SC(state='ZZ'))
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-SCHEDULE-RATING-AT-AUDIT-ZZ'


def test_step_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, schedule=SC())
    assert any(p['table'] == 'premium_algorithm' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
