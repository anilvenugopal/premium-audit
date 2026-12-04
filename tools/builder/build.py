"""Builds one case from its specification.

Usage: python tools/builder/build.py cases/<folder>

Steps, in order:
1. Read cases/<folder>/spec.json and the reference pack.
2. Build the truth.
3. For each planned document, compute its values, apply value defects, print it, and apply its treatment.
   Bundles print their parts into one file. Plan defects omit documents or parts, or print a second copy.
4. Print correction documents for defects that carry one.
5. Write the carrier system extracts, the labels, the defect register and the narrative.
6. Compute the expected payload and result, and validate both against the schemas.
"""
from parties import load_spec
import os, sys, json, re, csv, random, shutil, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); ROOT = os.path.dirname(TOOLS)
sys.path[:0] = [HERE, TOOLS, os.path.join(ROOT, 'reference')]
from decimal import Decimal as D
from common import register_fonts, dump, raster, images_to_pdf, scan_effect, Recorder, m
from loader import ReferencePack
from truth import Truth
import documents as DOC
import defects as DEF
import dates as DATES
from evaluate import Evaluation, GLEvaluation, m

class Case:
    def __init__(self, folder):
        self.dir = os.path.abspath(folder); self.spec = load_spec(os.path.join(self.dir, 'spec.json'))
        self.pack = ReferencePack(os.path.join(ROOT, 'reference')); self.rng = random.Random(self.spec['seed'])
        # A named insured is an entity id, or an entity id with the date an endorsement names it from.
        self.named = [(n, None) if isinstance(n, str) else (n['id'], n.get('from')) for n in self.spec['policy']['named_insureds']]
        self.truth = Truth(self.spec, self.rng); self.monthly_reports(); self.tins = {}; self.labels, self.register, self.doc_ids, self.n = [], [], {}, 0
        self.tmp = f"/tmp/build-{self.spec['folder']}"
        for d in ('documents', 'systems', 'reference', 'labels', 'truth', 'expected'):
            shutil.rmtree(os.path.join(self.dir, d), ignore_errors=True); os.makedirs(os.path.join(self.dir, d))
        shutil.rmtree(self.tmp, ignore_errors=True); os.makedirs(self.tmp)

    def monthly_reports(self):
        """For a policy on monthly payroll reporting: the payroll the insured reported each month by class, and the premium billed on it.
        Reported payroll is the true payroll for the month, times the share given for any month the insured understated."""
        mr = self.spec.get('monthly_reporting')
        if not mr: return
        from evaluate import Evaluation
        ev = Evaluation(self); st = self.spec['policy']['primary_state']; out = []
        months = sorted({str(r['pay_date'])[:7] for r in self.truth.rows if self.truth.in_policy(r)})
        for mo in months:
            byc = {}
            for p in self.truth.people:
                rows = [r for r in self.truth.rows_for(person=p['id'], policy_only=True) if str(r['pay_date'])[:7] == mo]
                if not rows: continue
                rule = self.pack.one('payroll_rules', ev.as_of, state=p['state'], rule_id='overtime_premium_excluded')['value']
                amt = sum((r['gross'] - (m(r['ot_pay'] / 3) if rule == 'true' else D(0)) for r in rows), D(0))
                byc[p['class']['insured']] = byc.get(p['class']['insured'], D(0)) + amt
            f = D(str(mr.get('understated', {}).get(mo, 1)))
            rep = {c: str(round(v * f)) for c, v in byc.items()}
            billed = m(sum((D(v) / 100 * ev.rate(st, c) * ev.mod for c, v in rep.items()), D(0)))
            y, n = int(mo[:4]), int(mo[5:]); end = (dt.date(y + n // 12, n % 12 + 1, 1) - dt.timedelta(days=1))
            out.append({'month': mo, 'period_end': str(end), 'payroll': rep, 'billed': str(billed), 'billed_date': str(end + dt.timedelta(days=mr.get('report_day', 20)))})
        self.spec['monthly_reports'] = out

    def new_id(self, key):
        self.n += 1; self.doc_ids[key] = f'D{self.n:03d}'; return self.doc_ids[key]

    def defects_for(self, op): return [d for d in self.spec.get('defects', []) if d['op'] == op]

    # ---------------- documents
    def print_doc(self, doc, path, doc_id):
        v = DOC.MODELS[doc['type']](self, doc) if doc['type'] in DOC.MODELS else dict(doc.get('values', {}))
        v = DEF.apply_value_defects(self.spec.get('defects', []), doc, v, self.register, self.doc_ids)
        lab = DOC.render(self, doc, v, path, doc_id); lab['document_key'] = doc['key']; return lab, v

    def finish(self, labs, src, out, key, treatment):
        """Marks a printed file with signs of handling, applies its treatment and moves the labelled boxes to match."""
        from pypdf import PdfReader
        n = len(PdfReader(src).pages); plan = DOC.handling_plan(self, key, treatment, n)
        DOC.mark_handling(src, self, plan, labs)
        geoms = DOC.treat(src, out, treatment, self.rng, {'upside_down': plan['upside_down'], 'blank_back': plan['blank_back']})
        if plan['blank_back'] and geoms:
            self.move_boxes(labs, src, [g for i, g in enumerate(geoms) if i % 2 == 0])
            for l in labs: l['pages'] = l['pages'] + [{'page': len(l['pages']) + 1, 'doc_type': 'blank_page'}]
        else: self.move_boxes(labs, src, geoms)
        if plan['upside_down'] is not None:
            for l in labs:
                for pg in l['pages']:
                    if pg.get('page') == plan['upside_down'] + 1: pg['orientation'] = 180   # this page was scanned upside down

    def cancellation_credit(self, pol, dep):
        """The return premium credited at cancellation, pro rata on days unearned, as the billing system records it.
        Only a cancelled policy closed without an audit applies it, so only such a policy carries it."""
        canc = pol.get('cancellation')
        if not canc: return []
        eff, exp_, cd = (dt.date.fromisoformat(x) for x in (pol['effective'], pol['expiration'], canc['date']))
        credit = -m(D(str(dep)) * D((exp_ - cd).days) / D((exp_ - eff).days))
        return [{'adjustment_id': 'CX-1', 'type': 'cancellation_return_premium', 'date': canc['date'], 'period_start': canc['date'], 'period_end': pol['expiration'], 'amount': str(credit)}]

    def move_boxes(self, labs, pdf, geoms):
        """Moves every labelled box on a treated file to where the treatment put it."""
        if not geoms: return
        from pypdf import PdfReader
        from common import move_box
        sizes = [(float(p.mediabox.width), float(p.mediabox.height)) for p in PdfReader(pdf).pages]
        for lab in labs:
            for f in lab['fields']:
                pg = f.get('page', 1)
                if f.get('box') and pg <= len(geoms):
                    f['box'] = move_box(f['box'], geoms[pg - 1], *sizes[pg - 1])
            if geoms[0][0] == 'photo':
                # a photograph captures one page: its label holds only what that page shows
                lab['box_units'] = 'pixels'; lab['fields'] = [f for f in lab['fields'] if f.get('page', 1) == 1]; lab['pages'] = lab['pages'][:1]

    def build_documents(self):
        plan = self.spec['documents']; omitted = {d['document'] for d in self.defects_for('omit_document')}
        missing_parts = {(d['bundle'], d['part']) for d in self.defects_for('missing_part')}
        for doc in plan:
            if doc.get('type') == 'bundle':
                parts = [p for p in plan if p.get('bundle') == doc['file'] and (doc['file'], p['key']) not in missing_parts]
                for p in [p for p in plan if p.get('bundle') == doc['file']]: self.new_id(p['key'])
                pdfs, labs, offset = [], [], 0
                for p in sorted(parts, key=lambda p: doc['order'].index(p['key'])):
                    tp = f"{self.tmp}/{p['key']}.pdf"; lab, _ = self.print_doc(p, tp, self.doc_ids[p['key']])
                    for pg in lab['pages']: pg['page'] += offset
                    for f in lab['fields']: f['page'] = f.get('page', 1) + offset
                    offset += len(lab['pages']); pdfs.append(tp); lab['file'] = doc['file']; labs.append(lab)
                merged = f"{self.tmp}/{doc['file']}"; subprocess.run(['pdfunite'] + pdfs + [merged], check=True)
                self.finish(labs, merged, os.path.join(self.dir, 'documents', doc['file']), doc['key'], doc.get('treatment'))
                for lab in labs: lab['rendering'] = doc.get('treatment', 'native'); self.labels.append(lab)
            elif doc['type'] == 'email_eml':
                # An email and its attachments: each attachment is its own document, inside the email file.
                did = self.new_id(doc['key']); atts, att_labs = [], []
                for a in [p for p in plan if p.get('in_email') == doc['key']]:
                    aid = self.new_id(a['key']); ap = f"{self.tmp}/{a['key']}{'.docx' if a['type'] == 'agreement_docx' else '.xlsx' if a['type'].endswith('_xlsx') else '.pdf'}"; alab, _ = self.print_doc(a, ap, aid)
                    alab.update(file=doc['file'], attachment=a['attachment_name'], rendering='native', document_key=a['key']); atts.append((a['attachment_name'], ap)); att_labs.append(alab)
                lab = DOC.render_email(os.path.join(self.dir, 'documents', doc['file']), DOC.MODELS['email_eml'](self, doc), did, atts)
                lab.update(document_key=doc['key'], rendering='native'); self.labels.append(lab); self.labels.extend(att_labs)
            elif not doc.get('bundle') and not doc.get('in_email'):
                did = self.new_id(doc['key'])
                if doc['key'] in omitted: continue
                ext = os.path.splitext(doc['file'])[1].lower(); tp = f"{self.tmp}/{doc['key']}{ext if ext in ('.xlsx', '.csv', '.docx') else '.pdf'}"
                lab, v = self.print_doc(doc, tp, did)
                if ext in ('.xlsx', '.csv', '.docx'): shutil.copy(tp, os.path.join(self.dir, 'documents', doc['file']))
                else: self.finish([lab], tp, os.path.join(self.dir, 'documents', doc['file']), doc['key'], doc.get('treatment'))
                lab['file'] = doc['file']; lab['rendering'] = doc.get('treatment', 'native'); self.labels.append(lab)
        for d in self.defects_for('duplicate_document'):
            src = next(p for p in plan if p['key'] == d['document']); key = d['document'] + '-copy'; did = self.new_id(key)
            tp = f"{self.tmp}/{key}.pdf"; lab, _ = self.print_doc(dict(src, key=key), tp, did)
            self.finish([lab], tp, os.path.join(self.dir, 'documents', d['file']), d.get('key', d['id']), d.get('treatment'))
            lab.update(file=d['file'], rendering=d.get('treatment', 'native'), document_key=key, relations=[{'relation': 'duplicates', 'document_id': self.doc_ids[d['document']]}])
            self.labels.append(lab)
        for d in self.spec.get('defects', []):
            c = d.get('correction')
            if not c: continue
            src = next(p for p in plan if p['key'] == d['document']); e = self.truth.entities[src['entity']]; y, q = src['quarter'].split('-Q')
            key = d['document'] + '-941x'; did = self.new_id(key); tp = f"{self.tmp}/{key}.pdf"
            v = dict(year=y, quarter=int(q), ein=e['ein'], name=e['name'], address=e['address'], city=e['city'], lines=[(c['line'], c['label'], d['_true'], d['_shown'], c['rate'])],
                     explanation=c['explanation'], signer=e['signer'], title=e['signer_title'], date=c['date'], discovered=c['discovered'])
            lab = DOC.render(self, {'type': 'irs_941x', 'key': key}, v, tp, did)
            self.finish([lab], tp, os.path.join(self.dir, 'documents', c['file']), key, c.get('treatment'))
            lab.update(file=c['file'], rendering=c.get('treatment', 'native'), document_key=key, relations=[{'relation': 'corrects', 'document_id': self.doc_ids[d['document']]}])
            self.labels.append(lab)
        for d in self.spec.get('defects', []):
            if d['op'] in ('omit_document', 'missing_part', 'duplicate_document', 'declare'):
                if d['op'] == 'duplicate_document': d = dict(d, documents=[d['document'], d['document'] + '-copy'])
                if d['op'] == 'missing_part': d = dict(d, documents=[d['part']])
                DEF.record_plan_defect(d, self.register, self.doc_ids)

    # ---------------- extracts
    def evaluation(self): return GLEvaluation(self) if self.spec['policy'].get('line', 'WC') == 'GL' else Evaluation(self)

    def write_systems(self):
        s = self.spec; pol = s['policy']; ev = self.evaluation(); line = pol.get('line', 'WC')
        dump({'account': {'name': self.truth.entities[self.named[0][0]]['name'], 'producer': s.get('producer', '')},
              'policy': {'policy_number': pol['number'], 'line': line, 'carrier': s['carrier'], 'rating_plan': pol['rating_plan'],
                         'periods': [{'period_id': 'PP-1', 'effective_date': pol['effective'], 'expiration_date': pol['expiration'], 'cancelled': bool(pol.get('cancellation')),
                                      **({'cancellation_date': pol['cancellation']['date'], 'cancellation_initiated_by': pol['cancellation']['initiated_by']} if pol.get('cancellation') else {}),
                                      'named_insureds': [dict({'entity_id': e, 'name': self.truth.entities[e]['name'], 'fein': self.truth.entities[e]['ein'], 'address': self.truth.entities[e]['address'], 'city': self.truth.entities[e]['city']}, **({'effective_date': f} if f else {})) for e, f in self.named],
                                      'states_3a': pol['states_3a'], 'states_3c': pol['states_3c'], 'locations': s.get('locations', []), **({'wage_credit_program': pol['wage_credit_program']} if pol.get('wage_credit_program') else {}), **({'assigned_risk': pol['assigned_risk']} if pol.get('assigned_risk') else {}), **({'long_term': pol['long_term']} if pol.get('long_term') else {}), **({'deductible': pol['deductible']} if pol.get('deductible') else {}), **({'premium_credits': [{'type': c_['type'], 'state': c_['state']} for c_ in pol['premium_credits']]} if pol.get('premium_credits') else {}),
                                      'classes': [{'state': e['state'], 'class_code': e['class_code'], 'basis': e.get('basis', 'payroll'), 'estimated_exposure': e['amount'], 'rate': str(ev.rate(e['state'], e['class_code']))} for e in pol['estimates']],
                                      'rating_factors': [{'state': pol['primary_state'], 'experience_mod': pol.get('experience_mod', '1.00'), 'premium_discount_table': 'type_a', **({'schedule_rating': pol['schedule_rating']['inception_percent']} if pol.get('schedule_rating') else {})}],
                                      **({'employers_liability_limits': pol['employers_liability_limits']} if pol.get('employers_liability_limits') else {}),
                                      **({'stop_gap_estimates': pol['stop_gap_estimates']} if pol.get('stop_gap_estimates') else {}),
                                      'endorsements': pol.get('endorsements', [])}]}}, os.path.join(self.dir, 'systems', 'policy.json'))
        dep = ev.deposit() if hasattr(ev, 'deposit') else ev.premium(ev.estimates)[1]
        dump({'invoices': [{'invoice_id': 'INV-1', 'date': pol['effective'], 'type': 'deposit', 'amount': str(dep)}] +
                          [{'invoice_id': f"MR-{r['month']}", 'date': r['billed_date'], 'type': 'monthly_report', 'amount': str(r['billed'])} for r in s.get('monthly_reports', [])],
              'interim_adjustments': self.cancellation_credit(pol, dep), 'balance': '0.00'}, os.path.join(self.dir, 'systems', 'billing.json'))
        dump(s.get('underwriting', {}), os.path.join(self.dir, 'systems', 'underwriting.json'))
        dump(dict(s['audit'], **({'audit_period': s['policy']['audit_period']} if s['policy'].get('audit_period') else {}), **({'dispute_date': s['revision']['dispute_date']} if (s.get('revision') or {}).get('dispute_date') else {}), received=[{'document_id': l['document_id'], 'file': l['file']} for l in self.labels]), os.path.join(self.dir, 'systems', 'audit_workflow.json'))
        dump(s.get('prior_audit', {}), os.path.join(self.dir, 'systems', 'prior_audit.json'))
        with open(os.path.join(self.dir, 'systems', 'claims.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['claim_id', 'date_of_loss', 'claimant_name', 'claimant_last4', 'employer_entity_id', 'occupation', 'accident_state', 'status'])
            for c in self.truth.claims:
                # The claims system holds the claimant's last four Social Security digits, taken from the person the claim names.
                last4 = claimant_last4(c, self.truth.people)
                w.writerow([c['claim_id'], c['date_of_loss'], c['claimant_name'], last4, c['employer_entity_id'], c['occupation'], c['accident_state'], c['status']])
        dump({'reference_pack': self.pack.meta['name'], 'pack_version': self.pack.meta['version'], 'carrier': s['carrier'], 'states': pol['states_3a'], 'policy_effective_date': pol['effective'],
              'premium_discount_table': 'type_a', 'tolerance': s.get('tolerance', {'absolute': '500.00'})}, os.path.join(self.dir, 'reference', 'case.json'))

    def write_truth_and_labels(self):
        rows = self.truth.rows
        with open(os.path.join(self.dir, 'truth', 'payroll_rows.csv'), 'w', newline='') as f:
            names = list(rows[0].keys()) + [k for k in dict.fromkeys(k for r in rows for k in r) if k not in rows[0]]
            w = csv.DictWriter(f, fieldnames=names, restval=''); w.writeheader(); w.writerows(rows)
        dump({'entities': self.truth.entities, 'people': self.truth.people, 'subcontractors': self.truth.subcontractors}, os.path.join(self.dir, 'truth', 'facts.json'))
        # every page's type passes through the closed list; a document's own record_type in the case definition comes first
        from doctypes import canonical
        override = {d_['key']: d_['record_type'] for d_ in self.spec['documents'] if d_.get('record_type')}
        for l_ in self.labels:
            for pg_ in l_['pages']:
                k_ = l_['document_key'] if l_['document_key'] in override else re.sub(r'-(copy|941x|corrected)$', '', l_['document_key'])   # a copy or correction takes its original's type
                pg_['doc_type'] = canonical(override[k_] if k_ in override and pg_['doc_type'] != 'blank_page' else pg_['doc_type'])
        DATES.annotate_labels(self)
        dump({'labels': self.labels}, os.path.join(self.dir, 'labels', 'documents.json'))
        dump({'defects': self.register}, os.path.join(self.dir, 'labels', 'defects.json'))
        open(os.path.join(self.dir, 'narrative.md'), 'w').write(self.spec['narrative'])

def claimant_last4(c, people):
    """The claimant's last four Social Security digits: from the employee the claim names, or, for someone paid on 1099,
    from the party master. Falls back to what the case states."""
    hit = next((p['ssn'][-4:] for p in people if p['name'] == c['claimant_name'] and p.get('ssn')), None)
    if hit: return hit
    M = json.load(open(os.path.join(ROOT, 'reference', 'parties.json')))
    per = next((p for p in M['people'] if p['name'].lower() == c['claimant_name'].lower()), None)
    num = per and (per.get('tin_printed') or per.get('tin'))
    return num[-4:] if num else c.get('claimant_last4')

def evaluate_and_write(case, sub, stage, run_id, completed_at, lifecycle):
    """Computes, validates and writes one expected payload and result into expected/<sub>."""
    from payload import build_payload
    from jsonschema import Draft202012Validator
    import rules as RULES
    ev = case.evaluation(); figs = {'deposit': ev.deposit_figure()}; payload = build_payload(case, figs)
    from citations import add_citations
    payload['header']['stage'] = stage
    payload['audit_workflow']['completed_on'] = {'status': 'stated', 'raw': completed_at[:10], 'value': completed_at[:10], 'confidence': None, 'source': {'source_class': 'audit_workflow', 'system_file': 'systems/audit_workflow.json', 'record_id': 'AUD'}}
    dflt = lambda o: float(o) if isinstance(o, D) else str(o)
    payload = json.loads(json.dumps(payload, default=dflt)); payload['header']['format_version'] = '0.4'
    # dates first: a validity on every value, timelines of facts that change, then the check of the facts against the audit period. The rules run on it
    dts = DATES.Dates(case); dts.annotate(payload); lp = RULES.LoggedPack(case.pack); tl, held = DATES.build_timelines(case, payload, dts, lp)
    dc = DATES.date_check(payload, tl, held)
    result, figs2 = ev.result(date_check=dc)
    assert figs2['deposit'] == figs['deposit'], 'the deposit the payload holds is not the deposit the rules used'
    # the date check ran as a rule. Its entry reads the finished payload and the date rules it used, so they are added here
    for e in result['trace']:
        if e['rule_id'] == 'DATE-CHECK': e['parameters'] = lp.log
    result['header']['run']['run_id'] = run_id; result['header']['run']['completed_at'] = completed_at
    if lifecycle: result['lifecycle'] = lifecycle
    result = json.loads(json.dumps(result, default=dflt)); result['header']['format_version'] = '0.3'
    add_citations(result, payload)
    RULES.resolve_inputs(result['trace'], payload)
    # record types in the result follow the closed list
    from doctypes import canonical
    for x in result.get('records_requests', []): x['record_type'] = canonical(x['record_type'])
    for x in result.get('derived', {}).get('period_coverage', []): x['record_type'] = canonical(x['record_type'])
    for nm, obj in (('payload', payload), ('result', result)):
        sch = json.load(open(os.path.join(ROOT, 'schemas', f'premium_audit.{nm}.{"v0.4" if nm == "payload" else "v0.3"}.schema.json')))
        errs = list(Draft202012Validator(sch).iter_errors(obj))
        print(f'{sub or "expected"} {nm}: {len(errs)} schema errors'); [print('   ', list(e.path)[:6], e.message[:150]) for e in errs[:6]]
    out = os.path.join(case.dir, 'expected', sub); os.makedirs(out, exist_ok=True)
    dump(payload, os.path.join(out, 'payload.json')); dump(result, os.path.join(out, 'result.json'))
    pr = result['premium']
    print(f"{sub or 'expected'}: documents {len(case.labels)}, defects {len(case.register)}, outcome {result['outcome']['code']}, final premium {pr['final_premium']:.2f}, deposit {pr['deposit']:.2f}, interim {pr['interim_billed']:.2f}, adjustment {pr['adjustment']:.2f}")

def main(folder):
    register_fonts(); case = Case(folder)
    case.build_documents(); case.write_systems(); case.write_truth_and_labels()
    rev = case.spec.get('revision')
    if rev:
        # First audit: the records as they stood when it was made. Late documents and the issues they settle are left out,
        # and the named subcontractors are treated as uninsured, as the auditor had to treat them without a certificate.
        import copy
        labels, register, subs = case.labels, case.register, case.truth.subcontractors
        late = {case.doc_ids[k] for k in rev['late_documents']}
        case.labels = [l for l in labels if l['document_id'] not in late]
        case.register = [d for d in register if not set(d['documents']) & late]
        case.truth.subcontractors = copy.deepcopy(subs)
        for s_ in case.truth.subcontractors:
            if s_['id'] in rev['uncovered_in_first_audit']:
                for p_ in s_['payments']: p_['covered'] = False
        # the first audit carries its own reason; the revision's reason applies only to the revision
        ex_ = case.spec.setdefault('expected', {}); revised_reason = ex_.get('reason_code')
        if rev.get('first_reason_code'): ex_['reason_code'] = rev['first_reason_code']
        evaluate_and_write(case, 'first', 'final', rev['first_run_id'], rev['first_completed_at'], {'billed_date': rev['first_billed_date'], 'dispute_status': 'none', 'revised_from_run_id': None, 'close_reason': None})
        if revised_reason is None: ex_.pop('reason_code', None)
        else: ex_['reason_code'] = revised_reason
        # Revised audit: every record, and only the issues still open or settled by the late records.
        case.labels, case.register, case.truth.subcontractors = labels, [d for d in register if not d.get('first_only')], subs
        rev['_running'] = 'revised'   # tells the answer key that this is the revised audit, made after the insured's dispute
        evaluate_and_write(case, '', 'revised', rev['revised_run_id'], case.spec['audit']['completed_at'], {'billed_date': rev['revised_billed_date'], 'dispute_status': 'resolved', 'revised_from_run_id': rev['first_run_id'], 'close_reason': rev['close_reason']})
    else:
        evaluate_and_write(case, '', 'final', 'expected', case.spec['audit']['completed_at'], None)

if __name__ == '__main__': main(sys.argv[1])
