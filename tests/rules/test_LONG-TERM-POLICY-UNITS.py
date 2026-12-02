"""Unit tests for rule LONG-TERM-POLICY-UNITS: Policies longer than one year.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'LONG-TERM-POLICY-UNITS'

KW = dict(state='GA')
PL = lambda start, end, **k: {'start': start, 'end': end, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, policy=PL('2025-03-01', '2026-05-01'))
    assert entry['output']['units'] == 2 and [u['from'] for u in ctx.acc['policy_units']] == ['2025-03-01', '2026-03-01'] and ctx.acc['policy_units'][1]['to'] == '2026-05-01'


def test_one_year_policy_is_not_split():
    ev = make(**KW); ctx, entry = run(RULE, ev, policy=PL('2025-03-01', '2026-03-01'))
    assert entry['output']['units'] == 1 and not ctx.acc.get('policy_units')


def test_exactly_at_the_threshold_is_not_split():
    limit = int(PACK.one('date_rules', ON, rule_id='long_term_policy_threshold_days')['value'])
    ev = make(**KW); _, a = run(RULE, ev, policy=PL('2025-03-01', (dt.date(2025, 3, 1) + dt.timedelta(days=limit)).isoformat()))
    _, b = run(RULE, make(**KW), policy=PL('2025-03-01', (dt.date(2025, 3, 1) + dt.timedelta(days=limit + 1)).isoformat()))
    assert a['output']['units'] == 1 and b['output']['units'] == 2


def test_three_year_fixed_rate_keeps_inception_rates():
    ev = make(**KW); ctx, entry = run(RULE, ev, policy=PL('2025-03-01', '2028-03-01', fixed_rate=True))
    assert entry['output']['units'] == 3 and {u['rates_as_of'] for u in ctx.acc['policy_units']} == {'2025-03-01'} and entry['output']['inception_rates'] is True


def test_anniversary_date_before_the_cut_off():
    ev = make(**KW); _, old = run(RULE, ev, policy=PL('2016-01-01', '2017-03-01')); _, new = run(RULE, make(**KW), policy=PL('2025-03-01', '2026-05-01'))
    assert old['output']['anniversary_rating_date'] == '2016-01-01' and new['output']['anniversary_rating_date'] == 'None'


def test_threshold_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, policy=PL('2025-03-01', '2026-05-01'))
    assert {p['key']['rule_id'] for p in entry['parameters'] if p['table'] == 'date_rules'} == {'long_term_policy_threshold_days', 'no_anniversary_rating_date_from'}

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
