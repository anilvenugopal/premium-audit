"""Unit tests for rule PS-EXPENSE-CONSTANT: Expense constant.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-EXPENSE-CONSTANT'


def test_normal():
    ev = make(); ctx, entry = run(RULE, ev, exp={}, vars_={'std': D('1000'), 'disc': D('50'), 'steps_on': True})
    ec = row('carrier_rating_values', carrier=CARRIER, state='GA', item='expense_constant')['value']
    assert ctx.vars['ec'] == ec and ctx.acc['steps'][0]['output'] == float(D('950') + ec)


def test_version_boundary():
    check_version_boundary(RULE)


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'


PRAIRIE = 'Prairie Shield Casualty Company'


def _several(states, exp, carrier=CARRIER, on=ON, state='GA'):
    ev = make(on=on, state=state, carrier=carrier); ev.spec['policy']['states_3a'] = states
    ctx, entry = run(RULE, ev, exp=exp, vars_={'std': D('1000'), 'disc': D('0'), 'steps_on': True}); return ctx


def test_several_states_carry_the_highest_constant():
    on = dt.date(2025, 6, 1); ctx = _several(['LA', 'OK'], {('LA', '8810'): D('1000'), ('OK', '8810'): D('1000')}, carrier=PRAIRIE, on=on, state='LA')
    ec = lambda s: PACK.one('carrier_rating_values', on, carrier=PRAIRIE, state=s, item='expense_constant')['value']
    assert ec('OK') > ec('LA') and ctx.vars['ec'] == ec('OK') and ctx.acc['steps'][0]['state'] == 'OK'


def test_one_state_carries_its_own_constant():
    on = dt.date(2025, 6, 1); ctx = _several(['LA'], {('LA', '8810'): D('1000')}, carrier=PRAIRIE, on=on, state='LA')
    assert ctx.vars['ec'] == PACK.one('carrier_rating_values', on, carrier=PRAIRIE, state='LA', item='expense_constant')['value']


def test_equal_constants_go_to_the_state_with_the_larger_standard_premium():
    ctx = _several(['GA', 'TN'], {('GA', '8810'): D('1000'), ('TN', '8810'): D('5000')})
    assert ctx.acc['steps'][0]['state'] == 'TN'
