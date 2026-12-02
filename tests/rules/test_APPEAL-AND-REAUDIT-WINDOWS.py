"""Unit tests for rule APPEAL-AND-REAUDIT-WINDOWS: Appeal and re-audit windows.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'APPEAL-AND-REAUDIT-WINDOWS'

KW = dict(state='GA')
RQ = lambda kind, on, **k: {'state': 'GA', 'kind': kind, 'policy_end': '2026-02-28', 'request_date': on, **k}


def windows(ev, *reqs):
    ctx, entry = run(RULE, ev, requests=list(reqs)); return ctx.acc['windows'], entry


def test_request_inside_the_window():
    w, _ = windows(make(**KW), RQ('classification_request', '2027-02-28')); assert w[0]['allowed'] and w[0]['limit'] == '2027-02-28'


def test_request_outside_the_window():
    w, entry = windows(make(**KW), RQ('classification_request', '2027-03-01')); assert not w[0]['allowed'] and entry['output']['refused'] == 1


def test_north_carolina_row_is_used():
    w, entry = windows(make(state='NC'), RQ('classification_request', '2027-02-28', state='NC'))
    assert w[0]['allowed'] and any(p['key']['rule_id'] == 'classification_request_months_after_term' and p['key']['state'] == 'NC' for p in entry['parameters'] if p['table'] == 'classification_rules')


def test_reaudit_inside_three_years():
    w, _ = windows(make(**KW), RQ('reaudit', '2029-02-28')); assert w[0]['allowed']


def test_reaudit_after_three_years_is_refused():
    w, _ = windows(make(**KW), RQ('reaudit', '2029-03-01')); assert not w[0]['allowed']


def test_exception_allows_the_audit():
    w, _ = windows(make(**KW), RQ('reaudit', '2030-01-01', exception=True)); assert w[0]['allowed']


def test_louisiana_reads_the_audit_clock():
    ev = make(state='LA', on=dt.date(2025, 7, 1)); w, entry = windows(ev, RQ('reaudit', '2029-02-28', state='LA'))
    assert w[0]['allowed'] and any(p['table'] == 'audit_clock' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
