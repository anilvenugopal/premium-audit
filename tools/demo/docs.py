"""Opens the documents of the case library for the viewer: a PDF page as an image, a sheet as a grid around the cells a value came from, a photo, a Word file or an email as text.

A document the labels give as an attachment lives inside an email in the library. It is taken out of the email here, so the viewer shows the attachment and not the email.
Page images are kept in .demo_cache/ (ignored by git) so a page is drawn once.
"""
import os, io, re, csv, json, hashlib, subprocess, datetime as dt, email
from email import policy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.environ.get('DEMO_CACHE') or os.path.join(ROOT, '.demo_cache')
KINDS = {'.pdf': 'pdf', '.xlsx': 'sheet', '.csv': 'csv', '.jpg': 'image', '.jpeg': 'image', '.png': 'image', '.docx': 'docx', '.eml': 'email'}
MIME = {'pdf': 'application/pdf', 'sheet': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'csv': 'text/csv', 'image': 'image/jpeg', 'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'email': 'message/rfc822'}


class DocError(Exception):
    def __init__(self, message, status=404): super().__init__(message); self.status = status


def find(item, doc_id):
    d = next((d for d in item.documents() if d['document_id'] == doc_id), None)
    if d is None: raise DocError('no such document')
    return d


def content(item, d):
    """(bytes, file name, kind) of a document. An attachment is read out of the email that carries it."""
    path = os.path.join(item.folder, 'documents', d['container'])
    if not os.path.isfile(path): raise DocError('the document is not in the library')
    if d['file'] == d['container']:
        kind = KINDS.get(os.path.splitext(d['file'])[1].lower(), 'other'); return open(path, 'rb').read(), d['file'], kind
    msg = email.message_from_binary_file(open(path, 'rb'), policy=policy.default)
    for part in msg.walk():
        if part.get_filename() == d['file']: return part.get_payload(decode=True), d['file'], KINDS.get(os.path.splitext(d['file'])[1].lower(), 'other')
    raise DocError('the attachment is not in its email')


def _cache_file(data, suffix):
    os.makedirs(CACHE, exist_ok=True); key = hashlib.sha1(data).hexdigest()[:16]; p = os.path.join(CACHE, key + suffix)
    if not os.path.exists(p): open(p, 'wb').write(data)
    return key, p


def _need(module, package):
    """A package the viewer needs. A server started without the requirements answers with the way to install them, not with a stack trace."""
    try: return __import__(module, fromlist=['x'])
    except ImportError: raise DocError(f'This server is missing the Python package {package}, which the document viewer needs. In the Python that runs the server, install the requirements with: pip install -r requirements-demo.txt. Then restart the server.', 503)


def pdf_pages(data):
    r = _need('pypdf', 'pypdf').PdfReader(io.BytesIO(data))
    return [[round(float(p.mediabox.width), 1), round(float(p.mediabox.height), 1)] for p in r.pages]


def sheet_names(data, kind):
    if kind == 'csv': return ['csv']
    return _need('openpyxl', 'openpyxl').load_workbook(io.BytesIO(data), read_only=True).sheetnames


def image_size(data):
    return list(_need('PIL.Image', 'pillow').open(io.BytesIO(data)).size)


def info(item, doc_id):
    d = find(item, doc_id); data, name, kind = content(item, d)
    out = {'document_id': doc_id, 'file': name, 'container': d['container'], 'type': d['type'], 'rendering': d['rendering'], 'kind': kind}
    if kind == 'pdf': out['page_sizes'] = pdf_pages(data); out['pages'] = len(out['page_sizes'])
    elif kind in ('sheet', 'csv'): out['sheets'] = sheet_names(data, kind)
    elif kind == 'image': out['size'] = image_size(data)
    return out


def page_png(item, doc_id, page, dpi=110):
    d = find(item, doc_id); data, name, kind = content(item, d)
    if kind != 'pdf': raise DocError('not a PDF')
    n = len(pdf_pages(data))
    if not 1 <= page <= n: raise DocError(f'the document has {n} pages')
    key, pdf = _cache_file(data, '.pdf'); png = os.path.join(CACHE, f'{key}_p{page}_{dpi}.png')
    if not os.path.exists(png):
        try: r = subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-png', '-singlefile', pdf, png[:-4]], capture_output=True)
        except FileNotFoundError: raise DocError('The viewer draws PDF pages with pdftoppm, which is part of the poppler-utils package. It is not installed on this server.', 503)
        if r.returncode or not os.path.exists(png): raise DocError('the page could not be drawn', 500)
    return open(png, 'rb').read()


# ---------------------------------------------------------------- sheets
def col_letters(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s


def col_number(letters):
    n = 0
    for ch in letters: n = n * 26 + ord(ch) - 64
    return n


def split_ref(ref):
    m = re.fullmatch(r'([A-Z]+)(\d+)', ref or '')
    if not m: raise DocError('not a cell reference', 400)
    return col_number(m[1]), int(m[2])


def show(cell):
    """The text a reader sees in a cell, as the register prints it."""
    v = cell.value if hasattr(cell, 'value') else cell; fmt = getattr(cell, 'number_format', 'General') or 'General'
    if v is None: return ''
    if isinstance(v, dt.datetime): return v.strftime('%m/%d/%Y') if 'mm/dd/yyyy' in fmt.lower() else v.date().isoformat() if not v.hour else v.isoformat(sep=' ')
    if isinstance(v, bool): return 'Yes' if v else 'No'
    if isinstance(v, (int, float)):
        if '0.00' in fmt: return f'{v:,.2f}'
        if '#,##0' in fmt: return f'{v:,.0f}'
        return str(int(v)) if float(v).is_integer() else str(v)
    return str(v)


def grid(item, doc_id, sheet=None, cells=(), around=4, everything=False):
    """The rows of a sheet a viewer needs: the title and header rows, and the rows around each cell a value came from, with a gap marker where rows are left out."""
    d = find(item, doc_id); data, name, kind = content(item, d)
    if kind == 'csv':
        rows = [[c for c in r] for r in csv.reader(io.StringIO(data.decode('utf-8-sig')))]; names = ['csv']; sheet = 'csv'
        get = lambda r, c: rows[r - 1][c - 1] if r <= len(rows) and c <= len(rows[r - 1]) else ''
        max_row, max_col = len(rows), max((len(r) for r in rows), default=0); disp = lambda r, c: get(r, c); is_num = lambda r, c: bool(re.fullmatch(r'-?[\d,]+(\.\d+)?', get(r, c) or ''))
    elif kind == 'sheet':
        openpyxl = _need('openpyxl', 'openpyxl')
        wb = openpyxl.load_workbook(io.BytesIO(data)); names = wb.sheetnames; sheet = sheet if sheet in names else names[0]; ws = wb[sheet]
        max_row, max_col = ws.max_row, ws.max_column
        disp = lambda r, c: show(ws.cell(r, c)); is_num = lambda r, c: isinstance(ws.cell(r, c).value, (int, float)) and not isinstance(ws.cell(r, c).value, bool)
    else: raise DocError('not a sheet', 400)
    marks = {split_ref(c) for c in cells}
    head = set(range(1, min(max_row, 6) + 1)); keep = set(head)
    for _, r in marks:
        keep |= set(range(max(1, r - around), min(max_row, r + around) + 1))
    if everything or not marks: keep = set(range(1, min(max_row, 400) + 1))
    cols = max(max_col, max((c for c, _ in marks), default=0)); out = []; last = 0
    for r in sorted(keep):
        if r > last + 1: out.append({'gap': r - last - 1})
        out.append({'n': r, 'cells': [{'t': disp(r, c), 'num': is_num(r, c), 'hl': (c, r) in marks} for c in range(1, cols + 1)]}); last = r
    if last < max_row and not everything and marks: out.append({'gap': max_row - last})
    return {'sheets': names, 'sheet': sheet, 'rows_total': max_row, 'columns': [col_letters(c) for c in range(1, cols + 1)], 'rows': out}


def cell_text(item, doc_id, sheet, ref):
    """The text in one cell. Used to check that a citation points at what the payload says it read."""
    g = grid(item, doc_id, sheet, [ref], around=0); c, r = split_ref(ref)
    row = next((x for x in g['rows'] if x.get('n') == r), None)
    return row['cells'][c - 1]['t'] if row and c <= len(row['cells']) else None


# ---------------------------------------------------------------- text documents
def text(item, doc_id):
    d = find(item, doc_id); data, name, kind = content(item, d)
    if kind == 'docx':
        docx = _need('docx', 'python-docx')
        doc = docx.Document(io.BytesIO(data)); paras = [p.text for p in doc.paragraphs]
        for t in doc.tables: paras += ['  |  '.join(c.text for c in r.cells) for r in t.rows]
        return {'kind': 'docx', 'headers': {}, 'paragraphs': paras}
    if kind == 'email':
        msg = email.message_from_bytes(data, policy=policy.default); body = msg.get_body(preferencelist=('plain', 'html'))
        return {'kind': 'email', 'headers': {k: str(msg[k]) for k in ('From', 'To', 'Cc', 'Date', 'Subject') if msg[k]}, 'paragraphs': (body.get_content() if body else '').splitlines(), 'attachments': [p.get_filename() for p in msg.walk() if p.get_filename()]}
    raise DocError('no text view for this kind of document', 400)


# ---------------------------------------------------------------- the library: every document of every case in one list
_library_cache = {}


def _cited(payload):
    """How many payload values cite each document."""
    n = {}
    def walk(o):
        if isinstance(o, list):
            for x in o: walk(x)
        elif isinstance(o, dict):
            if 'status' in o and 'value' in o:
                s = o.get('source') or {}
                for i in {s.get('document_id'), *[x.get('document_id') for x in s.get('parts') or []]} - {None}: n[i] = n.get(i, 0) + 1
            else:
                for v in o.values(): walk(v)
    walk(payload); return n


def library(items):
    """One row per document: where it is, what it is, and how many payload values cite it. The documents are the inputs of the audit. No answer key is read."""
    rows = []
    for it in items:
        if it.kind != 'audit' or not os.path.exists(it.labels_path): continue
        stamp = (os.path.getmtime(it.labels_path), os.path.getmtime(it.payload_path))
        if _library_cache.get(it.id, (None,))[0] != stamp:
            p = it.payload(); got = {r['document_id']: r for r in (p.get('records') or {}).get('received', [])}; cited = _cited(p); s = it.summary()
            _library_cache[it.id] = (stamp, [{'case': it.id, 'label': s['label'], 'insured': s['insured'], 'document_id': d['document_id'], 'file': d['file'], 'container': d['container'], 'type': d['type'],
                                              'rendering': d['rendering'], 'pages': d['pages'], 'values': cited.get(d['document_id'], 0), 'legibility': ((got.get(d['document_id']) or {}).get('legibility') or {}).get('value')} for d in it.documents()])
        rows += _library_cache[it.id][1]
    return rows
