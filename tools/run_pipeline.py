"""The whole pipeline on the 24 inputs, from the payload to the party intelligence result, with no answer in it.

python tools/run_pipeline.py [--reuse-audit] [--table] [--json FILE]

For each of the 23 audits and the one application, in the order the carrier received them:

1. Audit. The payload engine reads the payload and the reference pack and writes engine/result.json. (An application has no audit.)
2. MDM request. Built from the payload alone, with the matches the carrier already holds from earlier items.
3. MDM response. The matching service answers who is who from the party master.
4. Party intelligence. Reads the request, the response, the audit result of step 1 and the flags raised before, and decides the patterns and the actions.

Each step writes its file in the engine folder of the item (engine/mdm_request.json, engine/mdm_response.json, engine/party_intelligence.json) and each is compared with the
expected file that the answer key makes (tools/matching_request.py --suite). The audit set the premium. Neither matching step changes it.

The decisions a person takes on a flag (confirm or note it) are played by a rule: a high severity flag is confirmed and any other is noted. The rule stands in for the auditor and the
underwriter, who decide in the real process, and it adds no fact.
"""
import os, sys, json, glob, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, 'engine')]
import matching_request as MQ
import mdm_service as MS
import party_intelligence as PI
from engine.guard import forbidden
import compare_matching as CM


def items():
    """(folder, payload path, is audit): every case and every application."""
    out = [(f, os.path.join(f, 'expected', 'payload.json'), True) for f in sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*')))]
    out += [(os.path.dirname(f), f, False) for f in sorted(glob.glob(os.path.join(ROOT, 'applications', '*', 'application.json')))]
    return out


def run_audit(folder, reuse):
    """Step 1. The payload engine, in its own process under its guard."""
    if not reuse:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'run_engine.py'), folder], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'the audit engine failed on {folder}\n{r.stderr[-600:]}')
    return json.load(open(os.path.join(folder, 'engine', 'result.json')))


def received(payload, audit):
    """The day the item reached the carrier: the day an audit was completed, or the day a policy on an application begins."""
    if audit: return audit['header']['run']['completed_at'][:10]
    return payload['policy']['period']['effective_date']['value']


def audit_summary(res):
    return {'audit_id': res['header']['audit_id'], 'outcome': res['outcome']['code'], 'findings': sorted({x['finding_id'] for x in res['findings']}, key=lambda x: int(x[1:]))}


def match_item(p, res, known, seen, when):
    """Steps 2 to 4 for one item. known and seen are the carrier's memory of earlier items: the matches it holds and the flags raised. Returns the three documents, the evidence paths that
    do not resolve, and the memory after the item (the arguments are not changed)."""
    known = dict(known); seen = list(seen)
    k_case = dict(known)
    pa = p.get('prior_audit') or {}
    if pa and p['policy']['named_insureds']:
        ni = p['policy']['named_insureds'][0]; nm = MQ.val(ni['name'])
        end = MQ.val(pa.get('period_end')) if isinstance(pa.get('period_end'), dict) else pa.get('period_end')
        k_case.setdefault(MQ.norm(nm), {'mdm_party_id': None, 'matched_on': end, 'matched_by': 'fein', 'confidence': 0.99,
                                        'attributes_at_match': {k: v for k, v in {'legal_name': nm, 'fein': MQ.val(ni.get('fein')),
                                                                'street': (MQ.val(ni['addresses'][0]['address']) or {}).get('street') if ni.get('addresses') else None}.items() if v},
                                        'source': 'prior_audit', 'auditor_decision': 'confirmed'})
    req, bad = MQ.build(p, k_case)                       # step 2: from the payload alone
    resp = MS.respond(req)                               # step 3: the matching service
    ids = {e['mdm_party_id'] for e in resp['per_party']} | {o['mdm_party_id'] for e in resp['per_party'] for o in e.get('officers', [])} | {f['mdm_party_id'] for f in resp['found_parties']}
    prior = [{k: v for k, v in fl.items() if not k.startswith('_')} for fl in seen if fl['_members'] & ids]
    with forbidden(os.path.join(ROOT, 'reference', 'parties.json'), os.path.join(ROOT, 'cases'), os.path.join(ROOT, 'applications'), os.path.join(ROOT, 'runs')):
        intel = PI.decide(req, resp, audit_summary(res) if res else None, prior)   # step 4: reads its inputs only
    for q, r_ in zip(req['parties'], resp['per_party']):
        if r_['resolution_status'] == 'resolved':
            a0 = (q.get('addresses') or [{}])[0]
            known[MQ.norm(q['names'][0]['name'])] = {'mdm_party_id': r_['mdm_party_id'], 'matched_on': when, 'matched_by': r_.get('matched_by', 'name'), 'confidence': r_['confidence'],
                                                     'attributes_at_match': {k: v for k, v in {'legal_name': q['names'][0]['name'], 'fein': q.get('fein'), 'ssn_last4': q.get('ssn_last4'), 'street': a0.get('street')}.items() if v},
                                                     'source': req['case_id'], 'auditor_decision': 'confirmed'}
        for o, oe in zip(q.get('officers', []), r_.get('officers', [])):
            known[MQ.norm(o['name'])] = {'mdm_party_id': oe['mdm_party_id'], 'matched_on': when, 'matched_by': 'name_and_company', 'confidence': 0.9,
                                         'attributes_at_match': {k: v for k, v in {'name': o['name'], 'company': q['names'][0]['name'], 'street': ((o.get('addresses') or [{}])[0]).get('street')}.items() if v},
                                         'source': req['case_id'], 'auditor_decision': 'confirmed'}
    mid = {e['party_id']: e['mdm_party_id'] for e in resp['per_party']}
    for fl in intel['flags']:
        if not fl.get('previously_reported'):
            seen.append({'flag_id': fl['flag_id'], 'type': fl['type'], 'raised_in': req['case_id'], 'raised_on': when, 'decision': 'confirmed' if fl['severity'] == 'high' else 'noted',
                         '_members': {mid.get(x, x) for x in fl['parties']}})
    return req, resp, intel, bad, known, seen


def run(reuse_audit=False, only=None):
    order = []
    for folder, path, is_audit in items():
        if only and os.path.basename(folder)[:3] not in only: continue
        p = json.load(open(path)); res = run_audit(folder, reuse_audit) if is_audit else None
        order.append((received(p, res), folder, p, res))
    order.sort(key=lambda x: x[0])
    known, seen, rows = {}, [], []
    for when, folder, p, res in order:
        req, resp, intel, bad, known, seen = match_item(p, res, known, seen, when)
        out = os.path.join(folder, 'engine'); os.makedirs(out, exist_ok=True)
        for name, doc in (('mdm_request', req), ('mdm_response', resp), ('party_intelligence', intel)):
            json.dump(doc, open(os.path.join(out, name + '.json'), 'w'), indent=1)
        rows.append(CM.row(folder, res, req, resp, intel, bad))
    return rows


def memory_before(target_folder, target_when):
    """What the carrier knew when an item arrived: the matches and flags of every item received before it, from the matching steps run on the stored results of those items.
    Items received the same day keep the order of the full run."""
    order = []
    for folder, path, is_audit in items():
        p = json.load(open(path)); res = json.load(open(os.path.join(folder, 'engine', 'result.json'))) if is_audit else None
        order.append((received(p, res), folder, p, res))
    order.sort(key=lambda x: x[0])
    cut = next((i for i, x in enumerate(order) if x[1] == target_folder), None)
    if cut is None: cut = next((i for i, x in enumerate(order) if x[0] > target_when), len(order))      # an uploaded payload goes after the items received on or before its day
    known, seen = {}, []
    for when, folder, p, res in order[:cut]:
        _, _, _, _, known, seen = match_item(p, res, known, seen, when)
    return known, seen


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--reuse-audit', action='store_true'); ap.add_argument('--table', action='store_true'); ap.add_argument('--json'); ap.add_argument('only', nargs='*')
    a = ap.parse_args(); rows = run(a.reuse_audit, set(a.only) or None)
    if a.table: CM.print_table(rows)
    if a.json: json.dump(rows, open(a.json, 'w'), indent=1)
    bad = [r for r in rows if r['differences']]
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
