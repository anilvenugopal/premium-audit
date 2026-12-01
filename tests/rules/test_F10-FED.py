"""Unit tests for rule F10-FED: Federal exposure without an endorsement.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F10-FED'


def test_normal():
    p = {'id': '3', 'state': 'GA', 'class': {'audited': '5551'}}; kw = dict(federal=[(p, D('9000'))])
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F10-FED-3' and f['status'] == 'indeterminate' and [x['flag'] for x in ctx.acc['flags']] == ['coverage_gap', 'refer_underwriting']


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
