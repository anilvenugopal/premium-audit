"""The insured's true year, built from the case specification.

Every document and extract is printed from this object, so figures agree wherever they would
agree in practice. Defects are applied later, to copies of document values, and never to the truth.
"""
import datetime as dt
from decimal import Decimal as D
import payroll as P
from common import ein, ssn, phone, m

def _date(s): return dt.date.fromisoformat(s) if isinstance(s, str) else s

class Truth:
    """Holds entities, people, payroll rows, subcontractors and claims for one case."""

    def __init__(self, spec, rng):
        self.spec, self.rng = spec, rng
        pol = spec['policy']
        self.period_start, self.period_end = _date(pol['effective']), _date(pol['expiration']) - dt.timedelta(days=1)
        if pol.get('audit_period'): self.period_start, self.period_end = _date(pol['audit_period']['from']), _date(pol['audit_period']['to'])      # an audit period inside the tolerance of the policy period replaces it (rule AUDIT-PERIOD)
        self.entities = {}
        for e in spec['entities']:
            e = dict(e); e.setdefault('ein', ein(rng)); e.setdefault('phone', phone(rng, e.get('area_code', 615)))
            self.entities[e['id']] = e
        self.people = []
        for p in spec['people']:
            p = dict(p); p.setdefault('ssn', ssn(rng))
            for k in ('hire', 'term'): p[k] = _date(p[k]) if p.get(k) else None
            self.people.append(p)
        # People who join the roster after the case's main roster is fixed, such as a successor in office. Each carries its own Social Security number,
        # draws nothing from the case's random stream and is paid on a stream of its own, so the rows of everyone else do not move.
        base = len(self.people)
        for p in spec.get('added_people', []):
            p = dict(p)
            for k in ('hire', 'term'): p[k] = _date(p[k]) if p.get(k) else None
            self.people.append(p)
        sched = spec['pay_schedule']
        self.pay_dates = list(P.biweekly(_date(sched['first']), _date(sched['last'])))
        season = spec.get('overtime_hours', {})
        def ot(pd): return season.get(str(pd.month), season.get('default', 0))
        extras = [(_date(x['date']), x['person'], x['kind'], x.get('amount', 0), x.get('memo', ''), x.get('component'), x.get('detail')) for x in spec.get('extras', [])]
        self.rows = P.build(self.people[:base], self.pay_dates, rng, ot, extras)
        if base < len(self.people):
            import random
            self.rows = sorted(self.rows + P.build(self.people[base:], self.pay_dates, random.Random(f"{spec['seed']}-added"), ot, []), key=lambda r: r['pay_date'])
        # Pay from before the case's own pay schedule, for a record the insured sends from the wrong year. It prints in that record and enters the
        # payload, but belongs to no quarter the answer key reconciles. Built on its own random stream, so the case's other rows do not move.
        stray = sched.get('stray_first')
        if stray:
            import random
            before = list(P.biweekly(_date(stray), _date(sched['first']) - dt.timedelta(days=14)))
            self.rows = [dict(r, stray=True) for r in P.build(self.people, before, random.Random(f"{spec['seed']}-stray"), ot, extras)] + self.rows
        self.subcontractors = spec.get('subcontractors', [])
        self.claims = spec.get('claims', [])

    def person(self, pid): return next(p for p in self.people if p['id'] == pid)

    def in_policy(self, r): return self.period_start <= r['pay_date'] <= self.period_end

    def rows_for(self, entity=None, quarter=None, person=None, policy_only=False):
        out = self.rows
        if entity: out = [r for r in out if self.person(r['emp_id'])['entity'] == entity]
        if quarter: out = [r for r in out if r['quarter'] == quarter]
        if person: out = [r for r in out if r['emp_id'] == person]
        if policy_only: out = [r for r in out if self.in_policy(r)]
        return out

    def annual_gross(self, entity, year):
        """Gross pay of an entity's checks dated in a calendar year, and each worker's share of it. Pay from before the case's own schedule is left out."""
        by = {}
        for r in self.rows_for(entity=entity):
            if r['pay_date'].year == year and not r.get('stray'): by[r['emp_id']] = by.get(r['emp_id'], D(0)) + r['gross']
        return sum(by.values(), D(0)), by

    def quarter_totals(self, entity, quarter):
        return P.by_quarter(self.rows_for(entity=entity)).get(quarter)

    def quarters(self, entity=None):
        return sorted({r['quarter'] for r in self.rows_for(entity=entity) if not r.get('stray')})
