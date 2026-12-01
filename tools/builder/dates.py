"""Dates for documents and facts, timelines of facts that change, and the date check made before any rule runs.

Release 2, work package 1. Four parts:

1. label_dates: the date, period and as-of date of each received document, found from the date fields printed on it
   and labelled, or from the period the case plan gives, with how each was found.
2. Dates(...).annotate: a validity on every value in the payload, by the basis list of the specification. A value read
   from a document takes the date printed with it, else the period printed on its document, else the document's date,
   else the sent date of its email, else it has no known period. A value read from a carrier system takes the date
   fields of that system record. A derived value takes the span of the values it is derived from.
3. build_timelines: dated statements about who holds an office, a company's name and its address, with the intervals
   each holds for and the statements that conflict.
4. date_check: sorts the facts the rules read against the audit period. It reads the payload alone.

A validity is {kind, from, to | as_of, basis, source?, note?}. from and to are the first and last day.
"""
import re, json, os, calendar, datetime as dt
from email.utils import parsedate_to_datetime

MONTHS = {n: i for i, n in enumerate(calendar.month_name) if n}
US = re.compile(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b')
LONG = re.compile(r'\b(' + '|'.join(MONTHS) + r') (\d{1,2}), (\d{4})\b')
ISO = re.compile(r'\b(\d{4})-(\d{2})-(\d{2})\b')
QTR = re.compile(r'\b(\d{4})[ -]Q([1-4])\b')
LOC_KEYS = ('page', 'box', 'sheet', 'cell', 'line', 'paragraph')

def parse_dates(raw):
    """Every calendar date in a printed text, in the order printed."""
    out = []
    for r, f in ((US, lambda m: dt.date(int(m[3]), int(m[1]), int(m[2]))), (LONG, lambda m: dt.date(int(m[3]), MONTHS[m[1]], int(m[2]))), (ISO, lambda m: dt.date(int(m[1]), int(m[2]), int(m[3])))):
        for mo in r.finditer(raw or ''):
            try: out.append((mo.start(), f(mo)))
            except ValueError: pass
    return [d for _, d in sorted(out)]

def quarter_span(q):
    y, n = int(q[:4]), int(q[-1]); s = dt.date(y, 3 * n - 2, 1)
    return s, dt.date(y + (n == 4), (3 * n) % 12 + 1, 1) - dt.timedelta(days=1)

def iso(d): return d.isoformat() if d else None
def add_months(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12); return dt.date(y, m + 1, min(d.day, calendar.monthrange(y, m + 1)[1]))

def field(lab, name): return next((f for f in lab['fields'] if f['field'] == name), None)
def location(lab, f):
    w = {'document_id': lab['document_id'], 'raw': f['raw']}
    for k in LOC_KEYS:
        if f.get(k) is not None: w[k] = f[k]
    if lab.get('attachment'): w['attachment'] = lab['attachment']
    return w

# ---------------------------------------------------------------- 1. dates of each document
# Where the plan gives the quarter, the year or the span, and which printed field repeats it.
QUARTER_PLAN = {'irs_941': 'quarter', 'state_ui_wage_report': 'quarter_end', 'payroll_summary_pdf': None, 'payroll_journal_pdf': None}
YEAR_PLAN = {'irs_w3', 'irs_1099_set', 'irs_8027', 'tax_return_business', 'trial_balance_xlsx', 'vendor_detail_csv'}
SPAN_PLAN = {'payroll_register_xlsx', 'dispatch_summary'}
PERIOD_FIELD = {'policy_information_page': ('policy_period', True), 'voluntary_audit_form': ('policy_period', True), 'gl_declarations': ('policy_period', True), 'business_license': ('license_period', False)}
DATE_FIELD = {'business_registration': 'filed_date', 'certificate_of_insurance': 'issue_date', 'irs_w9': 'w9_date', 'apprentice_agreement': 'signed_date', 'cancellation_notice': 'notice_date',
              'return_receipt': 'delivery_date', 'first_report_of_injury': 'prepared_date', 'carrier_snapshot': 'mcs150_date', 'license_record': 'license_issued'}
ROW_FIELDS = re.compile(r'^(row\[\]\.(date|week_ending|period|quarter)|row\[\]\[\]\.(date|quarter)|quarter)$')

def _unbracket(n): return re.sub(r'\[[^\]]*\]', '[]', n)

def label_dates(doc, lab, plan_by_key, labs_by_key):
    """The dates of one received document. Returns the record kept in the label under 'dates'."""
    t = doc['type']; out = {'where': {}}
    def printed(name):
        f = field(lab, name); return (f, parse_dates(f['raw'])) if f else (None, [])
    def set_period(s, e, basis, at=None, note=None):
        out.update(period_start=iso(s), period_end=iso(e), period_basis=basis)
        if at: out['where']['period'] = location(lab, at)
        if note: out['period_note'] = note
    def set_date(d, basis, at=None, kind='document_date'):
        out.update({kind: iso(d), 'as_of_date': iso(d), 'date_basis': basis})
        if at: out['where']['date'] = location(lab, at)
    q = doc.get('quarter')
    if t in QUARTER_PLAN and q:
        s, e = quarter_span(q); name = QUARTER_PLAN[t]; f = field(lab, name) if name else None
        if f and t == 'irs_941' and f['raw'].strip() == q[-1]: set_period(s, e, 'printed', f)
        elif f and t == 'state_ui_wage_report' and parse_dates(f['raw']) == [e]: set_period(s, e, 'printed', f)
        else: set_period(s, e, 'document_period')
    elif t in YEAR_PLAN and doc.get('year'):
        ys = [int(y) for y in re.findall(r'\d{4}', str(doc['year']))]; set_period(dt.date(min(ys), 1, 1), dt.date(max(ys), 12, 31), 'document_period')
    elif t in SPAN_PLAN and doc.get('from'): set_period(dt.date.fromisoformat(doc['from']), dt.date.fromisoformat(doc['to']), 'document_period')
    elif t in PERIOD_FIELD and printed(PERIOD_FIELD[t][0])[0]:
        f, ds = printed(PERIOD_FIELD[t][0])
        if len(ds) >= 2: set_period(ds[0], ds[1] - dt.timedelta(days=1) if PERIOD_FIELD[t][1] else ds[1], 'printed', f)
    if t in DATE_FIELD and printed(DATE_FIELD[t])[1]:
        f, ds = printed(DATE_FIELD[t]); set_date(ds[0], 'printed', f)
    elif t == 'email_eml' and field(lab, 'email_date'):
        f = field(lab, 'email_date')
        try: set_date(parsedate_to_datetime(f['raw']).date(), 'message_date', f)
        except (TypeError, ValueError): pass
    if 'period_start' not in out and 'document_date' not in out:
        # a header line that prints the period, such as "Policy GL-NY-7718203     Period 06/01/2025 - 06/01/2026"
        for f in lab['fields']:
            mo = re.search(r'(?i)\bperiod:?\s+(\d{1,2}/\d{1,2}/\d{4})\s*(?:-|to)\s*(\d{1,2}/\d{1,2}/\d{4})', f['raw'])
            if mo:
                s0, e0 = parse_dates(mo[1])[0], parse_dates(mo[2])[0]
                set_period(s0, e0 - dt.timedelta(days=1) if (e0.month, e0.day) == (s0.month, s0.day) and e0 > s0 else e0, 'printed', f); break
    if 'period_start' not in out and 'document_date' not in out:
        # any other record with a labelled date of its own
        for name in sorted(set(DATE_FIELD.values()) | {'notice_date', 'issued_date', 'signed_date', 'date'}):
            f, ds = printed(name)
            if ds: set_date(ds[0], 'printed', f); break
    if 'period_start' not in out and 'document_date' not in out:
        # a letter or note: a Sent or Date line, or a line that is only a date
        for f in sorted((f for f in lab['fields'] if re.fullmatch(r'para\[\d+\]', f['field'])), key=lambda f: int(re.findall(r'\d+', f['field'])[0]))[:12]:
            mo = re.match(r'(?i)(sent|date):\s*(.*)', f['raw'].strip()); ds = parse_dates(mo[2]) if mo else (parse_dates(f['raw']) if len(f['raw'].strip()) < 24 else [])
            if ds: set_date(ds[0], 'message_date' if mo else 'printed', f); break
    if 'period_start' not in out and 'document_date' not in out:
        # a table whose rows carry their own dates: the span of those dates
        ds, at = [], None
        for f in lab['fields']:
            if ROW_FIELDS.match(_unbracket(f['field'])):
                at = at or f; qs = QTR.findall(f['raw'])
                ds += [d for y, n in qs for d in quarter_span(f'{y}-Q{n}')] if qs else parse_dates(f['raw'])
        if ds: set_period(min(ds), max(ds), 'inferred', None, 'The span of the dates printed in its rows')
    if 'period_start' not in out and 'document_date' not in out and doc.get('in_email') in labs_by_key:
        em = labs_by_key[doc['in_email']].get('dates') or {}
        if em.get('document_date'): out.update(document_date=em['document_date'], as_of_date=em['document_date'], date_basis='message_date', where=dict(out['where'], date=em['where'].get('date')))
    out.setdefault('date_basis', out.get('period_basis') or 'received_date')
    return {k: v for k, v in out.items() if v not in (None, {})}

def annotate_labels(case):
    """Adds 'dates' to every label. Runs after the boxes of treated files have been moved, so each printed date is located where it ended up."""
    plan = {d['key']: d for d in case.spec['documents']}
    by_key = {l['document_key']: l for l in case.labels}
    # emails first, so an attachment can take its email's date
    order = sorted(case.labels, key=lambda l: plan.get(re.sub(r'-(copy|941x)$', '', l['document_key']), {}).get('in_email') is not None)
    for lab in order:
        k = lab['document_key']; base = re.sub(r'-(copy|941x)$', '', k); doc = dict(plan.get(base, {'type': 'other', 'key': k}))
        if k.endswith('-941x'): doc.update(type='irs_941x', quarter=plan[base].get('quarter'))
        if k.endswith('-941x') and doc.get('quarter'):
            s, e = quarter_span(doc['quarter']); lab['dates'] = {'period_start': iso(s), 'period_end': iso(e), 'period_basis': 'document_period', 'date_basis': 'document_period', 'where': {}}
        else: lab['dates'] = label_dates(doc, lab, plan, by_key)

# ---------------------------------------------------------------- 2. validity of each value
def _v(kind, basis, frm=None, to=None, as_of=None, source=None, note=None):
    v = {'kind': kind, 'basis': basis}
    if kind == 'period': v.update({'from': iso(frm), 'to': iso(to)})
    elif kind == 'as_of': v['as_of'] = iso(as_of)
    if source: v['source'] = source
    if note: v['note'] = note
    return v

class Dates:
    def __init__(self, case):
        self.case = case; self.labs = {l['document_id']: l for l in case.labels}; self.by_loc = {}
        for l in case.labels:
            for f in l['fields']: self.by_loc[self._key(l['document_id'], f)] = (l, f)
        d = os.path.join(case.dir, 'systems'); rd = lambda n: json.load(open(os.path.join(d, n))) if os.path.exists(os.path.join(d, n)) else {}
        self.policy = rd('policy.json').get('policy', {}).get('periods', [{}])[0]; self.billing = rd('billing.json'); self.workflow = rd('audit_workflow.json')
        self.prior = rd('prior_audit.json'); self.claims = {c['claim_id']: c for c in case.truth.claims}

    @staticmethod
    def _key(doc, f): return (doc, f.get('page'), tuple(f['box']) if f.get('box') else None, f.get('sheet'), f.get('cell'), f.get('line'), f.get('paragraph'))

    def doc_valid(self, lab):
        d = lab.get('dates') or {}
        if d.get('period_start'):
            b = d['period_basis']; src = d.get('where', {}).get('period') if b == 'printed' else None
            return _v('period', b, dt.date.fromisoformat(d['period_start']), dt.date.fromisoformat(d['period_end']), source=src, note=d.get('period_note'))
        if d.get('document_date'):
            b = d['date_basis']
            return _v('as_of', b, as_of=dt.date.fromisoformat(d['document_date']), source=d.get('where', {}).get('date') if b == 'printed' else None)
        return _v('unknown', 'received_date')

    def fact_valid(self, lab, f):
        """A value read from one printed field: the date printed in its own row, else its document's validity."""
        n = f['field']; mo = re.match(r'^((?:row|payment)\[[^\]]*\](?:\[[^\]]*\])?)(?:\.(.+))?$', n)
        if mo:
            for col in ('date', 'week_ending', 'period'):
                g = field(lab, f'{mo[1]}.{col}')
                if g:
                    ds = parse_dates(g['raw'])
                    if len(ds) == 1: return _v('period', 'printed', ds[0], ds[0], source=location(lab, g))
                    if len(ds) >= 2: return _v('period', 'printed', ds[0], ds[1], source=location(lab, g))
        mo = re.match(r'^quarter_total_\w+\[(\d{4}-Q\d)\]$', n)
        if mo:
            s, e = quarter_span(mo[1]); return _v('period', 'inferred', s, e, note='The quarter named in the field')
        return self.doc_valid(lab)

    def part_valid(self, part):
        hit = self.by_loc.get(self._key(part['document_id'], part))
        if hit: return self.fact_valid(*hit)
        lab = self.labs.get(part['document_id']); return self.doc_valid(lab) if lab else None

    def system_valid(self, src, env):
        f, rid, val = src.get('system_file', ''), src.get('record_id', ''), env.get('value')
        pol = self.policy
        if f.endswith('policy.json'):
            if pol: return _v('period', 'system_record', dt.date.fromisoformat(pol['effective_date']), dt.date.fromisoformat(pol['expiration_date']) - dt.timedelta(days=1))
        elif f.endswith('billing.json'):
            if rid == 'INV-1': return _v('as_of', 'system_record', as_of=dt.date.fromisoformat(pol['effective_date']))
            for r in self.billing.get('interim_adjustments', []):
                if r['adjustment_id'] == rid: return _v('period', 'system_record', dt.date.fromisoformat(r['period_start']), dt.date.fromisoformat(r['period_end']))
            mo = re.match(r'MR-(\d{4})-(\d{2})', rid)
            if mo: s = dt.date(int(mo[1]), int(mo[2]), 1); return _v('period', 'system_record', s, add_months(s, 1) - dt.timedelta(days=1))
        elif f.endswith('audit_workflow.json'):
            if isinstance(val, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', val): return _v('as_of', 'system_record', as_of=dt.date.fromisoformat(val))
            mo = re.match(r'AT(\d+)', rid); at = self.workflow.get('attempts', [])
            if mo and int(mo[1]) < len(at): return _v('as_of', 'system_record', as_of=dt.date.fromisoformat(at[int(mo[1])]['attempt_date']))
            if rid == 'RQ' and self.workflow.get('requested_date'): return _v('as_of', 'system_record', as_of=dt.date.fromisoformat(self.workflow['requested_date']))
        elif f.endswith('claims.csv'):
            c = self.claims.get(rid)
            if c: return _v('as_of', 'system_record', as_of=dt.date.fromisoformat(str(c['date_of_loss'])))
        elif f.endswith('prior_audit.json'):
            if self.prior.get('period_start'): return _v('period', 'system_record', dt.date.fromisoformat(self.prior['period_start']), dt.date.fromisoformat(self.prior['period_end']) - dt.timedelta(days=1))
        return _v('unknown', 'system_record', note='The system record carries no date')

    @staticmethod
    def combine(vs, note):
        """A derived value takes the span of the values it is derived from. None when none of them is dated."""
        vs = [v for v in vs if v]
        if not vs: return None
        if all(v == vs[0] for v in vs): return vs[0]
        if any(v['kind'] == 'unknown' for v in vs): return _v('unknown', 'inferred', note=note)
        lo = min(dt.date.fromisoformat(v.get('from') or v['as_of']) for v in vs); hi = max(dt.date.fromisoformat(v.get('to') or v['as_of']) for v in vs)
        return _v('period', 'inferred', lo, hi, note=note)

    def env_valid(self, env):
        if env.get('status') != 'stated' or not env.get('source'): return None
        s = env['source']; sc = s.get('source_class')
        if sc == 'document':
            parts = s.get('parts')
            if parts: return self.combine([self.part_valid(p) for p in parts], f'The span of the {len(parts)} printed values it is built from')
            if any(s.get(k) is not None for k in LOC_KEYS):
                hit = self.by_loc.get(self._key(s['document_id'], s))
                if hit: return self.fact_valid(*hit)
            lab = self.labs.get(s['document_id']); return self.doc_valid(lab) if lab else None
        if sc == 'derived':
            parts = s.get('parts') or []
            return self.combine([self.part_valid(p) for p in parts], f'The span of the {len(parts)} values it is derived from') if parts else None
        if sc in ('policy_system', 'billing_system', 'claims_system', 'audit_workflow', 'underwriting_system'): return self.system_valid(s, env)
        return None

    def annotate(self, payload):
        """Puts a validity on every value, the dates on every received document and a validity on every officer."""
        def walk(o):
            if isinstance(o, dict):
                if 'status' in o and 'raw' in o and 'confidence' in o and 'source' in o: o['valid'] = self.env_valid(o); return
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(payload)
        def dated(value, formula, at):
            """A date of a received record. Where the date is printed, the envelope cites the printed text. Where it comes from the case plan, it says so."""
            return {'status': 'stated', 'raw': None, 'value': value, 'confidence': None, 'source': {'source_class': 'derived', 'formula': formula, 'parts': [at] if at else []}, 'valid': None}
        for r in payload['records']['received']:
            lab = self.labs.get(r['document_id']); d = (lab or {}).get('dates') or {}; w = d.get('where', {})
            if d.get('period_start'):
                r['period_start'] = dated(d['period_start'], 'The first day of the period the record covers', w.get('period'))
                r['period_end'] = dated(d['period_end'], 'The last day of the period the record covers', w.get('period'))
            if d.get('document_date'): r['document_date'] = dated(d['document_date'], 'The date the record was issued or sent', w.get('date'))
            if d.get('as_of_date'): r['as_of_date'] = dated(d['as_of_date'], 'The date the record describes', w.get('date'))
            r['date_basis'] = d.get('date_basis', 'received_date')
        return payload


# ---------------------------------------------------------------- 3. timelines of facts that change
def _norm(v):
    if isinstance(v, dict): return json.dumps({k: _norm(x) for k, x in sorted(v.items())}, sort_keys=True)
    return re.sub(r'[^a-z0-9]', '', str(v).lower())

def _start(st):
    v = st['valid']; return dt.date.fromisoformat(v.get('from') or v['as_of'])
def _end(st):
    v = st['valid']; return dt.date.fromisoformat(v.get('to') or v['as_of'])

def _printed_date(dates, lab, x):
    """The validity of a declared statement: the date printed on the line the case names, else the date of the record that makes it."""
    g = field(lab, x['date_field']) if x.get('date_field') else None; ds = parse_dates(g['raw']) if g else []
    return _v('as_of', 'printed', as_of=ds[0], source=location(lab, g)) if ds else dates.doc_valid(lab)

def build_timelines(case, payload, dates, pack):
    """Timelines for who holds an office, a company's name and its address. Statements come from the registration
    records, from statements the case declares, and from the names and addresses in the payload. Intervals follow
    decision D5. Two statements that give different values for the same date are a conflict, and the earlier interval holds."""
    plan = {d['key']: d for d in case.spec['documents']}; first = next(iter(case.truth.entities))
    groups = {}
    def add(subject, attr, disc, value, valid, source, finding=None):
        if valid is None or valid['kind'] == 'unknown': return
        groups.setdefault((subject, attr, disc), []).append({'value': value, 'valid': valid, 'source': source, '_finding': finding})
    docsrc = lambda w: {'source_class': 'document', **{k: v for k, v in w.items() if k != 'raw'}}
    for lab in case.labels:
        d = plan.get(re.sub(r'-(copy|941x)$', '', lab['document_key']), {})
        if d.get('type') != 'business_registration': continue
        # the company the record is about: the one it names, else the case's first
        named = _norm((d.get('content') or {}).get('name', ''))
        ent = next((eid for eid, e in case.truth.entities.items() if named and _norm(e['name']) == named), d.get('entity', first)); dv = dates.doc_valid(lab)
        for f in lab['fields']:
            mo = re.fullmatch(r'officer\[(\d+)\]\.title', f['field']); nm = field(lab, f'officer[{mo[1]}].name') if mo else None
            if nm: add(ent, 'title', f['raw'].strip().lower(), {'title': f['raw'].strip(), 'holder': nm['raw'].strip()}, dv, docsrc(location(lab, f)))
    by_key = {l['document_key']: l for l in case.labels}
    for x in case.spec.get('timeline_statements', []):
        lab = by_key.get(x['doc'])
        if not lab: continue
        f = field(lab, x['field']); w = location(lab, f)
        # the statement is dated by the record that makes it, and cites the line that states it
        add(x['entity'], x['attribute'], x.get('title', '').lower(), {'title': x['title'], 'holder': x['holder']} if x['attribute'] == 'title' else x['value'],
            _printed_date(dates, lab, x), docsrc(w), x.get('finding'))
    for e in payload['records']['entities_in_records']:
        for a, env in [('legal_name', e['name'])] + [('address', x['address']) for x in e.get('addresses', [])]:
            if env.get('status') == 'stated': add(e['entity_id'], a, '', env['value'], env.get('valid'), env['source'])
    for e in payload['policy']['named_insureds']:
        for a, env in [('legal_name', e['name'])] + [('address', x['address']) for x in e.get('addresses', [])]:
            if env.get('status') == 'stated': add(e['entity_id'], a, '', env['value'], env.get('valid'), env['source'])
    maxm = int(pack.date_rule('as_of_statement_max_months', case.truth.period_start)); window = dt.timedelta(days=int(pack.date_rule('statement_conflict_window_days', case.truth.period_start)))
    out, held = [], {}
    for (subject, attr, disc), sts in sorted(groups.items(), key=lambda kv: kv[0]):
        sts = sorted(sts, key=lambda st: (_start(st), json.dumps(st['value'], sort_keys=True, default=str)))
        runs, conflicts = [], []
        for i, st in enumerate(sts):
            if runs and runs[-1]['key'] == _norm(st['value']): runs[-1]['idx'].append(i); runs[-1]['support_end'] = max(runs[-1]['support_end'], _end(st))
            elif runs and _start(st) - runs[-1]['last'] <= window:
                conflicts.append({'statements': [runs[-1]['idx'][-1], i], 'reason': f'The statements give different values within {window.days} days of each other. The earlier interval holds'}); continue
            else: runs.append({'key': _norm(st['value']), 'value': st['value'], 'from': _start(st), 'idx': [i], 'support_end': _end(st), 'last': _start(st)}); continue
            runs[-1]['last'] = _start(st)
        ivs = []
        for j, r in enumerate(runs):
            to = add_months(r['support_end'], maxm)
            if j + 1 < len(runs): to = min(to, runs[j + 1]['from'] - dt.timedelta(days=1))
            ivs.append({'value': r['value'], 'from': iso(r['from']), 'to': iso(to), 'statements': r['idx']})
        out.append({'subject': subject, 'attribute': attr, 'statements': [{k: v for k, v in st.items() if k != '_finding'} for st in sts], 'intervals': ivs, 'conflicts': conflicts})
        for c in conflicts: held[(len(out) - 1, tuple(c['statements']))] = sorted({sts[i]['_finding'] for i in c['statements'] if sts[i].get('_finding')})
    payload['timelines'] = out
    # an officer's period is the interval of the office they held
    names = {w['worker_id']: (w['name'].get('value') if w['name'].get('status') == 'stated' else None) for w in payload['workers']}
    for o in payload['officers']:
        nm = names.get(o.get('worker_id')) or (o.get('name') or {}).get('value'); title = (o.get('title') or {}).get('value')
        for t in out:
            if t['attribute'] != 'title': continue
            for iv in t['intervals']:
                if iv['value']['holder'] == nm and iv['value']['title'] == title and (t['subject'] == o.get('entity_id') or t['subject'] in (o.get('entity_id'), None) or not o.get('entity_id') or True):
                    o['valid'] = _v('period', 'inferred', dt.date.fromisoformat(iv['from']), dt.date.fromisoformat(iv['to']), note='The term of office from the dated statements about the office')
        if 'valid' not in o: o['valid'] = (o.get('title') or {}).get('valid')
    return out, held

# ---------------------------------------------------------------- 4. the date check
SCANNED = [('workers', ['pay_components', 'overtime'], ['amount', 'overtime_total']), ('subcontractors', ['payments'], ['amount']), ('payees_1099', None, ['amount']), ('casual_labor', None, ['amount']),
           ('leased_labor', ['invoices'], ['amount'])]

def _facts(payload):
    """Every value the premium rules read, with its path and the document it comes from."""
    def doc_of(env):
        s = env.get('source') or {}; return s.get('document_id') or next((p['document_id'] for p in s.get('parts', []) if p.get('document_id')), None)
    for sec, subs, cols in SCANNED:
        for i, item in enumerate(payload.get(sec, [])):
            rows = [(f'{sec}[{i}]', item)] if not subs else [(f'{sec}[{i}].{sub}[{j}]', r) for sub in subs for j, r in enumerate(item.get(sub, []))]
            for path, r in rows:
                for c in cols:
                    if c in r and isinstance(r[c], dict) and r[c].get('status') == 'stated': yield f'{path}.{c}', r[c], doc_of(r[c])
    for kind in ('payroll', 'sales'):
        for i, r in enumerate(payload['sources'].get(kind, [])):
            if r['amount'].get('status') == 'stated': yield f'sources.{kind}[{i}].amount', r['amount'], doc_of(r['amount'])
    for i, r in enumerate(payload.get('gl', {}).get('basis_amounts', [])): yield f'gl.basis_amounts[{i}].amount', r['amount'], doc_of(r['amount'])
    for i, r in enumerate(payload.get('gl', {}).get('subcontract_cost', [])): yield f'gl.subcontract_cost[{i}].amount', r['amount'], doc_of(r['amount'])

def date_check(payload, timelines, held=None):
    """Sorts the facts the rules read against the audit period, using only the payload's dates."""
    per = payload['policy']['period']; A = dt.date.fromisoformat(per['effective_date']['value']); B = dt.date.fromisoformat(per['expiration_date']['value']) - dt.timedelta(days=1)
    rtype = {r['document_id']: r['record_type'] for r in payload['records']['received']}
    rec = {}; unknown = {}; used = 0
    for path, env, doc in _facts(payload):
        v = env.get('valid'); doc = doc or '(system)'
        g = rec.setdefault(doc, {'in': 0, 'out': 0, 'part': 0, 'paths': [], 'from': None, 'to': None})
        if v is None: g['in'] += 1; used += 1; continue
        if v['kind'] == 'unknown':
            u = unknown.setdefault(doc, {'n': 0, 'paths': []}); u['n'] += 1; u['paths'].append(path); continue
        lo, hi = dt.date.fromisoformat(v.get('from') or v['as_of']), dt.date.fromisoformat(v.get('to') or v['as_of'])
        g['from'] = min(g['from'] or iso(lo), iso(lo)); g['to'] = max(g['to'] or iso(hi), iso(hi))
        if lo >= A and hi <= B: g['in'] += 1; used += 1
        elif hi < A or lo > B: g['out'] += 1; g['paths'].append(path)
        else: g['part'] += 1; g['paths'].append(path)
    # a record is set aside when none of its facts is inside the audit period. A record with facts on both sides is used for the part inside
    for r in payload['records']['received']:
        p0, p1 = (r.get('period_start') or {}).get('value'), (r.get('period_end') or {}).get('value')
        if not p0: continue
        g = rec.setdefault(r['document_id'], {'in': 0, 'out': 0, 'part': 0, 'paths': [], 'from': None, 'to': None}); lo, hi = dt.date.fromisoformat(p0), dt.date.fromisoformat(p1)
        g['doc_from'], g['doc_to'] = p0, p1; g['doc_out'] = hi < A or lo > B; g['doc_part'] = not g['doc_out'] and (lo < A or hi > B)
    out, split = [], []
    for doc, g in sorted(rec.items()):
        if doc == '(system)': continue
        dper = {'from': g.get('doc_from') or g['from'], 'to': g.get('doc_to') or g['to']}
        if dper['from'] is None: continue
        if (g['out'] and not g['in'] and not g['part']) or (g.get('doc_out') and not g['in']):
            out.append({'document_id': doc, 'record_type': rtype.get(doc, 'other'), 'count': max(g['out'], 1), 'period': dper, 'paths': g['paths'][:5],
                        'reason': f"The record covers {dper['from']} to {dper['to']}, outside the audit period {iso(A)} to {iso(B)}. It is set aside"})
        elif g['out'] or g['part'] or g.get('doc_part'):
            split.append({'document_id': doc, 'record_type': rtype.get(doc, 'other'), 'inside': g['in'] + g['part'], 'outside': g['out'], 'period': dper, 'treatment': 'prorated' if g['part'] else 'by_check_date'})
    unk = [{'document_id': d, 'record_type': rtype.get(d, 'other'), 'count': u['n'], 'paths': u['paths'][:5], 'action': 'records_request'} for d, u in sorted(unknown.items())]
    conflicts = []
    for ti, t in enumerate(timelines):
        for c in t['conflicts']:
            sts = [t['statements'][i] for i in c['statements']]
            conflicts.append({'subject': t['subject'], 'attribute': t['attribute'], 'statements': [{'value': st['value'], 'as_of': st['valid'].get('as_of') or st['valid'].get('from'), 'document_id': (st['source'] or {}).get('document_id', '')} for st in sts],
                              'interval_used': f"{t['intervals'][0]['from']} to {t['intervals'][0]['to']}" if t['intervals'] else '', 'held_findings': (held or {}).get((ti, tuple(c['statements'])), [])})
    return {'audit_period': {'from': iso(A), 'to': iso(B)}, 'counts': {'used': used, 'out_of_period': sum(g['out'] for d, g in rec.items() if d != '(system)'), 'split': sum(g['part'] for g in rec.values()),
            'unknown_period': sum(u['n'] for u in unknown.values()), 'conflicts': len(conflicts)}, 'out_of_period': out, 'split': split, 'unknown_period': unk, 'conflicts': conflicts}


def apply_to_result(result, dc, payload):
    """Puts date_check in the result and raises what it finds: a data quality issue for each record set aside, and for each record
    with no known period a data quality issue and a request for dated records. An issue the case already registered for the record is cited, not repeated."""
    dq = result.setdefault('data_quality', [])
    nxt = lambda: f"DQ{1 + max([int(re.sub(r'\D', '', x['issue_id']) or 0) for x in dq] + [0])}"
    for e in dc['split']:
        old = next((x for x in dq if e['document_id'] in x['documents'] and x['rule'] == 2), None)
        if old: e['issue_id'] = old['issue_id']
    for e in dc['out_of_period']:
        old = next((x for x in dq if e['document_id'] in x['documents'] and x['rule'] == 2), None)
        if old: e['issue_id'] = old['issue_id']; continue
        e['issue_id'] = nxt()
        dq.append({'issue_id': e['issue_id'], 'rule': 2, 'kind': 'quality', 'documents': [e['document_id']], 'fields': e.get('paths', [])[:5], 'description': e['reason'], 'resolution': 'no_effect', 'affects_premium': False})
    for e in dc['unknown_period']:
        old = next((x for x in dq if e['document_id'] in x['documents']), None)
        if old: e['issue_id'] = old['issue_id']; continue
        iid = nxt(); e['issue_id'] = iid; name = e['record_type'].replace('_', ' ')
        dq.append({'issue_id': iid, 'rule': 1, 'kind': 'missing', 'documents': [e['document_id']], 'fields': e.get('paths', [])[:5],
                   'description': f"The {name} carries no date, so its {e['count']} figures cannot set premium", 'resolution': 'requested_record', 'affects_premium': False})
        result.setdefault('records_requests', []).append({'record_type': e['record_type'], 'reason': f"The {name} carries no date. Send dated records for the audit period", 'settles': [iid]})
    for c in dc['conflicts']:
        for fid in c['held_findings']:
            f = next((x for x in result['findings'] if x['instance_id'] == fid), None)
            if f and f['status'] != 'indeterminate': f['status'] = 'indeterminate'
    result['date_check'] = dc
