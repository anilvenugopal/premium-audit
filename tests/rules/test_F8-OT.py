"""Unit tests for rule F8-OT: Overtime premium excluded.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F8-OT'


def test_normal():
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(50000)}, wk=work(ot_premium=D('300.00'), ot_by={('GA', '5551'): D('300.00')}))
    f = ctx.acc['findings'][0]
    assert (f['instance_id'], f['direction'], f['exposure_change']) == ('F8-OT', 'down', -300.0) and f['premium_change'] < 0


def test_version_boundary():
    check_version_boundary(RULE)


def test_divisor_from_table():
    ctx, entry = run(RULE, make(), aud={('GA', '5551'): D(50000)}, wk=work(ot_premium=D('300.00'), ot_by={('GA', '5551'): D('300.00')}))
    assert D(entry['output']['divisor']) == row('rule_parameters', rule_id='overtime_premium_divisor')['value']
    assert {'table': 'rule_parameters', 'key': {'rule_id': 'overtime_premium_divisor', 'effective_from': '2024-01-01'}} in entry['parameters']


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
