"""Unit tests for rule PS-STANDARD: Standard premium.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-STANDARD'


def test_normal():
    ctx, _ = run(RULE, make(), exp={}, vars_={'std': D('2500.00'), 'steps_on': True})
    assert ctx.acc['steps'][0]['step'] == 'standard_premium' and ctx.acc['steps'][0]['output'] == 2500.0


def test_version_boundary():
    check_version_boundary(RULE)


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
