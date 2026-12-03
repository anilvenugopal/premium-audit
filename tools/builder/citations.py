"""Cited facts for each finding in an expected result.

Each finding cites the payload values an auditor would point to when explaining it. A citation copies the
value's raw text, normalized value and source from the payload envelope at the cited path. Only stated
values are cited.

| Finding | Values cited |
| --- | --- |
| F1 | The estimate for the state and class, or the state's estimate rows where the class has none |
| F2 | The Form 941 and register totals for the quarter, or the casual labor rows, or the monthly report billing |
| F3, F4 | The worker's class on record, and the evidence on exceptions and division of payroll |
| F5 | The subcontractor's coverage dates and the insured name on the certificate, and the payments |
| F6 | The payee's amount, coverage, contract and conduct evidence |
| F7 | The officer's title and election |
| F8 | Overtime premium portions, tip components, or the pay components the audit added or removed, for the first workers that have them |
| F9 | The leased labor rows not shown as covered |
| F10 | The states on Item 3A, and the worker's pay for federal exposure |
| F11 | The entity's name and full employer number as found in the records |
| F12 | The basis amount reported for the class, and subcontract cost rows |
"""

def cite(env, field):
    if isinstance(env, dict) and env.get('status') == 'stated' and env.get('source'):
        return {'field': field, 'raw': env.get('raw'), 'value': env.get('value'), 'source': env['source']}

def add_citations(result, payload):
    pol, workers = payload['policy'], {w['worker_id']: w for w in payload.get('workers', [])}
    subs = {s['sub_id']: s for s in payload.get('subcontractors', [])}; payees = {p['payee_id']: p for p in payload.get('payees_1099', [])}
    officers = {o['worker_id']: o for o in payload.get('officers', []) if o.get('worker_id')}; ents = {e['entity_id']: e for e in payload['records'].get('entities_in_records', [])}
    for f in result['findings']:
        fid, iid, out = f['finding_id'], f['instance_id'], []
        if fid == 'F1':
            rows = [(i, e) for i, e in enumerate(pol.get('estimated_exposure', [])) if e['state']['value'] == f.get('state')]
            match = [(i, e) for i, e in rows if e['class_code']['value'] == f.get('class_code')]
            # A class with no estimate cites the state's estimate rows, which show the class is absent.
            for i, e in (match or rows): out.append(cite(e['amount'] if match else e['class_code'], f"policy.estimated_exposure[{i}].{'amount' if match else 'class_code'}"))
        elif fid == 'F2':
            if iid == 'F2-CASH':
                out += [cite(c['amount'], f'casual_labor[{i}].amount') for i, c in enumerate(payload.get('casual_labor', [])[:3])]
            elif iid.startswith('F2-20'):
                out += [cite(a['amount'], f'billing.interim_adjustments[{i}].amount') for i, a in enumerate(payload['billing'].get('interim_adjustments', [])) if a['period_start']['value'][:7] == iid[3:]]
            else:
                rows = payload['sources'].get('payroll', [])
                q = next((r['period'] for r in rows if r['source_type'] == 'form_941'), None)
                out += [cite(r['amount'], f'sources.payroll[{i}].amount') for i, r in enumerate(rows) if r.get('period') == q and r['source_type'] in ('form_941', 'payroll_register')]
        elif fid in ('F3', 'F4'):
            w = workers.get(iid.split('-')[1])
            if w:
                # a class assignment is a plain label with its own source
                out += [{'field': f"workers[{w['worker_id']}].class_assignments[{i}]", 'raw': None, 'value': c['class_code'], 'source': c['source']} for i, c in enumerate(w.get('class_assignments', [])) if c.get('source')]
                for k in ('field_duties', 'separated_work_area'): out.append(cite(w.get('exception_support', {}).get(k), f"workers[{w['worker_id']}].exception_support.{k}"))
                out.append(cite(w.get('division_support', {}).get('records_by_class'), f"workers[{w['worker_id']}].division_support.records_by_class"))
        elif fid == 'F5':
            s = subs.get(iid.split('-', 1)[1])
            if s:
                for i, c in enumerate(s.get('coverage', [])):
                    for k in ('coverage_type', 'insured_name_on_certificate', 'effective_date', 'expiration_date'): out.append(cite(c.get(k), f"subcontractors[{s['sub_id']}].coverage[{i}].{k}"))
                for i, p in enumerate(s.get('payments', [])[:4]):
                    for k in ('amount', 'work_start'): out.append(cite(p.get(k), f"subcontractors[{s['sub_id']}].payments[{i}].{k}"))
        elif fid == 'F6':
            p = payees.get(iid.split('-', 1)[1])
            if p: out += [cite(p.get(k), f"payees_1099[{p['payee_id']}].{k}") for k in ('amount', 'own_coverage', 'written_contract', 'own_business_registration', 'works_like_employee')]
        elif fid == 'F7':
            o = officers.get(iid.split('-')[1])
            if o: out += [cite(o.get(k), f"officers[{o['worker_id']}].{k}") for k in ('title', 'election', 'entity_type')]
        elif fid == 'F8':
            if iid == 'F8-TIPS':
                for wid, w in workers.items():
                    out += [cite(c['amount'], f"workers[{wid}].pay_components[{i}].amount") for i, c in enumerate(w.get('pay_components', [])) if c['component'] == 'tips'][:1]
                    if len(out) >= 3: break
            elif iid == 'F8-DOUBLE_TIME':
                for wid, w in workers.items():
                    out += [cite(o['double_time_pay'], f'workers[{wid}].overtime[{i}].double_time_pay') for i, o in enumerate(w.get('overtime', [])) if o.get('double_time_pay')][:2]
                    if len(out) >= 4: break
            elif iid != 'F8-OT':
                comp = iid.split('-')[1].lower()
                for wid, w in workers.items():
                    out += [cite(c['amount'], f"workers[{wid}].pay_components[{i}].amount") for i, c in enumerate(w.get('pay_components', [])) if c['component'] == comp][:2]
                    if len(out) >= 4: break
            else:
                for wid, w in workers.items():
                    if w.get('overtime'): out.append(cite(w['overtime'][0]['premium_portion'], f'workers[{wid}].overtime[0].premium_portion')); out.append(cite(w['overtime'][0]['shown_separately'], f'workers[{wid}].overtime[0].shown_separately'))
                    if len(out) >= 4: break
        elif fid == 'F9':
            for i, l in enumerate(payload.get('leased_labor', [])):
                for j, v in enumerate(l['invoices']):
                    if v['firm_covers_workers'].get('value') is not True: out += [cite(v['amount'], f'leased_labor[{i}].invoices[{j}].amount'), cite(v['period_start'], f'leased_labor[{i}].invoices[{j}].period_start')]
                    if len(out) >= 6: break
        elif fid == 'F10':
            out += [cite(s, f'policy.states_3a[{i}]') for i, s in enumerate(pol.get('states_3a', []))]
            if iid.startswith('F10-FED-'):
                w = workers.get(iid.split('-')[2])
                if w: out.append(cite(w['pay_components'][0]['amount'], f"workers[{w['worker_id']}].pay_components[0].amount"))
        elif fid == 'F11':
            e = ents.get(iid.split('-')[1])
            if e: out += [cite(e.get('name'), f"records.entities_in_records[{e['entity_id']}].name"), cite(e.get('fein'), f"records.entities_in_records[{e['entity_id']}].fein")]
        elif fid == 'F12':
            gl = payload.get('gl', {})
            out += [cite(b['amount'], f'gl.basis_amounts[{i}].amount') for i, b in enumerate(gl.get('basis_amounts', [])) if b['class_code']['value'] == f.get('class_code')]
            out += [cite(c['amount'], f"gl.subcontract_cost[{c['sub_id']}].amount") for c in gl.get('subcontract_cost', [])[:4]]
        f['cited_facts'] = [c for c in out if c]
        for bf in result['ledger']['by_finding']:
            if bf['instance_id'] == iid: bf['fields'] = [{'field': c['field'], 'status': 'stated', 'decisive': True} for c in f['cited_facts']]
