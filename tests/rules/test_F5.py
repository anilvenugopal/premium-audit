"""Unit tests for rule F5: Uninsured subcontractor.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F5'


def test_normal():
    s = {'id': 'S1', 'state': 'GA', 'class_code': '5551', 'subcontract_type': 'labor_only', 'name': 'Sub One'}; kw = dict(uninsured=[(s, D('9000'), D('0.9'))])
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F5-S1' and f['direction'] == 'up' and f['exposure_change'] == 9000.0


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
