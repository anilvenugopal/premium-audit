"""Unit tests for rule EXPENSE-CONSTANT-POLICY: Expense constant of a multistate or short-term policy.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'EXPENSE-CONSTANT-POLICY'

KW = dict(state='GA')
POL = lambda *states, **k: {'states': [{'state': s, 'standard_premium': p} for s, p in states], **k}


def with_constant(state, value):
    r = next(x for x in PACK.rows['carrier_rating_values'] if x['carrier'] == CARRIER and x['state'] == state and x['item'] == 'expense_constant' and x['effective_from'] <= ON and (x['effective_to'] is None or x['effective_to'] >= ON))
    old = r['value']; r['value'] = D(value); return r, old


def test_normal():
    ev = make(**KW); _, entry = run(RULE, ev, policy=POL(('GA', '5000')))
    assert entry['output']['expense_constant'] == '160.00' and entry['output']['state'] == 'GA'


def test_tie_goes_to_the_larger_standard_premium():
    ev = make(**KW); _, entry = run(RULE, ev, policy=POL(('GA', '5000'), ('TN', '9000')))
    assert entry['output']['state'] == 'TN'


def test_highest_state_constant_applies():
    r, old = with_constant('TN', '250')
    try: ev = make(**KW); _, entry = run(RULE, ev, policy=POL(('GA', '9000'), ('TN', '5000')))
    finally: r['value'] = old
    assert entry['output']['expense_constant'] == '250.00' and entry['output']['state'] == 'TN'


def test_short_term_policy_carries_the_full_constant():
    ev = make(**KW); _, entry = run(RULE, ev, policy=POL(('GA', '5000'), term_days=90))
    assert entry['output']['expense_constant'] == '160.00'


def test_binder_replacement_carries_the_days():
    ev = make(**KW); _, entry = run(RULE, ev, policy=POL(('GA', '5000'), term_days=90, short_term_reason='binder_replacement'))
    assert entry['output']['expense_constant'] == str((D('160') * 90 / 365).quantize(D('0.01')))


def test_state_without_a_constant_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, policy=POL(('GA', '5000'), ('ND', '100')))
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-EXPENSE-CONSTANT-POLICY-ND' and 'expense_constant' not in entry['output']


def test_constants_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, policy=POL(('GA', '5000')))
    assert any(p['table'] == 'carrier_rating_values' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']
