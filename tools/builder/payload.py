import json, os
import re
"""Expected payload: what a correct extraction and linking stage produces from the case's records.

Values come from the labels, so the payload shows what each document prints, defects included.
Every value is an envelope with status, raw text, normalized value, confidence and source, as the
payload schema defines. Relations between records come from the defect plan: a 941-X corrects the
941 it amends, and a second copy duplicates the first.
"""
import datetime as dt
from decimal import Decimal as D
from evaluate import m, Evaluation, GLEvaluation

def E(value, raw=None, source=None, conf=None):
    if value is None: return {'status': 'not_stated', 'raw': None, 'value': None, 'confidence': None, 'source': None}
    # A system value carries the text the extract holds. A whole number is written without a decimal part.
    if raw is None: raw = str(int(value)) if isinstance(value, float) and value.is_integer() else str(value)
    return {'status': 'stated', 'raw': raw, 'value': value, 'confidence': conf, 'source': source}


ADDR_CSZ = re.compile(r'^(.*?),?\s+([A-Z]{2})\s+(\d{5}(?:-\d{4})?)$')
def addr_entry(street, csz, source, conf=None, parts=None):
    """An address as printed: street on one line, city, state and ZIP on the next. A PO box is a mailing address.
    When both printed lines are labelled, the source lists them as parts and the raw text joins them."""
    m_ = ADDR_CSZ.match(csz.strip())
    value = {'street': street, 'city': m_[1], 'state': m_[2], 'zip': m_[3]}
    use = 'mailing' if re.match(r'(?i)p\.?\s*o\.?\s*box', street) else 'street'
    parts = [x for x in (parts or []) if x]
    if len(parts) == 2: source = {'source_class': 'document', 'document_id': parts[0]['document_id'], 'parts': parts}
    return {'use': use, 'address': E(value, f'{street}, {csz}', source, conf)}

def tax_id(raw, source, conf=0.97):
    """A printed tax number: an employer number for a company, or a Social Security number for an individual, kept as its last four digits."""
    if raw and re.fullmatch(r'\d{2}-\d{7}', raw): return {'fein': E(raw, raw, source, conf), 'ssn_last4': E(None)}
    if raw and re.fullmatch(r'\d{3}-\d{2}-\d{4}', raw): return {'fein': E(None), 'ssn_last4': E(raw[-4:], raw[-4:], source, conf)}
    return {'fein': E(None), 'ssn_last4': E(None)}

from doctypes import canonical

def build_payload(case, figs):
    spec, truth, pol = case.spec, case.truth, case.spec['policy']; ev = case.evaluation(); line = pol.get('line', 'WC')
    by_key = {l['document_key']: l for l in case.labels}
    def src(key, field=None):
        l = by_key[key]; s = {'source_class': 'document', 'document_id': l['document_id']}
        for f in l['fields']:
            if f['field'] == field:
                if 'page' in f: s['page'] = f['page']
                if f.get('box'): s['box'] = f['box']
                if f.get('sheet'): s.update(sheet=f['sheet'], cell=f.get('cell'))
                return f, s
        return None, s
    def doc_value(key, field, conf=0.97):
        f, s = src(key, field)
        return E(float(D(str(f['value']))), f['raw'], s, conf) if f else E(None)
    sysref = lambda file, rec: {'source_class': {'policy': 'policy_system', 'billing': 'billing_system', 'audit_workflow': 'audit_workflow', 'underwriting': 'underwriting_system', 'claims': 'claims_system', 'prior_audit': 'policy_system'}[file.split('.')[0]], 'system_file': f'systems/{file}', 'record_id': rec}
    S = lambda v, rec='PP-1', f='policy.json': E(v, None, sysref(f, rec))
    plan = {d['key']: d for d in spec['documents']}
    # ---- locations of printed values, and envelopes that cite them
    def loc(key, field):
        """The location and printed text of one labelled value, as a source part, or None."""
        if key not in by_key: return None
        l = by_key[key]
        for f in l['fields']:
            if f['field'] == field:
                part = {'document_id': l['document_id'], 'raw': f['raw']}
                for k_ in ('page', 'box', 'sheet', 'cell', 'line', 'paragraph'):
                    if f.get(k_) is not None: part[k_] = f[k_]
                if l.get('attachment'): part['attachment'] = l['attachment']
                return part
        return None
    # confidence by how a document arrived; a handwritten value reads least reliably
    _doc_conf = {l_['document_id']: (0.99 if l_.get('attachment') else {'native': 0.99, 'scanned': 0.95, 'faxed': 0.9, 'phone_photo': 0.9}.get(l_.get('rendering', 'native'), 0.99)) for l_ in by_key.values()}
    _hand = {(l_['document_id'], tuple(f_['box'])) for l_ in by_key.values() for f_ in l_['fields'] if f_.get('handwritten') and f_.get('box')}
    def parts_conf(parts):
        """The lowest confidence among the parts a value rests on, or None when it rests on none."""
        cs = [0.6 if (x['document_id'], tuple(x.get('box') or ())) in _hand else _doc_conf.get(x['document_id'], 0.99) for x in parts if x]
        return min(cs) if cs else None
    def cited(value, parts, conf=0.99, formula=None):
        """A value read from one place cites it. A sum lists its parts. A computed value is derived and gives its formula."""
        parts = [x for x in parts if x]
        if formula: return unprinted(E(value, None, {'source_class': 'derived', 'formula': formula, 'parts': parts}, parts_conf(parts)))
        if len(parts) == 1:
            x = parts[0]; s_ = {'source_class': 'document', **{k_: x[k_] for k_ in ('document_id', 'page', 'box', 'sheet', 'cell', 'line', 'paragraph', 'attachment') if k_ in x}}
            return E(value, x['raw'], s_, conf)
        return unprinted(E(value, None, {'source_class': 'document', 'document_id': parts[0]['document_id'], 'parts': parts}, min(conf, parts_conf(parts) or conf)))
    def unprinted(env):
        """A sum or a derived value has no single printed text, so its raw text stays empty."""
        env['raw'] = None; return env
    def derived(value, formula, parts=()):
        ps = [x for x in parts if x]
        return unprinted(E(value, None, {'source_class': 'derived', 'formula': formula, 'parts': ps}, parts_conf(ps)))

    def class_change_fields(x):
        """The two classes an endorsement exchanges, each cited to the line of the endorsement that states the change."""
        ev_ = x.get('class_evidence'); part_ = loc(ev_['doc'], ev_['field']) if ev_ else None
        if not (x.get('class_from') and x.get('class_to') and part_): return {}
        return {'class_from': derived(x['class_from'], 'The class the endorsement replaces', [part_]), 'class_to': derived(x['class_to'], 'The class the endorsement puts in its place', [part_])}

    def para_parts(key, text):
        """The printed lines of the paragraph that holds a quoted passage, as source parts."""
        if key not in by_key: return []
        fs = by_key[key]['fields']; norm_ = lambda s: re.sub(r'\s+', ' ', s).strip()
        paras = {}
        for f in fs:
            mo = re.match(r'para\[(\d+)\]', f['field'])
            if mo: paras.setdefault(int(mo[1]), []).append(f)
        for n_, lines in paras.items():
            if norm_(text).lower() in norm_(' '.join(x['raw'] for x in lines)).lower(): return [loc(key, x['field']) for x in lines]
        return []

    sources = []
    for l in case.labels:
        d = plan.get(l['document_key'].replace('-copy', ''), {}); t = l['pages'][0]['doc_type'] if l['pages'] else ''
        if t == 'irs_941' and 'quarter' in d:
            sources.append({'source_type': 'form_941', 'entity_id': d['entity'], 'period': d['quarter'], 'amount': doc_value(l['document_key'], 'line_5c_medicare_wages')})
        elif t == 'irs_940':
            sources.append({'source_type': 'form_940', 'entity_id': d['entity'], 'amount': doc_value(l['document_key'], 'line_3_total_payments')})
        elif t == 'irs_941x':
            orig = l['document_key'].replace('-941x', ''); od = plan[orig]
            sources.append({'source_type': 'form_941', 'entity_id': od['entity'], 'period': od['quarter'], 'amount': doc_value(l['document_key'], f"line_{[x for x in spec['defects'] if x.get('document') == orig][0]['correction']['line']}_corrected")})
        elif t == 'state_ui_wage_report':
            sources.append({'source_type': 'state_ui', 'entity_id': d['entity'], 'state': derived(truth.entities[d['entity']]['state'], 'State of the agency that issued the wage report', [loc(l['document_key'], 'employer_name')]), 'period': d['quarter'], 'amount': doc_value(l['document_key'], 'total_gross_wages')})
        elif t == 'payroll_register':
            for f in l['fields']:
                if f['field'].startswith('quarter_total_gross['):
                    sources.append({'source_type': 'payroll_register', 'entity_id': d['entity'], 'period': f['field'][20:-1], 'amount': doc_value(l['document_key'], f['field'], 0.99)})

    def officer_title(p):
        """An officer's title as printed on the state registration, or from the underwriting submission."""
        ks_ = spec.get('registration_doc'); ks_ = ks_ if isinstance(ks_, list) else [ks_]
        for k_ in ks_:
            if k_ not in by_key: continue
            for f in by_key[k_]['fields']:
                mo = re.match(r'officer\[(\d+)\]\.name', f['field'])
                # cite a registration row only when it prints this officer's title
                if mo and f['raw'] == p['name'] and (loc(k_, f"officer[{mo[1]}].title") or {}).get('raw') == p['officer']['title']:
                    return cited(p['officer']['title'], [loc(k_, f"officer[{mo[1]}].title")])
        return E(p['officer']['title'], None, sysref('underwriting.json', 'SUB'))
    def jobsites_from_list():
        k_ = spec.get('jobsite_doc')
        if k_ not in by_key: return []
        out = []
        for j in spec.get('jobsites', []):
            g = lambda col: loc(k_, f"row[{j['jobsite_id']}].{col}")
            st_, cz_ = g('street'), g('city')
            iso_ = lambda s_: f'{s_[6:10]}-{s_[0:2]}-{s_[3:5]}'
            fin_ok = bool(re.fullmatch(r'\d{2}/\d{2}/\d{4}', j['finish']))   # a project still running has no finish date
            out.append({'jobsite_id': j['jobsite_id'], 'name': cited(j['name'], [g('customer') or g('name')]),
                        'address': addr_entry(j['street'], j['city'], None, 0.99, [st_, cz_])['address'],
                        'state': cited(cz_['raw'].split()[-2], [cz_]), 'start_date': cited(iso_(j['start']), [g('start')]), 'end_date': cited(iso_(j['finish']), [g('finish')]) if fin_ok else E(None)})
        return out
    def other_parties():
        """1099 recipients outside the subcontractor and contractor sections, and the parties the case declares, each fact cited."""
        out, known = [], {s_['legal_name'].upper() for s_ in truth.subcontractors} | {x['name'].upper() for x in spec.get('payees_1099', [])}
        for name_, (k_, page_, f_) in forms_by_name.items():
            if name_ in known: continue
            nm_ = f_['name'].title(); ids_, addrs_ = form_facts(f_['name'])
            out.append({'party_ref': f'OP-{len(out) + 1}', 'role': 'payee_1099', 'related_to': spec['entities'][0]['id'],
                        'name': cited(f_['name'], [loc(k_, f'recipient_name[{nm_}]')]), 'title': E(None), **ids_, 'addresses': addrs_})
        for d_ in spec.get('other_parties', []):
            at = lambda key: loc(*d_[key]) if d_.get(key) else None
            # a name read from handwriting, such as a signature, carries lower confidence
            nconf = 0.6 if (by_key.get(d_['name_at'][0]) and any(f['field'] == d_['name_at'][1] and f.get('handwritten') for f in by_key[d_['name_at'][0]]['fields'])) else 0.99
            entry = {'party_ref': d_['ref'], 'role': d_['role'], 'related_to': d_['related_to'], 'name': cited(d_['name'], [at('name_at')], nconf) if at('name_at') else E(None),
                     'title': cited(d_['title'], [at('title_at')]) if d_.get('title') and at('title_at') else E(None), 'fein': E(None), 'ssn_last4': E(None), 'addresses': []}
            if d_.get('address') and at('address_at'):
                a_ = d_['address']; part_ = at('address_at')
                entry['addresses'] = [{'use': 'street', 'address': E({'street': a_['street'], 'city': a_['city'], 'state': a_['state'], 'zip': a_['zip']}, part_['raw'],
                                                                      {'source_class': 'document', **{k: part_[k] for k in ('document_id', 'page', 'box', 'sheet', 'cell', 'line', 'paragraph', 'attachment') if k in part_}}, 0.95)}]
            out.append(entry)
        return out
    def leased_entry(l, i):
        """A staffing firm invoice, each fact cited where it is printed: the statement row, the firm's certificate."""
        k = l.get('statement_doc') or l['invoice_doc']; row = lambda col: loc(k, f"row[{i['invoice']}].{col}")
        cert = l.get('certificate_doc') if l.get('certificate_doc') in by_key else None
        exp_ = loc(cert, 'coverage[0].expiration_date') if cert else None; eff_ = loc(cert, 'coverage[0].effective_date') if cert else None
        covered = i['period_start'] <= l['covered_through'] if l.get('covered_through') else None
        return {'firm_name': cited(l['firm'], [loc(k, 'header[0]')]) if loc(k, 'header[0]') else E(l['firm'], source={'source_class': 'document', 'document_id': case.doc_ids[k]}),
                'firm_addresses': [addr_entry(cert_a['raw'], cert_c['raw'], None, 0.95, [cert_a, cert_c])] if cert and (cert_a := loc(cert, 'insured_address')) and (cert_c := loc(cert, 'insured_city')) else [],
                'period_start': cited(i['period_start'], [row('period')]) if row('period') else E(i['period_start'], source={'source_class': 'document', 'document_id': case.doc_ids[k]}),
                'period_end': cited(i['period_end'], [row('period')]) if row('period') else E(i['period_end'], source={'source_class': 'document', 'document_id': case.doc_ids[k]}),
                'amount': cited(float(D(str(i['amount']))), [row('amount')], 0.98) if row('amount') else E(float(D(str(i['amount']))), f"{D(str(i['amount'])):,.2f}", {'source_class': 'document', 'document_id': case.doc_ids[k]}, 0.98),
                'firm_covers_workers': (derived(covered, 'The invoice period starts within the workers compensation dates on the firm\'s certificate' if covered else 'The invoice period starts after the workers compensation on the firm\'s certificate expired', [eff_, exp_])
                                        if cert and covered is not None else E(None)),
                'alternate_employer_endorsement': derived(bool(l.get('alternate_employer')), 'The firm\'s certificate shows no alternate employer endorsement naming the insured' if not l.get('alternate_employer') else 'The certificate shows an alternate employer endorsement', [exp_]) if cert else E(None)}
    def other_names_for(eid):
        """Trade names and DBA names printed for an entity, where they differ from its legal name."""
        legal = re.sub(r'[^a-z0-9]', '', truth.entities[eid]['name'].lower()); out, seen = [], set()
        first = next(iter(truth.entities))
        for k_, d_ in plan.items():
            if k_ not in by_key or d_.get('entity', first) != eid: continue
            for f_ in by_key[k_]['fields']:
                if f_['field'] in ('trade_name', 'dba_name') and f_['raw'].strip():
                    key_ = re.sub(r'[^a-z0-9]', '', f_['raw'].lower())
                    if key_ != legal and key_ not in seen:
                        seen.add(key_); out.append({'use': 'trade', 'name': cited(f_['raw'], [loc(k_, f_['field'])], 0.97)})
        return out
    def officer_addresses(name):
        """An officer's address, from the registration row that names the officer."""
        for k_, l_ in by_key.items():
            if not any(p_.get('doc_type') == 'business_registration' for p_ in l_['pages']): continue
            fs = {f_['field']: f_ for f_ in l_['fields']}
            for fn_, f_ in fs.items():
                m_ = re.fullmatch(r'officer\[(\d+)\]\.name', fn_)
                if m_ and f_['raw'] == name and f'officer[{m_[1]}].address' in fs:
                    part_ = loc(k_, f'officer[{m_[1]}].address'); a_ = re.match(r'^(.*), ([^,]+), ([A-Z]{2}) (\d{5})$', part_['raw'] or '')
                    if not a_: continue
                    src_ = {'source_class': 'document', **{k: part_[k] for k in ('document_id', 'page', 'box', 'sheet', 'cell', 'line', 'paragraph', 'attachment') if k in part_}}
                    return [{'use': 'street', 'address': E({'street': a_[1], 'city': a_[2], 'state': a_[3], 'zip': a_[4]}, part_['raw'], src_, 0.95)}]
        return []
    def leased_firm(l):
        """A staffing firm as one record, with each of its invoices nested."""
        k = l.get('statement_doc') or l['invoice_doc']
        inv = [leased_entry(l, i) for i in l['invoices']]
        return {'firm_id': l['id'], 'firm_name': inv[0]['firm_name'], 'fein': E(None), 'firm_addresses': inv[0]['firm_addresses'],
                'alternate_employer_endorsement': inv[0]['alternate_employer_endorsement'],
                'invoices': [{'invoice_ref': cited(i['invoice'], [loc(k, f"row[{i['invoice']}].invoice")], 0.98) if loc(k, f"row[{i['invoice']}].invoice") else E(i['invoice'], source={'source_class': 'document', 'document_id': case.doc_ids[k]}),
                              **{x: e[x] for x in ('period_start', 'period_end', 'amount', 'firm_covers_workers')},
                              **{f_: cited(float(D(loc(k, f"row[{i['invoice']}].{c_}")['raw'].replace(',', ''))), [loc(k, f"row[{i['invoice']}].{c_}")]) for f_, c_ in (('hours', 'hours'), ('bill_rate', 'rate'), ('wages', 'wages')) if loc(k, f"row[{i['invoice']}].{c_}")}} for i, e in zip(l['invoices'], inv)],
                **{f_: derived(float(re.search(r'\$([0-9.]+)', loc(l['agreement_doc'], a_)['raw'])[1]), 'The hourly amount the agreement states', [loc(l['agreement_doc'], a_)]) for f_, a_ in (('pay_rate', 'pay_rate'), ('bill_rate', 'bill_rate')) if l.get('agreement_doc') and loc(l['agreement_doc'], a_)}}
    def claim_last4(c):
        """The claimant's last four digits as the claims extract holds them: taken from the person named, as the extract is built."""
        from build import claimant_last4
        l4 = claimant_last4(c, truth.people); l4 = l4 if l4 not in (None, '0000') else None
        return E(l4, source=sysref('claims.csv', c['claim_id'])) if l4 else E(None)
    def prior_audit():
        """The prior year's audit, as the prior audit system holds it."""
        f_ = os.path.join(case.dir, 'systems', 'prior_audit.json')
        if not os.path.exists(f_): return None
        d_ = json.load(open(f_))
        if not d_.get('period_end'): return None
        src = lambda rid: sysref('prior_audit.json', rid)
        return {'period_start': E(d_['period_start'], source=src('PA-1')), 'period_end': E(d_['period_end'], source=src('PA-1')),
                'exposure': [{'state': E(x['state'], source=src(f'PA-1-{i}')), 'class_code': E(x['class_code'], source=src(f'PA-1-{i}')),
                              'basis': E(x['basis'], source=src(f'PA-1-{i}')), 'amount': E(float(x['amount']), x['amount'], src(f'PA-1-{i}'))}
                             for i, x in enumerate(d_.get('exposure', []))],
                'findings': [x for x in d_.get('findings', []) if isinstance(x, str)]}
    def reg_key(entity, q):
        for k, d in plan.items():
            if d.get('entity') == entity and d['type'] in ('payroll_summary_pdf',) and d.get('quarter') == q: return k
            if d.get('entity') == entity and d['type'] == 'payroll_register_xlsx' and d['from'][:7] <= f"{q[:4]}-{int(q[-1]) * 3:02d}" and d['to'][:7] >= f"{q[:4]}-{int(q[-1]) * 3 - 2:02d}": return k
    def reg_key(entity, q):
        for k, d in plan.items():
            if d.get('entity') == entity and d['type'] in ('payroll_summary_pdf',) and d.get('quarter') == q: return k
            if d.get('entity') == entity and d['type'] == 'payroll_journal_pdf' and d.get('quarter') == q: return k
            if d.get('entity') == entity and d['type'] == 'payroll_register_xlsx' and d['from'][:7] <= f"{q[:4]}-{int(q[-1]) * 3:02d}" and d['to'][:7] >= f"{q[:4]}-{int(q[-1]) * 3 - 2:02d}": return k
    def cells(k, q, emp, rows_, col):
        """The printed cells of one column for a worker's rows: one per check in detail registers, one per quarter in summaries."""
        if plan[k]['type'] == 'payroll_summary_pdf': return [loc(k, f'emp[{q}][{emp}].{col}')]
        return [loc(k, f"row[{r['pay_date']}][{emp}].{col}") for r in rows_]
    ui_rows = {}
    for l in case.labels:
        for f in l['fields']:
            if f['field'].startswith('employee_ssn['):
                ui_rows.setdefault(f['raw'][-4:], []).append((l['document_key'], f['field']))
    # Pay rows are cut at every date the payload itself names as a boundary: the date an endorsement takes effect, the weeks a job log covers, the day after an officer's exclusion
    # ends, and the first day of each month a monthly report covers. A rule that treats pay before and after such a date differently can then read each side from its own row.
    bounds = set()
    for e_ in pol.get('endorsements', []): bounds.add(e_['effective_date'])
    if pol.get('long_term'): bounds.update(u_['from'] for u_ in (case.evaluation().rating_units or [])[1:])      # a long policy is rated in units, so pay is cut where a unit begins
    for it_ in spec.get('job_log', []): bounds.update((it_['from'], str(dt.date.fromisoformat(it_['to']) + dt.timedelta(days=1))))
    for p_ in truth.people:
        if (p_.get('officer') or {}).get('excluded_until'): bounds.add(str(dt.date.fromisoformat(p_['officer']['excluded_until']) + dt.timedelta(days=1)))
    for mr_ in spec.get('monthly_reports') or []: bounds.add(mr_['month'] + '-01')
    bounds = sorted(b_ for b_ in bounds if str(truth.period_start) < b_ <= str(truth.period_end))
    def cut(xr, k):
        """A run of checks split at the boundary dates. A quarterly summary prints no check dates, so it is not split."""
        if not bounds or plan[k]['type'] == 'payroll_summary_pdf': return [xr]
        groups = {}
        for r_ in xr: groups.setdefault(sum(1 for b_ in bounds if str(r_['pay_date']) >= b_), []).append(r_)
        return [groups[g_] for g_ in sorted(groups)]
    def monthly_payroll(r_):
        """The payroll by class a monthly report statement prints for a month, cited to its cells."""
        k_ = next((k2 for k2, d2 in plan.items() if d2['type'] == 'monthly_reports_statement'), None)
        if not k_: return []
        out_ = []
        for code_ in sorted(r_['payroll']):
            part_ = loc(k_, f"report[{r_['month']}].payroll[{code_}]")
            if part_: out_.append({'class_code': derived(code_, 'The class named in the heading of the column of the monthly report', [part_]), 'amount': cited(float(D(part_['raw'].replace(',', ''))), [part_])})
        return out_
    def credit_entry(c_):
        """A credit that needs proof at audit: its type and state from the policy system, and the dates the certificate covers, cited to the certificate that prints them."""
        def iso_(field_):
            part_ = loc(c_['doc'], field_); mo_ = re.search(r'(\d{2})/(\d{2})/(\d{4})', part_['raw']) if part_ else None
            return cited(f'{mo_[3]}-{mo_[1]}-{mo_[2]}', [part_]) if mo_ else None
        return {'type': S(c_['type']), 'state': S(c_['state']), **{k_: v_ for k_, v_ in (('certified_from', iso_('credit_effective')), ('certified_to', iso_('credit_expiration'))) if v_}}
    def exemption_expiry(p_):
        """The date an officer's exemption certificate expires, from the certificate that names the officer, cited to its expiration line."""
        for k2_, l_ in by_key.items():
            holder_ = next((f_ for f_ in l_['fields'] if f_['field'] == 'exemption_holder' and p_['name'] in f_['raw']), None)
            exp_ = next((f_ for f_ in l_['fields'] if f_['field'] == 'exemption_expiration'), None) if holder_ else None
            mo_ = re.search(r'(\d{2})/(\d{2})/(\d{4})', exp_['raw']) if exp_ else None
            if mo_: return cited(f'{mo_[3]}-{mo_[1]}-{mo_[2]}', [loc(k2_, 'exemption_expiration')])
        return None
    def qb_(q_):
        y_, n_ = q_.split('-Q'); return f'{y_}-{(int(n_) - 1) * 3 + 1:02d}-01', str(dt.date(int(y_) + (int(n_) == 4), (int(n_) * 3) % 12 + 1, 1) - dt.timedelta(days=1))
    workers = []
    for p in truth.people:
        rows = truth.rows_for(person=p['id']); comps, ots = [], []
        # A worker enters the payload only when a payroll record received shows the worker.
        if p.get('on_register') is False or not any(reg_key(p['entity'], q) for q in {r['quarter'] for r in rows}): continue
        first_cell = None
        for q in sorted({r['quarter'] for r in rows}):
            k = reg_key(p['entity'], q)
            if not k: continue
            qr = [r for r in rows if r['quarter'] == q]
            spans = [[r for r in qr if r['pay_date'] < truth.period_start], [r for r in qr if truth.period_start <= r['pay_date'] <= truth.period_end], [r for r in qr if r['pay_date'] > truth.period_end]]
            for xr in [g_ for x in spans if x for g_ in cut(x, k)]:
                ps, pe = min(r['pay_date'] for r in xr), max(r['pay_date'] for r in xr)
                if plan[k]['type'] == 'payroll_summary_pdf':
                    # a quarterly summary prints no check dates, so the entry covers the quarter it is printed for, when the whole quarter is in the policy period
                    qs_, qe_ = dt.date.fromisoformat(qb_(q)[0]), dt.date.fromisoformat(qb_(q)[1])
                    if truth.period_start <= qs_ and qe_ <= truth.period_end: ps, pe = qs_, qe_
                first_cell = first_cell or next((c_ for c_ in cells(k, q, p['id'], xr, 'name') if c_), None)
                tot = lambda k_: m(sum((r[k_] for r in xr), D(0)))
                ot = tot('ot_pay'); sep = p.get('overtime_shown_separately', True)
                reg_c, ot_c, gross_c = cells(k, q, p['id'], xr, 'regular'), cells(k, q, p['id'], xr, 'overtime'), cells(k, q, p['id'], xr, 'gross')
                entries = [('regular', tot('reg_pay') if sep else tot('reg_pay') + ot, reg_c, None)]
                if sep and ot:
                    entries += [('overtime_straight', m(ot * 2 / 3), ot_c, 'Two thirds of the overtime pay printed for the worker'),
                                ('overtime_premium', m(ot / 3), ot_c, 'One third of the overtime pay printed for the worker')]
                for comp, col in (('bonus', 'bonus'), ('service_charge', 'service_charge'), ('tips', 'tips')):
                    plain = [r for r in xr if not (col == 'bonus' and r.get('component'))]       # a component row is listed under its own name below
                    amt = m(sum((r[col] for r in plain), D(0)))
                    if not amt: continue
                    cs_ = cells(k, q, p['id'], plain, col)
                    if all(cs_): entries.append((comp, amt, cs_, None))
                    else: entries.append((comp, amt, gross_c + reg_c + ot_c, f'Gross pay less regular and overtime pay, since the record prints no {col.replace("_", " ")} column'))
                for cname in sorted({r['component'] for r in xr if r.get('component')}):
                    rc = [r for r in xr if r.get('component') == cname]; det = next((r['detail'] for r in rc if r.get('detail')), None)
                    if cname == 'double_time':      # overtime paid at twice the rate, printed on its own line: half is straight pay and half is the premium
                        dtp = m(sum((r['bonus'] for r in rc), D(0))); dcs = cells(k, q, p['id'], rc, 'bonus'); half = m(dtp / 2)
                        entries += [('overtime_straight', half, dcs, 'One half of the double time pay printed for the worker'), ('overtime_premium', half, dcs, 'One half of the double time pay printed for the worker')]
                        ots.append({'period': q, 'period_start': str(ps), 'period_end': str(pe), 'overtime_total': cited(float(dtp), dcs), 'premium_portion': derived(float(half), 'One half of the double time pay printed for the worker', dcs),
                                    'shown_separately': derived(True, 'The record prints the double time pay on its own line', dcs), 'double_time_pay': cited(float(dtp), dcs),
                                    'record_basis': derived('combined_total', 'The record prints the total paid, and not the premium part', dcs), 'rate_increase': derived(True, 'Double time is paid at twice the regular rate', dcs)})
                        continue
                    entries.append((cname, m(sum((r['bonus'] for r in rc), D(0))), cells(k, q, p['id'], rc, 'bonus'), None, det, cells(k, q, p['id'], rc, 'memo')))
                ins = p['class']['insured']
                hrs_ = {c_: (tot(k__), cells(k, q, p['id'], [r_ for r_ in xr if r_[k__]], k__)) for c_, k__ in (('regular', 'reg_hours'), ('overtime_straight', 'ot_hours'))}   # a row with no hours prints no cell
                for comp, amt, cs_, formula, *more in entries:
                    if not amt: continue
                    left_ = D(str(amt))
                    for i_, (code, share) in enumerate([(ins, None)] if not isinstance(ins, dict) else list(ins.items())):
                        # the shares of a pay entry add up to the pay the record prints: the last share takes the rounding remainder
                        part = amt if share is None else (m(D(str(amt)) * D(str(share))) if i_ < len(ins) - 1 else left_); left_ -= D(str(part)) if share is not None else D(0)
                        f_ = formula if share is None else f'{share} of the amount, by the share of payroll the insured reports in class {code}' + (f'. {formula}' if formula else '')
                        comps.append({'period': q, 'period_start': str(ps), 'period_end': str(pe), 'component': comp, 'state': p['state'], 'class_code': code,
                                      'amount': cited(float(part), cs_, formula=f_), **({'hours': cited(float(hrs_[comp][0]), hrs_[comp][1])} if share is None and comp in hrs_ and hrs_[comp][0] and all(hrs_[comp][1]) else {}),
                                      **({'detail': derived(more[0], 'The kind of pay the record describes on the check', [c_ for c_ in more[1] if c_])} if more and more[0] else {})})
                if ot and sep:
                    ots.append({'period': q, 'period_start': str(ps), 'period_end': str(pe), 'overtime_total': cited(float(ot), ot_c),
                                'premium_portion': derived(float(m(ot / 3)), 'One third of the overtime pay printed for the worker', ot_c),
                                'shown_separately': derived(True, 'The record prints overtime pay in its own column for each worker', [loc(k, 'column[Overtime]')])})
        # Pay the payroll records leave out, which another document shows. It is cited to that document.
        for it in spec.get('off_payroll', []):
            if it['person'] != p['id']: continue
            part = loc(it['doc'], f"cell[{it['cell'][0]}][{it['cell'][1]}]"); d_ = dt.date.fromisoformat(it['date'])
            if not part: continue
            ins_ = p['class']['insured']
            for code, share in ([(ins_, None)] if not isinstance(ins_, dict) else list(ins_.items())):
                amt_ = D(str(it['amount'])) if share is None else m(D(str(it['amount'])) * D(str(share)))
                comps.append({'period': f'{d_.year}-Q{(d_.month - 1) // 3 + 1}', 'period_start': str(d_), 'period_end': str(d_), 'component': it['component'], 'state': p['state'], 'class_code': code,
                              'in_payroll_records': derived(False, 'The payroll register does not show this pay. Another record does', [part]), 'amount': cited(float(amt_), [part]) if share is None else cited(float(amt_), [part], formula=f'{share} of the amount, by the share of payroll the insured reports in class {code}'), **({'detail': derived(it['detail'], 'The kind of pay the record describes', [part])} if it.get('detail') else {})})
        ssn = ui_rows.get(p['ssn'][-4:], [])
        ssn_part = loc(*ssn[0]) if ssn else None
        if ssn_part: ssn_part = dict(ssn_part, raw=ssn_part['raw'][-4:])   # the full number is masked at extraction
        dept_part = next((loc(reg_key(p['entity'], q), f"row[{r['pay_date']}][{p['id']}].dept") for q in sorted({r['quarter'] for r in rows}) for r in rows if r['quarter'] == q and reg_key(p['entity'], q)), None)
        cls_src = {'source_class': 'derived', 'formula': (f"The class the insured reports for department {p.get('dept', '')}" if p['class']['insured'] is not None
                   else f"Department {p.get('dept', '')} falls in no rated class under this line"), 'parts': [dept_part] if dept_part else []}
        w = {'worker_id': p['id'], 'name': cited(p['name'], [first_cell]) if first_cell else E(None), 'ssn_last4': cited(p['ssn'][-4:], [ssn_part], 0.95) if ssn_part else E(None),
             'entity_id': p['entity'], 'title': E(None),
             'worker_type': derived('officer' if p.get('officer') else 'migrant_seasonal' if p.get('migrant') else 'employee', 'Listed on the officer record' if p.get('officer') else 'The register lists the worker in the seasonal harvest department' if p.get('migrant') else 'Paid through payroll and not listed as an officer', [first_cell]),
             'pay_components': comps, 'overtime': ots,
             'class_assignments': [{'state': p['state'], 'class_code': c_, 'source': cls_src} for c_ in ([p['class']['insured']] if not isinstance(p['class']['insured'], dict) else p['class']['insured'])]}
        # Hours a job log records on a kind of work, with the class the insured reports for the worker. The job log is cited cell by cell.
        for it in spec.get('job_log', []):
            if it['person'] != p['id']: continue
            part = loc(it['doc'], f"cell[{it['cell'][0]}][{it['cell'][1]}]")
            if not part: continue
            ins_ = p['class']['insured']
            w['class_assignments'].append({'state': p['state'], 'class_code': ins_ if isinstance(ins_, str) else sorted(ins_)[0], 'period_start': it['from'], 'period_end': it['to'], 'hours': cited(float(it['hours']), [part]),
                                           'source': {'source_class': 'derived', 'formula': 'The class the insured reports for the worker, with the hours the job log records for these weeks', 'parts': [part]}})
        # Weekly pay, for the New York cap: each check pays two weeks, each half of the pay less the premium part of overtime, at the job site the worker was on that week.
        if spec.get('ny_weekly') and not p.get('officer'):
            w['weekly_pay'] = []
            for r_ in truth.rows_for(person=p['id'], policy_only=True):
                k_ = reg_key(p['entity'], r_['quarter'])
                if not k_: continue
                parts_ = [x_ for x_ in (cells(k_, r_['quarter'], p['id'], [r_], 'regular') + cells(k_, r_['quarter'], p['id'], [r_], 'overtime') if r_['ot_pay'] else cells(k_, r_['quarter'], p['id'], [r_], 'regular')) if x_]
                hp_ = [x_ for x_ in cells(k_, r_['quarter'], p['id'], [r_], 'reg_hours') + (cells(k_, r_['quarter'], p['id'], [r_], 'ot_hours') if r_['ot_hours'] else []) if x_]
                pay_ = r_['reg_pay'] + r_['ot_pay'] - m(r_['ot_pay'] / D(str(3))); hrs_ = D(str(r_['reg_hours'])) + D(str(r_['ot_hours']))
                for back_ in (7, 0):
                    we_ = r_['pay_date'] - dt.timedelta(days=back_)
                    site_ = next((j_['jobsite'] for j_ in p.get('jobs', []) if j_['from'] <= str(we_) <= j_['to']), p.get('default_jobsite'))
                    ent_ = {'week_ending': derived(str(we_), 'The check pays two weeks. The Friday it is dated ends the second, and the Friday before ends the first', parts_[:1]),
                            'class_code': E(p['class']['audited'] if isinstance(p['class']['audited'], str) else sorted(p['class']['audited'])[0], None, sysref('policy.json', 'PP-1')),
                            'amount': derived(float(m(pay_ / 2)), 'Half of the pay the register prints for the check, less the premium part of the overtime pay', parts_),
                            'hours': derived(float(hrs_ / 2), 'Half of the hours the register prints for the check', hp_)}
                    if site_: ent_['jobsite_id'] = site_
                    w['weekly_pay'].append(ent_)
        # Where the worker works: the location the worker's department belongs to. A policy with several locations needs it, for the rule that gives a worker the governing class of his location.
        if len(spec.get('locations', [])) > 1 and dept_part and p.get('location'):
            w['location_id'] = derived(p['location'], "The location whose staff the worker's department belongs to, from the location list and the department on the register", [dept_part])
        # What the worker does: a position description, or the work a job log records. The description is cited, and so is the department that links it to the worker.
        de_ = p.get('duties_evidence')
        if de_ and loc(de_['doc'], de_['field']):
            part_ = loc(de_['doc'], de_['field']); lk_ = [part_, dept_part]
            more_ = [loc(de_['doc'], f"{de_['field']}+{i_}") for i_ in range(1, 6)]; more_ = [x_ for x_ in more_ if x_]      # a printed paragraph that wraps onto more lines
            duty_ = {'description': cited(' '.join([part_['raw']] + [x_['raw'] for x_ in more_]), [part_] + more_, formula='The lines of the paragraph, joined') if more_ else cited(part_['raw'], [part_])}
            for f_, why_ in (('activity', 'The kind of work the description names'), ('role', 'The position the description is for'), ('basic_class', 'The class of the insured\'s basic business that the work belongs to'), ('separate_class', 'The separate class the work would take')):
                if p.get(f_): duty_[f_] = derived(p[f_], why_, lk_)
            w.setdefault('duties', []).append(duty_)
        for it in spec.get('job_log', []):
            if it['person'] != p['id'] or not it.get('work_cell'): continue
            part_ = loc(it['doc'], f"cell[{it['cell'][0]}][{it['work_cell']}]"); per_ = next((x for x in p['class'].get('audited_periods', []) if x.get('activity')), {})
            if part_:
                duty_ = {'description': cited(part_['raw'], [part_]), 'period_start': it['from'], 'period_end': it['to']}
                if per_.get('activity'): duty_['activity'] = derived(per_['activity'], 'The kind of work the job log records', [part_])
                if per_.get('basic_class'): duty_['basic_class'] = derived(per_['basic_class'], "The class of the insured's basic business that the work belongs to", [part_])
                if per_.get('construction_class'): duty_['construction_class'] = derived(per_['construction_class'], 'The class of the construction work the job log records', [part_])
                w.setdefault('duties', []).append(duty_)
        # A worker whose hours a record splits by state (a delivery log, say): one assignment for each state, with its hours cited cell by cell.
        se_ = p.get('state_evidence')
        if se_:
            ins_ = p['class']['insured']; cc_ = ins_ if isinstance(ins_, str) else sorted(ins_)[0]; assigned = []
            for st_, col_ in se_['cols'].items():
                part_ = loc(se_['doc'], f"cell[{se_['row']}][{col_}]")
                if part_: assigned.append({'state': st_, 'class_code': cc_, 'hours': cited(float(D(part_['raw'].replace(',', ''))), [part_]),
                                           'source': {'source_class': 'derived', 'formula': 'The class the insured reports for the worker, with the hours the record shows in this state', 'parts': [part_]}})
            if assigned: w['class_assignments'] = assigned
        workers.append(w)

    iso = lambda t: f'{t[6:10]}-{t[0:2]}-{t[3:5]}'
    for w, p in [(w, truth.person(w['worker_id'])) for w in workers]:
        es = p.get('exception_support')
        if es:
            fd, sd = src(es['doc'], es['duties_field']); fl, sl = src(es['doc'], es['location_field'])
            w['exception_support'] = {'class_code': derived(p['class']['insured'], 'The class the insured reports for the worker on its payroll report', [loc(spec['self_audit_doc'], 'insured_name')]),
                                      'separated_work_area': E(es['separated'], fl['raw'] if fl else None, sl, 0.86), 'field_duties': E(es['field_duties'], fd['raw'] if fd else None, sd, 0.84)}
        if 'division_support' in p:
            ds = p['division_support']
            if ds['records_by_class']:
                # a judgement on the record: the worker's printed hours by class, each cited
                hrs = [loc(ds['doc'], f['field']) for f in by_key[ds['doc']]['fields'] if f['field'].startswith(f"row[{p['id']}]") and '.hours[' in f['field']] if ds['doc'] in by_key else []
                w['division_support'] = {'records_by_class': derived(True, "The task time report gives the worker's hours by class code for each quarter", hrs)}
            else: w['division_support'] = {'records_by_class': E(False, 'No time records by task among records received', {'source_class': 'derived', 'note': 'All records received were searched'})}
    forms_by_name = {}
    for d_ in spec['documents']:
        if d_['type'] == 'irs_1099_set' and d_['key'] in by_key:
            for i_, f_ in enumerate(d_['forms']):
                # the page a recipient's form is on, as the labels record it
                pg_ = next((fl['page'] for fl in by_key[d_['key']]['fields'] if fl['field'] == f"recipient_name[{f_['name'].title()}]"), i_ + 1)
                forms_by_name[f_['name'].upper()] = (d_['key'], pg_, f_)
    def form_facts(name):
        hit = forms_by_name.get(name.upper())
        if not hit: return {'fein': E(None), 'ssn_last4': E(None)}, []
        k_, page, f_ = hit; tin, stin = src(k_, f"recipient_tin[{f_['name'].title()}]")
        doc_src = {'source_class': 'document', 'document_id': case.doc_ids[k_], 'page': page}
        nm_ = f_['name'].title()
        return tax_id(tin['raw'] if tin else None, stin or doc_src), [addr_entry(f_['address'], f_['city'], doc_src, 0.95, [loc(k_, f'recipient_address[{nm_}]'), loc(k_, f'recipient_city[{nm_}]')])]
    same = lambda a, b: re.sub(r'[^a-z0-9]', '', (a or '').lower()) == re.sub(r'[^a-z0-9]', '', (b or '').lower())
    subs = []
    for s_ in truth.subcontractors:
        cov = []
        if s_.get('certificate_doc') and s_['certificate_doc'] in by_key:
            k = s_['certificate_doc']; fi, si = src(k, 'insured_name')
            for i in range(len(s_['certificate']['lines'])):
                ct, s0 = src(k, f'coverage[{i}].coverage_type'); ef, s1 = src(k, f'coverage[{i}].effective_date'); xp, s2 = src(k, f'coverage[{i}].expiration_date')
                cov.append({'coverage_type': E(ct['value'], ct['raw'], s0, 0.97), 'effective_date': E(iso(ef['raw']), ef['raw'], s1, 0.97), 'expiration_date': E(iso(xp['raw']), xp['raw'], s2, 0.97),
                            'insured_name_on_certificate': E(fi['raw'], source=si, conf=0.97),
                            'insured_address_on_certificate': addr_entry(s_['certificate']['insured_addr'], s_['certificate']['insured_city'], {'source_class': 'document', 'document_id': case.doc_ids[k], 'page': 1}, 0.95,
                                                                         [loc(k, 'insured_address'), loc(k, 'insured_city')])['address'] if s_['certificate'].get('insured_addr') else E(None)})
        pays = []
        for pm in s_['payments']:
            f_, sp = src(spec['ledger_doc'], f"payment[{pm['check']}]")
            row = {'payment_date': cited(pm['date'], [loc(spec['ledger_doc'], f"payment[{pm['check']}].date")]), 'amount': E(float(D(str(pm['amount']))), f_['raw'] if f_ else None, sp, 0.99),
                   'invoice_ref': cited(pm['memo'], [loc(spec['ledger_doc'], f"payment[{pm['check']}].memo")])}
            inv = s_.get('invoice_docs', {}).get(pm['check'])
            # Work dates take their raw text from the invoice's work period as printed.
            wp = src(inv, 'work_period')[0] if inv else None; ws_src = {'source_class': 'document', 'document_id': case.doc_ids[inv], 'page': 1} if inv else None
            wp_part = loc(inv, 'work_period') if inv else None
            row['work_start'] = cited(pm['work_start'], [wp_part], 0.95) if wp_part else E(None)
            row['work_end'] = cited(pm['work_end'], [wp_part], 0.95) if wp_part else E(None)
            pays.append(row)
        st_src = {'source_class': 'document', 'document_id': case.doc_ids[s_['type_doc']]} if s_.get('type_doc') else None
        ids_, addrs_ = form_facts(s_['legal_name'])
        w9_ = s_.get('w9_doc') if s_.get('w9_doc') in by_key else None
        if w9_:
            tin_part = loc(w9_, 'w9_tin')
            if tin_part and re.fullmatch(r'\d{2}-\d{7}', tin_part['raw']): ids_ = {'fein': cited(tin_part['raw'], [tin_part]), 'ssn_last4': E(None)}
            elif tin_part: ids_ = {'fein': E(None), 'ssn_last4': cited(tin_part['raw'][-4:], [dict(tin_part, raw=tin_part['raw'][-4:])], 0.97)}
            a_, c_ = loc(w9_, 'w9_address'), loc(w9_, 'w9_city')
            if a_ and c_: addrs_ = addrs_ + [addr_entry(a_['raw'], c_['raw'], None, 0.97, [a_, c_])]
        cert = s_.get('certificate') or {}
        # A certificate's address is the subcontractor's own only when the certificate names the subcontractor.
        if s_.get('certificate_doc') in by_key and cert.get('insured_addr') and same(cert.get('insured'), s_['legal_name']):
            addrs_ = [addr_entry(cert['insured_addr'], cert['insured_city'], {'source_class': 'document', 'document_id': case.doc_ids[s_['certificate_doc']], 'page': 1}, 0.95,
                                 [loc(s_['certificate_doc'], 'insured_address'), loc(s_['certificate_doc'], 'insured_city')])] + addrs_
        name_part = next((x for x in ([loc(w9_, 'w9_name')] if w9_ else []) + [loc(hit_[0], f"recipient_name[{hit_[2]['name'].title()}]") for hit_ in [forms_by_name.get(s_['legal_name'].upper())] if hit_]
                          + ([loc(s_['certificate_doc'], 'insured_name')] if s_.get('certificate_doc') in by_key and same(cert.get('insured'), s_['legal_name']) else [])
                          + [loc(spec['ledger_doc'], f"payment[{s_['payments'][0]['check']}].name")] if x), None)
        subs.append({'sub_id': s_['id'], 'legal_name': cited(s_['legal_name'], [name_part]) if name_part else E(None), **ids_, 'addresses': addrs_, 'payments': pays,
                     'subcontract_type': (cited(s_['subcontract_type'], [loc(s_['type_doc'], 'subcontract_type')], 0.9) if loc(s_['type_doc'], 'subcontract_type') else derived(s_['subcontract_type'], f"Read from the description of the work on {case.doc_ids[s_['type_doc']]}")) if s_.get('type_doc') in by_key else E(None), 'labor_amount': E(None), 'coverage': cov})
    payees = []
    for x in spec.get('payees_1099', []):
        fn, sn = src(x['doc'], f"recipient_name[{x['name'].title()}]"); fa, sa = src(x['doc'], f"box1_amount[{x['name'].title()}]")
        ids_, addrs_ = form_facts(x['name'])
        payees.append({'payee_id': x['payee_id'], 'name': E(fn['raw'], source=sn, conf=0.99), **ids_, 'addresses': addrs_, 'amount': E(float(D(str(fa['value']))), fa['raw'], sa, 0.99),
                       'own_business_registration': (derived(x['own_business_registration'], 'The W-9 gives the federal tax classification of an individual, not a business', [loc(x['w9_doc'], 'w9_tax_class')])
                                          if x.get('w9_doc') in by_key else derived(x['own_business_registration'], f"Judged from {case.doc_ids[x['registration_doc']]}, the registration record received")) if x.get('registration_doc') else E(None),
                       'own_coverage': derived(x.get('own_coverage'), f"Judged from {case.doc_ids[x['coverage_doc']]}, the evidence of coverage received") if x.get('coverage_doc') else E(None),
                       'written_contract': derived(x.get('written_contract'), f"Judged from {case.doc_ids[x['contract_doc']]}, the agreement received") if x.get('contract_doc') else E(None),
                       'works_like_employee': derived(x['works_like_employee'], f"Judged from {case.doc_ids[x['conduct_doc']]}, the record of how the work was done") if x.get('conduct_doc') else E(None),
                       **({'payments': [{'payment_date': cited(pm['date'], [loc(spec['ledger_doc'], f"payment[{pm['check']}].date")]), 'amount': E(float(D(str(pm['amount']))), src(spec['ledger_doc'], f"payment[{pm['check']}]")[0]['raw'] if src(spec['ledger_doc'], f"payment[{pm['check']}]")[0] else None, src(spec['ledger_doc'], f"payment[{pm['check']}]")[1], 0.99)}
                                         for pm in x['payments'] if src(spec['ledger_doc'], f"payment[{pm['check']}]")[0] and loc(spec['ledger_doc'], f"payment[{pm['check']}].date")]} if x.get('ledger_payments') and spec.get('ledger_doc') in by_key else {})})
    sd = spec.get('source_documents', {})
    if sd.get('w3') in by_key:
        y = plan[sd['w3']]['year']; sources.append({'source_type': 'w3', 'entity_id': plan[sd['w3']]['entity'], 'period_start': derived(f'{y}-01-01', f'Calendar year {y} of the Form W-3'), 'period_end': derived(f'{y}-12-31', f'Calendar year {y} of the Form W-3'), 'amount': doc_value(sd['w3'], 'box5_medicare_wages')})
    if sd.get('general_ledger') in by_key:
        k = sd['general_ledger']; y = plan[k]['year']; tot = sum((D(str(f['value'])) for f in by_key[k]['fields'] if f['field'].startswith('wages_') or f['field'].startswith('officer_')), D(0))
        sources.append({'source_type': 'general_ledger', 'entity_id': plan[k]['entity'], 'period_start': derived(f'{y}-01-01', f'Year {y} of the trial balance'), 'period_end': derived(f'{y}-12-31', f'Year {y} of the trial balance'),
                        'amount': cited(float(tot), [loc(k, f['field']) for f in by_key[k]['fields'] if f['field'].startswith('wages_') or f['field'].startswith('officer_')])})
    if sd.get('tax_return') in by_key:
        k = sd['tax_return']; y = plan[k]['year']; tot = sum((D(str(f['value'])) for f in by_key[k]['fields'] if f['field'] in ('officer_compensation', 'salaries_wages')), D(0))
        sources.append({'source_type': 'tax_return', 'entity_id': plan[k]['entity'], 'period_start': derived(f'{y}-01-01', f'Tax year {y} of the return'), 'period_end': derived(f'{y}-12-31', f'Tax year {y} of the return'),
                        'amount': cited(float(tot), [loc(k, 'officer_compensation'), loc(k, 'salaries_wages')])})

    ent_by_name = {e['name']: eid for eid, e in truth.entities.items()}
    def acquired_on(eid):
        """The day the insured bought an entity, as the purchase agreement prints it."""
        raw_ = (spec.get('acquisition') or {}).get(eid)
        if not raw_: return {}
        part_ = next((loc(k_, 'acquisition_date') for k_ in by_key if loc(k_, 'acquisition_date')), None)
        iso_ = f'{raw_[6:10]}-{raw_[0:2]}-{raw_[3:5]}'
        return {'acquired_on': derived(iso_, 'The closing date in the purchase agreement', [part_])} if part_ else {}
    ent_seen = []
    for eid, e in truth.entities.items():
        k = next((k for k, d in plan.items() if d['type'] == 'irs_941' and d.get('entity') == eid and k in by_key), None)
        if not k: continue
        fn, sn = src(k, 'employer_name'); fe, se = src(k, 'employer_ein')
        page_src = {'source_class': 'document', 'document_id': sn['document_id'], 'page': sn.get('page', 1)}
        ent_seen.append({'entity_id': eid, 'name': E(fn['raw'], source=sn, conf=0.99), 'other_names': other_names_for(eid), 'fein': E(fe['raw'], fe['raw'], se, 0.97),
                         'addresses': [addr_entry(e['address'], e['city'], page_src, 0.95, [loc(k, 'employer_address'), loc(k, 'employer_city')])], 'first_period': plan[k]['quarter'],
                         **acquired_on(eid)})
    rel = lambda l: [dict(r, source={'source_class': 'document', 'document_id': l['document_id']}) for r in l.get('relations', [])]
    received = []
    for l in case.labels:
        r = {'document_id': l['document_id'], 'record_type': next((p_['doc_type'] for p_ in l['pages'] if p_['doc_type'] != 'blank_page'), 'blank_page') if l['pages'] else 'other',
             'legibility': derived('partial' if l.get('rendering') in ('scanned', 'faxed', 'phone_photo') else 'clear', 'Judged from the page images. Scanned, faxed and photographed pages are partly legible'),
             'received_date': E(plan.get(l['document_key'], {}).get('received', spec['audit']['records_received_date']), source=sysref('audit_workflow.json', 'RCV'))}
        if l.get('relations'): r['relations'] = rel(l)
        received.append(r)
    out = {
     'header': {'audit_id': spec['audit']['audit_id'], 'engagement_id': spec['audit']['engagement_id'], 'policy_number': pol['number'], 'line': line, 'audit_type': spec['audit']['audit_type'], 'stage': 'final', 'format_version': '0.3', 'profile': 'premium_audit'},
     'policy': {'named_insureds': [{'entity_id': e, 'name': S(truth.entities[e]['name']), 'other_names': other_names_for(e), 'fein': S(truth.entities[e]['ein']),
                                    'addresses': [addr_entry(truth.entities[e]['address'], truth.entities[e]['city'], sysref('policy.json', 'PP-1'))]} for e, _ in case.named],
                'period': {'effective_date': S(pol['effective']), 'expiration_date': S(pol['expiration'])}, 'cancellation': ({'is_cancelled': S(True), 'date': S(pol['cancellation']['date']), 'initiated_by': S(pol['cancellation']['initiated_by'])} if pol.get('cancellation') else {'is_cancelled': S(False)}),
                'endorsements': [{'endorsement_id': x['endorsement_id'], 'form_number': S(x['form_number']), 'effective_date': S(x['effective_date']), 'change_type': S(x['change_type']), 'detail': S(x['detail']), **({'waiver_type': S(x['waiver_type'])} if x.get('waiver_type') else {}), **({'classes': [S(c_) for c_ in x['classes']]} if x.get('classes') else {}), **({'count': S(float(x['count']))} if x.get('count') else {}), **class_change_fields(x)} for x in pol.get('endorsements', [])],
                'states_3a': [S(s) for s in pol['states_3a']], 'states_3c': {'rule': S(pol['states_3c']['rule']), 'states': [S(s) for s in pol['states_3c'].get('states', [])]}, 'stop_gap_states': [S(x) for x in pol.get('stop_gap_states', [])], 'federal_endorsements': [],
                'rating_plan': S(pol['rating_plan']), **({'deductible': {'amount': S(float(pol['deductible']['amount']))}} if pol.get('deductible') else {}), **({'long_term': {'months': S(pol['long_term']['months']), 'fixed_rate': S(bool(pol['long_term'].get('fixed_rate')))}} if pol.get('long_term') else {}), **({'voluntary_compensation': [{'group': cited(g_['group'], [loc(g_['doc'], g_['group_field'])]), 'state_law': S(g_['state_law']), 'class_code': S(g_['class_code']), 'payroll': cited(float(D(loc(g_['doc'], g_['payroll_field'])['raw'].replace(',', ''))), [loc(g_['doc'], g_['payroll_field'])])} for g_ in pol['voluntary_compensation']]} if pol.get('voluntary_compensation') else {}), **({'assigned_risk': {'is_assigned_risk': S(True), 'plan_name': S(pol['assigned_risk']['plan'])}} if pol.get('assigned_risk') else {}), **({'premium_credits': [credit_entry(c_) for c_ in pol['premium_credits']]} if pol.get('premium_credits') else {}), **({'audit_period': {'from': E(pol['audit_period']['from'], source=sysref('audit_workflow.json', 'AP')), 'to': E(pol['audit_period']['to'], source=sysref('audit_workflow.json', 'AP'))}} if pol.get('audit_period') else {}), **({'wage_credit_program': S(pol['wage_credit_program'])} if pol.get('wage_credit_program') else {}),
                'estimated_exposure': [{'state': S(e['state']), 'class_code': S(e['class_code']), 'basis': S(e.get('basis', 'payroll')), 'amount': S(float(e['amount'])), 'rate': S(float(ev.rate(e['state'], e['class_code'])))} for e in pol['estimates']],
                'rating_factors': [{'state': S(pol['primary_state']), 'experience_mod': S(float(pol.get('experience_mod', '1.00'))), **({'schedule_rating': S(float(pol['schedule_rating']['inception_percent']))} if pol.get('schedule_rating') else {}), 'premium_discount_ref': S('reference pack premium_discount, type_a'), **({'assessments': [{'name': S('Assigned risk adjustment program surcharge'), 'rate': S(float(pol['assigned_risk']['surcharge_factor']))}]} if pol.get('assigned_risk') else {})}],
                'locations': [{'location_id': x['location_id'], 'state': S(x['state']), 'city': S(x['city'])} for x in spec.get('locations', [])],
                **({'employers_liability_limits': {k: S(float(v)) for k, v in pol['employers_liability_limits'].items()}} if pol.get('employers_liability_limits') else {}),
                **({'stop_gap_estimates': [{'state': S(st_), 'amount': S(float(D(str(v_))))} for st_, v_ in pol['stop_gap_estimates'].items()]} if pol.get('stop_gap_estimates') else {}),
                'carrier': S(ev.carrier)},
     'billing': {'deposit_premium': E(float(figs['deposit']), None, sysref('billing.json', 'INV-1')),
                 'interim_adjustments': [{'period_start': E(r_['month'] + '-01', source=sysref('billing.json', f"MR-{r_['month']}")), 'period_end': E(r_['period_end'], source=sysref('billing.json', f"MR-{r_['month']}")),
                                          'amount': E(float(r_['billed']), source=sysref('billing.json', f"MR-{r_['month']}")),
                                          **({'reported_payroll': rp_} if (rp_ := monthly_payroll(r_)) else {})} for r_ in spec.get('monthly_reports', [])]
                                        + [{'period_start': E(x['period_start'], source=sysref('billing.json', x['adjustment_id'])), 'period_end': E(x['period_end'], source=sysref('billing.json', x['adjustment_id'])),
                                            'amount': E(float(x['amount']), x['amount'], sysref('billing.json', x['adjustment_id']))}
                                           for x in json.load(open(os.path.join(case.dir, 'systems', 'billing.json'))).get('interim_adjustments', [])]},
     'audit_workflow': {'records_requested': [{'record_type': canonical(t), 'requested_date': E(spec['audit']['requested_date'], source=sysref('audit_workflow.json', 'RQ'))} for t in spec['audit']['records_requested']],
                        'attempts': [{'attempt_date': E(a['attempt_date'], source=sysref('audit_workflow.json', f'AT{i}')), 'method': E(a['method'], source=sysref('audit_workflow.json', f'AT{i}'))} for i, a in enumerate(spec['audit']['attempts'])],
                        **({'notice': {'sent_at': E(spec['audit']['notice']['sent_at'], source=sysref('audit_workflow.json', 'NTC')), 'method': E(spec['audit']['notice']['method'], source=sysref('audit_workflow.json', 'NTC'))}} if spec['audit'].get('notice') else {}),
                        **({'dispute_date': E(spec['revision']['dispute_date'], source=sysref('audit_workflow.json', 'DSP'))} if (spec.get('revision') or {}).get('_running') == 'revised' and spec['revision'].get('dispute_date') else {})},
     'records': {'received': received, 'entities_in_records': ent_seen, 'other_parties': other_parties(), 'operations_description': (cited(spec['operations_description'], para_parts(spec['operations_source'], spec['operations_description']), 0.9) if para_parts(spec['operations_source'], spec['operations_description'])
                                   # a description written from several printed clues is derived, and cites each clue
                                   else derived(spec['operations_description'], 'A summary of the operations the records show', [loc(k_, f_) for k_, f_ in spec['operations_evidence']]) if spec.get('operations_evidence')
                                   else E(spec['operations_description'], source={'source_class': 'document', 'document_id': case.doc_ids[spec['operations_source']]}, conf=0.9))},
     'sources': {'payroll': sources, 'sales': []}, 'workers': workers,
     'officers': [{**({'worker_id': p['id']} if p['id'] in {w_['worker_id'] for w_ in workers} else {'name': E(p['name'], source=sysref('underwriting.json', 'SUB')), 'entity_id': p['entity']}), 'addresses': officer_addresses(p['name']), 'title': officer_title(p), 'entity_type': E(p['officer']['entity_type'], source=sysref('policy.json', 'PP-1')),
                   'state': E(p['state'], source=sysref('policy.json', 'PP-1')), 'election': E(p['officer']['election'], source=sysref('policy.json', 'PP-1')),
                   **({'election_expires': exemption_expiry(p)} if p['officer'].get('excluded_until') and exemption_expiry(p) else {})} for p in truth.people if p.get('officer')]
                 + [{'name': E(o['name'], source=sysref('underwriting.json', 'SUB')), 'addresses': officer_addresses(o['name']), 'entity_id': ent_by_name[o['company']], 'title': E(o['title'], source=sysref('underwriting.json', 'SUB')), 'election': E(None)}
                    for o in spec.get('underwriting', {}).get('officers', [])
                    # An officer already on the payroll for the same entity is not listed twice.
                    if (o['name'], ent_by_name[o['company']]) not in {(p['name'], p['entity']) for p in truth.people if p.get('officer')}],
     'subcontractors': subs, 'payees_1099': payees,
     'casual_labor': [{'period': f"{c['date'][:4]}-Q{(int(c['date'][5:7]) - 1) // 3 + 1}",
                       # each cash payment cites its amount cell in the ledger
                       'amount': cited(float(c['amount']), [loc(spec['ledger_doc'], f"payment[{c['check']}]")], 0.99) if loc(spec['ledger_doc'], f"payment[{c['check']}]")
                                 else E(float(c['amount']), f"-{float(c['amount']):,.2f}", {'source_class': 'document', 'document_id': case.doc_ids[spec['ledger_doc']], 'note': f"Check {c['check']}, {c['memo']}"}, 0.99)}
                      for c in spec.get('cash_payments', []) if truth.period_start <= dt.date.fromisoformat(c['date']) <= truth.period_end]
                     + [{'amount': cited(float(x['amount']), [loc(spec['crew_list']['doc'], x['field'])], 0.6)} for x in spec.get('crew_list', {}).get('entries', []) if loc(spec['crew_list']['doc'], x['field'])],
     'leased_labor': [leased_firm(l) for l in spec.get('leased_labor', [])], 'jobsites': jobsites_from_list(),
     'underwriting': {'operations_description': E(spec.get('underwriting', {}).get('operations_description'), source=sysref('underwriting.json', 'SUB'))},
     **({'prior_audit': prior_audit()} if prior_audit() else {}),
     'claims': [{'claim_id': c['claim_id'], 'date_of_loss': E(c['date_of_loss'], source=sysref('claims.csv', c['claim_id'])), 'claimant_name': E(c['claimant_name'], source=sysref('claims.csv', c['claim_id'])),
                 'claimant_last4': claim_last4(c),
                 'employer_entity_id': c['employer_entity_id'], 'occupation': E(c['occupation'], source=sysref('claims.csv', c['claim_id'])), 'accident_state': E(c['accident_state'], source=sysref('claims.csv', c['claim_id']))} for c in truth.claims]}
    # ---- records that split a worker's time or miles: hours by class (task time report), hours by work location, miles by state (dispatch summary)
    QROW = re.compile(r'^row\[(.+?)\]\[(\d{4}) Q(\d)\]\.(hours|miles)\[(.+)\]$')
    state_by_name = {r_['name']: r_['state'] for r_ in case.pack.rows['jurisdictions']}
    def qbounds(y_, q_):
        return f'{y_}-{(int(q_) - 1) * 3 + 1:02d}-01', str(dt.date(int(y_) + (int(q_) == 4), (int(q_) * 3) % 12 + 1, 1) - dt.timedelta(days=1))
    for k_, d_ in plan.items():
        if k_ not in by_key or d_['type'] not in ('task_time_report', 'hours_by_location', 'dispatch_summary'): continue
        rows_ = {}
        for f_ in by_key[k_]['fields']:
            mo_ = QROW.match(f_['field'])
            if mo_: rows_.setdefault((mo_[1], mo_[2], mo_[3]), {})[(mo_[4], mo_[5])] = f_['field']
        for (id_, y_, q_), cols_ in rows_.items():
            ps_, pe_ = qbounds(y_, q_); w_ = next((x for x in workers if x['worker_id'] == id_), None); py_ = next((x for x in payees if x['payee_id'] == id_), None)
            tot_ = {c_: loc(k_, f"row[{id_}][{y_} Q{q_}].total_{c_}") for c_ in ('hours', 'miles')}
            for (kind_, label_), fld_ in sorted(cols_.items()):
                part_ = loc(k_, fld_); total_ = tot_[kind_]
                if not part_ or not total_: continue
                amt_ = float(D(part_['raw'].replace(',', ''))); share_ = round(amt_ / float(D(total_['raw'].replace(',', ''))), 2) if float(D(total_['raw'].replace(',', ''))) else 0.0
                if d_['type'] == 'task_time_report' and w_:
                    code_ = label_.split()[-1]; p_ = truth.person(id_)
                    w_['class_assignments'].append({'state': p_['state'], 'class_code': code_, 'period_start': ps_, 'period_end': pe_, 'hours': cited(amt_, [part_]),
                                                    'source': {'source_class': 'derived', 'formula': 'The class code named in the heading of the task time report, with the hours it prints for the worker', 'parts': [part_]}})
                elif d_['type'] == 'hours_by_location' and w_:
                    st_ = next((s_ for n_, s_ in state_by_name.items() if label_.startswith(n_)), None); p_ = truth.person(id_)
                    if st_:
                        ins_ = p_['class']['insured']; cc_ = ins_ if isinstance(ins_, str) else sorted(ins_)[0]
                        w_['class_assignments'].append({'state': st_, 'class_code': cc_, 'period_start': ps_, 'period_end': pe_, 'hours': cited(amt_, [part_]), 'share': derived(share_, 'The hours in the state over the total hours the record prints, to two decimals', [part_, total_]),
                                                        'source': {'source_class': 'derived', 'formula': 'The class the insured reports for the worker, with the hours the record shows in this state', 'parts': [part_]}})
                    else:
                        w_.setdefault('work_locations', []).append({'kind': derived('piers_and_vessels' if 'pier' in label_.lower() or 'vessel' in label_.lower() else 'land', 'The kind of work location named in the column heading', [part_]),
                                                                   'hours': cited(amt_, [part_]), 'period_start': ps_, 'period_end': pe_})
                elif d_['type'] == 'dispatch_summary':
                    st_ = label_; p_ = truth.person(id_) if w_ else None
                    if w_:
                        ins_ = p_['class']['insured']; cc_ = ins_ if isinstance(ins_, str) else sorted(ins_)[0]
                        w_['class_assignments'].append({'state': st_, 'class_code': cc_, 'period_start': ps_, 'period_end': pe_, 'miles': cited(amt_, [part_]), 'share': derived(share_, 'The miles in the state over the total miles the record prints, to two decimals', [part_, total_]),
                                                        'source': {'source_class': 'derived', 'formula': 'The class the insured reports for the worker, with the miles the dispatch record shows in this state', 'parts': [part_]}})
                    elif py_:
                        py_.setdefault('state_split', []).append({'state': derived(st_, 'The state named in the column heading of the mileage record', [part_]), 'miles': cited(amt_, [part_]), 'share': derived(share_, 'The miles in the state over the total miles the record prints, to two decimals', [part_, total_]),
                                                                  'period': f'{y_}-Q{q_}'})

    mc_ = spec.get('mercantile') or {}
    if mc_.get('evidence'):
        ev_ = mc_['evidence']
        out['operations'] = {'mercantile_receipts': [{'merchandise_type': cited(loc(ev_['doc'], f'cell[{i_}][0]')['raw'], [loc(ev_['doc'], f'cell[{i_}][0]')]),
                                                       'wholesale': derived(False, 'The report is of retail sales', [loc(ev_['doc'], ev_['heading'])]),
                                                       'amount': cited(float(D(loc(ev_['doc'], f'cell[{i_}][1]')['raw'].replace(',', ''))), [loc(ev_['doc'], f'cell[{i_}][1]')])} for i_ in ev_['rows']]}
    if spec.get('job_projects'):
        out['jobsites'] = []
        for j_ in spec['job_projects']:
            row_ = lambda c_: loc(j_['doc'], f"cell[{j_['row']}][{c_}]")
            ent_ = {'jobsite_id': j_['id'], 'name': cited(j_['name'], [row_(0)]), 'state': E(j_['state'], None, sysref('policy.json', 'PP-1')),
                    'project_type': derived(j_['project_type'], 'The type of project the job list prints for the job', [row_(2)])}
            if j_.get('wrap_up'):
                w_ = j_['wrap_up']; part_ = lambda f_: loc(w_['certificate_doc'], f_)
                ent_['wrap_up'] = {'program': cited(w_['program'], [part_('wrap_up_program')]), 'enrolled_from': cited(w_['enrolled_from'], [part_('wrap_up_from')]), 'enrolled_to': cited(w_['enrolled_to'], [part_('wrap_up_to')]),
                                   'certificate': [{'source_class': 'document', 'document_id': part_('wrap_up_program')['document_id']}]}
            out['jobsites'].append(ent_)
    if spec.get('farm'):
        fm_ = spec['farm']
        out.setdefault('operations', {})['farm_acreage'] = [{'operation': cited(o_['operation'], [loc(fm_['doc'], f"cell[{i_}][0]")]), 'acres': cited(float(D(o_['acres'])), [loc(fm_['doc'], f"cell[{i_}][1]")])} for i_, o_ in enumerate(fm_['operations'])]
    if spec.get('unclassified'):
        uc_ = spec['unclassified']; out.setdefault('operations', {})['class_candidates'] = [
            {'class_code': E(c_['class_code'], None, sysref('policy.json', 'PP-1')),
             'score': derived(float(c_['score']), 'How closely the wording of the class describes the business the records show, on a scale of 0 to 10', [loc(uc_['doc'], f_) for f_ in uc_['evidence']])} for c_ in uc_['candidates']]
    if spec.get('exposure_units'):
        out['exposure_units'] = []
        for u_ in spec['exposure_units']:
            rows_ = [loc(u_['doc'], f"cell[{i_}][3]") for i_ in range(len(u_['rows']))]
            n_ = (D(sum(r_['days'] for r_ in u_['rows'])) / D(365)).quantize(D('0.0001'))
            out['exposure_units'].append({'state': E(u_['state'], None, sysref('policy.json', 'PP-1')), 'class_code': E(u_['class_code'], None, sysref('policy.json', 'PP-1')),
                                          'unit': derived('vehicle', 'Each row of the fleet schedule is one vehicle', [loc(u_['doc'], 'cell[0][0]')]),
                                          'count': derived(float(n_), 'The days each vehicle was in service in the period, added up and divided by 365', rows_)})
    vc_ = [v_ for v_ in spec.get('vehicles_under_contract', []) if v_.get('evidence')]
    if vc_:
        out['contract_vehicles'] = []
        for v_ in vc_:
            e_ = v_['evidence']; at_ = lambda f_: loc(e_['doc'], f_); num_ = lambda f_: cited(float(D(at_(f_)['raw'].replace(',', ''))), [at_(f_)])
            out['contract_vehicles'].append({'vendor': derived(v_['name'], 'The hauler named in the heading of the contract hauling summary', [at_(e_['name'])]),
                                             'state': derived(v_['state'], 'The state of the deliveries the summary describes', [at_(e_['route'])]),
                                             'class_code': derived(v_['class_code'], 'The class the insured reports for its own delivery drivers in the state', [at_(e_['route'])]),
                                             'contract_price': num_(e_['price']), 'fuel_maintenance': num_(e_['fuel']),
                                             'coverage_shown': derived(False, 'The summary states that no certificate of insurance has been received', [at_(e_['no_certificate'])]), 'coverage_evidence': []})
    if line == 'GL':
        g = spec['gl_payload']; rows = []
        for r_ in g['basis_amounts']:
            f_, s_ = src(r_['doc'], r_['field']); cell = lambda col: loc(r_['doc'], f"row[{r_['class_code']}].{col}")
            # class, basis and amount are read from the worksheet row; the state is the policy's
            rows.append({'state': E(r_['state'], None, sysref('policy.json', 'PP-1')),
                         'class_code': cited(r_['class_code'], [cell('class')], 0.95) if cell('class') else E(r_['class_code'], source=s_),
                         'basis': cited(r_['basis'], [cell('basis')], 0.95) if cell('basis') else E(r_['basis'], source=s_),
                         'amount': cited(float(D(str(f_['value']))), [cell('amount')], 0.9) if cell('amount') else E(float(D(str(f_['value']))), f_['raw'], s_, 0.9), 'exclusions_applied': r_.get('exclusions', [])})
        cost = []
        for s__ in truth.subcontractors:
            tot = m(sum((D(str(p_['amount'])) for p_ in s__['payments'] if truth.period_start <= dt.date.fromisoformat(p_['date']) <= truth.period_end), D(0)))
            covered = all(p_.get('gl_covered', True) for p_ in s__['payments'])
            in_period = [p_ for p_ in s__['payments'] if truth.period_start <= dt.date.fromisoformat(p_['date']) <= truth.period_end]
            pay_parts = [loc(spec['ledger_doc'], f"payment[{p_['check']}]") for p_ in in_period]
            k_ = s__.get('certificate_doc') if s__.get('certificate_doc') in by_key else None
            gl_parts = [loc(k_, f'coverage[{i}].{x}') for i, ln in enumerate((s__.get('certificate') or {}).get('lines', [])) if ln.get('ctype') == 'general_liability' for x in ('effective_date', 'expiration_date')] if k_ else []
            memo_parts = [loc(spec['ledger_doc'], f"payment[{p_['check']}].memo") for p_ in in_period]; memo_parts = [x_ for x_ in memo_parts if x_]
            cost.append({'sub_id': s__['id'], **({'work_performed': derived(memo_parts[0]['raw'], 'The memo the ledger prints with the payments', memo_parts)} if memo_parts else {}), 'amount': cited(float(tot), pay_parts) if all(pay_parts) and pay_parts else E(float(tot), source={'source_class': 'document', 'document_id': case.doc_ids[spec['ledger_doc']], 'note': 'Sum of payments in the policy period'}),
                         'insured_for_gl': (derived(covered, f"The certificate names a different company, {(s__.get('certificate') or {}).get('insured')}", [loc(k_, 'insured_name')] + gl_parts)
                                            if k_ and not same((s__.get('certificate') or {}).get('insured'), s__['legal_name']) else
                                            derived(covered, 'Every payment falls within the general liability dates on the certificate' if covered else 'Some work falls outside the general liability dates on the certificate', gl_parts) if k_
                                            else derived(covered, 'No certificate among the records received'))})
        out['gl'] = {'basis_amounts': rows, 'subcontract_cost': cost}
        if spec.get('gl_ledger'):
            sl_ = []
            for g_ in spec['gl_ledger']:
                for i_, l_ in enumerate(g_['lines']):
                    c0_, c1_ = loc(g_['doc'], f'cell[{i_}][0]'), loc(g_['doc'], f'cell[{i_}][1]')
                    e_ = {'item': cited(l_['item'], [c0_]), 'amount': cited(float(D(str(l_['amount']))), [c1_]), 'include': derived(True, 'A line of the sales ledger of the class', [c0_]), 'class_code': E(g_['class_code'], None, sysref('policy.json', 'PP-1'))}
                    if l_.get('wholesale_value') is not None: e_['wholesale_value'] = cited(float(D(str(l_['wholesale_value']))), [loc(g_['doc'], f'cell[{i_}][2]')])
                    sl_.append(e_)
            out['gl']['sales_ledger'] = sl_
        if spec.get('gl_area'):
            out['gl']['spaces'] = []
            for a_ in spec['gl_area']:
                for i_, sp_ in enumerate(a_['spaces']):
                    out['gl']['spaces'].append({'class_code': E(a_['class_code'], None, sysref('policy.json', 'PP-1')), 'area': cited(float(D(str(sp_['area']))), [loc(a_['doc'], f'cell[{i_}][1]')]),
                                                **({'mechanical_area': cited(float(D(str(sp_['mechanical_area']))), [loc(a_['doc'], f'cell[{i_}][2]')])} if sp_.get('mechanical_area') is not None else {})})
        # The sales journal, month by month: each line is cited to its cell. The Rule 24 table, and not this record, says how each line counts.
        led = []
        for g_ in spec.get('gl_sales', []):
            ev_ = g_.get('evidence')
            if not ev_: continue
            months_ = [mo_ for mo_ in sorted(g_['months']) if truth.period_start <= dt.date.fromisoformat(mo_ + '-01') <= truth.period_end]
            for i_, mo_ in enumerate(months_):
                at_ = lambda col_: loc(ev_['doc'], f"cell[{i_}][{ev_['cols'][col_]}]"); num_ = lambda p_: float(D(p_['raw'].replace(',', '')))
                w_, f_, t_, ic_, r_ = at_('wholesale'), at_('store'), at_('tax'), at_('intercompany'), at_('returns')
                if not all((w_, f_, t_, ic_, r_)): continue
                led += [{'item': E('Total charged for goods, operations performed, product rentals', source={'source_class': 'derived', 'formula': 'Wholesale and factory store sales for the month', 'parts': [w_, f_]}),
                         'amount': cited(round(num_(w_) + num_(f_), 2), [w_, f_], formula='Wholesale sales plus factory store sales'), 'include': derived(True, 'The journal total of receipts counts it', [w_, f_]), 'month': mo_},
                        {'item': derived('Sales and excise taxes collected and remitted', 'The journal column of sales tax', [t_]), 'amount': cited(num_(t_), [t_]), 'include': derived(True, 'The journal total of receipts counts it', [t_]), 'month': mo_},
                        {'item': derived('Intercompany sales between named insureds', 'The journal column of intercompany sales', [ic_]), 'amount': cited(num_(ic_), [ic_]), 'include': derived(True, 'The journal total of receipts counts it', [ic_]), 'month': mo_},
                        {'item': derived('Credits for returns and repossessions, and allowances for damaged goods', 'The journal column of returns', [r_]), 'amount': cited(num_(r_), [r_]), 'include': derived(False, 'The journal total of receipts does not count it', [r_]), 'month': mo_}]
        if led: out['gl']['sales_ledger'] = led
    return out
