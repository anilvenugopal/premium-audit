"""Unit tests for rule USLH-LOADING: USL&H loading.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'USLH-LOADING'

KW = dict(state='NJ')
CL = lambda **k: {'state': 'NJ', 'class_code': '5551', 'plan': 'voluntary', 'manual_premium': '10000.00', 'federal_share': '0.1', **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, classes=[CL()])
    assert ctx.acc['charges'][0]['amount'] == D('500.00') and entry['output']['loading'] == '500.00'


def test_factor_state():
    ev = make(state='CO', on=dt.date(2026, 3, 1)); ctx, _ = run(RULE, ev, classes=[CL(state='CO')])
    assert ctx.acc['charges'][0]['amount'] == D('750.00')


def test_non_f_class_only():
    rows = PACK.rows['class_codes']; extra = dict(rows[0], state='NJ', class_code='7001', federal_flag='F'); rows.append(extra)
    try: ev = make(**KW); ctx, _ = run(RULE, ev, classes=[CL(class_code='7001')])
    finally: rows.remove(extra)
    assert not ctx.acc.get('charges')


def test_plan_without_a_row_goes_to_review():
    ev = make(**KW); ctx, _ = run(RULE, ev, classes=[CL(plan='facility')])
    assert not ctx.acc.get('charges') and ctx.acc['review_items'][0]['item_id'] == 'RV-USLH-LOADING-NJ-facility'


def test_loading_comes_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, classes=[CL()])
    assert any(p['table'] == 'uslh_percentages' for p in entry['parameters'])

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('charges') and not ctx.acc['review_items']


def test_case_w11_would_load_the_federal_share_if_the_exposure_were_confirmed():
    """W11 holds its five dock workers as an indeterminate federal exposure, so its premium has no USL&H loading. If the exposure were confirmed, the rule would load the class by the federal share of its payroll."""
    import json
    base = os.path.join(ROOT, 'cases', 'c11-dock-repair-nj'); res = json.load(open(os.path.join(base, 'expected', 'result.json'))); spec_ = json.load(open(os.path.join(base, 'spec.json')))
    assert res['outcome']['code'] == 'complete_auditor_review' and not any('uslh' in s['step'] for s in res['premium']['steps'])      # the case stays held
    fed = sum((D(str(f['exposure_change'])) for f in res['findings'] if f['instance_id'].startswith('F10-FED')), D(0))
    pay = D(str(next(e['audited'] for e in res['exposure_by_state_class'] if e['class_code'] == '5403')))
    on = dt.date.fromisoformat(spec_['policy']['effective']); ev = make(state='NJ', on=on, carrier='Allegheny Atlantic Insurance Company')
    manual = (pay / 100 * ev.rate('NJ', '5403')).quantize(D('0.01'))
    ctx, entry = run(RULE, ev, classes=[CL(class_code='5403', manual_premium=str(manual), federal_share=str(fed / pay))])
    pct = PACK.one('uslh_percentages', on, state='NJ', plan='voluntary')['percent']
    assert entry['output']['loading'] == f"{(manual * fed / pay * pct / 100).quantize(D('0.01')):.2f}" and fed > 0
