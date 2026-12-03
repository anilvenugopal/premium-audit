"""Builds the expected MDM response, format 0.3, and the expected party intelligence result, format 0.1, from the party master.

Two separate answers. MDM answers who is who: each party resolved to a master record, with whether its known match was
reused; parties found beyond the request; relationships between parties, with their signal and evidence; and pairs
judged to be different parties. Party intelligence reads MDM's answer with the audit result and the flags raised before,
and decides whether a pattern matters: its type, severity, recommended action and, for a successor, the chain of events.
Neither changes the premium.

Used by matching_request.py --suite, which builds the request and response for every case in order of audit date.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MDM_FORMAT = '0.3'; INTEL_FORMAT = '0.1'
M = json.load(open(os.path.join(ROOT, 'reference', 'parties.json')))
PARTIES = {p['party_id']: p for p in M['organizations'] + M['people'] + M.get('registry_only', [])}
# cluster type in the master: (flag type, severity, recommended action)
FLAG = {'family_business': ('family_enterprise', 'info', 'aggregate_exposure_for_underwriting'),
        'holding_company': ('holding_company', 'info', 'none'),
        'hidden_subsidiary': ('undeclared_affiliation', 'high', 'hold_for_auditor'),
        'successor_company': ('successor_evasion', 'high', None),
        'shared_executive': ('officer_network', 'info', 'none')}
ACTION = {'hold': 'hold_for_auditor', 'refer_underwriting': 'refer_underwriting', 'note': 'none'}
SOURCES = ['secretary_of_state', 'fmcsa', 'osha', 'sec_edgar', 'bls', 'carrier_book']


def norm(s): return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def names_of(p): return {norm(p.get('legal_name') or p.get('name'))} | {norm(n['name']) for n in p.get('names', [])}


def master_id(names, fein=None):
    """The master party for a request party: by legal name first, then employer number, then any other name it uses.
    A shared trade name alone never joins two companies when their legal names differ."""
    legal = norm(names[0]) if names else ''
    hits = [pid for pid, p in PARTIES.items() if norm(p.get('legal_name') or p.get('name')) == legal]
    if not hits and fein: hits = [pid for pid, p in PARTIES.items() if p.get('fein') == fein]
    if not hits: hits = [pid for pid, p in PARTIES.items() if names_of(p) & {norm(n) for n in names}]
    return hits[0] if hits else None


# First names and the forms they are shortened to. A short form matches the full name when the family name is the same.
NICKNAMES = {'gregory': {'greg'}, 'william': {'bill', 'will', 'billy'}, 'robert': {'bob', 'rob', 'bobby'}, 'james': {'jim', 'jimmy'}, 'michael': {'mike'}, 'thomas': {'tom', 'tommy'},
             'richard': {'rick', 'dick', 'rich'}, 'charles': {'chuck', 'charlie'}, 'edward': {'ed', 'eddie', 'ted'}, 'joseph': {'joe'}, 'daniel': {'dan', 'danny'}, 'anthony': {'tony'}, 'katherine': {'kathy', 'kate'}}
def nickname_of(printed, full):
    """True when the two names have the same family name and one first name is a nickname of the other."""
    words = lambda s: re.sub(r'[^a-z0-9 ]', '', (s or '').lower()).split()
    a, b = words(printed), words(full)
    if len(a) < 2 or len(b) < 2 or a[-1] != b[-1]: return False
    return a[0] in NICKNAMES.get(b[0], set()) or b[0] in NICKNAMES.get(a[0], set())

def mdm(pid): return 'MDM-' + pid[0] + pid.split('-', 1)[1] if pid else None   # the kind's initial keeps companies, people and registry entries apart


def mdm_of(name): return mdm(master_id([name]))


def flag_names(flag_id):
    c = next((c for c in M['clusters'] if 'FL-' + c['cluster_id'][3:] == flag_id), None)
    return [n for m in (c['members'] if c else []) if m in PARTIES for n in names_of(PARTIES[m])]


def street_of(pid):
    p = PARTIES.get(pid, {})
    a = next((a for a in p.get('addresses', []) if a.get('street')), None)
    return norm((a or {}).get('street') or p.get('street'))


def build(req, prior_flags=None):
    ids, by_master, officers_in = {}, {}, {}
    for q in req['parties']:
        pid = master_id([n['name'] for n in q['names']], q.get('fein')); ids[q['party_id']] = pid
        if pid: by_master.setdefault(pid, q['party_id'])
        for o in q.get('officers', []):
            opid = master_id([o['name']])
            if opid: officers_in.setdefault(opid, set()).add(pid)
    ref = lambda pid: by_master.get(pid) or mdm(pid)
    in_request = set(by_master)
    per_party = []
    for q in req['parties']:
        pid = ids[q['party_id']]; p = PARTIES.get(pid, {})
        matched_by = 'fein' if q.get('fein') and q['fein'] == p.get('fein') else ('name_and_address' if q.get('addresses') else 'name')
        status = 'not_resolved' if not pid else ('resolved' if matched_by != 'name' or q['kind'] == 'person' else 'partial')
        entry = {'party_id': q['party_id'], 'mdm_party_id': mdm(pid), 'resolution_status': status, 'matched_by': matched_by,
                 'confidence': {'fein': 0.99, 'name_and_address': 0.92, 'name': 0.75}[matched_by]}
        k = q.get('known_match')
        if k:
            now = {'legal_name': q['names'][0]['name'], 'fein': q.get('fein'), 'ssn_last4': q.get('ssn_last4'), 'street': ((q.get('addresses') or [{}])[0]).get('street')}
            changed = [f for f, v in k.get('attributes_at_match', {}).items() if f in now and now[f] and norm(str(v)) != norm(str(now[f]))]
            entry['reused'] = not changed and k.get('auditor_decision') != 'rejected'
            if changed: entry['changes_since_known'] = changed
        else: entry['reused'] = False
        if p.get('registry'): entry['registry'] = p['registry']
        offs = []
        for o in q.get('officers', []):
            opid = master_id([o['name']]); ok = o.get('known_match')
            o_entry = {'name': o['name'], 'mdm_party_id': mdm(opid), 'resolution_status': 'resolved' if opid else 'not_resolved'}
            if ok:
                now_street = ((o.get('addresses') or [{}])[0]).get('street')
                ch = [f for f, v in ok.get('attributes_at_match', {}).items() if f == 'street' and now_street and norm(v) != norm(now_street)]
                o_entry['reused'] = not ch
                if ch: o_entry['changes_since_known'] = ch
            offs.append(o_entry)
        if offs: entry['officers'] = offs
        entry['signals'] = []
        per_party.append(entry)
    pp = {e['party_id']: e for e in per_party}
    found, cross, distinctions, flags = [], [], [], []
    def add_found(pid, source):
        if pid in in_request or pid in officers_in or any(f['mdm_party_id'] == mdm(pid) for f in found) or pid not in PARTIES: return
        p = PARTIES[pid]
        found.append({k: v for k, v in {'mdm_party_id': mdm(pid), 'kind': 'person' if pid.startswith('PER') else 'organization', 'name': p.get('legal_name') or p.get('name'),
                                         'source': source, 'status': p.get('status'), 'formed': p.get('formed') or (p.get('registry') or {}).get('formed')}.items() if v})
    for l in M['links']:
        ends = {l['from'], l['to']}
        if not ends & (in_request | set(officers_in)): continue
        if l['type'] == 'none' and ends & in_request:
            distinctions.append({'party_a': ref(l['from']), 'party_b': ref(l['to']), 'reason': l.get('test', 'Different parties in the registry')})
        elif l.get('visible_in') in ('public_registry', 'application_and_public_registry') and l['type'] in ('owner_of', 'officer_of'):
            for e in ends: add_found(e, 'secretary_of_state')
    relevant = [c for c in M['clusters'] if set(c['members']) & (in_request | set(officers_in))]
    prior = {f['flag_id']: f for f in (prior_flags or [])}
    for c in relevant:
        ftype, sev, act = FLAG[c['type']]
        act = act or ACTION[c['effect']]
        fid = 'FL-' + c['cluster_id'][3:]
        if prior.get(fid, {}).get('decision') == 'dismissed': continue
        orgs = [m for m in c['members'] if not m.startswith('PER')]
        people = [m for m in c['members'] if m.startswith('PER')]
        for m in c['members']: add_found(m, 'secretary_of_state' if m.startswith('REG') else 'carrier_book')
        for i in range(len(orgs)):
            for j in range(i + 1, len(orgs)):
                a, b = orgs[i], orgs[j]
                for per in people:
                    links_to = {l['to'] for l in M['links'] if l['from'] == per and l['type'] in ('officer_of', 'owner_of')} | \
                               ({o for o in (a, b) if PARTIES.get(o, {}).get('officer') == PARTIES[per]['name']})
                    if {a, b} <= links_to:
                        declared = per in officers_in and {a, b} <= officers_in[per]
                        # The registry may print the officer under another form of the name. A nickname of the name MDM holds is matched, and the match is said so in the evidence.
                        ev_ = []
                        for x in (a, b):
                            if x not in PARTIES: continue
                            printed = next((l['registry_name'] for l in M['links'] if l['from'] == per and l['to'] == x and l.get('registry_name')), PARTIES[per]['name'])
                            e_ = {'officer': printed, 'source': f"{(PARTIES.get(x, {}).get('state') or req['states'][0])}_SOS", 'entity': PARTIES[x].get('legal_name')}
                            if norm(printed) != norm(PARTIES[per]['name']):
                                if not nickname_of(printed, PARTIES[per]['name']): continue   # a different name is not the same officer
                                e_.update(matched_to=PARTIES[per]['name'], matched_by='nickname')
                                if 'nickname_match' not in pp[ref(x)]['signals']: pp[ref(x)]['signals'].append('nickname_match')
                            ev_.append(e_)
                        nick = any(e_.get('matched_by') == 'nickname' for e_ in ev_)
                        cross.append({'party_a': ref(a), 'party_b': ref(b), 'signal': 'officer_overlap', 'declared': declared, 'confidence': 0.88 if nick else 0.93, 'evidence': ev_})
                if street_of(a) and street_of(a) == street_of(b):
                    cross.append({'party_a': ref(a), 'party_b': ref(b), 'signal': 'address_continuity', 'declared': False, 'confidence': 0.9,
                                  'evidence': [{'fact': 'Same street address', 'street': street_of(a), 'source': 'secretary_of_state'}]})
                    for x in (a, b):
                        if ref(x) in pp and 'address_continuity' not in pp[ref(x)]['signals']: pp[ref(x)]['signals'].append('address_continuity')
                na, nb = (PARTIES[a].get('legal_name') or '').split(), (PARTIES[b].get('legal_name') or '').split()
                if na[:2] and na[:2] == nb[:2] and c['type'] == 'successor_company':
                    cross.append({'party_a': ref(a), 'party_b': ref(b), 'signal': 'name_similarity', 'declared': False, 'confidence': 0.8,
                                  'evidence': [{'fact': 'Names share their leading words', 'names': [PARTIES[a]['legal_name'], PARTIES[b]['legal_name']]}]})
        flag = {'flag_id': fid, 'type': ftype, 'parties': [ref(m) for m in c['members']], 'severity': sev, 'recommended_action': act, 'why': c['why']}
        if c.get('chain'): flag['successor_chain'] = [dict(e, party=ref(e['party'])) for e in c['chain']]
        if fid in prior: flag['previously_reported'] = True; flag['prior_decision'] = prior[fid]['decision']
        flags.append(flag)
    mdm_resp = {'response_id': req['request_id'].replace('REQ', 'RSP'), 'request_id': req['request_id'], 'case_id': req['case_id'], 'format_version': MDM_FORMAT,
                'sources_searched': SOURCES, 'per_party': per_party, 'found_parties': found, 'relationships': cross, 'distinctions': distinctions}
    for fl in flags:
        # the relationships each pattern rests on, by their place in the MDM response
        fl['based_on'] = [i for i, c in enumerate(cross) if c['party_a'] in fl['parties'] and c['party_b'] in fl['parties']]
    intel = {'result_id': req['request_id'].replace('REQ', 'PIR'), 'case_id': req['case_id'], 'format_version': INTEL_FORMAT,
             'inputs': {'mdm_request_id': req['request_id'], 'mdm_response_id': mdm_resp['response_id'], 'prior_flags': prior_flags or []},
             'flags': flags,
             'audit_effect': {'hold_for_auditor': any(f['recommended_action'] == 'hold_for_auditor' for f in flags),
                              'refer_underwriting': any(f['recommended_action'] in ('refer_underwriting', 'aggregate_exposure_for_underwriting') for f in flags),
                              'premium_changed': False}}
    return mdm_resp, intel
