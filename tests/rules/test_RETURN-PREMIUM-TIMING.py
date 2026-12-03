"""Unit tests for rule RETURN-PREMIUM-TIMING: Deadline to return premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'RETURN-PREMIUM-TIMING'

KW = dict(state='CA')
days = lambda: int(PACK.one('audit_clock', ON, state='CA')['refund_deadline_business_days'])


def expected(start, n):
    d = start
    while n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5: n -= 1
    return d


def test_normal():
    ev = make(**KW); _, entry = run(RULE, ev, refund={'state': 'CA', 'audit_completed_on': '2026-03-02'})
    assert entry['output']['refund_deadline'] == expected(dt.date(2026, 3, 2), days()).isoformat() and entry['output']['business_days'] == days()


def test_over_a_weekend():
    ev = make(**KW); _, entry = run(RULE, ev, refund={'state': 'CA', 'audit_completed_on': '2026-03-06'})
    assert dt.date.fromisoformat(entry['output']['refund_deadline']).weekday() < 5


def test_state_without_a_deadline_goes_to_review():
    ev = make(state='GA'); ctx, entry = run(RULE, ev, refund={'state': 'GA', 'audit_completed_on': '2026-03-02'})
    assert 'refund_deadline' not in entry['output'] and ctx.acc['review_items'][0]['item_id'] == 'RV-RETURN-PREMIUM-TIMING-GA'


def test_deadline_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, refund={'state': 'CA', 'audit_completed_on': '2026-03-02'})
    assert any(p['table'] == 'audit_clock' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))


def test_pennsylvania_row():
    ev = make(state='PA'); n = int(PACK.one('audit_clock', ON, state='PA')['refund_deadline_business_days'])
    _, entry = run(RULE, ev, refund={'state': 'PA', 'audit_completed_on': '2026-05-29'})
    assert entry['output']['business_days'] == n and entry['output']['refund_deadline'] == expected(dt.date(2026, 5, 29), n).isoformat()


def _given(cls, state, code, asked=True):
    ev = make(cls=cls, state=state); ev.spec['audit'] = {'completed_at': '2026-05-06T00:00:00Z'}
    if asked: ev.spec['return_premium_deadline'] = True
    ctx = E.Ctx(ev, {}, {}, work()); ctx.vars['code'] = code
    return ev, ctx, ev.refund_given(ctx)


def test_runs_for_a_general_liability_audit():
    ev, ctx, given = _given(E.GLEvaluation, 'NC', 'complete_return_premium'); ev.engine.trace = []
    ev.run_stage('collectability', ctx, **given)
    entry = [t for t in ev.engine.trace if t['rule_id'] == RULE]
    assert len(entry) == 1 and entry[0]['output']['business_days'] == int(PACK.one('audit_clock', ON, state='NC')['refund_deadline_business_days'])


def test_only_for_a_return_premium_when_the_case_asks():
    assert _given(E.Evaluation, 'PA', 'complete_additional_premium')[2] == {}
    assert _given(E.Evaluation, 'PA', 'complete_return_premium', asked=False)[2] == {}
    assert _given(E.Evaluation, 'PA', 'complete_return_premium')[2]['refund']['audit_completed_on'] == '2026-05-06'
