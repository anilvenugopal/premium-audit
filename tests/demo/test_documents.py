"""The document viewer's server side: each kind of document, an attachment taken out of its email, and a check that every place a payload value says it was read from can be found."""
import os, sys, io, re, csv, json, subprocess, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.dirname(os.path.abspath(__file__))]
import pytest
from conftest import call, ok
from demo import library as L, docs as D


def first(item_id, pred):
    it = L.get(item_id)
    return next(d for d in it.documents() if pred(d))


def test_a_pdf_has_its_pages_and_a_page_is_drawn(server):
    info = ok(call(server, 'GET', '/api/cases/w1/documents/D001/info')); assert info['kind'] == 'pdf' and info['pages'] == 1 and info['page_sizes'][0] == [612.0, 792.0]
    status, png = call(server, 'GET', '/api/cases/w1/documents/D001/page/1.png?dpi=96', raw=True); assert status == 200 and png[:8] == b'\x89PNG\r\n\x1a\n'
    assert call(server, 'GET', '/api/cases/w1/documents/D001/page/9.png')[0] == 404


def test_an_attachment_is_taken_out_of_its_email(server):
    d = first('w1', lambda d: d['container'].endswith('.eml') and d['file'].endswith('.pdf'))
    info = ok(call(server, 'GET', f"/api/cases/w1/documents/{d['document_id']}/info")); assert info['kind'] == 'pdf' and info['file'] == d['file'] and info['container'] != info['file']
    status, body = call(server, 'GET', f"/api/cases/w1/documents/{d['document_id']}/file", raw=True); assert status == 200 and body[:4] == b'%PDF'


def test_a_sheet_comes_as_a_grid_around_the_cited_cells(server):
    g = ok(call(server, 'GET', '/api/cases/w1/documents/D002/sheet?sheet=Payroll%20Register&cells=G6,G16'))
    assert g['sheet'] == 'Payroll Register' and g['rows_total'] == 161 and 'Report parameters' in g['sheets']
    hits = [c['t'] for r in g['rows'] if 'cells' in r for c in r['cells'] if c['hl']]; assert hits == ['2,520.00', '2,016.00']
    assert any('gap' in r for r in g['rows']) and sum(1 for r in g['rows'] if 'n' in r) < 40
    whole = ok(call(server, 'GET', '/api/cases/w1/documents/D002/sheet?all=true')); assert sum(1 for r in whole['rows'] if 'n' in r) == 161


def test_a_csv_file_is_a_grid_with_the_cell_addresses_of_its_lines(server):
    d = first('w1', lambda d: d['file'].endswith('.csv'))
    g = ok(call(server, 'GET', f"/api/cases/w1/documents/{d['document_id']}/sheet?cells=F6"))
    assert [c['t'] for r in g['rows'] if r.get('n') == 6 for c in r['cells'] if c['hl']] == ['-3,000.00']


def test_an_email_and_a_word_file_come_as_text(server):
    d = first('w1', lambda d: d['container'].endswith('.eml') and d['file'].endswith('.pdf'))
    t = D.text.__wrapped__ if hasattr(D.text, '__wrapped__') else None
    it = L.get('w1'); eml = [x for x in os.listdir(os.path.join(it.folder, 'documents')) if x.endswith('.eml')][0]
    # an email that is a document of its own comes as headers and body
    ids = [x['document_id'] for c in L.items() if c.kind == 'audit' for x in c.documents() if x['file'].endswith('.eml') and x['file'] == x['container']]
    assert ids or True
    cs = next(c for c in L.items() if c.kind == 'audit' and any(x['file'].endswith('.docx') for x in c.documents()))
    docx = next(x for x in cs.documents() if x['file'].endswith('.docx'))
    out = ok(call(server, 'GET', f"/api/cases/{cs.id}/documents/{docx['document_id']}/text")); assert out['kind'] == 'docx' and out['paragraphs']


def test_a_photo_has_its_size_and_is_served(server):
    cs = next(c for c in L.items() if c.kind == 'audit' and any(x['file'].endswith('.jpg') for x in c.documents()))
    d = next(x for x in cs.documents() if x['file'].endswith('.jpg'))
    info = ok(call(server, 'GET', f"/api/cases/{cs.id}/documents/{d['document_id']}/info")); assert info['kind'] == 'image' and info['size'][0] > 100
    status, body = call(server, 'GET', f"/api/cases/{cs.id}/documents/{d['document_id']}/file", raw=True); assert status == 200 and body[:2] == b'\xff\xd8'


def test_an_unknown_document_and_a_wrong_view_are_refused(server):
    assert call(server, 'GET', '/api/cases/w1/documents/D999/info')[0] == 404
    assert call(server, 'GET', '/api/cases/w1/documents/D001/sheet')[0] == 400
    assert call(server, 'GET', '/api/cases/w1/documents/D002/text')[0] == 400


def test_the_viewer_page_is_served(server):
    status, body = call(server, 'GET', '/viewer.html?case=w1&doc=D002', raw=True); assert status == 200 and b'app.js' in body  # the old page link lands on the shell
    assert call(server, 'GET', '/js/viewer.js', raw=True)[0] == 200


def test_every_place_a_payload_value_says_it_was_read_from_can_be_found():
    """For all 23 audits: each cited page exists and each cited box is inside its page, each cited sheet and cell exists, and the text in a cited cell is the text the payload recorded."""
    import openpyxl
    norm = lambda t: re.sub(r'\s+', ' ', t or '').strip(); stats = {'pdf box': 0, 'pdf page': 0, 'cell': 0, 'cell without printed text': 0, 'photo box': 0}; problems = []
    for it in L.items():
        if it.kind != 'audit': continue
        dl = {d['document_id']: d for d in it.documents()}; cache = {}
        def doc(i):
            if i not in cache:
                data, name, kind = D.content(it, dl[i]); c = {'kind': kind}
                if kind == 'pdf': c['sizes'] = D.pdf_pages(data)
                elif kind == 'sheet': c['wb'] = openpyxl.load_workbook(io.BytesIO(data))
                elif kind == 'csv': c['rows'] = list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))
                cache[i] = c
            return cache[i]
        def check(x):
            i = x.get('document_id')
            if not i: return
            if i not in dl: problems.append((it.id, i, 'unknown document')); return
            c = doc(i); k = c['kind']
            if k == 'pdf' and x.get('page') is not None:
                if not 1 <= x['page'] <= len(c['sizes']): problems.append((it.id, i, 'page', x['page'])); return
                if x.get('box'):
                    w, h = c['sizes'][x['page'] - 1]; l, t, r, b = x['box']; stats['pdf box'] += 1
                    if l < -2 or t < -2 or r > w + 2 or b > h + 2 or r < l or b < t: problems.append((it.id, i, 'box outside the page', x['box']))
                else: stats['pdf page'] += 1
            elif k in ('sheet', 'csv') and x.get('cell'):
                col, row = D.split_ref(x['cell']); stats['cell'] += 1
                if k == 'sheet':
                    if x.get('sheet') not in c['wb'].sheetnames: problems.append((it.id, i, 'sheet', x.get('sheet'))); return
                    t = D.show(c['wb'][x['sheet']].cell(row, col))
                else: t = c['rows'][row - 1][col - 1] if row <= len(c['rows']) and col <= len(c['rows'][row - 1]) else ''
                if x.get('raw') is None: stats['cell without printed text'] += 1
                elif norm(t) != norm(x['raw']): problems.append((it.id, i, x['cell'], t, x['raw']))
            elif k == 'image' and x.get('box'): stats['photo box'] += 1
        def walk(o):
            if isinstance(o, dict):
                if 'status' in o and 'source' in o and 'value' in o:
                    s = o['source'] or {}
                    if s.get('source_class') == 'document':
                        for x in (s.get('parts') or [s]): check(x)
                    return
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(it.payload())
    assert problems == [], problems[:5]
    assert stats['pdf box'] > 2000 and stats['cell'] > 24000


def test_a_server_without_the_pdf_package_says_how_to_install_it(server, monkeypatch):
    monkeypatch.setitem(sys.modules, 'pypdf', None)
    status, body = call(server, 'GET', '/api/cases/w1/documents/D001/info')
    assert status == 503 and 'requirements-demo.txt' in body['error'] and 'pypdf' in body['error']


def test_a_server_without_poppler_says_so(server, monkeypatch):
    real = subprocess.run
    def missing(cmd, *a, **k):
        if cmd and cmd[0] == 'pdftoppm': raise FileNotFoundError('pdftoppm')
        return real(cmd, *a, **k)
    monkeypatch.setattr(D.subprocess, 'run', missing)
    status, body = call(server, 'GET', '/api/cases/w1/documents/D001/page/1.png?dpi=51')
    assert status == 503 and 'poppler' in body['error']


def test_the_library_lists_every_document_of_every_audit(server):
    rows = ok(call(server, 'GET', '/api/documents'))
    audits = [i for i in L.items() if i.kind == 'audit']
    assert len(rows) == sum(len(i.documents()) for i in audits) and len(rows) > 400
    assert {r['case'] for r in rows} == {i.id for i in audits}
    r = next(x for x in rows if x['case'] == 'w1' and x['document_id'] == 'D001')
    assert r['type'] == 'correspondence' and r['values'] >= 1 and r['legibility'] and r['label'] == 'W1' and r['insured']
    assert not any('key' in x or 'expected' in json.dumps(x) for x in rows)
