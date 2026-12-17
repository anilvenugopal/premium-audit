"""The matching service, as the audit pipeline calls it: a request in, an MDM response out.

The service stands in for a master data service. It holds the party master (reference/parties.json): organizations, people, registry entries and the links between
them that a registry, the book of policies or the audit records show. It reads a request and answers who is who: each party resolved to a master record, the parties found
beyond the request, the relationships between parties and the pairs that are different parties.

It does not decide what a relationship means. The master also holds a file of the groups of related parties with the pattern, the action and the history each group
raised, which are the expected answers of party intelligence. The service reads the members of each group and nothing else about it (`related_groups`). The type, action,
reason and chain of a group never leave the file, and tests/engine/test_matching_engine.py checks that no field of that kind reaches the service.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
MDM_FORMAT = '0.3'
SOURCES = ['secretary_of_state', 'fmcsa', 'osha', 'sec_edgar', 'bls', 'carrier_book']
INSURED_ROLES = {'named_insured', 'co_insured', 'applicant'}
# First names and the forms they are shortened to. A short form matches the full name when the family name is the same.
NICKNAMES = {'gregory': {'greg'}, 'william': {'bill', 'will', 'billy'}, 'robert': {'bob', 'rob', 'bobby'}, 'james': {'jim', 'jimmy'}, 'michael': {'mike'}, 'thomas': {'tom', 'tommy'},
             'richard': {'rick', 'dick', 'rich'}, 'charles': {'chuck', 'charlie'}, 'edward': {'ed', 'eddie', 'ted'}, 'joseph': {'joe'}, 'daniel': {'dan', 'danny'}, 'anthony': {'tony'}, 'katherine': {'kathy', 'kate'}}


def norm(s): return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def nickname_of(printed, full):
    """True when the two names have the same family name and one first name is a nickname of the other."""
    words = lambda s: re.sub(r'[^a-z0-9 ]', '', (s or '').lower()).split()
    a, b = words(printed), words(full)
    if len(a) < 2 or len(b) < 2 or a[-1] != b[-1]: return False
    return a[0] in NICKNAMES.get(b[0], set()) or b[0] in NICKNAMES.get(a[0], set())


def mdm(pid): return 'MDM-' + pid[0] + pid.split('-', 1)[1] if pid else None   # the kind's initial keeps companies, people and registry entries apart


class Master:
    """The party master as the service sees it. The members of each group of related parties are kept. Nothing else about a group is."""

    def __init__(self, data):
        self.parties = {p['party_id']: p for p in data['organizations'] + data['people'] + data.get('registry_only', [])}
        self.links = data['links']
        self.related_groups = [list(c['members']) for c in data['clusters']]

    @staticmethod
    def load(path=None):
        return Master(json.load(open(path or os.path.join(ROOT, 'reference', 'parties.json'))))

    def names_of(self, p): return {norm(p.get('legal_name') or p.get('name'))} | {norm(n['name']) for n in p.get('names', [])}

    def master_id(self, names, fein=None):
        """The master party for a request party: by legal name first, then employer number, then any other name it uses.
        A shared trade name alone never joins two companies when their legal names differ."""
        legal = norm(names[0]) if names else ''
        hits = [pid for pid, p in self.parties.items() if norm(p.get('legal_name') or p.get('name')) == legal]
        if not hits and fein: hits = [pid for pid, p in self.parties.items() if p.get('fein') == fein]
        if not hits: hits = [pid for pid, p in self.parties.items() if self.names_of(p) & {norm(n) for n in names}]
        return hits[0] if hits else None

    def street_of(self, pid):
        p = self.parties.get(pid, {})
        a = next((a for a in p.get('addresses', []) if a.get('street')), None)
        return norm((a or {}).get('street') or p.get('street'))

    def address_of(self, pid):
        """The street as the registry prints it, for display. street_of gives the form used to compare two streets."""
        p = self.parties.get(pid, {})
        a = next((a for a in p.get('addresses', []) if a.get('street')), None)
        return (a or {}).get('street') or p.get('street')

    def events_of(self, pid): return [dict(e) for e in self.parties.get(pid, {}).get('events', [])]

    def insured_on_book(self, pid): return any(c['role'] in INSURED_ROLES for c in self.parties.get(pid, {}).get('cases', []))


def respond(req, master=None):
    """The MDM response, format 0.3, for one request."""
    M = master or Master.load(); P = M.parties
    ids, by_master, officers_in = {}, {}, {}
    for q in req['parties']:
        pid = M.master_id([n['name'] for n in q['names']], q.get('fein')); ids[q['party_id']] = pid
        if pid: by_master.setdefault(pid, q['party_id'])
        for o in q.get('officers', []):
            opid = M.master_id([o['name']])
            if opid: officers_in.setdefault(opid, set()).add(pid)
    ref = lambda pid: by_master.get(pid) or mdm(pid)
    in_request = set(by_master)
    per_party = []
    for q in req['parties']:
        pid = ids[q['party_id']]; p = P.get(pid, {})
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
        if M.events_of(pid): entry['events'] = M.events_of(pid)
        offs = []
        for o in q.get('officers', []):
            opid = M.master_id([o['name']]); ok = o.get('known_match')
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
    found, cross, distinctions = [], [], []

    def add_found(pid, source):
        if pid in in_request or pid in officers_in or any(f['mdm_party_id'] == mdm(pid) for f in found) or pid not in P: return
        p = P[pid]
        item = {k: v for k, v in {'mdm_party_id': mdm(pid), 'kind': 'person' if pid.startswith('PER') else 'organization', 'name': p.get('legal_name') or p.get('name'),
                                  'source': source, 'status': p.get('status'), 'formed': p.get('formed') or (p.get('registry') or {}).get('formed')}.items() if v}
        if M.events_of(pid): item['events'] = M.events_of(pid)
        if source == 'carrier_book' and not pid.startswith('PER'): item['carrier_book'] = {'insured': M.insured_on_book(pid)}
        found.append(item)
    for l in M.links:
        ends = {l['from'], l['to']}
        if not ends & (in_request | set(officers_in)): continue
        if l['type'] == 'none' and ends & in_request:
            distinctions.append({'party_a': ref(l['from']), 'party_b': ref(l['to']), 'reason': l.get('test', 'Different parties in the registry')})
        elif l.get('visible_in') in ('public_registry', 'application_and_public_registry') and l['type'] in ('owner_of', 'officer_of'):
            for e in ends: add_found(e, 'secretary_of_state')
    for members in M.related_groups:
        if not set(members) & (in_request | set(officers_in)): continue
        orgs = [m for m in members if not m.startswith('PER')]; people = [m for m in members if m.startswith('PER')]
        for m in members: add_found(m, 'secretary_of_state' if m.startswith('REG') else 'carrier_book')
        for i in range(len(orgs)):
            for j in range(i + 1, len(orgs)):
                a, b = orgs[i], orgs[j]
                for per in people:
                    links_to = {l['to'] for l in M.links if l['from'] == per and l['type'] in ('officer_of', 'owner_of')} | ({o for o in (a, b) if P.get(o, {}).get('officer') == P[per]['name']})
                    if {a, b} <= links_to:
                        declared = per in officers_in and {a, b} <= officers_in[per]
                        # The registry may print the officer under another form of the name. A nickname of the name the master holds is matched, and the match is said so in the evidence.
                        ev_ = []
                        for x in (a, b):
                            if x not in P: continue
                            printed = next((l['registry_name'] for l in M.links if l['from'] == per and l['to'] == x and l.get('registry_name')), P[per]['name'])
                            e_ = {'officer': printed, 'source': f"{(P.get(x, {}).get('state') or req['states'][0])}_SOS", 'entity': P[x].get('legal_name')}
                            if norm(printed) != norm(P[per]['name']):
                                if not nickname_of(printed, P[per]['name']): continue   # a different name is not the same officer
                                e_.update(matched_to=P[per]['name'], matched_by='nickname')
                                if 'nickname_match' not in pp[ref(x)]['signals']: pp[ref(x)]['signals'].append('nickname_match')
                            ev_.append(e_)
                        nick = any(e_.get('matched_by') == 'nickname' for e_ in ev_)
                        cross.append({'party_a': ref(a), 'party_b': ref(b), 'signal': 'officer_overlap', 'declared': declared, 'confidence': 0.88 if nick else 0.93, 'evidence': ev_})
                own = next((l for l in M.links if l['type'] == 'owner_of' and {l['from'], l['to']} == {a, b}), None)
                if own:
                    cross.append({'party_a': ref(own['from']), 'party_b': ref(own['to']), 'signal': 'ownership', 'declared': 'audit_records' in own.get('visible_in', ''), 'confidence': 0.95,
                                  'evidence': [{'owner': P[own['from']].get('legal_name'), 'owned': P[own['to']].get('legal_name'), 'source': 'public_registry' if 'public_registry' in own.get('visible_in', '') else 'audit_records'}]})
                if M.street_of(a) and M.street_of(a) == M.street_of(b):
                    cross.append({'party_a': ref(a), 'party_b': ref(b), 'signal': 'address_continuity', 'declared': False, 'confidence': 0.9,
                                  'evidence': [{'fact': 'Same street address', 'address': M.address_of(a), 'source': 'secretary_of_state'}]})
                    for x in (a, b):
                        if ref(x) in pp and 'address_continuity' not in pp[ref(x)]['signals']: pp[ref(x)]['signals'].append('address_continuity')
                na, nb = (P[a].get('legal_name') or '').split(), (P[b].get('legal_name') or '').split()
                if na[:2] and na[:2] == nb[:2]:
                    cross.append({'party_a': ref(a), 'party_b': ref(b), 'signal': 'name_similarity', 'declared': False, 'confidence': 0.8,
                                  'evidence': [{'fact': 'Legal names begin with the same two words', 'shared_words': na[:2], 'names': [P[a]['legal_name'], P[b]['legal_name']]}]})
    return {'response_id': req['request_id'].replace('REQ', 'RSP'), 'request_id': req['request_id'], 'case_id': req['case_id'], 'format_version': MDM_FORMAT,
            'sources_searched': SOURCES, 'per_party': per_party, 'found_parties': found, 'relationships': cross, 'distinctions': distinctions}
