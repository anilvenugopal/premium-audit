"""Unit tests for rule PS-MANUAL: Manual premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-MANUAL'


def test_normal():
    ev = make(); exp = {('GA', '5551'): D(100000)}; ctx, entry = run(RULE, ev, exp=exp, vars_={'steps_on': True})
    assert ctx.vars['man'] == E.m(D(100000) / 100 * ev.rate('GA', '5551'))
    assert ctx.acc['steps'][0]['step'] == 'manual_premium' and any(e['table'] == 'loss_costs' for e in entry['parameters'])


def test_version_boundary():
    check_version_boundary(RULE)


def test_rounding_half_up():
    ev = make(); rate = ev.rate('GA', '5551')
    v = next(D(i) / 100 for i in range(1, 100000) if (D(i) / 100 * rate / 100 * 1000) % 10 == 5)   # a payroll whose premium ends in exactly half a cent
    ctx, _ = run(RULE, ev, exp={('GA', '5551'): v})
    exact = v / 100 * rate
    assert ctx.vars['man'] == exact.quantize(D('0.01'), rounding='ROUND_HALF_UP') and ctx.vars['man'] > exact


def test_nothing_to_do():
    ctx, _ = run(RULE, make(), exp={})
    assert ctx.vars['man'] == 0


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
