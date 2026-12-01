"""Unit tests for rule PS-MINIMUM: Minimum premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-MINIMUM'


def test_normal():
    ev = make(); exp = {('GA', '5551'): D(100000)}; cv = lambda i: row('carrier_rating_values', carrier=CARRIER, state='GA', item=i)['value']
    minp = min(ev.rate('GA', '5551') * cv('minimum_premium_multiplier') + cv('expense_constant'), cv('minimum_premium_maximum'))
    ec = cv('expense_constant'); ctx, _ = run(RULE, ev, exp=exp, vars_={'std': D('20000'), 'disc': D(0), 'ec': ec, 'tc': D(0), 'steps_on': True})
    assert ctx.vars['fin'] == E.m(D('20000') + ec)


def test_version_boundary():
    check_version_boundary(RULE)


def test_minimum_applies():
    ev = make(); exp = {('GA', '5551'): D(100000)}; cv = lambda i: row('carrier_rating_values', carrier=CARRIER, state='GA', item=i)['value']
    minp = min(ev.rate('GA', '5551') * cv('minimum_premium_multiplier') + cv('expense_constant'), cv('minimum_premium_maximum'))
    ec = cv('expense_constant'); ctx, _ = run(RULE, ev, exp=exp, vars_={'std': D('1'), 'disc': D(0), 'ec': ec, 'tc': D(0)})
    assert ctx.vars['fin'] == E.m(minp)


def test_minimum_does_not_apply():
    ev = make(); exp = {('GA', '5551'): D(100000)}; cv = lambda i: row('carrier_rating_values', carrier=CARRIER, state='GA', item=i)['value']
    minp = min(ev.rate('GA', '5551') * cv('minimum_premium_multiplier') + cv('expense_constant'), cv('minimum_premium_maximum'))
    ec = cv('expense_constant'); big = minp + 5000; ctx, _ = run(RULE, ev, exp=exp, vars_={'std': big, 'disc': D(0), 'ec': ec, 'tc': D(0)})
    assert ctx.vars['fin'] == E.m(big + ec)


def test_cap():
    ev = make(); exp = {('GA', '5551'): D(100000)}; cv = lambda i: row('carrier_rating_values', carrier=CARRIER, state='GA', item=i)['value']
    minp = min(ev.rate('GA', '5551') * cv('minimum_premium_multiplier') + cv('expense_constant'), cv('minimum_premium_maximum'))
    cap = cv('minimum_premium_maximum'); ctx, _ = run(RULE, ev, exp={('GA', '5551'): D(100000)}, vars_={'std': D(0), 'disc': D(0), 'ec': D(0), 'tc': D(0)})
    assert ctx.vars['fin'] <= cap


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
