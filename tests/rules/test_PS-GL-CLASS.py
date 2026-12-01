"""Unit tests for rule PS-GL-CLASS: General liability class premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-GL-CLASS'


def test_normal():
    ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); exp = {('NY', '91583'): D(100000)}
    ctx, entry = run(RULE, ev, exp=exp, vars_={'steps_on': True})
    assert ctx.vars['std'] == E.m(D(100000) / 1000 * ev.rate('NY', '91583')) and ctx.acc['steps'][0]['step'] == 'gl_class_premium'


def test_version_boundary():
    check_version_boundary(RULE)


def test_rounding_places():
    ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); exp = {('NY', '91583'): D(100000)}
    places = int(row('rule_parameters', rule_id='gl_rate_rounding_places')['value']); rate = ev.rate('NY', '91583')
    assert rate == rate.quantize(D(1).scaleb(-places))


def test_missing_input_holds():
    ctx, entry = run(RULE, make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'))
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
