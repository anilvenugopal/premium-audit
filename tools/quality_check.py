"""Quality check for one case: its documents, labels, carrier extracts and expected files.

| Check | Confirms |
| --- | --- |
| files | Every file opens in its format, every file has a label and every label has a file |
| labels | Each labelled value is in its file where the label says: in the box on a native PDF page, the cell of a spreadsheet or CSV file, the line of an email, the paragraph of a Word document. Scanned, faxed and photographed pages are read by OCR, and a weak match there is a warning |
| schemas | The expected payload and result validate |
| provenance | Every stated value is exact, derived or from a system, and agrees with its printed text. Every printed date is where it says, and every value carries a valid key |
| parties | Every printed company name, employer number and street traces to the party master or the case's job sites |
| dates | No printed date falls after the audit was completed |
| wording | No file uses words that would mark it as made up |
| cross_source | Claims carry the last four digits of the person they name. The policy extract and information page agree with the master |

Usage: python tools/quality_check.py cases/<folder>
"""
import tempfile
TMP = tempfile.mkdtemp(prefix='check_')   # a folder for each run, so several runs can go side by side
import atexit, shutil; atexit.register(shutil.rmtree, TMP, True)
import json, os, re, sys, csv, io, subprocess, email, email.policy, datetime as dt, difflib, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'builder')); sys.path.insert(0, HERE)
from parties import load_spec, index
import provenance_check
BAD_WORDS = re.compile(r'\b(synthetic|dummy|sample|fake|test data|lorem|placeholder|generated)\b', re.I)
NOISE_COMPANIES = re.compile(r'^(taxicab co|check date|employee|s corp|s u ?s|state,? corp|limited liability company|pay|equipment|tip|classification|for-profit corp|business corp|stock corp|report |profit corp|.*profit corp|.*commission|.*regulatory affairs|massachusetts, corp|.*state corp|domestic business corp|.*for-profit corp|.*limited liability company|.*entity corp|s u\.?s\.?)\b', re.I)
norm = lambda s: re.sub(r'\s+', ' ', str(s)).strip()

class Report:
    def __init__(self): self.errors = collections.defaultdict(list); self.warnings = collections.defaultdict(list); self.counts = collections.Counter()
    def err(self, check, msg): self.errors[check].append(msg)
    def warn(self, check, msg): self.warnings[check].append(msg)


def display_number(v, fmt):
    """A number as its cell's format displays it: the decimal places the format gives, with a thousands separator where the format has one."""
    m_ = re.search(r'0\.(0+)', fmt or '')
    places = len(m_.group(1)) if m_ else None
    if places is None: return str(v)
    return f'{v:,.{places}f}' if ',' in (fmt or '') else f'{v:.{places}f}'

def pdf_box_text(path, page, box, pad=3):
    x0, y0, x1, y1 = box
    return subprocess.run(['pdftotext', '-f', str(page), '-l', str(page), '-x', str(int(x0 - pad)), '-y', str(int(y0 - pad)), '-W', str(int(x1 - x0 + 2 * pad)), '-H', str(int(y1 - y0 + 2 * pad)), '-layout', path, '-'], capture_output=True, text=True).stdout

def digits(raw, got):
    """For a numeric value, OCR's usual confusions are read as the digits they stand for, as an extractor would:
    a bracket, bar or letter l as 1, a letter O as 0. Other values are compared as read."""
    if not re.fullmatch(r'[\d,.\-$ ]+', raw or ''): return got
    return got.translate(str.maketrans({']': '1', '[': '1', '|': '1', 'l': '1', 'I': '1', 'O': '0', 'o': '0'}))

def ocr_box(img, box, scale, inset=False, turn=False):
    """Reads a box by OCR. With inset, the crop stays inside the box so a printed border does not spoil the reading."""
    from PIL import Image
    x0, y0, x1, y1 = [v * scale for v in box]; pad = 0 if inset else 5 * scale / 2
    c = img.crop((max(0, x0 - pad), max(0, y0 - pad), x1 + pad, y1 + pad)); c = c.resize((max(1, c.width * 2), max(1, c.height * 2)))
    if turn: c = c.rotate(180)   # a page scanned upside down is read the right way up
    psm = '6' if (box[3] - box[1]) > 14 else '7'   # a box of two or more lines is read as a block
    c.save(TMP + '/qc_crop.png'); return subprocess.run(['tesseract', TMP + '/qc_crop.png', '-', '--psm', psm], capture_output=True, text=True).stdout

def run(folder):
    R = Report(); docs_dir = f'{folder}/documents'
    spec = load_spec(f'{folder}/spec.json'); labels = json.load(open(f'{folder}/labels/documents.json'))['labels']
    files = sorted(os.listdir(docs_dir)); label_files = {l['file'] for l in labels}
    # ---- files
    attachments = {}; texts = {}
    for f in files:
        p = os.path.join(docs_dir, f); ext = os.path.splitext(f)[1].lower()
        try:
            if ext == '.pdf':
                n = int(subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0]); assert n > 0
                texts[f] = subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout
            elif ext == '.xlsx':
                import openpyxl; wb = openpyxl.load_workbook(p); texts[f] = ' | '.join(str(c.value) for ws in wb.worksheets for row in ws.iter_rows() for c in row if c.value is not None)   # a separator no pattern crosses
            elif ext == '.csv': texts[f] = open(p, encoding='utf-8').read(); list(csv.reader(io.StringIO(texts[f])))
            elif ext == '.eml':
                m = email.message_from_bytes(open(p, 'rb').read(), policy=email.policy.default)
                texts[f] = m.get_body(preferencelist=('plain',)).get_content()
                for part in m.walk():
                    if part.get_filename():
                        ap = f"{TMP}/qc_att_{part.get_filename()}"; open(ap, 'wb').write(part.get_payload(decode=True)); attachments[(f, part.get_filename())] = ap
                        if ap.endswith('.pdf'): texts[f] += '\n' + subprocess.run(['pdftotext', '-layout', ap, '-'], capture_output=True, text=True).stdout
                        elif ap.endswith('.docx'):
                            import docx; texts[f] += '\n' + '\n'.join(x.text for x in docx.Document(ap).paragraphs)
                        elif ap.endswith('.xlsx'):
                            import openpyxl; wb_ = openpyxl.load_workbook(ap); texts[f] += '\n' + ' | '.join(str(c.value) for ws in wb_.worksheets for row in ws.iter_rows() for c in row if c.value is not None)
            elif ext == '.docx':
                import docx; texts[f] = '\n'.join(x.text for x in docx.Document(p).paragraphs)
            elif ext in ('.jpg', '.jpeg', '.png'):
                from PIL import Image; Image.open(p).verify(); texts[f] = ''
            else: R.err('files', f'{f}: unknown format')
            R.counts['files'] += 1
        except Exception as e: R.err('files', f'{f}: does not open ({e})')
    for f in files:
        if f not in label_files: R.err('files', f'{f}: no label')
    for f in label_files:
        if f not in files: R.err('files', f'{f}: labelled but missing')
    for l in labels:
        if l.get('attachment') and (l['file'], l['attachment']) not in attachments: R.err('files', f"{l['document_id']}: attachment {l['attachment']} not in {l['file']}")
    # ---- labels against file content
    from PIL import Image
    import openpyxl, docx
    images = {}; cache = {}
    def loaded(kind, path):
        if (kind, path) not in cache:
            cache[(kind, path)] = {'xlsx': lambda: openpyxl.load_workbook(path), 'csv': lambda: list(csv.reader(open(path, encoding='utf-8'))),
                                   'eml': lambda: open(path, 'rb').read().decode('ascii').split('\r\n'), 'docx': lambda: docx.Document(path).paragraphs}[kind]()
        return cache[(kind, path)]
    for l in labels:
        f = l['file']; path = attachments.get((f, l.get('attachment'))) if l.get('attachment') else os.path.join(docs_dir, f)
        ext = os.path.splitext(path)[1].lower(); treated = l.get('rendering') in ('scanned', 'faxed', 'phone_photo')
        for fl in l['fields']:
            raw = norm(fl['raw']); R.counts['labelled values'] += 1
            if not raw: continue
            if ext == '.xlsx':
                ws = loaded('xlsx', path)[fl['sheet']] if fl.get('sheet') else None
                cell = ws[fl['cell']] if ws is not None and fl.get('cell') else None; v = cell.value if cell is not None else None
                # the text a reader sees: the value in the cell's display format
                shown = (v.strftime('%m/%d/%Y') if hasattr(v, 'strftime') else
                         display_number(v, str(cell.number_format)) if isinstance(v, (int, float)) and not isinstance(v, bool) and cell is not None else str(v))
                if fl.get('cell') and norm(shown) != raw and norm(str(v)) != raw: R.err('labels', f"{l['document_id']} {fl['field']}: cell {fl['cell']} holds {shown!r}, label says {raw!r}")
            elif ext == '.csv':
                if fl.get('cell'):
                    rows = loaded('csv', path); col = ord(fl['cell'][0]) - 65; row = int(fl['cell'][1:]) - 1
                    got = rows[row][col] if row < len(rows) and col < len(rows[row]) else None
                    if norm(got) != raw: R.err('labels', f"{l['document_id']} {fl['field']}: cell {fl['cell']} holds {got!r}, label says {raw!r}")
            elif ext == '.eml':
                lines = loaded('eml', path)
                if fl.get('line') and raw not in norm(lines[fl['line'] - 1]): R.err('labels', f"{l['document_id']} {fl['field']}: line {fl['line']} does not hold {raw!r}")
            elif ext == '.docx':
                ps = loaded('docx', path)
                if fl.get('paragraph') and norm(ps[fl['paragraph'] - 1].text) != raw: R.err('labels', f"{l['document_id']} {fl['field']}: paragraph {fl['paragraph']} does not hold {raw!r}")
            elif len(raw) <= 1: continue   # a single tick or digit in a box is not read by OCR
            elif ext == '.pdf' and fl.get('box'):
                if not treated:
                    got = norm(pdf_box_text(path, fl['page'], fl['box']))
                    if raw not in got and raw.replace(' ', '') not in got.replace(' ', ''): R.err('labels', f"{l['document_id']} p{fl['page']} {fl['field']}: box reads {got[:60]!r}, label says {raw[:60]!r}")
                else:
                    key = (path, fl['page'])
                    if key not in images:
                        subprocess.run(['pdftoppm', '-r', '150', '-f', str(fl['page']), '-l', str(fl['page']), '-gray', '-png', path, TMP + '/qc_pg'])
                        pg = sorted(x for x in os.listdir(TMP) if x.startswith('qc_pg'))[-1]; images[key] = Image.open(TMP + '/' + pg).convert('L'); os.remove(TMP + '/' + pg)
                    upside = any(pg.get('page') == fl['page'] and pg.get('orientation') == 180 for pg in l['pages'])
                    got = norm(ocr_box(images[key], fl['box'], 150 / 72, turn=upside)); ratio = difflib.SequenceMatcher(None, raw.lower(), digits(raw, got).lower()).ratio()
                    if ratio < 0.6: got = norm(ocr_box(images[key], [fl['box'][0] + 2, fl['box'][1] + 2, fl['box'][2] - 2, fl['box'][3] - 2], 150 / 72, inset=True, turn=upside)); ratio = difflib.SequenceMatcher(None, raw.lower(), digits(raw, got).lower()).ratio()
                    if ratio < 0.6 and raw.lower() not in got.lower(): R.warn('labels', f"{l['document_id']} p{fl['page']} {fl['field']}: OCR reads {got[:50]!r}, label says {raw[:50]!r}")
            elif ext in ('.jpg', '.jpeg', '.png') and fl.get('box'):
                if path not in images: images[path] = Image.open(path).convert('L')
                got = norm(ocr_box(images[path], fl['box'], 1)); ratio = difflib.SequenceMatcher(None, raw.lower(), digits(raw, got).lower()).ratio()
                if ratio < 0.6: got = norm(ocr_box(images[path], [fl['box'][0] + 4, fl['box'][1] + 4, fl['box'][2] - 4, fl['box'][3] - 4], 1, inset=True)); ratio = difflib.SequenceMatcher(None, raw.lower(), digits(raw, got).lower()).ratio()
                if ratio < 0.6: R.warn('labels', f"{l['document_id']} {fl['field']}: OCR reads {got[:50]!r}, label says {raw[:50]!r}")
    # ---- schemas
    from jsonschema import Draft202012Validator
    root = os.path.dirname(os.path.dirname(os.path.abspath(folder + '/x')))
    for nm, fn in (('payload', 'premium_audit.payload.v0.4.schema.json'), ('result', 'premium_audit.result.v0.3.schema.json')):
        s = json.load(open(os.path.join(HERE, '..', 'schemas', fn)))
        for sub in ('', 'first/'):
            p = f'{folder}/expected/{sub}{nm}.json'
            if os.path.exists(p):
                for e in Draft202012Validator(s).iter_errors(json.load(open(p))): R.err('schemas', f"{sub}{nm}: {list(e.absolute_path)[:5]} {e.message[:120]}")
    # ---- provenance
    counts, by_field = provenance_check.run(folder)
    for cls, n in counts.items():
        R.counts[f'provenance {cls}'] += n
        if cls not in ('exact', 'derived', 'system', 'date_printed'): R.err('provenance', f'{n} values {cls}: {dict(by_field[cls])}')
    # ---- parties
    idx = index(); P = list(idx.values())
    names = {norm(n['name']).lower() for p in P for n in p.get('names', [{'name': p.get('legal_name') or p.get('name', '')}])}
    nums = {p.get('fein') for p in P if p.get('fein')} | {p.get('tin_printed') for p in P if p.get('tin_printed')}
    streets = {norm(a['street'].split(',')[0]).lower() for p in P for a in p.get('addresses', []) if a.get('street')} | {norm(j['street'].split(',')[0]).lower() for j in spec.get('jobsites', [])}
    EIN = re.compile(r'\b\d{2}-\d{7}\b'); STREET = re.compile(r'(?<![A-Z]-)\b(\d{2,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z0-9\.]*\s+){1,4}(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Pkwy|Hwy|Parkway|Blvd|Lane|Ln|Way|Pike|Ct|Trl)\b\.?(?:\s+(?:NE|NW|SE|SW))?)|\b(PO Box \d+)')
    COMPANY = re.compile(r"\b([A-Z][A-Za-z0-9&'\.-]*(?:\s+(?:&\s+)?[A-Z][A-Za-z0-9&'\.-]*){0,5}),?\s+(Inc\.?|LLC|LLP|Co\b\.?|Company|Corp\.?|Corporation)")
    people_names = {p['name'].lower() for p in spec['people'] + spec.get('added_people', [])}
    for f, t in texts.items():
        for m in EIN.finditer(t):
            if m[0] not in nums and not t[max(0, m.start() - 2):m.start()].endswith('E-'): R.err('parties', f'{f}: employer number {m[0]} is not in the master')
        for m in STREET.finditer(t):
            s_ = norm(m[0]).lower()
            after_number = s_.split(' ', 1)[-1]
            # an employee number followed by the employee's name is not an address
            if not any(s_.startswith(x) or x.startswith(s_) for x in streets) and not any(pn in t.lower() and pn.split()[-1] == after_number.split()[-1] for pn in people_names):
                R.warn('parties', f'{f}: address {m[0]!r} is not in the master')
        for m in COMPANY.finditer(t):
            c = norm(m[0]).lower()
            if NOISE_COMPANIES.search(c): continue
            if not any(c in n or n in c for n in names): R.warn('parties', f'{f}: company {norm(m[0])!r} is not in the master')
    # ---- dates
    done = dt.date.fromisoformat(spec['audit']['completed_at'][:10])
    for l in labels:
        for fl in l['fields']:
            # an expiry or end of term may lie after the audit, so those fields are exempt
            if re.search(r'expiration|period_to|policy_period|term|until|exp\b', fl['field']): continue
            for d_ in re.findall(r'\b(\d{2})/(\d{2})/(\d{4})\b', str(fl['raw'])):
                try: day = dt.date(int(d_[2]), int(d_[0]), int(d_[1]))
                except ValueError: R.err('dates', f"{l['document_id']} {fl['field']}: {fl['raw']!r} is not a date"); continue
                if day > done and not (spec['policy'].get('cancellation') and day.isoformat() == spec['policy']['expiration']): R.err('dates', f"{l['document_id']} {fl['field']}: {day} is after the audit was completed on {done}")
    # ---- wording
    for f, t in texts.items():
        for m in BAD_WORDS.finditer(t): R.err('wording', f'{f}: {m[0]!r}')
    # ---- cross-source
    ssn = {p['name']: p['ssn'][-4:] for p in spec['people'] + spec.get('added_people', [])}
    for row in csv.DictReader(open(f'{folder}/systems/claims.csv')):
        if row['claimant_name'] in ssn and row['claimant_last4'] != ssn[row['claimant_name']]: R.err('cross_source', f"claim {row['claim_id']}: last four {row['claimant_last4']} differ from {row['claimant_name']}'s {ssn[row['claimant_name']]}")
    pol = json.load(open(f'{folder}/systems/policy.json'))['policy']['periods'][0]
    by_ref = {(c['case'], c['ref']): p for p in P for c in p.get('cases', [])}
    for n in pol['named_insureds']:
        mp = by_ref.get((spec['case'], n['entity_id']))
        if mp and mp.get('fein') != n['fein']: R.err('cross_source', f"policy extract: {n['name']} number {n['fein']} differs from the master's {mp.get('fein')}")
        if mp and mp['legal_name'] != n['name']: R.err('cross_source', f"policy extract: name {n['name']!r} differs from the master's {mp['legal_name']!r}")
    for l in labels:
        if any(pg.get('doc_type') in ('wc_information_page', 'gl_declarations', 'policy_information_page') for pg in l['pages']):
            fv = {f['field']: f['raw'] for f in l['fields']}
            gl = any(k.startswith('schedule[') for k in fv)   # general liability declarations print a premium schedule by class
            for c in pol['classes']:
                k = f"schedule[{c['class_code']}]" if gl else f"estimate[{c['state']}][{c['class_code']}]"
                exposure = fv.get(k + ('.exposure' if gl else '.payroll'), '').replace(',', '')
                if fv.get(k + '.rate') != c['rate'] or exposure != str(int(float(c['estimated_exposure']))):
                    R.err('cross_source', f"information page row {k} differs from the policy extract")
            n0 = pol['named_insureds'][0]
            if fv.get('insured_name') != n0['name'] or ('insured_fein' in fv and fv['insured_fein'] != n0['fein']): R.err('cross_source', 'information page named insured differs from the policy extract')
    return R

CHECKS = ['files', 'labels', 'schemas', 'provenance', 'parties', 'dates', 'wording', 'cross_source']

if __name__ == '__main__':
    folder = sys.argv[1].rstrip('/'); R = run(folder); checks = CHECKS
    json.dump({'checks': {c: {'errors': R.errors[c], 'warnings': R.warnings[c]} for c in checks}, 'counts': dict(R.counts)}, open(f'{folder}/labels/quality.json', 'w'), indent=1)
    print('| Check | Errors | Warnings |'); print('| --- | --- | --- |')
    for c in checks: print(f'| {c} | {len(R.errors[c])} | {len(R.warnings[c])} |')
    print('\ncounts:', dict(R.counts))
    for c in checks:
        for e in R.errors[c][:15]: print('ERROR', c, e)
        for w in R.warnings[c][:15]: print('warn ', c, w)
