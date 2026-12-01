"""Unit tests for rule F7-LIMIT: Officer payroll limits.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F7-LIMIT'


def test_normal():
    lim = row('officer_limits', state='GA', owner_type='executive_officer'); wk_ = D(52); cap = E.m(lim['weekly_maximum'] * wk_)
    p = {'id': '401', 'state': 'GA', 'class': {'audited': '8810'}, 'officer': {'owner_type': 'executive_officer'}}
    ctx, entry = run(RULE, make(), aud={('GA', '8810'): D(300000)}, wk=work(officer_cap=[(p, D(300000), cap, lim, wk_)]))
    f = ctx.acc['findings'][0]
    assert (f['instance_id'], f['finding_id'], f['direction']) == ('F7-401', 'F7', 'down') and f['exposure_change'] == float(cap - D(300000))
    assert any(e['table'] == 'officer_limits' for e in entry['parameters'])


def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    check_nothing_to_do(RULE, 'WC')
