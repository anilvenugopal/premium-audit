"""Unit tests for rule MERCANTILE-CLASSIFICATION: Mercantile classification by receipts.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'MERCANTILE-CLASSIFICATION'


def with_class(code, phrase, state='GA', exception=False):
    """Adds a class to the class table for one test and returns what to remove."""
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state=state, class_code=code, phraseology=phrase, standard_exception=exception); rows.append(extra); return rows, extra
KW = dict(state='GA')
R = lambda *items: {'state': 'GA', 'receipts': [{'merchandise_type': t, 'wholesale': w, 'amount': a} for t, w, a in items]}


def classes(*codes):
    return [with_class(c, p) for c, p in codes]


def test_normal():
    added = classes(('8001', 'Hardware Store: Retail'), ('8002', 'Hardware Store: Wholesale'))
    try: ev = make(**KW); _, entry = run(RULE, ev, mercantile=R(('hardware', False, '60000'), ('paint', False, '30000')))
    finally: [rows.remove(extra) for rows, extra in added]
    assert (entry['output']['merchandise'], entry['output']['channel'], entry['output']['class_code']) == ('hardware', 'retail', '8001')


def test_wholesale_by_majority_of_receipts():
    added = classes(('8001', 'Hardware Store: Retail'), ('8002', 'Hardware Store: Wholesale'))
    try: ev = make(**KW); _, entry = run(RULE, ev, mercantile=R(('hardware', True, '70000'), ('hardware', False, '20000')))
    finally: [rows.remove(extra) for rows, extra in added]
    assert entry['output']['class_code'] == '8002'


def test_no_majority_takes_the_class_for_stores_not_otherwise_classified():
    ev = make(**KW); ctx, entry = run(RULE, ev, mercantile=R(('hardware', False, '50000'), ('paint', False, '50000')))
    noc = [c['class_code'] for c in PACK.rows['class_codes'] if c['state'] == 'GA' and c['phraseology'].lower().startswith('store') and 'noc' in c['phraseology'].lower() and 'retail' in c['phraseology'].lower()]
    assert len(noc) == 1 and entry['output']['class_code'] == noc[0] and entry['output']['channel'] == 'retail' and not ctx.acc['review_items']


def test_no_majority_goes_to_review_without_a_class_for_stores_not_otherwise_classified():
    rows = PACK.rows['class_codes']; gone = [r for r in rows if r['state'] == 'GA' and r['phraseology'].lower().startswith('store')]
    for r in gone: rows.remove(r)
    try: ev = make(**KW); ctx, entry = run(RULE, ev, mercantile=R(('hardware', False, '50000'), ('paint', False, '50000')))
    finally: rows.extend(gone)
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-MERCANTILE-CLASSIFICATION-GA-no-majority' and 'class_code' not in entry['output']


def test_two_matching_classes_go_to_review():
    added = classes(('8001', 'Hardware Store: Retail'), ('8003', 'Hardware and Paint Store: Retail'))
    try: ev = make(**KW); ctx, entry = run(RULE, ev, mercantile=R(('hardware', False, '90000')))
    finally: [rows.remove(extra) for rows, extra in added]
    assert 'class_code' not in entry['output'] and ctx.acc['review_items'][0]['item_id'] == 'RV-MERCANTILE-CLASSIFICATION-GA-hardware-retail'


def test_no_matching_class_goes_to_review():
    ev = make(**KW); ctx, entry = run(RULE, ev, mercantile=R(('hardware', False, '90000')))
    assert 'class_code' not in entry['output'] and len(ctx.acc['review_items']) == 1

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
