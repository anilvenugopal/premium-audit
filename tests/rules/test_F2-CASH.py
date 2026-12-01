"""Unit tests for rule F2-CASH: Cash payments for crew labor.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F2-CASH'


def test_normal():
    ev = make(cash_payments=[{'date': '2025-05-09', 'amount': 3000}, {'date': '2024-01-01', 'amount': 99}]); ctx, entry = run(RULE, ev)
    f = ctx.acc['findings'][0]
    assert (f['instance_id'], f['exposure_change']) == ('F2-CASH', 3000.0) and entry['output']['payments'] == 1


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
