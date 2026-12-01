"""Unit tests for rule F12: General liability basis error.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F12'


def test_normal():
    ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); ev.estimates = {('NY', '91583'): D(100000), ('NY', '91342'): D(50000)}
    ctx, _ = run(RULE, ev, aud={('NY', '91583'): D(130000), ('NY', '91342'): D(60000)}, wk=work(uninsured=[]))
    ids = {f['instance_id']: f['finding_id'] for f in ctx.acc['findings']}
    assert ids == {'F12-NY-91583': 'F12', 'F1-NY-91342': 'F1'}


def test_version_boundary():
    check_version_boundary(RULE)


def test_floor_below():
    floor = row('rule_parameters', rule_id='finding_rounding_floor')['value']; ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); ev.estimates = {('NY', '91583'): D(100000)}
    ctx, _ = run(RULE, ev, aud={('NY', '91583'): D(100000) + floor - D("0.01")}, wk=work(uninsured=[]))
    assert len(ctx.acc['findings']) == 0


def test_floor_at():
    floor = row('rule_parameters', rule_id='finding_rounding_floor')['value']; ev = make(E.GLEvaluation, on=dt.date(2025, 6, 1), state='NY', carrier='Allegheny Atlantic Insurance Company'); ev.estimates = {('NY', '91583'): D(100000)}
    ctx, _ = run(RULE, ev, aud={('NY', '91583'): D(100000) + floor }, wk=work(uninsured=[]))
    assert len(ctx.acc['findings']) == 1


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'GL')
