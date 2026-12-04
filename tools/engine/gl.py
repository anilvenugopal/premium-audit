"""The general liability route: exposure from the payroll, sales ledger and subcontract cost in the payload.

Reads the payload and the reference pack only. Three things come from the payload where the answer key reads the case plan:
the policy class of each basis (the estimate rows), the coverage of a subcontractor for each payment (the certificate dates and the name it carries),
and the gaps in the sales records (the periods of the records received)."""
import os, csv, datetime as dt
from decimal import Decimal as D
from engine.evaluation import PayloadEvaluation, norm, Ctx
from engine.reader import val, dec, day
from evaluate import GLEvaluation
from money import m

HERE = os.path.dirname(os.path.abspath(__file__))
EXECUTIVE_TITLES = ('president', 'vice president', 'secretary', 'treasurer', 'chief executive', 'chief financial', 'chairman', 'chair')


def trade_class(text):
    """The class of a trade, from the words of the work. The longest keyword that the text contains decides. None when no keyword is found."""
    t = (text or '').lower(); best = None
    for r in csv.DictReader(open(os.path.join(HERE, 'data', 'gl_trade_keywords.csv'))):
        if r['keyword'] in t and (best is None or len(r['keyword']) > len(best[0])): best = (r['keyword'], r['class_code'])
    return best[1] if best else None


def quarter_of(d): return (d.year, (d.month - 1) // 3 + 1)


def quarter_span(y, q):
    s = dt.date(y, 3 * q - 2, 1); e = (dt.date(y + (q == 4), 1 if q == 4 else 3 * q + 1, 1)) - dt.timedelta(days=1)
    return s, e


class GLPayloadEvaluation(PayloadEvaluation, GLEvaluation):
    line = 'GL'

    def __init__(self, pl, profile=None, decisions=None):
        super().__init__(pl, profile, decisions)
        self.pending_review = []
        self.sales_gaps = self.find_sales_gaps()
        for i, (s, e, q) in enumerate(self.sales_gaps, start=1):
            self.case.register.append({'issue_id': f'ENG-S{i}', 'rule': 1, 'kind': 'missing', 'documents': [], 'fields': ['records.received'], 'record_type': 'sales_record', 'resolution': 'requested_record', 'affects_premium': True,
                                       'description': f'The sales records for {q} (from {s} to {e}) were not received'})
        if self.sales_gaps: self.spec['expected']['requests_block_completion'] = True
        self.missing_certificates = []

    def build_spec(self):
        spec = super().build_spec(); pol = self.pl.p['policy']
        n = sum(int(val(e.get('count')) or 1) for e in pol['endorsements'] if 'additional insured' in (val(e['detail']) or '').lower())
        if n: spec['policy']['additional_insureds'] = n
        spec['policy'].pop('endorsements', None); spec['policy']['endorsements'] = []
        classes = {c for (_, c) in self.estimates} if hasattr(self, 'estimates') else set()
        spec['gl_payroll'] = True   # the payroll definition of general liability applies to every payroll class
        gl = self.pl.p.get('gl') or {}; groups = {}
        for e in gl.get('sales_ledger') or []:
            if not e.get('class_code') or not val(e['class_code']): continue          # a line with no class belongs to the monthly ledger of the one gross sales class
            g = groups.setdefault((self.pl.state, val(e['class_code'])), {'state': self.pl.state, 'class_code': val(e['class_code']), 'lines': []})
            g['lines'].append(dict({'item': val(e['item']), 'amount': str(dec(e['amount']))}, **({'wholesale_value': str(dec(e['wholesale_value']))} if e.get('wholesale_value') and dec(e['wholesale_value']) is not None else {})))
        if groups: spec['gl_ledger'] = list(groups.values())
        spaces = {}
        for sp in gl.get('spaces') or []:
            a = spaces.setdefault((self.pl.state, val(sp['class_code'])), {'state': self.pl.state, 'class_code': val(sp['class_code']), 'spaces': []})
            a['spaces'].append(dict({'area': str(dec(sp['area']))}, **({'mechanical_area': str(dec(sp['mechanical_area']))} if sp.get('mechanical_area') and dec(sp['mechanical_area']) is not None else {})))
        if spaces: spec['gl_area'] = list(spaces.values())
        return spec

    # ---------------- gaps in the records of sales
    def find_sales_gaps(self):
        """For a policy rated on gross sales: the calendar quarters of the audit period that no sales record received covers. Each is a request for the record."""
        if not any(self.basis(c) == 'gross_sales' for (_, c) in self.estimates): return []
        cover = []
        for r in self.pl.p['records']['received']:
            if r['record_type'] in ('sales_record', 'sales_tax_return', 'general_ledger') and r.get('period_start') and r.get('period_end'):
                cover.append((day(r['period_start']), day(r['period_end'])))
        out = []; d = self.pl.start
        while d <= self.pl.end:
            y, q = quarter_of(d); qs, qe = quarter_span(y, q)
            lo, hi = max(qs, self.pl.start), min(qe, self.pl.end)
            days = [lo + dt.timedelta(days=i) for i in range((hi - lo).days + 1)]
            if not all(any(a <= x <= b for a, b in cover) for x in days): out.append((lo, hi, f'{y} Q{q}'))
            d = qe + dt.timedelta(days=1)
        return out

    # ---------------- exposure
    def exposure(self):
        pl, p = self.pl, self.pl.p
        aud, work = {}, {'uninsured': [], 'ot_premium': D(0), 'officer_cap': [], 'reclass': []}
        if self.sales_gaps:
            # Records the audit depends on are missing, so no exposure can be audited. The exposure stays at the estimate and the premium at the deposit.
            return dict(self.estimates), {}, work
        for item in self.payroll_items():
            aud[(item['state'], item['class_code'])] = aud.get((item['state'], item['class_code']), D(0)) + self.gl_payroll_amount_of(item)
        sales = self.gross_sales()
        if sales is not None: aud[sales[0]] = aud.get(sales[0], D(0)) + sales[1]
        self.add_subcontract_cost(aud, work)
        self.add_gl_groups(aud, work)
        return {k: m(v) for k, v in aud.items() if v}, {}, work

    def carrier_rule(self, rule_id):
        return self.pack.one('gl_carrier_rules', self.as_of, carrier=self.carrier, rule_id=rule_id)['value']

    def payroll_items(self):
        """One item for each worker of a named insured and each payroll class the worker's pay is in: the gross pay, the overtime premium shown separately and the kind of worker."""
        pl, p = self.pl, self.pl.p; clerical = self.carrier_rule('clerical_payroll_rated') == 'true'; offs = self.officers(); out = []
        for w in p['workers']:
            if w['entity_id'] not in self.named: continue
            by = {}
            for c in w['pay_components']:
                s, e = day(c['period_start']), day(c['period_end'])
                if s < pl.start or e > pl.end: continue
                st, cls, amt, comp = c['state'], c['class_code'], dec(c['amount']), c['component']
                if amt is None: continue
                g = by.setdefault((st, cls), {'gross': D(0), 'ot': D(0)}); g['gross'] += amt
                if comp == 'overtime_premium': g['ot'] += amt
            off = offs.get(w['worker_id'])
            title = (val(off.get('title')) or '').lower() if off else ''
            kind = 'executive_officer' if off is not None and any(title.startswith(t) for t in EXECUTIVE_TITLES) else 'employee'
            for (st, cls), g in by.items():
                if cls is None and not clerical: continue
                if cls is None or self.basis(cls) != 'payroll': continue
                item = {'state': st, 'class_code': cls, 'kind': kind, 'gross': g['gross'], 'overtime_premium': g['ot']}
                if off is not None and off.get('weeks_served') and val(off['weeks_served']) is not None: item['weeks_served'] = val(off['weeks_served'])
                out.append(item)
        return out

    def gl_payroll_amount_of(self, item):
        one = Ctx(self, {}, {}, {})
        with self.engine.quiet(): self.engine.run('GL-PAYROLL-DEFINITION', one, payroll=[{k: v for k, v in item.items() if k not in ('state', 'class_code')}])
        return one.acc['gl_payroll'][-1]['payroll']

    def gl_payroll_items(self):
        items = [{k: v for k, v in i.items() if k not in ('state', 'class_code')} for i in self.payroll_items()]
        return items or None

    def sales_class(self):
        """The class the policy rates on gross sales: the one estimate row of that basis."""
        rows = [k for k in self.estimates if self.basis(k[1]) == 'gross_sales']
        return rows[0] if len(rows) == 1 else None

    def gross_sales(self):
        """Gross sales from the ledger lines, month by month. The base is the lines the journal total of receipts counts. A line the Rule 24 table deducts (sales tax, returns) is taken off it,
        counted in the journal or not. Intercompany sales are in the journal total and are taken off where the carrier rule excludes them."""
        led = [e for e in (self.pl.p.get('gl', {}).get('sales_ledger') or []) if not (e.get('class_code') and val(e['class_code']))]
        if not led: return None
        key = self.sales_class()
        if key is None: return None
        excl = self.carrier_rule('intercompany_sales_between_named_insureds') == 'exclude'
        table = self.pack.lookup('gl_sales_items', self.as_of, state='ALL'); total = D(0)
        for e in led:
            if e.get('class_code') and val(e['class_code']): continue
            if not (self.pl.start <= dt.date.fromisoformat(e['month'] + '-01') <= self.pl.end): continue
            item = val(e['item']); amt = dec(e['amount'])
            row = next((r for r in table if r['item'] == item or r['item'].startswith(item)), None)
            if row is None: self.pending_review.append(f'RV-GL-ITEM-{norm(item)[:24]}'); continue
            if val(e.get('include')): total += amt                                        # the journal total of receipts counts the line
            if not row['include']: total -= amt                                           # Rule 24 takes the line off gross sales (sales tax, returns)
            elif item.startswith('Intercompany') and excl: total -= amt                    # the carrier rule takes intercompany sales off
        return key, total

    def add_subcontract_cost(self, aud, work):
        """Cost paid to a subcontractor with general liability for the work date goes to the total cost class. Cost paid to one without is rated under the class of the work performed."""
        pl, p = self.pl, self.pl.p
        total_class = next(((s, c) for (s, c) in self.estimates if self.basis(c) == 'total_cost'), None)
        work_of = {x['sub_id']: val(x.get('work_performed')) for x in (p.get('gl') or {}).get('subcontract_cost', [])}
        for s in p['subcontractors']:
            pays = [(day(x['payment_date']), dec(x['amount'])) for x in s['payments'] if pl.start <= day(x['payment_date']) <= pl.end]
            if not pays: continue
            name = val(s['legal_name']); covs = [c for c in s['coverage'] if val(c['coverage_type']) == 'general_liability']
            if not s['coverage']: self.certificate_missing(s, name)
            def covered(d):
                return any(norm(val(c['insured_name_on_certificate'])) == norm(name) and day(c['effective_date']) <= d <= day(c['expiration_date']) for c in covs)
            ins = sum((a for d, a in pays if covered(d)), D(0)); unins = sum((a for d, a in pays if not covered(d)), D(0))
            if ins and total_class: aud[total_class] = aud.get(total_class, D(0)) + ins
            if unins:
                trade = trade_class(work_of.get(s['sub_id']))
                if trade is None:
                    self.pending_review.append(f"RV-GL-TRADE-{s['sub_id']}"); continue
                st = total_class[0] if total_class else pl.state; aud[(st, trade)] = aud.get((st, trade), D(0)) + unins
                work['uninsured'].append(({'id': s['sub_id'], 'state': st, 'gl_trade_class': trade, 'total_cost_class': total_class[1] if total_class else None, 'legal_name': name,
                                           'checks': [{'check': 'general liability certificate for the work dates', 'result': 'failed', 'note': 'None among the records received' if not s['coverage'] else 'The certificate names a different company'}]}, unins, None))

    def certificate_missing(self, s, name):
        n = len([d for d in self.case.register if d['record_type'] == 'certificate_of_insurance']) + 1
        self.case.register.append({'issue_id': f'ENG-C{n}', 'rule': 1, 'kind': 'missing', 'documents': [], 'fields': [f"subcontractors[{s['sub_id']}].coverage"], 'record_type': 'certificate_of_insurance', 'resolution': 'requested_record',
                                   'affects_premium': True, 'description': f'No certificate for {name}'})

    def assemble(self, ctx):
        ctx.acc['review_items'] += [{'item_id': i, 'text': 'A ledger line or subcontractor trade is not in the tables, so its treatment needs a decision', 'who_confirms': 'auditor'} for i in self.pending_review]
        return super().assemble(ctx)
