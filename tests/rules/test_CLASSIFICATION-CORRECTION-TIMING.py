"""Unit tests for rule CLASSIFICATION-CORRECTION-TIMING: Timing of classification corrections.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'CLASSIFICATION-CORRECTION-TIMING'

KW = dict(state='GA')
CO = lambda found, **k: {'finding_id': 'F3-1', 'state': 'GA', 'direction': 'raises_premium', 'policy_start': '2025-03-01', 'policy_end': '2026-03-01', 'discovered_on': found, **k}


def applies(ev, found, **k):
    ctx, _ = run(RULE, ev, corrections=[CO(found, **k)]); return ctx.acc['corrections'][0]


def test_lowers_premium_from_inception():
    assert applies(make(**KW), '2025-11-01', direction='lowers_premium')['applies_from'] == '2025-03-01'


def test_raises_in_first_120_days():
    c = applies(make(**KW), '2025-04-15'); assert (c['applies_from'], c['window']) == ('2025-03-01', 'first_120_days')


def test_raises_after_120_days_from_discovery():
    c = applies(make(**KW), '2025-09-17'); assert (c['applies_from'], c['window']) == ('2025-09-17', 'after_120_days_until_last_90_days')


def test_raises_in_last_90_days_goes_to_renewal():
    c = applies(make(**KW), '2025-12-31'); assert (c['applies_from'], c['window']) == ('renewal', 'last_90_days')


def test_misrepresentation_goes_back_to_inception():
    assert applies(make(**KW), '2025-12-31', misrepresentation=True)['applies_from'] == '2025-03-01'


def test_construction_risk_goes_back_to_inception():
    assert applies(make(**KW), '2025-09-17', risk_type='construction')['applies_from'] == '2025-03-01'


def test_reallocation_is_not_a_correction():
    c = applies(make(**KW), '2025-12-31', reallocation=True); assert c['applies_from'] == '2025-03-01' and c['window'] == 'any_time'


def test_florida_counts_from_endorsement():
    ev = make(state='FL'); assert applies(ev, '2025-09-17', state='FL', endorsement_date='2025-10-01')['applies_from'] == '2025-10-01'


def test_california_counts_three_months():
    ev = make(state='CA'); assert applies(ev, '2025-05-20', state='CA')['applies_from'] == '2025-03-01'
    assert applies(make(state='CA'), '2025-09-17', state='CA')['applies_from'] == '2025-09-17'


def test_timing_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, corrections=[CO('2025-09-17')])
    assert any(p['table'] == 'classification_correction' for p in entry['parameters']) and entry['output']['decided'] == 1

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
