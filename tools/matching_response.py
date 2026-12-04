"""Builds the expected MDM response, format 0.3, and the expected party intelligence result, format 0.1, from the party master.

Two separate answers. MDM answers who is who: each party resolved to a master record, with whether its known match was
reused; parties found beyond the request; relationships between parties, with their signal and evidence; and pairs
judged to be different parties. Party intelligence reads MDM's answer with the audit result and the flags raised before,
and decides whether a pattern matters: its type, severity, recommended action and, for a successor, the chain of events.
Neither changes the premium.

The MDM response comes from the matching service (tools/engine/mdm_service.py), which reads the party master without the patterns the groups raised. The patterns in this file are
the expected answers of party intelligence: they are read from the groups of the master and are what the party intelligence engine (tools/engine/party_intelligence.py) is compared with.

Used by matching_request.py --suite, which builds the request and response for every case in order of audit date.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
INTEL_FORMAT = '0.1'
sys.path.insert(0, os.path.join(HERE, 'engine'))
import mdm_service as MS
from mdm_service import norm, nickname_of, mdm, MDM_FORMAT, SOURCES
M = json.load(open(os.path.join(ROOT, 'reference', 'parties.json')))
MASTER = MS.Master(M)
PARTIES = MASTER.parties
# cluster type in the master: (flag type, severity, recommended action)
FLAG = {'family_business': ('family_enterprise', 'info', 'aggregate_exposure_for_underwriting'),
        'holding_company': ('holding_company', 'info', 'none'),
        'hidden_subsidiary': ('undeclared_affiliation', 'high', 'hold_for_auditor'),
        'successor_company': ('successor_evasion', 'high', None),
        'shared_executive': ('officer_network', 'info', 'none'),
        'project_entity': ('project_entity', 'info', 'none')}
ACTION = {'hold': 'hold_for_auditor', 'refer_underwriting': 'refer_underwriting', 'note': 'none'}


def names_of(p): return MASTER.names_of(p)


def master_id(names, fein=None): return MASTER.master_id(names, fein)


def mdm_of(name): return mdm(master_id([name]))


def flag_names(flag_id):
    c = next((c for c in M['clusters'] if 'FL-' + c['cluster_id'][3:] == flag_id), None)
    return [n for m in (c['members'] if c else []) if m in PARTIES for n in names_of(PARTIES[m])]


def build(req, prior_flags=None):
    """The expected MDM response and the expected party intelligence result for one request. The MDM response is the service's. The flags are the patterns of the master's groups."""
    mdm_resp = MS.respond(req, MASTER)
    by_master, officers_in = {}, {}
    for e in mdm_resp['per_party']:
        pid = master_id([n['name'] for q in req['parties'] if q['party_id'] == e['party_id'] for n in q['names']], next((q.get('fein') for q in req['parties'] if q['party_id'] == e['party_id']), None))
        if pid: by_master.setdefault(pid, e['party_id'])
        for o in e.get('officers', []):
            opid = master_id([o['name']])
            if opid: officers_in.setdefault(opid, set()).add(pid)
    ref = lambda pid: by_master.get(pid) or mdm(pid)
    in_request = set(by_master); cross = mdm_resp['relationships']
    prior = {f['flag_id']: f for f in (prior_flags or [])}
    flags = []
    for c in [c for c in M['clusters'] if set(c['members']) & (in_request | set(officers_in))]:
        ftype, sev, act = FLAG[c['type']]
        act = act or ACTION[c['effect']]
        fid = 'FL-' + c['cluster_id'][3:]
        if prior.get(fid, {}).get('decision') == 'dismissed': continue
        flag = {'flag_id': fid, 'type': ftype, 'parties': [ref(m) for m in c['members']], 'severity': sev, 'recommended_action': act, 'why': c['why']}
        if c.get('chain'): flag['successor_chain'] = [dict(e, party=ref(e['party'])) for e in c['chain']]
        if fid in prior: flag['previously_reported'] = True; flag['prior_decision'] = prior[fid]['decision']
        flags.append(flag)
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
