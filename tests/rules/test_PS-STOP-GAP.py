"""Unit tests for rule PS-STOP-GAP: Stop gap employers liability.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-STOP-GAP'


def test_normal():
    ev = make(state='OR', on=dt.date(2025, 9, 1)); ev.carrier = 'Pacific Crest Indemnity Company'; ev.engine.dates['policy_effective_date'] = ev.as_of
    rate = ev.pack.one('carrier_rating_values', ev.as_of, carrier=ev.carrier, state='WA', item='stop_gap_rate')['value']
    ctx, _ = run(RULE, ev, wk=work(stop_gap={'WA': D(50000)}), vars_={'fin': D(1000), 'dep': D(0), 'steps_on': True}, facts={'has_stop_gap': True})
    assert ctx.vars['fin'] == D(1000) + E.m(D(50000) / 100 * rate) and ctx.acc['steps'][-1]['step'] == 'stop_gap'


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(); ctx, _ = run(RULE, ev, vars_={'fin': D(1000), 'dep': D(0)})
    assert ctx.vars['fin'] == D(1000)
