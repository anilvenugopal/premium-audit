"""Builds the MDM request, format 0.3, from a payload 0.3 file or an application, and checks every evidence path.

One request per audit: the parties the records name, their officers, the links the records declare, and what the
carrier already knows about each party. A party matched before carries its known match, so MDM re-resolves it only
when its attributes have changed. The request holds identity only: the flags raised before go to party intelligence.

Usage:
  python tools/matching_request.py cases/<folder>/expected/payload.json [full]
  python tools/matching_request.py --suite        writes mdm_request.json, mdm_response.json and party_intelligence.json for every case and application
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FORMAT = '0.3'
ROLE_LINK = {'landlord': 'landlord_of', 'guarantor': 'guarantor_for', 'parent_company': 'parent_of', 'registered_agent': 'agent_for', 'payee_1099': 'paid_on_1099'}


def val(e): return e.get('value') if isinstance(e, dict) and e.get('status') == 'stated' else None


def norm(s): return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def build(p, known=None):
    """The request for one payload. known: {normalised name: known match}."""
    def get(path):
        o = p
        for part in re.findall(r'[^.\[\]]+|\[\d+\]', path):
            o = o[int(part[1:-1])] if part.startswith('[') else o[part]
        return o
    parties, links, n = [], [], [0]
    def pid(): n[0] += 1; return f'P{n[0]}'
    def addrs(base, lst):
        return [dict(val(a['address']), use=a['use'], evidence=f'{base}[{i}].address') for i, a in enumerate(lst or []) if val(a['address'])]
    def party(kind, name_path, roles, base, fein=None, ssn=None, addr_list=None, other=None, addr_field='addresses'):
        x = {'party_id': pid(), 'kind': kind, 'roles': roles,
             'names': [{'name': val(get(name_path)), 'type': 'legal' if kind == 'organization' else 'as_printed', 'evidence': name_path}]}
        for j, o in enumerate(other or []): x['names'].append({'name': val(o['name']), 'type': o['use'], 'evidence': f'{base}.other_names[{j}].name'})
        if fein and val(get(fein)): x['fein'] = val(get(fein))
        if ssn and val(get(ssn)): x['ssn_last4'] = val(get(ssn))
        if addr_list: x['addresses'] = addrs(f'{base}.{addr_field}', addr_list)
        if kind == 'organization': x['officers'] = []
        parties.append(x); return x
    first = None; ent = {}
    for i, e in enumerate(p['policy']['named_insureds']):
        x = party('organization', f'policy.named_insureds[{i}].name', ['named_insured' if i == 0 else 'co_insured'], f'policy.named_insureds[{i}]',
                  f'policy.named_insureds[{i}].fein', addr_list=e.get('addresses'), other=e.get('other_names'))
        ent[e['entity_id']] = x; first = first or x
        if i: links.append({'from': x['party_id'], 'to': first['party_id'], 'type': 'co_insured', 'declared': True, 'evidence': f'policy.named_insureds[{i}]'})
    for i, e in enumerate(p['records']['entities_in_records']):
        if e['entity_id'] in ent: ent[e['entity_id']]['roles'].append('employer_in_records'); continue
        ent[e['entity_id']] = party('organization', f'records.entities_in_records[{i}].name', ['employer_in_records'], f'records.entities_in_records[{i}]',
                                    f'records.entities_in_records[{i}].fein', addr_list=e.get('addresses'), other=e.get('other_names'))
    workers = {w['worker_id']: (i, w) for i, w in enumerate(p['workers'])}
    for i, o in enumerate(p['officers']):
        name_path = f"workers[{workers[o['worker_id']][0]}].name" if o.get('worker_id') else f'officers[{i}].name'
        company = ent.get(o.get('entity_id') or (workers[o['worker_id']][1].get('entity_id') if o.get('worker_id') else None)) or first
        company['officers'].append({k: v for k, v in {'name': val(get(name_path)), 'title': val(o.get('title')), 'evidence': name_path,
                                                      'addresses': addrs(f'officers[{i}].addresses', o.get('addresses')) or None}.items() if v})
    subs = {}
    for i, s in enumerate(p['subcontractors']):
        kind = 'person' if val(s.get('ssn_last4')) and not val(s.get('fein')) else 'organization'
        x = party(kind, f'subcontractors[{i}].legal_name', ['subcontractor'], f'subcontractors[{i}]', f'subcontractors[{i}].fein', f'subcontractors[{i}].ssn_last4', s.get('addresses'))
        subs[s['sub_id']] = x
        links.append({'from': x['party_id'], 'to': first['party_id'], 'type': 'subcontract', 'declared': True, 'evidence': f'subcontractors[{i}].payments'})
        for j, c in enumerate(s.get('coverage', [])):
            nm = val(c.get('insured_name_on_certificate'))
            if nm and nm.upper() != (val(s['legal_name']) or '').upper():
                # a name printed on several certificates is sent once
                y = next((q for q in parties if 'certificate_insured' in q['roles'] and q['names'][0]['name'].upper() == nm.upper()), None)
                if y is None:
                    y = party('organization', f'subcontractors[{i}].coverage[{j}].insured_name_on_certificate', ['certificate_insured'], f'subcontractors[{i}].coverage[{j}]')
                    links.append({'from': y['party_id'], 'to': x['party_id'], 'type': 'named_on_certificate_for', 'declared': True, 'evidence': f'subcontractors[{i}].coverage[{j}]'})
    for i, x_ in enumerate(p['payees_1099']):
        kind = 'person' if val(x_.get('ssn_last4')) and not val(x_.get('fein')) else 'organization'
        x = party(kind, f'payees_1099[{i}].name', ['payee_1099'], f'payees_1099[{i}]', f'payees_1099[{i}].fein', f'payees_1099[{i}].ssn_last4', x_.get('addresses'))
        links.append({'from': x['party_id'], 'to': first['party_id'], 'type': 'paid_on_1099', 'declared': True, 'evidence': f'payees_1099[{i}].amount'})
    for i, l in enumerate(p.get('leased_labor', [])):
        x = party('organization', f'leased_labor[{i}].firm_name', ['leased_labor_provider'], f'leased_labor[{i}]', f'leased_labor[{i}].fein',
                  addr_list=l.get('firm_addresses'), addr_field='firm_addresses')
        subs[l['firm_id']] = x
        links.append({'from': first['party_id'], 'to': x['party_id'], 'type': 'leased_from', 'declared': True, 'evidence': f'leased_labor[{i}].invoices'})
    refs = {}
    for i, o in enumerate(p['records']['other_parties']):
        target = ent.get(o['related_to']) or subs.get(o['related_to']) or refs.get(o['related_to'])
        nm = val(o['name']) or ''
        is_person = o['role'] == 'subcontractor_officer' or (o['role'] == 'other' and not re.search(r'\b(LLC|LP|Inc|Corp|Company|Co)\b', nm))
        if is_person and target is not None and target['kind'] == 'organization':
            # a person named with a company is listed among its officers
            target['officers'].append({k: v for k, v in {'name': nm, 'title': val(o.get('title')), 'evidence': f'records.other_parties[{i}].name'}.items() if v})
            continue
        x = party('person' if is_person else 'organization', f'records.other_parties[{i}].name', [o['role']], f'records.other_parties[{i}]',
                  f'records.other_parties[{i}].fein', f'records.other_parties[{i}].ssn_last4', o.get('addresses'))
        refs[o['party_ref']] = x
        if target: links.append({'from': x['party_id'], 'to': target['party_id'], 'type': ROLE_LINK.get(o['role'], 'related_to'), 'declared': True, 'evidence': f'records.other_parties[{i}]'})
    for i, e in enumerate(p['policy'].get('endorsements', [])):
        if val(e.get('change_type')) == 'named_insured':
            added = next((q for q in parties if any(nm_['name'] and nm_['name'].lower() in (val(e.get('detail')) or '').lower() for nm_ in q['names'])), None)
            for l in links:
                if added and l['from'] == added['party_id'] and l['type'] == 'co_insured': l.update(from_date=val(e.get('effective_date')), evidence=f'policy.endorsements[{i}]')
    for q in parties:
        k = (known or {}).get(norm(q['names'][0]['name']))
        if k: q['known_match'] = k
        for o in q.get('officers', []):
            ko = (known or {}).get(norm(o['name']))
            if ko: o['known_match'] = ko
    for q in parties:
        if q['kind'] == 'organization' and not q['officers']: q.pop('officers')
    h = p['header']; app = h.get('application_id')
    req = {'request_id': f"REQ-{h['audit_id']}", 'case_id': app or h['audit_id'], 'trigger': 'new_business' if app else 'audit', 'format_version': FORMAT,
           'line': h['line'], 'policy_period': {'from': val(p['policy']['period']['effective_date']), 'to': val(p['policy']['period']['expiration_date'])},
           'states': [val(s) for s in p['policy']['states_3a']], 'parties': parties, 'links': links}
    return req, unresolved(req, get)


def unresolved(req, get):
    """Evidence paths that do not resolve in the payload."""
    bad = []
    paths = [nm['evidence'] for q in req['parties'] for nm in q['names']] + [a['evidence'] for q in req['parties'] for a in q.get('addresses', [])]
    paths += [o['evidence'] for q in req['parties'] for o in q.get('officers', [])] + [l['evidence'] for l in req['links']]
    for path in paths:
        try: get(path)
        except Exception: bad.append(path)
    return bad


def suite():
    """Requests and responses for every case and application, in order of audit date, carrying known matches and prior flags."""
    sys.path.insert(0, HERE); import matching_response as MR
    items = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'cases', '*', 'expected', 'payload.json'))) + sorted(glob.glob(os.path.join(ROOT, 'applications', '*', 'application.json'))):
        p = json.load(open(f)); r = f.replace('payload.json', 'result.json')
        when = json.load(open(r))['header']['run']['completed_at'][:10] if f.endswith('payload.json') else '2026-12-01'
        items.append((when, f, p))
    items.sort(key=lambda x: x[0])
    known, flags_seen, out = {}, [], []
    for when, f, p in items:
        k_case = dict(known)
        pa = p.get('prior_audit') or {}
        if pa and p['policy']['named_insureds']:
            ni = p['policy']['named_insureds'][0]; nm = val(ni['name'])
            end = val(pa.get('period_end')) if isinstance(pa.get('period_end'), dict) else pa.get('period_end')
            k_case.setdefault(norm(nm), {'mdm_party_id': None, 'matched_on': end, 'matched_by': 'fein', 'confidence': 0.99,
                                         'attributes_at_match': {k: v for k, v in {'legal_name': nm, 'fein': val(ni.get('fein')),
                                                                 'street': (val(ni['addresses'][0]['address']) or {}).get('street') if ni.get('addresses') else None}.items() if v},
                                         'source': 'prior_audit', 'auditor_decision': 'confirmed'})
        req, bad = build(p, k_case)
        names_here = {norm(nm['name']) for q in req['parties'] for nm in q['names']} | {norm(o['name']) for q in req['parties'] for o in q.get('officers', [])}
        pf = [{k: v for k, v in fl.items() if not k.startswith('_')} for fl in flags_seen if fl['_names'] & names_here]
        resp, intel = MR.build(req, pf)
        if f.endswith('payload.json'):
            r_ = json.load(open(f.replace('payload.json', 'result.json')))
            intel['inputs']['audit_result'] = {'audit_id': r_['header']['audit_id'], 'outcome': r_['outcome']['code'], 'findings': sorted({x['finding_id'] for x in r_['findings']}, key=lambda x: int(x[1:]))}
        for q, r_ in zip(req['parties'], resp['per_party']):
            if r_['resolution_status'] == 'resolved':
                a0 = (q.get('addresses') or [{}])[0]
                known[norm(q['names'][0]['name'])] = {'mdm_party_id': r_['mdm_party_id'], 'matched_on': when, 'matched_by': r_.get('matched_by', 'name'), 'confidence': r_['confidence'],
                                                      'attributes_at_match': {k: v for k, v in {'legal_name': q['names'][0]['name'], 'fein': q.get('fein'), 'ssn_last4': q.get('ssn_last4'), 'street': a0.get('street')}.items() if v},
                                                      'source': req['case_id'], 'auditor_decision': 'confirmed'}
            for o in q.get('officers', []):
                known[norm(o['name'])] = {'mdm_party_id': MR.mdm_of(o['name']), 'matched_on': when, 'matched_by': 'name_and_company', 'confidence': 0.9,
                                          'attributes_at_match': {k: v for k, v in {'name': o['name'], 'company': q['names'][0]['name'], 'street': ((o.get('addresses') or [{}])[0]).get('street')}.items() if v},
                                          'source': req['case_id'], 'auditor_decision': 'confirmed'}
        for fl in intel['flags']:
            if not fl.get('previously_reported'):
                flags_seen.append({'flag_id': fl['flag_id'], 'type': fl['type'], 'raised_in': req['case_id'], 'raised_on': when,
                                   'decision': 'confirmed' if fl['severity'] == 'high' else 'noted', '_names': set(MR.flag_names(fl['flag_id']))})
        folder = os.path.dirname(f)
        for old_name in ('matching_request.json', 'matching_response.json'):
            if os.path.exists(os.path.join(folder, old_name)): os.remove(os.path.join(folder, old_name))
        json.dump(req, open(os.path.join(folder, 'mdm_request.json'), 'w'), indent=1)
        json.dump(resp, open(os.path.join(folder, 'mdm_response.json'), 'w'), indent=1)
        json.dump(intel, open(os.path.join(folder, 'party_intelligence.json'), 'w'), indent=1)
        out.append((req['case_id'], len(req['parties']), sum(1 for q in req['parties'] if q.get('known_match')), len(pf),
                    sum(1 for r_ in resp['per_party'] if r_.get('reused')), [(c['type'], c['recommended_action'], c.get('previously_reported', False)) for c in intel['flags']], bad))
    return out


if __name__ == '__main__':
    if sys.argv[1] == '--suite':
        for row in suite(): print(row)
        sys.exit()
    req, bad = build(json.load(open(sys.argv[1])))
    print(json.dumps(req, indent=1) if len(sys.argv) > 2 else f"{req['case_id']}: parties {len(req['parties'])}, links {len(req['links'])}, evidence paths that do not resolve {len(bad)} {bad[:3]}")
