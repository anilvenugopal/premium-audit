"""Unit tests for rule F8-TIPS: Tips counted as payroll.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F8-TIPS'


def test_normal():
    ev = make(); ctx, entry = run(RULE, ev, aud={('GA', '5551'): D(50000)}, wk=work(tips_included=D('120.00'), tips_by={('GA', '5551'): D('120.00')}))
    f = ctx.acc['findings'][0]
    assert (f['instance_id'], f['direction'], f['exposure_change']) == ('F8-TIPS', 'up', 120.0) and f['premium_change'] > 0
    assert entry['output']['wage'] == str(row('rule_parameters', rule_id='federal_minimum_wage')['value'])


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
