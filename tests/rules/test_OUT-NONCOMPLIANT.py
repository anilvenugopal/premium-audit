"""Unit tests for rule OUT-NONCOMPLIANT: Non-compliant outcome.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OUT-NONCOMPLIANT'


def test_normal():
    ev = make(audit={'records_requested': ['payroll_register', 'irs_941']}, estimates={('GA', '5551'): D(100000)})
    ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(1)}, vars_={'noncompliant': True, 'code': 'complete_additional_premium'})
    assert ctx.vars['code'] == 'non_compliant' and [r['record_type'] for r in ctx.vars['requests']] == ['payroll_register', 'irs_941']


def test_version_boundary():
    check_version_boundary(RULE)


def test_not_noncompliant():
    ctx, _ = run(RULE, make(), vars_={'noncompliant': False, 'code': 'complete_no_material_change'})
    assert ctx.vars['code'] == 'complete_no_material_change'


def test_cancellation_credit():
    ev = make(audit={'records_requested': []}); ev.spec['policy']['cancellation'] = {'date': '2025-09-01'}
    ctx, _ = run(RULE, ev, vars_={'noncompliant': True, 'dep': D('1200.00'), 'code': 'x'})
    unearned = (dt.date(2026, 3, 1) - dt.date(2025, 9, 1)).days; term = (dt.date(2026, 3, 1) - dt.date(2025, 3, 1)).days
    assert ctx.vars['interim'] == -E.m(D('1200.00') * D(unearned) / D(term))
