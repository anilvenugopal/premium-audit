"""Exposure from people who are not employees on the register, and from the split of payroll by state.

Subcontractors, independent contractors, leased labor, vehicles under contract, work in several states, stop gap states, unlisted states
and federal maritime work. Everything is read from the payload. The lists this module fills in work are the ones the finding rules in
tools/builder/evaluate.py read, in the same shapes the answer key builds.
"""
import datetime as dt
from decimal import Decimal as D
from engine.reader import val, dec, day
from evaluate import Ctx, split
from money import m

EXCEPTION_CLASSES_COLUMN = 'standard_exception'


def _norm(s): return ''.join(ch for ch in (s or '').lower() if ch.isalnum())


class ContractorMixin:
    # ------------------------------------------------------------------ helpers
    def _states_in_payload(self, w):
        """The states a worker worked in, with the share of the work in each: hours or miles by state from the class assignments.
        The primary state (the state of the pay) comes first, so the last state takes the rounding remainder, as the key does."""
        rows = [a for a in w.get('class_assignments', []) if a.get('state') and (a.get('hours') is not None or a.get('miles') is not None or a.get('share') is not None)]
        if not rows: return None
        by_state, shares_seen = {}, {}
        for a in rows:
            st = val(a['state']); unit = val(a['hours']) if a.get('hours') is not None else val(a['miles']) if a.get('miles') is not None else None
            if unit is not None: by_state[st] = by_state.get(st, D(0)) + D(str(unit))
            if a.get('share') is not None and val(a['share']) is not None: shares_seen.setdefault(st, set()).add(D(str(val(a['share']))))
        by_state = {k: v for k, v in by_state.items() if v}; shares_seen = {k: v for k, v in shares_seen.items() if v != {D(0)}}
        if len(by_state) < 2 and len(shares_seen) < 2: return None
        if shares_seen and all(len(v) == 1 for v in shares_seen.values()) and set(shares_seen) >= set(by_state):
            return {st: next(iter(v)) for st, v in shares_seen.items()}
        tot = sum(by_state.values(), D(0))
        return {st: (v / tot).quantize(D('0.0001')) for st, v in by_state.items()} if tot else None

    def _ordered(self, shares, primary):
        """The shares with the primary state first, the others in the order the payload gives them."""
        out = {primary: shares[primary]} if primary in shares else {}
        for k, v in shares.items():
            if k not in out: out[k] = v
        return out

    def _stop_gap_states(self): return set(self.spec['policy'].get('stop_gap_states', []))

    def governing_class(self, state, aud):
        """The class of the insured's own work in a state: the class with the most payroll among those that are not standard exceptions.
        A state with no payroll takes the class with the most payroll in the policy."""
        def pick(rows):
            pay = {}
            for (s, c), v in rows:
                if v <= 0: continue
                cr = self.pack.lookup('class_codes', self.as_of, state=s, class_code=c)
                if cr and str(cr[0][EXCEPTION_CLASSES_COLUMN]).lower() == 'true': continue
                pay[c] = pay.get(c, D(0)) + v
            return max(pay, key=lambda c: pay[c]) if pay else None
        return pick([(k, v) for k, v in aud.items() if k[0] == state]) or pick(list(aud.items()))

    def _state_of(self, addresses, default=None):
        for a in addresses or []:
            st = val(a['address']).get('state') if isinstance(val(a['address']), dict) else None
            if st and (st in self.spec['policy']['states_3a'] or self.covered_state(st)): return st
        return default or self.pl.state

    # ------------------------------------------------------------------ the split of a worker's payroll by state
    def split_states(self, w, parts, work):
        shares = self._states_in_payload(w)
        if not shares or not parts: return parts
        out = {}; sg = self._stop_gap_states(); primary = next(iter(parts))[0]
        order = self._ordered(shares, primary)
        self._splits = getattr(self, '_splits', {}); self._splits[w['worker_id']] = order
        for (st0, cls, rated), amt in parts.items():
            for state, sp in split(amt, order).items():
                if rated and state in sg:
                    work.setdefault('stop_gap', {}); work['stop_gap'][state] = work['stop_gap'].get(state, D(0)) + sp; continue
                if rated and not self.covered_state(state):
                    work.setdefault('unlisted', {}); work['unlisted'][(state, cls)] = work['unlisted'].get((state, cls), D(0)) + sp; continue
                out[(state, cls, rated)] = out.get((state, cls, rated), D(0)) + sp
        return out

    def _fix_overtime_by_state(self, work):
        """The overtime premium of a worker who worked in several states is split the same way as the pay. Stop gap and unlisted states are left out."""
        if not getattr(self, '_splits', None): return
        sg = self._stop_gap_states(); by = work.get('ot_by', {})
        for w in self.pl.p['workers']:
            order = self._splits.get(w['worker_id'])
            if not order or w['entity_id'] not in self.named: continue
            tot = {}      # the worker's overtime premium over the policy period, by class: the key splits the total once, so a split by run would round differently
            for c in w['pay_components']:
                if c['component'] != 'overtime_premium': continue
                s, e = dt.date.fromisoformat(c['period_start']), dt.date.fromisoformat(c['period_end'])
                if s < self.pl.start or e > self.pl.end: continue
                if self.pack.one('payroll_rules', self.as_of, state=c['state'], rule_id='overtime_premium_excluded')['value'] != 'true': continue
                tot[(c['state'], c['class_code'])] = tot.get((c['state'], c['class_code']), D(0)) + dec(c['amount'])
            for k0, amt in tot.items():
                by[k0] = by.get(k0, D(0)) - amt
                for state, sp in split(amt, order).items():
                    if state in sg or not self.covered_state(state): continue
                    by[(state, k0[1])] = by.get((state, k0[1]), D(0)) + sp
        for k in [k for k, v in by.items() if v == 0]: by.pop(k)

    # ------------------------------------------------------------------ federal maritime work
    def note_federal(self, person, w, amount, work):
        if self.spec['policy'].get('federal_endorsements') or person['entity'] not in self.named or not amount: return
        wl = [x for x in w.get('work_locations', []) if x.get('hours') is not None and val(x['hours']) is not None]
        wl = [x for x in wl if x['period_start'] >= str(self.pl.start) and x['period_end'] <= str(self.pl.end)]
        if not wl: return
        tot = sum((D(str(val(x['hours']))) for x in wl), D(0)); pier = sum((D(str(val(x['hours']))) for x in wl if val(x['kind']) == 'piers_and_vessels'), D(0))
        if not tot or not pier: return
        share = (pier / tot).quantize(D('0.0001'))
        work.setdefault('federal', []).append((person, m(amount * share)))

    # ------------------------------------------------------------------ people paid outside the register
    def add_contractor_exposure(self, aud, held, work):
        self._fix_overtime_by_state(work)
        if self.pl.line != 'WC': return
        self._stop_gap_estimates()
        self._uninsured_subcontractors(aud, work)
        self._vehicles(aud, work)
        self._leased_labor(aud, work)
        self._contractors_1099(aud, work)

    def _stop_gap_estimates(self):
        """The deposit premium in the billing record includes the stop gap premium on the estimated payroll of a stop gap state. The policy record gives that estimate.
        PS-STOP-GAP adds the premium on it to the deposit, so PayloadEvaluation.deposit gives the billed deposit less that premium."""
        est = self.pl.p['policy'].get('stop_gap_estimates') or []
        if not est: return
        self.spec['policy']['stop_gap_estimates'] = {val(e['state']): str(val(e['amount'])) for e in est}

    def _sub_covered(self, sub, pmt):
        """A payment is covered when a workers compensation certificate names the subcontractor and covers the dates of the work (the payment date where no work dates are given)."""
        d = day(pmt['payment_date']); ws = day(pmt.get('work_start')) or d; we = day(pmt.get('work_end')) or d
        for c in sub.get('coverage', []):
            if val(c['coverage_type']) != 'workers_comp': continue
            a, b = _norm(val(c['insured_name_on_certificate'])), _norm(val(sub['legal_name']))
            if not a or not b or not (a == b or a in b or b in a): continue
            if day(c['effective_date']) <= ws and we <= day(c['expiration_date']): return True
        ex = sub.get('exemption')
        if ex and day(ex.get('effective_date')) and day(ex['effective_date']) <= ws and (not day(ex.get('expiration_date')) or we <= day(ex['expiration_date'])): return True
        return False

    def _uninsured_subcontractors(self, aud, work):
        for s in self.pl.p['subcontractors']:
            stype = val(s['subcontract_type'])
            if not stype: self.gaps.append(f"subcontractor {s['sub_id']} has no subcontract type"); continue
            share = self.pack.one('subcontractor_minimums', self.as_of, state='ALL', subcontract_type=stype)['minimum_share'] / 100
            charged = D(0)
            for pmt in s['payments']:
                d = day(pmt['payment_date']); amt = dec(pmt['amount'])
                if d is None or amt is None or not (self.pl.start <= d <= self.pl.end): continue
                if not self._sub_covered(s, pmt): charged += m(amt * share)
            if not charged: continue
            st = self._state_of(s.get('addresses')); cls = self.governing_class(st, aud)
            if cls is None: self.gaps.append(f"no class for the work of subcontractor {s['sub_id']}"); continue
            aud[(st, cls)] = aud.get((st, cls), D(0)) + charged
            work['uninsured'].append(({'id': s['sub_id'], 'name': val(s['legal_name']), 'state': st, 'class_code': cls, 'subcontract_type': stype, 'checks': []}, charged, share))

    def _vehicles(self, aud, work):
        for i, v in enumerate(self.pl.p.get('contract_vehicles', []), start=1):
            item = {'id': f'V{i}', 'name': val(v['vendor']), 'state': val(v['state']), 'class_code': val(v['class_code']), 'contract_price': float(dec(v['contract_price'])),
                    'fuel_maintenance': float(dec(v.get('fuel_maintenance')) or 0), 'coverage_evidence': bool(val(v.get('coverage_shown'))) or bool(v.get('coverage_evidence')), 'payroll_available': False, 'checks': []}
            one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('VEHICLES-UNDER-CONTRACT', one, vehicles=[self.vehicle_item(item)])
            amt = sum((a['amount'] for a in one.acc['adjustments']), D(0))
            if not amt: continue
            key = (item['state'], item['class_code']); aud[key] = aud.get(key, D(0)) + amt; work['vehicles'].append((item, amt))

    def _leased_labor(self, aud, work):
        for l in self.pl.p['leased_labor']:
            invs = l['invoices']
            pay, bill = dec(l.get('pay_rate')), dec(l.get('bill_rate'))
            if pay and bill: ratio = (pay / bill).quantize(D('0.0001'))
            else:
                wages = [dec(i.get('wages')) for i in invs]
                if not invs or any(x is None for x in wages): self.gaps.append(f"leased labor {l['firm_id']} has no pay and bill rates or wages"); continue
                ratio = (sum(wages, D(0)) / sum((dec(i['amount']) for i in invs), D(0))).quantize(D('0.0001'))
            unc = D(0); covered_to = None
            for i in invs:
                ps, pe = day(i['period_start']), day(i['period_end'])
                if val(i.get('firm_covers_workers')) is True: covered_to = max(covered_to or pe, pe); continue
                if self.pl.start <= pe <= self.pl.end: unc += dec(i['amount']) * ratio
            unc = m(unc)
            if invs and all(val(i.get('firm_covers_workers')) is None for i in invs):
                # no certificate came from the firm, so the records the audit needs are not complete. The engine's result() merges work['requests'] into the records requests
                work.setdefault('requests', []).append({'record_type': 'certificate_of_insurance', 'reason': f"No certificate of insurance from {val(l['firm_name'])} is among the records received. Send the certificate and any alternate employer endorsement", 'settles': []})
            if not unc: continue
            st = self._state_of(l.get('firm_addresses')); cls = self.governing_class(st, aud)
            work['leased'].append(({'id': l['firm_id'], 'firm': val(l['firm_name']), 'state': st, 'class_code': cls, 'covered_through': str(covered_to) if covered_to else None, 'checks': []}, unc))

    def _contractors_1099(self, aud, work):
        subs = {(_norm(val(s['legal_name'])), val(s.get('ssn_last4')), val(s.get('fein'))) for s in self.pl.p['subcontractors']}
        for x in self.pl.p['payees_1099']:
            # a payee who is also a subcontractor is charged as a subcontractor
            if any((n and n == _norm(val(x['name']))) or (v and v == val(x.get('ssn_last4'))) or (f and f == val(x.get('fein'))) for n, v, f in subs): continue
            if not (val(x.get('own_business_registration')) is False and val(x.get('own_coverage')) is False and val(x.get('works_like_employee')) is True): continue
            pays = [(day(p['payment_date']), dec(p['amount'])) for p in x.get('payments', [])]
            pays = [(d, a) for d, a in pays if d and a is not None and self.pl.start <= d <= self.pl.end]
            if not pays: self.gaps.append(f"payee {x['payee_id']} has no dated payments"); continue
            total = m(sum((a for _, a in pays), D(0)))
            qs = {}
            for r in x.get('state_split', []): qs.setdefault(r.get('period'), {})[val(r['state'])] = D(str(val(r['share'])))
            distinct = {tuple(sorted(v.items())) for v in qs.values()}
            if not qs: shares_list = [(total, {self.pl.state: D(1)})]
            elif len(distinct) == 1: shares_list = [(total, next(iter(qs.values())))]
            else:
                shares_list = []
                for q, shr in qs.items():
                    q0, q1 = self.quarter_bounds(q); part = m(sum((a for d, a in pays if q0 <= d <= q1), D(0)))
                    if part: shares_list.append((part, shr))
            first = shares_list[0][1]; primary = max(first, key=lambda k: first[k])
            cls = self.governing_class(primary, aud)
            for amt, shr in shares_list:
                for state, sp in split(amt, self._ordered(shr, primary)).items():
                    if self.covered_state(state): aud[(state, cls)] = aud.get((state, cls), D(0)) + sp
                    else:
                        work.setdefault('unlisted', {}); work['unlisted'][(state, cls)] = work['unlisted'].get((state, cls), D(0)) + sp
            work['contractors'].append(({'payee_id': x['payee_id'], 'name': val(x['name']), 'state': primary, 'class_code': cls, 'state_shares': {k: float(v) for k, v in self._ordered(first, primary).items()}, 'checks': []}, total))
