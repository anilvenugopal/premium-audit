"""Unit tests for rule F3: Wrong classification.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F3'


def test_normal():
    p = {'id': '300', 'state': 'GA', 'class': {'insured': '8810', 'audited': '5551'}}; kw = dict(reclass=[(p, D('40000'), {'8810': D(1)}, {'5551': D(1)}, None)])
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(60000), ('GA', '8810'): D(300000)}, wk=work(**kw))
    f = ctx.acc['findings'][0]
    assert f['instance_id'] == 'F3-300' and f['finding_id'] == 'F3' and f['direction'] == 'up'


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
