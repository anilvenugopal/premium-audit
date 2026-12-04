"""Expected payload and expected result for a workers' compensation case.

The expected result is computed from the truth and the reference pack, never from the printed
documents, so it states the correct answer whatever defects the documents carry. The expected
payload is built from the labels, so it carries what the documents show, defects included.

Rules applied, in order, for each worker of a named insured, on pay dates inside the policy period:

| Step | Rule | Source |
| --- | --- | --- |
| 1 | Exposure starts from gross pay through payroll. Employee-reported tips are not paid through payroll and are not in gross pay | payroll_rules tips_included |
| 2 | Subtract one third of overtime pay where the state excludes overtime premium and the records show it separately | payroll_rules overtime_premium_excluded |
| 3 | Limit included executive officers to the weekly minimum and maximum times the weeks worked in the period | officer_limits |
| 4 | Assign payroll to the audited class for its state | specification, people[].class |
| 5 | Hold payroll of employers the policy does not name, and raise F11 with a coverage flag | policy.named_insureds |
| 6 | Charge uninsured subcontract work at the Rule 2-H minimum share | subcontractor_minimums |
| 7 | Price with the carrier rate, experience modification, premium discount, expense constant, terrorism and catastrophe charges and minimum premium | carrier_rating_values, premium_discount, state_misc_values |
"""
import datetime as dt, contextlib
from decimal import Decimal as D, ROUND_HALF_UP
import rules as R
from rules import rule
m = lambda x: D(str(x)).quantize(D('0.01'), rounding=ROUND_HALF_UP)

_CATALOGUE = None
def catalogue():
    """The rule records, loaded once per process."""
    global _CATALOGUE
    if _CATALOGUE is None: _CATALOGUE = R.Catalogue()
    return _CATALOGUE

# The rating steps that run in turn to price exposure. The primary run writes their steps and trace entries. A recomputation to size a finding runs them quietly.
WC_CHARGES = ('CONSTRUCTION-WAGE-CREDIT', 'PREMIUM-CREDIT-VERIFICATION', 'ASSIGNED-RISK', 'VOLUNTARY-COMPENSATION', 'SCHEDULE-RATING-AT-AUDIT', 'INCREASED-LIMITS-CHARGE', 'WAIVER-OF-SUBROGATION-CHARGE')   # charges the premium chain adds between the experience modification and the standard premium, when the policy holds the fact
CHARGES = WC_CHARGES + ('GL-COVERAGE-PARTS',)                                                          # a general liability policy adds its coverage parts between the class premium and the minimum
CHAIN = {'WC': ['PS-MANUAL', 'PS-EXPERIENCE-MOD', *WC_CHARGES, 'PS-STANDARD', 'PS-DISCOUNT', 'PS-EXPENSE-CONSTANT', 'PS-TERRORISM', 'PS-MINIMUM'], 'GL': ['PS-GL-CLASS', 'GL-COVERAGE-PARTS', 'PS-GL-MINIMUM']}

class Ctx:
    """What the rules of one run share: the evaluation, the facts it computed, and what the rules have produced so far."""
    def __init__(self, ev, aud=None, held=None, work=None):
        self.ev, self.spec, self.aud, self.held, self.work = ev, ev.spec, aud if aud is not None else {}, held if held is not None else {}, work if work is not None else {}
        self.acc = {'findings': [], 'flags': [], 'review_items': [], 'wwc': [], 'steps': [], 'requests': [], 'checks': [], 'adjustments': []}
        self.vars = {}
    def rr(self, text):
        st = self.spec['policy']['primary_state']
        return {'source': f"Reference pack {self.ev.pack.meta['version']}", 'rule': text, 'state': st, 'edition_effective_date': str(self.ev.edition(st))}

def shares(cls):
    """A class entry is a code, or a mapping of codes to the share of the worker's payroll in each."""
    return {cls: D(1)} if isinstance(cls, str) else {k: D(str(v)) for k, v in cls.items()}

def split(amount, sh):
    """Divides an amount by shares. The last share takes the rounding remainder."""
    out, left, keys = {}, amount, list(sh)
    for k in keys[:-1]: out[k] = m(amount * sh[k]); left -= out[k]
    out[keys[-1]] = left; return out

def weeks_worked(person, ps, pe):
    start = max(ps, person['hire']) if person.get('hire') else ps
    end = min(pe, person['term']) if person.get('term') else pe
    return D((end - start).days + 1) / 7

class PremiumChange(float):
    """A premium change that remembers the exposure changes, by state and class, that produced it."""
    def __new__(cls, value, changes): o = float.__new__(cls, value); o.changes = changes; return o


class Evaluation:
    line = 'WC'

    def __init__(self, case):
        self.case, self.spec, self.truth, self.pack = case, case.spec, case.truth, case.pack
        pol = self.spec['policy']; self.as_of = self.truth.period_start; self.carrier = self.spec['carrier']
        self.engine = R.Engine(catalogue(), self.pack, {'policy_effective_date': self.as_of},
                               {'state': pol['primary_state'], 'line': self.line, 'rating_plan': pol['rating_plan'], 'noncompliant': self.spec['audit'].get('response') == 'none'})
        self.named = {n if isinstance(n, str) else n['id'] for n in pol['named_insureds']}
        self.named_from = {n['id']: dt.date.fromisoformat(n['from']) for n in pol['named_insureds'] if isinstance(n, dict) and n.get('from')}
        self.estimates = {(e['state'], e['class_code']): D(e['amount']) for e in pol['estimates']}
        self.rating_units = self.long_term_units()
        self.annual_estimates = dict(self.estimates)       # the deposit is billed on the estimate for the whole term
        if pol.get('cancellation') and self.spec['audit'].get('response') != 'none':
            # the estimate is for the whole term. A policy cancelled before its end is audited for the days it ran, so the estimate is cut to the same days
            eff, exp_, cd = (dt.date.fromisoformat(x) for x in (pol['effective'], pol['expiration'], pol['cancellation']['date']))
            self.estimates = {k: m(v * D((cd - eff).days) / D((exp_ - eff).days)) for k, v in self.estimates.items()}
        self.mod = D(pol.get('experience_mod', '1.00'))

    def rp(self, rule_id):
        """A value the rules use that is neither a state nor a carrier value, from the rule_parameters table."""
        return self.pack.one('rule_parameters', self.as_of, rule_id=rule_id)['value']

    def run_stage(self, kind, ctx, only=None, skip=(), **given):
        """Runs the rules of one kind that apply to this line, in the order the catalogue gives."""
        cat = self.engine.cat
        for rid in cat.order(kind):
            if cat.records[rid]['line'] not in ('both', self.line) or rid in skip or (only is not None and rid not in only): continue
            self.engine.run(rid, ctx, **given)

    # ---------------- exposure
    def exposure(self):
        """Returns audited exposure by (state, class), held exposure by entity, and the working figures behind each finding."""
        aud, held, work = {}, {}, {'ot_premium': D(0), 'officer_cap': [], 'reclass_periods': [], 'components': [], 'component_adjust': [], 'overtime_items': []}
        self.resolve_governing(work)
        deferred = self.deferred_corrections(); work['deferred'] = []
        for p in self.truth.people:
            key = f"{p['class'].get('finding', 'F3')}-{p['id']}"
            if key in deferred:
                # The correction applies to the renewal, so this term is rated in the class the insured reported.
                work['deferred'].append((p, self.audited_amount(p), shares(p['class']['insured']), shares(p['class']['audited']), deferred[key])); p = {**p, 'class': {**p['class'], 'audited': p['class']['insured']}}
            all_rows = self.truth.rows_for(person=p['id'], policy_only=True)
            if not all_rows: continue
            if p.get('on_register') is False and p['entity'] in self.named:
                # Paid through payroll and reported on the 941s, but left off the payroll register given to the auditor.
                work.setdefault('off_register', []).append((p, m(sum((r['gross'] for r in all_rows), D(0))))); continue
            segs = self.segments(p, all_rows)
            for rows, code, rated in segs:
                self.add_segment(p, rows, code, rated, len(segs) == 1, aud, held, work)
        self.off_payroll(aud, work)
        work['uninsured'] = []
        for s in self.truth.subcontractors:
            share = self.pack.one('subcontractor_minimums', self.as_of, state='ALL', subcontract_type=s['subcontract_type'])['minimum_share'] / 100   # stored as a percentage
            charged = D(0)
            for pmt in s['payments']:
                if pmt.get('covered', s.get('insured', True)): continue
                if self.truth.period_start <= dt.date.fromisoformat(pmt['date']) <= self.truth.period_end: charged += m(D(str(pmt['amount'])) * share)
            if charged:
                key = (s['state'], s['class_code']); aud[key] = aud.get(key, D(0)) + charged; work['uninsured'].append((s, charged, share))
        work['vehicles'] = []
        for v in self.spec.get('vehicles_under_contract', []):
            # Drivers' payroll of a contract vehicle with no coverage shown (VEHICLES-UNDER-CONTRACT, run quietly here and again with its trace in the exposure adjustment stage).
            item = self.vehicle_item(v); one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('VEHICLES-UNDER-CONTRACT', one, vehicles=[item])
            amt = sum((a['amount'] for a in one.acc['adjustments']), D(0))
            if not amt: continue
            key = (v['state'], v['class_code']); aud[key] = aud.get(key, D(0)) + amt; work['vehicles'].append((v, amt))
        self.add_units(aud, work)
        self.add_farm(aud, work)
        self.add_ny_rules(aud, work)
        work['leased'] = []
        for l in self.spec.get('leased_labor', []):
            end = dt.date.fromisoformat(l['covered_through']) if l.get('covered_through') else None
            unc = m(sum((D(str(i['amount'])) * D(str(l['pay_to_bill_ratio'])) for i in l['invoices']
                         if self.truth.period_start <= dt.date.fromisoformat(i['period_end']) <= self.truth.period_end and (end is None or dt.date.fromisoformat(i['period_start']) > end or l.get('alternate_employer') is False and end is None)), D(0)))
            if unc: work['leased'].append((l, unc))
        work['contractors'] = []
        for x in self.spec.get('payees_1099', []):
            if not x.get('treat_as_employee'): continue
            amt = m(sum((D(str(pm['amount'])) for pm in x['payments'] if self.truth.period_start <= dt.date.fromisoformat(pm['date']) <= self.truth.period_end), D(0)))
            for state, sp in split(amt, self.state_shares(x)).items():
                key = (state, x['class_code'])
                if self.covered_state(state): aud[key] = aud.get(key, D(0)) + sp
                else: work.setdefault('unlisted', {}); work['unlisted'][key] = work['unlisted'].get(key, D(0)) + sp
            work['contractors'].append((x, amt))
        work['reclass'] = [(p, self.audited_amount(p), shares(p['class']['insured']), shares(p['class']['audited']), None) for p in self.truth.people
                           if p['entity'] in self.named and not p['class'].get('audited_periods') and p.get('on_register') is not False and f"{p['class'].get('finding', 'F3')}-{p['id']}" not in deferred and shares(p['class']['insured']) != shares(p['class']['audited']) and not (p.get('officer') or {}).get('election') == 'excluded']
        work['reclass'] += work['reclass_periods']
        self.class_hours = work.get('hours', {}); self.audited_payroll = {k: m(v) for k, v in aud.items()}
        self.unit_pay = self.pay_by_unit()      # the average hourly wage of a class stays what the audit found when the premium is sized for a finding
        return {k: m(v) for k, v in aud.items()}, held, work

    def pay_by_unit(self):
        """The gross pay of each class in each unit of a long policy, from the checks: the measure by which an audited exposure is shared between the units."""
        if not getattr(self, 'rating_units', None): return {}
        out = {}
        for p in self.truth.people:
            if p['entity'] not in self.named: continue
            for r in self.truth.rows_for(person=p['id'], policy_only=True):
                idx = next((i for i, u in enumerate(self.rating_units) if u['from'] <= str(r['pay_date']) < u['to']), len(self.rating_units) - 1)
                for code, sh in shares(p['class']['audited']).items():
                    out.setdefault((p['state'], code), [D(0)] * len(self.rating_units))[idx] += r['gross'] * sh
        return out

    def resolve_governing(self, work):
        """A worker whose audited class is a word takes the class a rule finds. The word governing takes the governing class of the worker's location (GOVERNING-CLASS-ASSIGNMENT, run over the
        payroll of the location's other workers). The word rule:general_inclusion keeps own maintenance and similar work in the basic class the worker record names (GENERAL-INCLUSION-EXCLUSION).
        The word rule:standard_exception puts a draftsman in 8810 and an automobile salesperson in 8748 (STANDARD-EXCEPTION-8748-DRAFTING). Each rule runs quietly here, so the class is set before any
        amount is split by class, and runs again, with its trace, in the classification stage of the result."""
        if not hasattr(self, '_class_items'):
            self._class_items = {'governing': [], 'inclusion': [], 'exclusion': [], 'standard': [], 'interchange': []}
            def gross(p): return m(sum((r['gross'] for r in self.truth.rows_for(person=p['id'], policy_only=True)), D(0)))
            def first(cls): return sorted(shares(cls))[0]
            def found(rid, **given):
                one = Ctx(self, {}, {}, {})
                with self.engine.quiet(): self.engine.run(rid, one, **given)
                return next((a['class_code'] for a in one.acc['adjustments'] if a['amount'] > 0), None)
            groups = {}
            for p in self.truth.people:
                a = p['class'].get('audited')
                periods = sorted(p['class'].get('audited_periods', []), key=lambda x: x['from'])
                for i, per in enumerate(periods):
                    # A period whose class is a rule takes the class the rule finds, for the checks dated in the period (up to the next period).
                    if not str(per['code']).startswith('rule:'): continue
                    end = periods[i + 1]['from'] if i + 1 < len(periods) else '9999-12-31'
                    amt = m(sum((r['gross'] for r in self.truth.rows_for(person=p['id'], policy_only=True) if per['from'] <= str(r['pay_date']) < end), D(0)))
                    item = {'state': p['state'], 'operation': per['activity'], 'amount': amt, 'current_class': first(p['class']['insured']), 'basic_class': per['basic_class'],
                            **({'construction_class': per['construction_class']} if per.get('construction_class') else {})}
                    code = found('GENERAL-INCLUSION-EXCLUSION', operations=[item])
                    if not code: raise R.RuleError(f"no class could be found for worker {p['id']} for the period from {per['from']}")
                    per['code'] = code; self._class_items['inclusion'].append(item)
                if a == 'governing': groups.setdefault((p['state'], p.get('location')), []).append(p)
                elif a in ('rule:general_inclusion', 'rule:general_exclusion'):
                    # inclusions keep own maintenance and similar work in the basic class and put new construction in its own class. Exclusions (day care, alterations and others) take the separate class.
                    rid, key = ('GENERAL-INCLUSION-EXCLUSION', 'inclusion') if a == 'rule:general_inclusion' else ('GENERAL-EXCLUSIONS', 'exclusion')
                    item = {'state': p['state'], 'operation': p['activity'], 'amount': gross(p), 'current_class': first(p['class']['insured']), 'basic_class': p['basic_class'], **({'separate_class': p['separate_class']} if p.get('separate_class') else {})}
                    code = found(rid, operations=[item])
                    if not code: raise R.RuleError(f"no class could be found for worker {p['id']} by the rule {rid}")
                    p['class']['audited'] = code; self._class_items[key].append(item)
                elif 'rule:interchange_of_labor' in (a, p['class'].get('resolved_by')):   # resolved_by lets a second evaluation of the same case find the items again
                    # The worker's pay is split by the hours the time records show in each class. The shares are what the rule moved, as a fraction of the pay.
                    item = {'employee_id': p['id'], 'state': p['state'], 'pay': gross(p), 'hours': p['hours'], 'reported_class': first(p['class']['insured']), 'time_records': p['time_records'], 'business': p['business']}
                    one = Ctx(self, {}, {}, {})
                    with self.engine.quiet(): self.engine.run('INTERCHANGE-OF-LABOR', one, employees=[item])
                    parts = {}
                    for adj in one.acc['adjustments']:
                        if adj['amount'] > 0: parts[adj['class_code']] = parts.get(adj['class_code'], D(0)) + adj['amount']
                    if not parts: raise R.RuleError(f"no class split could be found for worker {p['id']} by the interchange of labor rule")
                    rest = item['pay'] - sum(parts.values(), D(0))   # pay the rule leaves where it was, in the class the insured reports
                    if rest > 0: parts[item['reported_class']] = parts.get(item['reported_class'], D(0)) + rest
                    p['class']['audited'] = {c: float((v / item['pay']).quantize(D('0.000001'))) for c, v in sorted(parts.items())}; p['class']['resolved_by'] = 'rule:interchange_of_labor'; self._class_items['interchange'].append(item)
                elif a == 'rule:standard_exception':
                    item = {'employee_id': p['id'], 'state': p['state'], 'role': p['role'], 'amount': gross(p), 'current_class': first(p['class']['insured']), 'records_support': True}
                    code = found('STANDARD-EXCEPTION-8748-DRAFTING', employees=[item])
                    if not code: raise R.RuleError(f"no class could be found for worker {p['id']} by the standard exception rule")
                    p['class']['audited'] = code; self._class_items['standard'].append(item)
            for (st, loc), ps in groups.items():
                pay = {}
                for q in self.truth.people:
                    if q.get('location') != loc or q['entity'] not in self.named or q['class'].get('audited') in ('governing', 'rule:general_inclusion', 'rule:general_exclusion', 'rule:standard_exception', 'rule:interchange_of_labor'): continue
                    amt = gross(q)
                    for c, sh in shares(q['class']['audited']).items(): pay[c] = pay.get(c, D(0)) + m(amt * sh)
                item = {'state': st, 'location': loc, 'classes': [{'class_code': c, 'payroll': v} for c, v in sorted(pay.items())], 'miscellaneous': [{'reported_class': first(p['class']['insured']), 'amount': gross(p)} for p in ps]}
                gov = found('GOVERNING-CLASS-ASSIGNMENT', locations=[item])
                if not gov: raise R.RuleError(f'no governing class could be found for location {loc}')
                for p in ps: p['class']['audited'] = gov
                self._class_items['governing'].append(item)
        work.update(self._class_items)

    def off_payroll(self, aud, work):
        """Pay the payroll records leave out, which another document shows (staff meals, for example). The case lists each item under off_payroll. The pay component rule is run,
        quietly, with the item marked as not in payroll, and what it adds is applied to the audited exposure."""
        for it in self.spec.get('off_payroll', []):
            p = self.truth.person(it['person']); d = dt.date.fromisoformat(it['date'])
            if p['entity'] not in self.named or not (self.truth.period_start <= d <= self.truth.period_end): continue
            cls = p['class']['audited']
            item = {'component': it['component'], 'detail': it.get('detail'), 'state': p['state'], 'class_code': cls if isinstance(cls, str) else sorted(shares(cls))[0], 'amount': m(D(str(it['amount']))), 'person': p['id'], 'in_payroll': False}
            work['components'].append(item); one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('PAYROLL-COMPONENT-TREATMENT', one, components=[item])
            change = sum((a['amount'] for a in one.acc['adjustments']), D(0))
            if not change: continue
            by_class = {}
            for state, sp in split(change, self.state_shares(p)).items():
                for c, part in split(sp, shares(cls)).items(): by_class[(state, c)] = by_class.get((state, c), D(0)) + part; aud[(state, c)] = aud.get((state, c), D(0)) + part
            work['component_adjust'].append(dict(item, change=change, by_class=by_class))

    def component_change(self, p, rows, work, cls, rated):
        """Runs the pay component rule, quietly, over each component row of a worker's checks. Returns what the rule adds to or removes from the worker's payroll, and records each change
        for the finding and each component for the trace. The rule runs again, with its trace, in the exposure adjustment stage of the result. Nothing happens for a check with no component."""
        total = D(0)
        for r in rows:
            if not r.get('component') or not rated: continue
            item = {'component': r['component'], 'detail': r.get('detail') or None, 'state': p['state'], 'class_code': cls if isinstance(cls, str) else sorted(shares(cls))[0], 'amount': m(r['bonus']), 'person': p['id']}
            one = Ctx(self, {}, {}, {})
            if r['component'] == 'double_time':      # overtime at twice the rate: the rule removes one half
                ot = {'state': item['state'], 'class_code': item['class_code'], 'total': D(0), 'double_time_pay': item['amount'], 'record_basis': 'combined_total', 'rate_increase': True}
                work['overtime_items'].append(ot)
                with self.engine.quiet(): self.engine.run('OVERTIME-EXCLUSION', one, overtime=[ot])
            else:
                work['components'].append(item)
                with self.engine.quiet(): self.engine.run('PAYROLL-COMPONENT-TREATMENT', one, components=[item])
            change = sum((a['amount'] for a in one.acc['adjustments']), D(0))
            if not change: continue
            by_class = {}
            for state, sp in split(change, self.state_shares(p)).items():
                for c, part in split(sp, shares(cls)).items(): by_class[(state, c)] = by_class.get((state, c), D(0)) + part
            work['component_adjust'].append(dict(item, change=change, by_class=by_class)); total += change
        return total

    def tips_included(self, p, rows, work):
        """Tips counted as payroll. Where the state includes tips up to the federal minimum wage, the amount counted is the
        tip credit: hours times the gap between the federal minimum wage and the cash wage, limited to the tips reported."""
        rule = self.pack.one('payroll_rules', self.as_of, state=p['state'], rule_id='tips_included')['value']
        tips = sum((r['tips'] for r in rows), D(0))
        if rule != 'up to federal minimum wage' or not tips or p['kind'] != 'hourly': return D(0)
        hours = sum((r['reg_hours'] + r['ot_hours'] for r in rows), D(0))
        credit = m(min(tips, hours * max(D(0), self.rp('federal_minimum_wage') - D(str(p['rate'])))))
        if p['entity'] in self.named: work['tips_included'] = work.get('tips_included', D(0)) + credit
        return credit

    def segments(self, p, rows):
        """Splits a worker's checks at the date a named insured endorsement takes effect for the worker's employer, and at each
        date the worker's audited class changes. Returns (rows, class code or None, rated) for each run of checks."""
        frm = self.named_from.get(p['entity']); periods = sorted(p['class'].get('audited_periods', []), key=lambda x: x['from'])
        def code_for(r):
            c = None
            for per in periods:
                if str(r['pay_date']) >= per['from']: c = per['code']
            return c
        groups = {}
        for r in rows:
            rated = p['entity'] in self.named and not (frm and r['pay_date'] < frm)
            groups.setdefault((code_for(r), rated), []).append(r)
        return [(g, c, rated) for (c, rated), g in groups.items()]

    def add_segment(self, p, rows, code, rated, whole, aud, held, work):
        st = p['state']
        gross = sum((r['gross'] for r in rows), D(0)); ot = sum((r['ot_pay'] for r in rows), D(0))
        rule = self.pack.one('payroll_rules', self.as_of, state=st, rule_id='overtime_premium_excluded')['value']
        otp = m(ot / self.rp('overtime_premium_divisor')) if (rule == 'true' and p.get('overtime_shown_separately', True)) else D(0)
        tip = self.tips_included(p, rows, work); amt = gross - otp + tip + self.component_change(p, rows, work, code or p['class']['audited'], rated)
        off = p.get('officer') if whole else None
        if off and off.get('election') == 'excluded':
            if not off.get('excluded_until'): return
            # The exclusion ends: payroll for checks after the end date counts, limited for the weeks after it.
            end = dt.date.fromisoformat(off['excluded_until']); rows = [r for r in rows if r['pay_date'] > end]
            gross = sum((r['gross'] for r in rows), D(0)); amt = gross
            if not rows: return
            work.setdefault('officer_after_exclusion', []).append((p, end))
        if off:
            lim = self.pack.one('officer_limits', self.as_of, state=st, owner_type=off.get('owner_type', 'executive_officer'))
            wk = weeks_worked(p, max(self.truth.period_start, dt.date.fromisoformat(off['excluded_until']) + dt.timedelta(days=1)) if off.get('excluded_until') else self.truth.period_start, self.truth.period_end)
            # A state publishes weekly limits or annual limits, and may publish only one bound. A missing bound does not apply.
            if lim.get('annual_maximum') is not None or lim.get('annual_minimum') is not None:
                share = wk / self.rp('weeks_per_year'); lo = m(lim['annual_minimum'] * share) if lim.get('annual_minimum') is not None else D(0); hi = m(lim['annual_maximum'] * share) if lim.get('annual_maximum') is not None else amt
            else:
                lo = m(lim['weekly_minimum'] * wk) if lim.get('weekly_minimum') is not None else D(0); hi = m(lim['weekly_maximum'] * wk) if lim.get('weekly_maximum') is not None else amt
            capped = min(max(amt, lo), hi)
            if capped != amt and not off.get('excluded_until'): work['officer_cap'].append((p, amt, capped, lim, wk))
            amt = capped
            if off.get('excluded_until'): work['officer_after_exclusion'][-1] += (amt,)
        self.check_dual_wage(p)
        cls = code or p['class']['audited']
        if code and rated and shares(code) != shares(p['class']['insured']):
            work['reclass_periods'].append((p, m(amt), shares(p['class']['insured']), shares(code), min(r['pay_date'] for r in rows)))
        target = aud if rated else held.setdefault(p['entity'], {})
        for state, sp in split(amt, self.state_shares(p)).items():
            for c, part in split(sp, shares(cls)).items():
                if rated and state in self.spec['policy'].get('stop_gap_states', []):
                    work.setdefault('stop_gap', {}); work['stop_gap'][state] = work['stop_gap'].get(state, D(0)) + part; continue
                if rated and not self.covered_state(state):
                    work.setdefault('unlisted', {}); work['unlisted'][(state, c)] = work['unlisted'].get((state, c), D(0)) + part; continue
                target[(state, c)] = target.get((state, c), D(0)) + part
        if rated:
            work['ot_premium'] += otp
            hrs = sum((D(str(r.get('reg_hours', 0))) + D(str(r.get('ot_hours', 0))) for r in rows), D(0))      # hours worked, for the average hourly wage of a construction class
            for state, sp in split(hrs, self.state_shares(p)).items():
                if state in self.spec['policy'].get('stop_gap_states', []) or not self.covered_state(state): continue
                for c, part in split(sp, shares(cls)).items(): work.setdefault('hours', {}); work['hours'][(state, c)] = work['hours'].get((state, c), D(0)) + part
            # the same split as the pay, so each finding knows its exposure by state and class
            for nm, val in (('ot_by', otp), ('tips_by', tip)):
                if not val: continue
                for state, sp in split(val, self.state_shares(p)).items():
                    if state in self.spec['policy'].get('stop_gap_states', []) or not self.covered_state(state): continue
                    for c, part in split(sp, shares(cls)).items(): work.setdefault(nm, {}); work[nm][(state, c)] = work[nm].get((state, c), D(0)) + part
        if p.get('federal_share') and rated and not self.spec['policy'].get('federal_endorsements'):
            work.setdefault('federal', []).append((p, m(amt * D(str(p['federal_share'])))))

    def state_shares(self, p):
        """A worker's payroll by state: the shares from job records where given, otherwise all in the worker's state."""
        return {k: D(str(v)) for k, v in p['state_shares'].items()} if p.get('state_shares') else {p['state']: D(1)}

    def covered_state(self, state):
        pol = self.spec['policy']; c = pol['states_3c']
        return state in pol['states_3a'] or (c['rule'] == 'listed' and state in c.get('states', [])) or (c['rule'] == 'all_except' and state not in c.get('states', []))

    def check_dual_wage(self, p):
        """Stops the build when a worker sits on the wrong side of a dual wage pair for the hourly wage in the specification."""
        for code in shares(p['class']['audited']):
            r = [x for x in self.pack.lookup('class_codes', self.as_of, state=p['state'], class_code=code) if x.get('dual_wage_side')]
            if not r: continue
            r = r[0]; verified = p.get('regular_wage_verified', True) and p['kind'] == 'hourly'
            high_ok = verified and D(str(p['rate'])) >= r['dual_wage_threshold']
            if (r['dual_wage_side'] == 'high') != high_ok:
                raise ValueError(f"{p['name']}: class {code} is the {r['dual_wage_side']} wage side, but the regular hourly wage {p['rate']} with records verified={verified} points to the other side")

    def audited_amount(self, p):
        """The worker's payroll after the overtime premium is taken out: one third of overtime paid at time and a half, and one half of overtime paid at double time."""
        rows = self.truth.rows_for(person=p['id'], policy_only=True); gross = sum((r['gross'] for r in rows), D(0)); ot = sum((r['ot_pay'] for r in rows), D(0))
        dbl = sum((r['bonus'] for r in rows if r.get('component') == 'double_time'), D(0))
        rule = self.pack.one('payroll_rules', self.as_of, state=p['state'], rule_id='overtime_premium_excluded')['value']
        if rule != 'true': return m(gross)
        out = gross - (m(ot / self.rp('overtime_premium_divisor')) if p.get('overtime_shown_separately', True) else D(0))
        if dbl: out -= m(dbl / D(str(self.pack.one('overtime_rules', self.as_of, state='ALL', rule_id='double_time_divisor')['value'])))
        return m(out)

    def delta(self, aud, changes):
        """Final premium difference between the audited exposure and the exposure with the given changes undone.
        The result remembers the changes, so the reconciliation can apply the finding's own exposure by class."""
        alt = dict(aud)
        for key, amt in changes: alt[key] = alt.get(key, D(0)) + amt
        alt = {k: v for k, v in alt.items() if v}
        return PremiumChange(float(self.premium(aud)[1] - self.premium(alt)[1]), [(k, -a) for k, a in changes])

    def reconcile(self, aud, findings, fin, prem):
        """From the premium at estimated exposure to the final premium. Each confirmed finding's own exposure by class is applied in
        turn, then the remaining payroll difference as F1, then charges outside the class premium. Steps add, so the residual is zero."""
        e0 = prem(self.estimates); cur = dict(self.estimates); run = e0; steps = []
        def step(kind, ref, desc, new):
            nonlocal run
            steps.append({'order': len(steps) + 1, 'kind': kind, 'ref': ref, 'description': desc, 'amount': float(m(new - run)), 'running_total': float(m(new))}); run = new
        for f in findings:
            if f['status'] != 'confirmed' or not f.get('_changes'): continue
            for k, a in f['_changes']: cur[k] = cur.get(k, D(0)) + D(str(a))
            step('finding', f['instance_id'], f['rule']['rule'], prem({k: v for k, v in cur.items() if v}))
        if any(abs(aud.get(k, D(0)) - cur.get(k, D(0))) >= D('0.01') for k in set(aud) | set(cur)):
            step('finding', 'F1', 'Payroll differences from the estimate not explained by other findings', prem(aud))
        if abs(fin - run) >= D('0.01'): step('charge', 'outside_class_premium', 'Charges outside the class premium, such as stop gap', fin)
        return {'estimated_premium': float(m(e0)), 'steps': steps, 'final_premium': float(m(fin)), 'residual': float(m(fin - run))}

    # ---------------- premium
    def rate(self, state, cls): return self.pack.carrier_rate(self.carrier, state, cls, self.as_of)

    def deposit(self):
        """Deposit premium: the premium on the estimates, or the share of it the policy holds as a deposit under monthly reporting."""
        return m(self.premium(self.annual_estimates)[1] * D(str(self.spec['policy'].get('deposit_share', 1))))

    def stop_gap(self, sg, steps=None):
        """Employers liability stop gap premium for payroll in a state where only the state fund writes workers' compensation."""
        tot = D(0)
        for state, pay in sorted((sg or {}).items()):
            rate = self.pack.carrier_value(self.carrier, state, 'stop_gap_rate', self.as_of); amt = m(pay / 100 * rate); tot += amt
            if steps is not None:
                steps.append({'order': len(steps) + 1, 'step': 'stop_gap', 'state': state, 'input': float(pay), 'factor': float(rate), 'output': float(amt),
                              'rule': {'source': f"Reference pack {self.pack.meta['version']}", 'rule': 'Stop gap employers liability, Employers Liability Coverage Endorsement WC 00 03 03', 'state': state, 'edition_effective_date': str(self.as_of)}})
        return tot

    def long_term_units(self):
        """The 12 month units of a policy longer than one year and 16 days, from the rule LONG-TERM-POLICY-UNITS, run quietly. None for any other policy."""
        pol = self.spec['policy']
        if not pol.get('long_term'): return None
        one = Ctx(self, {}, {}, {})
        with self.engine.quiet(): self.engine.run('LONG-TERM-POLICY-UNITS', one, policy=self.long_term_given()['policy'])
        return one.acc.get('policy_units')

    def long_term_given(self):
        pol = self.spec['policy']
        return {'policy': {'start': pol['effective'], 'end': pol['expiration'], 'fixed_rate': bool((pol.get('long_term') or {}).get('fixed_rate'))}} if pol.get('long_term') else {}

    def unit_shares_of(self, exp):
        """The share of each class's exposure that falls in each unit: by the days of the units for an estimate, and by the class's pay in each unit for what the audit found."""
        units = self.rating_units; days = [(dt.date.fromisoformat(u['to']) - dt.date.fromisoformat(u['from'])).days for u in units]; tot = sum(days)
        by_days = [D(d) / D(tot) for d in days]; est = exp is self.estimates or exp is getattr(self, 'annual_estimates', None); aud = getattr(self, 'unit_pay', {})
        out = {}
        for k in exp:
            pay = aud.get(k)
            out[k] = by_days if est or not pay or not sum(pay) else [p_ / sum(pay) for p_ in pay]
        return out

    def premium(self, exp, steps=None):
        """The premium on an exposure. A policy longer than one year is rated as one policy for each 12 month unit: each unit takes its share of the exposure, and is priced at the rates, the experience modification, the discount, the expense constant and the minimum of its own first day. The premiums add up."""
        if not getattr(self, 'rating_units', None): return self.premium_of(exp, steps)
        shares = self.unit_shares_of(exp); n = len(self.rating_units); std = fin = D(0); used = {k: D(0) for k in exp}; keep = (self.as_of, dict(self.engine.dates))
        try:
            for i, u in enumerate(self.rating_units, start=1):
                part = {}
                for k, v in exp.items():
                    amt = (v - used[k]) if i == n else m(v * shares[k][i - 1]); used[k] += amt; part[k] = amt
                self.as_of = dt.date.fromisoformat(u['rates_as_of']); self.engine.dates['policy_effective_date'] = self.as_of
                sub = [] if steps is not None else None
                s_, f_ = self.premium_of({k: v for k, v in part.items() if v}, sub); std += s_; fin += f_
                if steps is not None:
                    for x in sub: steps.append(dict(x, order=len(steps) + 1, unit=i))
        finally: self.as_of = keep[0]; self.engine.dates.update(keep[1])
        return std, fin

    def premium_of(self, exp, steps=None):
        """The premium on an exposure: the rating steps run in turn. With a list of steps the run is the primary one: each step is written to the
        list and the trace. Without one it is a recomputation, to size a finding, and runs quietly."""
        ctx = Ctx(self); ctx.vars['steps_on'] = steps is not None
        with (contextlib.nullcontext() if steps is not None else self.engine.quiet()):
            for rid in [r for r in self.engine.cat.order('premium_step') if r in CHAIN[self.line]]:
                if rid not in CHARGES: self.engine.run(rid, ctx, exp=exp); continue
                if rid == 'PREMIUM-CREDIT-VERIFICATION': self.claimed_credits(ctx)
                given = self.charge_inputs(rid, ctx, exp)
                if given: self.engine.run(rid, ctx, **given); self.apply_charges(ctx)
        if steps is not None: steps += ctx.acc['steps']
        return ctx.vars['std'], ctx.vars['fin']

    def claimed_credits(self, ctx):
        """The credits the policy claims that need proof at audit. The policy gives each at the percent the filing sets, on the manual premium, so the deposit carries it. The rule PREMIUM-CREDIT-VERIFICATION reverses it where the certificate does not cover the audited period."""
        for c_ in self.spec['policy'].get('premium_credits') or []:
            row = self.pack.lookup('premium_credits', self.as_of, state=c_['state'], type=c_['type'])
            if not row: continue
            ctx.acc.setdefault('charges', []).append({'rule': 'PREMIUM-CREDIT-VERIFICATION', 'step': 'premium_credit', 'state': c_['state'], 'class_code': None, 'input': ctx.vars.get('man'), 'factor': -D(str(row[0]['percent'])),
                                                      'amount': -m(ctx.vars.get('man') * D(str(row[0]['percent'])) / 100), 'reason': f"The {c_['type'].replace('_', ' ')} credit the policy claims"})
        self.apply_charges(ctx)

    def charge_inputs(self, rid, ctx, exp):
        """The facts a charge rule reads, from the policy record and the manual premium the chain has reached. None when the policy holds no such fact, and then no charge is made."""
        pol = self.spec['policy']; st = pol['primary_state']; man = ctx.vars.get('man')
        if rid == 'GL-COVERAGE-PARTS':
            n = pol.get('additional_insureds')
            return {'parts': [{'coverage': 'additional_insured', 'state': st, 'count': n}]} if n else None
        if rid == 'SCHEDULE-RATING-AT-AUDIT':
            sch = pol.get('schedule_rating')
            return {'schedule': {'state': st, 'premium': ctx.vars['std'], 'inception_percent': sch['inception_percent'], **({'filing_allows_change': True, 'audit_percent': sch['audit_percent']} if sch.get('audit_percent') is not None else {})}} if sch else None
        if rid == 'CONSTRUCTION-WAGE-CREDIT':
            prog = pol.get('wage_credit_program')
            if not prog: return None
            if exp is self.estimates or exp is getattr(self, 'annual_estimates', None): return None      # an estimate has no hours, so it earns no credit
            hrs = getattr(self, 'class_hours', {}); aud_ = getattr(self, 'audited_payroll', {}); out = []
            for (s_, c_), v in sorted(exp.items()):
                rows_ = self.pack.lookup('class_codes', self.as_of, state=s_, class_code=c_); ig = rows_[0]['industry_group'] if rows_ else None
                if ig != 'Contracting': continue
                # The overtime premium is already out of the audited payroll where the state excludes it, so none is left for the program to take out of the wage
                out.append({'state': s_, 'program': prog, 'class_code': c_, 'payroll': v, 'hours': (v * hrs[(s_, c_)] / aud_[(s_, c_)]) if hrs.get((s_, c_)) and aud_.get((s_, c_)) else D(0), 'overtime_premium': D(0), 'manual_premium': m(v / 100 * self.rate(s_, c_))})
            return {'classes': out} if out else None
        if rid == 'PREMIUM-CREDIT-VERIFICATION':
            cr = pol.get('premium_credits')
            if not cr or exp is self.estimates or exp is getattr(self, 'annual_estimates', None): return None      # nobody verifies a credit at inception
            out = []
            for c_ in cr:
                row = self.pack.lookup('premium_credits', self.as_of, state=c_['state'], type=c_['type'])
                if not row: continue
                # the credit the policy gave is the one the filing sets; the certificate must cover the audited period for it to stand
                out.append({'state': c_['state'], 'type': c_['type'], 'percent': row[0]['percent'], 'certified_from': c_.get('from'), 'certified_to': c_.get('to'), 'period_start': str(self.truth.period_start), 'period_end': str(self.truth.period_end), 'manual_premium': man})
            return {'credits': out} if out else None
        if rid == 'VOLUNTARY-COMPENSATION':
            vc = pol.get('voluntary_compensation')
            if not vc or exp is self.estimates or exp is getattr(self, 'annual_estimates', None): return None      # the group's payroll is known at audit
            return {'groups': [{'group': g['group'], 'state_law': g['state_law'], 'class_code': g['class_code'], 'payroll': D(str(g['payroll']))} for g in vc]}
        if rid == 'ASSIGNED-RISK':
            ar = pol.get('assigned_risk')
            if not ar: return None
            return {'assigned': {'state': st, 'policy_end': pol['expiration'], 'audit_completed_on': self.spec['audit']['completed_at'][:10],
                                 'surcharge_factor': D(str(ar['surcharge_factor'])), 'premium': ctx.vars['std']}}
        if rid == 'INCREASED-LIMITS-CHARGE':
            lim = pol.get('employers_liability_limits')
            return {'limits': {'state': st, **lim, 'manual_premium': man}} if lim else None
        waivers = [e for e in pol.get('endorsements', []) if e['change_type'] == 'waiver_of_subrogation']
        if not waivers: return None
        out = []
        for e in waivers:
            if e['waiver_type'] == 'blanket': base = man
            else: base = m(sum((v / 100 * self.rate(s, c) for (s, c), v in exp.items() if c in e['classes']), D(0)))   # a specific waiver is charged on the premium of its work
            out.append({'state': e.get('state', st), 'type': e['waiver_type'], 'premium': base})
        return {'waivers': out}

    def apply_charges(self, ctx):
        """Adds what a charge rule wrote to the standard premium, and records it as a step. Each charge is part of the premium subject to discount (a reading the project lists for confirmation)."""
        seen = ctx.vars.get('charges_seen', 0); new = ctx.acc.get('charges', [])[seen:]; ctx.vars['charges_seen'] = seen + len(new)
        for c in new:
            ctx.vars['std'] = m(ctx.vars['std'] + c['amount'])
            ref = c['reason'] if c['step'] in ('waiver_of_subrogation', 'gl_factors', 'construction_wage_credit', 'premium_credit', 'assessment', 'manual_premium') else 'Schedule rating' if c['step'] == 'schedule_rating' else 'Employers liability increased limits'
            _step(ctx, c['step'], state=c['state'], **({'input': float(c['input'])} if c['input'] is not None else {}), factor=float(c['factor']), output=float(ctx.vars['std']), rule=_ref(ctx, ref))

    def interim_billed(self, dep):
        """What was billed or credited between the deposit and the audit: premium on monthly reports, or the return premium credited when the policy was cancelled, pro rata on days unearned."""
        if self.spec.get('monthly_reports'): return self.monthly_interim()
        canc = self.spec['policy'].get('cancellation')
        if not canc or self.spec['audit'].get('response') == 'none': return D(0)
        eff, exp_, cd = (dt.date.fromisoformat(x) for x in (self.spec['policy']['effective'], self.spec['policy']['expiration'], canc['date']))
        return -m(dep * D((exp_ - cd).days) / D((exp_ - eff).days))

    def monthly_interim(self):
        """Premium billed on the monthly reports, at the carrier rate and experience modification."""
        mr = self.spec.get('monthly_reports') or []
        return m(sum((D(str(v)) / 100 * self.rate(self.spec['policy']['primary_state'], c) * self.mod for r_ in mr for c, v in r_['payroll'].items()), D(0)))

    def month_payroll(self, month):
        """Audited payroll of named insureds on checks dated in a month, before officer limits, with overtime premium excluded where the state excludes it."""
        tot = D(0)
        for p in self.truth.people:
            if p['entity'] not in self.named: continue
            rows = [r for r in self.truth.rows_for(person=p['id'], policy_only=True) if str(r['pay_date'])[:7] == month]
            if not rows: continue
            rule = self.pack.one('payroll_rules', self.as_of, state=p['state'], rule_id='overtime_premium_excluded')['value']
            tot += sum((r['gross'] - (m(r['ot_pay'] / self.rp('overtime_premium_divisor')) if rule == 'true' else D(0)) for r in rows), D(0))
        return tot

    def claims_match(self):
        # Claims are matched against the workers the payroll records show, as an auditor would match them.
        names = {p['name']: p['id'] for p in self.truth.people if p.get('on_register') is not False}
        return [{'claim_id': c['claim_id'], 'matched_worker_id': names.get(c['claimant_name']), 'matched': c['claimant_name'] in names} for c in self.truth.claims]

    def reconciliation(self):
        """Form 941 against the payroll register, by entity and quarter. Differences come from reported tips and pre-tax deferrals."""
        out = []
        for eid in self.truth.entities:
            for q in self.truth.quarters(eid):
                t = self.truth.quarter_totals(eid, q)
                if not t: continue
                out.append({'source_a': 'form_941 line 5c', 'source_b': 'payroll_register', 'entity_id': eid, 'period': q, 'amount_a': float(t['gross'] + t['tips']), 'amount_b': float(t['gross']),
                            'difference': float(t['tips']), 'explained': True, 'explanation': 'Line 5c includes tips reported by employees, which are not paid through payroll' if t['tips'] else 'Agree'})
                if t['k401']:
                    out.append({'source_a': 'form_941 line 2', 'source_b': 'payroll_register', 'entity_id': eid, 'period': q, 'amount_a': float(t['gross'] + t['tips'] - t['k401']), 'amount_b': float(t['gross'] + t['tips']),
                                'difference': float(-t['k401']), 'explained': True, 'explanation': 'Line 2 excludes pre-tax 401(k) deferrals, which workers compensation payroll includes'})
        for f in self.federal_forms():
            out.append({'source_a': 'form_940 line 3', 'source_b': 'payroll_register', 'entity_id': f['entity_id'], 'period': f['year'], 'amount_a': float(f['form_total']), 'amount_b': float(f['audited_payroll']),
                        'difference': float(f['form_total'] - f['audited_payroll']), 'explained': True, 'explanation': 'Agree'})
        return out

    def federal_forms(self):
        """Form 940 totals against the payroll register, for each Form 940 the case holds: total payments to all employees, and the audited payroll of the same calendar year."""
        out = []
        for d in self.spec['documents']:
            if d['type'] == 'irs_940':
                total, _ = self.truth.annual_gross(d['entity'], int(d['year'])); out.append({'form': '940', 'year': str(d['year']), 'audited_payroll': total, 'form_total': total, 'entity_id': d['entity']})
        return out

    def edition(self, st):
        r = [x for x in self.pack.lookup('loss_costs', self.as_of, state=st)]
        return r[0]['effective_from'] if r else self.as_of

    # ---------------- findings, outcome and result
    def deposit_figure(self):
        """The deposit premium as the billing extract holds it. The payload is built before the rules run, so it needs the figure first."""
        aud, held, work = self.exposure(); dep = self.deposit()
        if work.get('stop_gap') or self.spec['policy'].get('stop_gap_estimates'): dep += self.stop_gap({k: D(str(v)) for k, v in self.spec['policy'].get('stop_gap_estimates', {}).items()})
        return dep

    def result(self, date_check=None):
        """Runs the rules in their fixed order: the date check, the checks, the findings, the premium steps, then the outcome. Returns the result and the figures the payload needs."""
        spec = self.spec; ex = spec['expected']; self.engine.trace = []
        aud, held, work = self.exposure(); ctx = Ctx(self, aud, held, work)
        noncompliant = spec['audit'].get('response') == 'none'
        ctx.vars.update(ex=ex, noncompliant=noncompliant, dep=self.deposit(), interim=self.interim_billed(self.deposit()), date_check=date_check)
        self.engine.facts['has_stop_gap'] = bool(work.get('stop_gap') or spec['policy'].get('stop_gap_estimates'))
        self.run_stage('date_check', ctx)
        self.run_stage('check', ctx, verifications=self.federal_forms() or None, **self.period_given(), **self.cancellation_given(), **self.long_term_given())
        self.run_stage('classification', ctx)
        for rid, name, key in (('GOVERNING-CLASS-ASSIGNMENT', 'locations', 'governing'), ('GENERAL-INCLUSION-EXCLUSION', 'operations', 'inclusion'), ('GENERAL-EXCLUSIONS', 'operations', 'exclusion'), ('STANDARD-EXCEPTION-8748-DRAFTING', 'employees', 'standard'), ('INTERCHANGE-OF-LABOR', 'employees', 'interchange'),
                                  ('STANDARD-EXCEPTION-FIELD-DUTIES', 'employees', 'field_duties'), ('DIVISION-OF-PAYROLL', 'employees', 'division')):
            if work.get(key): self.engine.run(rid, ctx, **{name: work[key]})
        ops = self.insured_subcontractor_operations() if spec.get('multiple_basic_classes') else []
        if ops: self.engine.run('MULTIPLE-BASIC-CLASSES', ctx, operations=ops)
        # A state outside Item 3A with payroll that Item 3C lists is added at audit by the rule, which runs here with its trace.
        listed = sorted({s_ for s_, _ in aud if s_ not in spec['policy']['states_3a'] and self.covered_state(s_)})
        if listed: self.engine.run('ADD-CLASS-OR-STATE-AT-AUDIT', ctx, additions=[{'kind': 'state', 'state': s_, 'in_item_3c': True} for s_ in listed])
        cw = spec.get('classification_wording')
        if cw: self.engine.run('CLASSIFICATION-WORDING', ctx, assignments=[{'state': cw['state'], **a} for a in cw['assignments']])
        if work.get('farm'): self.engine.run('FARM-OPERATIONS', ctx, farm=work['farm'])
        if work.get('wrap_up_items'): self.engine.run('WRAP-UP-CARVE-OUT', ctx, jobsites=work['wrap_up_items'])
        if work.get('ny_weeks'): self.engine.run('NY-PAYROLL-LIMITATION', ctx, weekly_pay=self.cap_items(work['ny_weeks'], self.jobsite_facts(), work['wrap_up_removed']))
        if spec.get('mercantile'): self.engine.run('MERCANTILE-CLASSIFICATION', ctx, mercantile={'state': spec['mercantile']['state'], 'receipts': [{'merchandise_type': r['merchandise_type'], 'wholesale': r['wholesale'], 'amount': D(str(r['amount']))} for r in spec['mercantile']['receipts']]})
        if spec.get('unclassified'): self.engine.run('UNCLASSIFIED-BUSINESS', ctx, business={'state': spec['policy']['primary_state'], 'candidates': spec['unclassified']['candidates']})
        if spec.get('principal_business'): self.engine.run('PRINCIPAL-BUSINESS', ctx, classes=self.principal_classes(ctx))
        if spec.get('classification_timing') is not None: self.engine.run('CLASSIFICATION-CORRECTION-TIMING', ctx, corrections=self.timing_items(spec['classification_timing']))
        # A revised audit is made after the insured's dispute. The rule for windows checks that the dispute came inside the state's look-back limit.
        rv = spec.get('revision') or {}
        if rv.get('_running') == 'revised' and rv.get('dispute_date'):
            self.engine.run('APPEAL-AND-REAUDIT-WINDOWS', ctx, requests=[{'state': spec['policy']['primary_state'], 'kind': 'reaudit', 'request_date': rv['dispute_date'], 'policy_end': spec['policy']['expiration']}])
        # A state the payroll shows that is on neither Item 3A nor Item 3C is held by the rule for additions at audit. The finding F10-STATE reports what the rule held, and owns the review item,
        # so the rule runs here with a scratch context: its trace is kept and its own review item is not added a second time.
        adds = [{'kind': 'state', 'state': s_, 'in_item_3c': s_ in (spec['policy']['states_3c'].get('states') or [])} for s_ in sorted({s_ for s_, _ in work.get('unlisted', {})})]
        if adds:
            scratch = Ctx(self, {}, {}, {}); self.engine.run('ADD-CLASS-OR-STATE-AT-AUDIT', scratch, additions=adds)
            ctx.vars['held_states'] = {h['state'] for h in scratch.acc.get('held_additions', [])}
        self.run_stage('exposure_adjustment', ctx, components=work.get('components') or None, overtime=work.get('overtime_items') or None, vehicles=[self.vehicle_item(v) for v, _ in work.get('vehicles', [])] or None, units=[self.unit_item(u) for u, _ in work.get('units', [])] or None)
        if not noncompliant:
            self.run_stage('finding', ctx)
            std, fin = self.premium(aud, ctx.acc['steps']); ctx.vars.update(std=std, fin=fin)
        self.run_stage('premium_step', ctx, skip=CHAIN['WC'] + CHAIN['GL'], **self.noncompliance_given(ctx), **self.deductible_given(ctx))
        self.run_stage('outcome', ctx, **self.statistical_given(ctx), **self.zero_given(ctx))
        self.run_stage('collectability', ctx, **self.refund_given(ctx), **self.clock_given(ctx))
        return self.assemble(ctx)

    def insured_subcontractor_operations(self):
        """The work of each subcontractor whose payments were all covered by its own workers compensation. Such a subcontractor is classed by its own work, so the rule MULTIPLE-BASIC-CLASSES moves nothing for it."""
        return [{'state': s['state'], 'class_code': s['class_code'], 'amount': m(sum((D(str(x['amount'])) for x in s['payments']), D(0))), 'insured_subcontractor': True}
                for s in self.spec.get('subcontractors', []) if s['payments'] and all(x.get('covered', s.get('insured', True)) for x in s['payments'])]

    def farm_item(self, aud):
        """The facts for FARM-OPERATIONS: the audited payroll of the class the farm reports its work in, the classes of its operations (found from the wording of the class table), and their acres. There are no records that divide the pay, so the acres divide it."""
        f = self.spec.get('farm'); st = f['state']; ops = []
        for o in f['operations']:
            hit = [c for c in self.pack.lookup('class_codes', self.as_of, state=st) if o['operation'].lower() in c['phraseology'].lower() and c['phraseology'].lower().startswith('farm')]
            if len(hit) != 1: return None
            ops.append({'operation': o['operation'], 'class_code': hit[0]['class_code'], 'acres': D(str(o['acres']))})
        rep = max((o['class_code'] for o in ops), key=lambda c: aud.get((st, c), D(0)))      # the class the farm's workers are reported in
        return {'state': st, 'payroll': aud.get((st, rep), D(0)), 'reported_class': rep, 'migrant_seasonal': bool(f.get('migrant_seasonal')), 'operations': ops}

    def add_farm(self, aud, work):
        """Divides the payroll of the reported farm class between the operations by acres (FARM-OPERATIONS, run quietly here and again with its trace in the result)."""
        if not self.spec.get('farm'): return
        item = self.farm_item(aud)
        if item is None or not item['payroll']: return
        one = Ctx(self, {}, {}, {})
        with self.engine.quiet(): self.engine.run('FARM-OPERATIONS', one, farm=item)
        for a in one.acc['adjustments']: aud[(item['state'], a['class_code'])] = aud.get((item['state'], a['class_code']), D(0)) + a['amount']
        work['farm'] = item

    def ny_weeks(self):
        """Each week of pay of a worker of a named insured, as the New York cap reads it: the check pays two weeks, each half of the pay less the premium part of overtime, at the job site the worker was on that week."""
        out = []; div = self.rp('overtime_premium_divisor')
        for p in self.truth.people:
            if p['entity'] not in self.named or p.get('officer'): continue
            cls = next(iter(shares(p['class']['audited'])))
            for r in self.truth.rows_for(person=p['id'], policy_only=True):
                pay = r['reg_pay'] + r['ot_pay'] - m(r['ot_pay'] / div); hrs = D(str(r.get('reg_hours', 0))) + D(str(r.get('ot_hours', 0)))
                for back in (7, 0):
                    we = r['pay_date'] - dt.timedelta(days=back)
                    site = next((j['jobsite'] for j in p.get('jobs', []) if j['from'] <= str(we) <= j['to']), p.get('default_jobsite'))
                    out.append({'worker': p['id'], 'state': p['state'], 'class_code': cls, 'week_ending': str(we), 'amount': m(pay / 2), 'hours': hrs / 2, 'jobsite_id': site})
        return out

    def jobsite_facts(self):
        """The job sites of the audit: id, name, state, project type and the wrap-up the project is enrolled in."""
        return {j['id']: j for j in self.spec.get('job_projects', [])}

    def add_ny_rules(self, aud, work):
        """Pay on a project enrolled in a wrap-up program is removed (WRAP-UP-CARVE-OUT), and the weekly pay of the rest is capped at the New York limit (NY-PAYROLL-LIMITATION), except on a one or two family house.
        Both run quietly here and again with their traces in the result. The hours of the weeks removed leave the hours of the class, so the average hourly wage of the class stays right."""
        if not self.spec.get('ny_weekly'): return
        weeks = self.ny_weeks(); sites = self.jobsite_facts(); work['ny_weeks'] = weeks; items = self.wrap_up_items(weeks, sites); removed_sites = set()
        if items:
            one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('WRAP-UP-CARVE-OUT', one, jobsites=items)
            for a in one.acc['adjustments']: aud[(a['state'], a['class_code'])] = aud.get((a['state'], a['class_code']), D(0)) + a['amount']
            removed_sites = {it['jobsite_id'] for it in items if it['jobsite_id'] not in {x['jobsite_id'] for x in one.acc.get('wrap_up_included', [])}}
            for w in weeks:
                if w['jobsite_id'] in removed_sites:
                    key = (w['state'], w['class_code']); work.setdefault('hours', {}); work['hours'][key] = work['hours'].get(key, D(0)) - w['hours']
        work['wrap_up_items'] = items; work['wrap_up_removed'] = removed_sites
        capped = self.cap_items(weeks, sites, removed_sites)
        one = Ctx(self, {}, {}, {})
        with self.engine.quiet(): self.engine.run('NY-PAYROLL-LIMITATION', one, weekly_pay=capped)
        for a in one.acc['adjustments']: aud[(a['state'], a['class_code'])] = aud.get((a['state'], a['class_code']), D(0)) + a['amount']

    def wrap_up_items(self, weeks, sites):
        out = []
        for sid, j in sorted(sites.items()):
            w = j.get('wrap_up')
            if not w: continue
            for cls in sorted({x['class_code'] for x in weeks if x['jobsite_id'] == sid}):
                ws = [x for x in weeks if x['jobsite_id'] == sid and x['class_code'] == cls]
                out.append({'jobsite_id': sid, 'name': j['name'], 'state': j['state'], 'class_code': cls, 'period_start': min(x['week_ending'] for x in ws), 'period_end': max(x['week_ending'] for x in ws), 'payroll': m(sum((x['amount'] for x in ws), D(0))),
                            'project_payroll_records': True, 'wrap_up': {'program': w['program'], 'enrolled_from': w['enrolled_from'], 'enrolled_to': w['enrolled_to'], 'certificate': bool(w.get('certificate', True))}})
        return out

    def cap_items(self, weeks, sites, removed_sites):
        return [{'class_code': w['class_code'], 'amount': w['amount'], 'project_type': (sites.get(w['jobsite_id']) or {}).get('project_type')} for w in weeks if w['jobsite_id'] not in removed_sites]

    def unit_item(self, u):
        """A count of units that is not payroll, as NON-PAYROLL-BASIS reads it. The count of vehicles is the vehicle years: the days each vehicle was in service in the period, over 365."""
        return {'state': u['state'], 'class_code': u['class_code'], 'unit': u['unit'], 'count': D(str(u['count'])) if u.get('count') is not None else (D(sum(r['days'] for r in u['rows'])) / D(365)).quantize(D('0.0001'))}

    def add_units(self, aud, work):
        """The payroll the state sets for a count of vehicles, volunteers or athlete weeks (NON-PAYROLL-BASIS, run quietly here and again with its trace in the exposure adjustment stage)."""
        work['units'] = []
        for u in self.spec.get('exposure_units', []):
            one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('NON-PAYROLL-BASIS', one, units=[self.unit_item(u)])
            amt = sum((a['amount'] for a in one.acc['adjustments']), D(0))
            if not amt: continue
            key = (u['state'], u['class_code']); aud[key] = aud.get(key, D(0)) + amt; work['units'].append((u, amt))

    def vehicle_item(self, v):
        return {'vendor': v['name'], 'state': v['state'], 'class_code': v['class_code'], 'contract_price': D(str(v['contract_price'])), 'fuel_maintenance': D(str(v.get('fuel_maintenance', 0))),
                'coverage_evidence': v.get('coverage_evidence', False), 'payroll_available': v.get('payroll_available', False)}

    def principal_classes(self, ctx):
        """The payroll of every operation of the insured, by state and class, for PRINCIPAL-BUSINESS: the audited payroll and the payroll held for an entity the policy does not name."""
        pay = dict(ctx.aud)
        for rows in ctx.held.values():
            for k, v in rows.items(): pay[k] = pay.get(k, D(0)) + v
        return [{'state': s, 'class_code': c, 'payroll': v} for (s, c), v in sorted(pay.items())]

    def deferred_corrections(self):
        """The reclassifications that apply only to the renewal policy, by finding instance. Only a case that asks for the timing check (classification_timing in its spec) has any.
        The rule CLASSIFICATION-CORRECTION-TIMING decides, from the day the correction was found, and runs quietly here: result() runs it again with a trace."""
        if '_deferred' in self.__dict__: return self._deferred
        out = {}; cfg = self.spec.get('classification_timing')
        if cfg is not None:
            items = self.timing_items(cfg); scratch = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('CLASSIFICATION-CORRECTION-TIMING', scratch, corrections=items)
            out = {c['finding_id']: c for c in scratch.acc.get('corrections', []) if c['applies_from'] == 'renewal'}
        self._deferred = out; return out

    def timing_items(self, cfg):
        """The corrections to put to the timing rule: each worker whose audited class differs from the reported class. A correction that raises premium is one whose rate is higher."""
        pol = self.spec['policy']; found = self.spec['audit']['completed_at'][:10]; items = []
        for p in self.truth.people:
            c = p['class']; ins, aud = c['insured'], c['audited']
            if p['entity'] not in self.named or c.get('audited_periods') or not isinstance(ins, str) or not isinstance(aud, str) or ins == aud: continue
            up = self.rate(p['state'], aud) > self.rate(p['state'], ins)
            items.append({'finding_id': f"{c.get('finding', 'F3')}-{p['id']}", 'state': p['state'], 'policy_start': pol['effective'], 'policy_end': pol['expiration'], 'discovered_on': found,
                          'direction': 'raises_premium' if up else 'lowers_premium', 'misrepresentation': bool(cfg.get('misrepresentation')), 'risk_type': cfg.get('risk_type')})
        return items

    def correction_records(self, ctx):
        """The timing of each reclassification as the result schema holds it. A correction that applies to the renewal takes effect on the day the policy ends."""
        pol = self.spec['policy']; date = {'renewal': pol['expiration']}
        return [{'finding_id': c['finding_id'].split('-')[0], 'instance_id': c['finding_id'], 'direction': 'up' if c['direction'] == 'raises_premium' else 'down', 'discovered_on': c['discovered_on'], 'applies_from': date.get(c['applies_from'], c['applies_from']),
                 'window': c['window'], 'reason': c['reason']} for c in ctx.acc['corrections']]

    def next_term(self, aud, work):
        """The exposure to estimate for the next term. A correction that waits for the renewal is rated in the corrected class from then on."""
        out = dict(aud)
        for p, amt, ins_sh, aud_sh, _ in work.get('deferred', []):
            for c, v in split(amt, ins_sh).items(): out[(p['state'], c)] = out.get((p['state'], c), D(0)) - v
            for c, v in split(amt, aud_sh).items(): out[(p['state'], c)] = out.get((p['state'], c), D(0)) + v
        return {k: v for k, v in out.items() if v}

    def zero_given(self, ctx):
        """The facts for ZERO-EXPOSURE: the audited exposure of every class the policy was written for or the audit found. An audit that was not completed has none."""
        if ctx.vars.get('noncompliant') or any(ctx.aud.values()): return {}      # the rule is asked for only when the audit found no exposure at all
        return {'classes': [{'state': s, 'class_code': c, 'exposure': ctx.aud.get((s, c), D(0))} for s, c in sorted(set(ctx.aud) | set(self.estimates))]}

    def statistical_given(self, ctx):
        """The facts for STATISTICAL-REPORT: the audited exposure by state and class with the manual rate and premium of each, and the policy start. An audit that was not completed has no audited exposure to report.
        A revised audit gives a correction report. A policy with no exposure gives a no-exposure report."""
        if ctx.vars.get('noncompliant'): return {}
        pol = self.spec['policy']
        classes = [{'state': s, 'class_code': c, 'exposure': float(val), 'rate': float(self.rate(s, c)), 'premium': float(m(val / 100 * self.rate(s, c)))} for (s, c), val in sorted(ctx.aud.items())]
        rep = {'state': pol['primary_state'], 'policy_start': pol['effective'], 'classes': classes}
        if not classes: rep['no_exposure'] = True
        if (self.spec.get('revision') or {}).get('_running') == 'revised': rep['correction_type'] = 'revised_audit'
        return {'report': rep}

    def refund_given(self, ctx):
        """The facts for RETURN-PREMIUM-TIMING: the state and the day the audit was completed, for a case that asks for the check and whose audit returns premium."""
        if not self.spec.get('return_premium_deadline') or ctx.vars.get('code') != 'complete_return_premium': return {}
        return {'refund': {'state': self.spec['policy']['primary_state'], 'audit_completed_on': self.spec['audit']['completed_at'][:10]}}

    def cancellation_given(self):
        """The facts for CANCELLATION-METHOD: who cancelled, and whether a pro rata cancellation endorsement is on the policy. Only a cancelled policy asks for the check."""
        c = self.spec['policy'].get('cancellation')
        if not c or self.spec['audit'].get('response') == 'none': return {}      # a cancelled policy whose insured sent no records has no audit to price
        pol = self.spec['policy']
        return {'cancellation': {'state': pol['primary_state'], 'cancelled_by': c['initiated_by'], 'pro_rata_endorsement': any(e['change_type'] == 'pro_rata_cancellation' for e in pol.get('endorsements', [])), 'reason': c.get('reason')}}

    def period_given(self):
        """The facts for AUDIT-PERIOD: the policy period and the audit period the carrier set. Only a case whose workflow sets an audit period asks for the check."""
        ap = self.spec['policy'].get('audit_period')
        if not ap: return {}
        pol = self.spec['policy']
        return {'period': {'policy_start': pol['effective'], 'policy_end': (dt.date.fromisoformat((pol.get('cancellation') or {}).get('date') or pol['expiration']) - dt.timedelta(days=1)).isoformat(), 'audit_from': ap['from'], 'audit_to': ap['to']}}

    def deductible_given(self, ctx):
        """The facts for DEDUCTIBLE-POLICY: the state, the amount, the hazard group of the largest class and the standard premium. The table holds the amounts it holds, and the rule sends any other to an auditor."""
        d = self.spec['policy'].get('deductible')
        if not d or ctx.vars.get('noncompliant'): return {}
        st = self.spec['policy']['primary_state']; big = max(ctx.aud, key=lambda k: ctx.aud[k]) if ctx.aud else None
        row = self.pack.lookup('class_codes', self.as_of, state=st, class_code=big[1]) if big else []
        return {'deductible': {'state': st, 'amount': D(str(d['amount'])), 'hazard_group': row[0]['hazard_group'] if row else None, 'premium': ctx.vars.get('std', D(0))}}

    def noncompliance_given(self, ctx):
        """The facts for NONCOMPLIANCE-BY-STATE: whether the endorsement was on the policy at inception, how many times the carrier asked for the records, and the estimated premium. Only an audit that was completed, on a policy that carries the endorsement, asks for the check:
        it prices the charge the carrier was entitled to, and the charge is removed because the records came."""
        pol = self.spec['policy']; end = [e for e in pol.get('endorsements', []) if e['change_type'] == 'noncompliance_charge']
        if not end or ctx.vars.get('noncompliant') or not self.spec['audit'].get('attempts'): return {}
        return {'noncompliance': {'state': pol['primary_state'], 'endorsement_at_inception': all(e['effective_date'] <= pol['effective'] for e in end), 'attempts': len(self.spec['audit']['attempts']), 'estimated_premium': self.deposit()}}

    def clock_given(self, ctx):
        """The facts for AUDIT-CLOCK: the state, the end of the policy, the day the audit was completed and the day the notice of additional premium was sent. Only a case whose workflow records a notice asks for the check."""
        n = self.spec['audit'].get('notice'); ar = bool(self.spec['policy'].get('assigned_risk'))
        if not n and not ar: return {}      # a notice is checked against the state's deadline, and an assigned risk audit against its own
        return {'clock': {'state': self.spec['policy']['primary_state'], 'policy_end': self.spec['policy']['expiration'], 'audit_completed_on': self.spec['audit']['completed_at'][:10],
                          'notice_given_on': n['sent_at'] if n else None, 'assigned_risk': ar}}

    def overrides(self):
        """The auditor decisions recorded for this case, as overrides of rule outputs. They never change a record or a parameter table."""
        return [{'rule_id': d['rule_id'], 'item_id': d['item_id'], 'original_output': d['original_output'], 'new_output': d['new_output'], 'auditor': d['decided_by'], 'decided_on': d['decided_on'], 'reason': d['reason']}
                for d in (self.spec.get('hitl') or {}).get('decisions', [])]

    def answered(self):
        """The review items an auditor has answered. They leave the list of open items and stay in the result as overrides."""
        return {d['item_id'] for d in (self.spec.get('hitl') or {}).get('decisions', [])}

    def review_block(self, code):
        """The review record. With no recorded decision it follows the outcome. With decisions it names the reviewer and what they decided."""
        ds = (self.spec.get('hitl') or {}).get('decisions', [])
        if not ds:
            req = code == 'complete_auditor_review' and self.line == 'WC'
            return {'required': req, 'reviewer': None, 'decision': 'pending' if req else 'not_required', 'decided_at': None, 'reason': None}
        last = ds[-1]
        return {'required': True, 'reviewer': last['decided_by'], 'decision': 'amended' if any(d['decision'] != 'confirm' for d in ds) else 'accepted', 'decided_at': last['decided_on'] + 'T00:00:00Z', 'reason': last['reason']}

    def assemble(self, ctx):
        spec, v, work, held = self.spec, ctx.vars, ctx.work, ctx.held; aud = ctx.aud; code = v['code']; findings = ctx.acc['findings']
        std, fin, dep, interim = v['std'], v['fin'], v['dep'], v['interim']
        fr = lambda f_: {'field': f_, 'status': 'stated', 'decisive': True}; checks = v['checks']
        return {
         'header': {'audit_id': spec['audit']['audit_id'], 'engagement_id': spec['audit']['engagement_id'], 'policy_number': spec['policy']['number'], 'line': 'WC', 'format_version': '0.2',
                    'run': {'run_id': 'expected', 'completed_at': spec['audit']['completed_at'], 'payload_fingerprint': 'expected', 'ruleset_fingerprint': 'expected', 'engine_version': 'expected', 'model_calls': 0}},
         'outcome': {'code': code, 'reason_code': v['ex'].get('reason_code', code), 'review_items': [i for i in ctx.acc['review_items'] if i['item_id'] not in self.answered()]},
         'flags': ctx.acc['flags'], 'checks': [{'check_id': c, 'order': i + 1, 'result': r, 'fields_read': [fr(x) for x in fl]} for i, (c, r, fl) in enumerate(checks)],
         'findings': findings,
         'exposure_by_state_class': [{'state': s, 'class_code': c, 'basis': 'payroll', 'estimated': float(self.estimates.get((s, c), D(0))), 'audited': float(val), 'difference': float(val - self.estimates.get((s, c), D(0))),
                                      'computed_from': [f'workers of named insureds in {s} class {c}, check dates {self.truth.period_start} to {self.truth.period_end}']} for (s, c), val in sorted(aud.items())],
         'premium': {'currency': 'USD', 'steps': ctx.acc['steps'], 'standard_premium': float(std), 'final_premium': float(fin), 'deposit': float(dep), 'interim_billed': float(interim), 'adjustment': float(fin - dep - interim), 'reconciliation': v['recon']},
         'derived': {'claims_match': self.claims_match(), 'rule_editions': [{'state': s, 'bureau': self.pack.one('jurisdictions', self.as_of, state=s)['bureau'], 'edition_effective_date': str(self.edition(s))} for s in sorted({s for s, _ in aud})],
                     'period_coverage': [], 'reconciliation': self.reconciliation(), 'payroll_by_state': [{'state': s, 'amount': float(sum((val for (s2, _), val in aud.items() if s2 == s), D(0))), 'computed_from': ['exposure_by_state_class']} for s in sorted({s for s, _ in aud})]
                                         + [{'state': s, 'amount': float(m(val)), 'computed_from': ['payroll for work in a stop gap state, charged at the stop gap rate']} for s, val in sorted((work.get('stop_gap') or {}).items())],
                     'governing_class': [{'state': s, 'class_code': max([(c, val) for (s2, c), val in aud.items() if s2 == s and c not in ('8810', '8742', '8871')] or [(c, val) for (s2, c), val in aud.items() if s2 == s], key=lambda x: x[1])[0]} for s in sorted({s for s, _ in aud})]},
         'data_quality': [{k: val for k, val in d.items() if k not in ('true_value', 'shown_value', 'record_type', 'first_only')} | ({'resolved_value': d['true_value']} if d.get('true_value') else {}) for d in self.case.register] + ctx.acc.get('dq', []),
         'records_requests': v['requests'], 'what_would_change': ctx.acc['wwc'],
         'ledger': {'by_check': [{'check_id': c, 'fields': [fr(x) for x in fl]} for c, _, fl in checks], 'by_finding': [{'instance_id': f['instance_id'], 'fields': []} for f in findings]},
         'model_contributions': [], 'review': self.review_block(code),
         'next_term_estimate': [{'state': s, 'class_code': c, 'basis': 'payroll', 'amount': float(val)} for (s, c), val in sorted(self.next_term(aud, work).items())],
         'trace': self.engine.trace, 'ruleset': self.engine.cat.ruleset(), **({'date_check': ctx.vars['date_check']} if ctx.vars.get('date_check') else {}), **({'statistical_report': ctx.acc['statistical_report']} if ctx.acc.get('statistical_report') else {}), **({'collectability': ctx.acc['collectability']} if ctx.acc.get('collectability') else {}), **({'cancellation': ctx.acc['cancellation']} if ctx.acc.get('cancellation') else {}), **({'policy_units': ctx.acc['policy_units']} if ctx.acc.get('policy_units') else {}), **({'noncompliance': dict(ctx.acc['noncompliance'], applied=bool(ctx.vars.get('noncompliant')), reason='The charge is removed because the records came and the audit was completed' if not ctx.vars.get('noncompliant') else 'The records did not come')} if ctx.acc.get('noncompliance') else {}), **({'classification_corrections': self.correction_records(ctx)} if ctx.acc.get('corrections') else {}), **({'overrides': self.overrides()} if self.overrides() else {})}, {'deposit': dep, 'final': fin, 'exposure': aud, 'held': held}

def fmt_m(x): return f'{m(x):,.2f}'


class GLEvaluation(Evaluation):
    line = 'GL'

    """Expected result for a general liability audit.

    | Step | Rule | Source |
    | --- | --- | --- |
    | 1 | Payroll classes take gross pay of workers in the class. Clerical office payroll is rated only where the carrier rule says so | gl_carrier_rules clerical_payroll_rated |
    | 2 | Subcontract cost paid to subcontractors with general liability in force for the work goes to the total cost class | gl_classes, specification |
    | 3 | Cost paid to subcontractors without general liability for the work is rated under the class of the work performed | gl_carrier_rules uninsured_subcontractor_treatment |
    | 4 | Premium is exposure divided by 1,000 times the carrier rate. The carrier rate is the premises and operations loss cost plus the products and completed operations loss cost, times the carrier multiplier, rounded to three places | gl_loss_costs, carrier_rating_values |
    | 5 | The carrier minimum premium applies | carrier_rating_values gl_minimum_premium |
    """

    def rate(self, state, cls):
        lc = self.pack.one('gl_loss_costs', self.as_of, state=state, class_code=cls)
        lcm = self.pack.carrier_value(self.carrier, state, 'gl_loss_cost_multiplier', self.as_of)
        return ((lc['premises_operations'] + (lc['products_completed_operations'] or D(0))) * lcm).quantize(D(1).scaleb(-int(self.rp('gl_rate_rounding_places'))), rounding=ROUND_HALF_UP)

    def basis(self, cls): return self.pack.one('gl_classes', self.as_of, class_code=cls)['premium_basis']

    def exposure(self):
        aud, work = {}, {'uninsured': [], 'ot_premium': D(0), 'officer_cap': [], 'reclass': []}
        rated_clerical = self.pack.one('gl_carrier_rules', self.as_of, carrier=self.carrier, rule_id='clerical_payroll_rated')['value'] == 'true'
        for p in self.truth.people:
            cls = p['class']['audited']
            if p['entity'] not in self.named or (cls is None and not rated_clerical): continue
            rows = self.truth.rows_for(person=p['id'], policy_only=True); amt = sum((r['gross'] for r in rows), D(0))
            if self.spec.get('gl_payroll') and cls is not None and self.basis(cls) == 'payroll': amt = self.gl_payroll_amount(p, rows)
            if amt: aud[(p['state'], cls)] = aud.get((p['state'], cls), D(0)) + amt
        excl_affiliate = self.pack.one('gl_carrier_rules', self.as_of, carrier=self.carrier, rule_id='intercompany_sales_between_named_insureds')['value'] == 'exclude'
        for g in self.spec.get('gl_sales', []):
            for month, v in g['months'].items():
                if not (self.truth.period_start <= dt.date.fromisoformat(month + '-01') <= self.truth.period_end): continue
                amt = D(str(v['gross'])) - D(str(v.get('sales_tax', 0))) - D(str(v.get('returns', 0))) - (D(str(v.get('affiliate', 0))) if excl_affiliate else D(0))
                aud[(g['state'], g['class_code'])] = aud.get((g['state'], g['class_code']), D(0)) + amt
        for s in self.truth.subcontractors:
            unins = D(0)
            for pmt in s['payments']:
                if not (self.truth.period_start <= dt.date.fromisoformat(pmt['date']) <= self.truth.period_end): continue
                amt = D(str(pmt['amount']))
                if pmt.get('gl_covered', True): aud[(s['state'], s['total_cost_class'])] = aud.get((s['state'], s['total_cost_class']), D(0)) + amt
                else: unins += amt
            if unins:
                key = (s['state'], s['gl_trade_class']); aud[key] = aud.get(key, D(0)) + unins; work['uninsured'].append((s, unins, None))
        self.add_gl_groups(aud, work)
        return {k: m(v) for k, v in aud.items()}, {}, work

    def run_gl_groups(self, ctx):
        for g in self.spec.get('gl_ledger', []): self.engine.run('GL-GROSS-SALES', ctx, sales=self.gl_ledger_item(g))
        for a in self.spec.get('gl_area', []): self.engine.run('GL-AREA-ADMISSIONS-TOTAL-COST', ctx, exposure=self.gl_space_item(a))

    def gl_ledger_item(self, g):
        """A ledger of one class as GL-GROSS-SALES reads it: the lines with their amounts, and the wholesale value of goods moved to the insured's own store."""
        return {'ledger': [dict({'item': l['item'], 'amount': D(str(l['amount']))}, **({'wholesale_value': D(str(l['wholesale_value']))} if l.get('wholesale_value') is not None else {})) for l in g['lines']], 'intercompany_endorsement': bool(g.get('intercompany_endorsement'))}

    def gl_space_item(self, a):
        return {'state': a['state'], 'class_code': a['class_code'], 'spaces': [dict({'area': D(str(sp['area']))}, **({'mechanical_area': D(str(sp['mechanical_area']))} if sp.get('mechanical_area') is not None else {})) for sp in a['spaces']]}

    def add_gl_groups(self, aud, work):
        """The exposure of the classes whose basis the rules build: gross sales from the ledger lines of a class (GL-GROSS-SALES) and area from the spaces of a class (GL-AREA-ADMISSIONS-TOTAL-COST), run quietly here and again with their traces in the result."""
        for g in self.spec.get('gl_ledger', []):
            one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('GL-GROSS-SALES', one, sales=self.gl_ledger_item(g))
            key = (g['state'], g['class_code']); aud[key] = aud.get(key, D(0)) + one.acc['gl_sales']['premises_operations_base']
        for a in self.spec.get('gl_area', []):
            one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('GL-AREA-ADMISSIONS-TOTAL-COST', one, exposure=self.gl_space_item(a))
            key = (a['state'], a['class_code']); aud[key] = aud.get(key, D(0)) + one.acc['gl_exposure'][-1]['exposure']

    def gl_sublines(self, exp):
        """The premium of each subline (premises and operations, products and completed operations) by state, at the carrier multiplier, for the carrier minimum of each subline."""
        out = {}
        for (s, c), v in exp.items():
            lc = self.pack.one('gl_loss_costs', self.as_of, state=s, class_code=c); lcm = self.pack.carrier_value(self.carrier, s, 'gl_loss_cost_multiplier', self.as_of)
            for sub, cost in (('premises_operations', lc['premises_operations']), ('products_completed_operations', lc['products_completed_operations'])):
                if cost: out[(s, sub)] = out.get((s, sub), D(0)) + v / 1000 * cost * lcm
        return [{'state': s, 'subline': sub, 'premium': m(v)} for (s, sub), v in sorted(out.items())]

    def gl_payroll_item(self, p, rows):
        """A worker as GL-PAYROLL-DEFINITION reads him: the gross pay and the premium part of overtime, or the kind of officer whose pay counts at a flat amount."""
        gross = sum((r['gross'] for r in rows), D(0)); ot = sum((r['ot_pay'] for r in rows), D(0)); dbl = sum((r['bonus'] for r in rows if r.get('component') == 'double_time'), D(0))
        dd = D(str(self.pack.one('overtime_rules', self.as_of, state='ALL', rule_id='double_time_divisor')['value']))
        return {'kind': p.get('gl_kind', 'employee'), 'gross': gross, 'overtime_premium': m(ot / self.rp('overtime_premium_divisor') + dbl / dd)}

    def gl_payroll_amount(self, p, rows):
        one = Ctx(self, {}, {}, {})
        with self.engine.quiet(): self.engine.run('GL-PAYROLL-DEFINITION', one, payroll=[self.gl_payroll_item(p, rows)])
        return one.acc['gl_payroll'][-1]['payroll']

    def gl_payroll_items(self):
        items = []
        for p in self.truth.people:
            cls = p['class']['audited']
            if p['entity'] not in self.named or cls is None or self.basis(cls) != 'payroll': continue
            rows = self.truth.rows_for(person=p['id'], policy_only=True)
            if rows: items.append(self.gl_payroll_item(p, rows))
        return items

    def edition(self, st):
        r = self.pack.lookup('gl_loss_costs', self.as_of, state=st); return r[0]['effective_from'] if r else self.as_of

    def deposit_figure(self): return self.premium(self.estimates)[1]

    def result(self, date_check=None):
        spec = self.spec; ex = spec['expected']; self.engine.trace = []
        aud, held, work = self.exposure(); ctx = Ctx(self, aud, held, work)
        ctx.vars.update(ex=ex, noncompliant=False, dep=self.premium(self.estimates)[1], interim=D(0), date_check=date_check)
        self.run_stage('date_check', ctx); self.run_stage('check', ctx); self.run_stage('classification', ctx); self.run_stage('exposure_adjustment', ctx, payroll=(self.gl_payroll_items() or None) if spec.get('gl_payroll') else None); self.run_gl_groups(ctx); self.run_stage('finding', ctx)
        std, fin = self.premium(aud, ctx.acc['steps']); ctx.vars.update(std=std, fin=fin)
        self.engine.facts['blocked'] = bool(ex.get('requests_block_completion') and any(d['resolution'] == 'requested_record' for d in self.case.register))
        self.run_stage('premium_step', ctx, skip=CHAIN['WC'] + CHAIN['GL']); self.run_stage('outcome', ctx); self.run_stage('collectability', ctx, **self.refund_given(ctx), **self.clock_given(ctx))
        return self.assemble(ctx)

    def assemble(self, ctx):
        spec, v, aud = self.spec, ctx.vars, ctx.aud; code = v['code']; findings = ctx.acc['findings']; st = spec['policy']['primary_state']
        std, fin, dep, interim = v['std'], v['fin'], v['dep'], v['interim']
        fr = lambda f_: {'field': f_, 'status': 'stated', 'decisive': True}; checks = v['checks']
        return {
         'header': {'audit_id': spec['audit']['audit_id'], 'engagement_id': spec['audit']['engagement_id'], 'policy_number': spec['policy']['number'], 'line': 'GL', 'format_version': '0.2',
                    'run': {'run_id': 'expected', 'completed_at': spec['audit']['completed_at'], 'payload_fingerprint': 'expected', 'ruleset_fingerprint': 'expected', 'engine_version': 'expected', 'model_calls': 0}},
         'outcome': {'code': code, 'reason_code': v['ex'].get('reason_code', code), 'review_items': [i for i in ctx.acc['review_items'] if i['item_id'] not in self.answered()]}, 'flags': [],
         'checks': [{'check_id': c, 'order': i + 1, 'result': r, 'fields_read': [fr(x) for x in fl]} for i, (c, r, fl) in enumerate(checks)], 'findings': findings,
         'exposure_by_state_class': [{'state': s, 'class_code': c, 'basis': self.basis(c), 'estimated': float(self.estimates.get((s, c), D(0))), 'audited': float(val), 'difference': float(val - self.estimates.get((s, c), D(0))),
                                      'computed_from': [f'{self.basis(c).replace("_", " ")} in class {c}, {self.truth.period_start} to {self.truth.period_end}']} for (s, c), val in sorted(aud.items())],
         'premium': {'currency': 'USD', 'steps': ctx.acc['steps'], 'standard_premium': float(std), 'final_premium': float(fin), 'deposit': float(dep), 'interim_billed': float(interim), 'adjustment': float(fin - dep - interim), 'reconciliation': v['recon']},
         'derived': {'claims_match': self.claims_match(), 'rule_editions': [{'state': st, 'bureau': 'ISO', 'edition_effective_date': str(self.edition(st))}], 'period_coverage': [], 'reconciliation': self.reconciliation(),
                     'payroll_by_state': [{'state': st, 'amount': float(sum((val for (s, c), val in aud.items() if self.basis(c) == 'payroll'), D(0))), 'computed_from': ['exposure_by_state_class, payroll classes']}], 'governing_class': []},
         'data_quality': [{k: val for k, val in d.items() if k not in ('true_value', 'shown_value', 'record_type', 'first_only')} | ({'resolved_value': d['true_value']} if d.get('true_value') else {}) for d in self.case.register] + ctx.acc.get('dq', []),
         'records_requests': v['requests'], 'what_would_change': ctx.acc['wwc'],
         'ledger': {'by_check': [{'check_id': c, 'fields': [fr(x) for x in fl]} for c, _, fl in checks], 'by_finding': [{'instance_id': f['instance_id'], 'fields': []} for f in findings]},
         'model_contributions': [], 'review': self.review_block(code),
         'next_term_estimate': [{'state': s, 'class_code': c, 'basis': self.basis(c), 'amount': float(val)} for (s, c), val in sorted(aud.items())],
         'trace': self.engine.trace, 'ruleset': self.engine.cat.ruleset(), **({'date_check': ctx.vars['date_check']} if ctx.vars.get('date_check') else {})}, {'deposit': dep, 'final': fin, 'exposure': aud, 'held': {}}


# =====================================================================================================================
# The rules. Each function is bound to its record in reference/rules/<rule_id>.yaml and holds the body only. Authority, dates,
# inputs, parameters and outputs are in the record. The values a rule uses come from reference tables, through params.
# =====================================================================================================================
import os

# ---------------- date check
@rule('DATE-CHECK')
def date_check_rule(ctx, inputs, params):
    """Runs before every other rule, on the date check the build made from the payload alone. It gates the answer key in three ways. The audit period it used
    must be the window every rule reads, or the build stops. A record set aside raises a data quality issue. A fact with no known period is not used to set
    premium: it raises an issue, a request for dated records and a review item for an auditor. Statements in conflict are held for an auditor too."""
    dc = ctx.vars.get('date_check')
    if dc is None: return {}
    ev = ctx.ev
    if (dc['audit_period']['from'], dc['audit_period']['to']) != (str(ev.truth.period_start), str(ev.truth.period_end)):
        raise R.RuleError(f"the date check used the audit period {dc['audit_period']} but the rules read {ev.truth.period_start} to {ev.truth.period_end}")
    keys = {l['document_id']: l['document_key'] for l in ev.case.labels}
    dq = ctx.acc.setdefault('dq', []); register = [{'issue_id': d['issue_id'], 'documents': d['documents'], 'rule': d['rule']} for d in ev.case.register]
    nxt = lambda: f"DQ{1 + max([int(''.join(ch for ch in x['issue_id'] if ch.isdigit()) or 0) for x in register + dq] + [0])}"
    for e in dc['split']:
        old = next((x for x in register if e['document_id'] in x['documents'] and x['rule'] == 2), None)
        if old: e['issue_id'] = old['issue_id']
    for e in dc['out_of_period']:
        old = next((x for x in register if e['document_id'] in x['documents'] and x['rule'] == 2), None)
        if old: e['issue_id'] = old['issue_id']; continue
        e['issue_id'] = nxt(); dq.append({'issue_id': e['issue_id'], 'rule': 2, 'kind': 'quality', 'documents': [e['document_id']], 'fields': e.get('paths', [])[:5], 'description': e['reason'], 'resolution': 'no_effect', 'affects_premium': False})
    for e in dc['unknown_period']:
        name = e['record_type'].replace('_', ' '); key = keys.get(e['document_id'], e['document_id'])
        old = next((x for x in register if e['document_id'] in x['documents']), None)
        if old: e['issue_id'] = old['issue_id']
        else:
            e['issue_id'] = nxt()
            dq.append({'issue_id': e['issue_id'], 'rule': 1, 'kind': 'missing', 'documents': [e['document_id']], 'fields': e.get('paths', [])[:5], 'description': f"The {name} carries no date, so its {e['count']} figures cannot set premium", 'resolution': 'requested_record', 'affects_premium': False})
            ctx.acc['requests'].append({'record_type': e['record_type'], 'reason': f"The {name} carries no date. Send dated records for the audit period", 'settles': [e['issue_id']]})
        ctx.acc['review_items'].append({'item_id': f'RV-DATE-{key}', 'text': f"The {name} has no date, so its {e['count']} figures are not used to set premium. Decide the period it covers, or ask for dated records", 'field': (e.get('paths') or [''])[0], 'who_confirms': 'auditor'})
    for n, c in enumerate(dc['conflicts'], start=1):
        item = f"RV-CONFLICT-{c['subject']}-{c['attribute']}-{n}"; held = c.get('held_findings') or []
        who = ev.truth.entities.get(c['subject'], {}).get('name', c['subject']); vals = [x['value'] for x in c['statements']]
        what = (f"who holds the office of {vals[0].get('title')} at {who}: {' and '.join(str(v.get('holder')) for v in vals)}" if vals and all(isinstance(v, dict) and 'holder' in v for v in vals)
                else f"the {c['attribute'].replace('_', ' ')} of {who}")
        ctx.acc['review_items'].append({'item_id': item, 'text': f"Two statements disagree about {what}. The earlier statement holds for now. Decide which statement is right", 'field': f"timelines[{c['subject']}].{c['attribute']}",
                                        **({'finding_instance': held[0]} if held else {}), 'who_confirms': 'auditor'})
        ctx.vars.setdefault('held_findings', []).extend(held)
    ctx.vars['date_review'] = bool(dc['unknown_period'] or dc['conflicts'])
    return dict(dc['counts'])

# ---------------- the ten checks. A check declares the fields it reads. Its result comes from the findings, in OUT-CHECK-RESULTS.
def _check(ctx, check_id, wc_fields, gl_fields=None):
    ctx.acc['checks'].append((check_id, wc_fields if ctx.ev.line == 'WC' or gl_fields is None else gl_fields))
    return {'check': check_id}

@rule('CHK-SETUP')
def chk_setup(ctx, inputs, params): return _check(ctx, 'setup', ['policy.period', 'policy.states_3a'], ['policy.period'])
@rule('CHK-SCOPE')
def chk_scope(ctx, inputs, params): return _check(ctx, 'scope', ['records.entities_in_records', 'policy.named_insureds'])
@rule('CHK-COMPLETENESS')
def chk_completeness(ctx, inputs, params): return _check(ctx, 'completeness', ['records.received'])
@rule('CHK-RECONCILIATION')
def chk_reconciliation(ctx, inputs, params): return _check(ctx, 'reconciliation', ['sources.payroll'], ['sources.payroll', 'gl.subcontract_cost'])
@rule('CHK-WORKERS')
def chk_workers(ctx, inputs, params): return _check(ctx, 'workers', ['officers', 'workers[*].worker_type'], ['workers[*].worker_type'])
@rule('CHK-EXPOSURE-MEASURES')
def chk_exposure(ctx, inputs, params): return _check(ctx, 'exposure_measures', ['workers[*].overtime', 'workers[*].pay_components'], ['gl.basis_amounts', 'gl.subcontract_cost'])
@rule('CHK-LOCATION')
def chk_location(ctx, inputs, params): return _check(ctx, 'location', ['workers[*].pay_components.state'], ['policy.locations'])
@rule('CHK-CLASSIFICATION')
def chk_classification(ctx, inputs, params): return _check(ctx, 'classification', ['workers[*].class_assignments'], ['subcontractors[*].coverage'])
@rule('CHK-PREMIUM')
def chk_premium(ctx, inputs, params): return _check(ctx, 'premium', ['policy.rating_factors', 'policy.estimated_exposure'], ['policy.estimated_exposure'])
@rule('CHK-OUTCOME')
def chk_outcome(ctx, inputs, params): return _check(ctx, 'outcome', [])

# ---------------- findings, in the order they are raised
@rule('F1')
def f1_exposure(ctx, inputs, params):
    ev = ctx.ev; floor = params.value('rule_parameters', rule_id='finding_rounding_floor')
    for (st, c), v in sorted(ctx.aud.items()):
        est = ev.estimates.get((st, c), D(0)); diff = v - est
        if abs(diff) >= floor: ctx.acc['findings'].append({'instance_id': f'F1-{st}-{c}', 'finding_id': 'F1', 'status': 'confirmed', 'direction': 'up' if diff > 0 else 'down', 'state': st, 'class_code': c,
                                      'exposure_change': float(diff), 'premium_change': float(m(diff / 100 * ev.rate(st, c) * ev.mod)), 'rule': ctx.rr('Premium basis'), 'cited_facts': [],
                                      'checks_before_raising': [{'check': 'policy period cut by pay date', 'result': 'passed'}], 'missing_signals': []})
    return {'floor': floor}

@rule('F12')
def f12_gl_basis(ctx, inputs, params):
    ev = ctx.ev; floor = params.value('rule_parameters', rule_id='finding_rounding_floor')
    for (s, c), v in sorted(ctx.aud.items()):
        est = ev.estimates.get((s, c), D(0)); diff = v - est
        if abs(diff) < floor or any(x['gl_trade_class'] == c for x, _, _ in ctx.work['uninsured']) and not est: continue
        fid = 'F12' if ev.basis(c) in ('total_cost', 'gross_sales') else 'F1'
        ctx.acc['findings'].append({'instance_id': f'{fid}-{s}-{c}', 'finding_id': fid, 'status': 'confirmed', 'direction': 'up' if diff > 0 else 'down', 'state': s, 'class_code': c, 'exposure_change': float(diff),
                             'premium_change': float(m(diff / 1000 * ev.rate(s, c))), 'rule': ctx.rr(f"Premium basis: {ev.basis(c).replace('_', ' ')}"), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'basis read from the class', 'result': 'passed'}] + ([{'check': 'subcontract cost from the ledger, all subcontractors', 'result': 'passed'}] if ev.basis(c) == 'total_cost' else []), 'missing_signals': []})
    return {'floor': floor}

@rule('F8-COMPONENT')
def f8_component(ctx, inputs, params):
    """One finding for each pay component the audit removed from payroll or added to it, with the premium it changes."""
    groups = {}
    for a in ctx.work.get('component_adjust', []): groups.setdefault((a['component'], a['detail']), []).append(a)
    for (comp, det), items in groups.items():
        by_class = {}
        for a in items:
            for k, v in a['by_class'].items(): by_class[k] = by_class.get(k, D(0)) + v
        total = sum((a['change'] for a in items), D(0))
        ctx.acc['findings'].append({'instance_id': 'F8-' + comp.upper() + ('-' + det.upper() if det else ''), 'finding_id': 'F8', 'status': 'confirmed', 'direction': 'up' if total > 0 else 'down', 'state': items[0]['state'], 'class_code': items[0]['class_code'],
                                    'exposure_change': float(total), 'premium_change': ctx.ev.delta(ctx.aud, [(k, -v) for k, v in by_class.items()]), 'rule': ctx.rr('Payroll rule, pay components'),
                                    'cited_facts': [], 'checks_before_raising': [{'check': 'component named on the payroll record', 'result': 'passed'}], 'missing_signals': []})
    return {'components': len(groups)}

@rule('F8-TIPS')
def f8_tips(ctx, inputs, params):
    work = ctx.work
    if not work.get('tips_included'): return {}
    wage = params.value('rule_parameters', rule_id='federal_minimum_wage')
    ctx.acc['findings'].append({'instance_id': 'F8-TIPS', 'finding_id': 'F8', 'status': 'confirmed', 'direction': 'up', 'exposure_change': float(work['tips_included']),
                         'premium_change': ctx.ev.delta(ctx.aud, [(k, -v) for k, v in work.get('tips_by', {}).items()]), 'rule': ctx.rr('Payroll rule, tips up to the federal minimum wage'),
                         'cited_facts': [], 'checks_before_raising': [{'check': 'tipped hours and cash wage by employee', 'result': 'passed'}], 'missing_signals': []})
    return {'tips': work['tips_included'], 'wage': wage}

@rule('F8-OT')
def f8_overtime(ctx, inputs, params):
    work = ctx.work
    if not work['ot_premium']: return {}
    divisor = params.value('rule_parameters', rule_id='overtime_premium_divisor')
    ctx.acc['findings'].append({'instance_id': 'F8-OT', 'finding_id': 'F8', 'status': 'confirmed', 'direction': 'down', 'exposure_change': float(-work['ot_premium']),
                         'premium_change': ctx.ev.delta(ctx.aud, [(k, v) for k, v in work.get('ot_by', {}).items()]), 'rule': ctx.rr('Payroll rule, overtime premium'),
                         'cited_facts': [], 'checks_before_raising': [{'check': 'overtime shown separately by employee', 'result': 'passed'}], 'missing_signals': []})
    return {'excluded': work['ot_premium'], 'divisor': divisor}

@rule('F7-LIMIT')
def f7_officer_limit(ctx, inputs, params):
    for p, amt, capped, lim, wk in ctx.work['officer_cap']:
        params.touch('officer_limits', state=p['state'], owner_type=(p.get('officer') or {}).get('owner_type', 'executive_officer'))
        ctx.acc['findings'].append({'instance_id': f"F7-{p['id']}", 'finding_id': 'F7', 'status': 'confirmed', 'direction': 'down' if capped < amt else 'up', 'state': p['state'], 'class_code': p['class']['audited'],
                             'exposure_change': float(capped - amt), 'premium_change': ctx.ev.delta(ctx.aud, [((p['state'], p['class']['audited']), amt - capped)]), 'rule': ctx.rr('Executive officer payroll limits'),
                             'cited_facts': [], 'checks_before_raising': [{'check': f"weeks worked in period: {wk:.2f}", 'result': 'passed'}, {'check': 'officer election on file', 'result': 'passed'}], 'missing_signals': []})
    return {}

@rule('F9')
def f9_leased(ctx, inputs, params):
    for l, unc in ctx.work['leased']:
        ctx.acc['findings'].append({'instance_id': f"F9-{l['id']}", 'finding_id': 'F9', 'status': 'indeterminate', 'direction': 'up', 'state': l['state'], 'class_code': l['class_code'], 'exposure_change': float(unc),
                             'rule': ctx.rr('Leased and temporary workers'), 'cited_facts': [], 'checks_before_raising': l.get('checks', []),
                             'missing_signals': [{'field': f"leased_labor[{l['id']}].coverage", 'who_supplies': 'insured'}]})
        ctx.acc['review_items'].append({'item_id': f"RV-F9-{l['id']}", 'text': f"Confirm whether {l['firm']} covered its workers at the insured's premises" + (f" after {l['covered_through']}" if l.get('covered_through') else '') + ", or charge the labor portion of its invoices", 'field': f"leased_labor[{l['id']}].coverage", 'finding_instance': f"F9-{l['id']}", 'who_confirms': 'auditor'})
        ctx.acc['wwc'].append({'target': f"F9-{l['id']}", 'field': f"leased_labor[{l['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate from {l['firm']} for the full period with an Alternate Employer Endorsement (WC 00 03 01) naming the insured", 'effect': f"F9-{l['id']} cleared"})
    return {}

@rule('F10-FED')
def f10_federal(ctx, inputs, params):
    work = ctx.work
    for p, amt in work.get('federal', []):
        ctx.acc['findings'].append({'instance_id': f"F10-FED-{p['id']}", 'finding_id': 'F10', 'status': 'indeterminate', 'direction': 'up', 'state': p['state'], 'class_code': p['class']['audited'] if isinstance(p['class']['audited'], str) else None,
                             'exposure_change': float(amt), 'rule': ctx.rr('Longshore and Harbor Workers Compensation Act exposure'), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'work on piers or vessels in job records', 'result': 'passed'}, {'check': 'federal endorsement on the policy', 'result': 'failed', 'note': 'None attached'}],
                             'missing_signals': [{'field': 'policy.federal_endorsements', 'who_supplies': 'carrier'}]})
    if work.get('federal'):
        ids = [f"F10-FED-{p['id']}" for p, _ in work['federal']]; tot = sum((a for _, a in work['federal']), D(0))
        ctx.acc['flags'].append({'flag': 'coverage_gap', 'reason': 'Work on piers and vessels may fall under the federal Longshore and Harbor Workers Compensation Act. The policy has no longshore endorsement', 'finding_instances': ids})
        ctx.acc['flags'].append({'flag': 'refer_underwriting', 'reason': 'Federal maritime exposure not contemplated at underwriting', 'finding_instances': ids})
        ctx.acc['review_items'].append({'item_id': 'RV-F10-FED', 'text': 'Decide with underwriting whether to add the longshore endorsement and how to treat the federal exposure for the expired term', 'field': 'policy.federal_endorsements', 'finding_instance': ids[0], 'who_confirms': 'underwriting'})
        ctx.acc['wwc'].append({'target': 'F10-FED', 'field': 'policy.federal_endorsements', 'current_status': 'stated', 'change': 'Longshore and Harbor Workers Compensation Act Coverage Endorsement (WC 00 01 06) from the policy effective date',
                        'effect': f"Rates for {fmt_m(tot)} of payroll increase by the longshore coverage percentage"})
    return {}

@rule('F7-EXCL')
def f7_officer_exclusion(ctx, inputs, params):
    for p, end, *amt in ctx.work.get('officer_after_exclusion', []):
        v = amt[0] if amt else D(0)
        ctx.acc['findings'].append({'instance_id': f"F7-{p['id']}", 'finding_id': 'F7', 'status': 'confirmed', 'direction': 'up', 'state': p['state'], 'class_code': p['class']['audited'], 'exposure_change': float(v),
                             'premium_change': ctx.ev.delta(ctx.aud, [((p['state'], p['class']['audited']), -v)]), 'rule': ctx.rr('Officer exemption and executive officer payroll'), 'cited_facts': [],
                             'checks_before_raising': p['officer'].get('checks', []), 'missing_signals': []})
    return {}

@rule('F6')
def f6_contractor(ctx, inputs, params):
    ev = ctx.ev
    for x, amt in ctx.work['contractors']:
        ctx.acc['findings'].append({'instance_id': f"F6-{x['payee_id']}", 'finding_id': 'F6', 'status': 'confirmed', 'direction': 'up', 'state': x['state'], 'class_code': x['class_code'], 'exposure_change': float(amt),
                             'premium_change': ev.delta(ctx.aud, [((st_, x['class_code']), -v) for st_, v in split(amt, ev.state_shares(x)).items() if ev.covered_state(st_)]), 'rule': ctx.rr('Independent contractors treated as employees'),
                             'cited_facts': [], 'checks_before_raising': x.get('checks', []), 'missing_signals': []})
    return {}

@rule('F10-STATE')
def f10_unlisted_state(ctx, inputs, params):
    work = ctx.work
    held = ctx.vars.get('held_states')
    unlisted = {k: v for k, v in work.get('unlisted', {}).items() if held is None or k[0] in held}   # the states the rule for additions at audit held
    if not unlisted: return {}
    work = dict(work, unlisted=unlisted)
    for (s_, c_), v in sorted(work['unlisted'].items()):
        ctx.acc['findings'].append({'instance_id': f'F10-{s_}-{c_}', 'finding_id': 'F10', 'status': 'indeterminate', 'direction': 'up', 'state': s_, 'class_code': c_, 'exposure_change': float(m(v)), 'rule': ctx.rr('Item 3A and 3C states'),
                         'cited_facts': [], 'checks_before_raising': [{'check': 'state on Item 3A or 3C', 'result': 'failed', 'note': f'{s_} is on neither'}, {'check': 'work in the state beyond incidental travel', 'result': 'passed'}],
                         'missing_signals': [{'field': 'policy.states_3c', 'who_supplies': 'carrier'}]})
    sts = sorted({s_ for s_, _ in work['unlisted']})
    ctx.acc['flags'].append({'flag': 'coverage_gap', 'reason': f"Work in {', '.join(sts)}, which the policy lists on neither Item 3A nor Item 3C", 'finding_instances': [f'F10-{s_}-{c_}' for s_, c_ in sorted(work['unlisted'])]})
    ctx.acc['review_items'].append({'item_id': 'RV-F10', 'text': f"Decide how payroll for work in {', '.join(sts)} is treated, and whether Item 3C needs amending", 'field': 'policy.states_3c', 'finding_instance': f'F10-{sts[0]}', 'who_confirms': 'underwriting'})
    ctx.acc['wwc'].append({'target': 'F10', 'field': 'policy.states_3c', 'current_status': 'stated', 'change': f"Item 3C listing {', '.join(sts)}", 'effect': f"{fmt_m(sum(work['unlisted'].values(), D(0)))} of held payroll is rated in {', '.join(sts)}"})
    return {'states': ', '.join(sts)}

@rule('F11')
def f11_entity(ctx, inputs, params):
    ev, spec = ctx.ev, ctx.spec
    for ent, byc in ctx.held.items():
        e = ev.truth.entities[ent]; tot = sum(byc.values(), D(0))
        if ent in ev.named_from:
            frm = ev.named_from[ent]; gap_claims = [c['claim_id'] for c in ev.truth.claims if c['employer_entity_id'] == ent and dt.date.fromisoformat(c['date_of_loss']) < frm]
            acq = spec.get('acquisition', {}).get(ent)
            ctx.acc['findings'].append({'instance_id': f'F11-{ent}-GAP', 'finding_id': 'F11', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(m(tot)), 'rule': ctx.rr('Named insured and other entities'), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'entity named on the policy', 'result': 'passed', 'note': f"Named from {frm:%m/%d/%Y} by endorsement"}, {'check': 'payroll under the entity before the endorsement date', 'result': 'failed', 'note': f"Payroll from {acq or 'the acquisition date'} to {frm - dt.timedelta(days=1):%m/%d/%Y}"}]
                                                       + ([{'check': 'claims in the gap', 'result': 'failed', 'note': ', '.join(gap_claims)}] if gap_claims else []),
                             'missing_signals': [{'field': 'policy.endorsements', 'who_supplies': 'carrier'}]})
            ctx.acc['flags'].append({'flag': 'coverage_gap', 'reason': f"{e['name']} employed workers from {acq} before it was named on {frm:%m/%d/%Y}" + (f". Claim {', '.join(gap_claims)} falls in the gap" if gap_claims else ''), 'finding_instances': [f'F11-{ent}-GAP']})
            ctx.acc['review_items'].append({'item_id': f'RV-{ent}-GAP', 'text': f"Decide whether the endorsement naming {e['name']} applies from the acquisition date, and how the payroll and claim in the gap are treated", 'field': 'policy.endorsements', 'finding_instance': f'F11-{ent}-GAP', 'who_confirms': 'underwriting'})
            ctx.acc['wwc'].append({'target': f'F11-{ent}-GAP', 'field': 'policy.endorsements', 'current_status': 'stated', 'change': f"Endorsement effective from the acquisition date", 'effect': f"{fmt_m(tot)} of held payroll is rated"})
            continue
        ctx.acc['findings'].append({'instance_id': f'F11-{ent}', 'finding_id': 'F11', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(m(tot)), 'rule': ctx.rr('Named insured and other entities'),
                         'cited_facts': [], 'checks_before_raising': [{'check': 'matched by employer identification number', 'result': 'failed', 'note': f"{e['name']} is not a named insured"}, {'check': 'common ownership', 'result': 'passed'}],
                         'missing_signals': [{'field': 'policy.named_insureds', 'who_supplies': 'carrier'}]})
        ctx.acc['flags'].append({'flag': 'coverage_gap', 'reason': f"{e['name']} employs workers under its own employer number and is not a named insured", 'finding_instances': [f'F11-{ent}']})
        ctx.acc['review_items'].append({'item_id': f'RV-{ent}', 'text': f"Confirm whether {e['name']} should be added as a named insured, and from what date", 'field': 'policy.named_insureds', 'finding_instance': f'F11-{ent}', 'who_confirms': 'underwriting'})
        ctx.acc['wwc'].append({'target': f'F11-{ent}', 'field': 'policy.named_insureds', 'current_status': 'stated', 'change': f"Endorsement naming {e['name']} from the policy effective date", 'effect': f"{fmt_m(tot)} of held payroll is rated"})
    return {}

@rule('F3')
def f3_classification(ctx, inputs, params):
    ev = ctx.ev
    for p, amt, ins_sh, aud_sh, since in ctx.work['reclass']:
        fid = p['class'].get('finding', 'F3'); a_, i_ = split(amt, aud_sh), split(amt, ins_sh)
        codes = set(a_) | set(i_); diff = {c: a_.get(c, D(0)) - i_.get(c, D(0)) for c in codes}
        moved = sum((v for v in diff.values() if v > 0), D(0)); pc = ev.delta(ctx.aud, [((p['state'], c), -v) for c, v in diff.items() if v])
        to = max(diff, key=lambda c: diff[c])
        note = next((x for x in p['class'].get('audited_periods', []) if x.get('rule') and x['code'] == to), {})   # a period may carry its own rule text and checks
        ctx.acc['findings'].append({'instance_id': f"{fid}-{p['id']}" + (f"-{since:%Y%m%d}" if since else ''), 'finding_id': fid, 'status': 'confirmed', 'direction': 'up' if pc > 0 else 'down', 'state': p['state'], 'class_code': to,
                         'exposure_change': float(moved), 'premium_change': pc, 'rule': ctx.rr(note.get('rule') or p['class'].get('rule', 'Classification')), 'cited_facts': [],
                         'checks_before_raising': note.get('checks') or p['class'].get('checks', []), 'missing_signals': p['class'].get('missing_signals', [])})
    for p, amt, ins_sh, aud_sh, corr in ctx.work.get('deferred', []):
        # The class is wrong, but the correction applies to the renewal policy. The finding stays, with no effect on this term's premium.
        fid = p['class'].get('finding', 'F3'); a_, i_ = split(amt, aud_sh), split(amt, ins_sh); diff = {c: a_.get(c, D(0)) - i_.get(c, D(0)) for c in set(a_) | set(i_)}
        ctx.acc['findings'].append({'instance_id': f"{fid}-{p['id']}", 'finding_id': fid, 'status': 'confirmed', 'direction': 'up', 'state': p['state'], 'class_code': max(diff, key=lambda c: diff[c]),
                         'exposure_change': 0.0, 'premium_change': ev.delta(ctx.aud, []), 'rule': ctx.rr(p['class'].get('rule', 'Classification')), 'cited_facts': [],
                         'checks_before_raising': p['class'].get('checks', []), 'missing_signals': p['class'].get('missing_signals', [])})
    return {}

@rule('F5')
def f5_uninsured(ctx, inputs, params):
    ev = ctx.ev
    if ev.line == 'WC':
        for s_, charged, share in ctx.work['uninsured']:
            params.touch('subcontractor_minimums', state='ALL', subcontract_type=s_['subcontract_type'])
            ctx.acc['findings'].append({'instance_id': f"F5-{s_['id']}", 'finding_id': 'F5', 'status': 'confirmed', 'direction': 'up', 'state': s_['state'], 'class_code': s_['class_code'], 'exposure_change': float(charged),
                             'premium_change': ev.delta(ctx.aud, [((s_['state'], s_['class_code']), -charged)]), 'rule': ctx.rr('2-H Uninsured subcontractors'), 'cited_facts': [],
                             'checks_before_raising': s_.get('checks', []), 'missing_signals': [{'field': f"subcontractors[{s_['id']}].coverage", 'who_supplies': 'insured'}]})
            ctx.acc['wwc'].append({'target': f"F5-{s_['id']}", 'field': f"subcontractors[{s_['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate naming {s_['name']} with workers compensation in force for the work dates", 'effect': f"F5-{s_['id']} excluded"})
        for v, amt in ctx.work.get('vehicles', []):
            ctx.acc['findings'].append({'instance_id': f"F5-{v['id']}", 'finding_id': 'F5', 'status': 'confirmed', 'direction': 'up', 'state': v['state'], 'class_code': v['class_code'], 'exposure_change': float(amt),
                             'premium_change': ev.delta(ctx.aud, [((v['state'], v['class_code']), -amt)]), 'rule': ctx.rr('2-H-3 Vehicles under contract'), 'cited_facts': [],
                             'checks_before_raising': v.get('checks', []), 'missing_signals': [{'field': f"vehicles_under_contract[{v['id']}].coverage", 'who_supplies': 'insured'}]})
            ctx.acc['wwc'].append({'target': f"F5-{v['id']}", 'field': f"vehicles_under_contract[{v['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate naming {v['name']} with workers compensation in force for the contract period, or its payroll records", 'effect': f"F5-{v['id']} excluded"})
    else:
        for s_, amt, _ in ctx.work['uninsured']:
            key = (s_['state'], s_['gl_trade_class'])
            ctx.acc['findings'].append({'instance_id': f"F5-{s_['id']}", 'finding_id': 'F5', 'status': 'confirmed', 'direction': 'up', 'state': s_['state'], 'class_code': s_['gl_trade_class'], 'exposure_change': float(amt),
                             'premium_change': ev.delta(ctx.aud, [(key, -amt)]), 'rule': ctx.rr('Carrier rule: cost of uninsured work rated under the class of the work performed'), 'cited_facts': [],
                             'checks_before_raising': s_.get('checks', []), 'missing_signals': [{'field': f"subcontractors[{s_['id']}].coverage", 'who_supplies': 'insured'}]})
            ctx.acc['wwc'].append({'target': f"F5-{s_['id']}", 'field': f"subcontractors[{s_['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate naming {s_['legal_name']} with general liability in force for the work dates",
                            'effect': f"Cost moves to class {s_['total_cost_class']} at the total cost rate"})
    return {}

@rule('F2-REG')
def f2_register(ctx, inputs, params):
    work = ctx.work
    if not work.get('off_register'): return {}
    tot = sum((a for _, a in work['off_register']), D(0)); ctx.vars.setdefault('f2', []).append('F2-941')
    ctx.acc['findings'].append({'instance_id': 'F2-941', 'finding_id': 'F2', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(tot), 'rule': ctx.rr('Reconciliation of payroll sources'), 'cited_facts': [],
                         'checks_before_raising': [{'check': 'Form 941 against the payroll register by quarter', 'result': 'failed', 'note': 'Line 5c exceeds the register in every quarter'}, {'check': 'timing, tips and exempt pay explain the difference', 'result': 'failed'}],
                         'missing_signals': [{'field': 'sources.payroll', 'who_supplies': 'insured'}]})
    return {'amount': tot}

@rule('F2-CASH')
def f2_cash(ctx, inputs, params):
    ev = ctx.ev
    cash = [c for c in ctx.spec.get('cash_payments', []) if ev.truth.period_start <= dt.date.fromisoformat(c['date']) <= ev.truth.period_end]
    if not cash: return {}
    tot = m(sum((D(str(c['amount'])) for c in cash), D(0))); ctx.vars.setdefault('f2', []).append('F2-CASH')
    ctx.acc['findings'].append({'instance_id': 'F2-CASH', 'finding_id': 'F2', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(tot), 'rule': ctx.rr('Reconciliation of payroll sources'), 'cited_facts': [],
                         'checks_before_raising': [{'check': 'cash payments in the ledger matched to payroll', 'result': 'failed', 'note': f'{len(cash)} payments to cash with crew or labor memos'}, {'check': 'payments explained by supplier invoices', 'result': 'failed'}],
                         'missing_signals': [{'field': 'sources.payroll', 'who_supplies': 'insured'}]})
    return {'amount': tot, 'payments': len(cash)}

@rule('F2-REFERRAL')
def f2_referral(ctx, inputs, params):
    f2 = ctx.vars.get('f2', []); ex = ctx.vars['ex']
    if f2 and ex.get('fraud_flag'):
        ctx.acc['flags'].append({'flag': 'refer_fraud', 'reason': ex['fraud_flag'], 'finding_instances': f2})
        ctx.acc['review_items'].append({'item_id': 'RV-F2', 'text': 'Refer to special investigations. Request the full payroll register and an explanation of the cash payments', 'field': 'sources.payroll', 'finding_instance': f2[0], 'who_confirms': 'special_investigations'})
    return {}

@rule('F-DECLARED')
def f_declared(ctx, inputs, params):
    for x in ctx.vars['ex'].get('extra_findings', []): ctx.acc['findings'].append(x)
    return {}

@rule('F2-MONTH')
def f2_monthly(ctx, inputs, params):
    ev = ctx.ev; mr = ctx.spec.get('monthly_reports')
    if not mr: return {}
    floor = params.value('rule_parameters', rule_id='monthly_report_difference_floor'); pct = params.value('rule_parameters', rule_id='monthly_report_difference_percent')
    for r_ in mr:
        actual = ev.month_payroll(r_['month']); reported = sum((D(str(v)) for v in r_['payroll'].values()), D(0)); diff = actual - reported
        if abs(diff) > max(floor, actual * pct / 100):
            ctx.acc['findings'].append({'instance_id': f"F2-{r_['month']}", 'finding_id': 'F2', 'status': 'confirmed', 'direction': 'up' if diff > 0 else 'down', 'exposure_change': float(m(diff)), 'rule': ctx.rr('Reconciliation of monthly reports to payroll'), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'monthly report against payroll register by check date', 'result': 'failed', 'note': f"Reported {reported:,.2f}, register {actual:,.2f}"}, {'check': 'timing between months', 'result': 'passed', 'note': 'Adjacent months agree'}], 'missing_signals': []})
    return {'floor': floor, 'percent': pct}

# ---------------- premium steps. exp is the exposure being priced. Steps are written only on the primary run.
def _step(ctx, step, **kw):
    if ctx.vars.get('steps_on'): ctx.acc['steps'].append({'order': len(ctx.acc['steps']) + 1, 'step': step, **kw})

def _ref(ctx, text):
    st = ctx.spec['policy']['primary_state']
    return {'source': f"Reference pack {ctx.ev.pack.meta['version']}", 'rule': text, 'state': st, 'edition_effective_date': str(ctx.ev.edition(st))}

@rule('PS-MANUAL')
def ps_manual(ctx, inputs, params):
    ev, exp = ctx.ev, inputs['exp']; st = ctx.spec['policy']['primary_state']
    for (s, c) in exp: params.touch('loss_costs', state=s, class_code=c)
    params.touch('carrier_rating_values', carrier=ev.carrier, state=st, item='rate_rounding_places')
    man = m(sum((v / 100 * ev.rate(s, c) for (s, c), v in exp.items()), D(0)))
    ctx.vars['man'] = man; pay = sum(exp.values(), D(0))
    _step(ctx, 'manual_premium', state=st, input=float(pay), output=float(man), rule=_ref(ctx, 'Manual premium'))
    return {'manual': man, 'payroll': pay}

@rule('PS-EXPERIENCE-MOD')
def ps_mod(ctx, inputs, params):
    ev = ctx.ev; man = ctx.vars['man']; st = ctx.spec['policy']['primary_state']
    ctx.vars['std'] = m(man * ev.mod)
    _step(ctx, 'experience_mod', state=st, input=float(man), factor=float(ev.mod), output=float(ctx.vars['std']), rule=_ref(ctx, 'Experience modification'))
    return {'factor': ev.mod}

@rule('PS-STANDARD')
def ps_standard(ctx, inputs, params):
    _step(ctx, 'standard_premium', state=ctx.spec['policy']['primary_state'], output=float(ctx.vars['std']))
    return {'standard': ctx.vars['std']}

@rule('PS-DISCOUNT')
def ps_discount(ctx, inputs, params):
    ev = ctx.ev; std = ctx.vars['std']; st = ctx.spec['policy']['primary_state']; disc, lo = D(0), D(0)
    for r in sorted(params.lookup('premium_discount', carrier=ev.carrier, state=st, table_type='type_a'), key=lambda r: r['band_from']):
        top = std if r['band_to'] is None else min(std, r['band_to'])
        if top > lo: disc += (top - lo) * r['discount'] / 100   # stored as a percentage
        if r['band_to'] is None or std <= r['band_to']: break
        lo = r['band_to']
    # Premium discount does not apply to a policy rated under a retrospective rating plan.
    if ctx.spec['policy']['rating_plan'] == 'retrospective': disc = D(0)
    else: _step(ctx, 'premium_discount', state=st, input=float(std), output=float(std - m(disc)), rule=_ref(ctx, 'Premium discount, Type A'))
    ctx.vars['disc'] = m(disc)
    return {'discount': ctx.vars['disc']}

@rule('PS-EXPENSE-CONSTANT')
def ps_expense(ctx, inputs, params):
    ev = ctx.ev; st = ctx.spec['policy']['primary_state']; ec = params.value('carrier_rating_values', carrier=ev.carrier, state=st, item='expense_constant')
    states = ctx.spec['policy']['states_3a']
    if len(states) > 1:
        # A policy with several states carries one constant, the highest of the states it lists at inception (EXPENSE-CONSTANT-POLICY). The state with the most standard premium decides a tie.
        exp = inputs['exp']; manual = {s: sum((v / 100 * ev.rate(s, c) for (s2, c), v in exp.items() if s2 == s), D(0)) for s in states}; total = sum(manual.values(), D(0)) or D(1)
        got = ev.engine.run('EXPENSE-CONSTANT-POLICY', ctx, policy={'states': [{'state': s, 'standard_premium': m(ctx.vars['std'] * manual[s] / total)} for s in states]})
        if got and got.get('expense_constant') is not None: ec, st = D(str(got['expense_constant'])), got['state']
    ctx.vars['ec'] = ec; base = ctx.vars['std'] - ctx.vars['disc']
    _step(ctx, 'expense_constant', state=st, input=float(base), output=float(base + ec), rule=_ref(ctx, 'Expense constant'))
    return {'constant': ec}

@rule('PS-TERRORISM')
def ps_terrorism(ctx, inputs, params):
    exp = inputs['exp']; st = ctx.spec['policy']['primary_state']; tc = D(0)
    # Terrorism and catastrophe charges are state values. Each state's payroll takes its own state's charge.
    for state in sorted({s_ for s_, _ in exp}):
        if params.one('jurisdictions', state=state)['market'] != 'ncci': continue
        sp = sum((v for (s_, _), v in exp.items() if s_ == state), D(0))
        tc += m(sp / 100 * params.value('state_misc_values', state=state, item='terrorism_advisory_loss_cost')) + m(sp / 100 * params.value('state_misc_values', state=state, item='catastrophe_advisory_loss_cost'))
    ctx.vars['tc'] = tc; base = ctx.vars['std'] - ctx.vars['disc'] + ctx.vars['ec']
    _step(ctx, 'terrorism', state=st, input=float(base), output=float(base + tc), rule=_ref(ctx, 'Terrorism and catastrophe charges'))
    return {'charges': tc}

@rule('PS-MINIMUM')
def ps_minimum(ctx, inputs, params):
    ev, exp = ctx.ev, inputs['exp']; st = ctx.spec['policy']['primary_state']; v = ctx.vars
    cv = lambda i: params.value('carrier_rating_values', carrier=ev.carrier, state=st, item=i)
    classes = list(exp) or list(ev.estimates)      # a policy with no audited exposure takes the minimum of the classes it was written for
    minp = min(max(ev.rate(s, c) for (s, c) in classes) * cv('minimum_premium_multiplier') + v['ec'], cv('minimum_premium_maximum'))
    v['fin'] = m(max(minp, v['std'] - v['disc'] + v['ec'] + v['tc']))
    _step(ctx, 'minimum_premium', state=st, input=float(v['std'] - v['disc'] + v['ec'] + v['tc']), output=float(v['fin']), rule=_ref(ctx, 'Minimum premium'))
    return {'minimum': m(minp), 'final': v['fin']}

@rule('PS-GL-CLASS')
def ps_gl_class(ctx, inputs, params):
    ev, exp = ctx.ev, inputs['exp']
    for (s, c) in exp: params.touch('gl_loss_costs', state=s, class_code=c)
    prem = m(sum((v / 1000 * ev.rate(s, c) for (s, c), v in exp.items()), D(0))); ctx.vars['std'] = prem; ctx.vars['gl_sublines'] = ev.gl_sublines(exp)
    for (s, c), v in sorted(exp.items()):
        _step(ctx, 'gl_class_premium', state=s, class_code=c, input=float(v), factor=float(ev.rate(s, c)), output=float(m(v / 1000 * ev.rate(s, c))), rule=_ref(ctx, 'General liability class premium'))
    return {'premium': prem}

@rule('PS-GL-MINIMUM')
def ps_gl_minimum(ctx, inputs, params):
    ev = ctx.ev; st = ctx.spec['policy']['primary_state']; prem = ctx.vars['std']
    # A subline below the carrier minimum is brought up to it (GL-PAYROLL-DEFINITION). The sum of the sublines is then tested against the minimum of the policy.
    got = ev.engine.run('GL-PAYROLL-DEFINITION', ctx, payroll=[], sublines=ctx.vars.get('gl_sublines') or None)
    if got and got.get('minimum_added'): prem += D(str(got['minimum_added'])); ctx.vars['std'] = prem
    minp = params.value('carrier_rating_values', carrier=ev.carrier, state=st, item='gl_minimum_premium'); ctx.vars['fin'] = max(prem, minp)
    _step(ctx, 'minimum_premium', state=st, input=float(prem), output=float(ctx.vars['fin']), rule=dict(_ref(ctx, 'General liability class premium'), rule='Carrier general liability minimum premium'))
    return {'minimum': minp, 'final': ctx.vars['fin']}

@rule('PS-STOP-GAP')
def ps_stop_gap(ctx, inputs, params):
    ev, work = ctx.ev, ctx.work; v = ctx.vars
    for state in list((work.get('stop_gap') or {})) + list(ctx.spec['policy'].get('stop_gap_estimates', {})): params.touch('carrier_rating_values', carrier=ev.carrier, state=state, item='stop_gap_rate')
    added = ev.stop_gap(work.get('stop_gap'), ctx.acc['steps'])
    v['fin'] += added
    v['dep'] += ev.stop_gap({k: D(str(val)) for k, val in ctx.spec['policy'].get('stop_gap_estimates', {}).items()})
    return {'charge': added}

@rule('PS-GL-HOLD')
def ps_gl_hold(ctx, inputs, params):
    """Records the audit depends on are missing. No premium changes until they arrive, so the premium stays at the deposit."""
    ev, v = ctx.ev, ctx.vars; v['fin'] = v['dep']
    ctx.acc['steps'][:] = [{'order': 1, 'step': 'gl_class_premium', 'state': ctx.spec['policy']['primary_state'], 'input': float(sum(ev.estimates.values(), D(0))), 'output': float(v['dep']), 'rule': ctx.rr('Deposit premium held until records arrive')}]
    return {'held': v['dep']}

@rule('PS-NONCOMPLIANCE')
def ps_noncompliance(ctx, inputs, params):
    ev = ctx.ev; st = ctx.spec['policy']['primary_state']
    nc = (params.lookup('noncompliance', state=st) or params.lookup('noncompliance', state='ALL'))[0]   # the state's own row, else the NCCI countrywide row
    if nc['method'] != 'multiple_of_premium': raise R.RuleError(f"the noncompliance charge in {st} is {nc['method']}, which the answer key does not price yet")
    # the base is the estimated annual premium: the premium at estimated exposure, before any audit
    est_prem = ev.premium(ev.estimates)[1]; v = ctx.vars
    ctx.aud.clear(); ctx.aud.update(ev.estimates)   # audited exposure stays at the estimate
    v['fin'] = m(est_prem * nc['factor']); v['std'] = ev.premium(ev.estimates)[0]
    ctx.acc['steps'][:] = [{'order': 1, 'step': 'assessment', 'state': st, 'input': float(est_prem), 'factor': float(nc['factor']), 'output': float(v['fin']),
                            'rule': dict(ctx.rr('Audit noncompliance charge, statistical code 9757'))}]
    return {'multiple': nc['factor'], 'charge': v['fin']}

@rule('PS-RECONCILIATION')
def ps_reconciliation(ctx, inputs, params):
    ev, v = ctx.ev, ctx.vars; findings = ctx.acc['findings']
    for f_ in findings:
        if isinstance(f_.get('premium_change'), PremiumChange): f_['_changes'] = f_['premium_change'].changes
    recon = ev.reconcile(ctx.aud, findings, v['fin'], lambda e: ev.premium(e)[1])
    if v['noncompliant'] and recon['steps']: recon['steps'][-1].update(ref='noncompliance_charge', description='Audit noncompliance charge on the estimated annual premium')
    for f_ in findings: f_.pop('_changes', None)
    v['recon'] = recon
    return {'steps': len(recon['steps']), 'residual': recon['residual']}

# ---------------- outcome
@rule('OUT-DATE-HOLDS')
def out_date_holds(ctx, inputs, params):
    """A finding that rests on a fact the date check found in conflict is held for an auditor."""
    held = set(ctx.vars.get('held_findings', [])); n = 0
    for f in ctx.acc['findings']:
        if f['instance_id'] in held and f['status'] != 'indeterminate': f['status'] = 'indeterminate'; n += 1
    return {'held': n}

@rule('OUT-DECISION')
def out_decision(ctx, inputs, params):
    ev, spec, v = ctx.ev, ctx.spec, ctx.vars
    t = spec.get('tolerance', {}).get('absolute'); default = params.value('rule_parameters', rule_id='default_tolerance'); tol = D(t) if t is not None else default
    date_review = bool(v.get('date_review') or v.get('class_review') or any(i['item_id'].startswith(('RV-CANCELLATION-METHOD-', 'RV-FARM-OPERATIONS-', 'RV-DEDUCTIBLE-POLICY-')) for i in ctx.acc['review_items']))   # an undated or conflicting fact goes to an auditor, a worker whose class no rule could set, a cancellation whose return premium cannot be priced, and farm workers the filing prices, and a deductible the table does not hold
    if ev.line == 'WC': review = any(f['status'] == 'indeterminate' for f in ctx.acc['findings']) or bool(ctx.acc['flags']) or date_review; due = v['fin'] - v['dep'] - v.get('interim', ev.monthly_interim())
    else: review = date_review; due = v['fin'] - v['dep']
    row, code = R.decision_table(os.path.join(R.RULES_DIR, params.ver['decision_table']), {'review_needed': review, 'due': due, 'tolerance': tol}, ev.as_of)
    v['code'] = code
    return {'code': code, 'row': row, 'due': due, 'tolerance': tol}

@rule('OUT-INCOMPLETE')
def out_incomplete(ctx, inputs, params):
    ev, spec, v = ctx.ev, ctx.spec, ctx.vars; ex = v['ex']
    v['requests'] = [{'record_type': d.get('record_type', 'other'), 'reason': d['description'], 'settles': [d['issue_id']]} for d in ev.case.register if d['resolution'] == 'requested_record'] + ctx.acc['requests']
    st = spec['policy']['primary_state']
    if ev.line == 'WC':
        if v['requests'] and v['code'].startswith('complete') and ex.get('requests_block_completion'): v['code'] = 'incomplete_records_requested'; ctx.acc['findings'][:] = []
    elif ex.get('requests_block_completion') and v['requests']:
        # Records the audit depends on are missing. No finding is raised and no premium changes until they arrive.
        v['code'] = 'incomplete_records_requested'; ctx.acc['findings'][:] = []
        ctx.acc['wwc'][:] = [{'target': 'outcome', 'field': d['fields'][0] if d['fields'] else 'records.received', 'current_status': 'not_returned', 'change': d['description'], 'effect': 'The audit can complete'} for d in ev.case.register if d['resolution'] == 'requested_record']
    return {'requests': len(v['requests'])}

@rule('OUT-NONCOMPLIANT')
def out_noncompliant(ctx, inputs, params):
    ev, spec, v = ctx.ev, ctx.spec, ctx.vars
    if not v['noncompliant']: return {}
    # No records after the required attempts. With the Audit Noncompliance Charge Endorsement attached, the charge is the state's multiple of the
    # estimated annual premium. Audited exposure stays at the estimate and no finding is raised.
    v['code'] = 'non_compliant'; ctx.acc['findings'][:] = []; ctx.acc['flags'][:] = []; ctx.acc['review_items'][:] = []
    canc = spec['policy'].get('cancellation')
    if canc:
        # Return premium at cancellation, pro rata on days unearned, already credited to the account.
        eff, exp_, cd = (dt.date.fromisoformat(x) for x in (spec['policy']['effective'], spec['policy']['expiration'], canc['date']))
        v['interim'] = -m(v['dep'] * D((exp_ - cd).days) / D((exp_ - eff).days))
    v['requests'] = [{'record_type': t, 'reason': 'Requested twice with no response', 'settles': []} for t in spec['audit']['records_requested']]
    ctx.acc['wwc'][:] = [{'target': 'outcome', 'field': 'records.received', 'current_status': 'not_returned', 'change': 'The insured supplies the requested records', 'effect': 'An audit replaces the noncompliance charge'}]
    return {'code': 'non_compliant'}

@rule('OUT-CHECK-RESULTS')
def out_check_results(ctx, inputs, params):
    """A check shows raised_findings when any of its findings is raised. The mapping from finding to check is in the records of the checks."""
    cat = ctx.ev.engine.cat; raised_by = {}
    for rid, rec in cat.records.items():
        if rec['kind'] == 'check':
            for ver in rec['versions']:
                for o in ver['outputs']:
                    if o['kind'] == 'finding': raised_by[o['id']] = rid[4:].lower().replace('-', '_')
    raised = {raised_by[f['finding_id']] for f in ctx.acc['findings']}; out = []
    for c, fl in ctx.acc['checks']:
        r = 'raised_findings' if c in raised else 'passed'
        if c == 'completeness' and ctx.vars['requests']: r = 'indeterminate'
        out.append((c, r, fl))
    ctx.vars['checks'] = out
    return {'raised': len(raised)}

# rule modules of release 2 work package 5. Importing a module registers its rules with @rule
import rules_payroll  # noqa: E402,F401
import rules_class  # noqa: E402,F401
import rules_charges  # noqa: E402,F401
import rules_process  # noqa: E402,F401
import rules_gl  # noqa: E402,F401
