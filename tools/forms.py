"""Page renderers. Each draws one or more pages on a reportlab canvas and records labelled fields."""
from reportlab.lib.pagesizes import letter
from common import fmt, m, D
W, H = letter
import re

# ---------------------------------------------------------------- house styles
# Each issuer prints in its own style: typefaces, accent colour, logo mark and column heading band. The style is chosen
# from the issuer's name, so one issuer looks the same in every case. Government and carrier forms keep their standard look.
HOUSE_STYLES = [
    dict(regular='Carlito', bold='CarlitoB', table='Carlito', tableb='CarlitoB', body='Carlito', accent=(0.13, 0.33, 0.58), band=(0.86, 0.91, 0.97), logo='circle'),
    dict(regular='FreeSans', bold='FreeSansB', table='FreeSans', tableb='FreeSansB', body='FreeSerif', accent=(0.55, 0.12, 0.12), band=(0.93, 0.90, 0.88), logo='square'),
    dict(regular='Caladea', bold='CaladeaB', table='Carlito', tableb='CarlitoB', body='Caladea', accent=(0.10, 0.40, 0.30), band=(0.88, 0.94, 0.90), logo='diamond'),
    dict(regular='Sans', bold='SansB', table='Cond', tableb='CondB', body='Serif', accent=(0.20, 0.20, 0.20), band=(0.85, 0.85, 0.85), logo=None),
    dict(regular='FreeSans', bold='FreeSansB', table='FreeSans', tableb='FreeSansB', body='FreeSans', accent=(0.05, 0.25, 0.45), band=(0.80, 0.87, 0.93), logo='bar'),
    dict(regular='FreeSerif', bold='FreeSerifB', table='FreeSans', tableb='FreeSansB', body='FreeSerif', accent=(0.35, 0.25, 0.10), band=(0.94, 0.92, 0.85), logo='circle'),
]
STYLE = HOUSE_STYLES[3]; PAGE_TOTAL = None

def style_for(issuer):
    import hashlib
    return HOUSE_STYLES[int(hashlib.md5((issuer or '').encode()).hexdigest(), 16) % len(HOUSE_STYLES)] if issuer else HOUSE_STYLES[3]

def logo(c, x, y, name, size=22):
    """A simple logo mark from the issuer's initials, drawn at x, y (bottom left)."""
    s = STYLE
    if not s.get('logo') or not name: return 0
    initials = ''.join(w[0] for w in re.findall(r"[A-Za-z][A-Za-z']+", name) if w.lower() not in ('inc', 'llc', 'co', 'corp', 'the', 'of', 'and', 'lp', 'llp'))[:2].upper()
    c.saveState(); c.setFillColorRGB(*s['accent']); c.setStrokeColorRGB(*s['accent'])
    if s['logo'] == 'circle': c.circle(x + size / 2, y + size / 2, size / 2, fill=1, stroke=0)
    elif s['logo'] == 'square': c.roundRect(x, y, size, size, 3, fill=1, stroke=0)
    elif s['logo'] == 'diamond':
        p = c.beginPath(); p.moveTo(x + size / 2, y); p.lineTo(x + size, y + size / 2); p.lineTo(x + size / 2, y + size); p.lineTo(x, y + size / 2); p.close(); c.drawPath(p, fill=1, stroke=0)
    elif s['logo'] == 'bar': c.rect(x, y, size * 0.35, size, fill=1, stroke=0); c.rect(x + size * 0.45, y + size * 0.3, size * 0.55, size * 0.7, fill=1, stroke=0)
    if s['logo'] != 'bar':
        c.setFillColorRGB(1, 1, 1); c.setFont(s['bold'], size * 0.42); c.drawCentredString(x + size / 2, y + size * 0.33, initials)
    c.restoreState(); return size + 8

def page_footer(c, PW, n, text=None, initials=False):
    """Page x of y at the foot of a page, with the document's own footer text and, on agreements, initial lines."""
    c.saveState(); c.setFont(STYLE['regular'], 7); c.setFillGray(0.25)
    if text: c.drawString(36, 26, text)
    if PAGE_TOTAL: c.drawRightString(PW - 36, 26, f'Page {n} of {PAGE_TOTAL}')
    if initials and (PAGE_TOTAL or 1) > n: c.drawString(PW / 2 - 60, 26, 'Initials: ______  ______')
    c.restoreState()

def _box(c, x, y, w, h, lw=0.6):
    c.setLineWidth(lw); c.rect(x, y, w, h)

def f941(c, rec, d):
    """d: year, quarter (1-4), ein, name, trade, address, city, n_emp, l2, l3, l5a, l5c, deposits, signer, title, date."""
    rec.new_page('irs_941')
    c.setFont('SansB', 15); c.drawString(36, 750, 'Form 941 for %s:' % d['year'])
    c.setFont('SansB', 11); c.drawString(205, 752, "Employer's QUARTERLY Federal Tax Return")
    c.setFont('Sans', 7); c.drawString(205, 742, 'Department of the Treasury - Internal Revenue Service'); c.drawRightString(576, 752, 'OMB No. 1545-0029')
    c.setFont('Sans', 7.5)
    _box(c, 36, 640, 340, 92)
    c.drawString(40, 722, 'Employer identification number (EIN)'); rec.text(c, 200, 720, d['ein'], 'employer_ein', 'Mono', 11)
    c.setFont('Sans', 7.5); c.drawString(40, 704, 'Name (not your trade name)'); rec.text(c, 160, 702, d['name'], 'employer_name', 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(40, 686, 'Trade name (if any)'); rec.text(c, 160, 684, d.get('trade', ''), 'trade_name' if d.get('trade') else None, 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(40, 668, 'Address'); rec.text(c, 160, 666, d['address'], 'employer_address', 'Sans', 9.5); rec.text(c, 160, 652, d['city'], 'employer_city', 'Sans', 9.5); c.setFont('Sans', 9.5)
    _box(c, 390, 640, 186, 92); c.setFont('SansB', 8); c.drawString(396, 722, 'Report for this Quarter of %s' % d['year'])
    c.setFont('Sans', 7.5)
    for i, t in enumerate(['1: January, February, March', '2: April, May, June', '3: July, August, September', '4: October, November, December']):
        y = 706 - i * 15; _box(c, 398, y - 2, 8, 8)
        if i + 1 == d['quarter']: c.setFont('SansB', 9); c.drawString(399, y - 1, 'X'); c.setFont('Sans', 7.5)
        c.drawString(412, y, t)
    qy = 706 - 15 * (d['quarter'] - 1)   # baseline of the ticked quarter's line
    rec.fields.append({'field': 'quarter', 'raw': str(d['quarter']), 'value': f"{d['year']}-Q{d['quarter']}", 'page': rec.page, 'box': [396, 792 - qy - 9, 560, 792 - qy + 3]})
    c.setFont('SansB', 9); c.setFillGray(0.85); c.rect(36, 612, 540, 14, fill=1, stroke=0); c.setFillGray(0)
    c.drawString(40, 616, 'Part 1:  Answer these questions for this quarter.')
    l5b = D(d.get('l5b', 0)); l5a2, l5b2, l5c2 = m(D(d['l5a']) * D('0.124')), m(l5b * D('0.124')), m(D(d['l5c']) * D('0.029'))
    l5e = l5a2 + l5b2 + l5c2; l6 = m(D(d['l3']) + l5e); l7 = D(d.get('l7', '0.00')); l10 = l6 + l7
    lines = [('1', 'Number of employees who received wages, tips, or other compensation for the pay period including: Mar. 12 (Quarter 1), June 12 (Quarter 2), Sept. 12 (Quarter 3), or Dec. 12 (Quarter 4)', str(d['n_emp']), 'line_1'),
             ('2', 'Wages, tips, and other compensation', fmt(d['l2']), 'line_2_wages'),
             ('3', 'Federal income tax withheld from wages, tips, and other compensation', fmt(d['l3']), 'line_3_fed_wh'),
             ('4', 'If no wages, tips, and other compensation are subject to social security or Medicare tax', '', None)]
    y = 596
    for n, t, v, f in lines:
        c.setFont('SansB', 8); c.drawString(40, y, n); c.setFont('Sans', 7.3); cut = t.rfind(' ', 0, 100) if len(t) > 100 else len(t)
        c.drawString(56, y, t[:cut])
        if len(t) > 100: c.drawString(56, y - 9, t[cut + 1:])
        if v: _box(c, 470, y - 3, 106, 13); rec.rtext(c, 572, y, v, f, 'Mono', 9, value=(D(v.replace(',', '')) if f != 'line_1' else int(v)))
        y -= 22 if len(t) > 100 else 16
    c.setFont('Sans', 7); c.drawString(250, y, 'Column 1'); c.drawString(430, y, 'Column 2'); y -= 14
    for n, t, c1, c2, f in [('5a', 'Taxable social security wages', d['l5a'], l5a2, 'line_5a_ss_wages'), ('5b', 'Taxable social security tips', l5b, l5b2, 'line_5b_ss_tips'),
                            ('5c', 'Taxable Medicare wages & tips', d['l5c'], l5c2, 'line_5c_medicare_wages'), ('5d', 'Taxable wages & tips subject to Additional Medicare Tax withholding', 0, 0, None)]:
        c.setFont('SansB', 8); c.drawString(40, y, n); c.setFont('Sans', 7.3); c.drawString(60, y, t[:44])
        _box(c, 230, y - 3, 100, 13); rec.rtext(c, 326, y, fmt(c1), f, 'Mono', 9, value=D(c1))
        c.setFont('Sans', 7); c.drawString(334, y, '× 0.124 =' if n in ('5a', '5b') else '× 0.029 =' if n == '5c' else '× 0.009 =')
        _box(c, 390, y - 3, 100, 13); c.setFont('Mono', 9); c.drawRightString(486, y, fmt(c2)); y -= 16
    for n, t, v, f in [('5e', 'Total social security and Medicare taxes. Add Column 2 from lines 5a, 5b, 5c, and 5d', l5e, 'line_5e'),
                       ('6', 'Total taxes before adjustments. Add lines 3, 5e, and 5f', l6, 'line_6'),
                       ('7', 'Current quarter\'s adjustment for fractions of cents', l7, None),
                       ('10', 'Total taxes after adjustments. Combine lines 6 through 9', l10, 'line_10'),
                       ('12', 'Total taxes after adjustments and nonrefundable credits', l10, None),
                       ('13', 'Total deposits for this quarter, including overpayment applied from a prior quarter', D(d['deposits']), 'line_13_deposits')]:
        c.setFont('SansB', 8); c.drawString(40, y, n); c.setFont('Sans', 7.3); c.drawString(60, y, t)
        _box(c, 470, y - 3, 106, 13); rec.rtext(c, 572, y, fmt(v), f, 'Mono', 9, value=D(v)); y -= 16
    bal = l10 - D(d['deposits'])
    c.setFont('SansB', 8); c.drawString(40, y, '14'); c.setFont('Sans', 7.3); c.drawString(60, y, 'Balance due. If line 12 is more than line 13, enter the difference')
    _box(c, 470, y - 3, 106, 13); c.setFont('Mono', 9); c.drawRightString(572, y, fmt(max(bal, D(0)))); y -= 26
    footer = lambda n: (c.setFont('Sans', 7), c.drawString(36, 30, 'For Privacy Act and Paperwork Reduction Act Notice, see the separate instructions.') if n == 1 else None,
                        c.drawString(330, 30, 'Cat. No. 17001Z') if n == 1 else None, c.drawCentredString(306, 30, f'Page {n}') if n > 1 else None,
                        c.drawRightString(576, 30, 'Form 941 (Rev. 3-%s)' % d['year']))
    footer(1); c.showPage()
    # page 2: the deposit schedule and the business questions
    rec.new_page('irs_941')
    def band(y_, text):
        c.setFont('SansB', 9); c.setFillGray(0.85); c.rect(36, y_ - 3, 540, 14, fill=1, stroke=0); c.setFillGray(0); c.drawString(40, y_, text)
    c.setFont('Sans', 7.5); c.drawString(36, 752, 'Name (not your trade name)'); c.setFont('Sans', 9); c.drawString(150, 752, d['name'])
    c.setFont('Sans', 7.5); c.drawString(400, 752, 'Employer identification number (EIN)'); c.setFont('Mono', 9); c.drawString(400, 740, d['ein'])
    band(716, 'Part 2:  Tell us about your deposit schedule and tax liability for this quarter.')
    c.setFont('Sans', 7.3); c.drawString(40, 696, 'Check one:'); _box(c, 92, 694, 8, 8); c.drawString(106, 696, 'Line 12 on this return is less than $2,500, or line 12 on the return for the prior quarter was less than $2,500.')
    _box(c, 92, 680, 8, 8); c.setFont('SansB', 9); c.drawString(93, 681, 'X'); c.setFont('Sans', 7.3)
    c.drawString(106, 682, 'You were a monthly schedule depositor for the entire quarter. Enter your tax liability for each month and total liability for the quarter.')
    m1 = m(l10 / 3); m2 = m(l10 / 3); m3 = l10 - m1 - m2; y2 = 660
    for label, v in (('Month 1', m1), ('Month 2', m2), ('Month 3', m3)):
        c.setFont('Sans', 7.5); c.drawString(130, y2, label); _box(c, 230, y2 - 3, 110, 13); rec.rtext(c, 336, y2, fmt(v), f'liability_{label.lower().replace(" ", "_")}', 'Mono', 9, value=D(v)); y2 -= 16
    c.setFont('SansB', 7.5); c.drawString(110, y2, 'Total liability for quarter'); _box(c, 230, y2 - 3, 110, 13); rec.rtext(c, 336, y2, fmt(l10), 'liability_total', 'Mono', 9, value=D(l10))
    c.setFont('Sans', 7); c.drawString(350, y2, 'Total must equal line 12.')
    _box(c, 92, y2 - 22, 8, 8); c.setFont('Sans', 7.3); c.drawString(106, y2 - 20, 'You were a semiweekly schedule depositor for any part of this quarter. Complete Schedule B (Form 941).')
    band(y2 - 50, 'Part 3:  Tell us about your business. If a question does NOT apply to your business, leave it blank.')
    c.setFont('Sans', 7.3); c.drawString(40, y2 - 70, '15  If your business has closed or you stopped paying wages . . . . . . check here, and enter the final date you paid wages'); _box(c, 470, y2 - 72, 8, 8)
    c.drawString(40, y2 - 86, '16  If you are a seasonal employer and you do not have to file a return for every quarter of the year . . . check here'); _box(c, 470, y2 - 88, 8, 8)
    footer(2); c.showPage()
    # page 3: the designee and the signature
    rec.new_page('irs_941')
    c.setFont('Sans', 7.5); c.drawString(36, 752, 'Name (not your trade name)'); c.setFont('Sans', 9); c.drawString(150, 752, d['name'])
    c.setFont('Sans', 7.5); c.drawString(400, 752, 'Employer identification number (EIN)'); c.setFont('Mono', 9); c.drawString(400, 740, d['ein'])
    band(716, 'Part 4:  May we speak with your third-party designee?')
    c.setFont('Sans', 7.3); c.drawString(40, 696, 'Do you want to allow an employee, a paid tax preparer, or another person to discuss this return with the IRS?')
    _box(c, 92, 680, 8, 8); c.drawString(106, 682, 'Yes. Designee\'s name and phone number'); _box(c, 92, 666, 8, 8); c.setFont('SansB', 9); c.drawString(93, 667, 'X'); c.setFont('Sans', 7.3); c.drawString(106, 668, 'No.')
    y = 640; band(y, 'Part 5:  Sign here. You MUST complete all three pages of Form 941 and SIGN it.'); y -= 22
    c.setFont('Sans', 7.3); c.drawString(40, y, 'Under penalties of perjury, I declare that I have examined this return, including accompanying schedules and statements,'); y -= 9
    c.drawString(40, y, 'and to the best of my knowledge and belief, it is true, correct, and complete.'); y -= 24
    c.drawString(40, y, 'Sign your name here'); c.setFont('Hand2', 12); c.drawString(130, y, d['signer']); c.setFont('Sans', 7.3)
    c.drawString(330, y, 'Print your name here'); rec.text(c, 420, y, d['signer'], 'signer_name', 'Sans', 9); y -= 16
    c.setFont('Sans', 7.3); c.drawString(330, y, 'Print your title here'); rec.text(c, 420, y, d['title'], 'signer_title', 'Sans', 9); y -= 16
    c.setFont('Sans', 7.3); c.drawString(40, y, 'Date'); c.setFont('Sans', 9); c.drawString(70, y, d['date'])
    footer(3); c.showPage()

def ga_dol4n(c, rec, d):
    """Georgia layout of the state wage report."""
    state_ui(c, rec, dict(d, agency='GEORGIA DEPARTMENT OF LABOR', title="EMPLOYER'S QUARTERLY TAX AND WAGE REPORT", form_id='DOL-4N (R-%s)' % (d['year'] - 2)))

def state_ui(c, rec, d):
    """State unemployment wage report. d: agency, title, form_id, acct, name, address, city, quarter_end, year, quarter,
    emps [(ssn, last, first, gross, excess)], rate, signer, date, header_period (optional printed period label)."""
    rec.new_page('state_ui_wage_report')
    c.setFont('SansB', 11); c.drawCentredString(W / 2, 752, d['agency']); c.setFont('Sans', 9.5)
    c.drawCentredString(W / 2, 738, d['title']); c.setFont('Sans', 7); c.drawString(36, 752, d.get('form_id', ''))
    _box(c, 36, 668, 540, 58); c.setFont('Sans', 7.5)
    c.drawString(42, 714, 'Employer Account Number'); rec.text(c, 42, 700, d['acct'], 'ui_account', 'Mono', 10)
    c.drawString(200, 714, 'Quarter Ending'); rec.text(c, 200, 700, d.get('header_period', d['quarter_end']), 'quarter_end', 'Mono', 10, value=f"{d['year']}-Q{d['quarter']}")
    c.drawString(320, 714, 'Employer Name and Address'); rec.text(c, 320, 700, d['name'], 'employer_name', 'Sans', 9); c.setFont('Sans', 9); c.drawString(320, 688, d['address']); c.drawString(320, 676, d['city'])
    y = 650; c.setFont('SansB', 7.5)
    for x, t in [(40, 'Social Security Number'), (150, 'Last Name'), (260, 'First Name'), (370, 'Total Gross Wages Paid'), (480, 'Excess Wages')]: c.drawString(x, y, t)
    c.line(36, y - 4, 576, y - 4); y -= 16; tg = tx = D(0)
    for i, (s, ln, fn, g, ex) in enumerate(d['emps']):
        rec.text(c, 40, y, s, f'employee_ssn[{i}]', 'Mono', 8.5); rec.text(c, 150, y, ln.upper(), f'employee_last[{i}]', 'Sans', 8.5); rec.text(c, 260, y, fn.upper(), f'employee_first[{i}]', 'Sans', 8.5); c.setFont('Sans', 8.5)
        rec.rtext(c, 456, y, fmt(g), f'employee_wages[{i}]', 'Mono', 8.5, value=D(g)); c.drawRightString(566, y, fmt(ex)); tg += D(g); tx += D(ex); y -= 13
    c.line(36, y + 6, 576, y + 6); y -= 8; tax = tg - tx
    for t, v, f in [('Total Gross Wages Paid This Quarter', tg, 'total_gross_wages'), ('Less Excess Wages', tx, None), ('Taxable Wages', tax, 'taxable_wages'),
                    ('Tax Due  (rate %s%%)' % d['rate'], m(tax * D(str(d['rate'])) / 100), None)]:
        c.setFont('SansB', 8.5); c.drawString(250, y, t); rec.rtext(c, 566, y, fmt(v), f, 'Mono', 9, value=D(v)); y -= 14
    c.setFont('Sans', 7.5); y -= 14; c.drawString(36, y, 'I certify that the information on this report is true and correct.'); y -= 22
    c.drawString(36, y, 'Signature'); c.setFont('Hand2', 11); c.drawString(80, y, d['signer']); c.setFont('Sans', 7.5); c.drawString(300, y, 'Date ' + d['date'])
    c.showPage()

def w3(c, rec, d):
    rec.new_page('irs_w3')
    c.setFont('SansB', 13); c.drawString(36, 752, 'W-3'); c.setFont('Sans', 10); c.drawString(80, 752, 'Transmittal of Wage and Tax Statements  %s' % d['year'])
    c.setFont('Sans', 7); c.drawString(36, 740, 'Department of the Treasury  Internal Revenue Service'); c.drawRightString(576, 752, 'OMB No. 1545-0008')
    cells = [('a  Control number', '', None), ('b  Kind of Payer: 941   Kind of Employer: None apply', 'X 941', None), ('c  Total number of Forms W-2', str(d['n']), 'number_of_w2'),
             ('e  Employer identification number (EIN)', d['ein'], 'employer_ein'), ('f  Employer\'s name', d['name'], 'employer_name'), ('g  Employer\'s address and ZIP code', d['address'] + ', ' + d['city'], None),
             ('1  Wages, tips, other compensation', fmt(d['b1']), 'box1_wages'), ('2  Federal income tax withheld', fmt(d['b2']), 'box2_fed_wh'),
             ('3  Social security wages', fmt(d['b3']), 'box3_ss_wages'), ('4  Social security tax withheld', fmt(m(D(d['b3']) * D('0.062'))), None),
             ('5  Medicare wages and tips', fmt(d['b5']), 'box5_medicare_wages'), ('6  Medicare tax withheld', fmt(m(D(d['b5']) * D('0.0145'))), None),
             ('12a  Deferred compensation', fmt(d['b12']), 'box12_deferred'), ('15  State   Employer\'s state ID number', 'GA  ' + d['state_id'], None),
             ('16  State wages, tips, etc.', fmt(d['b16']), 'box16_state_wages'), ('17  State income tax', fmt(d['b17']), None)]
    y = 712
    for i, (t, v, f) in enumerate(cells):
        x = 36 if i % 2 == 0 else 306; 
        _box(c, x, y - 18, 270, 30); c.setFont('Sans', 6.8); c.drawString(x + 4, y + 4, t)
        num = f and f.startswith('box')
        rec.text(c, x + 8, y - 12, v, f, 'Mono', 9.5, value=(D(v.replace(',', '')) if num else (int(v) if f == 'number_of_w2' else v)))
        if i % 2 == 1: y -= 34
    y -= 30; c.setFont('Sans', 7.3); c.drawString(36, y, 'Under penalties of perjury, I declare that I have examined this return and accompanying documents and, to the best of my knowledge and belief,')
    c.drawString(36, y - 9, 'they are true, correct, and complete.'); c.drawString(36, y - 34, 'Signature'); c.setFont('Hand2', 11); c.drawString(80, y - 34, d['signer'])
    c.setFont('Sans', 7.3); c.drawString(300, y - 34, 'Title  ' + d['title'] + '     Date  ' + d['date']); c.showPage()

def f1099(c, rec, d, kind='NEC', slot=0, new_page=True, end_page=True):
    dy = -250 * slot   # three forms to a page, as printed sheets carry them
    if new_page: rec.new_page('irs_1099_nec' if kind == 'NEC' else 'irs_1099_misc')
    c.setFont('SansB', 12); c.drawString(380, 752 + dy, 'Form 1099-%s' % kind); c.setFont('Sans', 8); c.drawString(380, 740 + dy, 'Calendar year %s' % d['year'])
    c.drawString(380, 728 + dy, 'Nonemployee Compensation' if kind == 'NEC' else 'Miscellaneous Information'); c.drawString(380, 716 + dy, 'Copy B  For Recipient')
    _box(c, 36, 680 + dy, 330, 72); c.setFont('Sans', 6.3); c.drawString(40, 745 + dy, "PAYER'S name, street address, city or town, state or province, country, ZIP"); c.drawString(40, 738 + dy, 'or foreign postal code, and telephone no.')
    c.setFont('Sans', 9); c.drawString(44, 728 + dy, d['payer']); c.drawString(44, 716 + dy, d['payer_addr']); c.drawString(44, 704 + dy, d['payer_city']); c.drawString(44, 692 + dy, d['payer_phone'])
    _box(c, 36, 650 + dy, 165, 28); _box(c, 201, 650 + dy, 165, 28); c.setFont('Sans', 6.8); c.drawString(40, 670 + dy, "PAYER'S TIN"); c.drawString(205, 670 + dy, "RECIPIENT'S TIN")
    rec.text(c, 44, 656 + dy, d['payer_tin'], 'payer_tin', 'Mono', 9.5); rec.text(c, 209, 656 + dy, d['recip_tin'], 'recipient_tin', 'Mono', 9.5)
    _box(c, 36, 594 + dy, 330, 54); c.setFont('Sans', 6.8); c.drawString(40, 640 + dy, "RECIPIENT'S name"); rec.text(c, 44, 626 + dy, d['recip'], 'recipient_name', 'Sans', 9.5)
    rec.text(c, 44, 612 + dy, d['recip_addr'], 'recipient_address', 'Sans', 9); rec.text(c, 44, 600 + dy, d['recip_city'], 'recipient_city', 'Sans', 9); c.setFont('Sans', 9)
    _box(c, 366, 620 + dy, 210, 60); c.setFont('Sans', 6.8)
    c.drawString(370, 670 + dy, '1 Nonemployee compensation' if kind == 'NEC' else '1 Rents')
    rec.text(c, 380, 640 + dy, fmt(d['amount'], dollar=True), 'box1_amount', 'Mono', 12, value=D(d['amount']))
    _box(c, 366, 594 + dy, 210, 26); c.drawString(370, 612 + dy, '4 Federal income tax withheld'); c.setFont('Mono', 9); c.drawString(380, 600 + dy, '$')
    c.setFont('Sans', 6.5); c.drawString(36, 580 + dy, 'This is important tax information and is being furnished to the IRS. If you are required to file a return, a negligence penalty or other sanction may be imposed on you')
    c.drawString(36, 572 + dy, 'if this income is taxable and the IRS determines that it has not been reported.')
    if not end_page: c.setDash(4, 3); c.setLineWidth(0.4); c.line(30, 560 + dy, 582, 560 + dy); c.setDash()
    if end_page: c.showPage()

def f1120s(c, rec, d):
    rec.new_page('tax_return_business')
    c.setFont('SansB', 14); c.drawString(36, 750, 'Form 1120-S'); c.setFont('SansB', 10.5); c.drawString(150, 752, 'U.S. Income Tax Return for an S Corporation')
    c.setFont('Sans', 7); c.drawString(150, 741, 'Do not file this form unless the corporation has filed or is attaching Form 2553 to elect to be an S corporation.'); c.drawRightString(576, 752, 'OMB No. 1545-0123'); c.setFont('SansB', 12); c.drawRightString(576, 738, d['year'])
    c.setFont('Sans', 7.3); c.drawString(36, 722, 'For calendar year %s or tax year beginning ________, %s, ending ________, 20___' % (d['year'], d['year']))
    _box(c, 36, 650, 400, 66); c.drawString(40, 706, 'Name'); rec.text(c, 80, 704, d['name'], 'entity_name', 'Sans', 10)
    c.drawString(40, 688, 'Number, street, and room or suite no.'); c.setFont('Sans', 9.5); c.drawString(190, 686, d['address']); c.setFont('Sans', 7.3); c.drawString(40, 670, 'City or town, state, ZIP'); c.setFont('Sans', 9.5); c.drawString(190, 668, d['city'])
    _box(c, 436, 650, 140, 66); c.setFont('Sans', 7); c.drawString(440, 706, 'D Employer identification number'); rec.text(c, 444, 690, d['ein'], 'entity_ein', 'Mono', 10)
    c.drawString(440, 676, 'E Date incorporated'); c.setFont('Sans', 9); c.drawString(444, 662, d['inc_date'])
    c.setFont('Sans', 7.3); c.drawString(36, 636, 'B Business activity code number'); c.setFont('Mono', 9); c.drawString(180, 636, d['naics'])
    y = 610; c.setFont('SansB', 8); c.drawString(36, y + 10, 'Income')
    rows = [('1a', 'Gross receipts or sales', d['l1a'], 'gross_receipts'), ('1b', 'Returns and allowances', d['l1b'], None), ('1c', 'Balance. Subtract line 1b from line 1a', D(d['l1a']) - D(d['l1b']), None),
            ('2', 'Cost of goods sold (attach Form 1125-A)', d['l2'], 'cost_of_goods'), ('3', 'Gross profit. Subtract line 2 from line 1c', D(d['l1a']) - D(d['l1b']) - D(d['l2']), None),
            ('6', 'Total income (loss). Add lines 3 through 5', D(d['l1a']) - D(d['l1b']) - D(d['l2']), None),
            ('7', 'Compensation of officers (see instructions, attach Form 1125-E)', d['l7'], 'officer_compensation'), ('8', 'Salaries and wages (less employment credits)', d['l8'], 'salaries_wages'),
            ('9', 'Repairs and maintenance', d['l9'], None), ('11', 'Rents', d['l11'], None), ('12', 'Taxes and licenses', d['l12'], None), ('17', 'Pension, profit-sharing, etc., plans', d['l17'], None),
            ('19', 'Other deductions (attach statement)', d['l19'], 'other_deductions')]
    tot = D(0)
    for n, t, v, f in rows:
        c.setFont('SansB', 8); c.drawString(40, y, n); c.setFont('Sans', 7.8); c.drawString(62, y, t); _box(c, 466, y - 3, 110, 13)
        rec.rtext(c, 572, y, fmt(v), f, 'Mono', 9, value=D(v)); y -= 17
        if n in ('7', '8', '9', '11', '12', '17', '19'): tot += D(v)
        if n == '6': c.setFont('SansB', 8); c.drawString(36, y + 2, 'Deductions'); y -= 8
    c.setFont('SansB', 8); c.drawString(40, y, '20'); c.setFont('Sans', 7.8); c.drawString(62, y, 'Total deductions. Add lines 7 through 19'); _box(c, 466, y - 3, 110, 13); c.setFont('Mono', 9); c.drawRightString(572, y, fmt(tot)); y -= 17
    inc = D(d['l1a']) - D(d['l1b']) - D(d['l2']) - tot
    c.setFont('SansB', 8); c.drawString(40, y, '21'); c.setFont('Sans', 7.8); c.drawString(62, y, 'Ordinary business income (loss). Subtract line 20 from line 6'); _box(c, 466, y - 3, 110, 13); c.setFont('Mono', 9); c.drawRightString(572, y, fmt(inc))
    c.setFont('Sans', 7); c.drawString(36, 30, 'For Paperwork Reduction Act Notice, see separate instructions.'); c.drawRightString(576, 30, 'Form 1120-S (%s)' % d['year']); c.showPage()

def certificate(c, rec, d):
    rec.new_page('certificate_of_insurance')
    c.setFont('SansB', 13); c.drawCentredString(W / 2, 752, 'CERTIFICATE OF LIABILITY INSURANCE'); c.setFont('Sans', 8.5); c.drawRightString(576, 752, 'DATE (MM/DD/YYYY)'); rec.rtext(c, 576, 740, d['issued'], 'issue_date', 'Mono', 9)
    c.setFont('Sans', 6.3); y = 728
    from reportlab.lib.utils import simpleSplit
    notice = ('THIS CERTIFICATE IS ISSUED AS A MATTER OF INFORMATION ONLY AND CONFERS NO RIGHTS UPON THE CERTIFICATE HOLDER. THIS CERTIFICATE DOES NOT AFFIRMATIVELY OR '
              'NEGATIVELY AMEND, EXTEND OR ALTER THE COVERAGE AFFORDED BY THE POLICIES BELOW. THIS CERTIFICATE OF INSURANCE DOES NOT CONSTITUTE A CONTRACT BETWEEN THE ISSUING '
              'INSURER(S), AUTHORIZED REPRESENTATIVE OR PRODUCER, AND THE CERTIFICATE HOLDER.')
    for t_ in simpleSplit(notice, c._fontname, c._fontsize, 540): c.drawString(36, y, t_); y -= 8   # wrapped within the page
    _box(c, 36, 610, 290, 86); c.setFont('Sans', 7); c.drawString(40, 688, 'PRODUCER'); c.setFont('Sans', 9)
    for i, t in enumerate(d['producer']): c.drawString(44, 674 - i * 11, t)
    _box(c, 326, 610, 250, 86); c.setFont('Sans', 7); c.drawString(330, 688, 'INSURER(S) AFFORDING COVERAGE'); c.drawString(530, 688, 'NAIC #')
    for i, (k, n, naic) in enumerate(d['insurers']): c.setFont('Sans', 8.5); c.drawString(330, 674 - i * 12, f'INSURER {k} :  {n}'); c.drawString(530, 674 - i * 12, naic)
    _box(c, 36, 540, 290, 70); c.setFont('Sans', 7); c.drawString(40, 602, 'INSURED'); rec.text(c, 44, 588, d['insured'], 'insured_name', 'SansB', 9.5)
    rec.text(c, 44, 576, d['insured_addr'], 'insured_address', 'Sans', 9); rec.text(c, 44, 564, d['insured_city'], 'insured_city', 'Sans', 9); c.setFont('Sans', 9)
    y = 520; c.setFont('SansB', 7)
    for x, t in [(40, 'INSR LTR'), (78, 'TYPE OF INSURANCE'), (238, 'POLICY NUMBER'), (338, 'POLICY EFF'), (398, 'POLICY EXP'), (460, 'LIMITS')]: c.drawString(x, y, t)
    c.line(36, y - 4, 576, y - 4); y -= 18
    for i, r in enumerate(d['lines']):
        from reportlab.lib.utils import simpleSplit
        type_lines = simpleSplit(r['type'], 'SansB', 8, 152)   # wraps within its column, as on a printed certificate
        c.setFont('Sans', 8); c.drawString(46, y, r['ltr']); c.setFont('SansB', 8)
        for k_, ln in enumerate(type_lines): c.drawString(78, y - 9 * k_, ln)
        c.setFont('Mono', 8.5)
        if r.get('policy'):
            pre = f'coverage[{i}]'
            rec.text(c, 238, y, r['policy'], pre + '.policy_number', 'Mono', 8.5); rec.text(c, 338, y, r['eff'], pre + '.effective_date', 'Mono', 8.5); rec.text(c, 398, y, r['exp'], pre + '.expiration_date', 'Mono', 8.5)
            rec.fields.append({'field': pre + '.coverage_type', 'raw': r['type'], 'value': r['ctype'], 'page': rec.page, 'box': [78, 792 - y - 8, 230, 792 - y + 2 + 9 * (len(type_lines) - 1)]})
        c.setFont('Sans', 7.5)
        for j, l in enumerate(r.get('limits', [])): c.drawString(460, y - j * 9, l)
        y -= max(30, 9 * len(r.get('limits', [])) + 6); c.setLineWidth(0.3); c.line(36, y + 12, 576, y + 12)
    _box(c, 36, y - 40, 540, 48); c.setFont('Sans', 6.8); c.drawString(40, y + 0, 'DESCRIPTION OF OPERATIONS / LOCATIONS / VEHICLES'); c.setFont('Sans', 8.5); c.drawString(44, y - 14, d['description'][:110]); c.drawString(44, y - 26, d['description'][110:220])
    y -= 60; _box(c, 36, y - 60, 270, 66); c.setFont('Sans', 7); c.drawString(40, y - 2, 'CERTIFICATE HOLDER'); c.setFont('Sans', 9)
    for i, t in enumerate(d['holder']): c.drawString(44, y - 18 - i * 11, t)
    _box(c, 306, y - 60, 270, 66); c.setFont('Sans', 6.3)
    from reportlab.lib.utils import simpleSplit
    for k_, ln in enumerate(simpleSplit('SHOULD ANY OF THE ABOVE DESCRIBED POLICIES BE CANCELLED BEFORE THE EXPIRATION DATE THEREOF, NOTICE WILL BE DELIVERED IN ACCORDANCE WITH THE POLICY PROVISIONS.', 'Sans', 6.3, 262)):
        c.drawString(310, y - 2 - 8 * k_, ln)   # wrapped within the box
    c.setFont('Sans', 7); c.drawString(310, y - 30, 'AUTHORIZED REPRESENTATIVE'); c.setFont('Hand2', 13); c.drawString(330, y - 50, d['rep'])
    c.showPage()

def text_doc(c, rec, doc_type, letterhead, title, paras, sign=None, fields=None, start_y=740):
    """Generic letter or agreement in the issuer's house style. paras: list of strings or ('field', name, text, value)."""
    S = STYLE; body, bold, reg = S['body'], S['bold'], S['regular']
    agreement = doc_type in ('subcontract_agreement', 'lease_agreement', 'service_agreement')
    rec.new_page(doc_type)
    def brk():
        page_footer(c, W, rec.page, None, initials=agreement); c.showPage(); rec.new_page(doc_type); return 750
    if letterhead:
        lx = 54 + logo(c, 54, 744, letterhead[0], 24)
        c.saveState(); c.setFillColorRGB(*S['accent']) if S.get('logo') else None
        rec.text(c, lx, 752, letterhead[0], 'letterhead[0]', bold, 13); c.restoreState(); c.setFont(reg, 8)
        for i, l in enumerate(letterhead[1:]): rec.text(c, lx, 740 - i * 10, l, f'letterhead[{i + 1}]', reg, 8)
        c.saveState(); c.setStrokeColorRGB(*S['accent']); c.setLineWidth(0.8); c.line(54, 734 - len(letterhead[1:]) * 10, 558, 734 - len(letterhead[1:]) * 10); c.restoreState()
        y = 714 - len(letterhead[1:]) * 10
    else: y = start_y
    if title: c.setFont(bold, 11.5); c.drawCentredString(W / 2, y, title); y -= 24
    from reportlab.lib.utils import simpleSplit
    pi_ = 0
    for p in paras:
        if isinstance(p, (tuple, list)) and p[0] == 'field':
            _, name, text, value = p; k_ = 0
            for line in simpleSplit(text, body, 10, 500):
                if y < 60: y = brk()
                rec.text(c, 54, y, line, name, body, 10, value=value); c.setFont(body, 10); y -= 13; k_ += 1; name = f'{p[1]}+{k_}'   # continuation lines of the same field
            y -= 6; continue
        if isinstance(p, (tuple, list)) and p[0] == 'h':
            if y < 80: y = brk()
            y -= 4; c.setFont(bold, 10); c.drawString(54, y, p[1]); y -= 15; continue
        for k_, line in enumerate(simpleSplit(p, body, 10, 500)):
            if y < 60: y = brk()
            rec.text(c, 54, y, line, f'para[{pi_}]' + (f'+{k_}' if k_ else ''), body, 10); c.setFont(body, 10); y -= 13
        pi_ += 1
        y -= 6
    if sign:
        if y < 60 + 40 * ((len(sign) + 1) // 2): y = brk()   # a signature block is never split across pages
        y -= 10
        for i, (name, role, date) in enumerate(sign):
            x = 54 + (i % 2) * 260; yy = y - (i // 2) * 44
            c.setFont('Hand2', 13); c.drawString(x, yy, name); c.setLineWidth(0.4); c.line(x, yy - 4, x + 200, yy - 4)
            rec.text(c, x, yy - 14, name + ', ' + role, f'signature[{i}]', reg, 8); c.setFont(reg, 8); c.drawString(x, yy - 24, 'Date: ' + date)
    page_footer(c, W, rec.page, None, initials=False)
    c.showPage()

def table_doc(c, rec, doc_type, header_lines, cols, rows, widths, title=None, field_prefix=None, totals=None, font=7.6, row_h=11.5, landscape_=False, footer=None):
    """Tabular report pages. rows: list of lists of strings. field_prefix: callable(row_index, col_index) -> field name or None."""
    from reportlab.lib.pagesizes import landscape
    PW, PH = (landscape(letter) if landscape_ else letter)
    rec.page_h = PH
    S = STYLE; f_reg, f_bold, tab, tabb = S['regular'], S['bold'], S['table'], S['tableb']
    def head():
        rec.new_page(doc_type); y = PH - 40
        lx = 36 + (logo(c, 36, y - 6, header_lines[0]) if rec.page == 1 else 0)
        c.saveState(); c.setFillColorRGB(*S['accent']) if S.get('logo') else None
        rec.text(c, lx, y, header_lines[0], 'header[0]', f_bold, 11); c.restoreState(); c.setFont(f_reg, 8)
        for i, l in enumerate(header_lines[1:]): rec.text(c, 36, y - 16 - i * 10, l, f'header[{i + 1}]', f_reg, 8)
        y -= 18 + len(header_lines[1:]) * 10
        if title: c.setFont(f_bold, 9.5); c.drawString(36, y, title); y -= 14
        c.saveState(); c.setFillColorRGB(*S['band']); c.rect(34, y - 4, PW - 68, font + 6, fill=1, stroke=0); c.restoreState()
        c.setFont(tabb, font); x = 36
        for t, w in zip(cols, widths):
            if t.startswith('>'): rec.rtext(c, x + w - 4, y, t[1:], f'column[{t[1:]}]', tabb, font)
            else: rec.text(c, x, y, t, f'column[{t}]', tabb, font)
            x += w
        c.setFont(tabb, font)
        c.setLineWidth(0.6); c.line(36, y - 4, PW - 36, y - 4); return y - 13
    y = head()
    for ri, r in enumerate(rows):
        if y < 50:
            page_footer(c, PW, rec.page, footer); c.showPage(); y = head()
        x = 36; bold = r and isinstance(r[0], str) and r[0].startswith('**')
        for ci, (v, w) in enumerate(zip(r, widths)):
            s = v[2:] if (ci == 0 and bold) else v
            f = field_prefix(ri, ci) if field_prefix else None
            fn = tabb if bold else tab
            if cols[ci].startswith('>'): rec.rtext(c, x + w - 4, y, s, f, fn, font, value=_num(s) if f else None)
            else: rec.text(c, x, y, s, f, fn, font)
            x += w
        if bold: c.setLineWidth(0.3); c.line(36, y + row_h - 3, PW - 36, y + row_h - 3)
        y -= row_h
    page_footer(c, PW, rec.page, footer)
    c.showPage(); rec.page_h = 792

def _num(s):
    t = s.replace('$', '').replace(',', '').strip()
    neg = t.startswith('(') or t.endswith('-') or t.endswith('CR')
    t = t.strip('()').rstrip('-').replace('CR', '').strip()
    try:
        v = D(t); return -v if neg else v
    except Exception: return s

def self_audit(c, rec, d):
    """Carrier payroll report completed by hand."""
    rec.new_page('voluntary_audit_form')
    c.setFont('SansB', 12); c.drawString(36, 752, d['carrier']); c.setFont('Sans', 8); c.drawString(36, 740, d['carrier_addr'])
    c.setFont('SansB', 12); c.drawRightString(576, 752, 'PAYROLL REPORT'); c.setFont('Sans', 8); c.drawRightString(576, 740, 'Workers Compensation Audit')
    c.setFont('Sans', 8); y = 712
    for lab, val, f in [('Insured', d['insured'], 'insured_name'), ('Policy Number', d['policy'], 'policy_number'), ('Policy Period', d['period'], 'policy_period'), ('Audit Period', d['period'], None)]:
        c.drawString(36, y, lab); c.line(120, y - 2, 400, y - 2); rec.text(c, 126, y, val, f, 'Sans', 9); y -= 16
    y -= 6; c.setFont('Sans', 7.5); c.drawString(36, y, 'Report gross payroll for each classification. Include overtime at straight time. Do not include payments to subcontractors in Section A.'); y -= 16
    c.setFont('SansB', 8.5); c.drawString(36, y, 'SECTION A  -  PAYROLL BY CLASSIFICATION'); y -= 14
    c.setFont('CondB', 7.5)
    for x, t in [(36, 'STATE'), (80, 'CLASS'), (130, 'DESCRIPTION'), (330, 'EMPLOYEE NAMES / DUTIES'), (520, 'PAYROLL')]: c.drawString(x, y, t)
    c.line(36, y - 3, 576, y - 3); y -= 18
    for i, r in enumerate(d['class_rows']):
        c.setFont('Hand', 15); c.drawString(40, y, r[0]); c.drawString(84, y, r[1]); c.setFont('Cond', 8); c.drawString(130, y, r[2]); c.setFont('Hand', 14); c.drawString(330, y, r[3])
        rec.text(c, 500, y, r[4], f'class_rows[{i}].payroll', 'Hand', 15, value=_num(r[4])); c.setLineWidth(0.3); c.line(36, y - 5, 576, y - 5); y -= 22
    y -= 6; c.setFont('SansB', 8.5); c.drawString(36, y, 'SECTION B  -  OFFICERS, PARTNERS, OWNERS'); y -= 16
    for r in d['officers']:
        c.setFont('Hand', 14); c.drawString(40, y, r); c.setLineWidth(0.3); c.line(36, y - 5, 576, y - 5); y -= 22
    y -= 6; c.setFont('SansB', 8.5); c.drawString(36, y, 'SECTION C  -  SUBCONTRACTORS  (attach certificates of insurance)'); y -= 14
    c.setFont('CondB', 7.5)
    for x, t in [(36, 'NAME'), (250, 'WORK PERFORMED'), (420, 'CERT. ON FILE'), (510, 'AMOUNT PAID')]: c.drawString(x, y, t)
    c.line(36, y - 3, 576, y - 3); y -= 18
    for i, r in enumerate(d['subs']):
        c.setFont('Hand', 14); c.drawString(40, y, r[0]); c.drawString(250, y, r[1]); c.drawString(430, y, r[2]); rec.text(c, 505, y, r[3], f'subs[{i}].amount', 'Hand', 14, value=_num(r[3]))
        c.setLineWidth(0.3); c.line(36, y - 5, 576, y - 5); y -= 22
    y -= 14; c.setFont('Sans', 7.5); c.drawString(36, y, 'I certify that the information above is a true and complete report of payroll for the period stated.'); y -= 30
    c.drawString(36, y, 'Signature'); c.setFont('Hand2', 14); c.drawString(90, y + 2, d['signer']); c.setFont('Sans', 7.5); c.drawString(300, y, 'Title'); c.setFont('Hand', 14); c.drawString(330, y, d['title'])
    c.setFont('Sans', 7.5); c.drawString(440, y, 'Date'); c.setFont('Hand', 14); c.drawString(470, y, d['date']); c.showPage()


def f941x(c, rec, d):
    """Form 941-X correcting one quarter. d: year, quarter, ein, name, address, city, lines [(line, label, corrected, original, rate)],
    explanation, signer, title, date, discovered."""
    rec.new_page('irs_941x')
    c.setFont('SansB', 15); c.drawString(36, 750, 'Form 941-X:'); c.setFont('SansB', 9.5); c.drawString(142, 752, "Adjusted Employer's QUARTERLY Federal Tax Return or Claim for Refund")
    c.setFont('Sans', 7); c.drawString(142, 742, 'Department of the Treasury - Internal Revenue Service'); c.drawRightString(576, 742, 'OMB No. 1545-0029')
    _box(c, 36, 668, 340, 64); c.setFont('Sans', 7.5); c.drawString(40, 722, 'Employer identification number (EIN)'); rec.text(c, 200, 720, d['ein'], 'employer_ein', 'Mono', 11)
    c.setFont('Sans', 7.5); c.drawString(40, 704, 'Name (not your trade name)'); rec.text(c, 160, 702, d['name'], 'employer_name', 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(40, 686, 'Address'); c.setFont('Sans', 9.5); c.drawString(160, 686, d['address'] + ', ' + d['city'])
    _box(c, 390, 668, 186, 64); c.setFont('SansB', 8); c.drawString(396, 722, 'This form corrects the 941 filed for:')
    c.setFont('Sans', 8); rec.text(c, 396, 706, f"Quarter {d['quarter']}   Calendar year {d['year']}", 'corrected_quarter', 'Sans', 9, value=f"{d['year']}-Q{d['quarter']}")
    c.setFont('Sans', 7.5); c.drawString(396, 690, 'Enter the date you discovered errors:'); c.setFont('Mono', 9); c.drawString(396, 678, d['discovered'])
    c.setFont('SansB', 9); c.setFillGray(0.85); c.rect(36, 642, 540, 14, fill=1, stroke=0); c.setFillGray(0); c.drawString(40, 646, 'Part 1:  Select ONLY one process.')
    c.setFont('Sans', 7.5); _box(c, 44, 626, 8, 8); c.setFont('SansB', 9); c.drawString(45, 627, 'X'); c.setFont('Sans', 7.5); c.drawString(58, 627, '1. Adjusted employment tax return. Check this box if you underreported tax amounts. Also check this box if you overreported')
    c.drawString(58, 618, 'tax amounts and you would like to use the adjustment process to correct the errors.')
    c.setFont('SansB', 9); c.setFillGray(0.85); c.rect(36, 600, 540, 14, fill=1, stroke=0); c.setFillGray(0); c.drawString(40, 604, 'Part 3:  Enter the corrections for this quarter.')
    y = 584; c.setFont('CondB', 7)
    for x, t in [(40, 'Line'), (200, 'Column 1'), (300, 'Column 2'), (400, 'Column 3'), (500, 'Column 4')]: c.drawString(x, y, t)
    y -= 9; c.setFont('Cond', 6.5)
    for x, t in [(200, 'Total corrected amount'), (300, 'Amount originally reported'), (400, 'Difference'), (500, 'Tax correction')]: c.drawString(x, y, t)
    y -= 16
    for i, (ln, lab, corr, orig, rate) in enumerate(d['lines']):
        diff = D(corr) - D(orig); tax = m(diff * D(rate)) if rate else None
        c.setFont('SansB', 8); c.drawString(40, y, ln); c.setFont('Sans', 7.2); c.drawString(56, y, lab[:34])
        _box(c, 196, y - 3, 96, 13); rec.rtext(c, 288, y, fmt(corr), f'line_{ln}_corrected', 'Mono', 8.5, value=D(corr))
        _box(c, 296, y - 3, 96, 13); rec.rtext(c, 388, y, fmt(orig), f'line_{ln}_original', 'Mono', 8.5, value=D(orig))
        _box(c, 396, y - 3, 96, 13); c.setFont('Mono', 8.5); c.drawRightString(488, y, fmt(diff))
        _box(c, 496, y - 3, 80, 13)
        if tax is not None: c.drawRightString(572, y, fmt(tax))
        y -= 20
    y -= 10; c.setFont('SansB', 9); c.setFillGray(0.85); c.rect(36, y - 3, 540, 14, fill=1, stroke=0); c.setFillGray(0); c.drawString(40, y, 'Part 4:  Explain your corrections for this quarter.'); y -= 18
    c.setFont('Sans', 8); c.drawString(40, y, '43  Explain your corrections:'); y -= 14
    from reportlab.lib.utils import simpleSplit
    for line in simpleSplit(d['explanation'], 'Sans', 9, 520): rec.text(c, 50, y, line, None, 'Sans', 9); y -= 12
    y -= 24; c.setFont('Sans', 7.3); c.drawString(40, y, 'Sign your name here'); c.setFont('Hand2', 12); c.drawString(130, y, d['signer'])
    c.setFont('Sans', 7.3); c.drawString(330, y, 'Title  ' + d['title'] + '     Date  ' + d['date'])
    c.setFont('Sans', 7); c.drawString(36, 30, 'For Paperwork Reduction Act Notice, see the separate instructions.'); c.drawRightString(576, 30, 'Form 941-X (Rev. 4-%s)' % d['year']); c.showPage()

def f8027(c, rec, d):
    """Form 8027, Employer's Annual Information Return of Tip Income and Allocated Tips. d: year, ein, name, establishment,
    address, city, l1, l2, l4a, l4b, l5, signer, title, date."""
    rec.new_page('tip_report')
    c.setFont('SansB', 14); c.drawString(36, 750, 'Form 8027'); c.setFont('SansB', 10.5); c.drawString(130, 752, "Employer's Annual Information Return of")
    c.drawString(130, 740, 'Tip Income and Allocated Tips'); c.setFont('Sans', 7); c.drawRightString(576, 752, 'OMB No. 1545-0714'); c.setFont('SansB', 12); c.drawRightString(576, 738, d['year'])
    _box(c, 36, 650, 380, 76); c.setFont('Sans', 7.5); c.drawString(40, 716, 'Name of establishment'); rec.text(c, 160, 714, d['establishment'], 'establishment', 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(40, 698, 'Number and street'); c.setFont('Sans', 9.5); c.drawString(160, 696, d['address']); c.setFont('Sans', 7.5); c.drawString(40, 680, 'City, state and ZIP'); c.setFont('Sans', 9.5); c.drawString(160, 678, d['city'])
    c.setFont('Sans', 7.5); c.drawString(40, 662, "Employer's name"); rec.text(c, 160, 660, d['name'], 'employer_name', 'Sans', 9.5)
    _box(c, 416, 650, 160, 76); c.setFont('Sans', 7.5); c.drawString(420, 716, 'Employer identification number'); rec.text(c, 424, 700, d['ein'], 'employer_ein', 'Mono', 10)
    y = 620
    for n, t, v, f in [('1', 'Total charged tips for calendar year', d['l1'], 'line_1_charged_tips'), ('2', 'Total charge receipts showing charged tips', d['l2'], None),
                       ('4a', 'Total tips reported by indirectly tipped employees', d['l4b'], None), ('4b', 'Total tips reported by directly tipped employees', d['l4a'], 'line_4b_direct_tips'),
                       ('4c', 'Total tips reported (add lines 4a and 4b)', D(d['l4a']) + D(d['l4b']), 'line_4c_total_tips'), ('5', 'Gross receipts from food or beverage operations', d['l5'], 'line_5_gross_receipts'),
                       ('6', 'Multiply line 5 by 8% (.08)', m(D(d['l5']) * D('0.08')), None)]:
        c.setFont('SansB', 8); c.drawString(40, y, n); c.setFont('Sans', 7.8); c.drawString(62, y, t); _box(c, 466, y - 3, 110, 13); rec.rtext(c, 572, y, fmt(v), f, 'Mono', 9, value=D(v)); y -= 20
    y -= 20; c.setFont('Sans', 7.3); c.drawString(36, y, 'Under penalties of perjury, I declare that I have examined this return and to the best of my knowledge and belief, it is true, correct, and complete.')
    y -= 26; c.drawString(36, y, 'Signature'); c.setFont('Hand2', 12); c.drawString(84, y, d['signer']); c.setFont('Sans', 7.3); c.drawString(300, y, 'Title  ' + d['title'] + '     Date  ' + d['date'])
    c.setFont('Sans', 7); c.drawString(36, 30, 'For Privacy Act and Paperwork Reduction Act Notice, see the separate instructions.'); c.drawRightString(576, 30, 'Form 8027 (%s)' % d['year']); c.showPage()


def f940(c, rec, d):
    """Form 940, Employer's Annual Federal Unemployment (FUTA) Tax Return. d: year, ein, name, trade, address, city, l3, l4, l5, l7, l8, l13, signer, title, date."""
    rec.new_page('irs_940')
    c.setFont('SansB', 15); c.drawString(36, 750, 'Form 940 for %s:' % d['year'])
    c.setFont('SansB', 11); c.drawString(205, 752, "Employer's Annual Federal Unemployment (FUTA) Tax Return")
    c.setFont('Sans', 7); c.drawString(205, 742, 'Department of the Treasury - Internal Revenue Service'); c.drawRightString(576, 752, 'OMB No. 1545-0028')
    _box(c, 36, 640, 540, 92); c.setFont('Sans', 7.5)
    c.drawString(40, 722, 'Employer identification number (EIN)'); rec.text(c, 200, 720, d['ein'], 'employer_ein', 'Mono', 11)
    c.setFont('Sans', 7.5); c.drawString(40, 704, 'Name (not your trade name)'); rec.text(c, 160, 702, d['name'], 'employer_name', 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(40, 686, 'Trade name (if any)'); rec.text(c, 160, 684, d.get('trade', ''), 'trade_name' if d.get('trade') else None, 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(40, 668, 'Address'); rec.text(c, 160, 666, d['address'], 'employer_address', 'Sans', 9.5); rec.text(c, 160, 652, d['city'], 'employer_city', 'Sans', 9.5)
    c.setFont('SansB', 9); c.setFillGray(0.85); c.rect(36, 612, 540, 14, fill=1, stroke=0); c.setFillGray(0)
    c.drawString(40, 616, 'Part 2:  Determine your FUTA tax before adjustments for %s.' % d['year'])
    y = 592
    for n, t, v, f in [('3', 'Total payments to all employees', d['l3'], 'line_3_total_payments'), ('4', 'Payments exempt from FUTA tax', d['l4'], None),
                       ('5', 'Total of payments made to each employee in excess of $7,000', d['l5'], 'line_5_excess_payments'), ('6', 'Subtotal. Add lines 4 and 5', D(d['l4']) + D(d['l5']), None),
                       ('7', 'Total taxable FUTA wages. Subtract line 6 from line 3', d['l7'], 'line_7_taxable_wages'), ('8', 'FUTA tax before adjustments. Multiply line 7 by 0.006', d['l8'], 'line_8_futa_tax'),
                       ('12', 'Total FUTA tax after adjustments', d['l8'], None), ('13', 'FUTA tax deposited for the year', d['l13'], None)]:
        c.setFont('SansB', 8); c.drawString(40, y, n); c.setFont('Sans', 7.8); c.drawString(62, y, t); _box(c, 466, y - 3, 110, 13); rec.rtext(c, 572, y, fmt(v), f, 'Mono', 9, value=D(v)); y -= 20
    y -= 16; c.setFont('Sans', 7.3); c.drawString(36, y, 'Under penalties of perjury, I declare that I have examined this return and to the best of my knowledge and belief, it is true, correct, and complete.')
    y -= 26; c.drawString(36, y, 'Signature'); c.setFont('Hand2', 12); c.drawString(84, y, d['signer']); c.setFont('Sans', 7.3); c.drawString(300, y, 'Title  ' + d['title'] + '     Date  ' + d['date'])
    c.setFont('Sans', 7); c.drawString(36, 30, 'For Privacy Act and Paperwork Reduction Act Notice, see the separate instructions.'); c.drawRightString(576, 30, 'Form 940 (%s)' % d['year']); c.showPage()


def policy_information_page(c, rec, d):
    """Workers compensation and employers liability policy information page. d: carrier, producer, policy_number,
    period_from, period_to, name, fein, address, city, entity_type, states_3a, states_3c, el_limits, rows [(state, class, description, estimate, rate)], deposit."""
    rec.new_page('policy_information_page')
    c.setFont('SansB', 12); c.drawString(40, 752, 'WORKERS COMPENSATION AND EMPLOYERS LIABILITY INSURANCE POLICY')
    c.setFont('Sans', 9); c.drawString(40, 738, 'INFORMATION PAGE')
    rec.text(c, 360, 738, d['carrier'], 'carrier', 'SansB', 9)
    c.setFont('Sans', 8); c.drawString(40, 716, 'Policy number'); rec.text(c, 130, 716, d['policy_number'], 'policy_number', 'Mono', 9.5)
    c.setFont('Sans', 8); c.drawString(300, 716, 'Producer'); rec.text(c, 360, 716, d['producer'], 'producer', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 694, 'Item 1.  Named insured and mailing address')
    rec.text(c, 60, 680, d['name'], 'insured_name', 'Sans', 9.5); rec.text(c, 60, 667, d['address'], 'insured_address', 'Sans', 9.5); rec.text(c, 60, 654, d['city'], 'insured_city', 'Sans', 9.5)
    c.setFont('Sans', 8); c.drawString(330, 680, 'FEIN'); rec.text(c, 380, 680, d['fein'], 'insured_fein', 'Mono', 9.5)
    c.setFont('Sans', 8); c.drawString(330, 667, 'Entity'); rec.text(c, 380, 667, d['entity_type'], 'entity_type', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 632, 'Item 2.  Policy period'); c.setFont('Sans', 9)
    rec.text(c, 60, 618, f"{d['period_from']} to {d['period_to']}, 12:01 a.m. standard time at the insured's mailing address", 'policy_period', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 596, 'Item 3.  Coverage')
    c.setFont('Sans', 8.5); c.drawString(60, 582, 'A. Workers compensation law of the states listed here:'); rec.text(c, 300, 582, ', '.join(d['states_3a']), 'item_3a', 'Sans', 9)
    c.setFont('Sans', 8.5); c.drawString(60, 568, 'B. Employers liability limits:'); rec.text(c, 200, 568, d['el_limits'], 'el_limits', 'Sans', 8.5)
    c.setFont('Sans', 8.5); c.drawString(60, 554, 'C. Other states insurance:'); rec.text(c, 200, 554, d['states_3c'], 'item_3c', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 530, 'Item 4.  Premium is determined by our manuals of rules, classifications, rates and rating plans')
    y = 512; c.setFont('CondB', 8)
    for x, t in [(44, 'State'), (84, 'Class'), (124, 'Classification'), (430, 'Estimated payroll'), (530, 'Rate')]: c.drawString(x, y, t)
    c.line(40, y - 4, 572, y - 4); y -= 16
    for st, cls, desc, est, rate in d['rows']:
        rec.text(c, 44, y, st, f'estimate[{st}][{cls}].state', 'Cond', 8.5); rec.text(c, 84, y, cls, f'estimate[{st}][{cls}].class_code', 'Mono', 8.5)
        c.setFont('Cond', 8.5); c.drawString(124, y, desc)
        rec.rtext(c, 510, y, est, f'estimate[{st}][{cls}].payroll', 'Mono', 8.5); rec.rtext(c, 566, y, rate, f'estimate[{st}][{cls}].rate', 'Mono', 8.5); y -= 14
    c.setFont('Sans', 8.5); c.drawString(40, y - 10, 'Deposit premium'); rec.rtext(c, 566, y - 10, d['deposit'], 'deposit_premium', 'Mono', 9)
    if d.get('forms'):
        c.setFont('SansB', 8.5); c.drawString(40, y - 36, 'Item 5.  Forms and endorsements attached at inception'); yy = y - 50
        for i, (num, title) in enumerate(d['forms']):
            rec.text(c, 60, yy, num, f'form[{i}].number', 'Mono', 8.5); rec.text(c, 140, yy, title, f'form[{i}].title', 'Sans', 8.5); yy -= 13
    c.showPage()

def w9(c, rec, d):
    """Form W-9. d: name, business_name, tax_class, address, city, tin, tin_kind (ssn or ein), signer, date."""
    rec.new_page('irs_w9')
    c.setFont('SansB', 15); c.drawString(40, 748, 'Form W-9'); c.setFont('Sans', 8); c.drawString(40, 736, '(Rev. March 2024)')
    c.setFont('SansB', 11); c.drawString(170, 748, 'Request for Taxpayer Identification Number and Certification')
    def row(y, label, value, field, font='Sans', size=10):
        _box(c, 40, y - 6, 532, 26); c.setFont('Sans', 6.8); c.drawString(44, y + 12, label); rec.text(c, 48, y - 1, value, field, font, size); c.setFont('Sans', 10)
    row(690, '1 Name of entity or individual. An entry is required.', d['name'], 'w9_name')
    row(662, '2 Business name or disregarded entity name, if different from above.', d.get('business_name', ''), 'w9_business_name')
    row(634, '3a Federal tax classification of the person whose name is entered on line 1.', d['tax_class'], 'w9_tax_class')
    row(606, '5 Address (number, street, and apt. or suite no.).', d['address'], 'w9_address')
    row(578, '6 City, state, and ZIP code.', d['city'], 'w9_city')
    c.setFont('SansB', 9); c.drawString(40, 548, 'Part I   Taxpayer Identification Number (TIN)')
    c.setFont('Sans', 8); c.drawString(44, 532, 'Social security number' if d['tin_kind'] == 'ssn' else 'Employer identification number')
    rec.text(c, 200, 532, d['tin'], 'w9_tin', 'Mono', 11)
    c.setFont('SansB', 9); c.drawString(40, 500, 'Part II   Certification')
    c.setFont('Sans', 7.5); c.drawString(44, 486, 'Under penalties of perjury, I certify that the number shown on this form is my correct taxpayer identification number.')
    rec.text(c, 110, 452, d['signer'], 'w9_signer', 'Hand2', 15); c.setLineWidth(0.4); c.line(100, 448, 330, 448)
    c.setFont('Sans', 8); c.drawString(44, 452, 'Sign here'); c.drawString(360, 452, 'Date'); rec.text(c, 390, 452, d['date'], 'w9_date', 'Sans', 9.5)
    c.showPage()

def business_registration(c, rec, d):
    """State annual registration. d: state_title, control_number, name, year, principal_address, principal_city,
    agent_name, agent_address, agent_city, officers [(name, title, address)], filed."""
    rec.new_page('business_registration')
    from reportlab.pdfbase.pdfmetrics import stringWidth
    size = 12
    while stringWidth(d['state_title'], 'SansB', size) > 532 and size > 8: size -= 0.5   # a long agency name is set smaller to fit the page
    c.setFont('SansB', size); c.drawString(40, 752, d['state_title']); c.setFont('Sans', 9); c.drawString(40, 738, d.get('form_title', 'Annual Registration, Limited Liability Company'))
    c.setFont('Sans', 8); c.drawString(40, 712, 'Control number'); rec.text(c, 140, 712, d['control_number'], 'control_number', 'Mono', 9.5)
    c.setFont('Sans', 8); c.drawString(330, 712, d.get('year_label', 'Registration year')); rec.text(c, 420, 712, d['year'], 'registration_year', 'Mono', 9.5)
    if d.get('status'): c.setFont('Sans', 8); c.drawString(330, 668, 'Status'); rec.text(c, 420, 668, d['status'], 'entity_status', 'SansB', 9.5)
    if d.get('character'):
        # the character of business wraps within the page and is recorded as one value over its lines
        from reportlab.lib.utils import simpleSplit
        from reportlab.pdfbase.pdfmetrics import stringWidth
        c.setFont('Sans', 8); c.drawString(330, 655, 'Character of business'); lines = simpleSplit(d['character'], 'Sans', 9, 238)
        for k_, ln in enumerate(lines): c.setFont('Sans', 9); c.drawString(330, 642 - 11 * k_, ln)
        rec.fields.append({'field': 'business_character', 'raw': d['character'], 'value': d['character'], 'page': rec.page,
                           'box': [330, round(rec.page_h - 642 - 9, 1), round(330 + max(stringWidth(x, 'Sans', 9) for x in lines), 1), round(rec.page_h - 642 + 2 + 11 * (len(lines) - 1), 1)]})
    if d.get('printed'): c.setFont('Sans', 7.5); c.drawRightString(572, 752, 'Printed ' + d['printed'])
    c.setFont('Sans', 8); c.drawString(40, 690, 'Business name'); rec.text(c, 140, 690, d['name'], 'business_name', 'SansB', 10)
    if d.get('jurisdiction'): c.setFont('Sans', 8); c.drawString(330, 690, 'Formed in'); rec.text(c, 420, 690, d['jurisdiction'], 'jurisdiction', 'Sans', 9.5)
    c.setFont('Sans', 8); c.drawString(40, 668, 'Principal office'); rec.text(c, 140, 668, d['principal_address'], 'principal_address', 'Sans', 9.5); rec.text(c, 140, 655, d['principal_city'], 'principal_city', 'Sans', 9.5)
    c.setFont('Sans', 8); c.drawString(40, 630, 'Registered agent'); rec.text(c, 140, 630, d['agent_name'], 'agent_name', 'Sans', 9.5)
    rec.text(c, 140, 617, d['agent_address'], 'agent_address', 'Sans', 9.5); rec.text(c, 140, 604, d['agent_city'], 'agent_city', 'Sans', 9.5)
    c.setFont('SansB', 8.5); c.drawString(40, 578, 'Members, managers and officers'); y = 562
    c.setFont('CondB', 8); c.drawString(44, y, 'Name'); c.drawString(220, y, 'Title'); c.drawString(340, y, 'Address'); c.line(40, y - 4, 572, y - 4); y -= 16
    for i, (nm, title, addr) in enumerate(d['officers']):
        rec.text(c, 44, y, nm, f'officer[{i}].name', 'Cond', 9); rec.text(c, 220, y, title, f'officer[{i}].title', 'Cond', 9); rec.text(c, 340, y, addr, f'officer[{i}].address', 'Cond', 9); y -= 14
    c.setFont('Sans', 8); c.drawString(40, y - 14, 'Filed'); rec.text(c, 90, y - 14, d['filed'], 'filed_date', 'Sans', 9)
    c.showPage()

def first_report_of_injury(c, rec, d):
    """Employer's first report of work injury. d: state_title, form_number, employer, employer_fein, employer_address, employer_city,
    employee, employee_occupation, date_of_injury, description, insurer, claim_number, prepared_by, prepared_date."""
    rec.new_page('first_report_of_injury')
    c.setFont('SansB', 11); c.drawString(40, 752, d['state_title']); c.setFont('Sans', 8.5); c.drawString(40, 739, "Employer's First Report of Work Injury or Illness")
    c.setFont('Sans', 8); c.drawString(470, 752, d['form_number'])
    def row(y, label, value, field, x=170, size=9.5):
        c.setFont('Sans', 7.5); c.drawString(44, y, label); rec.text(c, x, y, value, field, 'Sans', size)
    _box(c, 40, 640, 532, 88); c.setFont('SansB', 8); c.drawString(44, 716, 'EMPLOYER')
    row(700, 'Employer name', d['employer'], 'employer_name'); row(686, 'Federal employer ID number', d['employer_fein'], 'employer_fein')
    row(672, 'Mailing address', d['employer_address'], 'employer_address'); row(658, 'City, state, ZIP', d['employer_city'], 'employer_city')
    _box(c, 40, 540, 532, 92); c.setFont('SansB', 8); c.drawString(44, 620, 'EMPLOYEE AND INJURY')
    row(604, 'Employee name', d['employee'], 'employee_name'); row(590, 'Occupation', d['employee_occupation'], 'employee_occupation')
    row(576, 'Date of injury', d['date_of_injury'], 'date_of_injury')
    from reportlab.lib.utils import simpleSplit
    c.setFont('Sans', 7.5); c.drawString(44, 562, 'How the injury occurred'); desc = simpleSplit(d['description'], 'Sans', 8.5, 395)
    for k_, ln in enumerate(desc): c.setFont('Sans', 8.5); c.drawString(170, 562 - 10 * k_, ln)
    rec.fields.append({'field': 'injury_description', 'raw': d['description'], 'value': d['description'], 'page': rec.page, 'box': [170, 792 - 562 - 8, 566, 792 - 562 + 2 + 10 * (len(desc) - 1)]})
    _box(c, 40, 470, 532, 62); c.setFont('SansB', 8); c.drawString(44, 520, 'INSURANCE')
    row(504, 'Workers compensation insurer', d['insurer'], 'insurer_name'); row(490, 'Claim number', d['claim_number'], 'claim_number')
    row(440, 'Prepared by', d['prepared_by'], 'prepared_by'); row(426, 'Date prepared', d['prepared_date'], 'prepared_date')
    c.showPage()

def license_record(c, rec, d):
    """Contractor licence detail as a state licensing board prints it. d: board, license_number, name, entity_type, address, city,
    status, issued, expires, classes [(code, name)], personnel [(name, title)], wc_insurer, wc_policy, wc_effective, wc_expires."""
    rec.new_page('license_record')
    c.setFont('SansB', 12); c.drawString(40, 752, d['board']); c.setFont('Sans', 9); c.drawString(40, 738, 'License Detail')
    def row(y, label, value, field, font='Sans', size=9.5):
        c.setFont('Sans', 8); c.drawString(40, y, label); rec.text(c, 170, y, value, field, font, size)
    row(712, 'License number', d['license_number'], 'license_number', 'Mono', 10); row(698, 'Business name', d['name'], 'business_name', 'SansB', 10)
    row(684, 'Entity', d['entity_type'], 'entity_type'); row(670, 'Business address', d['address'], 'business_address'); rec.text(c, 170, 657, d['city'], 'business_city', 'Sans', 9.5)
    row(636, 'Status', d['status'], 'license_status'); row(622, 'Issued', d['issued'], 'license_issued'); row(608, 'Expires', d['expires'], 'license_expiration')
    c.setFont('SansB', 8.5); c.drawString(40, 586, 'Classifications'); y = 572
    for i, (code, name) in enumerate(d['classes']):
        rec.text(c, 60, y, code, f'class[{i}].code', 'Mono', 9.5); rec.text(c, 120, y, name, f'class[{i}].name', 'Sans', 9.5); y -= 14
    c.setFont('SansB', 8.5); c.drawString(40, y - 8, 'Personnel listed on this license'); y -= 22
    for i, (name, title) in enumerate(d['personnel']):
        rec.text(c, 60, y, name, f'personnel[{i}].name', 'Sans', 9.5); rec.text(c, 240, y, title, f'personnel[{i}].title', 'Sans', 9.5); y -= 14
    c.setFont('SansB', 8.5); c.drawString(40, y - 8, "Workers' compensation"); y -= 22
    row(y, 'Insurer', d['wc_insurer'], 'wc_insurer'); row(y - 14, 'Policy number', d['wc_policy'], 'wc_policy', 'Mono', 9.5)
    row(y - 28, 'Effective', d['wc_effective'], 'wc_effective'); row(y - 42, 'Expires', d['wc_expires'], 'wc_expiration')
    c.showPage()

def apprentice_agreement(c, rec, d):
    """State apprentice agreement. d: agency, form_number, apprentice, occupation, sponsor, employer, employer_address, employer_city,
    start_date, term, wage_rate, wage_note, signer, signer_title, signed."""
    rec.new_page('apprentice_agreement')
    c.setFont('SansB', 11.5); c.drawString(40, 752, d['agency']); c.setFont('Sans', 9); c.drawString(40, 738, 'Apprentice Agreement'); c.drawRightString(572, 752, d['form_number'])
    def row(y, label, value, field, size=9.5):
        c.setFont('Sans', 8); c.drawString(40, y, label); rec.text(c, 190, y, value, field, 'Sans', size)
    row(708, 'Apprentice', d['apprentice'], 'apprentice_name'); row(694, 'Occupation', d['occupation'], 'occupation')
    row(680, 'Program sponsor', d['sponsor'], 'program_sponsor'); row(666, 'Employer', d['employer'], 'employer_name')
    row(652, 'Employer address', d['employer_address'], 'employer_address'); rec.text(c, 190, 639, d['employer_city'], 'employer_city', 'Sans', 9.5)
    row(618, 'Start of term', d['start_date'], 'term_start'); row(604, 'Term of apprenticeship', d['term'], 'term_length')
    row(590, 'Starting hourly wage', d['wage_rate'], 'starting_wage_rate'); c.setFont('Sans', 7.5); c.drawString(190, 578, d['wage_note'])
    c.setFont('Hand2', 14); c.drawString(190, 540, d['signer']); c.setLineWidth(0.4); c.line(185, 536, 400, 536)
    c.setFont('Sans', 8); c.drawString(40, 540, 'For the employer'); rec.text(c, 190, 524, d['signer'] + ', ' + d['signer_title'], 'employer_signature', 'Sans', 8.5)
    c.setFont('Sans', 8); c.drawString(420, 540, 'Date'); rec.text(c, 450, 540, d['signed'], 'signed_date', 'Sans', 9)
    c.showPage()

def gl_declarations(c, rec, d):
    """Commercial general liability declarations with the premium schedule. d: carrier, producer, policy_number, period_from, period_to,
    name, address, city, form_of_business, limits [(label, amount)], rows [(class, description, basis, exposure, rate, premium)], advance_premium."""
    rec.new_page('policy_information_page')
    c.setFont('SansB', 12); c.drawString(40, 752, 'COMMERCIAL GENERAL LIABILITY DECLARATIONS'); rec.text(c, 40, 739, d['carrier'], 'carrier', 'SansB', 9)
    c.setFont('Sans', 8); c.drawString(40, 728, 'Policy number'); rec.text(c, 130, 728, d['policy_number'], 'policy_number', 'Mono', 9.5)
    c.setFont('Sans', 8); c.drawString(300, 728, 'Producer'); rec.text(c, 360, 728, d['producer'], 'producer', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 706, 'Named insured and mailing address')
    also = d.get('also_insured', []); top, step = (694, 12) if also else (692, 13)   # each further named insured on its own line, the block kept above the policy period
    lines = [(d['name'], 'insured_name')] + [(o_, f'also_insured[{i_}]') for i_, o_ in enumerate(also)] + [(d['address'], 'insured_address'), (d['city'], 'insured_city')]
    for k_, (txt, fld) in enumerate(lines): rec.text(c, 60, top - step * k_, txt, fld, 'Sans', 9.5)
    c.setFont('Sans', 8); c.drawString(330, 692, 'Form of business'); rec.text(c, 420, 692, d['form_of_business'], 'form_of_business', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 644, 'Policy period'); rec.text(c, 130, 644, f"{d['period_from']} to {d['period_to']}", 'policy_period', 'Sans', 9)
    c.setFont('SansB', 8.5); c.drawString(40, 622, 'Limits of insurance'); y = 608
    for i, (label, amt) in enumerate(d['limits']):
        c.setFont('Sans', 8.5); c.drawString(60, y, label); rec.rtext(c, 330, y, amt, f'limit[{i}]', 'Mono', 9); y -= 13
    c.setFont('SansB', 8.5); c.drawString(40, y - 10, 'Premium schedule'); y -= 26
    c.setFont('CondB', 7.5)
    for x, t_ in [(44, 'Class'), (90, 'Classification'), (330, 'Premium basis'), (400, 'Exposure'), (470, 'Rate'), (515, 'Advance premium')]: c.drawString(x, y, t_)
    c.line(40, y - 4, 572, y - 4); y -= 15
    for cls, desc, basis, exp, rate, prem in d['rows']:
        from reportlab.lib.utils import simpleSplit
        desc_lines = simpleSplit(desc, 'Cond', 7.5, 232)   # the full classification wording, wrapped within its column
        rec.text(c, 44, y, cls, f'schedule[{cls}].class_code', 'Mono', 8.5); c.setFont('Cond', 7.5)
        for k_, ln in enumerate(desc_lines): c.drawString(90, y - 9 * k_, ln)
        rec.text(c, 330, y, basis, f'schedule[{cls}].basis', 'Cond', 8); rec.rtext(c, 460, y, exp, f'schedule[{cls}].exposure', 'Mono', 8.5)
        rec.rtext(c, 505, y, rate, f'schedule[{cls}].rate', 'Mono', 8.5); rec.rtext(c, 570, y, prem, f'schedule[{cls}].premium', 'Mono', 8.5); y -= 14 + 9 * (len(desc_lines) - 1)
    c.setFont('Sans', 7); c.drawString(44, y - 2, 'Rates are per 1,000 of the premium basis shown')
    c.setFont('SansB', 8.5); c.drawString(330, y - 16, 'Total advance premium'); rec.rtext(c, 570, y - 16, d['advance_premium'], 'advance_premium', 'Mono', 9)
    c.showPage()

def cancellation_notice(c, rec, d):
    """Insurer's notice of cancellation. d: insurer, insured, address, city, policy_number, coverage, notice_date, effective, reason, signer."""
    rec.new_page('cancellation_notice')
    rec.text(c, 40, 752, d['insurer'], 'insurer_name', 'SansB', 12); c.setFont('SansB', 11); c.drawString(40, 726, 'NOTICE OF CANCELLATION')
    c.setFont('Sans', 8); c.drawString(400, 726, 'Notice date'); rec.text(c, 460, 726, d['notice_date'], 'notice_date', 'Sans', 9)
    c.setFont('Sans', 8); c.drawString(40, 700, 'Named insured'); rec.text(c, 150, 700, d['insured'], 'insured_name', 'Sans', 9.5)
    rec.text(c, 150, 687, d['address'], 'insured_address', 'Sans', 9.5); rec.text(c, 150, 674, d['city'], 'insured_city', 'Sans', 9.5)
    c.setFont('Sans', 8); c.drawString(40, 652, 'Policy number'); rec.text(c, 150, 652, d['policy_number'], 'policy_number', 'Mono', 9.5)
    c.setFont('Sans', 8); c.drawString(40, 638, 'Coverage'); rec.text(c, 150, 638, d['coverage'], 'coverage', 'Sans', 9.5)
    lead = 'This policy is cancelled effective 12:01 a.m. on '; c.setFont('Sans', 9.5); c.drawString(40, 610, lead)
    from reportlab.pdfbase.pdfmetrics import stringWidth
    rec.text(c, 40 + stringWidth(lead, 'Sans', 9.5), 610, d['effective'], 'cancellation_effective', 'SansB', 9.5)
    c.setFont('Sans', 8); c.drawString(40, 594, 'Reason'); rec.text(c, 150, 594, d['reason'], 'cancellation_reason', 'Sans', 9.5)
    c.setFont('Sans', 8.5); c.drawString(40, 566, 'Coverage ends on the date above. Losses after that date are not covered by this policy.')
    c.setFont('Sans', 8); c.drawString(40, 536, 'Underwriting Department'); rec.text(c, 40, 523, d['signer'], 'signer', 'Sans', 9)
    c.showPage()

def email_print(c, rec, lines, quoted):
    """An email as a mail client prints it: the sender's name, a rule, bold header labels, the message, then the message it answers.
    Each line of the message is recorded as para[i], i being its place in lines, and each quoted line as quote[i]."""
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase.pdfmetrics import stringWidth
    reg, bold = 'Carlito', 'CarlitoB'; rec.new_page('correspondence'); y = 752
    sender = next((l[5:].split('<')[0].strip() for l in lines if l.startswith('From:')), '')
    c.setFont(bold, 14); c.drawString(54, y, sender); y -= 8; c.setLineWidth(1.2); c.line(54, y, 558, y); y -= 18
    def header(i, line, field):
        label, _, value = line.partition(':'); value = value.strip()
        c.setFont(bold, 10); c.drawString(54, y_[0], label + ':'); c.setFont(reg, 10); c.drawString(120, y_[0], value)
        rec.fields.append({'field': field, 'raw': line, 'value': line, 'page': rec.page, 'box': [54, round(792 - y_[0] - 10, 1), round(120 + stringWidth(value, reg, 10), 1), round(792 - y_[0] + 2, 1)]})
        y_[0] -= 13
    y_ = [y]
    def brk():
        page_footer(c, W, rec.page); c.showPage(); rec.new_page('correspondence'); y_[0] = 750
    for i, line in enumerate(lines):
        if re.match(r'^(From|Sent|To|Cc|Subject|Attachments):', line) and i < 6: header(i, line, f'para[{i}]'); continue
        if not line.strip(): y_[0] -= 8; continue
        for k_, part in enumerate(simpleSplit(line, reg, 10.5, 500)):
            if y_[0] < 60: brk()
            rec.text(c, 54, y_[0], part, f'para[{i}]' + (f'+{k_}' if k_ else ''), reg, 10.5); y_[0] -= 13.5
    if quoted:
        y_[0] -= 14
        if y_[0] < 120: brk()
        c.setLineWidth(0.5); c.setStrokeGray(0.6); c.line(54, y_[0], 558, y_[0]); c.setStrokeGray(0); y_[0] -= 16
        for i, line in enumerate(quoted):
            if not line.strip(): y_[0] -= 8; continue
            if i < 4: header(i, line, f'quote[{i}]'); continue
            for k_, part in enumerate(simpleSplit(line, reg, 10, 500)):
                if y_[0] < 60: brk()
                rec.text(c, 54, y_[0], part, f'quote[{i}]' + (f'+{k_}' if k_ else ''), reg, 10); y_[0] -= 13
    page_footer(c, W, rec.page); c.showPage()

def carrier_snapshot(c, rec, d):
    """Federal motor carrier registration printout. d: usdot, mc, legal_name, dba, address, city, phone, entity_type, status,
    operation, cargo, power_units, drivers, mcs150_date, mileage, mileage_year, printed."""
    rec.new_page('carrier_registration')
    c.setFont('SansB', 12); c.drawString(40, 752, 'Federal Motor Carrier Safety Administration'); c.setFont('Sans', 9); c.drawString(40, 738, 'Company Snapshot')
    c.setFont('Sans', 7.5); c.drawRightString(572, 752, 'Printed ' + d['printed'])
    rows = [('USDOT Number', d['usdot'], 'usdot_number', 'Mono'), ('MC/MX/FF Number', d['mc'], 'mc_number', 'Mono'), ('Legal Name', d['legal_name'], 'legal_name', 'SansB'),
            ('DBA Name', d['dba'], 'dba_name', 'Sans'), ('Physical Address', d['address'], 'physical_address', 'Sans'), ('', d['city'], 'physical_city', 'Sans'),
            ('Phone', d['phone'], 'phone', 'Sans'), ('Entity Type', d['entity_type'], 'entity_type', 'Sans'), ('Operating Authority Status', d['status'], 'operating_status', 'Sans'),
            ('Operation Classification', d['operation'], 'operation', 'Sans'), ('Cargo Carried', d['cargo'], 'cargo_carried', 'Sans'),
            ('Power Units', d['power_units'], 'power_units', 'Sans'), ('Drivers', d['drivers'], 'drivers', 'Sans'),
            ('MCS-150 Form Date', d['mcs150_date'], 'mcs150_date', 'Sans'), (f"MCS-150 Mileage (Year)", f"{d['mileage']} ({d['mileage_year']})", 'mcs150_mileage', 'Sans')]
    y = 712
    for label, value, field, font in rows:
        c.setFont('SansB', 8); c.drawString(40, y, label); rec.text(c, 200, y, value, field, font if font != 'SansB' else 'SansB', 9.5)
        if label or field == 'physical_city': c.setLineWidth(0.2); c.setStrokeGray(0.8); c.line(40, y - 5, 572, y - 5); c.setStrokeGray(0)   # a rule below each row
        y -= 18 if field != 'physical_address' else 13
    c.showPage()

def ifta_return(c, rec, d):
    """Quarterly fuel tax return, one page a quarter. d: agency, licensee, account, address, city, returns [(quarter, rows [(jur, miles, gallons)])], mpg."""
    for q, rows in d['returns']:
        rec.new_page('fuel_tax_return')
        c.setFont('SansB', 11.5); c.drawString(40, 752, d['agency']); c.setFont('Sans', 9); c.drawString(40, 738, 'International Fuel Tax Agreement, Quarterly Fuel Tax Return')
        c.setFont('Sans', 8); c.drawString(40, 714, 'Licensee'); rec.text(c, 130, 714, d['licensee'], 'licensee', 'SansB', 9.5)
        c.setFont('Sans', 8); c.drawString(40, 700, 'IFTA account'); rec.text(c, 130, 700, d['account'], 'ifta_account', 'Mono', 9.5)
        c.setFont('Sans', 8); c.drawString(380, 714, 'Quarter'); rec.text(c, 430, 714, q, 'quarter', 'Mono', 9.5)
        c.setFont('Sans', 8); c.drawString(40, 686, 'Address'); c.setFont('Sans', 9); c.drawString(130, 686, d['address'] + ', ' + d['city'])
        y = 656; c.setFont('SansB', 8)
        for x, t_ in [(44, 'Jurisdiction'), (180, 'Total miles'), (300, 'Taxable miles'), (420, 'Taxable gallons')]: c.drawString(x, y, t_)
        c.line(40, y - 4, 572, y - 4); y -= 17; tot = 0
        for jur, miles, gal in rows:
            rec.text(c, 44, y, jur, f'row[{jur}].jurisdiction', 'Mono', 9); rec.rtext(c, 260, y, f'{miles:,}', f'row[{jur}].miles', 'Mono', 9, value=miles)
            c.setFont('Mono', 9); c.drawRightString(380, y, f'{miles:,}'); c.drawRightString(500, y, f'{gal:,.0f}'); y -= 15; tot += miles
        c.setLineWidth(0.5); c.line(40, y + 10, 572, y + 10); c.setFont('SansB', 9); c.drawString(44, y - 2, 'Total')
        rec.rtext(c, 260, y - 2, f'{tot:,}', 'total_miles', 'Mono', 9, value=tot)
        c.setFont('Sans', 7.5); c.drawString(40, y - 30, f"Fleet average {d['mpg']} miles per gallon. Taxable gallons are total miles in each jurisdiction divided by the fleet average.")
        c.setFont('Hand2', 12); c.drawString(130, y - 66, d['signer']); c.setFont('Sans', 8); c.drawString(40, y - 66, 'Signature'); c.line(125, y - 70, 330, y - 70)
        c.showPage()

def hand_note(c, rec, letterhead, lines):
    """A note written by hand on printed letterhead. Each written line is recorded as para[i] and marked as handwriting."""
    rec.new_page('correspondence')
    rec.text(c, 54, 752, letterhead[0], 'letterhead[0]', 'SerifB', 15); c.setFont('Serif', 8.5)
    for i, l in enumerate(letterhead[1:]): rec.text(c, 54, 738 - i * 11, l, f'letterhead[{i + 1}]', 'Serif', 8.5)
    c.setLineWidth(0.6); c.line(54, 724 - len(letterhead[1:]) * 11, 558, 724 - len(letterhead[1:]) * 11)
    from reportlab.lib.utils import simpleSplit
    y = 690 - len(letterhead[1:]) * 11
    c.saveState(); c.setFillColorRGB(0.08, 0.12, 0.42)
    for i, line in enumerate(lines):
        if not line.strip(): y -= 10; continue
        for k_, part in enumerate(simpleSplit(line, 'Hand', 15, 470)):
            rec.text(c, 62, y, part, f'para[{i}]' + (f'+{k_}' if k_ else ''), 'Hand', 15); y -= 22
    c.restoreState(); c.showPage()

def business_license(c, rec, d):
    """A city business license. d: city, license_number, name, owner, location, city_line, business_type, period, issued, fee."""
    rec.new_page('business_license')
    c.setLineWidth(2); c.rect(36, 470, 540, 290); c.setLineWidth(0.6); c.rect(42, 476, 528, 278)
    c.setFont('SerifB', 15); c.drawCentredString(306, 728, d['city']); c.setFont('Serif', 11); c.drawCentredString(306, 710, 'BUSINESS LICENSE')
    c.setFont('Serif', 8); c.drawCentredString(306, 696, 'This license must be displayed in a conspicuous place at the business location')
    def row(y, label, value, field, font='Serif', size=10.5):
        c.setFont('Serif', 8.5); c.drawString(70, y, label); rec.text(c, 220, y, value, field, font, size)
    row(664, 'License number', d['license_number'], 'license_number', 'Mono', 10); row(644, 'Business name', d['name'], 'business_name', 'SerifB', 11)
    row(624, 'Owner', d['owner'], 'owner_name'); row(604, 'Business location', d['location'], 'business_location'); rec.text(c, 220, 590, d['city_line'], 'business_city', 'Serif', 10.5)
    row(568, 'Type of business', d['business_type'], 'business_type'); row(548, 'License period', d['period'], 'license_period')
    row(528, 'Date issued', d['issued'], 'issued_date'); row(508, 'Fee paid', d['fee'], 'fee_paid', 'Mono', 10)
    c.setFont('Serif', 8); c.drawString(380, 488, 'City Clerk'); c.setFont('Hand2', 13); c.drawString(380, 498, 'M. Okeke')
    c.showPage()

def return_receipt(c, rec, d):
    """A domestic return receipt for certified mail, signed on delivery. d: addressee, address, city, article, signer, printed, delivered."""
    rec.new_page('return_receipt')
    c.setFillColorRGB(0.85, 0.93, 0.85); c.rect(36, 470, 540, 300, fill=1, stroke=0); c.setFillGray(0)
    c.setFont('SansB', 9); c.drawString(46, 752, 'SENDER: COMPLETE THIS SECTION'); c.drawString(320, 752, 'COMPLETE THIS SECTION ON DELIVERY')
    c.setLineWidth(0.6); c.line(306, 476, 306, 764)
    c.setFont('Sans', 7.5); c.drawString(46, 734, '1. Article addressed to:')
    rec.text(c, 56, 718, d['addressee'], 'addressee', 'Sans', 9.5); rec.text(c, 56, 705, d['address'], 'addressee_address', 'Sans', 9.5); rec.text(c, 56, 692, d['city'], 'addressee_city', 'Sans', 9.5)
    c.setFont('Sans', 7.5); c.drawString(46, 650, '2. Article number (transfer from service label)'); rec.text(c, 56, 634, d['article'], 'article_number', 'Mono', 10)
    c.setFont('Sans', 7.5); c.drawString(46, 600, '3. Service type'); c.rect(56, 584, 7, 7); c.setFont('SansB', 8); c.drawString(57, 585, 'X'); c.setFont('Sans', 8); c.drawString(68, 585, 'Certified Mail')
    c.setFont('Sans', 7.5); c.drawString(320, 734, 'A. Signature')
    rec.text(c, 340, 712, d['signer'], 'signature', 'Hand2', 15); c.line(330, 706, 560, 706); c.setFont('Sans', 7); c.drawString(330, 698, 'Agent or addressee')
    c.setFont('Sans', 7.5); c.drawString(320, 676, 'B. Received by (printed name)'); rec.text(c, 330, 662, d['printed'], 'received_by', 'Sans', 10)
    c.setFont('Sans', 7.5); c.drawString(320, 640, 'C. Date of delivery'); rec.text(c, 330, 626, d['delivered'], 'delivery_date', 'Sans', 10)
    c.setFont('Sans', 6.5); c.drawString(46, 478, 'PS Form 3811, July 2020   Domestic Return Receipt')
    c.showPage()

