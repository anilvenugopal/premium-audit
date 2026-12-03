"""Unit tests for rule CLASSIFICATION-WORDING: Classification wording.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'CLASSIFICATION-WORDING'


def with_class(code, phrase, state='GA', exception=False):
    """Adds a class to the class table for one test and returns what to remove."""
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state=state, class_code=code, phraseology=phrase, standard_exception=exception); rows.append(extra); return rows, extra
KW = dict(state='GA')
AS = lambda code, act, **k: {'state': 'GA', 'class_code': code, 'activity': act, **k}


def verdict(phrase, act, **k):
    rows, extra = with_class('9001', phrase)
    try: ev = make(**KW); ctx, _ = run(RULE, ev, assignments=[AS('9001', act, **k)])
    finally: rows.remove(extra)
    return ctx


def test_includes_and_ampersand():
    assert verdict('Roofing—Includes Drivers & Gutters', 'gutters').acc['wording'][0]['verdict'] == 'in_class'


def test_not_over_stories_in_height():
    assert verdict('Carpentry—Not Over Two Stories in Height', 'carpentry', stories=2).acc['wording'][0]['verdict'] == 'in_class'
    assert verdict('Carpentry—Not Over Two Stories in Height', 'carpentry', stories=3).acc['wording'][0]['verdict'] == 'not_in_class'
    assert verdict('Painting—Over Two Stories in Height', 'painting', stories=3).acc['wording'][0]['verdict'] == 'in_class'


def test_no_or_not_phrase():
    assert verdict('Store—No Food Sales', 'food').acc['wording'][0]['verdict'] == 'not_in_class'


def test_noc_with_and_without_a_specific_class():
    assert verdict('Printing NOC', 'printing').acc['wording'][0]['verdict'] == 'in_class'
    assert verdict('Printing NOC', 'printing', more_specific_class=True).acc['wording'][0]['verdict'] == 'not_in_class'


def test_all_employees_and_standard_exception():
    assert verdict('Contractors—All Employees', 'framing').acc['wording'][0]['verdict'] == 'in_class'
    assert verdict('Contractors—All Employees', 'clerical', standard_exception=True).acc['wording'][0]['verdict'] == 'not_in_class'


def test_separately_rated():
    assert verdict('Restaurant—Bar To Be Separately Rated', 'bar').acc['wording'][0]['verdict'] == 'separate'


def test_local_manager():
    assert verdict('Retail Stores—Local Manager', 'manager', local_manager=True).acc['wording'][0]['verdict'] == 'in_class'
    assert verdict('Retail Stores—Local Manager', 'manager', local_manager=False).acc['wording'][0]['verdict'] == 'not_in_class'


def test_unsettled_wording_goes_to_review():
    ctx = verdict('Boat Building', 'welding')
    assert not ctx.acc.get('wording') and ctx.acc['review_items'][0]['item_id'] == 'RV-CLASSIFICATION-WORDING-GA-9001-welding'

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']


def test_machine_shop_noc_keeps_grinding_in_the_class():
    """Case W10: the wording of 3632 names no grinding and no more specific class exists, so NOC applies."""
    ev = make(state='IL', on=dt.date(2025, 1, 1)); ctx, entry = run(RULE, ev, assignments=[{'state': 'IL', 'class_code': '3632', 'activity': 'grinding', 'more_specific_class': False}])
    assert ctx.acc['wording'][0]['verdict'] == 'in_class' and not ctx.acc['review_items']
