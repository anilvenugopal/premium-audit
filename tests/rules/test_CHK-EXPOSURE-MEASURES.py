"""Unit tests for rule CHK-EXPOSURE-MEASURES: Exposure measures check.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'CHK-EXPOSURE-MEASURES'


def test_normal():
    ctx, entry = run(RULE, make())
    assert ctx.acc['checks'] and ctx.acc['checks'][0][0] == 'exposure_measures'
    assert entry['rule_id'] == RULE


def test_version_boundary():
    check_version_boundary(RULE)


def test_declares_its_fields():
    ctx, _ = run(RULE, make())
    fields = ctx.acc['checks'][0][1]
    assert len(fields) >= 1 and all(isinstance(f, str) for f in fields)
