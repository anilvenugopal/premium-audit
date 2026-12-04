"""Classification of a worker's payroll from the facts in the payload.

What the payload shows, and the rule each fact sets running:

| Fact in the payload | What the engine does |
| --- | --- |
| duties[].activity of day care, aviation, alterations, stevedoring, sawmill | GENERAL-EXCLUSIONS, with the basic class and separate class the duty names |
| duties[].activity of own maintenance, cafeteria, container, clinic, printing, or new construction | GENERAL-INCLUSION-EXCLUSION |
| duties[].role of draftsman or automobile salesperson | STANDARD-EXCEPTION-8748-DRAFTING |
| duties[].activity of miscellaneous employee | GOVERNING-CLASS-ASSIGNMENT |
| exception_support: the worker is reported in a standard exception class and does field work or has no separate work area | STANDARD-EXCEPTION-FIELD-DUTIES. With time records by class the pay is divided by hours, without them the worker takes the governing class and the finding is F4 |
| class_assignments with hours in a class the worker is not reported in, one reported class | INTERCHANGE-OF-LABOR |
| class_assignments with hours by class, two or more reported classes | DIVISION-OF-PAYROLL. With no records, the highest rated class takes all pay (F4) |
| an endorsement that replaces one class with another, and a duty with a period that names new construction | The class of each pay entry follows the date of the entry. One finding for each run of entries in one class |

Where a rule finds no class (no governing class exists, say), the worker stays in the class the insured reports and the rule raises a review item.
"""
import datetime as dt
from decimal import Decimal as D
from types import SimpleNamespace
import evaluate as EV
import rules_class as RC
from evaluate import Ctx, split, shares
from money import m
from engine.reader import val, dec

# The duties each rule reads are named in the rules (rules_class.py). The engine routes a duty to the rule that names it.
EXCLUSION_ACTIVITIES = set(RC.EXCLUSION_OPERATIONS)
INCLUSION_ACTIVITIES = set(RC.INCLUSION_OPERATIONS) | {RC.NEW_CONSTRUCTION}
STANDARD_ROLES = set(RC.STANDARD_ROLES)
MISC_ACTIVITY = RC.MISCELLANEOUS_ACTIVITY


def _first(sh): return sorted(shares(sh))[0]


class ClassificationMixin:

    # ---------------- facts
    def classification_spec(self):
        """Facts the stages of the key read from the case specification, read here from the payload: the receipts that decide a store's class."""
        out = {}
        ops = self.pl.p.get('operations') or {}
        rec = ops.get('mercantile_receipts') or []
        if rec and all(dec(r['amount']) is not None for r in rec):
            out['mercantile'] = {'state': self.pl.state, 'receipts': [{'merchandise_type': val(r['merchandise_type']), 'wholesale': bool(val(r['wholesale'])), 'amount': str(dec(r['amount']))} for r in rec]}
        return out

    def result(self, date_check=None):
        self.spec.update(self.classification_spec())
        return super().result(date_check)

    def run_stage(self, kind, ctx, only=None, skip=(), **given):
        if kind == 'outcome':
            # a classification rule that could not assign a class left a review item. The audit goes to an auditor
            cat = self.engine.cat.records
            if any(any(i['item_id'].startswith(f'RV-{rid}-') for rid, r in cat.items() if r['kind'] == 'classification') for i in ctx.acc['review_items']): ctx.vars['class_review'] = True
        super().run_stage(kind, ctx, only=only, skip=skip, **given)

    # ---------------- helpers on one worker
    def _entries(self, w):
        """The pay entries of a worker inside the policy period that count as payroll: (component, state, class, amount, start, end, rated). Tips and pay another record shows are not in the checks."""
        pl = self.pl; out = []; nf = self.named_from.get(w['entity_id'])
        for c in w['pay_components']:
            s, e = dt.date.fromisoformat(c['period_start']), dt.date.fromisoformat(c['period_end'])
            if s < pl.start or e > pl.end: continue
            amt = dec(c['amount'])
            if amt is None or c['component'] == 'tips' or val(c.get('in_payroll_records')) is False: continue
            rated = w['entity_id'] in self.named and not (nf and e < nf)
            out.append((c['component'], c['state'], c['class_code'], amt, s, e, rated))
        return out

    def _otp(self, w):
        """The overtime premium the audit removes from the worker's pay, by pay entry: (state, class, amount, start date, end date). The premium of overtime shown separately is removed where the state excludes it."""
        out = []
        for comp, s_, c_, amt, s, e, rated in self._entries(w):
            if comp == 'overtime_premium' and rated and self.pack.one('payroll_rules', self.as_of, state=s_, rule_id='overtime_premium_excluded')['value'] == 'true': out.append((s_, c_, amt, s, e))
        return out

    def _gross(self, w):
        """The gross pay of the checks of the worker in the policy period, before any exclusion: what the key's rules read as the worker's pay."""
        return m(sum((x[3] for x in self._entries(w) if x[6]), D(0)))

    def _location(self, w):
        """The location of a worker: the one the payload gives, else the one location of the policy."""
        v = val(w.get('location_id')) if w.get('location_id') else None
        if v: return v
        locs = self.pl.p['policy'].get('locations') or []
        return locs[0]['location_id'] if len(locs) == 1 else ''

    def _hours_by_class(self, w):
        """Hours the payload shows for the worker in each class, over the policy period, from the class assignments that carry hours and a period."""
        out = {}
        for a in w.get('class_assignments', []):
            h = dec(a.get('hours'))
            if h is None or not a.get('period_start'): continue
            s, e = dt.date.fromisoformat(a['period_start']), dt.date.fromisoformat(a['period_end'])
            if s < self.pl.start or e > self.pl.end: continue
            c = val(a['class_code']); out[c] = out.get(c, D(0)) + h
        return out

    def _is_exception(self, st, code):
        rows = self.pack.lookup('class_codes', self.as_of, state=st, class_code=code)
        return bool(rows and rows[0]['standard_exception'])

    def _kind(self, w):
        """How the payload says the worker's class is set: 'exclusion', 'inclusion', 'standard', 'miscellaneous', or None. A duty with a period is dated work and is read with the dates."""
        for d in w.get('duties') or []:
            if d.get('period_start'): continue
            act, role = val(d.get('activity')), val(d.get('role'))
            if role in STANDARD_ROLES: return 'standard', d
            if act in EXCLUSION_ACTIVITIES: return 'exclusion', d
            if act in INCLUSION_ACTIVITIES: return 'inclusion', d
            if act == MISC_ACTIVITY: return 'miscellaneous', d
        return None, None

    def _found(self, rid, **given):
        one = Ctx(self, {}, {}, {})
        with self.engine.quiet(): self.engine.run(rid, one, **given)
        return next((a['class_code'] for a in one.acc['adjustments'] if a['amount'] > 0), None)

    def _class_dict(self, insured, audited, finding, rule, checks=None, missing=None, periods=None):
        d = {'insured': insured, 'audited': audited, 'finding': finding, 'rule': rule, 'checks': checks or [], 'missing_signals': missing or []}
        if periods: d['audited_periods'] = periods
        return d

    def _location_payroll(self, loc, st, skip_wid):
        """The payroll of the other workers of a location by class, as GOVERNING-CLASS-ASSIGNMENT reads it. A worker whose class a rule sets from duties does not count."""
        pay = {}
        for q in self.pl.p['workers']:
            if q['worker_id'] == skip_wid or q['entity_id'] not in self.named or self._location(q) != loc: continue
            if self._kind(q)[0] or self._exception_fails(q)[0]: continue
            ents = [x for x in self._entries(q) if x[6] and x[1] == st]
            amt = m(sum((x[3] for x in ents), D(0)))
            by = {}
            for x in ents: by[x[2]] = by.get(x[2], D(0)) + x[3]
            tot = sum(by.values(), D(0))
            if not tot: continue
            sh = {c: (v / tot) for c, v in by.items()}
            for c, s_ in sh.items(): pay[c] = pay.get(c, D(0)) + m(amt * s_)
        return pay

    def _exception_fails(self, w):
        """True with the reason where a worker reported in a standard exception class does field work, or has no separate work area, so the exception does not hold."""
        es = w.get('exception_support')
        if not es: return False, None
        code = val(es['class_code'])
        if val(es['field_duties']) is True: return True, 'field duties'
        if val(es.get('separated_work_area')) is False: return True, 'no separate work area'
        return False, None

    def _records(self, w):
        ds = w.get('division_support')
        return None if not ds else val(ds['records_by_class'])

    # ---------------- the contract
    def classify_worker(self, w, parts, person, work):
        """Sets the audited class of one worker. See the module text."""
        rated = {k: v for k, v in parts.items() if k[2]}
        if not rated: return parts, person
        wid = w['worker_id']; ent = w['entity_id']
        states = sorted({k[0] for k in rated})
        if len(states) != 1: return parts, person            # a worker paid in several states keeps the class of each state's pay entries
        st = states[0]
        by_class = {}
        for (s_, c_, r_), v in rated.items(): by_class[c_] = by_class.get(c_, D(0)) + v
        total = sum(by_class.values(), D(0))
        if not total: return parts, person
        reported = sorted(by_class)
        ins = reported[0] if len(reported) == 1 else {c: (by_class[c] / total).quantize(D('0.01')) for c in reported}
        person['class'] = self._class_dict(ins, ins, 'F3', 'Classification')
        hours = self._hours_by_class(w)
        kind, duty = self._kind(w)

        def move(new_shares, finding, rule, checks=None, missing=None):
            """Puts the worker's rated payroll in the classes of new_shares (a code or a mapping of codes to shares) and records the reclassification for the finding rule."""
            sh = shares(new_shares); parts2 = {k: v for k, v in parts.items() if not k[2]}
            parts2.update({(st, c, True): v for c, v in split(total, sh).items()})
            aud = new_shares if isinstance(new_shares, str) else {c: float(s) for c, s in sh.items()}
            p2 = dict(person, **{'class': self._class_dict(ins, aud, finding, rule, checks, missing)})
            if shares(ins) != sh: work['reclass'].append((p2, total, shares(ins), sh, None))
            otp = sum((x[2] for x in self._otp(w)), D(0))
            if otp: p2['ot_by'] = {(st, c): v for c, v in split(otp, sh).items()}      # the overtime premium follows the pay into the audited classes, split as the key splits it
            return parts2, p2

        def move_amounts(new_amounts, finding, rule, checks=None, missing=None):
            """The same as move, for a rule that gives the amount in each class: the shares are the amounts as fractions of the pay."""
            sh = {c: a / total for c, a in sorted(new_amounts.items()) if a}
            return move(next(iter(sh)) if len(sh) == 1 else sh, finding, rule, checks, missing)

        def divided(item, finding, rule, checks=None, missing=None):
            """Runs DIVISION-OF-PAYROLL on one worker. The item stays in the work for the result, so the rule runs there with its trace and its review items."""
            one = Ctx(self, {}, {}, {})
            with self.engine.quiet(): self.engine.run('DIVISION-OF-PAYROLL', one, employees=[item])
            work.setdefault('division', []).append(item)
            if one.acc['review_items']: return parts, person        # the rule could not divide the pay and raises a review item with the work above
            new = dict(by_class)
            for adj in one.acc['adjustments']: new[adj['class_code']] = new.get(adj['class_code'], D(0)) + adj['amount']
            return move_amounts(new, finding, rule, checks, missing)

        # ---- duties that name an activity or a role
        if kind in ('exclusion', 'inclusion', 'standard', 'miscellaneous'):
            first = reported[0]; gross = self._gross(w)
            if kind == 'standard':
                item = {'employee_id': wid, 'state': st, 'role': val(duty['role']), 'amount': gross, 'current_class': first, 'records_support': True}
                code = self._found('STANDARD-EXCEPTION-8748-DRAFTING', employees=[item])
                if code: work.setdefault('standard', []).append(item); return move(code, 'F3', 'Standard exception')
            elif kind in ('exclusion', 'inclusion'):
                item = {'state': st, 'operation': val(duty['activity']), 'amount': gross, 'current_class': first, 'basic_class': val(duty['basic_class']),
                        **({'separate_class': val(duty['separate_class'])} if duty.get('separate_class') else {}), **({'construction_class': val(duty['construction_class'])} if duty.get('construction_class') else {})}
                rid, key = ('GENERAL-EXCLUSIONS', 'exclusion') if kind == 'exclusion' else ('GENERAL-INCLUSION-EXCLUSION', 'inclusion')
                code = self._found(rid, operations=[item])
                if code: work.setdefault(key, []).append(item); return move(code, 'F3', 'General exclusion' if kind == 'exclusion' else 'General inclusion')
            else:
                return self._governing(w, person, parts, total, st, ins, reported, gross, work, 'F3', 'Miscellaneous employee', move)
            return parts, person

        # ---- a standard exception class that does not hold
        fails, why = self._exception_fails(w)
        if fails and len(reported) == 1 and self._is_exception(st, reported[0]):
            records = self._records(w)
            if not records:
                loc = self._location(w); es = w['exception_support']
                item = {'employee_id': wid, 'state': st, 'class_code': reported[0], 'field_duties': val(es['field_duties']), 'separate_work_area': val(es.get('separated_work_area')), 'time_records': False,
                        'pay': self._gross(w), 'location': loc or 'location', 'location_classes': [{'class_code': c, 'payroll': v} for c, v in sorted(self._location_payroll(loc, st, wid).items())]}
                code = self._found('STANDARD-EXCEPTION-FIELD-DUTIES', employees=[item])
                work.setdefault('field_duties', []).append(item)
                if not code: return parts, person        # no governing class: the worker keeps the reported class and the rule raises the review item
                return move(code, 'F4', '1-B-2-a Standard exception, clerical',
                            [{'check': 'time records by task searched', 'result': 'failed'}], [{'field': f'workers[{wid}].division_support.records_by_class', 'who_supplies': 'insured'}])

        # ---- hours by class
        if len(hours) > 1 or (len(hours) == 1 and set(hours) != set(reported)):
            records = self._records(w)
            if len(reported) == 1 and set(hours) - set(reported) and records:
                item = {'employee_id': wid, 'state': st, 'pay': self._gross(w), 'hours': {c: float(h) for c, h in hours.items()}, 'reported_class': reported[0], 'time_records': True,
                        'business': 'construction' if self._industry(st, reported[0]) == 'Contracting' else None}
                one = Ctx(self, {}, {}, {})
                with self.engine.quiet(): self.engine.run('INTERCHANGE-OF-LABOR', one, employees=[item])
                parts_ = {}
                for adj in one.acc['adjustments']:
                    if adj['amount'] > 0: parts_[adj['class_code']] = parts_.get(adj['class_code'], D(0)) + adj['amount']
                if parts_:
                    rest = item['pay'] - sum(parts_.values(), D(0))
                    if rest > 0: parts_[reported[0]] = parts_.get(reported[0], D(0)) + rest
                    new = {c: (v / item['pay']).quantize(D('0.000001')) for c, v in sorted(parts_.items())}
                    work.setdefault('interchange', []).append(item)
                    return move(new, 'F3', 'Interchange of labor: pay split by the hours in each class')
            elif len(reported) > 1 and records:
                item = {'employee_id': wid, 'state': st, 'reported_pay': dict(by_class), 'hours': {c: float(hours.get(c, D(0))) for c in reported}, 'time_records': True}
                if sum(hours.get(c, D(0)) for c in reported):
                    return divided(item, 'F3', 'Division of payroll', [{'check': 'time records by task', 'result': 'passed'}])

        # ---- reported in several classes with no time records: all pay goes to the highest rated class
        if len(reported) > 1 and self._records(w) is False:
            item = {'employee_id': wid, 'state': st, 'reported_pay': dict(by_class), 'hours': {}, 'time_records': False}
            return divided(item, 'F4', 'Division of payroll', [{'check': 'time records by task searched', 'result': 'failed', 'note': 'No records divide hours between the classes'}],
                           [{'field': f'workers[{wid}].division_support.records_by_class', 'who_supplies': 'insured'}])

        # ---- classes that change with the date: an endorsement that replaces a class, and dated new construction
        dated = self._dated_classes(w, st, reported, work, person, ins)
        if dated is not None: return dated(parts)
        return parts, person

    # ---------------- governing class
    def _governing(self, w, person, parts, total, st, ins, reported, gross, work, finding, rule, move, checks=None, missing=None):
        loc = self._location(w); pay = self._location_payroll(loc, st, w['worker_id'])
        key = (st, loc)
        groups = work.setdefault('_gov', {})
        item = groups.get(key)
        if item is None:
            item = {'state': st, 'location': loc or 'location', 'classes': [{'class_code': c, 'payroll': v} for c, v in sorted(pay.items())], 'miscellaneous': []}
            groups[key] = item; work.setdefault('governing', []).append(item)
        item['miscellaneous'].append({'reported_class': reported[0], 'amount': gross})
        one = {'state': st, 'location': item['location'], 'classes': item['classes'], 'miscellaneous': [{'reported_class': reported[0], 'amount': gross}]}
        code = self._found('GOVERNING-CLASS-ASSIGNMENT', locations=[one])
        if not code: return parts, person                    # no governing class: the worker keeps the reported class and the rule raises the review item
        return move(code, finding, rule, checks, missing)

    def _industry(self, st, code):
        rows = self.pack.lookup('class_codes', self.as_of, state=st, class_code=code)
        return rows[0]['industry_group'] if rows else None

    # ---------------- classes that follow dates
    def _dated_classes(self, w, st, reported, work, person, ins):
        """A change of class from the date an endorsement takes effect, and new construction by the insured's own staff on dated work. Returns a function that applies the change to the
        parts, or None where the payload shows neither."""
        change = None
        for e in self.pl.p['policy']['endorsements']:
            if e.get('class_from') and e.get('class_to') and val(e['class_from']) in reported:
                change = (dt.date.fromisoformat(val(e['effective_date'])), val(e['class_from']), val(e['class_to']))
        duties = [d for d in (w.get('duties') or []) if d.get('period_start') and val(d.get('activity')) == 'new_construction']
        if not change and not duties: return None
        entries = self._entries(w); st_rule = lambda s_, rid: self.pack.one('payroll_rules', self.as_of, state=s_, rule_id=rid)['value']

        def apply(parts):
            segs = {}; new = dict(parts); ot_by = {}
            for comp, s_, c_, amt, s, e, rated in entries:
                if not rated: continue
                if comp not in ('regular', 'overtime_straight', 'overtime_premium'): continue    # other components are priced by their own rule
                target, why = c_, None
                if change and c_ == change[1] and s >= change[0]: target, why = change[2], 'Classification after the change of operations'
                for d in duties:
                    if dt.date.fromisoformat(d['period_start']) <= s and e <= dt.date.fromisoformat(d['period_end']) and val(d.get('basic_class')) == target:
                        item = {'state': s_, 'operation': 'new_construction', 'amount': amt, 'current_class': target, 'basic_class': val(d['basic_class']), 'construction_class': val(d['construction_class'])}
                        code = self._found('GENERAL-INCLUSION-EXCLUSION', operations=[item])
                        if code: target, why = code, 'General inclusion and new construction: own staff building new construction are classified in the class of the work'; work.setdefault('inclusion', []).append(item)
                if comp == 'overtime_premium' and st_rule(s_, 'overtime_premium_excluded') == 'true':
                    ot_by[(s_, target)] = ot_by.get((s_, target), D(0)) + amt; continue          # removed from pay: it follows the entry into its class
                if target == c_: continue
                new[(s_, c_, True)] = new.get((s_, c_, True), D(0)) - amt; new[(s_, target, True)] = new.get((s_, target, True), D(0)) + amt
                g = segs.setdefault(target, {'amt': D(0), 'since': s, 'why': why}); g['amt'] += amt; g['since'] = min(g['since'], s)
            insd = {c: D(1) for c in [ins]} if isinstance(ins, str) else shares(ins)
            for target, g in sorted(segs.items()):
                p2 = dict(person, **{'class': self._class_dict(ins, ins, 'F3', g['why'], periods=[{'code': target, 'rule': g['why']}])})
                work['reclass'].append((p2, m(g['amt']), insd, {target: D(1)}, g['since']))      # the key merges reclass_periods into reclass at the end of exposure()
            new = {k: v for k, v in new.items() if v}
            return new, (dict(person, ot_by=ot_by) if ot_by else person)
        return apply
