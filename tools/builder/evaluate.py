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
import datetime as dt
from decimal import Decimal as D, ROUND_HALF_UP
m = lambda x: D(str(x)).quantize(D('0.01'), rounding=ROUND_HALF_UP)
# Exposure differences below one dollar come from dividing salaries across pay dates and raise no finding.
ROUNDING_FLOOR = D('1.00')

# The check that raises each finding. A check shows raised_findings when any of its findings is raised.
CHECK_OF_FINDING = {'F11': 'scope', 'F2': 'reconciliation', 'F5': 'workers', 'F6': 'workers', 'F7': 'workers', 'F9': 'workers',
                    'F8': 'exposure_measures', 'F12': 'exposure_measures', 'F10': 'location', 'F3': 'classification', 'F4': 'classification', 'F1': 'premium'}

def check_results(checks, findings, requests):
    raised = {CHECK_OF_FINDING[f['finding_id']] for f in findings}
    out = []
    for c, _, fl in checks:
        r = 'raised_findings' if c in raised else 'passed'
        if c == 'completeness' and requests: r = 'indeterminate'
        out.append((c, r, fl))
    return out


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
    def __init__(self, case):
        self.case, self.spec, self.truth, self.pack = case, case.spec, case.truth, case.pack
        pol = self.spec['policy']; self.as_of = self.truth.period_start; self.carrier = self.spec['carrier']
        self.named = {n if isinstance(n, str) else n['id'] for n in pol['named_insureds']}
        self.named_from = {n['id']: dt.date.fromisoformat(n['from']) for n in pol['named_insureds'] if isinstance(n, dict) and n.get('from')}
        self.estimates = {(e['state'], e['class_code']): D(e['amount']) for e in pol['estimates']}
        self.mod = D(pol.get('experience_mod', '1.00'))

    # ---------------- exposure
    def exposure(self):
        """Returns audited exposure by (state, class), held exposure by entity, and the working figures behind each finding."""
        aud, held, work = {}, {}, {'ot_premium': D(0), 'officer_cap': [], 'reclass_periods': []}
        for p in self.truth.people:
            all_rows = self.truth.rows_for(person=p['id'], policy_only=True)
            if not all_rows: continue
            if p.get('on_register') is False and p['entity'] in self.named:
                # Paid through payroll and reported on the 941s, but left off the payroll register given to the auditor.
                work.setdefault('off_register', []).append((p, m(sum((r['gross'] for r in all_rows), D(0))))); continue
            segs = self.segments(p, all_rows)
            for rows, code, rated in segs:
                self.add_segment(p, rows, code, rated, len(segs) == 1, aud, held, work)
        work['uninsured'] = []
        for s in self.truth.subcontractors:
            share = self.pack.one('subcontractor_minimums', self.as_of, state='ALL', subcontract_type=s['subcontract_type'])['minimum_share'] / 100   # stored as a percentage
            charged = D(0)
            for pmt in s['payments']:
                if pmt.get('covered', s.get('insured', True)): continue
                if self.truth.period_start <= dt.date.fromisoformat(pmt['date']) <= self.truth.period_end: charged += m(D(str(pmt['amount'])) * share)
            if charged:
                key = (s['state'], s['class_code']); aud[key] = aud.get(key, D(0)) + charged; work['uninsured'].append((s, charged, share))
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
                           if p['entity'] in self.named and not p['class'].get('audited_periods') and p.get('on_register') is not False and shares(p['class']['insured']) != shares(p['class']['audited']) and not (p.get('officer') or {}).get('election') == 'excluded']
        work['reclass'] += work['reclass_periods']
        return {k: m(v) for k, v in aud.items()}, held, work

    FEDERAL_MINIMUM_WAGE = D('7.25')

    def tips_included(self, p, rows, work):
        """Tips counted as payroll. Where the state includes tips up to the federal minimum wage, the amount counted is the
        tip credit: hours times the gap between the federal minimum wage and the cash wage, limited to the tips reported."""
        rule = self.pack.one('payroll_rules', self.as_of, state=p['state'], rule_id='tips_included')['value']
        tips = sum((r['tips'] for r in rows), D(0))
        if rule != 'up to federal minimum wage' or not tips or p['kind'] != 'hourly': return D(0)
        hours = sum((r['reg_hours'] + r['ot_hours'] for r in rows), D(0))
        credit = m(min(tips, hours * max(D(0), self.FEDERAL_MINIMUM_WAGE - D(str(p['rate'])))))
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
        otp = m(ot / 3) if (rule == 'true' and p.get('overtime_shown_separately', True)) else D(0)
        tip = self.tips_included(p, rows, work); amt = gross - otp + tip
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
                share = wk / D('52.142857'); lo = m(lim['annual_minimum'] * share) if lim.get('annual_minimum') is not None else D(0); hi = m(lim['annual_maximum'] * share) if lim.get('annual_maximum') is not None else amt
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
        rows = self.truth.rows_for(person=p['id'], policy_only=True); gross = sum((r['gross'] for r in rows), D(0)); ot = sum((r['ot_pay'] for r in rows), D(0))
        rule = self.pack.one('payroll_rules', self.as_of, state=p['state'], rule_id='overtime_premium_excluded')['value']
        return m(gross - (m(ot / 3) if (rule == 'true' and p.get('overtime_shown_separately', True)) else D(0)))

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
        return m(self.premium(self.estimates)[1] * D(str(self.spec['policy'].get('deposit_share', 1))))

    def stop_gap(self, sg, steps=None):
        """Employers liability stop gap premium for payroll in a state where only the state fund writes workers' compensation."""
        tot = D(0)
        for state, pay in sorted((sg or {}).items()):
            rate = self.pack.carrier_value(self.carrier, state, 'stop_gap_rate', self.as_of); amt = m(pay / 100 * rate); tot += amt
            if steps is not None:
                steps.append({'order': len(steps) + 1, 'step': 'stop_gap', 'state': state, 'input': float(pay), 'factor': float(rate), 'output': float(amt),
                              'rule': {'source': f"Reference pack {self.pack.meta['version']}", 'rule': 'Stop gap employers liability, Employers Liability Coverage Endorsement WC 00 03 03', 'state': state, 'edition_effective_date': str(self.as_of)}})
        return tot

    def premium(self, exp, steps=None):
        man = m(sum((v / 100 * self.rate(s, c) for (s, c), v in exp.items()), D(0)))
        std = m(man * self.mod); st = self.spec['policy']['primary_state']
        disc, lo = D(0), D(0)
        for r in sorted(self.pack.lookup('premium_discount', self.as_of, carrier=self.carrier, state=st, table_type='type_a'), key=lambda r: r['band_from']):
            top = std if r['band_to'] is None else min(std, r['band_to'])
            if top > lo: disc += (top - lo) * r['discount'] / 100   # stored as a percentage
            if r['band_to'] is None or std <= r['band_to']: break
            lo = r['band_to']
        # Premium discount does not apply to a policy rated under a retrospective rating plan.
        if self.spec['policy']['rating_plan'] == 'retrospective': disc = D(0)
        disc = m(disc); cv = lambda i: self.pack.carrier_value(self.carrier, st, i, self.as_of)
        ec = cv('expense_constant'); pay = sum(exp.values(), D(0))
        # Terrorism and catastrophe charges are state values. Each state's payroll takes its own state's charge.
        tc = D(0)
        for state in sorted({s_ for s_, _ in exp}):
            if self.pack.one('jurisdictions', self.as_of, state=state)['market'] != 'ncci': continue
            sp = sum((v for (s_, _), v in exp.items() if s_ == state), D(0))
            tc += m(sp / 100 * self.pack.state_value(state, 'terrorism_advisory_loss_cost', self.as_of)) + m(sp / 100 * self.pack.state_value(state, 'catastrophe_advisory_loss_cost', self.as_of))
        minp = min(max(self.rate(s, c) for (s, c) in exp) * cv('minimum_premium_multiplier') + ec, cv('minimum_premium_maximum'))
        fin = m(max(minp, std - disc + ec + tc))
        if steps is not None:
            ref = lambda t: {'source': f"Reference pack {self.pack.meta['version']}", 'rule': t, 'state': st, 'edition_effective_date': str(self.edition(st))}
            steps += [{'order': 1, 'step': 'manual_premium', 'state': st, 'input': float(pay), 'output': float(man), 'rule': ref('Manual premium')},
                      {'order': 2, 'step': 'experience_mod', 'state': st, 'input': float(man), 'factor': float(self.mod), 'output': float(std), 'rule': ref('Experience modification')},
                      {'order': 3, 'step': 'standard_premium', 'state': st, 'output': float(std)},
                      {'order': 4, 'step': 'premium_discount', 'state': st, 'input': float(std), 'output': float(std - disc), 'rule': ref('Premium discount, Type A')},
                      {'order': 5, 'step': 'expense_constant', 'state': st, 'input': float(std - disc), 'output': float(std - disc + ec), 'rule': ref('Expense constant')},
                      {'order': 6, 'step': 'terrorism', 'state': st, 'input': float(std - disc + ec), 'output': float(std - disc + ec + tc), 'rule': ref('Terrorism and catastrophe charges')},
                      {'order': 7, 'step': 'minimum_premium', 'state': st, 'input': float(std - disc + ec + tc), 'output': float(fin), 'rule': ref('Minimum premium')}]
            if self.spec['policy']['rating_plan'] == 'retrospective':
                steps[:] = [x for x in steps if x['step'] != 'premium_discount']
                for k, x in enumerate(steps): x['order'] = k + 1
        return std, fin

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
            tot += sum((r['gross'] - (m(r['ot_pay'] / 3) if rule == 'true' else D(0)) for r in rows), D(0))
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
        return out

    def edition(self, st):
        r = [x for x in self.pack.lookup('loss_costs', self.as_of, state=st)]
        return r[0]['effective_from'] if r else self.as_of

    # ---------------- findings, outcome and result
    def result(self):
        aud, held, work = self.exposure(); spec = self.spec; ex = spec['expected']
        steps = []; std, fin = self.premium(aud, steps); dep = self.deposit()
        if work.get('stop_gap') or self.spec['policy'].get('stop_gap_estimates'):
            fin += self.stop_gap(work.get('stop_gap'), steps)
            dep += self.stop_gap({k: D(str(v)) for k, v in self.spec['policy'].get('stop_gap_estimates', {}).items()})
        rr = lambda t: {'source': f"Reference pack {self.pack.meta['version']}", 'rule': t, 'state': spec['policy']['primary_state'], 'edition_effective_date': str(self.edition(spec['policy']['primary_state']))}
        findings, flags, review_items, wwc = [], [], [], []
        for (st, c), v in sorted(aud.items()):
            est = self.estimates.get((st, c), D(0)); diff = v - est
            if abs(diff) >= ROUNDING_FLOOR: findings.append({'instance_id': f'F1-{st}-{c}', 'finding_id': 'F1', 'status': 'confirmed', 'direction': 'up' if diff > 0 else 'down', 'state': st, 'class_code': c,
                                      'exposure_change': float(diff), 'premium_change': float(m(diff / 100 * self.rate(st, c) * self.mod)), 'rule': rr('Premium basis'), 'cited_facts': [],
                                      'checks_before_raising': [{'check': 'policy period cut by pay date', 'result': 'passed'}], 'missing_signals': []})
        if work.get('tips_included'):
            findings.append({'instance_id': 'F8-TIPS', 'finding_id': 'F8', 'status': 'confirmed', 'direction': 'up', 'exposure_change': float(work['tips_included']),
                             'premium_change': self.delta(aud, [(k, -v) for k, v in work.get('tips_by', {}).items()]), 'rule': rr('Payroll rule, tips up to the federal minimum wage'),
                             'cited_facts': [], 'checks_before_raising': [{'check': 'tipped hours and cash wage by employee', 'result': 'passed'}], 'missing_signals': []})
        if work['ot_premium']:
            findings.append({'instance_id': 'F8-OT', 'finding_id': 'F8', 'status': 'confirmed', 'direction': 'down', 'exposure_change': float(-work['ot_premium']),
                             'premium_change': self.delta(aud, [(k, v) for k, v in work.get('ot_by', {}).items()]), 'rule': rr('Payroll rule, overtime premium'),
                             'cited_facts': [], 'checks_before_raising': [{'check': 'overtime shown separately by employee', 'result': 'passed'}], 'missing_signals': []})
        for p, amt, capped, lim, wk in work['officer_cap']:
            findings.append({'instance_id': f"F7-{p['id']}", 'finding_id': 'F7', 'status': 'confirmed', 'direction': 'down' if capped < amt else 'up', 'state': p['state'], 'class_code': p['class']['audited'],
                             'exposure_change': float(capped - amt), 'premium_change': self.delta(aud, [((p['state'], p['class']['audited']), amt - capped)]), 'rule': rr('Executive officer payroll limits'),
                             'cited_facts': [], 'checks_before_raising': [{'check': f"weeks worked in period: {wk:.2f}", 'result': 'passed'}, {'check': 'officer election on file', 'result': 'passed'}], 'missing_signals': []})
        for l, unc in work['leased']:
            findings.append({'instance_id': f"F9-{l['id']}", 'finding_id': 'F9', 'status': 'indeterminate', 'direction': 'up', 'state': l['state'], 'class_code': l['class_code'], 'exposure_change': float(unc),
                             'rule': rr('Leased and temporary workers'), 'cited_facts': [], 'checks_before_raising': l.get('checks', []),
                             'missing_signals': [{'field': f"leased_labor[{l['id']}].coverage", 'who_supplies': 'insured'}]})
            review_items.append({'item_id': f"RV-F9-{l['id']}", 'text': f"Confirm whether {l['firm']} covered its workers at the insured's premises" + (f" after {l['covered_through']}" if l.get('covered_through') else '') + ", or charge the labor portion of its invoices", 'field': f"leased_labor[{l['id']}].coverage", 'finding_instance': f"F9-{l['id']}", 'who_confirms': 'auditor'})
            wwc.append({'target': f"F9-{l['id']}", 'field': f"leased_labor[{l['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate from {l['firm']} for the full period with an Alternate Employer Endorsement (WC 00 03 01) naming the insured", 'effect': f"F9-{l['id']} cleared"})
        for p, amt in work.get('federal', []):
            findings.append({'instance_id': f"F10-FED-{p['id']}", 'finding_id': 'F10', 'status': 'indeterminate', 'direction': 'up', 'state': p['state'], 'class_code': p['class']['audited'] if isinstance(p['class']['audited'], str) else None,
                             'exposure_change': float(amt), 'rule': rr('Longshore and Harbor Workers Compensation Act exposure'), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'work on piers or vessels in job records', 'result': 'passed'}, {'check': 'federal endorsement on the policy', 'result': 'failed', 'note': 'None attached'}],
                             'missing_signals': [{'field': 'policy.federal_endorsements', 'who_supplies': 'carrier'}]})
        if work.get('federal'):
            ids = [f"F10-FED-{p['id']}" for p, _ in work['federal']]; tot = sum((a for _, a in work['federal']), D(0))
            flags.append({'flag': 'coverage_gap', 'reason': 'Work on piers and vessels may fall under the federal Longshore and Harbor Workers Compensation Act. The policy has no longshore endorsement', 'finding_instances': ids})
            flags.append({'flag': 'refer_underwriting', 'reason': 'Federal maritime exposure not contemplated at underwriting', 'finding_instances': ids})
            review_items.append({'item_id': 'RV-F10-FED', 'text': 'Decide with underwriting whether to add the longshore endorsement and how to treat the federal exposure for the expired term', 'field': 'policy.federal_endorsements', 'finding_instance': ids[0], 'who_confirms': 'underwriting'})
            wwc.append({'target': 'F10-FED', 'field': 'policy.federal_endorsements', 'current_status': 'stated', 'change': 'Longshore and Harbor Workers Compensation Act Coverage Endorsement (WC 00 01 06) from the policy effective date',
                        'effect': f"Rates for {fmt_m(tot)} of payroll increase by the longshore coverage percentage"})
        for p, end, *amt in work.get('officer_after_exclusion', []):
            v = amt[0] if amt else D(0)
            findings.append({'instance_id': f"F7-{p['id']}", 'finding_id': 'F7', 'status': 'confirmed', 'direction': 'up', 'state': p['state'], 'class_code': p['class']['audited'], 'exposure_change': float(v),
                             'premium_change': self.delta(aud, [((p['state'], p['class']['audited']), -v)]), 'rule': rr('Officer exemption and executive officer payroll'), 'cited_facts': [],
                             'checks_before_raising': p['officer'].get('checks', []), 'missing_signals': []})
        for x, amt in work['contractors']:
            k0 = (x['state'], x['class_code'])
            findings.append({'instance_id': f"F6-{x['payee_id']}", 'finding_id': 'F6', 'status': 'confirmed', 'direction': 'up', 'state': x['state'], 'class_code': x['class_code'], 'exposure_change': float(amt),
                             'premium_change': self.delta(aud, [((st_, x['class_code']), -v) for st_, v in split(amt, self.state_shares(x)).items() if self.covered_state(st_)]), 'rule': rr('Independent contractors treated as employees'),
                             'cited_facts': [], 'checks_before_raising': x.get('checks', []), 'missing_signals': []})
        if work.get('unlisted'):
            for (s_, c_), v in sorted(work['unlisted'].items()):
                findings.append({'instance_id': f'F10-{s_}-{c_}', 'finding_id': 'F10', 'status': 'indeterminate', 'direction': 'up', 'state': s_, 'class_code': c_, 'exposure_change': float(m(v)), 'rule': rr('Item 3A and 3C states'),
                                 'cited_facts': [], 'checks_before_raising': [{'check': 'state on Item 3A or 3C', 'result': 'failed', 'note': f'{s_} is on neither'}, {'check': 'work in the state beyond incidental travel', 'result': 'passed'}],
                                 'missing_signals': [{'field': 'policy.states_3c', 'who_supplies': 'carrier'}]})
            sts = sorted({s_ for s_, _ in work['unlisted']})
            flags.append({'flag': 'coverage_gap', 'reason': f"Work in {', '.join(sts)}, which the policy lists on neither Item 3A nor Item 3C", 'finding_instances': [f'F10-{s_}-{c_}' for s_, c_ in sorted(work['unlisted'])]})
            review_items.append({'item_id': 'RV-F10', 'text': f"Decide how payroll for work in {', '.join(sts)} is treated, and whether Item 3C needs amending", 'field': 'policy.states_3c', 'finding_instance': f'F10-{sts[0]}', 'who_confirms': 'underwriting'})
            wwc.append({'target': 'F10', 'field': 'policy.states_3c', 'current_status': 'stated', 'change': f"Item 3C listing {', '.join(sts)}", 'effect': f"{fmt_m(sum(work['unlisted'].values(), D(0)))} of held payroll is rated in {', '.join(sts)}"})
        for ent, byc in held.items():
            e = self.truth.entities[ent]; tot = sum(byc.values(), D(0))
            if ent in self.named_from:
                frm = self.named_from[ent]; gap_claims = [c['claim_id'] for c in self.truth.claims if c['employer_entity_id'] == ent and dt.date.fromisoformat(c['date_of_loss']) < frm]
                acq = self.spec.get('acquisition', {}).get(ent)
                findings.append({'instance_id': f'F11-{ent}-GAP', 'finding_id': 'F11', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(m(tot)), 'rule': rr('Named insured and other entities'), 'cited_facts': [],
                                 'checks_before_raising': [{'check': 'entity named on the policy', 'result': 'passed', 'note': f"Named from {frm:%m/%d/%Y} by endorsement"}, {'check': 'payroll under the entity before the endorsement date', 'result': 'failed', 'note': f"Payroll from {acq or 'the acquisition date'} to {frm - dt.timedelta(days=1):%m/%d/%Y}"}]
                                                           + ([{'check': 'claims in the gap', 'result': 'failed', 'note': ', '.join(gap_claims)}] if gap_claims else []),
                                 'missing_signals': [{'field': 'policy.endorsements', 'who_supplies': 'carrier'}]})
                flags.append({'flag': 'coverage_gap', 'reason': f"{e['name']} employed workers from {acq} before it was named on {frm:%m/%d/%Y}" + (f". Claim {', '.join(gap_claims)} falls in the gap" if gap_claims else ''), 'finding_instances': [f'F11-{ent}-GAP']})
                review_items.append({'item_id': f'RV-{ent}-GAP', 'text': f"Decide whether the endorsement naming {e['name']} applies from the acquisition date, and how the payroll and claim in the gap are treated", 'field': 'policy.endorsements', 'finding_instance': f'F11-{ent}-GAP', 'who_confirms': 'underwriting'})
                wwc.append({'target': f'F11-{ent}-GAP', 'field': 'policy.endorsements', 'current_status': 'stated', 'change': f"Endorsement effective from the acquisition date", 'effect': f"{fmt_m(tot)} of held payroll is rated"})
                continue
            findings.append({'instance_id': f'F11-{ent}', 'finding_id': 'F11', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(m(tot)), 'rule': rr('Named insured and other entities'),
                             'cited_facts': [], 'checks_before_raising': [{'check': 'matched by employer identification number', 'result': 'failed', 'note': f"{e['name']} is not a named insured"}, {'check': 'common ownership', 'result': 'passed'}],
                             'missing_signals': [{'field': 'policy.named_insureds', 'who_supplies': 'carrier'}]})
            flags.append({'flag': 'coverage_gap', 'reason': f"{e['name']} employs workers under its own employer number and is not a named insured", 'finding_instances': [f'F11-{ent}']})
            review_items.append({'item_id': f'RV-{ent}', 'text': f"Confirm whether {e['name']} should be added as a named insured, and from what date", 'field': 'policy.named_insureds', 'finding_instance': f'F11-{ent}', 'who_confirms': 'underwriting'})
            wwc.append({'target': f'F11-{ent}', 'field': 'policy.named_insureds', 'current_status': 'stated', 'change': f"Endorsement naming {e['name']} from the policy effective date", 'effect': f"{fmt_m(tot)} of held payroll is rated"})
        for p, amt, ins_sh, aud_sh, since in work['reclass']:
            fid = p['class'].get('finding', 'F3'); a_, i_ = split(amt, aud_sh), split(amt, ins_sh)
            codes = set(a_) | set(i_); diff = {c: a_.get(c, D(0)) - i_.get(c, D(0)) for c in codes}
            moved = sum((v for v in diff.values() if v > 0), D(0)); pc = self.delta(aud, [((p['state'], c), -v) for c, v in diff.items() if v])
            to = max(diff, key=lambda c: diff[c])
            findings.append({'instance_id': f"{fid}-{p['id']}" + (f"-{since:%Y%m%d}" if since else ''), 'finding_id': fid, 'status': 'confirmed', 'direction': 'up' if pc > 0 else 'down', 'state': p['state'], 'class_code': to,
                             'exposure_change': float(moved), 'premium_change': pc, 'rule': rr(p['class'].get('rule', 'Classification')), 'cited_facts': [],
                             'checks_before_raising': p['class'].get('checks', []), 'missing_signals': p['class'].get('missing_signals', [])})
        for s_, charged, share in work['uninsured']:
            findings.append({'instance_id': f"F5-{s_['id']}", 'finding_id': 'F5', 'status': 'confirmed', 'direction': 'up', 'state': s_['state'], 'class_code': s_['class_code'], 'exposure_change': float(charged),
                             'premium_change': self.delta(aud, [((s_['state'], s_['class_code']), -charged)]), 'rule': rr('2-H Uninsured subcontractors'), 'cited_facts': [],
                             'checks_before_raising': s_.get('checks', []), 'missing_signals': [{'field': f"subcontractors[{s_['id']}].coverage", 'who_supplies': 'insured'}]})
            wwc.append({'target': f"F5-{s_['id']}", 'field': f"subcontractors[{s_['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate naming {s_['name']} with workers compensation in force for the work dates", 'effect': f"F5-{s_['id']} excluded"})
        f2 = []
        if work.get('off_register'):
            tot = sum((a for _, a in work['off_register']), D(0)); f2.append('F2-941')
            findings.append({'instance_id': 'F2-941', 'finding_id': 'F2', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(tot), 'rule': rr('Reconciliation of payroll sources'), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'Form 941 against the payroll register by quarter', 'result': 'failed', 'note': 'Line 5c exceeds the register in every quarter'}, {'check': 'timing, tips and exempt pay explain the difference', 'result': 'failed'}],
                             'missing_signals': [{'field': 'sources.payroll', 'who_supplies': 'insured'}]})
        cash = [c for c in self.spec.get('cash_payments', []) if self.truth.period_start <= dt.date.fromisoformat(c['date']) <= self.truth.period_end]
        if cash:
            tot = m(sum((D(str(c['amount'])) for c in cash), D(0))); f2.append('F2-CASH')
            findings.append({'instance_id': 'F2-CASH', 'finding_id': 'F2', 'status': 'indeterminate', 'direction': 'up', 'exposure_change': float(tot), 'rule': rr('Reconciliation of payroll sources'), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'cash payments in the ledger matched to payroll', 'result': 'failed', 'note': f'{len(cash)} payments to cash with crew or labor memos'}, {'check': 'payments explained by supplier invoices', 'result': 'failed'}],
                             'missing_signals': [{'field': 'sources.payroll', 'who_supplies': 'insured'}]})
        if f2 and ex.get('fraud_flag'):
            flags.append({'flag': 'refer_fraud', 'reason': ex['fraud_flag'], 'finding_instances': f2})
            review_items.append({'item_id': 'RV-F2', 'text': 'Refer to special investigations. Request the full payroll register and an explanation of the cash payments', 'field': 'sources.payroll', 'finding_instance': f2[0], 'who_confirms': 'special_investigations'})
        for x in ex.get('extra_findings', []): findings.append(x)
        indeterminate = any(f['status'] == 'indeterminate' for f in findings)
        tol = D(spec.get('tolerance', {}).get('absolute', '500'))
        # The outcome follows the amount still due: final premium less the deposit and less premium already billed on monthly reports.
        billed = self.monthly_interim(); due = fin - dep - billed
        code = 'complete_auditor_review' if (indeterminate or flags) else 'complete_no_material_change' if abs(due) <= tol else 'complete_additional_premium' if due > 0 else 'complete_return_premium'
        dq = [{k: v for k, v in d.items() if k not in ('true_value', 'shown_value', 'record_type', 'first_only')} | ({'resolved_value': d['true_value']} if d.get('true_value') else {}) for d in self.case.register]
        requests = [{'record_type': d.get('record_type', 'other'), 'reason': d['description'], 'settles': [d['issue_id']]} for d in self.case.register if d['resolution'] == 'requested_record']
        if requests and code.startswith('complete') and ex.get('requests_block_completion'): code = 'incomplete_records_requested'; findings = []
        interim = D(0)
        mr = spec.get('monthly_reports')
        if mr:
            # Premium billed each month on the payroll the insured reported, at the carrier rate and experience modification.
            interim = self.monthly_interim()
            for r_ in mr:
                actual = self.month_payroll(r_['month']); reported = sum((D(str(v)) for v in r_['payroll'].values()), D(0)); diff = actual - reported
                if abs(diff) > max(D('1000'), actual * D('0.02')):
                    findings.append({'instance_id': f"F2-{r_['month']}", 'finding_id': 'F2', 'status': 'confirmed', 'direction': 'up' if diff > 0 else 'down', 'exposure_change': float(m(diff)), 'rule': rr('Reconciliation of monthly reports to payroll'), 'cited_facts': [],
                                     'checks_before_raising': [{'check': 'monthly report against payroll register by check date', 'result': 'failed', 'note': f"Reported {reported:,.2f}, register {actual:,.2f}"}, {'check': 'timing between months', 'result': 'passed', 'note': 'Adjacent months agree'}], 'missing_signals': []})
        if spec['audit'].get('response') == 'none':
            # No records after the required attempts. With the Audit Noncompliance Charge Endorsement attached, the charge is the
            # state's multiple of the estimated annual premium. Audited exposure stays at the estimate and no finding is raised.
            code, findings, flags, review_items = 'non_compliant', [], [], []
            st = spec['policy']['primary_state']; nc = self.pack.one('noncompliance', self.as_of, state=st)
            # the base is the estimated annual premium: the premium at estimated exposure, before any audit
            est_prem = self.premium(self.estimates)[1]; fin = m(est_prem * nc['multiple_of_estimated_premium']); std = self.premium(self.estimates)[0]
            canc = spec['policy'].get('cancellation')
            if canc:
                # Return premium at cancellation, pro rata on days unearned, already credited to the account.
                eff, exp_, cd = (dt.date.fromisoformat(x) for x in (spec['policy']['effective'], spec['policy']['expiration'], canc['date']))
                interim = -m(dep * D((exp_ - cd).days) / D((exp_ - eff).days))
            aud = dict(self.estimates); steps = [{'order': 1, 'step': 'assessment', 'state': st, 'input': float(est_prem), 'factor': float(nc['multiple_of_estimated_premium']), 'output': float(fin),
                     'rule': dict(rr('Audit noncompliance charge, statistical code 9757'))}]
            requests = [{'record_type': t, 'reason': 'Requested twice with no response', 'settles': []} for t in spec['audit']['records_requested']]
            wwc = [{'target': 'outcome', 'field': 'records.received', 'current_status': 'not_returned', 'change': 'The insured supplies the requested records', 'effect': 'An audit replaces the noncompliance charge'}]
        for f_ in findings:
            if isinstance(f_.get('premium_change'), PremiumChange): f_['_changes'] = f_['premium_change'].changes
        recon = self.reconcile(aud, findings, fin, lambda e: self.premium(e)[1])
        if code == 'non_compliant' and recon['steps']: recon['steps'][-1].update(ref='noncompliance_charge', description='Audit noncompliance charge on the estimated annual premium')
        for f_ in findings: f_.pop('_changes', None)
        fr = lambda f_: {'field': f_, 'status': 'stated', 'decisive': True}
        checks = [('setup', 'passed', ['policy.period', 'policy.states_3a']), ('scope', 'raised_findings' if held else 'passed', ['records.entities_in_records', 'policy.named_insureds']),
                  ('completeness', 'passed', ['records.received']), ('reconciliation', 'passed', ['sources.payroll']), ('workers', 'raised_findings' if work['officer_cap'] else 'passed', ['officers', 'workers[*].worker_type']),
                  ('exposure_measures', 'raised_findings' if work['ot_premium'] else 'passed', ['workers[*].overtime', 'workers[*].pay_components']), ('location', 'passed', ['workers[*].pay_components.state']),
                  ('classification', 'passed', ['workers[*].class_assignments']), ('premium', 'raised_findings', ['policy.rating_factors', 'policy.estimated_exposure']), ('outcome', 'passed', [])]
        checks = check_results(checks, findings, requests)
        return {
         'header': {'audit_id': spec['audit']['audit_id'], 'engagement_id': spec['audit']['engagement_id'], 'policy_number': spec['policy']['number'], 'line': 'WC', 'format_version': '0.2',
                    'run': {'run_id': 'expected', 'completed_at': spec['audit']['completed_at'], 'payload_fingerprint': 'expected', 'ruleset_fingerprint': 'expected', 'engine_version': 'expected', 'model_calls': 0}},
         'outcome': {'code': code, 'reason_code': ex.get('reason_code', code), 'review_items': review_items},
         'flags': flags, 'checks': [{'check_id': c, 'order': i + 1, 'result': r, 'fields_read': [fr(x) for x in fl]} for i, (c, r, fl) in enumerate(checks)],
         'findings': findings,
         'exposure_by_state_class': [{'state': s, 'class_code': c, 'basis': 'payroll', 'estimated': float(self.estimates.get((s, c), D(0))), 'audited': float(v), 'difference': float(v - self.estimates.get((s, c), D(0))),
                                      'computed_from': [f'workers of named insureds in {s} class {c}, check dates {self.truth.period_start} to {self.truth.period_end}']} for (s, c), v in sorted(aud.items())],
         'premium': {'currency': 'USD', 'steps': steps, 'standard_premium': float(std), 'final_premium': float(fin), 'deposit': float(dep), 'interim_billed': float(interim), 'adjustment': float(fin - dep - interim), 'reconciliation': recon},
         'derived': {'claims_match': self.claims_match(), 'rule_editions': [{'state': s, 'bureau': self.pack.one('jurisdictions', self.as_of, state=s)['bureau'], 'edition_effective_date': str(self.edition(s))} for s in sorted({s for s, _ in aud})],
                     'period_coverage': [], 'reconciliation': self.reconciliation(), 'payroll_by_state': [{'state': s, 'amount': float(sum((v for (s2, _), v in aud.items() if s2 == s), D(0))), 'computed_from': ['exposure_by_state_class']} for s in sorted({s for s, _ in aud})]
                                         + [{'state': s, 'amount': float(m(v)), 'computed_from': ['payroll for work in a stop gap state, charged at the stop gap rate']} for s, v in sorted((work.get('stop_gap') or {}).items())],
                     'governing_class': [{'state': s, 'class_code': max(((c, v) for (s2, c), v in aud.items() if s2 == s and c not in ('8810', '8742', '8871')), key=lambda x: x[1])[0]} for s in sorted({s for s, _ in aud})]},
         'data_quality': dq, 'records_requests': requests, 'what_would_change': wwc,
         'ledger': {'by_check': [{'check_id': c, 'fields': [fr(x) for x in fl]} for c, _, fl in checks], 'by_finding': [{'instance_id': f['instance_id'], 'fields': []} for f in findings]},
         'model_contributions': [], 'review': {'required': code == 'complete_auditor_review', 'reviewer': None, 'decision': 'pending' if code == 'complete_auditor_review' else 'not_required', 'decided_at': None, 'reason': None},
         'next_term_estimate': [{'state': s, 'class_code': c, 'basis': 'payroll', 'amount': float(v)} for (s, c), v in sorted(aud.items())]}, {'deposit': dep, 'final': fin, 'exposure': aud, 'held': held}

def fmt_m(x): return f'{m(x):,.2f}'


class GLEvaluation(Evaluation):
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
        return ((lc['premises_operations'] + (lc['products_completed_operations'] or D(0))) * lcm).quantize(D('0.001'), rounding=ROUND_HALF_UP)

    def basis(self, cls): return self.pack.one('gl_classes', self.as_of, class_code=cls)['premium_basis']

    def exposure(self):
        aud, work = {}, {'uninsured': [], 'ot_premium': D(0), 'officer_cap': [], 'reclass': []}
        rated_clerical = self.pack.one('gl_carrier_rules', self.as_of, carrier=self.carrier, rule_id='clerical_payroll_rated')['value'] == 'true'
        for p in self.truth.people:
            cls = p['class']['audited']
            if p['entity'] not in self.named or (cls is None and not rated_clerical): continue
            amt = sum((r['gross'] for r in self.truth.rows_for(person=p['id'], policy_only=True)), D(0))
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
        return {k: m(v) for k, v in aud.items()}, {}, work

    def premium(self, exp, steps=None):
        st = self.spec['policy']['primary_state']
        prem = m(sum((v / 1000 * self.rate(s, c) for (s, c), v in exp.items()), D(0)))
        minp = self.pack.carrier_value(self.carrier, st, 'gl_minimum_premium', self.as_of); fin = max(prem, minp)
        if steps is not None:
            ref = {'source': f"Reference pack {self.pack.meta['version']}", 'rule': 'General liability class premium', 'state': st, 'edition_effective_date': str(self.edition(st))}
            for i, ((s, c), v) in enumerate(sorted(exp.items())):
                steps.append({'order': i + 1, 'step': 'gl_class_premium', 'state': s, 'class_code': c, 'input': float(v), 'factor': float(self.rate(s, c)), 'output': float(m(v / 1000 * self.rate(s, c))), 'rule': ref})
            steps.append({'order': len(exp) + 1, 'step': 'minimum_premium', 'state': st, 'input': float(prem), 'output': float(fin), 'rule': dict(ref, rule='Carrier general liability minimum premium')})
        return prem, fin

    def edition(self, st):
        r = self.pack.lookup('gl_loss_costs', self.as_of, state=st); return r[0]['effective_from'] if r else self.as_of

    def result(self):
        aud, held, work = self.exposure(); spec = self.spec; ex = spec['expected']
        steps = []; std, fin = self.premium(aud, steps); dep = self.premium(self.estimates)[1]; st = spec['policy']['primary_state']
        rr = lambda t: {'source': f"Reference pack {self.pack.meta['version']}", 'rule': t, 'state': st, 'edition_effective_date': str(self.edition(st))}
        findings, wwc = [], []
        for (s, c), v in sorted(aud.items()):
            est = self.estimates.get((s, c), D(0)); diff = v - est
            if abs(diff) < ROUNDING_FLOOR or any(x['gl_trade_class'] == c for x, _, _ in work['uninsured']) and not est: continue
            fid = 'F12' if self.basis(c) in ('total_cost', 'gross_sales') else 'F1'
            findings.append({'instance_id': f'{fid}-{s}-{c}', 'finding_id': fid, 'status': 'confirmed', 'direction': 'up' if diff > 0 else 'down', 'state': s, 'class_code': c, 'exposure_change': float(diff),
                             'premium_change': float(m(diff / 1000 * self.rate(s, c))), 'rule': rr(f"Premium basis: {self.basis(c).replace('_', ' ')}"), 'cited_facts': [],
                             'checks_before_raising': [{'check': 'basis read from the class', 'result': 'passed'}] + ([{'check': 'subcontract cost from the ledger, all subcontractors', 'result': 'passed'}] if self.basis(c) == 'total_cost' else []), 'missing_signals': []})
        for s_, amt, _ in work['uninsured']:
            key = (s_['state'], s_['gl_trade_class'])
            findings.append({'instance_id': f"F5-{s_['id']}", 'finding_id': 'F5', 'status': 'confirmed', 'direction': 'up', 'state': s_['state'], 'class_code': s_['gl_trade_class'], 'exposure_change': float(amt),
                             'premium_change': self.delta(aud, [(key, -amt)]), 'rule': rr('Carrier rule: cost of uninsured work rated under the class of the work performed'), 'cited_facts': [],
                             'checks_before_raising': s_.get('checks', []), 'missing_signals': [{'field': f"subcontractors[{s_['id']}].coverage", 'who_supplies': 'insured'}]})
            wwc.append({'target': f"F5-{s_['id']}", 'field': f"subcontractors[{s_['id']}].coverage", 'current_status': 'stated', 'change': f"A certificate naming {s_['legal_name']} with general liability in force for the work dates",
                        'effect': f"Cost moves to class {s_['total_cost_class']} at the total cost rate"})
        interim = D(0)
        tol = D(spec.get('tolerance', {}).get('absolute', '500'))
        code = 'complete_no_material_change' if abs(fin - dep) <= tol else 'complete_additional_premium' if fin > dep else 'complete_return_premium'
        blocked = ex.get('requests_block_completion') and any(d['resolution'] == 'requested_record' for d in self.case.register)
        if blocked:
            # Records the audit depends on are missing. No finding is raised and no premium changes until they arrive.
            code, findings, fin, steps = 'incomplete_records_requested', [], dep, [{'order': 1, 'step': 'gl_class_premium', 'state': st, 'input': float(sum(self.estimates.values(), D(0))), 'output': float(dep), 'rule': rr('Deposit premium held until records arrive')}]
            wwc = [{'target': 'outcome', 'field': d['fields'][0] if d['fields'] else 'records.received', 'current_status': 'not_returned', 'change': d['description'], 'effect': 'The audit can complete'} for d in self.case.register if d['resolution'] == 'requested_record']
        dq = [{k: v for k, v in d.items() if k not in ('true_value', 'shown_value', 'record_type', 'first_only')} | ({'resolved_value': d['true_value']} if d.get('true_value') else {}) for d in self.case.register]
        requests = [{'record_type': d.get('record_type', 'other'), 'reason': d['description'], 'settles': [d['issue_id']]} for d in self.case.register if d['resolution'] == 'requested_record']
        fr = lambda f_: {'field': f_, 'status': 'stated', 'decisive': True}
        checks = [('setup', 'passed', ['policy.period']), ('scope', 'passed', ['records.entities_in_records', 'policy.named_insureds']), ('completeness', 'passed', ['records.received']),
                  ('reconciliation', 'passed', ['sources.payroll', 'gl.subcontract_cost']), ('workers', 'passed', ['workers[*].worker_type']), ('exposure_measures', 'raised_findings', ['gl.basis_amounts', 'gl.subcontract_cost']),
                  ('location', 'passed', ['policy.locations']), ('classification', 'raised_findings' if work['uninsured'] else 'passed', ['subcontractors[*].coverage']), ('premium', 'raised_findings', ['policy.estimated_exposure']), ('outcome', 'passed', [])]
        checks = check_results(checks, findings, requests)
        for f_ in findings:
            if isinstance(f_.get('premium_change'), PremiumChange): f_['_changes'] = f_['premium_change'].changes
        recon = self.reconcile(aud, findings, fin, lambda e: self.premium(e)[1])
        for f_ in findings: f_.pop('_changes', None)
        return {
         'header': {'audit_id': spec['audit']['audit_id'], 'engagement_id': spec['audit']['engagement_id'], 'policy_number': spec['policy']['number'], 'line': 'GL', 'format_version': '0.2',
                    'run': {'run_id': 'expected', 'completed_at': spec['audit']['completed_at'], 'payload_fingerprint': 'expected', 'ruleset_fingerprint': 'expected', 'engine_version': 'expected', 'model_calls': 0}},
         'outcome': {'code': code, 'reason_code': ex.get('reason_code', code), 'review_items': []}, 'flags': [],
         'checks': [{'check_id': c, 'order': i + 1, 'result': r, 'fields_read': [fr(x) for x in fl]} for i, (c, r, fl) in enumerate(checks)], 'findings': findings,
         'exposure_by_state_class': [{'state': s, 'class_code': c, 'basis': self.basis(c), 'estimated': float(self.estimates.get((s, c), D(0))), 'audited': float(v), 'difference': float(v - self.estimates.get((s, c), D(0))),
                                      'computed_from': [f'{self.basis(c).replace("_", " ")} in class {c}, {self.truth.period_start} to {self.truth.period_end}']} for (s, c), v in sorted(aud.items())],
         'premium': {'currency': 'USD', 'steps': steps, 'standard_premium': float(std), 'final_premium': float(fin), 'deposit': float(dep), 'interim_billed': float(interim), 'adjustment': float(fin - dep - interim), 'reconciliation': recon},
         'derived': {'claims_match': self.claims_match(), 'rule_editions': [{'state': st, 'bureau': 'ISO', 'edition_effective_date': str(self.edition(st))}], 'period_coverage': [], 'reconciliation': self.reconciliation(),
                     'payroll_by_state': [{'state': st, 'amount': float(sum((v for (s, c), v in aud.items() if self.basis(c) == 'payroll'), D(0))), 'computed_from': ['exposure_by_state_class, payroll classes']}], 'governing_class': []},
         'data_quality': dq, 'records_requests': requests, 'what_would_change': wwc,
         'ledger': {'by_check': [{'check_id': c, 'fields': [fr(x) for x in fl]} for c, _, fl in checks], 'by_finding': [{'instance_id': f['instance_id'], 'fields': []} for f in findings]},
         'model_contributions': [], 'review': {'required': False, 'reviewer': None, 'decision': 'not_required', 'decided_at': None, 'reason': None},
         'next_term_estimate': [{'state': s, 'class_code': c, 'basis': self.basis(c), 'amount': float(v)} for (s, c), v in sorted(aud.items())]}, {'deposit': dep, 'final': fin, 'exposure': aud, 'held': {}}
