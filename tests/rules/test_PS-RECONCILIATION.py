"""Unit tests for rule PS-RECONCILIATION: Reconciliation of the premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-RECONCILIATION'


def test_normal():
    ev = make(estimates={('GA', '5551'): D(100000)}); aud = {('GA', '5551'): D(120000)}; fin = ev.premium(aud)[1]
    ctx, _ = run(RULE, ev, aud=aud, vars_={'fin': fin})
    assert ctx.vars['recon']['final_premium'] == float(fin) and ctx.vars['recon']['steps']


def test_version_boundary():
    check_version_boundary(RULE)


def test_residual_is_zero():
    ev = make(estimates={('GA', '5551'): D(100000)}); aud = {('GA', '5551'): D(120000)}; fin = ev.premium(aud)[1]
    ctx, _ = run(RULE, ev, aud=aud, vars_={'fin': fin})
    assert ctx.vars['recon']['residual'] == 0.0
