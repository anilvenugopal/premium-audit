"""Validates every built case: expected payload and result against the schemas, labels against the documents present."""
import json, os, sys
from jsonschema import Draft202012Validator
root = sys.argv[1] if len(sys.argv) > 1 else '.'
ps = json.load(open(f'{root}/schemas/premium_audit.payload.v0.4.schema.json')); rs = json.load(open(f'{root}/schemas/premium_audit.result.v0.3.schema.json'))
ok = True
sys.path.insert(0, f'{root}/reference')
from loader import ReferencePack
pe_ = ReferencePack(f'{root}/reference').validate()
print('reference pack problems', len(pe_)); [print('  ', e) for e in pe_]
ok &= not pe_


def document_text(path):
    """Text of a document as an extractor would see it, for the wording and date checks."""
    import subprocess, openpyxl
    if path.endswith('.pdf'): return subprocess.run(['pdftotext', path, '-'], capture_output=True).stdout.decode(errors='ignore')
    if path.endswith('.xlsx'): return ' '.join(str(c.value) for ws in openpyxl.load_workbook(path) for r in ws.iter_rows() for c in r if c.value is not None)
    if path.endswith('.csv'): return open(path).read()
    return ''

def wording_and_dates(root):
    """Documents must not name themselves as test material, and must carry no date after today, apart from expiry and term dates. Scanned images are checked by OCR elsewhere."""
    import re, datetime as dt
    bad = re.compile(r'\b(synthetic|dummy|sample|fake|test data|lorem|placeholder|generated)\b', re.I)
    future = re.compile(r'\b(\d{1,2})/(\d{1,2})/(20\d\d)\b|\b(20\d\d)-(\d\d)-(\d\d)\b')
    today = dt.date(2026, 12, 4); problems = []      # the date of the newest case: its audit was completed on 2 December 2026
    for c in json.load(open(f'{root}/cases/manifest.json'))['cases']:
        if c['status'] != 'built': continue
        d = f"{root}/cases/{c['folder']}/documents"
        sched = json.load(open(f"{root}/cases/{c['folder']}/spec.json"))['policy']['expiration']      # the scheduled end of a policy may lie after the audit, as for a policy cancelled in its term
        for f in sorted(os.listdir(d)):
            t = document_text(os.path.join(d, f))
            if bad.search(f) or bad.search(t): problems.append(f"{c['case']} {f}: wording")
            for m_ in future.finditer(t):
                try: dd = dt.date(int(m_[3]), int(m_[1]), int(m_[2])) if m_[3] else dt.date(int(m_[4]), int(m_[5]), int(m_[6]))
                except ValueError: continue
                line_ = t[t.rfind('\n', 0, m_.start()) + 1: t.find('\n', m_.end()) if t.find('\n', m_.end()) >= 0 else len(t)]
                near_ = t[max(0, m_.start() - 80): m_.end() + 80]   # text extraction can put a label before or after its value
                if re.search(r'(?i)expir|\bexp\b|term|through|valid|until', line_ + ' ' + near_): continue   # an expiry or term may run past the audit
                if dd > today and dd.isoformat() != sched: problems.append(f"{c['case']} {f}: date {m_[0]} after today"); break
    return problems

for c in json.load(open(f'{root}/cases/manifest.json'))['cases']:
    if c['status'] not in ('built',): continue
    d = f"{root}/cases/{c['folder']}"
    pe = list(Draft202012Validator(ps).iter_errors(json.load(open(f'{d}/expected/payload.json'))))
    re_ = list(Draft202012Validator(rs).iter_errors(json.load(open(f'{d}/expected/result.json'))))
    labs = json.load(open(f'{d}/labels/documents.json'))['labels']
    missing = [l['file'] for l in labs if not os.path.exists(f"{d}/documents/{l['file']}")]
    dfile = f'{d}/labels/defects.json'; n_def = len(json.load(open(dfile))['defects']) if os.path.exists(dfile) else 'register in result'
    link = ''
    if os.path.exists(f'{d}/expected/first/result.json'):
        # A revised audit carries the first audit too. Both must validate, and the revision must point to the first run.
        fr = json.load(open(f'{d}/expected/first/result.json')); rv = json.load(open(f'{d}/expected/result.json'))
        pe += list(Draft202012Validator(ps).iter_errors(json.load(open(f'{d}/expected/first/payload.json')))); re_ += list(Draft202012Validator(rs).iter_errors(fr))
        linked = rv.get('lifecycle', {}).get('revised_from_run_id') == fr['header']['run']['run_id']
        link = f", revision linked to first audit: {'yes' if linked else 'NO'}"; ok &= linked
    print(c['case'], 'payload errors', len(pe), 'result errors', len(re_), 'documents', len(labs), 'missing', missing, 'defects', n_def, link)
    ok &= not (pe or re_ or missing)
found = wording_and_dates(root)
print('wording and date problems', len(found)); [print('  ', p) for p in found]

def engine_against_key(root):
    """The engine result of each case, from the payload alone, against the answer key. A difference is open unless tools/engine/accepted lists it with a reason. The engine results are
    written by tools/engine_batch.py."""
    sys.path.insert(0, f'{root}/tools'); import compare_to_key as C
    problems = []
    for c in json.load(open(f'{root}/cases/manifest.json'))['cases']:
        if c['status'] != 'built' or not c['case'].startswith('W') or int(c['case'][1:]) > 23: continue
        rows = C.compare(f"{root}/cases/{c['folder']}")
        if rows is None: problems.append(f"{c['case']}: no engine result"); continue
        problems += [f"{c['case']}: {r['path']} key {r['key']} engine {r['engine']}" for r in rows if not r['accepted']]
    return problems
found_engine = engine_against_key(root)
print('engine against key, open differences', len(found_engine)); [print('  ', p) for p in found_engine[:20]]

def pipeline_against_key(root):
    """The matching steps of the pipeline (MDM request, MDM response, party intelligence) for the 23 audits and the application, from the engine's audit results, against the expected files.
    The audit results are the ones tools/engine_batch.py wrote."""
    sys.path.insert(0, f'{root}/tools'); import run_pipeline as RP
    return [f"{r['case']}: {d}" for r in RP.run(reuse_audit=True) for d in r['differences']]
found_pipeline = pipeline_against_key(root)
print('pipeline against key, open differences', len(found_pipeline)); [print('  ', p) for p in found_pipeline[:20]]
sys.exit(0 if ok and not found and not found_engine and not found_pipeline else 1)
