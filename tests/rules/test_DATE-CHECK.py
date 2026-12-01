"""Unit tests for rule DATE-CHECK: Date check before any rule.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'DATE-CHECK'


def test_normal():
    def dc(**kw):
        d = {'audit_period': {'from': '2025-03-01', 'to': '2026-02-28'}, 'counts': {'used': 5, 'out_of_period': 0, 'split': 0, 'unknown_period': 0, 'conflicts': 0}, 'out_of_period': [], 'split': [], 'unknown_period': [], 'conflicts': []}
        d.update(kw); return d
    def go(d, register=()):
        ev = make(); ev.case.labels = []; ev.case.register = list(register); ctx, entry = run(RULE, ev, vars_={'date_check': d}); return ctx, entry
    ctx, entry = go(dc())
    assert entry['output']['used'] == 5 and not ctx.acc['review_items'] and not ctx.vars.get('date_review')


def test_version_boundary():
    check_version_boundary(RULE)


def test_unknown_period_goes_to_review():
    def dc(**kw):
        d = {'audit_period': {'from': '2025-03-01', 'to': '2026-02-28'}, 'counts': {'used': 5, 'out_of_period': 0, 'split': 0, 'unknown_period': 0, 'conflicts': 0}, 'out_of_period': [], 'split': [], 'unknown_period': [], 'conflicts': []}
        d.update(kw); return d
    def go(d, register=()):
        ev = make(); ev.case.labels = []; ev.case.register = list(register); ctx, entry = run(RULE, ev, vars_={'date_check': d}); return ctx, entry
    ctx, _ = go(dc(unknown_period=[{'document_id': 'D9', 'record_type': 'time_and_overtime_record', 'count': 4, 'paths': ['casual_labor[0].amount'], 'action': 'records_request'}], counts={'used': 0, 'out_of_period': 0, 'split': 0, 'unknown_period': 4, 'conflicts': 0}))
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-DATE-D9' and ctx.acc['review_items'][0]['who_confirms'] == 'auditor'
    assert ctx.acc['requests'][0]['record_type'] == 'time_and_overtime_record' and ctx.acc['dq'][0]['kind'] == 'missing' and ctx.vars['date_review'] is True


def test_conflict_goes_to_review():
    def dc(**kw):
        d = {'audit_period': {'from': '2025-03-01', 'to': '2026-02-28'}, 'counts': {'used': 5, 'out_of_period': 0, 'split': 0, 'unknown_period': 0, 'conflicts': 0}, 'out_of_period': [], 'split': [], 'unknown_period': [], 'conflicts': []}
        d.update(kw); return d
    def go(d, register=()):
        ev = make(); ev.case.labels = []; ev.case.register = list(register); ctx, entry = run(RULE, ev, vars_={'date_check': d}); return ctx, entry
    ctx, _ = go(dc(conflicts=[{'subject': 'E2', 'attribute': 'title', 'statements': [], 'interval_used': 'x', 'held_findings': ['F11-E2-GAP']}], counts={'used': 5, 'out_of_period': 0, 'split': 0, 'unknown_period': 0, 'conflicts': 1}))
    item = ctx.acc['review_items'][0]
    assert item['item_id'] == 'RV-CONFLICT-E2-title-1' and item['finding_instance'] == 'F11-E2-GAP' and ctx.vars['held_findings'] == ['F11-E2-GAP'] and ctx.vars['date_review'] is True


def test_audit_period_must_match():
    def dc(**kw):
        d = {'audit_period': {'from': '2025-03-01', 'to': '2026-02-28'}, 'counts': {'used': 5, 'out_of_period': 0, 'split': 0, 'unknown_period': 0, 'conflicts': 0}, 'out_of_period': [], 'split': [], 'unknown_period': [], 'conflicts': []}
        d.update(kw); return d
    def go(d, register=()):
        ev = make(); ev.case.labels = []; ev.case.register = list(register); ctx, entry = run(RULE, ev, vars_={'date_check': d}); return ctx, entry
    with pytest.raises(R.RuleError): go(dc(audit_period={'from': '2025-04-01', 'to': '2026-03-31'}))


def test_set_aside_raises_an_issue():
    def dc(**kw):
        d = {'audit_period': {'from': '2025-03-01', 'to': '2026-02-28'}, 'counts': {'used': 5, 'out_of_period': 0, 'split': 0, 'unknown_period': 0, 'conflicts': 0}, 'out_of_period': [], 'split': [], 'unknown_period': [], 'conflicts': []}
        d.update(kw); return d
    def go(d, register=()):
        ev = make(); ev.case.labels = []; ev.case.register = list(register); ctx, entry = run(RULE, ev, vars_={'date_check': d}); return ctx, entry
    gone = {'document_id': 'D3', 'record_type': 'payroll_register', 'count': 2, 'period': {'from': '2024-01-01', 'to': '2024-12-31'}, 'paths': ['workers[0].pay_components[0].amount'], 'reason': 'The record covers 2024, outside the audit period. It is set aside'}
    ctx, _ = go(dc(out_of_period=[dict(gone)]))
    assert ctx.acc['dq'][0]['rule'] == 2 and ctx.acc['dq'][0]['issue_id'] == 'DQ1' and not ctx.acc['review_items']
    ctx, _ = go(dc(out_of_period=[dict(gone)]), register=[{'issue_id': 'DQ7', 'documents': ['D3'], 'rule': 2}])   # an issue the case already registered is cited, not repeated
    assert not ctx.acc.get('dq')
