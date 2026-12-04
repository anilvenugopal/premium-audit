"""Builds the data the method page reads.

Usage: python site/build.py
Writes dist/method-data.json: the definitions and reference tables for the method sections (site/knowledge.json), and the party networks drawn from the party master.
The server returns the file at /api/method. The sections themselves are code in tools/demo/static/js/method.js. The file holds no case result.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, 'site'); DIST = os.path.join(ROOT, 'dist')
sys.path.insert(0, os.path.join(ROOT, 'tools')); import matching_response as MR

FLAG = {k: v[0] for k, v in MR.FLAG.items()}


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
    net = network(); know = json.load(open(os.path.join(SITE, 'knowledge.json')))
    path = os.path.join(DIST, 'method-data.json')
    with open(path, 'w') as f: json.dump({'knowledge': know, 'network': net}, f, separators=(',', ':'))
    print(f"method data {os.path.getsize(path) / 1e3:.0f} KB with {len(net['clusters'])} networks")


if __name__ == '__main__':
    main()
