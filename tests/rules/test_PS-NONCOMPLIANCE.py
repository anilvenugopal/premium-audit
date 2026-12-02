"""Unit tests for rule PS-NONCOMPLIANCE: Audit noncompliance charge.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-NONCOMPLIANCE'


def test_normal():
    ev = make(estimates={('GA', '5551'): D(100000)}); mult = row('noncompliance', state='ALL')['factor']
    ctx, entry = run(RULE, ev, vars_={'noncompliant': True}, facts={'noncompliant': True})
    assert ctx.vars['fin'] == E.m(ev.premium(ev.estimates)[1] * mult) and ctx.acc['steps'][0]['step'] == 'assessment'


def test_version_boundary():
    check_version_boundary(RULE)


def test_multiple_from_table():
    ev = make(estimates={('GA', '5551'): D(100000)}); ctx, entry = run(RULE, ev, vars_={'noncompliant': True}, facts={'noncompliant': True})
    assert D(entry['output']['multiple']) == row('noncompliance', state='ALL')['factor']
    assert any(e['table'] == 'noncompliance' for e in entry['parameters'])


def test_state_row_wins_over_the_countrywide_row():
    ev = make(state='FL', estimates={('FL', '5645'): D(100000)})
    assert ev.pack.one('noncompliance', ev.as_of, state='FL')['factor'] == 3
    ctx, entry = run(RULE, ev, vars_={'noncompliant': True}, facts={'noncompliant': True})
    assert D(entry['output']['multiple']) == 3 and ctx.vars['fin'] == E.m(ev.premium(ev.estimates)[1] * 3)
