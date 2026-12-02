"""Unit tests for rule GL-COVERAGE-PARTS: General liability coverage parts.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GL-COVERAGE-PARTS'

KW = dict(cls=E.GLEvaluation, state='MO', carrier='Prairie Shield Casualty Company', on=dt.date(2025, 6, 1))
ON_ = dt.date(2025, 6, 1)
PT = lambda cov, **k: {'coverage': cov, 'state': 'MO', **k}


def test_normal():
    lc = PACK.one('gl_loss_costs', ON_, state='MO', class_code='10100')['products_completed_operations']; mult = PACK.one('carrier_rating_values', ON_, carrier='Prairie Shield Casualty Company', state='MO', item='gl_loss_cost_multiplier')['value']
    ev = make(**KW); ctx, entry = run(RULE, ev, parts=[PT('products_completed_operations', class_code='10100', exposure='200000.00')])
    assert ctx.acc['charges'][0]['amount'] == (D('200') * lc * mult).quantize(D('0.01')) and ctx.acc['charges'][0]['step'] == 'gl_class_premium'


def test_products_included_in_the_class_rate_carry_no_charge():
    ev = make(**KW); ctx, _ = run(RULE, ev, parts=[PT('products_completed_operations', class_code='99001', exposure='100000.00')])
    assert not ctx.acc.get('charges') and not ctx.acc['review_items']


def test_owners_contractors_protective_per_project():
    per = PACK.one('gl_coverage_charges', ON_, state='ALL', coverage='owners_contractors_protective')['value']
    ev = make(**KW); ctx, _ = run(RULE, ev, parts=[PT('owners_contractors_protective', count=2)])
    assert ctx.acc['charges'][0]['amount'] == (per * 2).quantize(D('0.01'))


def test_additional_insured_per_item():
    per = PACK.one('gl_coverage_charges', ON_, state='ALL', coverage='additional_insured')['value']
    ev = make(**KW); ctx, _ = run(RULE, ev, parts=[PT('additional_insured', count=3)])
    assert ctx.acc['charges'][0]['amount'] == (per * 3).quantize(D('0.01'))


def test_liquor_liability_percent_of_premises_premium():
    pct = PACK.one('gl_coverage_charges', ON_, state='ALL', coverage='liquor_liability')['value']
    ev = make(**KW); ctx, _ = run(RULE, ev, parts=[PT('liquor_liability', premises_premium='5000.00')])
    assert ctx.acc['charges'][0]['amount'] == (D('5000.00') * pct / 100).quantize(D('0.01'))


def test_if_any_part_needs_exposure():
    ev = make(**KW); a, _ = run(RULE, ev, parts=[PT('if_any_flat', exposure='0')]); b, _ = run(RULE, make(**KW), parts=[PT('if_any_flat', exposure='10')])
    assert not a.acc.get('charges') and b.acc['charges'][0]['amount'] > 0


def test_unknown_coverage_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, parts=[PT('cyber_liability')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-GL-COVERAGE-PARTS-MO-cyber_liability'


def test_products_loss_cost_missing_goes_to_review():
    rows = PACK.rows['gl_classes']; extra = dict(rows[0], class_code='88888', products_rating='separate'); rows.append(extra)
    try: ev = make(**KW); ctx, _ = run(RULE, ev, parts=[PT('products_completed_operations', class_code='88888', exposure='1000')])
    finally: rows.remove(extra)
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-GL-COVERAGE-PARTS-MO-88888-products'


def test_charges_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, parts=[PT('additional_insured', count=1)])
    assert any(p['table'] == 'gl_coverage_charges' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('charges', 'gl_sales', 'gl_exposure', 'gl_payroll'))
