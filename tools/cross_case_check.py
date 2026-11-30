"""Checks party facts across cases, against the party master.

| Check | Confirms |
| --- | --- |
| references | Every party reference in each case definition resolves |
| master | No duplicate IDs, every link and cluster names real parties, each employer number belongs to one party |
| numbers | Every employer number printed in a case belongs to a party the master places in that case |
| people | Every master person named in a case's documents is recorded for that case, and every person who signs or holds an office is in the master or on the payroll |
| matching | Every party sent to matching for a case can be found in that case's expected payload, which the matching request is built from |
| workers | No Social Security number or full name is shared by people working for different companies |

Usage: python tools/cross_case_check.py cases/<folder> [cases/<folder> ...]
"""
import json, os, re, sys, glob, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'builder'))
from parties import load_spec, index, TOKEN

def doc_text(folder):
    out = []
    for f in sorted(os.listdir(f'{folder}/documents')):
        p = f'{folder}/documents/{f}'
        if f.endswith('.pdf'): out.append(subprocess.run(['pdftotext', p, '-'], capture_output=True, text=True).stdout)
        elif f.endswith(('.csv', '.eml')): out.append(open(p, encoding='utf-8', errors='replace').read())
        elif f.endswith('.xlsx'):
            import openpyxl; out.append(' '.join(str(c.value) for ws in openpyxl.load_workbook(p).worksheets for r in ws.iter_rows() for c in r if c.value is not None))
        elif f.endswith('.docx'):
            import docx; out.append('\n'.join(x.text for x in docx.Document(p).paragraphs))
    return '\n'.join(out)

def run(folders):
    errors, warnings = collections.defaultdict(list), collections.defaultdict(list)
    M = json.load(open(os.path.join(HERE, '..', 'reference', 'parties.json'))); idx = index()
    P = M['organizations'] + M['people']; ids = [p['party_id'] for p in P + M.get('registry_only', [])]
    for i, n in collections.Counter(ids).items():
        if n > 1: errors['master'].append(f'{i} is used {n} times')
    for l in M['links']:
        for e in (l['from'], l['to']):
            if e not in idx: errors['master'].append(f"link {l['from']} {l['type']} {l['to']}: {e} is not a party")
    for c in M['clusters']:
        for e in c['members']:
            if e not in idx: errors['master'].append(f"cluster {c['cluster_id']}: {e} is not a party")
    owners = collections.defaultdict(set)
    for p in M['organizations']:
        if p.get('fein'): owners[p['fein']].add(p['party_id'])
    for n, s in owners.items():
        if len(s) > 1: errors['master'].append(f'employer number {n} belongs to {sorted(s)}')
    by_number = {n: next(iter(s)) for n, s in owners.items()}
    workers = collections.defaultdict(set); names = collections.defaultdict(set)
    audit_ids = collections.defaultdict(list)   # every case has its own audit ID
    for folder in folders:
        raw = open(f'{folder}/spec.json').read(); spec = json.load(open(f'{folder}/spec.json')); case = spec['case']
        audit_ids[spec['audit']['audit_id']].append(case)
        for m in TOKEN.finditer(raw):
            if m[1] not in idx: errors['references'].append(f'{case}: {m[0]} names no party')
        try: s = load_spec(f'{folder}/spec.json')
        except Exception as e: errors['references'].append(f'{case}: does not resolve ({e})'); continue
        in_case = {p['party_id'] for p in P if any(c['case'] == case for c in p.get('cases', []))}
        text = doc_text(folder)
        for n in set(re.findall(r'\b\d{2}-\d{7}\b', text)):
            owner = by_number.get(n)
            if owner and owner not in in_case: errors['numbers'].append(f'{case}: prints {n}, which belongs to {owner} ({idx[owner]["legal_name"]}), not a party of this case')
        for p in M['people']:
            if p['name'] in text and p['party_id'] not in in_case: errors['people'].append(f"{case}: names {p['name']} ({p['party_id']}) but the master does not place them in this case")
        # a person who signs, holds an office or is named on a form must be in the master or on the case's payroll
        known = {p['name'].lower() for p in M['people']} | {p['name'].lower() for p in s['people']}
        known |= {n['name'].split(',')[0].strip().lower() for o in M['organizations'] for n in o['names']}   # a company named as agent is not a person
        labs = json.load(open(f'{folder}/labels/documents.json'))['labels']
        for l in labs:
            for f in l['fields']:
                if re.match(r'(signature|w9_signer|signer_name|employer_signature|prepared_by|personnel\[\d+\]\.name|officer\[\d+\]\.name|agent_name|apprentice_name|employee_name)', f['field']):
                    nm = f['raw'].split(',')[0].strip()
                    if re.fullmatch(r"[A-Z][a-z]+(?: [A-Z][a-z'.-]+)+", nm) and nm.lower() not in known: errors['people'].append(f"{case}: {nm} signs or is named in {l['file']} but is in neither the master nor the payroll")
        payload = json.dumps(json.load(open(f'{folder}/expected/payload.json'))).lower()
        for pid in sorted(in_case):
            p = idx[pid]
            if not p.get('send_to_matching'): continue
            if any(c_['case'] == case and c_.get('in_officer_records') is False for c_ in p.get('cases', [])): continue   # left out of the officer records by design; the registry finds him
            if not any(n['name'].lower() in payload for n in p['names']):
                warnings['matching'].append(f"{case}: {p.get('legal_name') or p['name']} ({pid}) is sent to matching but is not in the expected payload")
        for per in s['people']:
            workers[per.get('ssn')].add((case, per['entity'], per['name'])); names[per['name'].lower()].add((case, per['entity']))
    # one master person may serve several companies under one number; anyone else must be unique
    shared = {p['name'].lower(): {c['case'] for c in p['cases']} for p in M['people']}
    for aid, cs in audit_ids.items():
        if len(cs) > 1: errors['references'].append(f'audit ID {aid} is used by {cs}')
    for ssn, who in workers.items():
        if ssn and len({(c, e) for c, e, _ in who}) > 1:
            nm = {n.lower() for _, _, n in who}
            if not (len(nm) == 1 and next(iter(nm)) in shared and {c for c, _, _ in who} <= shared[next(iter(nm))]):
                errors['workers'].append(f"Social Security number ending {ssn[-4:]} is used in {sorted(who)}")
    for n, where in names.items():
        if len(where) > 1 and not (n in shared and {c for c, _ in where} <= shared[n]): warnings['workers'].append(f'{n.title()} works for {sorted(where)}')
    return errors, warnings

if __name__ == '__main__':
    errors, warnings = run([f.rstrip('/') for f in sys.argv[1:]])
    checks = ['references', 'master', 'numbers', 'people', 'matching', 'workers']
    print('| Check | Errors | Warnings |'); print('| --- | --- | --- |')
    for c in checks: print(f'| {c} | {len(errors[c])} | {len(warnings[c])} |')
    for c in checks:
        for e in errors[c][:12]: print('ERROR', c, e)
        for w in warnings[c][:12]: print('warn ', c, w)
