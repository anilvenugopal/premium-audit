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
