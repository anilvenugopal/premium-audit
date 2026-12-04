"""Reads a payload. A payload value is an envelope with a status and a source. These helpers return the value, and
build the small records the rule library reads (policy, audit, carrier, claims) from the payload alone."""
import json, datetime as dt
from decimal import Decimal as D


def val(x):
    """The value of an envelope, or the thing itself. A value that is not stated is None."""
    if isinstance(x, dict) and 'status' in x and 'source' in x and 'value' in x: return x['value'] if x['status'] == 'stated' else None
    return x


def dec(x):
    v = val(x)
    return None if v is None else D(str(v))


def day(x):
    v = val(x)
    return dt.date.fromisoformat(v) if v else None


def strip(o):
    """A payload section with every envelope replaced by its value."""
    if isinstance(o, dict):
        if 'status' in o and 'source' in o and 'value' in o: return val(o)
        return {k: strip(v) for k, v in o.items()}
    if isinstance(o, list): return [strip(x) for x in o]
    return o


class Payload:
    """One payload, read once."""
    def __init__(self, path):
        self.path = path
        self.p = json.load(open(path))
        p = self.p; pol = p['policy']
        self.line = p['header']['line']
        self.eff, self.exp = day(pol['period']['effective_date']), day(pol['period']['expiration_date'])
        self.start, self.end = self.eff, self.exp - dt.timedelta(days=1)
        ap = pol.get('audit_period')
        if ap and val(ap.get('from')) and val(ap.get('to')): self.start, self.end = day(ap['from']), day(ap['to'])      # the audit period the carrier set, which the rule AUDIT-PERIOD accepted
        self.states_3a = [val(s) for s in pol['states_3a']]
        self.state = self.states_3a[0]
        self.carrier = val(pol['carrier']) if not isinstance(pol['carrier'], dict) or 'status' in pol['carrier'] else pol['carrier']
        self.named_ids = [n['entity_id'] for n in pol['named_insureds']]
        self.entities = {e['entity_id']: e for e in p['records']['entities_in_records']}
        for n in pol['named_insureds']: self.entities.setdefault(n['entity_id'], n)
        self.completed_on = val(p['audit_workflow']['completed_on'])
