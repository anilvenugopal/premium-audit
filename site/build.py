"""Builds the method page and the examples viewer from the case suite.

Usage: python site/build.py
Writes dist/premium-audit.html (the method page) and dist/premium-audit-examples.html (the examples viewer).
The method page holds every case with its payload, result, documents and party matching request and response,
the new business application W24, and the party networks drawn from the party master.
"""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, 'site'); DIST = os.path.join(ROOT, 'dist')
sys.path.insert(0, os.path.join(ROOT, 'tools')); import matching_response as MR; import compare_to_key as CK

FLAG = {k: v[0] for k, v in MR.FLAG.items()}


def engine_summary(folder):
    """The engine result of a case beside the answer key: what the payload route gave, and each difference with the reason when it is accepted."""
    ep = os.path.join(folder, 'engine', 'result.json')
    if not os.path.exists(ep): return None
    key = json.load(open(os.path.join(folder, 'expected', 'result.json'))); eng = json.load(open(ep)); diffs = CK.compare(folder) or []
    one = lambda r: {'premium': r['premium']['final_premium'], 'standard': r['premium']['standard_premium'], 'outcome': r['outcome']['code'], 'review_items': [i['item_id'] for i in r['outcome']['review_items']],
                     'findings': [{'id': f['instance_id'], 'status': f['status'], 'exposure': f.get('exposure_change'), 'premium': f.get('premium_change')} for f in r['findings']]}
    hp = os.path.join(folder, 'engine', 'hitl_result.json'); out = {'key': one(key), 'engine': one(eng), 'profile': eng['header'].get('profile'), 'differences': [{'path': d['path'], 'key': d['key'], 'engine': d['engine'], 'reason': d['accepted']} for d in diffs if d['path'] != '/steps']}
    if os.path.exists(hp):
        h = json.load(open(hp)); out['after_decisions'] = {'open_items': len(h['outcome']['review_items']), 'overrides': len(h.get('overrides', [])), 'review': h['review']['decision'], 'premium': h['premium']['final_premium'], 'outcome': h['outcome']['code']}
    return out


def case_entries():
    out = []
    for folder in sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*'))):
        spec = json.load(open(os.path.join(folder, 'spec.json'))); case = spec['case']
        L = json.load(open(os.path.join(folder, 'labels', 'documents.json')))['labels']
        docs = {l['document_id']: {'file': l.get('attachment') or l['file'], 'type': next((pg['doc_type'] for pg in l['pages'] if pg['doc_type'] != 'blank_page'), 'blank_page'),
                                   'rendering': 'attachment' if l.get('attachment') else l.get('rendering', 'native')} for l in L}
        party = {k: json.load(open(os.path.join(folder, 'expected', f'{f}.json'))) for k, f in (('mdm_request', 'mdm_request'), ('mdm_response', 'mdm_response'), ('intel', 'party_intelligence'))}
        subs = [('first/', ' first audit', '-first'), ('', ' revision', '-revised')] if os.path.isdir(os.path.join(folder, 'expected', 'first')) else [('', '', '')]
        for sub, lab, key in subs:
            p = json.load(open(os.path.join(folder, 'expected', sub, 'payload.json'))); r = json.load(open(os.path.join(folder, 'expected', sub, 'result.json')))
            ni = p['policy']['named_insureds'][0]; a = (ni['addresses'][0]['address']['value'] if ni.get('addresses') else {})
            eng = engine_summary(folder) if sub == '' and key in ('', '-revised') else None
            out.append({'key': case.lower() + key, 'label': case + lab, **({'engine': eng} if eng else {}), 'tests': (spec.get('guide') or {}).get('summary', ''), 'insured': ni['name']['value'], 'city': f"{a.get('city', '')}, {a.get('state', '')} {a.get('zip', '')}".strip(', '),
                        'payload': p, 'result': r, 'docs': docs, **party})
    for folder in sorted(glob.glob(os.path.join(ROOT, 'applications', '*'))):
        if not os.path.exists(os.path.join(folder, 'application.json')): continue
        app = json.load(open(os.path.join(folder, 'application.json'))); ni = app['policy']['named_insureds'][0]; a = ni['addresses'][0]['address']['value']
        out.append({'key': 'w24', 'label': 'W24 application', 'tests': 'A new business application from a company formed at the address of W8\u2019s cancelled insured, under the same officer. The application says it never operated under another name or at this address. The matching service should find the predecessor and refer the account to underwriting.', 'insured': ni['name']['value'], 'city': f"{a['city']}, {a['state']} {a['zip']}", 'payload': None, 'result': None, 'docs': {},
                    **{k: json.load(open(os.path.join(folder, f'{f}.json'))) for k, f in (('mdm_request', 'mdm_request'), ('mdm_response', 'mdm_response'), ('intel', 'party_intelligence'))}})
    return out


def network():
    M = MR.M; P = MR.PARTIES
    name = lambda pid: P[pid].get('legal_name') or P[pid].get('name')
    cases_of = lambda pid: sorted({c['case'] for c in P.get(pid, {}).get('cases', [])}, key=lambda c: int(c[1:]))
    clusters = []
    for c in M['clusters']:
        mem = set(c['members'])
        edges = [{'from': l['from'], 'to': l['to'], 'type': l['type'], 'visible': l.get('visible_in'), 'label': l.get('title') or l['type'].replace('_', ' ').capitalize()}
                 for l in M['links'] if l['from'] in mem and l['to'] in mem and l['type'] not in ('none', 'unknown')]
        sev, act = MR.FLAG[c['type']][1], (MR.FLAG[c['type']][2] or MR.ACTION[c['effect']])
        clusters.append({'id': c['cluster_id'], 'flag': FLAG[c['type']], 'action': act, 'why': c['why'],
                         'cases': sorted({x for m in c['members'] for x in cases_of(m)}, key=lambda x: int(x[1:])),
                         'members': [{'id': m, 'name': name(m), 'person': m.startswith('PER'), 'registry_only': m.startswith('REG')} for m in c['members']],
                         'edges': edges, 'chain': [dict(e, name=name(e['party'])) for e in c.get('chain', [])]})
    distinctions = [{'a': name(l['from']), 'b': name(l['to']), 'cases': sorted(set(cases_of(l['from']) + cases_of(l['to'])), key=lambda x: int(x[1:])),
                     'reason': l.get('test', 'Different parties')} for l in M['links'] if l['type'] == 'none' and l['from'] in P and l['to'] in P]
    shared = []
    for p in M['people']:
        cs = cases_of(p['party_id'])
        if len(cs) > 1:
            roles = [f"{l.get('title') or l['type'].replace('_', ' ')}, {name(l['to'])}" for l in M['links'] if l['from'] == p['party_id'] and l['to'] in P and l['type'] in ('officer_of', 'owner_of')]
            shared.append({'name': p['name'], 'roles': roles or [c['role'].replace('_', ' ') for c in p['cases']], 'cases': cs})
    return {'clusters': clusters, 'distinctions': distinctions, 'shared_people': shared}


def main():
    os.makedirs(DIST, exist_ok=True)
    data = case_entries(); net = network(); know = open(os.path.join(SITE, 'knowledge.json')).read()
    enc = lambda o: json.dumps(o, separators=(',', ':')).replace('</', '<\\/')
    js = open(os.path.join(SITE, 'site.js')).read().replace('__DATA__', enc(data)).replace('__NET__', enc(net)).replace('__KNOW__', know.replace('</', '<\\/'))
    page = open(os.path.join(SITE, 'shell.html')).read().replace('__SCRIPT__', js)
    open(os.path.join(DIST, 'premium-audit.html'), 'w').write(page)
    viewer = open(os.path.join(SITE, 'viewer_template.html')).read().replace('__DATA__', enc([{k: v for k, v in d.items() if k not in ('mdm_request', 'mdm_response', 'intel')} for d in data if d['payload']]))
    open(os.path.join(DIST, 'premium-audit-examples.html'), 'w').write(viewer)
    print(f"method page {len(page) / 1e6:.2f} MB with {len(data)} entries, {len(net['clusters'])} networks; examples viewer {len(viewer) / 1e6:.2f} MB")


if __name__ == '__main__':
    main()
