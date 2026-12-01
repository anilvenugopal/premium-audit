"""Unit tests for rule OUT-DATE-HOLDS: Findings held by a date conflict.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OUT-DATE-HOLDS'


def test_normal():
    ctx = E.Ctx(make(), {}, {}, work()); ctx.acc['findings'] += [{'instance_id': 'F11-E2-GAP', 'status': 'confirmed'}, {'instance_id': 'F1-GA-5551', 'status': 'confirmed'}]; ctx.vars['held_findings'] = ['F11-E2-GAP']
    ctx.ev.engine.run(RULE, ctx)
    assert [f['status'] for f in ctx.acc['findings']] == ['indeterminate', 'confirmed']


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
