"""Unit tests for rule PS-DISCOUNT: Premium discount.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'PS-DISCOUNT'


def test_normal():
    rows = sorted(PACK.lookup('premium_discount', ON, carrier=CARRIER, state='GA', table_type='type_a'), key=lambda r: r['band_from'])
    def expected(std, plan='guaranteed_cost'):
        if plan == 'retrospective': return D(0)
        total, lo = D(0), D(0)
        for r in rows:
            top = std if r['band_to'] is None else min(std, r['band_to'])
            if top > lo: total += (top - lo) * r['discount'] / 100
            if r['band_to'] is None or std <= r['band_to']: break
            lo = r['band_to']
        return E.m(total)
    def disc(std, plan='guaranteed_cost'):
        ctx, _ = run(RULE, make(plan=plan), exp={}, vars_={'std': std, 'steps_on': True}); return ctx
    assert disc(D('50000')).vars['disc'] == expected(D('50000')) > 0


def test_version_boundary():
    check_version_boundary(RULE)


def test_band_first():
    rows = sorted(PACK.lookup('premium_discount', ON, carrier=CARRIER, state='GA', table_type='type_a'), key=lambda r: r['band_from'])
    def expected(std, plan='guaranteed_cost'):
        if plan == 'retrospective': return D(0)
        total, lo = D(0), D(0)
        for r in rows:
            top = std if r['band_to'] is None else min(std, r['band_to'])
            if top > lo: total += (top - lo) * r['discount'] / 100
            if r['band_to'] is None or std <= r['band_to']: break
            lo = r['band_to']
        return E.m(total)
    def disc(std, plan='guaranteed_cost'):
        ctx, _ = run(RULE, make(plan=plan), exp={}, vars_={'std': std, 'steps_on': True}); return ctx
    first = rows[0]; assert first['discount'] == 0
    assert disc(first['band_to'] - 1).vars['disc'] == 0


def test_band_edge():
    rows = sorted(PACK.lookup('premium_discount', ON, carrier=CARRIER, state='GA', table_type='type_a'), key=lambda r: r['band_from'])
    def expected(std, plan='guaranteed_cost'):
        if plan == 'retrospective': return D(0)
        total, lo = D(0), D(0)
        for r in rows:
            top = std if r['band_to'] is None else min(std, r['band_to'])
            if top > lo: total += (top - lo) * r['discount'] / 100
            if r['band_to'] is None or std <= r['band_to']: break
            lo = r['band_to']
        return E.m(total)
    def disc(std, plan='guaranteed_cost'):
        ctx, _ = run(RULE, make(plan=plan), exp={}, vars_={'std': std, 'steps_on': True}); return ctx
    edge = rows[0]['band_to']
    assert disc(edge).vars['disc'] == expected(edge) == 0                      # at the edge the first band ends
    assert disc(edge + D('0.01')).vars['disc'] == expected(edge + D('0.01'))   # just over it the next band starts
    assert disc(edge + 1000).vars['disc'] == expected(edge + 1000) > 0


def test_band_last():
    rows = sorted(PACK.lookup('premium_discount', ON, carrier=CARRIER, state='GA', table_type='type_a'), key=lambda r: r['band_from'])
    def expected(std, plan='guaranteed_cost'):
        if plan == 'retrospective': return D(0)
        total, lo = D(0), D(0)
        for r in rows:
            top = std if r['band_to'] is None else min(std, r['band_to'])
            if top > lo: total += (top - lo) * r['discount'] / 100
            if r['band_to'] is None or std <= r['band_to']: break
            lo = r['band_to']
        return E.m(total)
    def disc(std, plan='guaranteed_cost'):
        ctx, _ = run(RULE, make(plan=plan), exp={}, vars_={'std': std, 'steps_on': True}); return ctx
    top = rows[-1]; std = (top['band_from'] + 50000)
    assert top['band_to'] is None and disc(std).vars['disc'] == expected(std)


def test_retrospective_plan():
    rows = sorted(PACK.lookup('premium_discount', ON, carrier=CARRIER, state='GA', table_type='type_a'), key=lambda r: r['band_from'])
    def expected(std, plan='guaranteed_cost'):
        if plan == 'retrospective': return D(0)
        total, lo = D(0), D(0)
        for r in rows:
            top = std if r['band_to'] is None else min(std, r['band_to'])
            if top > lo: total += (top - lo) * r['discount'] / 100
            if r['band_to'] is None or std <= r['band_to']: break
            lo = r['band_to']
        return E.m(total)
    def disc(std, plan='guaranteed_cost'):
        ctx, _ = run(RULE, make(plan=plan), exp={}, vars_={'std': std, 'steps_on': True}); return ctx
    ctx = disc(D('50000'), 'retrospective')
    assert ctx.vars['disc'] == 0 and not ctx.acc['steps']


def test_missing_input_holds():
    ctx, entry = run(RULE, make())
    assert entry is not None and entry.get('held') is True and ctx.acc['missing'][0]['input'] == 'exp'
