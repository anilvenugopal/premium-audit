"""Unit tests for rule F-DECLARED: Findings the case declares.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F-DECLARED'


def test_normal():
    ctx, _ = run(RULE, make(), vars_={'ex': {'extra_findings': [{'instance_id': 'X-1', 'finding_id': 'F2'}]}})
    assert ctx.acc['findings'] == [{'instance_id': 'X-1', 'finding_id': 'F2'}]


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
