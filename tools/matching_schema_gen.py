"""Writes the JSON Schemas for the MDM request and response, format 0.3, and the party intelligence result, format 0.1."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = {'type': 'string'}; D = {'type': 'string', 'format': 'date'}; N = {'type': 'number', 'minimum': 0, 'maximum': 1}
def obj(props, req=(), desc=None):
    o = {'type': 'object', 'properties': props, 'additionalProperties': False}
    if req: o['required'] = list(req)
    if desc: o['description'] = desc
    return o
def arr(item, desc=None): return {'type': 'array', 'items': item, **({'description': desc} if desc else {})}
ADDR = obj({'street': S, 'city': S, 'state': S, 'zip': S, 'use': {'enum': ['street', 'mailing', 'location']}, 'evidence': S}, ['street', 'city', 'state', 'use', 'evidence'])
KNOWN = obj({'mdm_party_id': {'type': ['string', 'null']}, 'matched_on': D, 'matched_by': {'enum': ['fein', 'name_and_address', 'name', 'name_and_company']},
             'confidence': N, 'attributes_at_match': {'type': 'object', 'additionalProperties': {'type': ['string', 'null']}},
             'registry_ref': obj({'jurisdiction': S, 'control_number': S}), 'source': S,
             'auditor_decision': {'enum': ['confirmed', 'rejected', 'pending']}}, ['matched_on', 'matched_by', 'attributes_at_match', 'auditor_decision'],
            'What the carrier already knows about this party. The service re-resolves the party only when its attributes have changed since this match')
OFFICER = obj({'name': S, 'title': S, 'evidence': S, 'addresses': arr(ADDR), 'known_match': KNOWN}, ['name', 'evidence'])
ROLES = ['named_insured', 'co_insured', 'employer_in_records', 'subcontractor', 'certificate_insured', 'payee_1099', 'leased_labor_provider',
         'landlord', 'guarantor', 'parent_company', 'registered_agent', 'subcontractor_officer', 'gc_principal', 'program_sponsor', 'other']
LINKS = ['subcontract', 'co_insured', 'leased_from', 'paid_on_1099', 'named_on_certificate_for', 'landlord_of', 'guarantor_for', 'parent_of', 'agent_for', 'gc_principal', 'related_to']
FLAGS = ['holding_company', 'family_enterprise', 'project_entity', 'successor_evasion', 'undeclared_affiliation', 'officer_network', 'gc_sub_arbitrage']
request = {'$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': 'mdm.request.v0.3', 'title': 'MDM request, version 0.3',
  'description': 'One request per audit or application: the parties the records name, their officers, the links the records declare, and the known match for each party matched before. Identity only: patterns and actions belong to party intelligence.',
  **obj({'request_id': S, 'case_id': S, 'trigger': {'enum': ['audit', 'new_business', 'renewal']}, 'format_version': {'const': '0.3'}, 'line': {'enum': ['WC', 'GL']},
         'policy_period': obj({'from': D, 'to': D}, ['from', 'to']), 'states': arr(S),
         'parties': arr(obj({'party_id': S, 'kind': {'enum': ['organization', 'person']}, 'roles': arr({'enum': ROLES}),
                             'names': arr(obj({'name': S, 'type': {'enum': ['legal', 'trade', 'as_printed']}, 'evidence': S}, ['name', 'type', 'evidence'])),
                             'fein': {'type': 'string', 'pattern': r'^\d{2}-\d{7}$'}, 'ssn_last4': {'type': 'string', 'pattern': r'^\d{4}$'},
                             'addresses': arr(ADDR), 'officers': arr(OFFICER), 'known_match': KNOWN}, ['party_id', 'kind', 'roles', 'names'])),
         'links': arr(obj({'from': S, 'to': S, 'type': {'enum': LINKS}, 'declared': {'type': 'boolean'}, 'from_date': D, 'evidence': S}, ['from', 'to', 'type', 'declared', 'evidence']))},
        ['request_id', 'case_id', 'trigger', 'format_version', 'line', 'parties', 'links'])}
EV = {'type': 'object'}
EVENTS = arr(obj({'event': S, 'date': D}, ['event', 'date']))   # dated facts the registry and the carrier's book hold about a party
REL = obj({'party_a': S, 'party_b': S, 'signal': {'enum': ['officer_overlap', 'nickname_match', 'address_continuity', 'name_similarity', 'ownership']},
            'declared': {'type': 'boolean'}, 'confidence': N, 'evidence': arr(EV)}, ['party_a', 'party_b', 'signal', 'declared', 'evidence'])
response = {'$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': 'mdm.response.v0.3', 'title': 'MDM response, version 0.3',
  'description': 'Who is who: each party resolved to a master record, parties found beyond the request, relationships with their evidence, and pairs judged to be different parties. MDM makes no judgement about the audit.',
  **obj({'response_id': S, 'request_id': S, 'case_id': S, 'format_version': {'const': '0.3'}, 'sources_searched': arr(S),
         'per_party': arr(obj({'party_id': S, 'mdm_party_id': {'type': ['string', 'null']}, 'resolution_status': {'enum': ['resolved', 'partial', 'not_resolved', 'ambiguous']},
                               'matched_by': S, 'confidence': N, 'reused': {'type': 'boolean'}, 'changes_since_known': arr(S), 'registry': EV, 'events': EVENTS, 'signals': arr(S),
                               'candidates': arr(EV), 'officers': arr(EV)}, ['party_id', 'mdm_party_id', 'resolution_status', 'reused'])),
         'found_parties': arr(obj({'mdm_party_id': S, 'kind': {'enum': ['organization', 'person']}, 'name': S, 'source': S, 'status': S, 'formed': S, 'events': EVENTS, 'carrier_book': obj({'insured': {'type': 'boolean'}}, ['insured'])}, ['mdm_party_id', 'kind', 'name', 'source'])),
         'relationships': arr(REL), 'distinctions': arr(obj({'party_a': S, 'party_b': S, 'reason': S}, ['party_a', 'party_b', 'reason']))},
        ['response_id', 'request_id', 'case_id', 'format_version', 'per_party', 'found_parties', 'relationships', 'distinctions'])}
PRIOR = obj({'flag_id': S, 'type': {'enum': FLAGS}, 'raised_in': S, 'raised_on': D, 'decision': {'enum': ['confirmed', 'noted', 'dismissed']}}, ['flag_id', 'type', 'raised_in', 'decision'])
intelligence = {'$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': 'party_intelligence.result.v0.1', 'title': 'Party intelligence result, version 0.1',
  'description': 'Whether the parties and relationships MDM returned matter for the audit: each pattern with its severity, recommended action and evidence, and the effect on the audit. It never changes the premium.',
  **obj({'result_id': S, 'case_id': S, 'format_version': {'const': '0.1'},
         'inputs': obj({'mdm_request_id': S, 'mdm_response_id': S, 'audit_result': obj({'audit_id': S, 'outcome': S, 'findings': arr(S)}), 'prior_flags': arr(PRIOR)}, ['mdm_request_id', 'mdm_response_id', 'prior_flags']),
         'flags': arr(obj({'flag_id': S, 'type': {'enum': FLAGS}, 'parties': arr(S), 'severity': {'enum': ['info', 'review', 'high']},
                           'recommended_action': {'enum': ['none', 'aggregate_exposure_for_underwriting', 'hold_for_auditor', 'refer_underwriting']}, 'why': S,
                           'based_on': arr({'type': 'integer'}, 'Positions of the relationships in the MDM response this pattern rests on'),
                           'successor_chain': arr(obj({'party': S, 'event': S, 'date': D}, ['party', 'event', 'date'])),
                           'previously_reported': {'type': 'boolean'}, 'prior_decision': S}, ['flag_id', 'type', 'parties', 'severity', 'recommended_action', 'based_on'])),
         'audit_effect': obj({'hold_for_auditor': {'type': 'boolean'}, 'refer_underwriting': {'type': 'boolean'}, 'premium_changed': {'const': False}}, ['hold_for_auditor', 'refer_underwriting', 'premium_changed'])},
        ['result_id', 'case_id', 'format_version', 'inputs', 'flags', 'audit_effect'])}
for name, s in (('mdm.request.v0.3', request), ('mdm.response.v0.3', response), ('party_intelligence.result.v0.1', intelligence)):
    json.dump(s, open(os.path.join(ROOT, 'schemas', f'{name}.schema.json'), 'w'), indent=1)
print('written')
