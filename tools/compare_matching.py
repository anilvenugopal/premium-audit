"""Compares the pipeline's MDM request, MDM response and party intelligence result with the expected files that the answer key makes.

The request and the response must be equal. The party intelligence result is compared flag by flag: the pattern, the parties by master id, the severity, the action, the chain of
events, whether it was raised before and what was decided then. The flag number, the reason text and the position of a flag in the list are not compared. The audit result that
party intelligence read is compared by outcome and finding ids, and a difference there that follows from an accepted difference of the audit is listed as accepted.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import compare_to_key as C


def load(folder, name):
    for sub in ('expected', ''):
        f = os.path.join(folder, sub, name + '.json')
        if os.path.exists(f): return json.load(open(f))


def flag_view(intel, resp):
    """Each flag by what it is: pattern and parties by master id."""
    mid = {e['party_id']: e['mdm_party_id'] for e in resp['per_party']}
    out = {}
    for f in intel['flags']:
        key = (f['type'], tuple(sorted(mid.get(x, x) for x in f['parties'])))
        out[key] = {'severity': f['severity'], 'action': f['recommended_action'], 'previously_reported': f.get('previously_reported', False), 'prior_decision': f.get('prior_decision'),
                    'chain': [(mid.get(e['party'], e['party']), e['event'], e['date']) for e in f.get('successor_chain', [])], 'relationships_behind_it': len(f['based_on'])}
    return out


def prior_view(intel): return sorted((f['type'], f['raised_in'], f['raised_on'], f['decision']) for f in intel['inputs']['prior_flags'])


def differences(folder, res, req, resp, intel, key=None, audit_rows=None):
    """The open differences and the accepted ones, as lists of text. key holds the expected files when they are not in the folder, and audit_rows the audit's rows of difference."""
    open_, accepted = [], []
    key = key or {}
    kreq, kresp, kintel = key.get('mdm_request') or load(folder, 'mdm_request'), key.get('mdm_response') or load(folder, 'mdm_response'), key.get('party_intelligence') or load(folder, 'party_intelligence')
    if kreq != req: open_.append('MDM request differs')
    if kresp != resp: open_.append('MDM response differs')
    a, b = flag_view(kintel, kresp), flag_view(intel, resp)
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k): open_.append(f"flag {k[0]} {', '.join(k[1])}: key {a.get(k)} engine {b.get(k)}")
    if kintel['audit_effect'] != intel['audit_effect']: open_.append(f"audit effect: key {kintel['audit_effect']} engine {intel['audit_effect']}")
    if prior_view(kintel) != prior_view(intel): open_.append(f"flags raised before: key {prior_view(kintel)} engine {prior_view(intel)}")
    ka, ea = kintel['inputs'].get('audit_result'), intel['inputs'].get('audit_result')
    if (ka or {}).get('outcome') != (ea or {}).get('outcome') or (ka or {}).get('findings') != (ea or {}).get('findings'):
        follows = res is not None and any(d['accepted'] for d in (audit_rows if audit_rows is not None else C.compare(folder)))
        (accepted if follows else open_).append(f'audit result read by party intelligence: key {ka} engine {ea}' + (' (follows from an accepted difference of the audit)' if follows else ''))
    return open_, accepted


def row(folder, res, req, resp, intel, bad):
    open_, accepted = differences(folder, res, req, resp, intel)
    audit = None
    if res is not None:
        d = C.compare(folder); key = json.load(open(os.path.join(folder, 'expected', 'result.json')))
        audit = {'key_premium': key['premium']['final_premium'], 'engine_premium': res['premium']['final_premium'], 'outcome': res['outcome']['code'], 'differences': len([x for x in d if not x['accepted']]), 'accepted': len([x for x in d if x['accepted']])}
    return {'case': ('W%d' % int(os.path.basename(folder)[1:3])) if res is not None else 'W24', 'folder': os.path.basename(folder), 'audit': audit, 'parties': len(req['parties']), 'found': len(resp['found_parties']), 'relationships': len(resp['relationships']),
            'flags': [f"{f['type']} ({f['recommended_action']})" + (' again' if f.get('previously_reported') else '') for f in intel['flags']], 'evidence_paths_not_found': len(bad),
            'differences': open_, 'accepted': accepted}


def print_table(rows):
    rows = sorted(rows, key=lambda r: int(r['case'][1:]))
    print(f"{'item':5} {'audit: key / engine premium':30} {'outcome':32} {'parties':>7} {'found':>5} {'links':>5}  party intelligence flags | differences")
    for r in rows:
        a = r['audit']
        au = f"{a['key_premium']:>12,.2f} / {a['engine_premium']:>12,.2f}" if a else 'no audit (application)'
        print(f"{r['case']:5} {au:30} {(a or {}).get('outcome', ''):32} {r['parties']:>7} {r['found']:>5} {r['relationships']:>5}  {'; '.join(r['flags']) or 'none'} | open {len(r['differences'])}, accepted {len(r['accepted']) + (a['accepted'] if a else 0)}")
        for d in r['differences']: print('      OPEN', d)
