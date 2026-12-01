"""Unit tests for rule OUT-DECISION: Outcome of the audit.

The expected values come from the reference tables and the record, not from numbers typed here."""
import datetime as dt
from decimal import Decimal as D
import pytest
from harness import *
RULE = 'OUT-DECISION'


def test_normal():
    def outcome(fin, dep, tol='500', findings=(), flags=()):
        ev = make(tolerance={'absolute': tol}); ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(fin=D(fin), dep=D(dep), ex={}); ctx.acc['findings'].extend(findings); ctx.acc['flags'].extend(flags)
        ev.engine.run(RULE, ctx); return ctx.vars['code']
    assert outcome('1000', '1000') == 'complete_no_material_change'
    assert outcome('3000', '1000') == 'complete_additional_premium'
    assert outcome('100', '1000') == 'complete_return_premium'


def test_version_boundary():
    check_version_boundary(RULE)


def test_tolerance_at():
    def outcome(fin, dep, tol='500', findings=(), flags=()):
        ev = make(tolerance={'absolute': tol}); ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(fin=D(fin), dep=D(dep), ex={}); ctx.acc['findings'].extend(findings); ctx.acc['flags'].extend(flags)
        ev.engine.run(RULE, ctx); return ctx.vars['code']
    assert outcome('1500.00', '1000.00') == 'complete_no_material_change'


def test_tolerance_just_over():
    def outcome(fin, dep, tol='500', findings=(), flags=()):
        ev = make(tolerance={'absolute': tol}); ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(fin=D(fin), dep=D(dep), ex={}); ctx.acc['findings'].extend(findings); ctx.acc['flags'].extend(flags)
        ev.engine.run(RULE, ctx); return ctx.vars['code']
    assert outcome('1500.01', '1000.00') == 'complete_additional_premium'


def test_tolerance_negative_at():
    def outcome(fin, dep, tol='500', findings=(), flags=()):
        ev = make(tolerance={'absolute': tol}); ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(fin=D(fin), dep=D(dep), ex={}); ctx.acc['findings'].extend(findings); ctx.acc['flags'].extend(flags)
        ev.engine.run(RULE, ctx); return ctx.vars['code']
    assert outcome('500.00', '1000.00') == 'complete_no_material_change'


def test_tolerance_negative_just_over():
    def outcome(fin, dep, tol='500', findings=(), flags=()):
        ev = make(tolerance={'absolute': tol}); ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(fin=D(fin), dep=D(dep), ex={}); ctx.acc['findings'].extend(findings); ctx.acc['flags'].extend(flags)
        ev.engine.run(RULE, ctx); return ctx.vars['code']
    assert outcome('499.99', '1000.00') == 'complete_return_premium'


def test_review_wins():
    def outcome(fin, dep, tol='500', findings=(), flags=()):
        ev = make(tolerance={'absolute': tol}); ctx = E.Ctx(ev, {}, {}, work()); ctx.vars.update(fin=D(fin), dep=D(dep), ex={}); ctx.acc['findings'].extend(findings); ctx.acc['flags'].extend(flags)
        ev.engine.run(RULE, ctx); return ctx.vars['code']
    assert outcome('1000', '1000', findings=[{'status': 'indeterminate'}]) == 'complete_auditor_review'
    assert outcome('1000', '1000', flags=[{'flag': 'coverage_gap'}]) == 'complete_auditor_review'
