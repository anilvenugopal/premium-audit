"""Runs the payload route for one case folder and returns the result."""
import os, sys, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
from engine.evaluation import PayloadEvaluation, Profile
from engine.gl import GLPayloadEvaluation
from engine.reader import Payload
import dates as DATES
import citations as CIT
import rules as R


def apply_decisions(pl, decisions):
    """An auditor's decisions act on the facts, in memory. A period assigned to a record with no date gives every fact of the record that period. A conflict an auditor
    settled is no longer a conflict. A confirmation changes nothing. The payload file is not changed."""
    p = pl.p
    for d in decisions or []:
        iid = d['item_id']
        if d['decision'] == 'assign_period' and iid.startswith('RV-DATE-'):
            doc = iid[len('RV-DATE-'):]; per = {'kind': 'period', 'basis': 'auditor_decision', 'from': d['period']['from'], 'to': d['period']['to'], 'note': 'Period assigned by ' + d['decided_by']}
            def walk(o):
                if isinstance(o, dict):
                    if 'status' in o and 'source' in o and 'valid' in o:
                        src = o.get('source') or {}
                        if (src.get('document_id') == doc or any(x.get('document_id') == doc for x in src.get('parts', []))) and (o['valid'] or {}).get('kind') == 'unknown': o['valid'] = dict(per)
                    else:
                        for v in o.values(): walk(v)
                elif isinstance(o, list):
                    for v in o: walk(v)
            walk(p)
            for r in p['records']['received']:
                if r['document_id'] == doc:
                    mk = lambda v: {'status': 'stated', 'raw': None, 'value': v, 'confidence': None, 'source': {'source_class': 'derived', 'formula': 'The period an auditor assigned to the record', 'parts': []}, 'valid': None}
                    r['period_start'], r['period_end'], r['date_basis'] = mk(d['period']['from']), mk(d['period']['to']), 'inferred'
        elif d['decision'] == 'resolve_conflict' and iid.startswith('RV-CONFLICT-'):
            subject, attribute = iid[len('RV-CONFLICT-'):].rsplit('-', 1)[0].rsplit('-', 1)
            for t in p['timelines']:
                if t['subject'] == subject and t['attribute'] == attribute: t['conflicts'] = []


def _run(folder, profile, decisions):
    pl = Payload(os.path.join(folder, 'expected', 'payload.json'))
    apply_decisions(pl, decisions)
    cls = GLPayloadEvaluation if pl.line == 'GL' else PayloadEvaluation
    ev = cls(pl, profile or Profile(), decisions)
    dc = DATES.date_check(pl.p, pl.p['timelines'], ev.held_findings())
    result, figs = ev.result(date_check=dc)
    fp = hashlib.sha256(open(pl.path, 'rb').read()).hexdigest()
    result['header']['run'].update(run_id='engine', payload_fingerprint='sha256:' + fp, ruleset_fingerprint=ev.engine.cat.ruleset()['content_hash'], engine_version='payload-engine-0.1', model_calls=0)
    result['header']['profile'] = ev.profile.as_dict()
    dflt = lambda o: float(o) if hasattr(o, 'quantize') else str(o)
    result = json.loads(json.dumps(result, default=dflt)); result['header']['format_version'] = '0.3'
    CIT.add_citations(result, pl.p)
    R.resolve_inputs(result['trace'], pl.p)
    return result, ev


def run_case(folder, profile=None, decisions=None):
    """Runs the engine on a case. With an answer sheet it runs twice: once to list the review items, then again with each decision applied to the facts it answers."""
    if not decisions: return _run(folder, profile, None)
    first, _ = _run(folder, profile, None)
    items = {i['item_id']: i['text'] for i in first['outcome']['review_items']}; plan = []
    for d in decisions:
        if d['item_id'] not in items: raise SystemExit(f"{d['item_id']}: the engine lists no such review item. It lists {sorted(items)}")
        new = (f"The record covers {d['period']['from']} to {d['period']['to']}, as decided by {d['decided_by']}" if d['decision'] == 'assign_period'
               else f"The {d['use']} statement holds, as decided by {d['decided_by']}" if d['decision'] == 'resolve_conflict' else f"Not confirmed by {d['decided_by']}. The item stays open and the result does not change" if d['decision'] == 'decline' else 'Confirmed as it stands, with no change to the result')
        plan.append(dict(d, rule_id='DATE-CHECK', original_output=items[d['item_id']], new_output=new))
    return _run(folder, profile, plan)
