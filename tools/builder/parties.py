"""The party master and its placeholders.

Every organization and person a case mentions is recorded once in reference/parties.json. A case definition
refers to a party fact with a placeholder, which load_spec replaces with the value from the master:

| Placeholder | Value |
| --- | --- |
| {{ORG-0001:legal_name}} | The legal name. People use {{PER-0001:name}} |
| {{ORG-0001:names.2}} | The third entry in the party's names, for a trade name or a printed variant |
| {{ORG-0001:fein}}, {{PER-0002:tin}}, {{ORG-0001:phone}} | Employer number, tax number as printed, phone |
| {{ORG-0002:mailing.street}} | Street of the address with that use: street, mailing or location |
| {{ORG-0002:mailing.csz}} | City, state and ZIP written as "Woodstock, GA 30188" |
| {{ORG-0002:mailing.csz2}} | City, state and ZIP written as "Woodstock GA 30188" |

A placeholder may end in |upper to print the value in capitals.
"""
import json, os, re, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOKEN = re.compile(r'\{\{([A-Z]{3}-\d{4}):([a-z_0-9\.]+)(\|upper)?\}\}')
_master = None

def master():
    global _master
    if _master is None: _master = json.load(open(os.path.join(ROOT, 'reference', 'parties.json')))
    return _master

def index():
    m = master(); return {p['party_id']: p for p in m['organizations'] + m['people'] + m.get('registry_only', [])}

def value(party, field):
    head, _, rest = field.partition('.')
    if head in ('legal_name', 'name'): return party.get('legal_name') or party['name']
    if head == 'names': return party['names'][int(rest)]['name']
    if head in ('fein', 'tin', 'phone'): return party[{'tin': 'tin_printed'}.get(head, head)]
    addr = next((a for a in party.get('addresses', []) if a['use'] == head), None)
    if addr is None: raise KeyError(f"{party['party_id']} has no {head} address")
    if rest in ('street', 'city', 'state', 'zip'): return addr[rest]
    if rest == 'csz': return f"{addr['city']}, {addr['state']} {addr['zip']}"
    if rest == 'csz2': return f"{addr['city']} {addr['state']} {addr['zip']}"
    raise KeyError(field)

def expand(obj, idx=None):
    idx = idx or index()
    if isinstance(obj, str):
        def sub(mo):
            v = value(idx[mo[1]], mo[2]); return v.upper() if mo[3] else v
        return TOKEN.sub(sub, obj)
    if isinstance(obj, list): return [expand(x, idx) for x in obj]
    if isinstance(obj, dict): return {k: expand(v, idx) for k, v in obj.items()}
    return obj

def load_spec(path):
    """Reads a case definition and fills every party placeholder from the master."""
    return expand(json.load(open(path)))
