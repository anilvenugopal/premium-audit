"""Document models and rendering.

A document passes through three steps. model() computes the values the document prints from the
truth. Defect operators may then change a copy of those values. render() prints the values to a
file and records every labelled field with its location.

Each planned document in the specification has a key, a type, and either a file name or a bundle
it belongs to. Types are registered in MODELS and RENDERERS below.
"""
import os, shutil, csv, datetime as dt
from decimal import Decimal as D
from reportlab.pdfgen import canvas as rl
from reportlab.lib.pagesizes import letter, landscape
import openpyxl
from openpyxl.styles import Font, PatternFill
import forms as F
import payroll as P
from common import Recorder, fmt, m, raster, scan_effect, fax_effect, phone_photo, images_to_pdf

MODELS, RENDERERS = {}, {}
def model(t):
    def wrap(f): MODELS[t] = f; return f
    return wrap
def renderer(t):
    def wrap(f): RENDERERS[t] = f; return f
    return wrap

def quarter_end(q):
    y, n = q.split('-Q'); return {'1': '03/31', '2': '06/30', '3': '09/30', '4': '12/31'}[n] + '/' + y

def filing_date(q, day):
    """Date a quarterly return is signed: the given day of the month after the quarter ends."""
    y, n = int(q[:4]), int(q[-1]); mo = n * 3 + 1
    return f'{mo:02d}/{day:02d}/{y}' if mo <= 12 else f'01/{day:02d}/{y + 1}'

# ---------------------------------------------------------------- models

@model('irs_941')
def m_941(case, doc):
    e = case.truth.entities[doc['entity']]; t = case.truth.quarter_totals(doc['entity'], doc['quarter'])
    y, n = doc['quarter'].split('-Q'); day12 = dt.date(int(y), int(n) * 3, 12)
    n_emp = len({r['emp_id'] for r in case.truth.rows_for(entity=doc['entity']) if abs((r['pay_date'] - day12).days) <= 7 and r['gross'] > 0})
    wages_tips = t['gross'] + t['tips']
    return dict(year=y, quarter=int(n), ein=e['ein'], name=e['name'], trade=e.get('trade', ''), address=e['address'], city=e['city'], n_emp=n_emp,
                l2=wages_tips - t['k401'], l3=t['fed_wh'], l5a=t['ss_wages'] - t['tips'] if t['tips'] else t['ss_wages'], l5b=t['tips'], l5c=wages_tips,
                deposits=m(t['fed_wh'] + m(t['ss_wages'] * D('0.124')) + m(wages_tips * D('0.029'))), signer=e['signer'], title=e['signer_title'], date=filing_date(doc['quarter'], 24))

@model('state_ui_wage_report')
def m_ui(case, doc):
    """A state wage report lists the workers whose unemployment insurance state is the report's state. That is the worker's ui_state, or the worker's state."""
    e = case.truth.entities[doc['entity']]; state = doc.get('state', e['state']); st = case.spec['state_forms'][state]; q = doc['quarter']; y, n = q.split('-Q')
    emps, ytd = [], {}
    for qq in [x for x in case.truth.quarters(doc['entity']) if x[:4] == y and x <= q]:
        for p in [p for p in case.truth.people if p['entity'] == doc['entity'] and p.get('ui_state', p['state']) == state]:
            g = sum((r['gross'] for r in case.truth.rows_for(person=p['id'], quarter=qq)), D(0))
            prev = ytd.get(p['id'], D(0)); ytd[p['id']] = prev + g
            if qq == q and g:
                ex = max(D(0), min(g, prev + g - D(str(st['taxable_wage_base']))))
                emps.append((p['ssn'], p['name'].split(' ', 1)[1], p['name'].split(' ')[0], g, ex))
    return dict(agency=st['agency'], title=st['title'], form_id=st.get('form_id', ''), acct=e.get('ui_accounts', {}).get(state, e['ui_account']), name=e['name'], address=e['address'], city=e['city'],
                quarter_end=quarter_end(q), year=int(y), quarter=int(n), emps=emps, rate=st['rate'], signer=e['preparer'], date=filing_date(q, 28))

@model('irs_8027')
def m_8027(case, doc):
    e = case.truth.entities[doc['entity']]; y = doc['year']; loc = doc['location']
    rows = [r for r in case.truth.rows_for(entity=doc['entity']) if r['pay_date'].year == int(y) and case.truth.person(r['emp_id']).get('location') == loc]
    tips = sum((r['tips'] for r in rows), D(0)); receipts = m(D(str(doc['gross_receipts'])))
    return dict(year=y, ein=e['ein'], name=e['name'], establishment=doc['establishment'], address=doc['address'], city=doc['city'],
                l1=m(tips * D('0.82')), l2=m(receipts * D('0.71')), l4a=tips, l4b=D('0.00'), l5=receipts, signer=e['signer'], title=e['signer_title'], date=f'02/27/{int(y) + 1}')

def on_register(case, r):
    """Workers the insured keeps off the register it gives the auditor do not appear on payroll reports."""
    return case.truth.person(r['emp_id']).get('on_register', True)

@model('payroll_register_xlsx')
def m_register(case, doc):
    rows = [r for r in case.truth.rows_for(entity=doc['entity']) if doc['from'] <= str(r['pay_date']) <= doc['to'] and on_register(case, r)]
    return dict(rows=rows, provider=doc['provider'], client=doc.get('client_id', ''), entity=case.truth.entities[doc['entity']], text_cells=[], header_period=None, total_error=None)

@model('payroll_summary_pdf')
def m_summary(case, doc):
    return dict(rows=[r for r in case.truth.rows_for(entity=doc['entity'], quarter=doc['quarter']) if on_register(case, r)], provider=doc['provider'], entity=case.truth.entities[doc['entity']], quarter=doc['quarter'], header_period=None)

@model('voluntary_audit_form')
def m_self_audit(case, doc):
    d = dict(doc['form']); d.setdefault('signer', case.truth.entities[doc['entity']]['preparer']); return d

@model('correspondence')
def m_letter(case, doc): return dict(lines=doc['lines'], handwritten=doc.get('handwritten'), letterhead=doc.get('letterhead'))

@model('officer_record')
def m_officers(case, doc): return dict(doc['record'])

# ---------------------------------------------------------------- renderers

@renderer('irs_941')
def r_941(c, rec, v, case, doc): F.f941(c, rec, v)

@renderer('irs_941x')
def r_941x(c, rec, v, case, doc): F.f941x(c, rec, v)

@renderer('state_ui_wage_report')
def r_ui(c, rec, v, case, doc): F.state_ui(c, rec, v)

@renderer('irs_8027')
def r_8027(c, rec, v, case, doc): F.f8027(c, rec, v)

@renderer('voluntary_audit_form')
def r_self_audit(c, rec, v, case, doc): F.self_audit(c, rec, v)

@renderer('correspondence')
def r_letter(c, rec, v, case, doc):
    """An email printed from a mail client, with the auditor's original request quoted below the reply. A posted letter prints as a letter."""
    a = case.spec['audit']; pol = case.spec['policy']; lines = v['lines']
    if v.get('handwritten'): F.hand_note(c, rec, v['letterhead'], lines); return   # a note written by hand on letterhead
    if not any(l.startswith('From:') for l in lines):
        F.text_doc(c, rec, 'correspondence', None, None, lines, start_y=750); return
    subject = next((l[len('Subject:'):].strip() for l in lines if l.startswith('Subject:')), '')
    to_ = next((l[len('To:'):].strip() for l in lines if l.startswith('To:')), 'Premium Audit'); frm = next((l[len('From:'):].strip() for l in lines if l.startswith('From:')), '')
    req = dt.date.fromisoformat(a['requested_date']); due = req + dt.timedelta(days=21)
    names = {'irs_941': 'Form 941 for each quarter of the policy period', 'state_ui_wage_report': 'State unemployment wage reports for each quarter', 'irs_w3': 'Form W-3',
             'payroll_register': 'Payroll registers or journals showing each employee, check date and pay by type', 'general_ledger': 'General ledger or trial balance with the wage accounts',
             'tax_return_business': 'The business tax return for the year', 'irs_1099_nec': 'Forms 1099 issued', 'certificate_of_insurance': 'Certificates of insurance for every subcontractor',
             'subcontract_agreement': 'Subcontract agreements', 'job_description': 'Job descriptions for office and clerical staff', 'voluntary_audit_form': ('The enclosed audit report form, completed and signed' if case.spec.get('gl_payload') else 'The enclosed payroll report form, completed and signed'),
             'tip_report': 'Form 8027 or other tip reports', 'officer_record': 'Records of officer elections and salaries', 'irs_w9': 'Forms W-9 from subcontractors'}
    quoted = [f'From: {to_}', f"Sent: {req:%A, %B} {req.day}, {req.year} 9:15 AM", f'To: {frm}', f"Subject: {subject[4:] if subject.upper().startswith('RE:') else subject}", '',
              f"Good morning. Your policy {pol['number']} is due for its premium audit for the period {dt.date.fromisoformat(pol['effective']):%m/%d/%Y} to {dt.date.fromisoformat(((pol.get('cancellation') or {}).get('date') if pol.get('audit_period') else None) or pol['expiration']):%m/%d/%Y}. Please send the following records by {due:%m/%d/%Y}:"]
    quoted += ['  - ' + names.get(r, r.replace('_', ' ')) for r in a.get('records_requested', [])] + ['', 'Thank you,', 'Premium Audit Department', case.spec['carrier']]
    F.email_print(c, rec, lines, quoted)

@renderer('officer_record')
def r_officers(c, rec, v, case, doc):
    F.text_doc(c, rec, 'officer_record', v['letterhead'], v['title'], v['paragraphs'], sign=v.get('sign'))

@renderer('payroll_summary_pdf')
def r_summary(c, rec, v, case, doc):
    qn = v['quarter'].split('-Q'); out = []
    cols = ['Emp', 'Employee', 'Dept', '>Reg Hrs', '>OT Hrs', '>Regular', '>Overtime', '>Svc Chg', '>Tips Rptd', '>Gross Wages', '>401(k)', '>Net Pay']
    widths = [40, 116, 46, 48, 44, 66, 62, 58, 62, 74, 56, 64]
    depts = []
    for p in case.truth.people:
        if p['entity'] == doc['entity'] and p['dept'] not in depts: depts.append(p['dept'])
    for dept in depts:
        sub = {k: D(0) for k in ('reg_hours', 'ot_hours', 'reg_pay', 'ot_pay', 'service_charge', 'tips', 'gross', 'k401', 'net')}
        for p in [x for x in case.truth.people if x['entity'] == doc['entity'] and x['dept'] == dept]:
            er = [combine_ot(case, r) for r in v['rows'] if r['emp_id'] == p['id']]
            if not er: continue
            t = {k: sum((r[k] for r in er), D(0)) for k in sub}
            for k in sub: sub[k] += t[k]
            out.append([p['id'], p['name'], dept, f"{t['reg_hours']:.2f}", f"{t['ot_hours']:.2f}", fmt(t['reg_pay']), fmt(t['ot_pay']), fmt(t['service_charge']), fmt(t['tips']), fmt(t['gross']), fmt(t['k401']), fmt(t['net'])])
        out.append([f'**Dept {dept} Subtotal', '', '', f"{sub['reg_hours']:.2f}", f"{sub['ot_hours']:.2f}", fmt(sub['reg_pay']), fmt(sub['ot_pay']), fmt(sub['service_charge']), fmt(sub['tips']), fmt(sub['gross']), fmt(sub['k401']), fmt(sub['net'])])
    g = {k: sum((r[k] for r in v['rows']), D(0)) for k in ('gross', 'ot_pay', 'tips', 'service_charge')}
    out.append(['**Company Total', '', '', '', '', '', fmt(g['ot_pay']), fmt(g['service_charge']), fmt(g['tips']), fmt(g['gross']), '', ''])
    last = len(out) - 1; q = v['quarter']
    COLS = {0: 'emp', 1: 'name', 2: 'dept', 3: 'reg_hours', 4: 'ot_hours', 5: 'regular', 6: 'overtime', 7: 'service_charge', 8: 'tips', 9: 'gross'}
    def fp(ri, ci):
        if ri == last: return {9: f'quarter_total_gross[{q}]', 6: f'quarter_total_overtime[{q}]', 8: f'quarter_total_tips[{q}]'}.get(ci)
        if not str(out[ri][0]).startswith('**') and ci in COLS: return f'emp[{q}][{out[ri][0]}].{COLS[ci]}'
        return None
    period = v['header_period'] or f'Quarter {qn[1]} {qn[0]}'
    F.table_doc(c, rec, 'payroll_register', [v['provider'], f"Payroll Summary by Employee     Company: {v['entity']['name']}", period], cols, out, widths, field_prefix=fp, landscape_=True,
                footer=f"{v['provider']}  |  Tips reported by employees are shown for tax purposes and are not paid through payroll")

def combine_ot(case, r):
    """For a worker whose payroll records do not show overtime separately, prints overtime hours and pay inside regular hours and pay."""
    if case.truth.person(r['emp_id']).get('overtime_shown_separately', True): return r
    r = dict(r); r['reg_hours'] += r['ot_hours']; r['reg_pay'] += r['ot_pay']; r['ot_hours'] = D(0); r['ot_pay'] = D(0); return r

REG_COLS = {1: 'date', 2: 'emp', 3: 'name', 4: 'dept', 5: 'reg_hours', 6: 'ot_hours', 7: 'regular', 8: 'overtime', 9: 'service_charge', 10: 'bonus', 11: 'gross', 12: 'tips', 18: 'memo'}

def finish_export(wb, ws, header_row, params, total_rows=None, total_cols=(), label_row='TOTAL'):
    """Gives a workbook the marks of a system export: frozen headings, set column widths, a report parameters tab and,
    where asked, a grand total row whose cells are formulas over the given rows."""
    if total_rows:
        n = ws.max_row + 2
        ws.cell(n, total_cols[0] - 1 if total_cols[0] > 1 else 1).value = label_row
        for col in total_cols:
            L = openpyxl.utils.get_column_letter(col)
            ws.cell(n, col).value = '=SUM(' + ','.join(f'{L}{r}' for r in total_rows) + ')'; ws.cell(n, col).number_format = '#,##0.00'; ws.cell(n, col).font = Font(bold=True)
    ws.freeze_panes = ws.cell(header_row + 1, 1)
    for col in range(1, ws.max_column + 1):
        L = openpyxl.utils.get_column_letter(col)
        width = max((len(str(c.value)) for c in ws[L][header_row - 1:] if c.value is not None and not str(c.value).startswith('=')), default=8)
        ws.column_dimensions[L].width = min(max(width + 2, 8), 42)
    p = wb.create_sheet('Report parameters')
    for k, v_ in params: p.append([k, v_])
    p.column_dimensions['A'].width = 22; p.column_dimensions['B'].width = 60
    for c in p['A']: c.font = Font(bold=True)

def recalc(path):
    """Saves a workbook again through a spreadsheet application, so formula results are stored beside the formulas, as in a real export."""
    import subprocess, tempfile
    out = tempfile.mkdtemp()
    subprocess.run(['soffice', '--headless', '--calc', '--convert-to', 'xlsx', '--outdir', out, path], capture_output=True, timeout=120)
    done = os.path.join(out, os.path.basename(path))
    if os.path.exists(done): shutil.move(done, path)

def render_register_xlsx(path, v, case, doc, doc_id):
    """Spreadsheet register: detail rows by check date, a total row for each check date and a total row for each quarter."""
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Payroll Register'
    cols = ['Check Date', 'Emp #', 'Employee', 'Dept', 'Reg Hrs', 'OT Hrs', 'Regular', 'Overtime', 'Svc Charge', 'Bonus/Other', 'Gross', 'Tips Reported', '401(k)', 'Fed WH', 'Soc Sec', 'Medicare', 'Net Pay', 'Memo']
    ws.append([v['provider']]); ws.append([f"Payroll Register - {v['entity']['name']}", None, None, None, None, None, None, None, None, None, f"Client #: {v['client']}"])
    ws.append([v['header_period'] or f"Check dates {doc['from']} through {doc['to']}"])
    run = dt.date.fromisoformat(case.spec['audit']['records_received_date']) - dt.timedelta(days=3)
    ws.append([f"Run {run:%m/%d/%Y} 07:42 AM   Report PR110   All departments, all statuses"]); ws.append(cols + ['Batch'])
    for c_ in ws[5]: c_.font = Font(bold=True); c_.fill = PatternFill('solid', fgColor='D9D9D9')
    ws['A1'].font = Font(bold=True, size=13)
    lab = {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': 'Payroll Register', 'doc_type': 'payroll_register'}], 'fields': []}
    for col, t in enumerate(cols, 1): lab['fields'].append({'field': f'column[{t}]', 'raw': t, 'value': t, 'sheet': 'Payroll Register', 'cell': f'{openpyxl.utils.get_column_letter(col)}5'})
    keys = ['reg_pay', 'ot_pay', 'service_charge', 'bonus', 'gross', 'tips', 'k401', 'fed_wh', 'ss_wh', 'med_wh', 'net']
    qtot = {}; dates = sorted({r['pay_date'] for r in v['rows']})
    for pd in dates:
        blk = [r for r in v['rows'] if r['pay_date'] == pd]; tot = {k: D(0) for k in keys}
        for r in blk:
            r = combine_ot(case, r)
            vals = [pd, r['emp_id'], r['name'], r['dept'], float(r['reg_hours']), float(r['ot_hours'])] + [float(r[k]) for k in keys] + [r['memo']]
            ws.append(vals); rn = ws.max_row
            if (str(pd), r['emp_id']) in v['text_cells']: ws.cell(rn, 11).value = f"{r['gross']:,.2f}"
            ws.cell(rn, 1).number_format = 'mm/dd/yyyy'
            for col in range(7, 18):
                if isinstance(ws.cell(rn, col).value, float): ws.cell(rn, col).number_format = '#,##0.00'
            for col, nm in REG_COLS.items():
                cv = ws.cell(rn, col).value
                if cv is None or cv == '' or cv == 0.0: continue
                raw = cv.strftime('%m/%d/%Y') if hasattr(cv, 'strftime') else ((f'{cv:g}' if nm in ('reg_hours', 'ot_hours') else f'{cv:,.2f}') if isinstance(cv, float) else str(cv))   # hours show as the cell shows them, without a fixed number of decimals
                lab['fields'].append({'field': f"row[{pd}][{r['emp_id']}].{nm}", 'raw': raw, 'value': str(cv), 'sheet': 'Payroll Register', 'cell': f'{openpyxl.utils.get_column_letter(col)}{rn}'})
            for k in keys: tot[k] += r[k]
        ws.append(['Check Date Total', None, f'{len(blk)} checks', None, None, None] + [float(tot[k]) for k in keys]); [setattr(c_, 'font', Font(bold=True)) for c_ in ws[ws.max_row]]
        q = P.quarter(pd); qt = qtot.setdefault(q, {k: D(0) for k in keys})
        for k in keys: qt[k] += tot[k]
        if pd == max(x for x in dates if P.quarter(x) == q):
            printed = qt['gross'] + (D(str(v['total_error'][1])) if v['total_error'] and v['total_error'][0] == q else 0)
            ws.append([f'{q.replace("-", " ")} Total', None, None, None, None, None] + [float(qt[k]) if k != 'gross' else float(printed) for k in keys]); [setattr(c_, 'font', Font(bold=True)) for c_ in ws[ws.max_row]]
            lab['fields'].append({'field': f'quarter_total_gross[{q}]', 'raw': f'{printed:,.2f}', 'value': str(printed), 'sheet': 'Payroll Register', 'cell': f'K{ws.max_row}'})
    for row_ in ws.iter_rows(min_row=6, min_col=7, max_col=17):   # every amount, totals included, shows as money
        for cell_ in row_:
            if isinstance(cell_.value, float): cell_.number_format = '#,##0.00'
    ws.column_dimensions[openpyxl.utils.get_column_letter(len(cols) + 1)].hidden = True   # the system's batch column, hidden as exported
    for r_ in range(6, ws.max_row + 1):
        if isinstance(ws.cell(r_, 1).value, (dt.date, dt.datetime)) and ws.cell(r_, 2).value: ws.cell(r_, len(cols) + 1).value = f"B{ws.cell(r_, 1).value:%y%m%d}"
    qrows = sorted({int(f['cell'][1:]) for f in lab['fields'] if f['field'].startswith('quarter_total')})
    finish_export(wb, ws, 5, [('Report', 'PR110 Payroll Register'), ('Company', v['entity']['name']), ('Client number', v['client']), ('Check dates', f"{doc['from']} through {doc['to']}"),
                              ('Departments', 'All'), ('Employee status', 'All'), ('Source system', v['provider']), ('Run', f'{run:%m/%d/%Y} 07:42 AM')],
                  total_rows=qrows, total_cols=range(7, 18), label_row='GRAND TOTAL')
    wb.save(path); recalc(path); return lab

def render(case, doc, v, path, doc_id):
    """Prints one planned document to path and returns its label."""
    if doc['type'] == 'payroll_register_xlsx': return render_register_xlsx(path, v, case, doc, doc_id)
    if doc['type'] == 'trial_balance_xlsx': return render_tb_xlsx(path, v, doc_id)
    if doc['type'] == 'vendor_detail_csv': return render_vendor_csv(path, v, doc_id, {s.get('ledger_name', s['name']) for s in case.truth.subcontractors})
    if doc['type'] == 'agreement_docx': return render_docx(path, v, doc_id)
    if doc['type'] == 'tip_credit_xlsx': return render_tip_credit_xlsx(path, v, doc_id)
    if doc['type'] == 'pay_rates_xlsx': return render_pay_rates_xlsx(path, v, doc_id)
    if doc['type'] == 'project_list_xlsx': return render_project_list_xlsx(path, v, doc_id)
    if doc['type'] == 'table_xlsx': return render_table_xlsx(path, v, doc_id)
    landscape_types = ('payroll_summary_pdf', 'payroll_journal_pdf')
    size = landscape(letter) if doc['type'] in landscape_types else letter; page_h = 612 if doc['type'] in landscape_types else 792
    # the issuer's house style; government and carrier forms ignore it
    header = (v.get('header') or [None])[0] if isinstance(v, dict) else None
    letter_ = (v.get('letterhead') or [None])[0] if isinstance(v, dict) else None
    F.STYLE = F.style_for((v.get('provider') if isinstance(v, dict) else None) or letter_ or header or (v.get('bank') if isinstance(v, dict) else None) or case.spec['entities'][0]['name'])
    # a first pass counts the pages, so every page can say page x of y
    import io, copy as _copy
    F.PAGE_TOTAL = None; c0 = rl.Canvas(io.BytesIO(), pagesize=size); r0 = Recorder(doc_id, page_h)
    RENDERERS[doc['type']](c0, r0, _copy.deepcopy(v), case, doc); F.PAGE_TOTAL = r0.page
    c = rl.Canvas(path, pagesize=size); rec = Recorder(doc_id, page_h)
    RENDERERS[doc['type']](c, rec, v, case, doc); c.save(); F.PAGE_TOTAL = None
    return rec.label(os.path.basename(path))

def treat(path, out_path, treatment, rng, options=None):
    """Applies a physical treatment to a printed PDF: native, scanned, faxed or phone_photo. Returns the geometry of each treated page.
    options: upside_down, the index of a page fed into the scanner upside down; blank_back, a blank reverse side after each page."""
    options = options or {}
    if treatment in (None, 'native'): shutil.copy(path, out_path); return []
    import common; common.GEOM.clear()
    imgs = raster(path, 150)
    if treatment == 'scanned':
        out = []
        for n, i in enumerate(imgs):
            turned = n == options.get('upside_down')
            img = scan_effect(i.rotate(180) if turned else i, rng, 1.0)
            if turned: common.GEOM[-1] = ('rotate', common.GEOM[-1][1] + 180)   # the page went in upside down
            out.append(img)
            if options.get('blank_back'):
                from PIL import Image as _I
                out.append(scan_effect(_I.new('L', i.size, 252).convert(i.mode), rng, 0.5))   # the blank reverse side of a duplex scan
        images_to_pdf(out, out_path)
    elif treatment == 'faxed': images_to_pdf([fax_effect(i, rng) for i in imgs], out_path)
    elif treatment == 'phone_photo': phone_photo(imgs[0], rng).save(out_path, quality=82)
    else: raise ValueError(f'unknown treatment {treatment}')
    import common; return list(common.GEOM)

# ---------------------------------------------------------------- tax filings, ledgers, certificates and contractor records

@model('irs_w3')
def m_w3(case, doc):
    e = case.truth.entities[doc['entity']]; y = int(doc['year'])
    rows = [r for r in case.truth.rows_for(entity=doc['entity']) if r['pay_date'].year == y]
    t = {k: sum((r[k] for r in rows), D(0)) for k in ('gross', 'ss_wages', 'k401', 'fed_wh', 'state_wh', 'tips')}
    return dict(year=str(y), n=len({r['emp_id'] for r in rows}), ein=e['ein'], name=e['name'], address=e['address'], city=e['city'], b1=t['gross'] + t['tips'] - t['k401'], b2=t['fed_wh'],
                b3=t['ss_wages'], b5=t['gross'] + t['tips'], b12=t['k401'], state_id=e['ui_account'], b16=t['gross'] + t['tips'] - t['k401'], b17=t['state_wh'], signer=e['signer'], title=e['signer_title'], date=f'01/27/{y + 1}')

@renderer('irs_w3')
def r_w3(c, rec, v, case, doc): F.w3(c, rec, v)

@model('irs_940')
def m_940(case, doc):
    e = case.truth.entities[doc['entity']]; y = int(doc['year']); total, by = case.truth.annual_gross(doc['entity'], y)
    excess = sum((max(D(0), v - D(str(doc.get('wage_base', 7000)))) for v in by.values()), D(0)); taxable = total - excess; tax = m(taxable * D('0.006'))
    return dict(year=str(y), ein=e['ein'], name=e['name'], trade=e.get('trade', ''), address=e['address'], city=e['city'], l3=total, l4=D(0), l5=excess, l7=taxable, l8=tax, l13=tax, signer=e['signer'], title=e['signer_title'], date=f'01/29/{y + 1}')

@renderer('irs_940')
def r_940(c, rec, v, case, doc): F.f940(c, rec, v)

def dept_wages(case, entity, year, depts):
    return sum((r['gross'] for r in case.truth.rows_for(entity=entity) if r['pay_date'].year == int(year) and r['dept'] in depts), D(0))

@model('tax_return_business')
def m_1120s(case, doc):
    e = case.truth.entities[doc['entity']]; v = dict(doc['values'])
    v.update(year=doc['year'], name=e['name'], address=e['address'], city=e['city'], ein=e['ein'],
             l7=dept_wages(case, doc['entity'], doc['year'], doc['officer_depts']), l8=dept_wages(case, doc['entity'], doc['year'], doc['wage_depts']) + D(str(doc.get('accrual', 0))))
    return {k: (D(str(x)) if k.startswith('l') and k[1:2].isdigit() else x) for k, x in v.items()}

@renderer('tax_return_business')
def r_1120s(c, rec, v, case, doc): F.f1120s(c, rec, v)

def sub_payments(case):
    out = []
    for s in case.truth.subcontractors:
        for p in s['payments']: out.append(dict(p, payee=s.get('ledger_name', s['name']), sub_id=s['id']))
    return out

@model('vendor_detail_csv')
def m_vendor(case, doc):
    rng = case.rng; rows = [(dt.date.fromisoformat(p['date']), 'Check', p['check'], p['payee'], p['memo'], D(str(p['amount']))) for p in sub_payments(case)]
    for x in case.spec.get('payees_1099', []):
        if x.get('ledger_payments'): rows += [(dt.date.fromisoformat(pm['date']), 'Check', pm['check'], x['display_name'], pm.get('memo', 'Contract driver settlement'), D(str(pm['amount']))) for pm in x['payments']]
    rows += [(dt.date.fromisoformat(c['date']), 'Check', c['check'], 'Cash', c['memo'], D(str(c['amount']))) for c in case.spec.get('cash_payments', [])]
    for g in doc.get('recurring', []):
        d0 = dt.date.fromisoformat(g['first'])
        for k in range(g['count']):
            amt = D(str(g['amount'])) if 'amount' in g else D(str(round(rng.uniform(g['low'], g['high']), 2)))
            dd = d0 + dt.timedelta(days=g['every_days'] * k) if 'every_days' in g else dt.date(d0.year + (d0.month - 1 + k) // 12, (d0.month - 1 + k) % 12 + 1, d0.day)
            rows.append((dd, g['type'], str(g.get('first_check', 0) + k * g.get('check_step', 1)) if g['type'] != 'Credit Card' else '', g['payee'], g['memo'].format(month=dd.strftime('%B')), amt))
    for o in doc.get('other', []): rows.append((dt.date.fromisoformat(o['date']), o['type'], o['check'], o['payee'], o['memo'], D(str(o['amount']))))
    # an export holds nothing dated after it was run, the day before the records went to the auditor
    cut = dt.date.fromisoformat(case.spec['audit']['records_received_date']) - dt.timedelta(days=1)
    rows = sorted([r for r in rows if r[0] <= cut], key=lambda r: (r[0], r[2]))
    return dict(rows=rows, entity=case.truth.entities[doc['entity']], year=doc['year'], first=rows[0][0] if rows else None, last=rows[-1][0] if rows else None)

def render_vendor_csv(path, v, doc_id, sub_names):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f); w.writerow([v['entity']['name']]); w.writerow(['Vendor Transaction Detail']); w.writerow([f"{v['first']:%B %d, %Y} through {v['last']:%B %d, %Y}" if v.get('first') else f"January through December {v['year']}"]); w.writerow([]); w.writerow(['Date', 'Type', 'Num', 'Name', 'Memo', 'Amount'])
        for r in v['rows']: w.writerow([r[0].strftime('%m/%d/%Y'), r[1], r[2], r[3], r[4], f'-{r[5]:,.2f}'])
    fields = []
    for i, r in enumerate(v['rows']):
        if r[3] not in sub_names and r[3] != 'Cash' and not r[2]: continue
        n = i + 6
        fields += [{'field': f'payment[{r[2]}]', 'raw': f'-{r[5]:,.2f}', 'value': str(-m(r[5])), 'sheet': 'csv', 'cell': f'F{n}'},
                   {'field': f'payment[{r[2]}].date', 'raw': r[0].strftime('%m/%d/%Y'), 'value': str(r[0]), 'sheet': 'csv', 'cell': f'A{n}'},
                   {'field': f'payment[{r[2]}].name', 'raw': r[3], 'value': r[3], 'sheet': 'csv', 'cell': f'D{n}'},
                   {'field': f'payment[{r[2]}].memo', 'raw': r[4], 'value': r[4], 'sheet': 'csv', 'cell': f'E{n}'}]
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': None, 'doc_type': 'general_ledger'}], 'fields': fields}

@model('trial_balance_xlsx')
def m_tb(case, doc):
    accts = []
    for a in doc['accounts']:
        a = dict(a)
        if 'wage_depts' in a: a['debit'] = float(dept_wages(case, doc['entity'], doc['year'], a['wage_depts']) + D(str(a.get('plus', 0))))
        if a.get('subcontract_payments'): a['debit'] = float(sum((D(str(p['amount'])) for p in sub_payments(case) if p['date'][:4] == str(doc['year'])), D(0)))
        accts.append(a)
    return dict(accounts=accts, entity=case.truth.entities[doc['entity']], year=doc['year'], note=doc.get('note'))

def render_tb_xlsx(path, v, doc_id):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Trial Balance'
    ws.append([v['entity']['name']]); ws.append(['Trial Balance']); ws.append([f"As of December 31, {v['year']}"]); ws.append([]); ws.append(['Account', 'Description', 'Debit', 'Credit'])
    fields = []
    for a in v['accounts']:
        ws.append([a['number'], a['name'], a.get('debit'), a.get('credit')])
        for col_ in (3, 4):
            if isinstance(ws.cell(ws.max_row, col_).value, (int, float)): ws.cell(ws.max_row, col_).number_format = '#,##0.00'
        if a.get('field'): fields.append({'field': a['field'], 'raw': f"{D(str(a['debit'])):,.2f}", 'value': str(m(a['debit'])), 'sheet': 'Trial Balance', 'cell': f'C{ws.max_row}'})
    n = 5 + len(v['accounts']); ws.append([]); ws.append(['', 'Total', f'=SUM(C6:C{n})', f'=SUM(D6:D{n})'])
    if v['note']: ws.append([]); ws.append(['', v['note']])
    for col, wdt in zip('ABCD', [9, 38, 14, 14]): ws.column_dimensions[col].width = wdt
    finish_export(wb, ws, 5, [('Report', 'Trial balance'), ('Company', v['entity']['name']), ('As of', f"December 31, {v['year']}"), ('Accounts', 'All accounts with activity'), ('Basis', 'Accrual')])
    wb.save(path); recalc(path); return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': 'Trial Balance', 'doc_type': 'general_ledger'}], 'fields': fields}

@model('irs_1099_set')
def m_1099(case, doc):
    e = case.truth.entities[doc['entity']]; return dict(forms=doc['forms'], payer=dict(year=doc['year'], payer=e['name'], payer_addr=e['address'], payer_city=e['city'], payer_phone=e['phone'], payer_tin=e['ein']))

@renderer('irs_1099_set')
def r_1099(c, rec, v, case, doc):
    forms = v['forms']
    for n, f in enumerate(forms):
        tin = f['tin'] if f['tin'] not in case.tins else case.tins[f['tin']]
        before = len(rec.fields); slot = n % 3
        F.f1099(c, rec, dict(v['payer'], recip=f['name'], recip_tin=tin, recip_addr=f['address'], recip_city=f['city'], amount=f['amount']), f['kind'],
                slot=slot, new_page=slot == 0, end_page=slot == 2 or n == len(forms) - 1)
        for fl in rec.fields[before:]: fl['field'] = f"{fl['field']}[{f['name'].title()}]"   # each form's values carry its recipient

@model('certificate_of_insurance')
def m_cert(case, doc):
    c = dict(doc['certificate']) if 'certificate' in doc else dict(next(x for x in case.truth.subcontractors if x['id'] == doc['subcontractor'])['certificate'])
    c['holder'] = [case.truth.entities[doc['entity']]['name'], case.truth.entities[doc['entity']]['address'], case.truth.entities[doc['entity']]['city']]
    c['lines'] = [dict(l, policy=l.get('policy') or f"{l['prefix']}{case.rng.randint(100000, 9999999)}") for l in c['lines']]
    return c

@renderer('certificate_of_insurance')
def r_cert(c, rec, v, case, doc): F.certificate(c, rec, v)

@model('text_document')
def m_text(case, doc): return dict(doc['content'])


# Standard clauses that real agreements and leases carry, after the terms particular to the deal.
CLAUSES = {
 'subcontract_agreement': [
  ['h', 'Indemnification'], 'To the fullest extent permitted by law, Subcontractor shall defend, indemnify and hold harmless Contractor and the owner of the project from all claims, damages, losses and expenses arising out of or resulting from the performance of Subcontractor\'s work, to the extent caused by the acts or omissions of Subcontractor or anyone employed by it.',
  ['h', 'Insurance requirements'], 'Subcontractor shall maintain, at its own expense and for the duration of the work, workers compensation insurance as required by the law of the state where the work is performed, employers liability insurance, and commercial general liability insurance written on an occurrence basis. Subcontractor shall furnish certificates of insurance before starting work and upon each renewal. Failure to furnish a current certificate entitles Contractor to withhold payment.',
  ['h', 'Compliance with laws and safety'], 'Subcontractor shall comply with all laws, codes and regulations that apply to its work, including those governing workplace safety, and shall attend project safety meetings when asked. Subcontractor is responsible for the supervision and safety of its own workers.',
  ['h', 'Payment and lien waivers'], 'Each payment is conditioned on receipt of a conditional lien waiver for the amount requested and an unconditional lien waiver for the amount paid on the prior request. Contractor may withhold from any payment amounts needed to protect it against defective work, unpaid claims or failure to provide certificates of insurance.',
  ['h', 'Changes'], 'No change in the work, price or schedule is valid unless agreed in writing and signed by both parties before the changed work begins.',
  ['h', 'Termination'], 'Contractor may terminate this agreement on seven days\' written notice if Subcontractor fails to perform its work properly or promptly, fails to maintain the required insurance, or fails to pay its own workers and suppliers.',
  ['h', 'Governing law and notices'], 'This agreement is governed by the law of the state where the work is performed. Notices shall be in writing and delivered to the addresses stated above, or to such other address as a party gives by notice.',
  ['h', 'Entire agreement'], 'This agreement is the entire agreement between the parties for the work described and replaces all earlier proposals and understandings. It may be signed in counterparts.'],
 'lease_agreement': [
  ['h', 'Security deposit'], 'Tenant has paid a security deposit equal to one month\'s rent, which Landlord shall return within thirty days after the end of the term, less any amounts owed under this lease.',
  ['h', 'Maintenance and repairs'], 'Tenant shall keep the interior of the premises in good order and repair. Landlord shall maintain the roof, structure, parking areas and building systems serving the premises, except for damage caused by Tenant.',
  ['h', 'Utilities'], 'Tenant shall pay for electricity, gas, water, telephone and data service used at the premises.',
  ['h', 'Insurance'], 'Tenant shall carry commercial general liability insurance with limits of not less than one million dollars for each occurrence, naming Landlord as an additional insured, and shall give Landlord a certificate of insurance each year.',
  ['h', 'Assignment and subletting'], 'Tenant may not assign this lease or sublet any part of the premises without Landlord\'s written consent, which Landlord shall not unreasonably withhold.',
  ['h', 'Default'], 'If Tenant fails to pay rent within ten days after it is due, or fails to perform any other obligation within thirty days after notice, Landlord may terminate this lease and recover possession of the premises.',
  ['h', 'Surrender'], 'At the end of the term Tenant shall return the premises broom clean and in the same condition as at the start, apart from ordinary wear.',
  ['h', 'Governing law, notices and entire agreement'], 'This lease is governed by the law of the state where the premises are located. Notices shall be in writing and delivered to the addresses stated above. This lease is the entire agreement between the parties for the premises.'],
 'service_agreement': [
  ['h', 'Term and termination'], 'This agreement continues from month to month until either party ends it on thirty days\' written notice.',
  ['h', 'Insurance and indemnity'], 'Each party shall carry its own workers compensation and general liability insurance and shall indemnify the other against claims arising from its own acts or those of its employees.',
  ['h', 'Governing law and entire agreement'], 'This agreement is governed by the law of the state where the kitchen is located. It is the entire agreement between the parties for its subject.']}

@renderer('text_document')
def r_text(c, rec, v, case, doc):
    paras = list(v['paragraphs']) + (CLAUSES.get(v['doc_type'], []) if not v.get('short') else [])
    F.text_doc(c, rec, v['doc_type'], v.get('letterhead'), v.get('title'), paras, sign=v.get('sign'))

@model('table_document')
def m_table(case, doc): return dict(doc['content'])

@renderer('table_document')
def r_table(c, rec, v, case, doc):
    total_row = len(v['rows']) - 1
    rf = v.get('row_fields')
    def fp(ri, ci):
        if v.get('total_field') and ri == total_row and ci == len(v['cols']) - 1: return v['total_field']
        if rf and ci < len(rf) and rf[ci] and not str(v['rows'][ri][0]).startswith('**'): return f"row[{v['rows'][ri][0]}].{rf[ci]}"
        if not rf: return f'cell[{ri}][{ci}]'   # a plain table records every cell, so a declared figure can find the cell that prints it
        return None
    foot = f"Terms: Net 30. Please make checks payable to {v['header'][0]}. Thank you for your business." if v['doc_type'] == 'subcontractor_invoice' else v.get('footer')
    F.table_doc(c, rec, v['doc_type'], v['header'], v['cols'], v['rows'], v['widths'], field_prefix=fp, font=v.get('font', 8.5), row_h=v.get('row_h', 14), footer=foot)
    # A declared field takes the location of the printed line that contains it.
    for f in v.get('extra_fields', []):
        host = next((x for x in rec.fields if x['field'].startswith(('cell[', 'row[')) and f['raw'] == x['raw']), None) or next((x for x in rec.fields if f['raw'] in x['raw']), None)
        rec.fields.append(dict(f, page=host['page'], box=host['box']) if host else dict(f, page=1, box=None))

@model('payroll_journal_pdf')
def m_journal(case, doc):
    return dict(rows=[r for r in case.truth.rows_for(entity=doc['entity'], quarter=doc['quarter']) if on_register(case, r)], provider=doc['provider'], entity=case.truth.entities[doc['entity']], quarter=doc['quarter'], first_check=doc.get('first_check', 51200))

JCOLS = {0: 'date', 1: 'check', 2: 'emp', 3: 'name', 6: 'regular', 7: 'overtime', 8: 'gross'}

@renderer('payroll_journal_pdf')
def r_journal(c, rec, v, case, doc):
    cols = ['Check Date', 'Check #', 'Emp', 'Employee', '>Reg Hrs', '>OT Hrs', '>Regular', '>Overtime', '>Gross', '>401(k)', '>Fed', '>FICA', '>State', '>Net']
    widths = [56, 46, 36, 112, 44, 40, 60, 58, 62, 50, 50, 52, 46, 56]; out, chk = [], v['first_check']
    for pd in sorted({r['pay_date'] for r in v['rows']}):
        blk = [r for r in v['rows'] if r['pay_date'] == pd]
        for r in blk:
            chk += 1; out.append([pd.strftime('%m/%d/%Y'), str(chk), r['emp_id'], r['name'], f"{r['reg_hours']:.2f}", f"{r['ot_hours']:.2f}", fmt(r['reg_pay']), fmt(r['ot_pay']), fmt(r['gross']), fmt(r['k401']), fmt(r['fed_wh']), fmt(r['ss_wh'] + r['med_wh']), fmt(r['state_wh']), fmt(r['net'])])
        out.append([f'**{pd:%m/%d/%Y} Total', '', '', f'{len(blk)} checks', '', '', '', fmt(sum((r["ot_pay"] for r in blk), D(0))), fmt(sum((r['gross'] for r in blk), D(0))), '', '', '', '', ''])
    y, n = v['quarter'].split('-Q')
    F.table_doc(c, rec, 'payroll_register', [v['provider'], f"Payroll Journal by Check Date     Company: {v['entity']['name']}", f"Check dates {int(n) * 3 - 2:02d}/01/{y} through {quarter_end(v['quarter'])}"], cols, out, widths,
                field_prefix=lambda ri, ci: (f'check_total_gross[{out[ri][0][2:12]}]' if (out[ri][0].startswith('**') and ci == 8) else
                                             (f"row[{dt.datetime.strptime(out[ri][0], '%m/%d/%Y').date()}][{out[ri][2]}].{JCOLS[ci]}" if (not out[ri][0].startswith('**') and ci in JCOLS) else None)),
                landscape_=True, footer=f"{v['provider']}  |  Confidential payroll information")


@model('blank_page')
def m_blank(case, doc): return {}

@renderer('blank_page')
def r_blank(c, rec, v, case, doc): rec.new_page('blank_page'); c.showPage()

@model('bank_statement')
def m_bank(case, doc):
    """One month of a business checking statement: checks from the vendor ledger and payroll direct deposits from the truth."""
    led = MODELS['vendor_detail_csv'](case, next(d for d in case.spec['documents'] if d['key'] == doc['ledger_doc']))
    y, mo = map(int, doc['month'].split('-'))
    rows = [(r[0], f'CHECK {r[2]}' if r[1] == 'Check' else f'ONLINE PMT {r[3][:18].upper()}', -r[5]) for r in led['rows'] if r[0].year == y and r[0].month == mo and r[1] != 'Credit Card']
    for pd in sorted({r['pay_date'] for r in case.truth.rows if r['pay_date'].year == y and r['pay_date'].month == mo}):
        rows.append((pd, f"{doc['payroll_payee']} PAYROLL DIRECT DEP", -sum((r['net'] for r in case.truth.rows if r['pay_date'] == pd), D(0))))
    for dd, amt in doc['deposits']: rows.append((dt.date.fromisoformat(dd), 'DEPOSIT', D(str(amt))))
    rows.sort(key=lambda r: r[0]); return dict(rows=rows, opening=D(str(doc['opening'])), bank=doc['bank'], account=doc['account'], entity=case.truth.entities[doc['entity']], month=doc['month'])

@renderer('bank_statement')
def r_bank(c, rec, v, case, doc):
    y, mo = v['month'].split('-'); bal = v['opening']; out = [[f'{mo}/01/{y}', 'Beginning balance', '', '', fmt(bal)]]
    for dd, desc, amt in v['rows']:
        bal += amt; out.append([dd.strftime('%m/%d/%Y'), desc, fmt(-amt) if amt < 0 else '', fmt(amt) if amt > 0 else '', fmt(bal)])
    last = (dt.date(int(y), int(mo) % 12 + 1, 1) if int(mo) < 12 else dt.date(int(y) + 1, 1, 1)) - dt.timedelta(days=1)
    F.table_doc(c, rec, 'other', [v['bank'], f"Business Checking  {v['account']}     {v['entity']['name']}", f"Statement period {mo}/01/{y} - {last:%m/%d/%Y}"], ['Date', 'Description', '>Withdrawals', '>Deposits', '>Balance'], out, [70, 230, 80, 80, 80], font=8, row_h=13)
    # the account summary and the notices a bank prints on the reverse page
    w_ = sum(-a for _, _, a in v['rows'] if a < 0); d_ = sum(a for _, _, a in v['rows'] if a > 0)
    rec.new_page('other'); S = F.STYLE; c.setFont(S['bold'], 11); c.drawString(54, 740, 'Account summary')
    for k_, (lab_, val) in enumerate((('Beginning balance', v['opening']), ('Deposits and credits', d_), ('Withdrawals and debits', w_), ('Ending balance', v['opening'] + d_ - w_))):
        c.setFont(S['regular'], 9.5); c.drawString(70, 720 - 15 * k_, lab_); c.drawRightString(330, 720 - 15 * k_, fmt(val))
    c.setFont(S['bold'], 10); c.drawString(54, 640, 'Important information about your account')
    from reportlab.lib.utils import simpleSplit
    y_ = 622
    for para in ('In case of errors or questions about your electronic transfers, call us or write to us at the address on the front of this statement as soon as you can. We must hear from you no later than 60 days after we sent the first statement on which the error appeared.',
                 'Please examine this statement promptly. If you do not notify us of any error, forgery or unauthorized item within the time the law allows, the statement will be considered correct.',
                 'Deposits are insured by the FDIC up to the maximum amount allowed by law. Member FDIC. Equal Housing Lender.'):
        for ln in simpleSplit(para, S['regular'], 8.5, 500): c.setFont(S['regular'], 8.5); c.drawString(54, y_, ln); y_ -= 11
        y_ -= 6
    F.page_footer(c, 612, rec.page); c.showPage()


@model('task_time_report')
def m_task(case, doc):
    """Hours by class for the workers who keep time records by task, by quarter, from the truth and each worker's audited shares."""
    out = []
    if any(isinstance(case.truth.person(pid)['class']['audited'], str) for pid in doc['people']): case.evaluation().resolve_governing({})   # a class that a rule finds is set first
    for pid in doc['people']:
        p = case.truth.person(pid); sh = p['class']['audited']
        for q in sorted({r['quarter'] for r in case.truth.rows_for(person=pid, policy_only=True)}):
            hrs = sum((r['reg_hours'] + r['ot_hours'] for r in case.truth.rows_for(person=pid, quarter=q, policy_only=True)), D(0))
            row = [pid, p['name'], q.replace('-', ' ')] + [f"{m(hrs * D(str(sh.get(c, 0)))):.2f}" for c in doc['codes']] + [f'{hrs:.2f}']
            out.append(row)
    return dict(rows=out, codes=doc['codes'], labels=doc['labels'], header=doc['header'])

@renderer('task_time_report')
def r_task(c, rec, v, case, doc):
    cols = ['Emp', 'Employee', 'Quarter'] + [f'>{l}' for l in v['labels']] + ['>Total Hrs']
    names_ = {0: 'emp', 1: 'name', 2: 'quarter', **{3 + i: f'hours[{l}]' for i, l in enumerate(v['labels'])}, 3 + len(v['labels']): 'total_hours'}
    fp = lambda ri, ci: f"row[{v['rows'][ri][0]}][{v['rows'][ri][2]}].{names_[ci]}" if not str(v['rows'][ri][0]).startswith('**') and ci in names_ else None
    F.table_doc(c, rec, 'time_records', v['header'], cols, v['rows'], [36, 118, 56] + [int(270 / len(v['labels']))] * len(v['labels']) + [60], field_prefix=fp, font=8, row_h=13)


@model('dispatch_summary')
def m_dispatch(case, doc):
    """Miles by state by quarter for each driver, from pay and the driver's state shares, for check dates from doc['from'] to doc['to'].
    Employees' miles follow pay at the per-mile rate in the specification."""
    out = []; per_mile = D(str(doc['pay_per_mile'])); lo, hi = doc['from'], doc['to']
    drivers = [(p['id'], p['name'], p.get('state_shares') or {p['state']: 1}, [r for r in case.truth.rows_for(person=p['id']) if lo <= str(r['pay_date']) <= hi]) for p in case.truth.people if p.get('driver')]
    for pid, name, sh, rows in drivers:
        for q in sorted({r['quarter'] for r in rows}):
            miles = sum((r['gross'] for r in rows if r['quarter'] == q), D(0)) / per_mile
            out.append([pid, name, q.replace('-', ' ')] + [f"{int(miles * D(str(sh.get(s, 0)))):,}" for s in doc['states']] + [f'{int(miles):,}'])
    for x in case.spec.get('payees_1099', []):
        if not x.get('driver'): continue
        pays = [pm for pm in x['payments'] if lo <= pm['date'] <= hi]
        for q in sorted({f"{pm['date'][:4]}-Q{(int(pm['date'][5:7]) - 1) // 3 + 1}" for pm in pays}):
            amt = sum((D(str(pm['amount'])) for pm in pays if f"{pm['date'][:4]}-Q{(int(pm['date'][5:7]) - 1) // 3 + 1}" == q), D(0)); miles = amt / D(str(x['pay_per_mile']))
            out.append([x['payee_id'], x['display_name'], q.replace('-', ' ')] + [f"{int(miles * D(str(x['state_shares'].get(s, 0)))):,}" for s in doc['states']] + [f'{int(miles):,}'])
    return dict(rows=out, states=doc['states'], header=doc['header'])

@renderer('dispatch_summary')
def r_dispatch(c, rec, v, case, doc):
    cols = ['Driver', 'Name', 'Quarter'] + [f'>{s} miles' for s in v['states']] + ['>Total miles']
    names_ = {0: 'id', 1: 'name', 2: 'quarter', **{3 + i: f'miles[{s}]' for i, s in enumerate(v['states'])}, 3 + len(v['states']): 'total_miles'}
    fp = lambda ri, ci: f"row[{v['rows'][ri][0]}][{v['rows'][ri][2]}].{names_[ci]}" if ci in names_ else None
    F.table_doc(c, rec, 'jobsite_records', v['header'], cols, v['rows'], [56, 128, 60] + [int(240 / len(v['states']))] * len(v['states']) + [62], field_prefix=fp, font=8, row_h=13)


@model('hours_by_location')
def m_location(case, doc):
    """Hours by work location by quarter for the listed workers, from their hours and location shares."""
    out = []
    for pid in doc['people']:
        p = case.truth.person(pid); sh = p['location_shares']
        for q in sorted({r['quarter'] for r in case.truth.rows_for(person=pid, policy_only=True)}):
            hrs = sum((r['reg_hours'] + r['ot_hours'] for r in case.truth.rows_for(person=pid, quarter=q, policy_only=True)), D(0))
            out.append([pid, p['name'], q.replace('-', ' ')] + [f"{m(hrs * D(str(sh.get(l, 0)))):.2f}" for l in doc['locations']] + [f'{hrs:.2f}'])
    return dict(rows=out, locations=doc['locations'], header=doc['header'])

@renderer('hours_by_location')
def r_location(c, rec, v, case, doc):
    cols = ['Emp', 'Employee', 'Quarter'] + [f'>{l}' for l in v['locations']] + ['>Total Hrs']
    names_ = {0: 'emp', 1: 'name', 2: 'quarter', **{3 + i: f'hours[{l}]' for i, l in enumerate(v['locations'])}, 3 + len(v['locations']): 'total_hours'}
    fp = lambda ri, ci: f"row[{v['rows'][ri][0]}][{v['rows'][ri][2]}].{names_[ci]}" if ci in names_ else None
    F.table_doc(c, rec, 'jobsite_records', v['header'], cols, v['rows'], [36, 118, 56] + [int(270 / len(v['locations']))] * len(v['locations']) + [60], field_prefix=fp, font=8, row_h=13)


@model('monthly_reports_statement')
def m_monthly(case, doc):
    """The monthly payroll reports as filed by the payroll service, from the reports computed for the case."""
    codes = sorted({c for r in case.spec['monthly_reports'] for c in r['payroll']})
    rows = [[r['month'][5:] + '/' + r['month'][:4]] + [f"{int(r['payroll'].get(c, 0)):,}" for c in codes] + [f"{sum(int(v) for v in r['payroll'].values()):,}", r['billed_date'][5:7] + '/' + r['billed_date'][8:] + '/' + r['billed_date'][:4]] for r in case.spec['monthly_reports']]
    return dict(rows=rows, codes=codes, header=doc['header'])

@renderer('monthly_reports_statement')
def r_monthly(c, rec, v, case, doc):
    cols = ['Month'] + [f'>Code {x}' for x in v['codes']] + ['>Total reported', '>Filed']
    names_ = {0: 'month', **{1 + i: f'payroll[{x}]' for i, x in enumerate(v['codes'])}, 1 + len(v['codes']): 'total', 2 + len(v['codes']): 'filed'}
    fp = lambda ri, ci: f"report[{v['rows'][ri][0][3:]}-{v['rows'][ri][0][:2]}].{names_[ci]}" if ci in names_ else None
    F.table_doc(c, rec, 'payroll_report', v['header'], cols, v['rows'], [60] + [int(300 / len(v['codes']))] * len(v['codes']) + [90, 80], font=8.5, row_h=14, field_prefix=fp)


# ---------------------------------------------------------------- forms added for party evidence
for _t, _f in (('policy_information_page', 'policy_information_page'), ('irs_w9', 'w9'), ('business_registration', 'business_registration'), ('first_report_of_injury', 'first_report_of_injury'), ('license_record', 'license_record'), ('apprentice_agreement', 'apprentice_agreement'), ('gl_declarations', 'gl_declarations'), ('cancellation_notice', 'cancellation_notice'), ('carrier_snapshot', 'carrier_snapshot'), ('ifta_return', 'ifta_return'), ('business_license', 'business_license'), ('return_receipt', 'return_receipt')):
    MODELS[_t] = (lambda case, doc: dict(doc['content']))
    RENDERERS[_t] = (lambda fn: (lambda c, rec, v, case, doc: getattr(F, fn)(c, rec, v)))(_f)

CLASS_NAMES = {'5551': 'Roofing, all kinds, and drivers', '8810': 'Clerical office employees NOC', '9082': 'Restaurant NOC', '9083': 'Restaurant, fast food'}

def m_information_page(case, doc):
    """The information page prints the policy's classes, estimates and rates from the same calculation as the policy extract."""
    v = dict(doc['content']); pol = case.spec['policy']; ev = case.evaluation()
    if not v.get('rows'):
        name_ = lambda st, cc: (case.pack.one('class_codes', pol['effective'], state=st, class_code=cc) or {}).get('phraseology') or CLASS_NAMES.get(cc, 'See classification manual')
        v['rows'] = [[e['state'], e['class_code'], name_(e['state'], e['class_code']), f"{int(e['amount']):,}", str(ev.rate(e['state'], e['class_code']))] for e in pol['estimates']]
    return v
MODELS['policy_information_page'] = m_information_page

def render_email(path, v, doc_id, attachments):
    """Writes an email file. Headers and body lines are recorded by their line number in the file.
    attachments: list of (file name, path). The MIME boundary is fixed so the file is reproducible."""
    import email.policy, email.utils
    from email.message import EmailMessage
    msg = EmailMessage(policy=email.policy.SMTP)
    msg['From'] = v['from']; msg['To'] = v['to']; msg['Date'] = v['date']; msg['Subject'] = v['subject']
    msg['Message-ID'] = v['message_id']
    msg.set_content('\n'.join(v['body']) + '\n', cte='7bit')
    for name, p in attachments:
        sub = {'.docx': 'vnd.openxmlformats-officedocument.wordprocessingml.document', '.xlsx': 'vnd.openxmlformats-officedocument.spreadsheetml.sheet'}.get(os.path.splitext(name.lower())[1], 'pdf')
        msg.add_attachment(open(p, 'rb').read(), maintype='application', subtype=sub, filename=name)
    if attachments: msg.set_boundary('==records-' + doc_id + '==')
    data = msg.as_bytes(); open(path, 'wb').write(data)
    lines = data.decode('ascii').split('\r\n')
    def line_of(text, start=0):
        return next(i + 1 for i in range(start, len(lines)) if lines[i] == text)
    fields = [{'field': 'email_from', 'raw': v['from'], 'value': v['from'], 'line': line_of('From: ' + v['from'])},
              {'field': 'email_to', 'raw': v['to'], 'value': v['to'], 'line': line_of('To: ' + v['to'])},
              {'field': 'email_date', 'raw': v['date'], 'value': v['date'], 'line': line_of('Date: ' + v['date'])},
              {'field': 'email_subject', 'raw': v['subject'], 'value': v['subject'], 'line': line_of('Subject: ' + v['subject'])}]
    body_start = lines.index('', line_of('Subject: ' + v['subject']))
    for i, b in enumerate(v['body']):
        if b: fields.append({'field': f'body[{i}]', 'raw': b, 'value': b, 'line': line_of(b, body_start)})
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'page': 1, 'doc_type': v.get('doc_type', 'correspondence')}], 'fields': fields}

def render_docx(path, v, doc_id):
    """Writes a Word document. Each paragraph is recorded by its number, counting from 1.
    Document dates and the archive time stamps are fixed so the file is reproducible."""
    import docx, zipfile, datetime as dt_
    document = docx.Document(); fields = []
    cp = document.core_properties; cp.author = v.get('author', ''); cp.created = cp.modified = dt_.datetime(*v['created']); cp.last_modified_by = v.get('author', '')
    paras = list(v['paragraphs']); sig_at = next((n for n, p in enumerate(paras) if isinstance(p, list) and p[0] == 'field' and p[1].startswith('signature')), len(paras))
    paras = paras[:sig_at] + (CLAUSES.get(v.get('doc_type'), []) if not v.get('short') else []) + paras[sig_at:]
    for i, p in enumerate(paras):
        if isinstance(p, list) and p[0] == 'h':
            para = document.add_paragraph(); para.add_run(p[1]).bold = True; text, name = p[1], f'para[{i}]'
        elif isinstance(p, list) and p[0] == 'field':
            para = document.add_paragraph(p[2]); text, name = p[2], p[1]
        else:
            para = document.add_paragraph(p); text, name = p, f'para[{i}]'
        fields.append({'field': name, 'raw': text, 'value': text, 'paragraph': len(document.paragraphs)})
    tmp = path + '.tmp'; document.save(tmp)
    with zipfile.ZipFile(tmp) as zin, zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in sorted(zin.infolist(), key=lambda x: x.filename):
            zi = zipfile.ZipInfo(item.filename, date_time=(2025, 6, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, zin.read(item.filename))
    os.remove(tmp)
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'page': 1, 'doc_type': v.get('doc_type', 'subcontract_agreement')}], 'fields': fields}

MODELS['agreement_docx'] = lambda case, doc: dict(doc['content'])
MODELS['email_eml'] = lambda case, doc: dict(doc['content'])

def m_tip_credit(case, doc):
    """Tip credit by tipped employee and quarter, from the payroll rows: hours worked, the cash wage, the credit taken and the tips reported."""
    v = dict(doc['content']); rows = []
    tipped = [p for p in case.truth.people if p.get('dept') == 'FOH']
    for q in v['quarters']:
        for p in tipped:
            xr = [r for r in case.truth.rows_for(person=p['id']) if r['quarter'] == q]
            if not xr: continue
            hours = sum((r['reg_hours'] + r['ot_hours'] for r in xr), D(0)); tips = sum((r['tips'] for r in xr), D(0))
            credit = min(tips, m(hours * D(v['credit_rate'])))
            rows.append([q, p['id'], p['name'], float(hours), float(D(v['cash_wage'])), float(D(v['credit_rate'])), float(credit), float(tips)])
    if v.get('copy_quarter'):   # a copying error: one quarter's rows repeat another's figures
        src_q, dst_q = v['copy_quarter']; src = {r[1]: r for r in rows if r[0] == src_q}
        rows = [[r[0], r[1], r[2]] + src[r[1]][3:] if r[0] == dst_q and r[1] in src else r for r in rows]
    v['rows'] = rows; return v
MODELS['tip_credit_xlsx'] = m_tip_credit

def render_tip_credit_xlsx(path, v, doc_id):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Tip Credit'
    ws.append([v['company']]); ws.append([v['title']]); ws.append([v['period']]); ws.append([])
    cols = ['Quarter', 'Emp', 'Employee', 'Hours worked', 'Cash wage', 'Tip credit rate', 'Tip credit', 'Tips reported']; ws.append(cols)
    names = {4: 'hours', 5: 'cash_wage', 6: 'credit_rate', 7: 'tip_credit', 8: 'tips'}; fields = []
    sub_rows = []
    for qi, q in enumerate(dict.fromkeys(r[0] for r in v['rows'])):
        first = ws.max_row + 1
        for r in [r for r in v['rows'] if r[0] == q]:
            ws.append(r); n = ws.max_row
            for col in (4, 5, 6, 7, 8): ws.cell(n, col).number_format = '#,##0.00'
            for col, nm in names.items():
                fields.append({'field': f"tip[{r[0]}][{r[1]}].{nm}", 'raw': f"{r[col - 1]:,.2f}", 'value': str(r[col - 1]), 'sheet': 'Tip Credit', 'cell': f'{openpyxl.utils.get_column_letter(col)}{n}'})
            fields.append({'field': f"tip[{r[0]}][{r[1]}].name", 'raw': r[2], 'value': r[2], 'sheet': 'Tip Credit', 'cell': f'C{n}'})
        last = ws.max_row; ws.append(['', '', f'{q} total']); s = ws.max_row; sub_rows.append(s); ws.cell(s, 3).font = Font(bold=True)
        for col in (4, 7, 8):
            L = openpyxl.utils.get_column_letter(col); ws.cell(s, col).value = f'=SUBTOTAL(9,{L}{first}:{L}{last})'; ws.cell(s, col).number_format = '#,##0.00'; ws.cell(s, col).font = Font(bold=True)
    finish_export(wb, ws, 5, [('Report', 'Tip credit by employee'), ('Company', v['company']), ('Period', v['period']), ('Cash wage', v['cash_wage']), ('Tip credit rate', v['credit_rate']), ('Employees', 'Tipped employees only')],
                  total_rows=sub_rows, total_cols=(4, 7, 8), label_row='Total')
    wb.save(path); recalc(path)
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': 'Tip Credit', 'doc_type': 'tip_report'}], 'fields': fields}

def m_pay_rates(case, doc):
    """Hourly rates of the field employees, from the people's rates. A rate may be overridden to plant an out-of-date entry."""
    v = dict(doc['content']); over = v.get('override', {})
    v['rows'] = [[p['id'], p['name'], p['title'], float(over.get(p['id'], {}).get('rate', p['rate'])), over.get(p['id'], {}).get('effective', v['effective'])]
                 for p in case.truth.people if p.get('dept') == 'FIELD']
    return v
MODELS['pay_rates_xlsx'] = m_pay_rates

def render_pay_rates_xlsx(path, v, doc_id):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Pay Rates'
    ws.append([v['company']]); ws.append([v['title']]); ws.append([v['note']]); ws.append([])
    ws.append(['Emp', 'Employee', 'Title', 'Hourly rate', 'Effective']); fields = []
    for r in v['rows']:
        ws.append(r); n = ws.max_row; ws.cell(n, 4).number_format = '#,##0.00'
        fields += [{'field': f'rate[{r[0]}].name', 'raw': r[1], 'value': r[1], 'sheet': 'Pay Rates', 'cell': f'B{n}'},
                   {'field': f'rate[{r[0]}].hourly_rate', 'raw': f'{r[3]:,.2f}', 'value': str(r[3]), 'sheet': 'Pay Rates', 'cell': f'D{n}'},
                   {'field': f'rate[{r[0]}].effective', 'raw': r[4], 'value': r[4], 'sheet': 'Pay Rates', 'cell': f'E{n}'}]
    finish_export(wb, ws, 5, [('Report', 'Hourly rates'), ('Company', v['company']), ('Employees', 'Field employees'), ('Source', v['note'])])
    wb.save(path); recalc(path)
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': 'Pay Rates', 'doc_type': 'payroll_register'}], 'fields': fields}

def m_gl_declarations(case, doc):
    """The general liability declarations print the premium schedule from the same calculation as the policy extract."""
    v = dict(doc['content']); pol = case.spec['policy']; ev = case.evaluation(); rows = []; total = D(0)
    for e in pol['estimates']:
        g = case.pack.one('gl_classes', pol['effective'], class_code=e['class_code']) or {}
        rate = D(str(ev.rate(e['state'], e['class_code']))); prem = m(D(e['amount']) * rate / D(1000)); total += prem
        rows.append([e['class_code'], g.get('description', ''), {'payroll': 'Payroll', 'total_cost': 'Total cost', 'gross_sales': 'Gross sales'}.get(e.get('basis', g.get('premium_basis', 'payroll')), 'Payroll'),
                     f"{int(D(str(e['amount']))):,}", f'{rate}', f'{prem:,.2f}'])
    v['rows'] = rows; v['advance_premium'] = f'{total:,.2f}'; return v
MODELS['gl_declarations'] = m_gl_declarations

def render_project_list_xlsx(path, v, doc_id):
    """A project list: each project, its kind, site, dates and subcontractors, every cell recorded."""
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Projects'
    ws.append([v['company']]); ws.append([v['title']]); ws.append([])
    cols = ['Project', 'Name', 'Kind of work', 'Site address', 'City, state, ZIP', 'Start', 'Finish', 'Subcontractors']; ws.append(cols)
    names = {1: 'project', 2: 'name', 3: 'kind', 4: 'street', 5: 'city', 6: 'start', 7: 'finish', 8: 'subcontractors'}; fields = []
    for r in v['rows']:
        ws.append(r); n = ws.max_row
        for col, nm in names.items(): fields.append({'field': f'row[{r[0]}].{nm}', 'raw': str(r[col - 1]), 'value': str(r[col - 1]), 'sheet': 'Projects', 'cell': f'{openpyxl.utils.get_column_letter(col)}{n}'})
    finish_export(wb, ws, 4, [('Report', 'Projects'), ('Company', v['company']), ('Period', v['title']), ('Status', 'Active and completed')])
    wb.save(path); recalc(path)
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': 'Projects', 'doc_type': 'jobsite_records'}], 'fields': fields}
MODELS['project_list_xlsx'] = lambda case, doc: dict(doc['content'])

# ---------------------------------------------------------------- signs of handling
STAMP, NOTE = (440, 6, 572, 30), (40, 762, 210, 784)   # stamp at the top right, margin note at the bottom left, as boxes from the top left

def handling_plan(case, key, treatment, n_pages):
    """Which signs of handling a document carries. The choice is fixed by the case and the document, so rebuilds agree."""
    import hashlib
    h = int(hashlib.md5(f"{case.spec['case']}:{key}".encode()).hexdigest(), 16)
    paper = treatment in ('scanned', 'faxed')
    return {'stamp': paper and h % 2 == 0, 'note': paper and (h // 7) % 4 == 0, 'fax_header': treatment == 'faxed',
            'upside_down': (1 + (h // 13) % (n_pages - 1)) if treatment == 'scanned' and n_pages >= 4 else None,
            'blank_back': treatment == 'scanned' and n_pages == 1 and (h // 17) % 3 == 0}

def mark_handling(path, case, plan, labs):
    """Overlays the stamp, the margin note and the fax header on a printed PDF, clear of every recorded value."""
    from pypdf import PdfReader, PdfWriter
    import io
    if not (plan['stamp'] or plan['note'] or plan['fax_header']): return
    a = case.spec['audit']; got = dt.date.fromisoformat(a['records_received_date'])
    reader = PdfReader(path); writer = PdfWriter(); n_pages = len(reader.pages)
    boxes = {}
    for l in labs:
        for f in l['fields']:
            if f.get('box'): boxes.setdefault(f.get('page', 1), []).append(f['box'])
    clear = lambda pg, r: not any(b[0] < r[2] and b[2] > r[0] and b[1] < r[3] and b[3] > r[1] for b in boxes.get(pg, []))
    for n, page in enumerate(reader.pages, 1):
        w, h_ = float(page.mediabox.width), float(page.mediabox.height); buf = io.BytesIO(); c = rl.Canvas(buf, pagesize=(w, h_)); used = False
        if plan['stamp'] and n == 1 and clear(1, STAMP):
            c.saveState(); c.translate(506, h_ - 18); c.rotate(4); c.setStrokeColorRGB(0.75, 0.1, 0.1); c.setFillColorRGB(0.75, 0.1, 0.1); c.setLineWidth(1.3)
            c.roundRect(-64, -11, 128, 22, 3, fill=0, stroke=1); c.setFont('SansB', 7.5); c.drawCentredString(0, 3, 'RECEIVED')
            c.setFont('SansB', 8); c.drawCentredString(0, -7, f'{got:%b %d %Y}'.upper()); c.restoreState(); used = True
        if plan['note'] and n == 1 and clear(1, NOTE):
            c.saveState(); c.setFillColorRGB(0.1, 0.15, 0.5); c.setFont('Hand', 13); c.drawString(44, h_ - 778, f"rec'd {got.month}/{got.day}"); c.restoreState(); used = True
        if plan['fax_header']:
            c.saveState(); c.setFont('Mono', 6.5)
            c.drawString(36, h_ - 9, f"{got:%m/%d/%Y} 10:{40 + n:02d}   FROM: {case.spec['entities'][0].get('phone', '')}   TO: PREMIUM AUDIT   P.{n:03d}/{n_pages:03d}"); c.restoreState(); used = True
        c.save()
        if used: page.merge_page(PdfReader(io.BytesIO(buf.getvalue())).pages[0])
        writer.add_page(page)
    with open(path, 'wb') as fh: writer.write(fh)

def m_ifta(case, doc):
    """Fuel tax returns total the dispatch summary's miles by state and quarter. A planted change may alter one state in one quarter."""
    v = dict(doc['content']); disp = next(x for x in case.spec['documents'] if x['key'] == v['dispatch'])
    dv = MODELS['dispatch_summary'](case, disp); states = dv['states']; mpg = float(v['mpg'])
    returns = []
    for q in v['quarters']:
        tot = {st: sum(int(r[3 + i].replace(',', '')) for r in dv['rows'] if r[2] == q) for i, st in enumerate(states)}
        if v.get('change') and v['change']['quarter'] == q: tot[v['change']['state']] += v['change']['add']
        returns.append((q, [(st, tot[st], tot[st] / mpg) for st in states]))
    v['returns'] = returns; return v
MODELS['ifta_return'] = m_ifta

def m_settlement(case, doc):
    """A contract driver's weekly settlement: loads, miles, gross at the mileage rate, and deductions, netting to a payment in the ledger."""
    import math
    v = dict(doc['content']); x = next(p for p in case.spec['payees_1099'] if p['payee_id'] == v['payee'])
    pay = next(p for p in x['payments'] if p['date'] == v['pay_date']); rate = D(x['pay_per_mile'])
    miles = math.ceil((D(str(pay['amount'])) + D('400')) / rate); legs = v['legs']; share = [l[2] for l in legs]
    leg_miles = [int(miles * s_ / sum(share)) for s_ in share]; leg_miles[-1] += miles - sum(leg_miles)
    gross = m(D(miles) * rate); escrow = D('50.00'); fuel = gross - escrow - D(str(pay['amount']))
    rows = [[l[0], l[1], f'{lm:,}', l[3], f"{m(D(lm) * rate):,.2f}"] for l, lm in zip(legs, leg_miles)]
    rows += [['**Gross settlement', '', f'{miles:,}', '', f'{gross:,.2f}'], ['**Less escrow', '', '', '', f'-{escrow:,.2f}'], ['**Less fuel advance', '', '', '', f'-{fuel:,.2f}'],
             ['**Net settlement', '', '', '', f"{D(str(pay['amount'])):,.2f}"]]
    v['rows'] = rows; return v
MODELS['settlement_statement'] = m_settlement
RENDERERS['settlement_statement'] = lambda c, rec, v, case, doc: F.table_doc(c, rec, 'settlement_statement', v['header'], ['Load', 'Origin to destination', '>Miles', 'Trailer', '>Pay'],
    v['rows'], [70, 230, 60, 90, 80], field_prefix=lambda ri, ci: (f"load[{v['rows'][ri][0]}].{['load', 'route', 'miles', 'trailer', 'pay'][ci]}" if not str(v['rows'][ri][0]).startswith('**')
    else ('net_settlement' if v['rows'][ri][0] == '**Net settlement' and ci == 4 else None)), font=8.5, row_h=15, footer=v.get('footer'))

def render_table_xlsx(path, v, doc_id):
    """A system export of any table: report lines, column headings, rows whose cells are recorded by row key and column name,
    money columns, a grand total of formulas where asked, and a report parameters tab."""
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = v['sheet']
    for line in v['header']: ws.append([line])
    ws.append([]); ws.append(v['cols']); head = ws.max_row; fields = []
    for r in v['rows']:
        ws.append(r); n = ws.max_row
        for ci, name in enumerate(v['row_fields']):
            if ci in v.get('money_cols', []): ws.cell(n, ci + 1).number_format = '#,##0.00'
            elif isinstance(r[ci], float): ws.cell(n, ci + 1).number_format = '0.0'   # a decimal shows its decimal place, so the label matches the display
            if not name: continue
            raw = f'{r[ci]:,.2f}' if ci in v.get('money_cols', []) else (f'{r[ci]:.1f}' if isinstance(r[ci], float) else str(r[ci]))
            fields.append({'field': f'row[{r[0]}].{name}', 'raw': raw, 'value': str(r[ci]), 'sheet': v['sheet'], 'cell': f'{openpyxl.utils.get_column_letter(ci + 1)}{n}'})
    finish_export(wb, ws, head, v['params'], total_rows=list(range(head + 1, ws.max_row + 1)) if v.get('total_cols') else None,
                  total_cols=[c + 1 for c in v.get('total_cols', [])], label_row='Total')
    wb.save(path); recalc(path)
    return {'document_id': doc_id, 'file': os.path.basename(path), 'pages': [{'sheet': v['sheet'], 'doc_type': v.get('doc_type', 'other')}], 'fields': fields}
MODELS['table_xlsx'] = lambda case, doc: dict(doc['content'])

def m_lni_quarterly(case, doc):
    """Washington state fund quarterly reports: worker hours in the risk class, by quarter, totalled from the crew hours by state."""
    v = dict(doc['content']); src = next(x for x in case.spec['documents'] if x['key'] == v['hours_doc'])
    hv = MODELS['hours_by_location'](case, src); col = 3 + hv['locations'].index(v['location'])
    rows = []
    for q in v['quarters']:
        hrs = [D(r[col].replace(',', '')) for r in hv['rows'] if r[2] == q]
        rows.append([q, v['risk_class'], v['risk_description'], f"{sum(hrs, D(0)):,.2f}", str(sum(1 for h in hrs if h > 0))])
    v['rows'] = rows; return v
MODELS['lni_quarterly'] = m_lni_quarterly
RENDERERS['lni_quarterly'] = lambda c, rec, v, case, doc: RENDERERS['table_document'](c, rec, dict(v, doc_type=v.get('doc_type', 'state_ui_wage_report')), case, doc)

