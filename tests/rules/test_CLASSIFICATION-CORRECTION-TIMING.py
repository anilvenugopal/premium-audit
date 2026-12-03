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


def _case(found_at='2026-04-20T00:00:00Z', insured='8810', audited='5551', cfg=None):
    """An evaluation with one worker whose audited class differs from the reported class. The policy ran from 1 March 2025 to 1 March 2026."""
    ev = make(state='GA'); ev.spec['audit'] = {'completed_at': found_at}; ev.spec['policy'].update(effective='2025-03-01', expiration='2026-03-01')
    ev.spec['classification_timing'] = {} if cfg is None else cfg
    ev.truth.people = [{'id': '7', 'entity': 'E1', 'state': 'GA', 'class': {'insured': insured, 'audited': audited, 'finding': 'F3'}}]
    return ev


def test_case_defers_a_raising_correction_found_after_the_term():
    ev = _case(); got = ev.deferred_corrections()
    assert list(got) == ['F3-7'] and got['F3-7']['applies_from'] == 'renewal' and got['F3-7']['window'] == 'last_90_days'


def test_case_does_not_defer_a_correction_that_lowers_premium():
    assert _case(insured='5551', audited='8810').deferred_corrections() == {}


def test_case_does_not_defer_after_a_misrepresentation():
    assert _case(cfg={'misrepresentation': True}).deferred_corrections() == {}


def test_case_without_the_check_defers_nothing():
    ev = _case(); del ev.spec['classification_timing']; assert ev.deferred_corrections() == {}


def test_correction_record_gives_the_renewal_date_and_the_finding_type():
    ev = _case(); ctx = E.Ctx(ev, {}, {}, work()); ev.engine.run(RULE, ctx, corrections=ev.timing_items({}))
    rec = ev.correction_records(ctx)[0]
    assert (rec['finding_id'], rec['instance_id'], rec['direction'], rec['applies_from']) == ('F3', 'F3-7', 'up', '2026-03-01')


def test_next_term_rates_a_deferred_correction_in_the_corrected_class():
    ev = _case(); amt = D('10000.00'); w = work(deferred=[(ev.truth.people[0], amt, {'8810': D(1)}, {'5551': D(1)}, {})])
    nt = ev.next_term({('GA', '8810'): amt}, w); assert nt == {('GA', '5551'): amt}
