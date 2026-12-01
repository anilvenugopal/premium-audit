"""Helpers for the rule unit tests. A stub stands in for a case. It uses the real reference pack, the real rule records and the real engine."""
import os, sys, datetime as dt
from decimal import Decimal as D
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'builder'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'reference')]
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
from loader import ReferencePack
import rules as R
import evaluate as E

PACK = ReferencePack(os.path.join(ROOT, 'reference'))
CARRIER = 'Peachstate Mutual Insurance Company'; ON = dt.date(2025, 3, 1)

def spec(state='GA', plan='guaranteed_cost', **more):
    s = {'carrier': CARRIER, 'policy': {'primary_state': state, 'rating_plan': plan, 'states_3a': [state], 'states_3c': {'rule': 'none'}, 'estimates': [], 'named_insureds': ['E1'], 'effective': '2025-03-01', 'expiration': '2026-03-01'},
         'audit': {}, 'expected': {}}
    s.update(more); return s

def make(cls=E.Evaluation, on=ON, state='GA', plan='guaranteed_cost', estimates=None, mod='1.00', carrier=CARRIER, **more):
    """An evaluation with no case behind it: just the policy facts the rules read."""
    ev = cls.__new__(cls); ev.spec = spec(state, plan, **more); ev.pack = PACK; ev.as_of = on; ev.carrier = carrier; ev.estimates = estimates or {}; ev.mod = D(mod); ev.named = {'E1'}; ev.named_from = {}
    ev.case = NS(register=[]); ev.truth = NS(entities={'E1': {'name': 'The Insured'}, 'E2': {'name': 'Second Company'}}, claims=[], period_start=on, period_end=dt.date(on.year + 1, on.month, on.day) - dt.timedelta(days=1))
    ev.engine = R.Engine(E.catalogue(), PACK, {'policy_effective_date': on}, {'state': state, 'line': cls.line, 'rating_plan': plan, 'noncompliant': False, 'has_stop_gap': False, 'blocked': False})
    return ev

def work(**kw):
    w = {'ot_premium': D(0), 'officer_cap': [], 'leased': [], 'uninsured': [], 'contractors': [], 'reclass': [], 'reclass_periods': []}; w.update(kw); return w

def run(rule_id, ev, aud=None, held=None, wk=None, vars_=None, facts=None, **given):
    """Runs one rule through the engine. Returns the context, so a test can read what the rule wrote, and the trace entry."""
    ctx = E.Ctx(ev, aud or {}, held or {}, wk or work()); ctx.vars.update({'ex': {}, 'noncompliant': False, 'requests': [], 'dep': D(0), 'interim': D(0)}); ctx.vars.update(vars_ or {})
    ev.engine.facts.update(facts or {}); ev.engine.trace = []; ev.engine.run(rule_id, ctx, **given)
    return ctx, (ev.engine.trace[-1] if ev.engine.trace else None)

def version_at(rule_id, on):
    # every condition a rule may have holds, so only the dates decide
    return E.catalogue().select(rule_id, None, {'policy_effective_date': on}, {'has_stop_gap': True, 'blocked': True, 'noncompliant': True})[0]

def check_version_boundary(rule_id):
    """The day before the first version starts, no version applies. On the day it starts, it does."""
    first = dt.date.fromisoformat(str(E.catalogue().records[rule_id]['versions'][0]['effective_from']))
    assert version_at(rule_id, first - dt.timedelta(days=1)) is None
    assert version_at(rule_id, first)['version'] == '1.0'

def check_nothing_to_do(rule_id, line='WC'):
    """With nothing for the rule to act on, it writes nothing to the result."""
    ev = make(E.Evaluation if line == 'WC' else E.GLEvaluation); ctx, entry = run(rule_id, ev)
    assert not ctx.acc['findings'] and not ctx.acc['flags'] and not ctx.acc['review_items']
    assert entry is None or entry['rule_id'] == rule_id   # a rule whose condition does not hold does not run

def row(table, **keys): return PACK.one(table, ON, **keys)
