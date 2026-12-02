"""Unit tests for rule OVERTIME-EXCLUSION: Overtime premium excluded, by method.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OVERTIME-EXCLUSION'

KW = dict(state='GA')
OT = lambda **k: {'state': 'GA', 'class_code': '5551', 'total': '3000.00', 'double_time_pay': '0', 'record_basis': 'combined_total', 'rate_increase': True, **k}


def test_normal():
    ev = make(**KW); ctx, entry = run(RULE, ev, overtime=[OT()])
    assert ctx.acc['adjustments'][0]['amount'] == D('-1000.00') and entry['output']['excluded'] == '1000.00'


def test_combined_total_one_third():
    ev = make(**KW); ctx, _ = run(RULE, ev, overtime=[OT(total='900.00')])
    assert ctx.acc['adjustments'][0]['amount'] == D('-300.00')


def test_double_time_one_half():
    ev = make(**KW); ctx, _ = run(RULE, ev, overtime=[OT(total='0', double_time_pay='800.00')])
    assert ctx.acc['adjustments'][0]['amount'] == D('-400.00')


def test_extra_pay_shown_separately():
    ev = make(**KW); ctx, _ = run(RULE, ev, overtime=[OT(total='450.00', record_basis='extra_pay_separate')])
    assert ctx.acc['adjustments'][0]['amount'] == D('-450.00')


def test_no_rate_increase():
    ev = make(**KW); ctx, _ = run(RULE, ev, overtime=[OT(rate_increase=False)])
    assert not ctx.acc['adjustments']


def test_state_does_not_allow():
    ev = make(state='PA'); ctx, _ = run(RULE, ev, overtime=[OT(state='PA')])
    assert not ctx.acc['adjustments']


def test_f_class_is_not_excluded():
    pack_rows = PACK.rows['class_codes']; extra = dict(pack_rows[0], state='GA', class_code='9999', federal_flag='F'); pack_rows.append(extra)
    try:
        ev = make(**KW); ctx, _ = run(RULE, ev, overtime=[OT(class_code='9999')])
    finally: pack_rows.remove(extra)
    assert not ctx.acc['adjustments']


def test_divisors_come_from_the_table():
    ev = make(**KW); _, entry = run(RULE, ev, overtime=[OT(total='300.00', double_time_pay='200.00')])
    third, half = D(row('overtime_rules', state='ALL', rule_id='time_and_a_half_divisor')['value']), D(row('overtime_rules', state='ALL', rule_id='double_time_divisor')['value'])
    assert D(entry['output']['excluded']) == (D('300.00') / third + D('200.00') / half).quantize(D('0.01'))

def test_version_boundary():
    check_version_boundary(RULE)


def test_nothing_to_do():
    ev = make(**KW); ctx, entry = run(RULE, ev)
    assert entry is None and not ctx.acc.get('adjustments') and not ctx.acc['review_items']
