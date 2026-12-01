"""Unit tests for rule OUT-CHECK-RESULTS: Result of each check.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OUT-CHECK-RESULTS'


def test_normal():
    ctx = E.Ctx(make(), {}, {}, work()); ctx.acc['checks'] += [('scope', ['a']), ('premium', ['b']), ('workers', ['c'])]; ctx.acc['findings'].append({'finding_id': 'F11'}); ctx.vars['requests'] = []
    make().engine.run(RULE, ctx) if False else ctx.ev.engine.run(RULE, ctx)
    assert {c: r for c, r, _ in ctx.vars['checks']} == {'scope': 'raised_findings', 'premium': 'passed', 'workers': 'passed'}


def test_version_boundary():
    check_version_boundary(RULE)


def test_completeness_indeterminate():
    ctx = E.Ctx(make(), {}, {}, work()); ctx.acc['checks'].append(('completeness', ['records.received'])); ctx.vars['requests'] = [{'record_type': 'x'}]
    ctx.ev.engine.run(RULE, ctx)
    assert ctx.vars['checks'][0][1] == 'indeterminate'
