"""Unit tests for rule F1: Exposure differs from the estimate.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F1'


def test_normal():
    ev = make(estimates={('GA', '5551'): D(100000)}); ctx, entry = run(RULE, ev, aud={('GA', '5551'): D(120000)})
    f = ctx.acc['findings'][0]
    assert (f['finding_id'], f['direction'], f['exposure_change']) == ('F1', 'up', 20000.0)
    assert f['premium_change'] == float(E.m(D(20000) / 100 * ev.rate('GA', '5551') * ev.mod))


def test_version_boundary():
    check_version_boundary(RULE)


def test_floor_below():
    floor = row('rule_parameters', rule_id='finding_rounding_floor')['value']; ev = make(estimates={('GA', '5551'): D(100000)})
    ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(100000) + floor - D("0.01")})
    assert len(ctx.acc['findings']) == 0


def test_floor_at():
    floor = row('rule_parameters', rule_id='finding_rounding_floor')['value']; ev = make(estimates={('GA', '5551'): D(100000)})
    ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(100000) + floor })
    assert len(ctx.acc['findings']) == 1


def test_nothing_to_do():
    check_nothing_to_do(RULE)
