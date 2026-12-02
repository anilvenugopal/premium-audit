"""Unit tests for rule GL-GROSS-SALES: Gross sales from the ledger.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GL-GROSS-SALES'

KW = dict(cls=E.GLEvaluation, state='MO', carrier='Prairie Shield Casualty Company', on=dt.date(2025, 6, 1))
TOTAL = 'Total charged for goods, operations performed, product rentals, and dues or fees, by the named insured, its concessionaires and anyone trading under its name'
L = lambda item, amount, **k: {'item': item, 'amount': amount, **k}
SALES = lambda *lines, **k: {'ledger': list(lines), **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, sales=SALES(L(TOTAL, '100000.00'), L('Sales and excise taxes collected and remitted', '5000.00')))
    assert entry['output']['gross_sales'] == '95000.00' and ctx.acc['gl_sales']['premises_operations_base'] == D('95000.00')


def test_discounts_are_added_back_not_deducted():
    ev = make(**KW); _, entry = run(RULE, ev, sales=SALES(L(TOTAL, '100000.00'), L('Trade or cash discounts', '2000.00'), L('Bad debts', '1000.00')))
    assert entry['output']['gross_sales'] == '103000.00'


def test_intercompany_is_included_unless_an_endorsement_removes_it():
    line = L('Intercompany sales between named insureds', '10000.00')
    _, a = run(RULE, make(**KW), sales=SALES(L(TOTAL, '100000.00'), line)); _, b = run(RULE, make(**KW), sales=SALES(L(TOTAL, '100000.00'), line, intercompany_endorsement=True))
    assert a['output']['gross_sales'] == '110000.00' and b['output']['gross_sales'] == '100000.00'


def test_own_store_goods_at_wholesale_value():
    ev = make(**KW); _, entry = run(RULE, ev, sales=SALES(L('Goods moved to the insureds own store, at wholesale value', '50000.00', wholesale_value='30000.00')))
    assert entry['output']['gross_sales'] == '30000.00'


def test_rental_receipts_leave_the_products_base_only():
    ev = make(**KW); ctx, entry = run(RULE, ev, sales=SALES(L(TOTAL, '100000.00'), L('Rental receipts', '8000.00')))
    assert entry['output']['gross_sales'] == '100000.00' and entry['output']['products_base'] == '92000.00'


def test_unknown_item_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, sales=SALES(L(TOTAL, '100000.00'), L('Gift card breakage', '500.00')))
    assert entry['output']['gross_sales'] == '100000.00' and ctx.acc['review_items'][0]['item_id'].startswith('RV-GL-GROSS-SALES-Gift-card-breakage')


def test_lines_the_ledger_treats_differently_are_counted():
    ev = make(**KW); _, entry = run(RULE, ev, sales=SALES(L('Freight billed separately', '3000.00', include=True), L(TOTAL, '100000.00', include=True)))
    assert entry['output']['lines_corrected'] == 1 and entry['output']['gross_sales'] == '97000.00'


def test_treatment_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, sales=SALES(L(TOTAL, '1.00')))
    assert any(p['table'] == 'gl_sales_items' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('charges', 'gl_sales', 'gl_exposure', 'gl_payroll'))
