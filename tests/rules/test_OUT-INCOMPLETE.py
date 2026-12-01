"""Unit tests for rule OUT-INCOMPLETE: Records requested before completion.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OUT-INCOMPLETE'


def test_normal():
    reg = [{'resolution': 'requested_record', 'record_type': 'payroll_register', 'description': 'No register', 'issue_id': 'DQ1', 'fields': []}]
    ev = make(); ev.case.register = reg; ctx, _ = run(RULE, ev, vars_={'code': 'complete_additional_premium'})
    assert ctx.vars['requests'] == [{'record_type': 'payroll_register', 'reason': 'No register', 'settles': ['DQ1']}]


def test_version_boundary():
    check_version_boundary(RULE)


def test_blocks_completion():
    reg = [{'resolution': 'requested_record', 'record_type': 'payroll_register', 'description': 'No register', 'issue_id': 'DQ1', 'fields': []}]
    ev = make(); ev.case.register = reg; ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(code='complete_additional_premium', ex={'requests_block_completion': True}); ctx.acc['findings'].append({'finding_id': 'F1'})
    ev.engine.run(RULE, ctx)
    assert ctx.vars['code'] == 'incomplete_records_requested' and ctx.acc['findings'] == []


def test_does_not_block():
    reg = [{'resolution': 'requested_record', 'record_type': 'payroll_register', 'description': 'No register', 'issue_id': 'DQ1', 'fields': []}]
    ev = make(); ev.case.register = reg; ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(code='complete_additional_premium', ex={}); ctx.acc['findings'].append({'finding_id': 'F1'})
    ev.engine.run(RULE, ctx)
    assert ctx.vars['code'] == 'complete_additional_premium' and len(ctx.acc['findings']) == 1
