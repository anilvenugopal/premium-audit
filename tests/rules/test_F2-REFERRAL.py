"""Unit tests for rule F2-REFERRAL: Referral for suspected understatement.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F2-REFERRAL'


def test_normal():
    ctx, _ = run(RULE, make(), vars_={'f2': ['F2-CASH'], 'ex': {'fraud_flag': 'Cash payments with crew memos'}})
    assert ctx.acc['flags'][0]['flag'] == 'refer_fraud' and ctx.acc['review_items'][0]['who_confirms'] == 'special_investigations'


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
