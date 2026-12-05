"""The demonstration server.

python tools/demo/serve.py            starts it on http://127.0.0.1:8080

It serves the case library (read-only) and runs the pipeline steps on request. The answer key is behind a reveal: no endpoint returns it, or a comparison with it, until the presenter
has revealed it for that run. Nothing in this module is an input of the audit engine, the matching service or party intelligence."""
import os, sys, json
from urllib.parse import urlencode
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.gzip import GZipMiddleware
from demo import library as LIB, runs as RUNS, definitions as DEFS, docs as DOCS, rules as RULES, refdata as REF

app = FastAPI(title='Premium audit demonstration')
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.exception_handler(RUNS.RunError)
def run_error(request: Request, e: RUNS.RunError): return JSONResponse({'error': str(e)}, status_code=e.status)


def item(item_id):
    it = LIB.get(item_id)
    if it is None: raise HTTPException(404, f'{item_id} is not a case in the library')
    return it


def run_status(rid):
    st = RUNS.state(rid)
    if st is None: return None
    d = os.path.join(RUNS.run_dir(rid), 'engine')
    return {**st, 'artifacts': sorted(f[:-5] for f in os.listdir(d)) if os.path.isdir(d) else []}


# ------------------------------------------------------------------ the library
@app.get('/api/cases')
def cases():
    runs = RUNS.listing()
    return [{**i.summary(), 'run': bool(runs.get(i.id))} for i in LIB.items()]


@app.get('/api/cases/{item_id}')
def case(item_id: str):
    it = item(item_id)
    return {**it.summary(), 'steps': ['audit', 'hitl', 'mdm'] if it.kind == 'audit' and it.has_sheet else ['audit', 'mdm'] if it.kind == 'audit' else ['mdm'],
            'sheet_size': len(RUNS.sheet_decisions(item_id)), 'run': run_status(item_id)}


@app.get('/api/cases/{item_id}/payload')
def case_payload(item_id: str): return JSONResponse(item(item_id).payload())


@app.get('/api/cases/{item_id}/documents')
def case_documents(item_id: str): return item(item_id).documents()


@app.exception_handler(DOCS.DocError)
def doc_error(request: Request, e: DOCS.DocError): return JSONResponse({'error': str(e)}, status_code=e.status)


@app.get('/api/cases/{item_id}/documents/{document_id}/file')
def case_document_file(item_id: str, document_id: str):
    """The document itself. An attachment is taken out of the email that carries it."""
    it = item(item_id); d = DOCS.find(it, document_id); data, name, kind = DOCS.content(it, d)
    return Response(data, media_type=DOCS.MIME.get(kind, 'application/octet-stream'), headers={'Content-Disposition': f'inline; filename="{name.encode("ascii", "replace").decode()}"'})


@app.get('/api/cases/{item_id}/documents/{document_id}/info')
def case_document_info(item_id: str, document_id: str): return DOCS.info(item(item_id), document_id)


@app.get('/api/cases/{item_id}/documents/{document_id}/page/{page}.png')
def case_document_page(item_id: str, document_id: str, page: int, dpi: int = 110):
    return Response(DOCS.page_png(item(item_id), document_id, page, max(50, min(dpi, 200))), media_type='image/png', headers={'Cache-Control': 'max-age=3600'})


@app.get('/api/cases/{item_id}/documents/{document_id}/sheet')
def case_document_sheet(item_id: str, document_id: str, sheet: str = None, cells: str = '', all: bool = False):
    return DOCS.grid(item(item_id), document_id, sheet, [c for c in cells.split(',') if c], everything=all)


@app.get('/api/cases/{item_id}/documents/{document_id}/text')
def case_document_text(item_id: str, document_id: str): return DOCS.text(item(item_id), document_id)


@app.get('/api/documents')
def documents_library(): return DOCS.library(LIB.items())


@app.get('/api/cases/{item_id}/sheet')
def case_sheet(item_id: str):
    """The answer sheet that plays the auditor. It is shown to the presenter before it is applied. It is no input of the audit."""
    item(item_id); return RUNS.sheet_decisions(item_id)


@app.get('/api/definitions')
def definitions(): return JSONResponse(DEFS.get())


@app.get('/api/rules')
def rules_index(): return RULES.index()


@app.get('/api/rules/{rule_id}')
def rule_record(rule_id: str):
    r = RULES.record(rule_id)
    if r is None: raise HTTPException(404, 'no such rule')
    return r


# ------------------------------------------------------------------ the documents of the method and of the engine, as Markdown
# slug: (title, file, area). The area is where the page is shown: the documentation, or the guide of the rules or of the reference data.
PAGES = {'demonstration': ('Running this demonstration', 'docs/demonstration.md', 'docs'), 'engine-architecture': ('Working of the engine', 'docs/engine-architecture.md', 'docs'),
         'end-to-end-run': ('End-to-end run on every case', 'docs/end-to-end-run.md', 'docs'), 'coverage-matrix': ('Coverage of the rules in the manual', 'docs/premium-audit-coverage-matrix.md', 'docs'),
         'rules-guide': ('Rule records', 'reference/rules/README.md', 'rules'), 'rules-expressions': ('The expression language of a rule', 'reference/rules/EXPRESSIONS.md', 'rules'),
         'data-pack': ('The reference pack', 'reference/README.md', 'data')}


@app.get('/api/data')
def data_tables(): return REF.listing()


@app.get('/api/data/{name}')
def data_table(name: str):
    t = REF.table(name)
    if t is None: raise HTTPException(404, 'no such reference table')
    return t


@app.get('/api/pages')
def pages(): return [{'slug': k, 'title': v[0], 'area': v[2]} for k, v in PAGES.items()]


@app.get('/api/tables')
def tables(): return sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(LIB.ROOT, 'reference', 'data')) if f.endswith('.md') and f != 'README.md')


@app.get('/api/pages/{slug}')
def page(slug: str):
    if slug.startswith('table-'):
        name = slug[6:]; path = os.path.join(LIB.ROOT, 'reference', 'data', os.path.basename(name) + '.md'); title = f'Reference table {name}'
    elif slug in PAGES: title, rel = PAGES[slug][:2]; path = os.path.join(LIB.ROOT, rel)
    else: raise HTTPException(404, 'no such page')
    if not os.path.isfile(path): raise HTTPException(404, 'no such page')
    return {'slug': slug, 'title': title, 'markdown': open(path).read()}


# ------------------------------------------------------------------ the method page: its data is built by site/build.py into dist/, and the sections are drawn by js/method.js
@app.get('/api/method')
def method_data():
    path = os.path.join(LIB.ROOT, 'dist', 'method-data.json')
    if not os.path.isfile(path): raise HTTPException(404, 'The method data is not built yet. Run python tools/demo/prepare.py')
    return FileResponse(path, media_type='application/json')


@app.get('/method')
def method_page(): return RedirectResponse('/#/method', status_code=307)


# links to the pages the shell replaced still work
@app.get('/docs.html')
def old_docs_page(): return RedirectResponse('/#/help', status_code=307)


@app.get('/viewer.html')
def old_viewer_page(request: Request):
    q = dict(request.query_params); case, doc = q.pop('case', ''), q.pop('doc', '')
    return RedirectResponse(f'/#/cases/{case}/doc/{doc}' + ('?' + urlencode(q) if q else ''), status_code=307)


# ------------------------------------------------------------------ runs
@app.get('/api/runs')
def runs(): return {rid: run_status(rid) for rid in RUNS.listing()}


@app.get('/api/runs/{rid}')
def run_get(rid: str):
    st = run_status(rid)
    if st is None: raise HTTPException(404, 'no such run')
    return st


@app.post('/api/runs/upload')
async def run_upload(request: Request):
    return run_status(RUNS.upload(await request.json())['id'])


@app.post('/api/runs/{rid}/start')
def run_start(rid: str): RUNS.start(rid); return run_status(rid)


@app.post('/api/runs/{rid}/audit')
def run_audit(rid: str): RUNS.audit(rid); return run_status(rid)


@app.post('/api/runs/{rid}/hitl')
async def run_hitl(rid: str, request: Request):
    body = await request.json() if (await request.body()) else {}
    RUNS.hitl(rid, count=body.get('count'), decisions=body.get('decisions')); return run_status(rid)


@app.get('/api/runs/{rid}/review')
def run_review(rid: str): return JSONResponse(RUNS.review(rid))


@app.post('/api/runs/{rid}/hitl/decide')
async def run_decide(rid: str, request: Request): RUNS.decide(rid, await request.json()); return run_status(rid)


@app.post('/api/runs/{rid}/hitl/undo')
async def run_undo(rid: str, request: Request):
    body = await request.json() if (await request.body()) else {}
    RUNS.undo(rid, body.get('item_id')); return run_status(rid)


@app.post('/api/runs/{rid}/hitl/sheet')
async def run_sheet(rid: str, request: Request):
    body = await request.json() if (await request.body()) else {}
    RUNS.hitl_from_sheet(rid, bool(body.get('all'))); return run_status(rid)


@app.post('/api/runs/{rid}/mdm')
def run_mdm(rid: str): RUNS.mdm(rid); return run_status(rid)


@app.post('/api/runs/{rid}/reveal')
def run_reveal(rid: str): RUNS.reveal(rid); return run_status(rid)


@app.post('/api/runs/{rid}/hide')
def run_hide(rid: str): RUNS.hide(rid); return run_status(rid)


@app.delete('/api/runs/{rid}')
def run_reset(rid: str): RUNS.reset(rid); return {'reset': rid}


@app.delete('/api/runs')
def run_reset_all(): RUNS.reset_all(); return {'reset': 'all'}


@app.get('/api/runs/{rid}/payload')
def run_payload(rid: str):
    if RUNS.state(rid) is None: raise HTTPException(404, 'no such run')
    return FileResponse(RUNS.payload_path(rid), media_type='application/json')


@app.get('/api/runs/{rid}/payload/effective')
def run_payload_effective(rid: str):
    if RUNS.state(rid) is None: raise HTTPException(404, 'no such run')
    return JSONResponse(RUNS.effective_payload(rid))


@app.get('/api/runs/{rid}/output/{name}')
def run_output(rid: str, name: str):
    """result, hitl_result, mdm_request, mdm_response or party_intelligence, as the steps wrote them."""
    if name not in ('result', 'hitl_result', 'mdm_request', 'mdm_response', 'party_intelligence'): raise HTTPException(404, 'no such output')
    doc = RUNS.artifact(rid, name)
    if doc is None: raise HTTPException(404, 'that step has not been run')
    return JSONResponse(doc)


@app.get('/api/runs/{rid}/key')
def run_key(rid: str): return JSONResponse(RUNS.key(rid))


@app.get('/api/runs/{rid}/compare/{stage}')
def run_compare(rid: str, stage: str):
    if stage not in ('audit', 'hitl', 'mdm'): raise HTTPException(404, 'no such comparison')
    return JSONResponse(RUNS.compare(rid, stage))


# ------------------------------------------------------------------ the page
app.mount('/', StaticFiles(directory=os.path.join(HERE, 'static'), html=True), name='static')
