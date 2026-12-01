"""Unit tests for rule F7-EXCL: Officer exemption ended.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F7-EXCL'


def test_normal():
    p = {'id': '401', 'state': 'GA', 'class': {'audited': '8810'}, 'officer': {'checks': []}}; kw = dict(officer_after_exclusion=[(p, dt.date(2025, 5, 1), D('4000'))])
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F7-401' and f['direction'] == 'up' and f['exposure_change'] == 4000.0


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
