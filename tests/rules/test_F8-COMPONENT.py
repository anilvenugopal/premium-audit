"""Unit tests for rule F8-COMPONENT: Pay component added to or removed from payroll.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'F8-COMPONENT'
ADJ = lambda comp, det, change, **k: {'component': comp, 'detail': det, 'state': 'GA', 'class_code': '5551', 'amount': D('1000.00'), 'change': D(change), 'by_class': {('GA', '5551'): D(change)}, 'person': '1', **k}


def test_normal():
    ev = make(); ctx, entry = run(RULE, ev, aud={('GA', '5551'): D(50000)}, wk=work(component_adjust=[ADJ('perquisite', 'company_auto', '-1000.00')]))
    f = ctx.acc['findings'][0]
    assert (f['instance_id'], f['finding_id'], f['direction'], f['exposure_change']) == ('F8-PERQUISITE-COMPANY_AUTO', 'F8', 'down', -1000.0) and f['premium_change'] < 0 and entry['output']['components'] == 1


def test_two_components_two_findings():
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(50000)}, wk=work(component_adjust=[ADJ('perquisite', 'company_auto', '-1000.00'), ADJ('perquisite', 'relocation', '-500.00'), ADJ('perquisite', 'relocation', '-250.00')]))
    assert [(f['instance_id'], f['exposure_change']) for f in ctx.acc['findings']] == [('F8-PERQUISITE-COMPANY_AUTO', -1000.0), ('F8-PERQUISITE-RELOCATION', -750.0)]


def test_added_component_raises_premium():
    ev = make(); ctx, _ = run(RULE, ev, aud={('GA', '5551'): D(50000)}, wk=work(component_adjust=[ADJ('store_certificate', None, '400.00')]))
    f = ctx.acc['findings'][0]; assert f['instance_id'] == 'F8-STORE_CERTIFICATE' and f['direction'] == 'up' and f['premium_change'] > 0


def test_nothing_to_do():
    ev = make(); ctx, _ = run(RULE, ev)
    assert not ctx.acc['findings']


def test_version_boundary():
    check_version_boundary(RULE)
