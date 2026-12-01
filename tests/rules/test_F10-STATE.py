"""Unit tests for rule F10-STATE: Work in a state not on Item 3A or 3C.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F10-STATE'


def test_normal():
    kw = dict(unlisted={('TN', '5551'): D('7000')})
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F10-TN-5551' and f['status'] == 'indeterminate' and ctx.acc['flags'][0]['flag'] == 'coverage_gap'


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
