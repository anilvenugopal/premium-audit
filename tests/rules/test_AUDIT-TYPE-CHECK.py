"""Unit tests for rule AUDIT-TYPE-CHECK: Audit type the state requires.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'AUDIT-TYPE-CHECK'

KW = dict(state='FL')
AU = lambda **k: {'state': 'FL', 'estimated_premium': '12000.00', 'performed': 'physical', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, audit=AU())
    assert ctx.acc['audit_type_check'] == {'required': 'physical', 'performed': 'physical', 'compliant': True, 'reason': ctx.acc['audit_type_check']['reason']} and entry['output']['required'] == 'physical'


def test_physical_by_premium_threshold():
    ev = make(**KW); ctx, _ = run(RULE, ev, audit=AU(performed='mail'))
    assert ctx.acc['audit_type_check']['compliant'] is False


def test_new_construction_class_in_florida():
    ev = make(**KW); ctx, _ = run(RULE, ev, audit=AU(estimated_premium='3000.00', class_flags=['new_construction'], performed='mail'))
    assert ctx.acc['audit_type_check']['required'] == 'physical' and ctx.acc['audit_type_check']['compliant'] is False


def test_roofing_class_in_california():
    ev = make(state='CA'); ctx, _ = run(RULE, ev, audit=AU(state='CA', estimated_premium='5000.00', class_flags=['roofing']))
    assert ctx.acc['audit_type_check']['required'] == 'physical'


def test_waivable_in_new_york():
    ev = make(state='NY'); ctx, _ = run(RULE, ev, audit=AU(state='NY', estimated_premium='1000.00', performed='none'))
    assert ctx.acc['audit_type_check']['required'] == 'waivable' and ctx.acc['audit_type_check']['compliant'] is True


def test_mail_is_enough_in_new_york():
    ev = make(state='NY'); ctx, _ = run(RULE, ev, audit=AU(state='NY', estimated_premium='5000.00', performed='mail'))
    assert ctx.acc['audit_type_check']['required'] == 'mail_or_physical' and ctx.acc['audit_type_check']['compliant'] is True


def test_state_without_a_rule_goes_to_review():
    ev = make(state='GA'); ctx, _ = run(RULE, ev, audit=AU(state='GA'))
    assert not ctx.acc.get('audit_type_check') and ctx.acc['review_items'][0]['item_id'] == 'RV-AUDIT-TYPE-CHECK-GA'


def test_thresholds_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, audit=AU())
    assert any(p['table'] == 'audit_type_rules' and p['key']['state'] == 'FL' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('adjustments', 'collectability', 'noncompliance', 'audit_period', 'statistical_report'))
