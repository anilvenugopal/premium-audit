"""Checks the expected payload against the documents directly, without the labels.

For every stated value the payload cites to a document, the check opens that document, reads the place the source
names and confirms the raw text is there. Sums and derived values are checked part by part.

| How a place is read | Documents |
| --- | --- |
| The text inside the box, from the PDF's text layer | PDFs printed natively |
| OCR of the whole page, as an extractor would read it, then a search for the text | Scanned and faxed PDFs, photographs |
| The cell as displayed | Spreadsheets and CSV files |
| The line, or the paragraph | Email files, Word documents |
| The same, inside the attachment | Documents attached to an email |

Results: confirmed (read exactly), confirmed_ocr (found by OCR of the whole page, allowing for common misreadings),
confirmed_ocr_region (missed by whole-page OCR, found by OCR of its own region, as boxed values often are), unreadable_ocr
(not found by OCR on a scanned or photographed page, which is a warning) and mismatch (an error).

Usage: python tools/payload_document_check.py cases/<folder>
"""
import tempfile
TMP = tempfile.mkdtemp(prefix='check_')   # a folder for each run, so several runs can go side by side
import atexit, shutil; atexit.register(shutil.rmtree, TMP, True)
import json, os, re, sys, csv, subprocess, email, email.policy, collections, difflib
norm = lambda s: re.sub(r'\s+', ' ', str(s)).strip()
OCR_SAME = str.maketrans({'O': '0', 'o': '0', 'l': '1', 'I': '1', '|': '1', 'S': '5', 'B': '8', 'Z': '2', ',': '', '.': '', ' ': '', '$': ''})


def display_number(v, fmt):
    """A number as its cell's format displays it: the decimal places the format gives, with a thousands separator where the format has one."""
    m_ = re.search(r'0\.(0+)', fmt or '')
    places = len(m_.group(1)) if m_ else None
    if places is None: return str(v)
    return f'{v:,.{places}f}' if ',' in (fmt or '') else f'{v:.{places}f}'

def pdf_words(path):
    """Every word of a PDF's text layer with its box, read once: {page: [(x0, y0, x1, y1, word)]}."""
    import html as H
    out = subprocess.run(['pdftotext', '-bbox', path, '-'], capture_output=True, text=True).stdout
    pages, n = {}, 0
    for line in out.splitlines():
        if '<page ' in line: n += 1; pages[n] = []
        m = re.search(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*)</word>', line)
        if m: pages[n].append((float(m[1]), float(m[2]), float(m[3]), float(m[4]), H.unescape(m[5])))
    return pages

def run(folder, sub=''):
    p = json.load(open(f'{folder}/expected/{sub}payload.json')); docs_dir = f'{folder}/documents'
    labels = {l['document_id']: l for l in json.load(open(f'{folder}/labels/documents.json'))['labels']}
    out = collections.Counter(); problems = []; cache = {}
    def held(key, load):
        """Loads a file once. The loader runs only when the file is not already held."""
        if key not in cache: cache[key] = load()
        return cache[key]
    def attachment(file, name):
        key = ('att', file, name)
        if key not in cache:
            m = email.message_from_bytes(open(os.path.join(docs_dir, file), 'rb').read(), policy=email.policy.default)
            for part in m.walk():
                if part.get_filename() == name:
                    path = f'{TMP}/pdc_{abs(hash((file, name)))}{os.path.splitext(name)[1]}'; open(path, 'wb').write(part.get_payload(decode=True)); cache[key] = path
        return cache.get(key)
    def ocr_page(path, page, photo):
        key = ('ocr', path, page)
        if key not in cache:
            if photo: img = path
            else:
                subprocess.run(['pdftoppm', '-r', '200', '-gray', '-f', str(page), '-l', str(page), '-png', path, TMP + '/pdc_pg']); img = sorted(x for x in os.listdir(TMP) if x.startswith('pdc_pg'))[-1]; img = TMP + '/' + img
            if (os.path.basename(path), page) in upside:
                from PIL import Image as _I
                _I.open(img).rotate(180).save(img)   # read a page scanned upside down the right way up
            cache[key] = subprocess.run(['tesseract', img, '-', '--psm', '6'], capture_output=True, text=True).stdout
            if not photo: os.remove(img)
        return cache[key]
    def ocr_region(doc_id, part):
        if not part.get('box'): return ''
        from PIL import Image
        lab = labels[doc_id]; path = attachment(lab['file'], lab['attachment']) if lab.get('attachment') else os.path.join(docs_dir, lab['file'])
        photo = os.path.splitext(path)[1].lower() in ('.jpg', '.jpeg', '.png'); scale = 1 if photo else 200 / 72
        key = ('img', path, part.get('page', 1))
        if key not in cache:
            if photo: cache[key] = Image.open(path).convert('L')
            else:
                subprocess.run(['pdftoppm', '-r', '200', '-gray', '-f', str(part['page']), '-l', str(part['page']), '-png', path, TMP + '/pdc_rg'])
                f_ = sorted(x for x in os.listdir(TMP) if x.startswith('pdc_rg'))[-1]; cache[key] = Image.open(TMP + '/' + f_).convert('L'); os.remove(TMP + '/' + f_)
        x0, y0, x1, y1 = [v * scale for v in part['box']]; inset = 2 * scale
        c = cache[key].crop((x0 + inset, y0 + inset, x1 - inset, y1 - inset)); c = c.resize((max(1, c.width * 2), max(1, c.height * 2)))
        if (lab['file'], part.get('page', 1)) in upside: c = c.rotate(180)
        c.save(TMP + '/pdc_crop.png')
        psm = '6' if (part['box'][3] - part['box'][1]) > (14 if not photo else 30) else '7'   # a box of two or more lines is read as a block
        return subprocess.run(['tesseract', TMP + '/pdc_crop.png', '-', '--psm', psm], capture_output=True, text=True).stdout
    def read(doc_id, part):
        """Returns (kind, text read) for one place."""
        lab = labels[doc_id]; path = attachment(lab['file'], lab['attachment']) if lab.get('attachment') else os.path.join(docs_dir, lab['file'])
        ext = os.path.splitext(path)[1].lower(); treated = lab.get('rendering') in ('scanned', 'faxed', 'phone_photo')
        if part.get('cell') and ext == '.xlsx':
            import openpyxl
            wb = held(('xlsx', path), lambda: openpyxl.load_workbook(path)); c = wb[part['sheet']][part['cell']]; v = c.value
            return 'exact', (v.strftime('%m/%d/%Y') if hasattr(v, 'strftime') else display_number(v, str(c.number_format)) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))
        if part.get('cell') and ext == '.csv':
            rows = held(('csv', path), lambda: list(csv.reader(open(path, encoding='utf-8')))); col = ord(part['cell'][0]) - 65; r = int(part['cell'][1:]) - 1
            return 'exact', rows[r][col] if r < len(rows) and col < len(rows[r]) else ''
        if part.get('line'):
            lines = held(('eml', path), lambda: open(path, 'rb').read().decode('ascii').split('\r\n')); return 'exact', lines[part['line'] - 1]
        if part.get('paragraph'):
            import docx
            ps = held(('docx', path), lambda: docx.Document(path).paragraphs); return 'exact', ps[part['paragraph'] - 1].text
        if part.get('box') and ext == '.pdf' and not treated:
            words = held(('words', path), lambda: pdf_words(path)).get(part['page'], [])
            x0, y0, x1, y1 = part['box']
            inside = [w for (wx0, wy0, wx1, wy1, w) in words if wx0 >= x0 - 3 and wx1 <= x1 + 3 and wy0 >= y0 - 3 and wy1 <= y1 + 3]
            return 'exact', ' '.join(inside)
        if treated or ext in ('.jpg', '.jpeg', '.png'):
            return 'ocr', ocr_page(path, part.get('page', 1), ext in ('.jpg', '.jpeg', '.png'))
        return 'none', ''
    hand = {(l['document_id'], f.get('page'), tuple(f['box'])) for l in labels.values() for f in l['fields'] if f.get('handwritten') and f.get('box')}
    upside = {(l['file'], pg['page']) for l in labels.values() for pg in l['pages'] if pg.get('orientation') == 180}   # pages scanned upside down
    def check(doc_id, part, where):
        raw = part.get('raw')
        if raw is None: return
        if part.get('box') and (doc_id, part.get('page'), tuple(part['box'])) in hand:
            # handwriting has no reliable text layer: read it as an extractor would, by OCR of its region
            region = ocr_region(doc_id, part); a, b = norm(raw).lower(), norm(region).lower()
            if a and (a in b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.6): out['confirmed_handwriting'] += 1
            else: out['unreadable_handwriting'] += 1; problems.append(('warning', where, f'{doc_id}: handwriting reads {norm(region)[:40]!r}, payload says {raw!r}'))
            return
        kind, got = read(doc_id, part)
        if kind == 'exact':
            masked = len(raw) == 4 and raw.isdigit()
            if norm(raw) in norm(got) or norm(raw).replace(' ', '') in norm(got).replace(' ', '') or (masked and raw in got): out['confirmed'] += 1
            else: out['mismatch'] += 1; problems.append(('error', where, f'{doc_id} reads {norm(got)[:60]!r}, payload says {raw!r}'))
        elif kind == 'ocr':
            a, b = norm(raw).translate(OCR_SAME), norm(got).translate(OCR_SAME)
            if a and a in b: out['confirmed_ocr'] += 1
            else:
                best = max((difflib.SequenceMatcher(None, a, b[i:i + len(a)]).ratio() for i in range(0, max(1, len(b) - len(a) + 1), max(1, len(a) // 3))), default=0)
                if best >= 0.75: out['confirmed_ocr'] += 1
                else:
                    region = ocr_region(doc_id, part)   # a boxed value that whole-page OCR drops, read from its own region
                    r_ = norm(region).translate(OCR_SAME)
                    if a and (a in r_ or difflib.SequenceMatcher(None, a, r_).ratio() >= 0.75): out['confirmed_ocr_region'] += 1
                    else: out['unreadable_ocr'] += 1; problems.append(('warning', where, f'{doc_id} page {part.get("page", 1)}: OCR does not find {raw!r}'))
        else: out['no_location'] += 1; problems.append(('error', where, f'{doc_id}: no place to read'))
    def walk(o, path=''):
        if isinstance(o, dict):
            if 'status' in o and 'value' in o:
                s = o.get('source') or {}
                if o['status'] != 'stated' or s.get('source_class') not in ('document', 'derived'): return
                if s.get('source_class') == 'document' and (s.get('box') or s.get('cell') or s.get('line') or s.get('paragraph')): check(s['document_id'], dict(s, raw=o.get('raw')), path)
                for pt in s.get('parts', []): check(pt['document_id'], pt, path + ' part')
                return
            for k, v in o.items(): walk(v, f'{path}.{k}')
        elif isinstance(o, list):
            for i, v in enumerate(o): walk(v, f'{path}[{i}]')
    walk(p)
    return out, problems

if __name__ == '__main__':
    folder = sys.argv[1].rstrip('/'); out, problems = run(folder)
    if os.path.exists(f'{folder}/expected/first/payload.json'):
        # a revised audit also holds the first audit's payload, checked against the same documents
        o1, p1 = run(folder, 'first/'); out.update({f'first_{k}': v for k, v in o1.items()}); problems += [(l, 'first:' + w, m) for l, w, m in p1]
    json.dump({'counts': dict(out), 'problems': [{'level': l, 'where': re.sub(r'\[\d+\]', '[]', w), 'message': m} for l, w, m in problems]}, open(f'{folder}/labels/payload_check.json', 'w'), indent=1)
    print(dict(out))
    for lvl, where, msg in problems[:30]: print(lvl.upper(), re.sub(r'\[\d+\]', '[]', where), msg)
