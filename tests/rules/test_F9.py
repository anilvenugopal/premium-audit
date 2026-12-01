"""Unit tests for rule F9: Leased or temporary labor not accounted for.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F9'


def test_normal():
    l = {'id': 'L1', 'state': 'GA', 'class_code': '5551', 'firm': 'Temp Staffing', 'covered_through': '2025-06-30'}; kw = dict(leased=[(l, D('5000'))])
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F9-L1' and f['status'] == 'indeterminate' and ctx.acc['review_items']


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
