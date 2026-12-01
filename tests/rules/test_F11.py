"""Unit tests for rule F11: Unlisted entity or entity named late.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F11'


def test_normal():
    ev = make(); ctx, _ = run(RULE, ev, held={'E2': {('GA', '5551'): D('5000')}})
    f = ctx.acc['findings'][0]
    assert (f['instance_id'], f['status']) == ('F11-E2', 'indeterminate') and ctx.acc['flags'][0]['flag'] == 'coverage_gap' and ctx.acc['review_items']


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
