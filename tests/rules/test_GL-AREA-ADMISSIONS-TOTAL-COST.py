"""Unit tests for rule GL-AREA-ADMISSIONS-TOTAL-COST: Area, admissions and total cost.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'GL-AREA-ADMISSIONS-TOTAL-COST'

KW = dict(cls=E.GLEvaluation, state='NY', on=dt.date(2025, 6, 1))
AREA = lambda *spaces: {'class_code': '99001', 'spaces': [{'area': a, **({'mechanical_area': mc} if mc else {})} for a, mc in spaces]}
pct = lambda: D(PACK.one('rule_parameters', dt.date(2025, 6, 1), rule_id='area_mechanical_exclusion_percent')['value'])


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, exposure=AREA((21000, 0), (3000, 3000)))
    assert entry['output']['exposure'] == '21000.00' and entry['output']['units'] == '21.000' and ctx.acc['gl_exposure'][0]['basis'] == 'area'


def test_floor_used_for_mechanical_equipment_is_excluded_at_the_percentage():
    half = 10000 * pct() / 100; ev = make(**KW); _, entry = run(RULE, ev, exposure=AREA((10000, half)))
    assert entry['output']['exposure'] == format(D(10000) - half, '.2f')


def test_part_of_a_floor_below_the_percentage_stays_in():
    ev = make(**KW); _, entry = run(RULE, ev, exposure=AREA((10000, 4000)))
    assert entry['output']['exposure'] == '10000.00'


def test_admissions_count_complimentary_but_not_employees():
    ev = make(**KW); _, entry = run(RULE, ev, exposure={'class_code': '99002', 'admissions': {'total': 186500, 'employees': 500}})
    assert entry['output']['exposure'] == '186000.00' and entry['output']['units'] == '186.000'


def test_total_cost_leaves_out_finished_equipment_of_a_sole_subcontractor():
    ev = make(**KW); _, entry = run(RULE, ev, exposure={'class_code': '91583', 'costs': [{'kind': 'labor', 'amount': 1000}, {'kind': 'materials', 'amount': 500}, {'kind': 'equipment', 'amount': 300, 'finished_equipment_by_sole_subcontractor': True}]})
    assert entry['output']['exposure'] == '1500.00'


def test_basis_that_is_not_handled_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, exposure={'class_code': '91580'})
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-GL-AREA-ADMISSIONS-TOTAL-COST-91580-payroll'


def test_class_missing_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, exposure={'class_code': '00000'})
    assert ctx.acc['review_items'][0]['item_id'] == 'RV-GL-AREA-ADMISSIONS-TOTAL-COST-00000'


def test_percentage_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, exposure=AREA((100, 0)))
    assert any(p['table'] == 'rule_parameters' and p['key']['rule_id'] == 'area_mechanical_exclusion_percent' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc['review_items'] and not any(ctx.acc.get(k) for k in ('charges', 'gl_sales', 'gl_exposure', 'gl_payroll'))
