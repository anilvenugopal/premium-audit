"""Unit tests for rule PS-TERRORISM: Terrorism and catastrophe charges.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-TERRORISM'


def test_normal():
    ev = make(); exp = {('GA', '5551'): D(100000)}; ctx, _ = run(RULE, ev, exp=exp, vars_={'std': D('1000'), 'disc': D(0), 'ec': D(0), 'steps_on': True})
    t_ = row('state_misc_values', state='GA', item='terrorism_advisory_loss_cost')['value']; c_ = row('state_misc_values', state='GA', item='catastrophe_advisory_loss_cost')['value']
    assert ctx.vars['tc'] == E.m(D(100000) / 100 * t_) + E.m(D(100000) / 100 * c_) > 0


def test_version_boundary():
    check_version_boundary(RULE)


def test_independent_bureau_state_has_none():
    ev = make(state='CA'); ctx, _ = run(RULE, ev, exp={('CA', '8810'): D(100000)}, vars_={'std': D('1000'), 'disc': D(0), 'ec': D(0)})
    assert ctx.vars['tc'] == 0


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
