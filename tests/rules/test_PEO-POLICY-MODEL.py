"""Unit tests for rule PEO-POLICY-MODEL: Employee leasing policy model.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PEO-POLICY-MODEL'

KW = dict(state='GA')
FM = lambda model, fid='F1': {'firm_id': fid, 'firm_name': 'Staffing Partners', 'policy_model': model}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, firms=[FM('multiple_coordinated')])
    assert ctx.acc['audit_levels'] == [{'firm_id': 'F1', 'level': 'client'}] and entry['output']['client_level'] == 1 and not ctx.acc['review_items']


def test_multiple_peo_policies_are_audited_at_client_level():
    ev = make(**KW); ctx, _ = run(RULE, ev, firms=[FM('multiple_peo')])
    assert ctx.acc['audit_levels'][0]['level'] == 'client'


def test_master_policy_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, firms=[FM('master')])
    assert ctx.acc['audit_levels'][0]['level'] == 'peo' and ctx.acc['review_items'][0]['item_id'] == 'RV-PEO-POLICY-MODEL-F1-master' and entry['output']['peo_level'] == 1


def test_mixed_models():
    ev = make(**KW); _, entry = run(RULE, ev, firms=[FM('multiple_peo', 'F1'), FM('master', 'F2')])
    assert (entry['output']['client_level'], entry['output']['peo_level']) == (1, 1)

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
