"""Unit tests for rule F6: Independent contractor treated as an employee.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F6'


def test_normal():
    x = {'payee_id': 'P1', 'state': 'GA', 'class_code': '5551', 'payments': []}; kw = dict(contractors=[(x, D('8000'))])
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F6-P1' and f['exposure_change'] == 8000.0


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
