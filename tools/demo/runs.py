"""The runs of the demonstration.

A run is a folder, runs/<item id>/, made when a case is loaded. It holds a copy of the payload (the input), and whatever each step wrote: the audit result, the result after the
auditor's decisions, and the three matching files. The case library is never changed, so a reset is the deletion of the folder. A payload that is uploaded gets a run of its own,
runs/upload-<n>/, and no key.

The audit engine runs in its own process, as it does everywhere else, under its guard: it opens the payload in the run folder and the reference pack, and nothing else.
"""
import os, sys, json, shutil, subprocess, datetime as dt
from jsonschema import Draft202012Validator
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); TOOLS = os.path.join(ROOT, 'tools')
sys.path[:0] = [TOOLS, os.path.join(TOOLS, 'engine')]
from demo import library as LIB
RUNS = os.environ.get('DEMO_RUNS') or os.path.join(ROOT, 'runs')
ORDER = ['audit', 'hitl', 'mdm']


class RunError(Exception):
    def __init__(self, message, status=400): super().__init__(message); self.status = status


def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def run_dir(rid): return os.path.join(RUNS, rid)
def _read(path): return json.load(open(path)) if os.path.exists(path) else None
def _write(path, doc): os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(doc, open(path, 'w'), indent=1)


def state(rid):
    return _read(os.path.join(run_dir(rid), 'state.json'))


def _save(rid, st): _write(os.path.join(run_dir(rid), 'state.json'), st)


def item_of(rid):
    """The library item behind a run, or None for an uploaded payload."""
    return LIB.get(rid)


def kind_of(rid):
    it = item_of(rid)
    if it: return it.kind
    st = state(rid)
    if not st: raise RunError('no such run', 404)
    return st['kind']


def start(rid):
    """Makes the run folder for a library item, if it has none. The payload is copied, so the run owns its input."""
    it = LIB.get(rid)
    if it is None: raise RunError(f'{rid} is not a case in the library', 404)
    if state(rid): return state(rid)
    d = run_dir(rid); os.makedirs(os.path.join(d, 'expected'), exist_ok=True)
    shutil.copy(it.payload_path, os.path.join(d, 'application.json' if it.kind == 'application' else os.path.join('expected', 'payload.json')))
    if it.kind == 'audit' and os.path.exists(it.profile_path): shutil.copy(it.profile_path, os.path.join(d, 'profile.json'))
    st = {'id': rid, 'source': 'library', 'kind': it.kind, 'created': now(), 'steps': {}, 'revealed': False}
    _save(rid, st); return st


def upload(doc):
    """A payload from outside. It is checked against the payload schema, and it gets a run of its own with no key and no answer sheet."""
    if not isinstance(doc, dict) or 'policy' not in doc or 'header' not in doc: raise RunError('This is not a payload: it has no header and no policy section')
    kind = 'application' if (doc['header'].get('stage') == 'application') else 'audit'
    if kind == 'audit':
        schema = json.load(open(os.path.join(ROOT, 'schemas', 'premium_audit.payload.v0.4.schema.json')))
        errs = [f"{'/'.join(str(p) for p in e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(doc)]
        if errs: raise RunError('The payload does not match the payload schema:\n' + '\n'.join(errs[:12]))
    n = 1
    while os.path.exists(run_dir(f'upload-{n}')): n += 1
    rid = f'upload-{n}'; d = run_dir(rid)
    _write(os.path.join(d, 'application.json' if kind == 'application' else os.path.join('expected', 'payload.json')), doc)
    ni = doc['policy']['named_insureds'][0]
    st = {'id': rid, 'source': 'upload', 'kind': kind, 'created': now(), 'steps': {}, 'revealed': False, 'insured': (ni.get('name') or {}).get('value')}
    _save(rid, st); return st


def payload_path(rid):
    d = run_dir(rid)
    return os.path.join(d, 'application.json') if kind_of(rid) == 'application' else os.path.join(d, 'expected', 'payload.json')


def reset(rid):
    """Deletes the run. A library case can be loaded and run again. An uploaded payload is gone."""
    if os.path.isdir(run_dir(rid)): shutil.rmtree(run_dir(rid))


def reset_all():
    if os.path.isdir(RUNS): shutil.rmtree(RUNS)


def listing():
    out = {}
    if os.path.isdir(RUNS):
        for n in sorted(os.listdir(RUNS)):
            st = state(n)
            if st: out[n] = st
    return out


def _engine(rid, extra=(), out=None):
    cmd = [sys.executable, os.path.join(TOOLS, 'run_engine.py'), run_dir(rid), *extra] + (['--out', out] if out else [])
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    if r.returncode: raise RunError('The audit engine stopped:\n' + (r.stderr or r.stdout)[-1500:], 500)
    return r.stdout.strip()


def _drop(rid, *names):
    for n in names:
        p = os.path.join(run_dir(rid), 'engine', n)
        if os.path.exists(p): os.remove(p)


def audit(rid):
    """Step 1: the audit engine on the payload. A new audit clears whatever followed the old one."""
    if kind_of(rid) != 'audit': raise RunError('An application has no audit')
    if not state(rid): start(rid)
    _drop(rid, 'result.json', 'hitl_result.json', 'mdm_request.json', 'mdm_response.json', 'party_intelligence.json'); st = state(rid); st['steps'] = {}
    line = _engine(rid); st['steps']['audit'] = {'at': now(), 'line': line}; _save(rid, st); return st


def sheet_decisions(rid):
    it = item_of(rid)
    return json.load(open(it.sheet_path))['decisions'] if it and it.has_sheet else []


def hitl(rid, count=None, decisions=None):
    """Step 2: an auditor's decisions on the review items. decisions are those given, or the first count of the case's answer sheet (all of it when count is not given)."""
    st = state(rid)
    if not st or 'audit' not in st['steps']: raise RunError('Run the audit first')
    if decisions is None:
        sheet = sheet_decisions(rid)
        if not sheet: raise RunError('This case has no answer sheet. Give the decisions')
        decisions = sheet if count is None else sheet[:int(count)]
    if not decisions: raise RunError('No decisions to apply')
    schema = json.load(open(os.path.join(ROOT, 'schemas', 'hitl.decisions.v0.1.schema.json')))
    errs = [f"{'/'.join(str(p) for p in e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors({'decisions': decisions})]
    if errs: raise RunError('The decisions are not valid:\n' + '\n'.join(errs[:8]))
    d = run_dir(rid); _write(os.path.join(d, 'decisions.json'), {'decisions': decisions})
    it = item_of(rid); extra = ['--decisions', os.path.join(d, 'decisions.json')] + (['--labels', it.labels_path] if it else [])
    tmp = os.path.join(d, 'engine', 'hitl'); _engine(rid, extra, tmp)
    os.replace(os.path.join(tmp, 'result.json'), os.path.join(d, 'engine', 'hitl_result.json')); os.rmdir(tmp)
    _drop(rid, 'mdm_request.json', 'mdm_response.json', 'party_intelligence.json')
    st['steps'].pop('mdm', None); st['steps']['hitl'] = {'at': now(), 'applied': len(decisions), 'of': len(sheet_decisions(rid)) or None}; _save(rid, st); return st


def _kind_of_item(iid):
    return 'date' if iid.startswith('RV-DATE-') else 'conflict' if iid.startswith('RV-CONFLICT-') else 'confirm'
ALLOWED = {'date': ['assign_period', 'confirm', 'decline'], 'conflict': ['resolve_conflict', 'confirm', 'decline'], 'confirm': ['confirm', 'decline']}


def _ids(rid, ds):
    """Review items of undated records are named by document id. An answer sheet names them by the case's own key for the document. This gives the document id, as the engine reads it."""
    import run_engine
    it = item_of(rid); return run_engine.translate(run_dir(rid), ds, it.labels_path if it else None)


def decisions_of(rid):
    return _ids(rid, (_read(os.path.join(run_dir(rid), 'decisions.json')) or {}).get('decisions', []))


def sheet_engine(rid): return _ids(rid, sheet_decisions(rid))


def _item_context(kind, iid, p):
    """What the auditor needs to see to decide the item: the undated record, or the two statements that disagree."""
    if kind == 'date':
        doc = iid[len('RV-DATE-'):]; rec = next((r for r in p['records']['received'] if r['document_id'] == doc), None)
        return {'document_id': doc, 'record_type': rec and rec.get('record_type'), 'title': rec and rec.get('title'), 'policy_period': {'from': p['policy']['period']['effective_date']['value'], 'to': p['policy']['period']['expiration_date']['value']}}
    if kind == 'conflict':
        subject, attribute = iid[len('RV-CONFLICT-'):].rsplit('-', 1)[0].rsplit('-', 1)
        t = next((t for t in p['timelines'] if t['subject'] == subject and t['attribute'] == attribute), None)
        if not t or not t.get('conflicts'): return {}
        st = t['statements']; pair = sorted(t['conflicts'][0]['statements'], key=lambda i: ((st[i].get('valid') or {}).get('as_of') or ''))
        say = lambda i: {'value': st[i]['value'], 'as_of': (st[i].get('valid') or {}).get('as_of'), 'document_id': (st[i].get('source') or {}).get('document_id')}
        return {'subject': subject, 'attribute': attribute, 'earlier': say(pair[0]), 'later': say(pair[-1]), 'reason': t['conflicts'][0]['reason']}
    return {}


def review(rid):
    """The review items of the audit, each with what the auditor may decide, the context to decide it, the answer sheet's suggestion, and the decision taken so far."""
    st = state(rid); res = _read(os.path.join(run_dir(rid), 'engine', 'result.json'))
    if not st or res is None: raise RunError('Run the audit first')
    p = json.load(open(payload_path(rid))); done = {d['item_id']: d for d in decisions_of(rid)}; sheet = {d['item_id']: d for d in sheet_engine(rid)}
    items = []
    for it in res['outcome'].get('review_items', []):
        iid = it['item_id']; kind = _kind_of_item(iid)
        items.append({**it, 'kind': kind, 'allowed': ALLOWED[kind], 'context': _item_context(kind, iid, p), 'sheet': sheet.get(iid), 'decision': done.get(iid)})
    after = _read(os.path.join(run_dir(rid), 'engine', 'hitl_result.json')); effect = None
    if after:
        pr = lambda r: r['premium']['final_premium']
        effect = {'outcome_before': res['outcome']['code'], 'outcome_after': after['outcome']['code'], 'premium_before': pr(res), 'premium_after': pr(after), 'findings_before': len(res['findings']), 'findings_after': len(after['findings']),
                  'items_left': [i['item_id'] for i in after['outcome'].get('review_items', [])], 'records_requests_before': len(res['records_requests']), 'records_requests_after': len(after['records_requests'])}
    return {'items': items, 'applied': len(done), 'has_sheet': bool(sheet), 'effect': effect, 'default_date': dt.date.today().isoformat()}


def _check_decisions(rid, decisions):
    res = _read(os.path.join(run_dir(rid), 'engine', 'result.json')); items = {i['item_id']: _kind_of_item(i['item_id']) for i in res['outcome'].get('review_items', [])}
    for d in decisions:
        k = items.get(d['item_id'])
        if k is None: raise RunError(f"{d['item_id']} is not a review item of this audit. The items are {', '.join(sorted(items)) or 'none'}")
        if d['decision'] not in ALLOWED[k]: raise RunError(f"{d['item_id']} cannot be answered with {d['decision']}. It can be answered with {' or '.join(ALLOWED[k])}")
        if d['decision'] == 'assign_period' and d['period']['from'] > d['period']['to']: raise RunError('The period ends before it starts')


def decide(rid, decision):
    """One decision of the auditor: it replaces an earlier decision on the same item and the engine runs again with every decision taken so far."""
    st = state(rid)
    if not st or 'audit' not in st['steps']: raise RunError('Run the audit first')
    _check_decisions(rid, [decision]); kept = [d for d in decisions_of(rid) if d['item_id'] != decision['item_id']]
    return hitl(rid, decisions=kept + [decision])


def undo(rid, item_id=None):
    """Takes back the decision on an item, or the last one. With none left the audit is as the engine first produced it."""
    cur = decisions_of(rid)
    if not cur: raise RunError('No decision to take back')
    rest = [d for d in cur if d['item_id'] != item_id] if item_id else cur[:-1]
    if len(rest) == len(cur): raise RunError(f'No decision on {item_id}')
    if rest: return hitl(rid, decisions=rest)
    st = state(rid); _drop(rid, 'hitl_result.json', 'mdm_request.json', 'mdm_response.json', 'party_intelligence.json')
    p = os.path.join(run_dir(rid), 'decisions.json')
    if os.path.exists(p): os.remove(p)
    st['steps'].pop('hitl', None); st['steps'].pop('mdm', None); _save(rid, st); return st


def hitl_from_sheet(rid, everything=False):
    """The answer sheet plays the auditor: the next of its decisions that has not been taken yet, or all of them."""
    sheet = sheet_engine(rid)
    if not sheet: raise RunError('This case has no answer sheet')
    done = {d['item_id'] for d in decisions_of(rid)}; todo = [d for d in sheet if d['item_id'] not in done]
    if not todo: raise RunError('Every decision on the answer sheet has been taken')
    add = todo if everything else todo[:1]
    return hitl(rid, decisions=decisions_of(rid) + add)


def audit_result(rid):
    """The audit result the later steps read: the one after the auditor's decisions when there is one."""
    d = os.path.join(run_dir(rid), 'engine')
    return _read(os.path.join(d, 'hitl_result.json')) or _read(os.path.join(d, 'result.json'))


def mdm(rid):
    """Steps 3 and 4: the MDM request from the payload, the matching service's response, and party intelligence. The carrier's memory is what the earlier items in the library left."""
    import run_pipeline as RP
    st = state(rid)
    if not st: raise RunError('Load the case first')
    kind = kind_of(rid); res = None
    if kind == 'audit':
        res = audit_result(rid)
        if res is None: raise RunError('Run the audit first')
    p = json.load(open(payload_path(rid)))
    try:
        when = RP.received(p, res); it = item_of(rid)
        known, seen = RP.memory_before(it.folder if it else None, when)
        req, resp, intel, bad, _, _ = RP.match_item(p, res, known, seen, when)
    except (KeyError, TypeError, IndexError, ValueError) as e:
        if st['source'] != 'upload': raise
        raise RunError(f'Matching could not read this payload: {type(e).__name__} {e}. Matching reads the policy, the records (including records.other_parties) and the officers, so a payload with those parts left out cannot be matched.')
    for name, doc in (('mdm_request', req), ('mdm_response', resp), ('party_intelligence', intel)): _write(os.path.join(run_dir(rid), 'engine', name + '.json'), doc)
    st['steps']['mdm'] = {'at': now(), 'flags': len(intel['flags']), 'evidence_paths_not_found': len(bad)}; _save(rid, st); return st


def reveal(rid):
    """The presenter shows the answer key. It was never an input of any step."""
    st = state(rid)
    if not st: raise RunError('Load the case first')
    if st['source'] != 'library': raise RunError('An uploaded payload has no answer key')
    st['revealed'] = True; _save(rid, st); return st


def hide(rid):
    st = state(rid)
    if st: st['revealed'] = False; _save(rid, st)
    return st


def effective_payload(rid):
    """The payload as the engine reads it after the auditor's decisions: a period assigned to a record with no date is on every fact of that record. The file in the run is not changed."""
    from types import SimpleNamespace
    import run_engine
    from engine.run import apply_decisions
    p = json.load(open(payload_path(rid))); st = state(rid); dec = _read(os.path.join(run_dir(rid), 'decisions.json'))
    if not st or not dec or 'hitl' not in st['steps']: return p
    it = item_of(rid)
    apply_decisions(SimpleNamespace(p=p), run_engine.translate(run_dir(rid), dec['decisions'], it.labels_path if it else None))
    return p


def artifact(rid, name):
    return _read(os.path.join(run_dir(rid), 'engine', name + '.json'))


def key(rid):
    st = state(rid)
    if not st or not st['revealed']: raise RunError('The answer key is hidden until it is revealed', 403)
    it = item_of(rid)
    if it.kind == 'audit': return {'result': _read(it.key_result_path), 'after_hitl': _read(it.key_after_hitl_path) if os.path.exists(it.key_after_hitl_path) else None,
                                   'mdm_request': it.key_matching('mdm_request'), 'mdm_response': it.key_matching('mdm_response'), 'party_intelligence': it.key_matching('party_intelligence')}
    return {'mdm_request': it.key_matching('mdm_request'), 'mdm_response': it.key_matching('mdm_response'), 'party_intelligence': it.key_matching('party_intelligence')}


def compare(rid, stage):
    """The engine's output against the answer key: the audit, the audit after the decisions, or the matching steps. Open differences are the ones nothing explains. An accepted
    difference carries the note written for it, and the kind of note: input_gap or design_choice."""
    import compare_to_key as C, compare_matching as CM
    st = state(rid)
    if not st or not st['revealed']: raise RunError('The answer key is hidden until it is revealed', 403)
    it = item_of(rid); d = os.path.join(run_dir(rid), 'engine')
    if stage in ('audit', 'hitl'):
        eng = os.path.join(d, 'result.json' if stage == 'audit' else 'hitl_result.json')
        keyp = it.key_result_path if stage == 'audit' else it.key_after_hitl_path
        if not os.path.exists(eng): raise RunError('That step has not been run')
        if not os.path.exists(keyp): raise RunError('The library has no key for the state after the decisions. Run python tools/demo/prepare.py')
        rows = C.compare_paths(keyp, eng, it.labels_path, it.code)
        rules = {'key': len(json.load(open(keyp))['trace']), 'engine': len(json.load(open(eng))['trace'])}
        follows = None
        if stage == 'hitl':
            norm = lambda ds: sorted(json.dumps({k: d.get(k) for k in ('item_id', 'decision', 'period', 'use')}, sort_keys=True) for d in ds)
            follows = norm(decisions_of(rid)) == norm(sheet_engine(rid))
        return {'stage': stage, 'follows_sheet': follows, 'rows': rows, 'open': len([r for r in rows if not r['accepted']]), 'accepted': len([r for r in rows if r['accepted']]), 'rules_ran': rules}
    req, resp, intel = (artifact(rid, n) for n in ('mdm_request', 'mdm_response', 'party_intelligence'))
    if req is None: raise RunError('That step has not been run')
    res = audit_result(rid) if it.kind == 'audit' else None
    audit_rows = C.compare_paths(it.key_result_path, os.path.join(d, 'result.json'), it.labels_path, it.code) if res is not None else None
    key = {n: it.key_matching(n) for n in ('mdm_request', 'mdm_response', 'party_intelligence')}
    open_, accepted = CM.differences(it.folder, res, req, resp, intel, key=key, audit_rows=audit_rows)
    return {'stage': 'mdm', 'open_differences': open_, 'accepted_differences': accepted, 'open': len(open_), 'accepted': len(accepted)}
