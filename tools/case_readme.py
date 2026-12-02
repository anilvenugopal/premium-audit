"""Writes README.md for a case: the scenario, the parties and their links, a timeline, every file with what it shows,
the planted data quality issues, the expected findings and premium, and how the extracted data is traced.

The scenario and the note on each file are written by hand in the case definition, under guide. Everything else is
generated from the case data, so counts, figures and file names always match the files.

Usage: python tools/case_readme.py cases/<folder>
"""
import json, os, re, sys, urllib.parse, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'builder'))
from doctypes import DOC_TYPES
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'builder'))
from parties import load_spec, index
import provenance_check

FINDINGS = {'F1': 'Exposure differs from estimate', 'F2': 'Unreconciled payroll or sales', 'F3': 'Wrong classification', 'F4': 'Unsupported split or exception class',
            'F5': 'Uninsured subcontractor', 'F6': 'Independent contractor', 'F7': 'Officer or owner error', 'F8': 'Pay component error', 'F9': 'Leased or temporary labor',
            'F10': 'Unlisted state or federal exposure', 'F11': 'Unlisted entity', 'F12': 'General liability basis error'}
KIND = {'irs_941': 'Form 941', 'state_ui_wage_report': 'State wage report', 'irs_w3': 'Form W-3', 'payroll_register': 'Payroll register', 'general_ledger': 'General ledger',
        'tax_return_business': 'Business tax return', 'irs_1099_nec': 'Form 1099-NEC', 'certificate_of_insurance': 'Certificate of insurance', 'subcontract_agreement': 'Subcontract agreement',
        'subcontractor_invoice': 'Invoice', 'job_description': 'Job description', 'voluntary_audit_form': 'Insured payroll report', 'correspondence': 'Email', 'bank_statement': 'Bank statement',
        'policy_information_page': 'Policy information page', 'wc_information_page': 'Policy information page', 'gl_declarations': 'General liability declarations', 'time_and_overtime_record': 'Time record', 'sales_record': 'Sales record', 'job_cost_report': 'Job cost report', 'staffing_invoice': 'Staffing invoice or agreement', 'endorsement': 'Endorsement', 'audit_request': 'Audit request', 'audit_activity_log': 'Audit activity log', 'supplier_invoice': 'Supplier invoice', 'premium_estimate': 'Premium estimate', 'independent_contractor_agreement': 'Contract driver agreement', 'irs_w9': 'Form W-9', 'business_registration': 'State annual registration', 'lease_agreement': 'Lease', 'jobsite_records': 'Job list',
        'trial_balance': 'Trial balance', 'blank_page': 'Blank page', 'payroll_report': 'Monthly payroll report', 'officer_record': 'Officer record', 'tip_report': 'Form 8027', 'other': 'Other'}
OUTCOMES = {'complete_additional_premium': 'Complete, additional premium', 'complete_return_premium': 'Complete, return premium', 'complete_no_material_change': 'Complete, no material change',
            'complete_auditor_review': 'Complete, auditor review needed', 'incomplete_records_requested': 'Incomplete, records requested', 'non_compliant': 'Non-compliant'}
money = lambda v: f'{v:,.2f}' if isinstance(v, (int, float)) else str(v)

def link(path, text=None):
    return f'[{text or os.path.basename(path)}]({urllib.parse.quote(path)})'

def write(folder):
    spec = load_spec(f'{folder}/spec.json'); raw_spec = json.load(open(f'{folder}/spec.json'))
    labels = json.load(open(f'{folder}/labels/documents.json'))['labels']; defects = json.load(open(f'{folder}/labels/defects.json'))['defects']
    r = json.load(open(f'{folder}/expected/result.json')); p = json.load(open(f'{folder}/expected/payload.json'))
    guide = spec.get('guide', {}); case = spec['case']; idx = index(); pr = r['premium']
    ent = spec['entities'][0]; pol = spec['policy']
    out = [f"# {case}. {ent['name']}", '']
    out += [guide.get('summary', ''), '']
    out += ['| Item | Value |', '| --- | --- |',
            f"| Line and audit | {'General liability' if pol.get('line') == 'GL' else 'Workers compensation'}, {spec['audit']['audit_type']} audit |",
            f"| Policy | {pol['number']}, {pol['effective']} to {pol['expiration']}, states {', '.join(pol['states_3a'])} |",
            f"| Carrier and agent | {spec['carrier']}, through {spec['producer']} |",
            f"| Outcome | {OUTCOMES.get(r['outcome']['code'], r['outcome']['code'])} |",
            f"| Final premium | {money(pr['final_premium'])}, against a deposit of {money(pr['deposit'])} |",
            f"| Adjustment | {money(pr['adjustment'])} |",
            f"| Files received | {len({l['file'] for l in labels})} files holding {len(labels)} documents |",
            f"| Planted data quality issues | {len(defects)} |", '']
    out += ['## The scenario', '', guide.get('scenario', '').strip(), '']
    # parties and links
    mine = [x for x in idx.values() if any(c['case'] == case for c in x.get('cases', []))]
    ids = {x['party_id'] for x in mine}
    m = json.load(open(os.path.join(os.path.dirname(folder), '..', 'reference', 'parties.json')))
    links = [l for l in m['links'] if l['from'] in ids and l['to'] in ids]
    out += ['## The parties', '', 'Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.', '',
            '| Party | Role here | Number | Address | Sent to matching |', '| --- | --- | --- | --- | --- |']
    for x in sorted(mine, key=lambda x: (not x.get('send_to_matching'), x['party_id'])):
        role = ', '.join(c['role'].replace('_', ' ') for c in x['cases'] if c['case'] == case)
        num = x.get('fein') or (('SSN ending ' + x['tin_printed'][-4:]) if x.get('tin_printed') else (('ending ' + x['tin_last4']) if x.get('tin_last4') else ''))
        addr = '; '.join(f"{a['street']}, {a['city']} {a['state']} {a['zip']} ({a['use']})" for a in x.get('addresses', []))
        out.append(f"| {x.get('legal_name') or x['name']} ({x['party_id']}) | {role} | {num} | {addr} | {'yes' if x.get('send_to_matching') else 'no'} |")
    if links:
        out += ['', 'Links between them:', '', '```mermaid', 'flowchart LR']
        for x in mine:
            if x['party_id'] in {l['from'] for l in links} | {l['to'] for l in links}:
                out.append(f"  {x['party_id'].replace('-', '')}[\"{(x.get('legal_name') or x['name']).replace(chr(34), '')}\"]")
        for l in links:
            lab = {'unknown': 'name similarity, unconfirmed'}.get(l['type'], l['type'].replace('_', ' ')) + (f", {l['title']}" if l.get('title') else '')
            out.append(f"  {l['from'].replace('-', '')} -->|{lab}| {l['to'].replace('-', '')}")
        out += ['```', '', '| From | Link | To | Where it can be seen |', '| --- | --- | --- | --- |']
        for l in links:
            nm = lambda i: idx[i].get('legal_name') or idx[i]['name']
            out.append(f"| {nm(l['from'])} | {({'unknown': 'name similarity, unconfirmed'}.get(l['type'], l['type'].replace('_', ' ')))}{', ' + l['title'] if l.get('title') else ''} | {nm(l['to'])} | {l.get('visible_in', '').replace('_', ' ')} |")
    clusters = [c for c in m['clusters'] if set(c['members']) <= ids]   # clusters wholly within this case
    if clusters:
        out += ['', '| Cluster | Members | Effect | Why |', '| --- | --- | --- | --- |']
        for c in clusters: out.append(f"| {c['type'].replace('_', ' ')} | {', '.join(idx[x].get('legal_name') or idx[x]['name'] for x in c['members'] if x in idx)} | {c['effect'].replace('_', ' ')} | {c['why']} |")
    # timeline
    out += ['', '## The timeline', '', '```mermaid', 'gantt', '  dateFormat YYYY-MM-DD', '  axisFormat %b %Y', '  section Policy',
            f"  Policy period :{pol['effective']}, {pol['expiration']}"]
    for s in p['subcontractors']:
        name = (s['legal_name'].get('value') or s['sub_id']).replace(':', '')
        out.append(f'  section {name}')
        for c in s['coverage']:
            if c.get('effective_date', {}).get('value') and c.get('expiration_date', {}).get('value'):
                named = c.get('insured_name_on_certificate', {}).get('value')
                lab = c['coverage_type'].get('value', 'coverage').replace('_', ' ').replace('workers comp', 'workers compensation') + ' on certificate'
                if named and re.sub(r'[^a-z0-9]', '', named.lower()) != re.sub(r'[^a-z0-9]', '', name.lower()): lab += f', naming {named}'
                out.append(f"  {lab.replace(',', '').replace(':', '')} :{c['effective_date']['value']}, {c['expiration_date']['value']}")
        for pm in s['payments']:
            if pm.get('work_start', {}).get('value') and pm.get('work_end', {}).get('value'):
                out.append(f"  work billed {money(pm['amount']['value'])} :crit, {pm['work_start']['value']}, {pm['work_end']['value']}")
            elif pm.get('payment_date', {}).get('value'):
                out.append(f"  paid {money(pm['amount']['value'])} :milestone, {pm['payment_date']['value']}, 0d")
    named_ids = {n['entity_id'] for n in p['policy']['named_insureds']}
    for e in p['records']['entities_in_records']:
        if e['entity_id'] not in named_ids and e.get('first_period'):
            y_, q_ = e['first_period'].split('-Q'); start = f"{y_}-{(int(q_) - 1) * 3 + 1:02d}-01"
            out += [f"  section Not on the policy", f"  {e['name'].get('value', e['entity_id']).replace(',', '').replace(':', '')} payroll :crit, {start}, {pol['expiration']}"]
    if p.get('claims'):
        out.append('  section Claims')
        for c in p['claims']:
            if c.get('date_of_loss', {}).get('value'):
                out.append(f"  {c['claim_id']} {(c.get('occupation', {}).get('value') or '').replace(':', '')} :milestone, {c['date_of_loss']['value']}, 0d")
    out += ['```', '']
    # files
    notes = guide.get('files', {}); plan = {d['key']: d for d in raw_spec['documents']}
    out += ['## The files', '', 'Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.', '',
            '| ID | File | Kind | Form | What it shows |', '| --- | --- | --- | --- | --- |']
    for l in labels:
        t_ = next((pg['doc_type'] for pg in l['pages'] if pg.get('doc_type') != 'blank_page'), 'blank_page') if l['pages'] else 'other'
        kind = KIND.get(t_) or DOC_TYPES.get(t_, ('Other',))[0]   # the closed list's own description where no short name is set
        form = (f"attachment {l['attachment']} inside the email" if l.get('attachment') else
                {'scanned': 'scanned PDF', 'faxed': 'faxed PDF', 'phone_photo': 'phone photograph'}.get(l.get('rendering'), os.path.splitext(l['file'])[1].lstrip('.').upper() or 'file'))
        pages = len(l['pages']); form += f", {pages} page{'s' if pages != 1 else ''}" if l['file'].lower().endswith('.pdf') and not l.get('attachment') else ''
        out.append(f"| {l['document_id']} | {link('documents/' + l['file'], l['file'])} | {kind} | {form} | {notes.get(l['document_key'], '')} |")
    # data quality
    if defects:
        out += ['', '## The planted data quality issues', '', '| Issue | Rule | Kind | What is wrong | Documents | Expected handling |', '| --- | --- | --- | --- | --- | --- |']
        for d in defects:
            out.append(f"| {d['issue_id']} | {d['rule']} | {d['kind']} | {d['description']} | {', '.join(d['documents'])} | {d['resolution'].replace('_', ' ')}{', affects premium' if d.get('affects_premium') else ''} |")
    # findings and premium
    out += ['', '## The expected findings', '', '| Finding | Instance | Status | Exposure change | Premium change |', '| --- | --- | --- | --- | --- |']
    for f in r['findings']:
        out.append(f"| {f['finding_id']} {FINDINGS[f['finding_id']]} | {f['instance_id']} | {f['status']} | {money(f['exposure_change'])} | {money(f['premium_change']) if f.get('premium_change') is not None else 'within class totals'} |")
    out += ['', '## The expected premium', '', '| Step | State | Class | Factor | Amount |', '| --- | --- | --- | --- | --- |']
    for s in pr['steps']: out.append(f"| {s['step'].replace('_', ' ')} | {s.get('state', '')} | {s.get('class_code', '')} | {s.get('factor', '') if s.get('factor') is not None else ''} | {money(s['output'])} |")
    # human review
    items = r['outcome']['review_items']; hp = f'{folder}/hitl.json'
    if items or os.path.exists(hp):
        out += ['', '## Human review', '', 'The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.', '']
        sheet = {d['item_id']: d for d in json.load(open(hp))['decisions']} if os.path.exists(hp) else {}
        if items:
            out += ['| Item | Who confirms | What the auditor decides | Answer sheet |', '| --- | --- | --- | --- |']
            out += [f"| {i['item_id']} | {i['who_confirms']} | {i['text']} | {(sheet[i['item_id']]['decision'] + ': ' + sheet[i['item_id']]['reason']) if i['item_id'] in sheet else 'none'} |" for i in items]
        if sheet: out += ['', 'The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py ' + os.path.basename(folder) + '. The committed result shows the audit before the decisions.']
        else: out += ['', 'No answer sheet exists for this case.']
        out.append('')
    # provenance
    counts, _ = provenance_check.run(folder)
    out += ['', '## How the extracted data is traced', '',
            'Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.', '',
            '| Provenance | Values |', '| --- | --- |',
            f"| Exact location, printed text verified | {counts.get('exact', 0)} |", f"| Derived, with formula and every input verified | {counts.get('derived', 0)} |",
            f"| Carrier system record | {counts.get('system', 0)} |", f"| Date printed where its validity says, and matching | {counts.get('date_printed', 0)} |", f"| Unverified | {sum(v for k, v in counts.items() if k not in ('exact', 'derived', 'system', 'date_printed'))} |", '']
    out += guide.get('provenance_examples', [])
    qp = f'{folder}/labels/quality.json'
    if os.path.exists(qp):
        qc = json.load(open(qp)); names = {'files': 'Every file opens, and files and labels match', 'labels': 'Each labelled value is in its file where the label says', 'schemas': 'Payload and result validate',
                                            'provenance': 'Every value is traced', 'parties': 'Every printed party fact is in the master', 'dates': 'No printed date after the audit', 'wording': 'No forbidden wording', 'cross_source': 'Claims, policy extract and information page agree with the master'}
        out += ['', '## The quality check', '', f"tools/quality_check.py checked {qc['counts'].get('files', 0)} files and {qc['counts'].get('labelled values', 0)} labelled values.", '',
                '| Check | What it confirms | Errors | Warnings |', '| --- | --- | --- | --- |']
        for c, v in qc['checks'].items(): out.append(f"| {c.replace('_', ' ')} | {names.get(c, '')} | {len(v['errors'])} | {len(v['warnings'])} |")
        pcp = f'{folder}/labels/payload_check.json'
        if os.path.exists(pcp):
            pc = json.load(open(pcp)); c_ = pc['counts']; n_ok = sum(v for k, v in c_.items() if k.startswith('confirmed'))
            errs = sum(1 for x in pc['problems'] if x['level'] == 'error'); warns = sum(1 for x in pc['problems'] if x['level'] == 'warning')
            out.append(f"| payload against documents | Each value the payload cites is read from the document itself, without the labels: {n_ok} of {sum(c_.values())} confirmed ({c_.get('confirmed', 0)} exactly, {c_.get('confirmed_ocr', 0)} by OCR of the page, {c_.get('confirmed_ocr_region', 0)} by OCR of the value's region) | {errs} | {warns} |")
        ws_ = [w for v in qc['checks'].values() for w in v['warnings']]
        if os.path.exists(pcp): ws_ += [x['message'] for x in json.load(open(pcp))['problems'] if x['level'] == 'warning']
        if ws_:
            out += ['', 'The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:', '']
            out += [f'- {w}' for w in ws_]
    out += ['', '## The expected files', '', '| File | Holds |', '| --- | --- |',
            f"| {link('expected/payload.json')} | The payload a correct extraction produces |", f"| {link('expected/result.json')} | The result the evaluation must return |",
            f"| {link('labels/documents.json')} | Every labelled value with its page and box, cell, line or paragraph |", f"| {link('labels/defects.json')} | The planted data quality issues |",
            f"| {link('spec.json')} | The case definition the builder reads |", '']
    open(f'{folder}/README.md', 'w').write('\n'.join(out).replace('\n\n\n', '\n\n'))

if __name__ == '__main__': write(sys.argv[1])
