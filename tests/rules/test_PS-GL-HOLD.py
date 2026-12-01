"""Unit tests for rule PS-GL-HOLD: Premium held at the deposit.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-GL-HOLD'


def test_normal():
    ev = make(E.GLEvaluation); ev.estimates = {('NY', '91583'): D(100000)}
    ctx, _ = run(RULE, ev, vars_={'dep': D('1234.56'), 'fin': D('9999')}, facts={'blocked': True})
    assert ctx.vars['fin'] == D('1234.56') and len(ctx.acc['steps']) == 1 and ctx.acc['steps'][0]['output'] == 1234.56


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'GL')
