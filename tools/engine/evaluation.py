"""The payload route to an audit result.

PayloadEvaluation reuses the rule library and the stages of the answer key (Evaluation.result and the finding, premium and
outcome rules in tools/builder/evaluate.py). What is new is the front: exposure, the facts the rules read, and the review
decisions are all built from the payload, with no case specification and no truth.

Where the answer key reads an author's answer (the audited class, the reason code, a switch that turns a rule on), this route
reads a fact in the payload or a setting in the rule set profile instead.
"""
import sys, os, json, datetime as dt
from decimal import Decimal as D
from types import SimpleNamespace
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); ROOT = os.path.dirname(TOOLS)
for p_ in (TOOLS, os.path.join(TOOLS, 'builder'), os.path.join(ROOT, 'reference')):
    if p_ not in sys.path: sys.path.insert(0, p_)
import rules as R
import evaluate as EV
from evaluate import Evaluation, GLEvaluation, Ctx, split, shares
from money import m
from loader import ReferencePack
from engine.reader import Payload, val, dec, day, strip
from engine.contractors import ContractorMixin
from engine.classification import ClassificationMixin

PACK = None
def pack():
    global PACK
    if PACK is None: PACK = ReferencePack(os.path.join(ROOT, 'reference'))
    return PACK


def norm(s): return ''.join(ch for ch in (s or '').lower() if ch.isalnum())


class Profile:
    """The settings of a rule set that are not facts of a case: which optional rules run. The profile is recorded in the result."""
    def __init__(self, data=None):
        data = data or {}
        self.name = data.get('name', 'standard')
        self.correction_timing = data.get('correction_timing', False)
        self.refund_deadline = data.get('refund_deadline', False)
        self.principal_business = data.get('principal_business', False)
        self.classification_wording = data.get('classification_wording', False)

    def as_dict(self): return {'name': self.name, 'correction_timing': self.correction_timing, 'refund_deadline': self.refund_deadline, 'principal_business': self.principal_business, 'classification_wording': self.classification_wording}


class PayloadEvaluation(ContractorMixin, ClassificationMixin, Evaluation):
    """Evaluation of one payload. Evaluation.__init__ needs a case, so it is not called."""

    def __init__(self, pl, profile=None, decisions=None):
        self.pl, self.profile, self.decisions = pl, profile or Profile(), decisions or []
        p, pol = pl.p, pl.p['policy']
        self.pack = pack(); self.as_of = pl.eff; self.carrier = pl.carrier; self.line = pl.line
        self.estimates = {(val(e['state']), val(e['class_code'])): dec(e['amount']) for e in pol['estimated_exposure']}
        canc = pol.get('cancellation')
        if canc and val(canc.get('is_cancelled')) and not self.no_response():
            # the estimate is for the whole term. A policy cancelled before its end is audited for the days it ran, so the estimate is cut to the same days
            eff, exp_, cd = day(pol['period']['effective_date']), day(pol['period']['expiration_date']), day(canc['date'])
            self.estimates = {k: m(v * D((cd - eff).days) / D((exp_ - eff).days)) for k, v in self.estimates.items()}
        rf = pol['rating_factors'][0] if pol['rating_factors'] else {}
        self.mod = dec(rf.get('experience_mod')) or D('1.00')
        self.named = set(pl.named_ids)
        self.named_from = {}
        for e in pol['endorsements']:
            if val(e['change_type']) != 'named_insured': continue
            ent = val(e.get('entity_id')) if isinstance(e.get('entity_id'), dict) else e.get('entity_id')
            if not ent:
                det = norm(val(e['detail'])); hit = [eid for eid, en in pl.entities.items() if norm(val(en['name'])) in det]
                ent = hit[0] if len(hit) == 1 else None
            if ent: self.named_from[ent] = day(e['effective_date'])
        self.spec = self.build_spec(); self.truth = self.build_truth(); self.case = SimpleNamespace(register=[], labels=[{'document_id': r['document_id'], 'document_key': r['document_id']} for r in p['records']['received']], pack=self.pack)
        self.engine = R.Engine(EV.catalogue(), self.pack, {'policy_effective_date': self.as_of},
                               {'state': pl.state, 'line': pl.line, 'rating_plan': self.spec['policy']['rating_plan'], 'noncompliant': self.spec['audit'].get('response') == 'none'})
        self.gaps = []
        self.rating_units = self.long_term_units()

    # ---------------- the facts the rules read, from the payload
    def build_spec(self):
        pl, p = self.pl, self.pl.p; pol = p['policy']; rf = pol['rating_factors'][0] if pol['rating_factors'] else {}
        c3 = pol['states_3c']
        policy = {'primary_state': pl.state, 'states_3a': pl.states_3a, 'states_3c': {'rule': val(c3['rule']) if isinstance(c3['rule'], dict) else c3['rule'], 'states': [val(s) for s in c3['states']]},
                  'rating_plan': val(pol['rating_plan']) if isinstance(pol['rating_plan'], dict) else pol['rating_plan'], 'effective': str(pl.eff), 'expiration': str(pl.exp), 'number': p['header']['policy_number'],
                  'line': pl.line, 'named_insureds': [n['entity_id'] for n in pol['named_insureds']], 'stop_gap_states': [val(s) for s in pol['stop_gap_states']], 'federal_endorsements': [val(f) for f in pol['federal_endorsements']],
                  'endorsements': [{'change_type': val(e['change_type']), 'effective_date': str(day(e['effective_date'])) if e.get('effective_date') else None, 'waiver_type': val(e.get('waiver_type')), 'classes': [val(c) for c in e.get('classes') or []] or None, 'state': pl.state} for e in pol['endorsements']],
                  'estimates': [{'state': k[0], 'class_code': k[1], 'amount': str(v)} for k, v in self.estimates.items()]}
        eu = [{'state': val(u.get('state')) or pl.state, 'class_code': val(u.get('class_code')), 'unit': val(u['unit']), 'count': str(val(u['count']))} for u in p.get('exposure_units', []) if val(u.get('unit')) and val(u.get('count')) is not None]
        pcs = [{'type': val(c['type']), 'state': val(c.get('state')) or pl.state, 'from': val(c.get('certified_from')), 'to': val(c.get('certified_to'))} for c in pol.get('premium_credits', []) if val(c.get('type'))]
        if pcs: policy['premium_credits'] = pcs
        ny_flag = any(w_.get('weekly_pay') for w_ in p['workers'])
        dd_ = pol.get('deductible')
        if dd_ and val(dd_.get('amount')) is not None: policy['deductible'] = {'amount': str(int(val(dd_['amount'])) if float(val(dd_['amount'])).is_integer() else val(dd_['amount']))}
        lt_ = pol.get('long_term')
        if lt_ and val(lt_.get('months')) is not None: policy['long_term'] = {'months': int(val(lt_['months'])), 'fixed_rate': bool(val(lt_.get('fixed_rate')))}
        arr_ = pol.get('assigned_risk')
        if arr_ and val(arr_.get('is_assigned_risk')):
            sf = next((val(a_['rate']) for a_ in rf.get('assessments', []) if 'assigned risk' in (val(a_['name']) or '').lower() and val(a_.get('rate')) is not None), None)
            policy['assigned_risk'] = {'plan': val(arr_.get('plan_name')), 'surcharge_factor': str(sf) if sf is not None else None}
        ap = pol.get('audit_period')
        if ap and val(ap.get('from')) and val(ap.get('to')): policy['audit_period'] = {'from': val(ap['from']), 'to': val(ap['to'])}
        if pol.get('wage_credit_program') and val(pol['wage_credit_program']): policy['wage_credit_program'] = val(pol['wage_credit_program'])
        sch = pol.get('schedule_rating')
        if sch and val(sch.get('percent')) is not None: policy['schedule_rating'] = {'inception_percent': float(val(sch['percent']))}
        lim = pol.get('employers_liability_limits')
        if lim: policy['employers_liability_limits'] = {k: float(val(v)) for k, v in lim.items() if val(v) is not None}
        n_ai = [e for e in pol['endorsements'] if val(e['change_type']) == 'additional_insured']
        if n_ai: policy['additional_insureds'] = sum(int(val(e.get('count')) or 1) for e in n_ai)
        canc = pol.get('cancellation')
        if canc and val(canc.get('is_cancelled')): policy['cancellation'] = {'date': val(canc['date']), 'initiated_by': val(canc.get('initiated_by'))}
        spec = {'policy': policy, 'carrier': pl.carrier, 'expected': {}, 'documents': [], 'tolerance': {},
                'audit': {'audit_id': p['header']['audit_id'], 'engagement_id': p['header']['engagement_id'], 'completed_at': (pl.completed_on or str(pl.eff)) + 'T00:00:00Z', 'records_requested': [r['record_type'] for r in p['audit_workflow']['records_requested']],
                          'attempts': [{'attempt_date': val(a_['attempt_date']), 'method': val(a_.get('method'))} for a_ in p['audit_workflow']['attempts']],
                          'response': 'none' if self.no_response() else None}}
        fa = [{'operation': val(a_['operation']), 'acres': str(val(a_['acres']))} for a_ in (p.get('operations') or {}).get('farm_acreage', []) if val(a_.get('operation')) and val(a_.get('acres')) is not None]
        migrant = any(val(w_.get('worker_type')) == 'migrant_seasonal' for w_ in p['workers'])
        vcs = [{'group': val(g_['group']), 'state_law': val(g_.get('state_law')), 'class_code': val(g_.get('class_code')), 'payroll': str(val(g_['payroll']))} for g_ in pol.get('voluntary_compensation', []) if val(g_.get('payroll')) is not None]
        if vcs: policy['voluntary_compensation'] = vcs
        cc_ = [{'class_code': val(c_['class_code']), 'score': str(val(c_['score']))} for c_ in (p.get('operations') or {}).get('class_candidates', []) if val(c_.get('class_code')) and val(c_.get('score')) is not None]
        if fa: spec['farm'] = {'state': pl.state, 'operations': fa, 'migrant_seasonal': migrant}
        if cc_: spec['unclassified'] = {'candidates': cc_}
        if ny_flag: spec['ny_weekly'] = True      # weekly pay is on the payload, so the New York cap and the wrap-up programs are asked for
        if eu: spec['exposure_units'] = eu      # counts of vehicles, volunteers or athlete weeks, which the state turns into payroll
        nt = p['audit_workflow'].get('notice')
        if nt and val(nt.get('sent_at')): spec['audit']['notice'] = {'sent_at': val(nt['sent_at']), 'method': val(nt.get('method'))}      # the notice of additional premium is checked against the state's deadline
        dd = p['audit_workflow'].get('dispute_date')
        if p['header'].get('stage') == 'revised' and dd and val(dd): spec['revision'] = {'_running': 'revised', 'dispute_date': val(dd)}      # a revised audit is checked against the window for a dispute
        prof = self.profile
        if prof.principal_business: spec['principal_business'] = True
        if prof.refund_deadline: spec['return_premium_deadline'] = True
        if prof.correction_timing: spec['classification_timing'] = {'misrepresentation': False}
        cash = []
        ledgers = {r['document_id'] for r in p['records']['received'] if r['record_type'] == 'general_ledger'}
        for c in p['casual_labor']:
            v = c['amount'].get('valid') or {}
            if c['amount'].get('status') == 'stated' and v.get('kind') == 'period' and (c['amount'].get('source') or {}).get('document_id') in ledgers: cash.append({'date': v['from'], 'amount': str(val(c['amount']))})
        if cash: spec['cash_payments'] = cash
        mr = [{'month': val(i['period_start'])[:7], 'payroll': {val(x['class_code']): str(val(x['amount'])) for x in i['reported_payroll']}} for i in p['billing']['interim_adjustments'] if i.get('reported_payroll')]
        if mr: spec['monthly_reports'] = mr
        # a referral for suspected understatement follows any unreconciled payroll or cash finding. The text is built from the facts
        spec['expected']['fraud_flag'] = 'Payroll or labor payments sit outside the payroll register'
        return spec

    def no_response(self):
        """No records came back after the attempts: nothing was received except the policy's own documents. A payroll report form the insured filled in is a reply, even where the insured paid no payroll."""
        p = self.pl.p; rec = p['records']['received']
        return bool(p['audit_workflow']['attempts']) and not any(r['record_type'] in ('payroll_register', 'irs_941', 'general_ledger', 'payroll_summary', 'sales_tax_return', 'voluntary_audit_form') for r in rec)

    def build_truth(self):
        pl, p = self.pl, self.pl.p
        ents = {eid: {'name': val(e['name'])} for eid, e in pl.entities.items()}
        claims = [{'claim_id': c['claim_id'], 'employer_entity_id': c['employer_entity_id'], 'date_of_loss': val(c['date_of_loss']), 'claimant_name': val(c['claimant_name'])} for c in p['claims']]
        return SimpleNamespace(period_start=pl.start, period_end=pl.end, entities=ents, claims=claims, people=[], subcontractors=[], rows=[])

    # ---------------- exposure
    def exposure(self):
        aud, held, work = {}, {}, {'ot_premium': D(0), 'officer_cap': [], 'reclass_periods': [], 'components': [], 'component_adjust': [], 'overtime_items': [], 'uninsured': [], 'vehicles': [], 'leased': [], 'contractors': [], 'reclass': [], 'deferred': []}
        pl, p = self.pl, self.pl.p
        offs = self.officers()
        for w in p['workers']:
            self.add_worker(w, offs.get(w['worker_id']), aud, held, work)
        self.add_off_register(work)
        self.add_contractor_exposure(aud, held, work)
        self.add_units(aud, work)
        self.add_farm(aud, work)
        self.add_ny_rules(aud, work)
        self.class_hours = work.get('hours', {}); self.audited_payroll = {k: m(v) for k, v in aud.items()}
        self.unit_pay = self.pay_by_unit()
        return {k: m(v) for k, v in aud.items()}, held, work

    def ny_weeks(self):
        """Each week of pay of a worker of a named insured, from the weekly pay entries of the payload."""
        out = []
        for w in self.pl.p['workers']:
            if w['entity_id'] not in self.named: continue
            for x in w.get('weekly_pay') or []:
                if dec(x['amount']) is None: continue
                out.append({'worker': w['worker_id'], 'state': self.pl.state, 'class_code': val(x.get('class_code')), 'week_ending': val(x['week_ending']), 'amount': dec(x['amount']), 'hours': dec(x.get('hours')) or D(0), 'jobsite_id': x.get('jobsite_id')})
        return out

    def jobsite_facts(self):
        out = {}
        for j in self.pl.p.get('jobsites') or []:
            w = j.get('wrap_up')
            out[j['jobsite_id']] = {'id': j['jobsite_id'], 'name': val(j.get('name')), 'state': val(j.get('state')) or self.pl.state, 'project_type': val(j.get('project_type')),
                                    **({'wrap_up': {'program': val(w['program']), 'enrolled_from': val(w['enrolled_from']), 'enrolled_to': val(w['enrolled_to']), 'certificate': bool(w.get('certificate'))}} if w else {})}
        return out

    def pay_by_unit(self):
        """The gross pay of each class in each unit of a long policy, from the pay entries of the payload: the measure by which an audited exposure is shared between the units."""
        if not getattr(self, 'rating_units', None): return {}
        out = {}
        for w in self.pl.p['workers']:
            if w['entity_id'] not in self.named: continue
            for c in w['pay_components']:
                amt = dec(c['amount']); s = c['period_start']
                if amt is None or c['component'] == 'tips' or not (str(self.pl.start) <= c['period_end'] and s <= str(self.pl.end)): continue
                idx = next((i for i, u in enumerate(self.rating_units) if u['from'] <= s < u['to']), len(self.rating_units) - 1)
                out.setdefault((c['state'], c['class_code']), [D(0)] * len(self.rating_units))[idx] += amt
        return out

    def officers(self):
        """The officer record of each worker. An officer with no worker id is matched to a worker by name and entity."""
        pl, p = self.pl, self.pl.p; out = {}
        names = {}
        for w in p['workers']: names.setdefault((w['entity_id'], norm(val(w['name']))), []).append(w['worker_id'])
        for o in p['officers']:
            wid = o.get('worker_id')
            if not wid:
                hit = names.get((o.get('entity_id'), norm(val(o.get('name')))), [])
                wid = hit[0] if len(hit) == 1 else None
            if wid: out[wid] = o
        return out

    def add_worker(self, w, off, aud, held, work):
        pl = self.pl; ent = w['entity_id']; wid = w['worker_id']
        st_rule = lambda st, rid: self.pack.one('payroll_rules', self.as_of, state=st, rule_id=rid)['value']
        parts = {}; items = []; otp = {}
        nf = self.named_from.get(ent); n_adj = len(work['component_adjust'])
        # double time: the record prints the total paid at twice the rate, with the premium half. The overtime rule removes that half, and the pay component finding reports it
        dbl = [{'ps': o['period_start'], 'pe': o['period_end'], 'pay': dec(o['double_time_pay']), 'half': dec(o['premium_portion']), 'used': False} for o in w.get('overtime', []) if o.get('double_time_pay') and dec(o['double_time_pay']) is not None]
        off_excl = off is not None and val(off.get('election')) == 'excluded'; off_exp = day(off['election_expires']) if off_excl and off.get('election_expires') else None
        for c in w['pay_components']:
            s, e = dt.date.fromisoformat(c['period_start']), dt.date.fromisoformat(c['period_end'])
            if s < pl.start or e > pl.end: continue
            st, cls, amt, comp = c['state'], c['class_code'], dec(c['amount']), c['component']
            if amt is None: continue
            if off_excl and (off_exp is None or e <= off_exp): continue        # an officer who elected to be exempt: pay up to the end of the exemption is not payroll
            frac_rated = D(1)
            if ent in self.named and nf and e < nf: frac_rated = D(0)
            elif ent in self.named and nf and s < nf <= e:
                # the entry spans the day the endorsement takes effect: split it by days in the quarter it is paid for
                q0, q1 = self.quarter_bounds(c['period'])
                frac_rated = D((q1 - nf).days + 1) / D((q1 - q0).days + 1)
            rated_part, held_part = (amt * frac_rated), (amt - amt * frac_rated)
            in_pay = val(c.get('in_payroll_records')) is not False
            d_ = next((x for x in dbl if x['ps'] == c['period_start'] and x['pe'] == c['period_end']), None) if ent in self.named and not off_excl and comp == 'overtime_premium' and 'double time' in ((c['amount'].get('source') or {}).get('formula') or '') else None
            if d_:
                one = Ctx(self, {}, {}, {})
                ot_item = {'state': st, 'class_code': cls, 'total': D(0), 'double_time_pay': amt * 2, 'record_basis': 'combined_total', 'rate_increase': True}; work['overtime_items'].append(ot_item)
                with self.engine.quiet(): self.engine.run('OVERTIME-EXCLUSION', one, overtime=[ot_item])
                chg = sum((a['amount'] for a in one.acc['adjustments']), D(0))
                if chg:
                    work['component_adjust'].append({'component': 'double_time', 'detail': None, 'state': st, 'class_code': cls, 'amount': m(amt * 2), 'person': wid, 'change': chg, 'by_class': {(st, cls): chg}}); amt = amt + chg
                if amt: parts[(st, cls, True)] = parts.get((st, cls, True), D(0)) + amt
                continue
            if comp == 'overtime_premium' and st_rule(st, 'overtime_premium_excluded') == 'true' and not off_excl:
                if ent in self.named: otp[(st, cls)] = otp.get((st, cls), D(0)) + rated_part
                continue
            if ent not in self.named: held_part, rated_part = amt, D(0)
            if in_pay and comp != 'tips':
                if rated_part: parts[(st, cls, True)] = parts.get((st, cls, True), D(0)) + rated_part
                if rated_part and comp in ('regular', 'overtime_straight') and c.get('hours') and val(c['hours']) is not None: work.setdefault('hours', {}); work['hours'][(st, cls)] = work['hours'].get((st, cls), D(0)) + dec(c['hours'])      # hours worked, for the average hourly wage of a construction class
                if held_part: parts[(st, cls, False)] = parts.get((st, cls, False), D(0)) + held_part
            if comp == 'tips': continue          # tips are not paid through payroll. The tip credit, where the state counts it, is added below
            if comp not in ('regular', 'overtime_straight', 'overtime_premium', 'bonus', 'service_charge') and rated_part:   # bonus and service charge are columns of the register, in gross pay
                items.append({'component': comp, 'detail': val(c.get('detail')), 'state': st, 'class_code': cls, 'amount': m(rated_part), 'person': wid, 'in_payroll': in_pay})
        for it in items:
            one = Ctx(self, {}, {}, {})
            work['components'].append(it)
            with self.engine.quiet(): self.engine.run('PAYROLL-COMPONENT-TREATMENT', one, components=[it])
            ch = sum((a['amount'] for a in one.acc['adjustments']), D(0))
            if not ch: continue
            parts[(it['state'], it['class_code'], True)] = parts.get((it['state'], it['class_code'], True), D(0)) + ch
            work['component_adjust'].append(dict(it, change=ch, by_class={(it['state'], it['class_code']): ch}))
        self.add_tip_credit(w, ent, parts, work)
        parts = self.split_states(w, parts, work)
        person = {'id': wid, 'name': val(w['name']), 'state': next(iter(sorted({k[0] for k in parts})), pl.state), 'entity': ent, 'class': {'insured': next(iter(sorted({k[1] for k in parts})), None), 'audited': next(iter(sorted({k[1] for k in parts})), None)}}
        parts, person = self.classify_worker(w, parts, person, work)
        # what a pay component or double time changed follows the worker's pay into the audited classes
        rated_parts = {(k[0], k[1]): v for k, v in parts.items() if k[2]}; rated_total = sum(rated_parts.values(), D(0))
        if rated_parts and rated_total:
            sh = {k: v / rated_total for k, v in sorted(rated_parts.items())}
            for a in work['component_adjust'][n_adj:]: a['by_class'] = split(a['change'], sh)
        if off is not None and any(k[2] for k in parts): self.apply_officer(person, off, parts, work)
        self.note_federal(person, w, sum((v for k, v in parts.items() if k[2]), D(0)), work)
        for (st, cls, rated), v in parts.items():
            if rated: aud[(st, cls)] = aud.get((st, cls), D(0)) + v
            else: held.setdefault(ent, {})[(st, cls)] = held.setdefault(ent, {}).get((st, cls), D(0)) + v
        # the overtime premium follows the worker's pay into the audited classes
        rated_parts = {k: v for k, v in parts.items() if k[2]}; rated_total = sum(rated_parts.values(), D(0)); ot_total = sum(otp.values(), D(0))
        if ot_total:
            work['ot_premium'] += ot_total; work.setdefault('ot_by', {})
            if person.get('ot_by') and abs(sum(person['ot_by'].values(), D(0)) - ot_total) < D('0.005'):     # the classification of the worker placed the overtime premium by class itself
                for k, v in person['ot_by'].items(): work['ot_by'][k] = work['ot_by'].get(k, D(0)) + v
            elif rated_total and wid not in getattr(self, '_splits', {}):     # a worker split among states has the overtime premium split the same way by _fix_overtime_by_state
                sh = {(k[0], k[1]): (v / rated_total) for k, v in sorted(rated_parts.items())}
                for k, v in split(ot_total, sh).items(): work['ot_by'][k] = work['ot_by'].get(k, D(0)) + v
            else:
                for (st, cls), v in otp.items():
                    work['ot_by'][(st, cls)] = work['ot_by'].get((st, cls), D(0)) + v

    def add_tip_credit(self, w, ent, parts, work):
        """Where the state counts tips up to the federal minimum wage, the payroll counts the tip credit: the hours times the gap between the federal minimum wage and the cash
        wage, limited to the tips reported. Hours, tips and regular pay come from the payroll register. The cash wage is the regular pay over the regular hours, so a tip credit
        report that prints another wage is not relied on."""
        if ent not in self.named: return
        st = next(iter({c['state'] for c in w['pay_components']}), self.pl.state)
        if self.pack.one('payroll_rules', self.as_of, state=st, rule_id='tips_included')['value'] != 'up to federal minimum wage': return
        fmw = self.rp('federal_minimum_wage'); tips = reg_pay = reg_hrs = ot_hrs = D(0); cls = None
        for c in w['pay_components']:
            if dt.date.fromisoformat(c['period_start']) < self.pl.start or dt.date.fromisoformat(c['period_end']) > self.pl.end: continue
            if c['component'] == 'tips': tips += dec(c['amount']) or D(0)
            if c['component'] == 'regular' and c.get('hours'): reg_pay += dec(c['amount']); reg_hrs += dec(c['hours']); cls = cls or c['class_code']
            if c['component'] == 'overtime_straight' and c.get('hours'): ot_hrs += dec(c['hours'])
        if not tips or not reg_hrs: return
        credit = m(min(tips, (reg_hrs + ot_hrs) * max(D(0), fmw - reg_pay / reg_hrs)))
        if not credit: return
        parts[(st, cls, True)] = parts.get((st, cls, True), D(0)) + credit
        work['tips_included'] = work.get('tips_included', D(0)) + credit; work.setdefault('tips_by', {}); work['tips_by'][(st, cls)] = work['tips_by'].get((st, cls), D(0)) + credit

    def quarter_bounds(self, q):
        y, n = int(q[:4]), int(q[-1])
        s = dt.date(y, 3 * n - 2, 1); e = (dt.date(y + (1 if n == 4 else 0), 1 if n == 4 else 3 * n + 1, 1)) - dt.timedelta(days=1)
        return s, e

    def apply_officer(self, person, off, parts, work):
        """An officer's payroll is limited to the weekly minimum and maximum of the state times the weeks worked. An officer who elected to be exempt has no payroll until the
        exemption ends, and the pay after it is limited for the weeks after."""
        election = val(off.get('election')); expires = day(off['election_expires']) if election == 'excluded' and off.get('election_expires') else None
        if election == 'excluded' and not expires:
            for k in [k for k in parts if k[2]]: parts.pop(k)
            return
        st = (val(off.get('state')) if off.get('state') else None) or person['state']
        lim = self.pack.one('officer_limits', self.as_of, state=st, owner_type='executive_officer')
        tot = sum((v for k, v in parts.items() if k[2]), D(0))
        start = max(self.pl.start, expires + dt.timedelta(days=1)) if expires else self.pl.start
        wk = D((self.pl.end - start).days + 1) / 7
        # a state publishes weekly limits or annual limits, and may publish only one bound. A missing bound does not apply
        if lim.get('annual_maximum') is not None or lim.get('annual_minimum') is not None:
            share = wk / self.rp('weeks_per_year'); lo = m(lim['annual_minimum'] * share) if lim.get('annual_minimum') is not None else D(0); hi = m(lim['annual_maximum'] * share) if lim.get('annual_maximum') is not None else tot
        else:
            lo = m(lim['weekly_minimum'] * wk) if lim.get('weekly_minimum') is not None else D(0); hi = m(lim['weekly_maximum'] * wk) if lim.get('weekly_maximum') is not None else tot
        capped = min(max(tot, lo), hi)
        if capped != tot:
            f = capped / tot if tot else D(1)
            for k in [k for k in parts if k[2]]: parts[k] = parts[k] * f
        if expires:
            checks = [{'check': 'exemption certificate in force', 'result': 'failed', 'note': f'Certificate expired {expires:%m/%d/%Y}'}, {'check': 'officer working after expiry', 'result': 'passed'}]
            work.setdefault('officer_after_exclusion', []).append((dict(person, officer={'checks': checks}), expires, m(capped)))
        elif capped != tot: work['officer_cap'].append((dict(person, officer={'owner_type': 'executive_officer'}), m(tot), m(capped), lim, wk))

    def add_off_register(self, work):
        """Payroll the register leaves out. Form 941 line 5c is the gross pay plus tips, so the difference between the form and the register, less the tips of the quarter, is payroll
        the register does not show. It is a finding only when the state wage report agrees with the form (the register is the outlier). When the wage report agrees with the
        register, or none covers the quarter, the form is the outlier and the difference is a conflict between printed values, not payroll."""
        p = self.pl.p; got = {}; tips = {}
        stype = lambda s: val(s['source_type']) if isinstance(s['source_type'], dict) else s['source_type']
        for s in p['sources']['payroll']:
            if not s.get('period'): continue
            d = got.setdefault((s['entity_id'], s['period']), {})
            t = stype(s)
            if t == 'form_941': d.setdefault('941', dec(s['amount']))
            elif t == 'payroll_register': d['reg'] = dec(s['amount'])
            elif t == 'state_ui': d['ui'] = d.get('ui', D(0)) + dec(s['amount'])
        rows = {}
        for w in p['workers']:
            for c in w['pay_components']:
                if dec(c['amount']) is None: continue
                if c['component'] == 'tips' or val(c.get('in_payroll_records')) is False: tips[(w['entity_id'], c['period'])] = tips.get((w['entity_id'], c['period']), D(0)) + dec(c['amount'])   # tips, and pay another record shows, are in the form and not in the register
                else: rows[(w['entity_id'], c['period'])] = rows.get((w['entity_id'], c['period']), D(0)) + dec(c['amount'])
        gap = D(0)
        for key, d in got.items():
            if '941' not in d or key not in rows: continue
            # the register is the sum of its rows: a printed total that differs from its rows is an error in the total, not payroll the register leaves out
            rest = d['941'] - rows[key] - tips.get(key, D(0))
            if rest >= D('1.00') and d.get('ui') is not None and abs(d['ui'] - d['941']) < D('1.00'): gap += rest
        if gap and self.pl.line == 'WC': work['off_register'] = [(None, m(gap))]

    # ---------------- what the answer key reads from the case and the payload does not need
    def deposit_figure(self): return dec(self.pl.p['billing']['deposit_premium'])

    def deposit(self):
        """The deposit premium of the billing record. Where the policy has a stop gap estimate, the billed deposit includes its premium, and PS-STOP-GAP adds that premium to the deposit, so the deposit given here leaves it out."""
        billed = dec(self.pl.p['billing']['deposit_premium']); est = self.spec['policy'].get('stop_gap_estimates')
        return billed - self.stop_gap({k: D(str(v)) for k, v in est.items()}) if est else billed

    def run_stage(self, kind, ctx, only=None, skip=(), **given):
        """The records the engine found it needs while it built the exposure (work['requests']) join the requests of the audit before the first rule runs."""
        if kind == 'date_check' and not ctx.vars.get('requests_merged'):
            ctx.acc['requests'].extend(ctx.work.get('requests', [])); ctx.vars['requests_merged'] = True
        return super().run_stage(kind, ctx, only, skip, **given)

    def interim_billed(self, dep):
        """What was billed or credited between the deposit and the audit: the billing adjustments. Premium on monthly reports is billed, and the return premium of a cancellation is credited."""
        return m(sum((dec(i['amount']) for i in self.pl.p['billing']['interim_adjustments']), D(0)))

    def monthly_interim(self):
        """Premium billed on the monthly reports: the billing records that carry a reported payroll."""
        return m(sum((dec(i['amount']) for i in self.pl.p['billing']['interim_adjustments'] if i.get('reported_payroll')), D(0)))

    def claims_match(self):
        names = {norm(val(w['name'])): w['worker_id'] for w in self.pl.p['workers']}
        return [{'claim_id': c['claim_id'], 'matched_worker_id': names.get(norm(val(c['claimant_name']))), 'matched': norm(val(c['claimant_name'])) in names} for c in self.pl.p['claims']]

    def federal_forms(self):
        """Form 940 against the payroll the payload holds, for each Form 940 among the payroll sources: the total payments to all employees on the form, and the pay of the same entity in the same calendar year (tips are not paid through payroll)."""
        out = []
        for src in self.pl.p['sources']['payroll']:
            if src['source_type'] != 'form_940' or dec(src['amount']) is None: continue
            year = int((src['amount'].get('valid') or {}).get('from', '')[:4] or 0); ent = src['entity_id']
            total = sum((dec(c['amount']) or D(0) for w in self.pl.p['workers'] if w['entity_id'] == ent for c in w['pay_components']
                         if c['component'] != 'tips' and c['amount']['status'] == 'stated' and int(c['period_start'][:4]) == year and int(c['period_end'][:4]) == year), D(0))
            out.append({'form': '940', 'year': str(year), 'audited_payroll': m(total), 'form_total': dec(src['amount']), 'entity_id': ent})
        return out

    def reconciliation(self): return []

    def overrides(self):
        return [{'rule_id': d['rule_id'], 'item_id': d['item_id'], 'original_output': d['original_output'], 'new_output': d['new_output'], 'auditor': d['decided_by'], 'decided_on': d['decided_on'], 'reason': d['reason']} for d in self.decisions]

    def answered(self): return {d['item_id'] for d in self.decisions if d['decision'] != 'decline'}   # an item the auditor did not confirm stays open

    def review_block(self, code):
        ds = self.decisions
        if not ds:
            req = code == 'complete_auditor_review' and self.line == 'WC'
            return {'required': req, 'reviewer': None, 'decision': 'pending' if req else 'not_required', 'decided_at': None, 'reason': None}
        last = ds[-1]
        return {'required': True, 'reviewer': last['decided_by'], 'decision': 'rejected' if any(d['decision'] == 'decline' for d in ds) else 'amended' if any(d['decision'] != 'confirm' for d in ds) else 'accepted', 'decided_at': last['decided_on'] + 'T00:00:00Z', 'reason': last['reason']}

    def month_payroll(self, month):
        """Payroll of named insureds on checks dated in a month, before officer limits, with the overtime premium left out where the state leaves it out. Tips are not paid through payroll."""
        tot = D(0)
        for w in self.pl.p['workers']:
            if w['entity_id'] not in self.named: continue
            for c in w['pay_components']:
                if c['period_start'][:7] != month or c['component'] == 'tips' or val(c.get('in_payroll_records')) is False or dec(c['amount']) is None: continue
                if c['component'] == 'overtime_premium' and self.pack.one('payroll_rules', self.as_of, state=c['state'], rule_id='overtime_premium_excluded')['value'] == 'true': continue
                tot += dec(c['amount'])
        return tot

    def held_findings(self):
        """Findings held for an auditor because a fact they rest on is in conflict. A conflict about an entity holds the findings about that entity. The map is keyed by the
        timeline and the statements in conflict, as the date check reads it."""
        out = {}
        for ti, t in enumerate(self.pl.p['timelines']):
            for c in t['conflicts']: out[(ti, tuple(c['statements']))] = [f"F11-{t['subject']}-GAP", f"F11-{t['subject']}"]
        return out

