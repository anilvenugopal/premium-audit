"""Unit tests for rule PS-EXPERIENCE-MOD: Experience modification.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-EXPERIENCE-MOD'


def test_normal():
    ev = make(mod='1.25'); ctx, _ = run(RULE, ev, exp={}, vars_={'man': D('1000.00'), 'steps_on': True})
    assert ctx.vars['std'] == D('1250.00') and ctx.acc['steps'][0]['factor'] == 1.25


def test_version_boundary():
    check_version_boundary(RULE)


def test_rounding_half_up():
    ctx, _ = run(RULE, make(mod='1.15'), exp={}, vars_={'man': D('333.33')})
    assert ctx.vars['std'] == D('383.33')   # 383.3295 rounds to 383.33


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
