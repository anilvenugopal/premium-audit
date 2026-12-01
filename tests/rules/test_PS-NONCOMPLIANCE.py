"""Unit tests for rule PS-NONCOMPLIANCE: Audit noncompliance charge.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-NONCOMPLIANCE'


def test_normal():
    ev = make(estimates={('GA', '5551'): D(100000)}); mult = row('noncompliance', state='GA')['multiple_of_estimated_premium']
    ctx, entry = run(RULE, ev, vars_={'noncompliant': True}, facts={'noncompliant': True})
    assert ctx.vars['fin'] == E.m(ev.premium(ev.estimates)[1] * mult) and ctx.acc['steps'][0]['step'] == 'assessment'


def test_version_boundary():
    check_version_boundary(RULE)


def test_multiple_from_table():
    ev = make(estimates={('GA', '5551'): D(100000)}); ctx, entry = run(RULE, ev, vars_={'noncompliant': True}, facts={'noncompliant': True})
    assert D(entry['output']['multiple']) == row('noncompliance', state='GA')['multiple_of_estimated_premium']
    assert any(e['table'] == 'noncompliance' for e in entry['parameters'])
