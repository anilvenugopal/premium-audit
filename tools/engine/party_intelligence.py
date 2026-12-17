"""Party intelligence: reads what the matching service answered, the audit result and the flags raised before, and decides which relationships are patterns that matter.

It reads four things and nothing else. The MDM request (the roles of the parties, the trigger and the period), the MDM response (who is who, the relationships, the dated
facts of each party), the audit result (its outcome and finding ids, none for an application) and the flags raised before. It does not open the party master, the groups in it
or any file of a case, and it never changes the premium. tests/engine/test_matching_engine.py checks that it opens no file.

The decisions, one for each pair of related parties, in this order:

| Facts of the pair | Pattern | Severity | Action |
| --- | --- | --- | --- |
| Same officer and same address, and one party was formed after the other was first on the book | successor_evasion | high | refer_underwriting for a new business or renewal request or an audit that is already non compliant, otherwise hold_for_auditor |
| Same officer, not declared, and one party is a subcontractor of the other | undeclared_affiliation | high | the same as above |
| One party owns the other, and one of them sponsors the wrap-up program of a project the insured works on | project_entity | info | none |
| One party owns the other | holding_company | info | none |
| Same officer, and both parties are insured on the book | officer_network | info | none |
| Same officer, and one party is not insured on the book | family_enterprise | info | aggregate_exposure_for_underwriting |

A flag is previously reported when the same pattern between the same parties was raised before. The flag number is made from the pattern and the master ids of its parties.
"""
import hashlib

INSURED_ROLES = {'named_insured', 'co_insured', 'applicant'}
SEVERITY = {'successor_evasion': 'high', 'undeclared_affiliation': 'high', 'holding_company': 'info', 'project_entity': 'info', 'officer_network': 'info', 'family_enterprise': 'info'}
ACTION = {'holding_company': 'none', 'project_entity': 'none', 'officer_network': 'none', 'family_enterprise': 'aggregate_exposure_for_underwriting'}
FLAG_TYPES = ('holding_company', 'project_entity', 'family_enterprise', 'successor_evasion', 'undeclared_affiliation', 'officer_network')


def flag_id(kind, mdm_ids): return 'FL-' + hashlib.sha1((kind + '|' + ','.join(sorted(mdm_ids))).encode()).hexdigest()[:6].upper()


class Parties:
    """What the request and the response say about each party, by the id the response uses for it."""

    def __init__(self, req, resp):
        self.req, self.resp = req, resp
        self.roles = {q['party_id']: set(q['roles']) for q in req['parties']}
        self.name = {q['party_id']: q['names'][0]['name'] for q in req['parties']}
        self.mdm = {e['party_id']: e['mdm_party_id'] for e in resp['per_party']}
        self.events = {e['party_id']: e.get('events', []) for e in resp['per_party']}
        self.found = {f['mdm_party_id']: f for f in resp['found_parties']}
        self.person = {}
        for e in resp['per_party']:
            for o in e.get('officers', []): self.person[o['name']] = o.get('mdm_party_id')
        for rel in resp['relationships']:
            for ev in rel['evidence']:
                if ev.get('matched_to') and self.person.get(ev['matched_to']): self.person.setdefault(ev['officer'], self.person[ev['matched_to']])

    def master_id(self, ref): return self.mdm.get(ref) or ref
    def label(self, ref): return self.name.get(ref) or (self.found.get(ref) or {}).get('name') or ref
    def insured(self, ref):
        if ref in self.roles: return bool(self.roles[ref] & INSURED_ROLES)
        return bool(((self.found.get(ref) or {}).get('carrier_book') or {}).get('insured'))
    def subcontractor(self, ref): return 'subcontractor' in self.roles.get(ref, set())
    def dated(self, ref):
        return self.events.get(ref) if ref in self.roles else (self.found.get(ref) or {}).get('events', [])


def _date(events, kind):
    return min((e['date'] for e in events if e['event'] == kind), default=None)


HISTORY = {'insured_active': 'has been insured on the book since {d}', 'policy_cancelled': 'had its policy cancelled on {d}', 'dissolved': 'was dissolved on {d}'}


def _history(events):
    """What happened to the earlier company, in date order, in the words of each recorded event."""
    parts = [HISTORY.get(e['event'], 'has the event ' + e['event'].replace('_', ' ') + ' on {d}').format(d=e['date']) for e in sorted(events, key=lambda e: e['date'])]
    return parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' and ' + parts[-1]


def _successor(P, a, b):
    """The party a and the party b are a predecessor and a successor when b was formed on or after the day a first appears on the book."""
    ea, eb = P.dated(a), P.dated(b)
    for x, y, ex, ey in ((a, b, ea, eb), (b, a, eb, ea)):
        formed = _date(ey, 'formed')
        if formed and ex and min(e['date'] for e in ex) <= formed: return x, y
    return None


def decide(req, resp, audit=None, prior_flags=None):
    """The party intelligence result, format 0.1."""
    P = Parties(req, resp); prior = {f['flag_id']: f for f in (prior_flags or [])}
    pairs = {}
    for i, rel in enumerate(resp['relationships']):
        pairs.setdefault((rel['party_a'], rel['party_b']), []).append((i, rel))
    final = audit is not None and audit.get('outcome') == 'non_compliant'
    flags = []
    for (a, b), rels in pairs.items():
        signals = {r['signal'] for _, r in rels}
        overlap = [r for _, r in rels if r['signal'] == 'officer_overlap']
        officers = {ev.get('matched_to') or ev['officer'] for r in overlap for ev in r['evidence']}
        person = next((P.person[o] for o in sorted(officers) if P.person.get(o)), None)
        undeclared = bool(overlap) and not all(r['declared'] for r in overlap)
        chain, kind, why = None, None, None
        succ = _successor(P, a, b) if {'officer_overlap', 'address_continuity'} <= signals else None
        if succ:
            kind = 'successor_evasion'; pre, suc = succ
            chain = sorted(({'party': x, 'event': e['event'], 'date': e['date']} for x in (a, b) for e in P.dated(x)), key=lambda e: e['date'])
            why = f"{P.label(suc)} was formed on {_date(P.dated(suc), 'formed')} at the same address and under the same officer as {P.label(pre)}, which {_history(P.dated(pre))}"
        elif undeclared and (P.subcontractor(a) or P.subcontractor(b)):
            kind = 'undeclared_affiliation'; why = 'The same officer leads the insured and a subcontractor that the insured pays, and the records do not say so'
        elif 'ownership' in signals:
            own = next(r for _, r in rels if r['signal'] == 'ownership')
            if 'program_sponsor' in P.roles.get(a, set()) | P.roles.get(b, set()):
                kind = 'project_entity'; why = f"{own['evidence'][0]['owner']} owns {own['evidence'][0]['owned']}, the company that holds the project the insured works on under a wrap-up program"
            else:
                kind = 'holding_company'; why = f"{own['evidence'][0]['owner']} owns {own['evidence'][0]['owned']}"
        elif overlap and P.insured(a) and P.insured(b):
            kind = 'officer_network'; why = 'The same officer leads two insureds on the book'
        elif overlap:
            kind = 'family_enterprise'; why = f"The same officer leads {P.label(a)} and {P.label(b)}, and one of them is not insured on the book"
        if not kind: continue
        parties = [a, b] + ([person] if person else [])
        fid = flag_id(kind, [P.master_id(x) for x in parties])
        if prior.get(fid, {}).get('decision') == 'dismissed': continue
        action = ACTION.get(kind) or ('refer_underwriting' if req.get('trigger') in ('new_business', 'renewal') or final else 'hold_for_auditor')
        flag = {'flag_id': fid, 'type': kind, 'parties': parties, 'severity': SEVERITY[kind], 'recommended_action': action, 'why': why}
        if chain: flag['successor_chain'] = chain
        if fid in prior: flag['previously_reported'] = True; flag['prior_decision'] = prior[fid]['decision']
        flag['based_on'] = [i for i, c in enumerate(resp['relationships']) if c['party_a'] in parties and c['party_b'] in parties]
        flags.append(flag)
    inputs = {'mdm_request_id': req['request_id'], 'mdm_response_id': resp['response_id'], 'prior_flags': prior_flags or []}
    if audit is not None: inputs['audit_result'] = audit
    return {'result_id': req['request_id'].replace('REQ', 'PIR'), 'case_id': req['case_id'], 'format_version': '0.1', 'inputs': inputs, 'flags': flags,
            'audit_effect': {'hold_for_auditor': any(f['recommended_action'] == 'hold_for_auditor' for f in flags),
                             'refer_underwriting': any(f['recommended_action'] in ('refer_underwriting', 'aggregate_exposure_for_underwriting') for f in flags),
                             'premium_changed': False}}
