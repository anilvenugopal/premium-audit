"""The matching service and party intelligence, as the pipeline runs them: no stored answer reaches either one, and a change of fact changes the decision."""
import os, re, sys, json, copy, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'engine')]
import pytest
import mdm_service as MS
import party_intelligence as PI
import matching_request as MQ
from engine.guard import forbidden, GuardError
import test_guard as G

MASTER = json.load(open(os.path.join(ROOT, 'reference', 'parties.json')))
ANSWER_FIELDS = ('type', 'effect', 'why', 'chain', 'status')


def request(case):
    return json.load(open(os.path.join(ROOT, 'cases', case, 'expected', 'mdm_request.json')))


# ---------------------------------------------------------------- what the two steps may read
def test_the_service_keeps_only_the_members_of_a_group():
    m = MS.Master(MASTER)
    assert m.related_groups and all(isinstance(g, list) and all(isinstance(x, str) for x in g) for g in m.related_groups)
    assert len(m.related_groups) == len(MASTER['clusters'])


def test_the_response_does_not_depend_on_the_patterns_stored_with_the_groups():
    """The patterns of the groups are rewritten to nonsense. The service gives the same response for every request."""
    spoiled = copy.deepcopy(MASTER)
    for c in spoiled['clusters']:
        c['type'], c['effect'], c['why'], c['status'] = 'nothing', 'nothing', 'nothing', 'nothing'; c.pop('chain', None)
    for f in sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*', 'expected', 'mdm_request.json')))[:24]:
        req = json.load(open(f))
        assert MS.respond(req, MS.Master(spoiled)) == MS.respond(req, MS.Master(MASTER)), f


@pytest.mark.parametrize('path', [os.path.join(ROOT, 'tools', 'engine', n) for n in ('mdm_service.py', 'party_intelligence.py')], ids=os.path.basename)
def test_neither_module_reads_a_pattern_from_the_groups(path):
    code = '\n'.join(G.code_lines(path))
    assert not re.search(r"\b(c|cluster|group)\[['\"](type|effect|why|chain|status)['\"]\]|\.get\(['\"](chain|effect|why)['\"]", code)
    if path.endswith('party_intelligence.py'): assert 'parties.json' not in code and 'clusters' not in code and 'open(' not in code
    else: assert code.count('clusters') == 1 and "c['members']" in code


def test_party_intelligence_runs_with_every_file_of_the_cases_and_the_master_closed():
    req = request('c09-office-services'); resp = MS.respond(req)
    with forbidden(os.path.join(ROOT, 'reference', 'parties.json'), os.path.join(ROOT, 'cases'), os.path.join(ROOT, 'applications')):
        out = PI.decide(req, resp, {'audit_id': 'A', 'outcome': 'complete_no_material_change', 'findings': ['F1']}, [])
        with pytest.raises(GuardError): open(os.path.join(ROOT, 'reference', 'parties.json'))
    assert [f['type'] for f in out['flags']] == ['successor_evasion']


# ---------------------------------------------------------------- the decisions, one fact at a time
def pair(signals, a='P1', b='P2', declared=False, officer='Pat Jones'):
    rels = [{'party_a': a, 'party_b': b, 'signal': s, 'declared': declared, 'confidence': 0.9,
             'evidence': ([{'officer': officer, 'source': 'XX_SOS', 'entity': 'A'}, {'officer': officer, 'source': 'XX_SOS', 'entity': 'B'}] if s == 'officer_overlap' else
                          [{'owner': 'A', 'owned': 'B', 'source': 'public_registry'}] if s == 'ownership' else [{'fact': s}])} for s in signals]
    return rels


def scene(rels, roles=('named_insured', 'subcontractor'), events=None, found=None, trigger='audit'):
    parties = [{'party_id': 'P1', 'kind': 'organization', 'roles': [roles[0]], 'names': [{'name': 'Alpha Inc', 'type': 'legal', 'evidence': 'x'}], 'officers': [{'name': 'Pat Jones'}]},
               {'party_id': 'P2', 'kind': 'organization', 'roles': [roles[1]], 'names': [{'name': 'Beta LLC', 'type': 'legal', 'evidence': 'x'}]}]
    req = {'request_id': 'REQ-T', 'case_id': 'T', 'trigger': trigger, 'parties': parties}
    per = [{'party_id': 'P1', 'mdm_party_id': 'MDM-O1', 'officers': [{'name': 'Pat Jones', 'mdm_party_id': 'MDM-P1'}], **({'events': events['P1']} if events and 'P1' in events else {})},
           {'party_id': 'P2', 'mdm_party_id': 'MDM-O2', **({'events': events['P2']} if events and 'P2' in events else {})}]
    resp = {'response_id': 'RSP-T', 'request_id': 'REQ-T', 'case_id': 'T', 'per_party': per, 'found_parties': found or [], 'relationships': rels, 'distinctions': []}
    return req, resp


def kinds(req, resp, audit=None, prior=None): return [(f['type'], f['recommended_action']) for f in PI.decide(req, resp, audit, prior)['flags']]


def test_one_officer_and_one_party_that_is_not_insured_is_a_family_enterprise():
    assert kinds(*scene(pair(['officer_overlap']), roles=('named_insured', 'landlord'))) == [('family_enterprise', 'aggregate_exposure_for_underwriting')]


def test_the_same_officer_over_two_insureds_is_an_officer_network():
    assert kinds(*scene(pair(['officer_overlap']), roles=('named_insured', 'named_insured'))) == [('officer_network', 'none')]


def test_ownership_makes_it_a_holding_company_whatever_else_is_shared():
    assert kinds(*scene(pair(['officer_overlap', 'ownership']), roles=('named_insured', 'co_insured'))) == [('holding_company', 'none')]


def test_a_subcontractor_with_the_same_officer_that_the_records_do_not_declare_is_an_affiliation():
    assert kinds(*scene(pair(['officer_overlap']), roles=('named_insured', 'subcontractor'))) == [('undeclared_affiliation', 'hold_for_auditor')]
    assert kinds(*scene(pair(['officer_overlap'], declared=True), roles=('named_insured', 'subcontractor'))) == [('family_enterprise', 'aggregate_exposure_for_underwriting')]


def test_a_relationship_with_no_officer_and_no_ownership_raises_nothing():
    assert kinds(*scene(pair(['name_similarity']), roles=('named_insured', 'landlord'))) == []


EV = {'P1': [{'event': 'insured_active', 'date': '2025-04-01'}], 'P2': [{'event': 'formed', 'date': '2025-10-15'}]}


def test_a_party_formed_after_the_other_was_known_is_a_successor_and_the_audit_is_held():
    req, resp = scene(pair(['officer_overlap', 'address_continuity']), roles=('named_insured', 'employer_in_records'), events=EV)
    out = PI.decide(req, resp, {'audit_id': 'A', 'outcome': 'complete_additional_premium', 'findings': ['F1']}, [])
    assert [(f['type'], f['recommended_action']) for f in out['flags']] == [('successor_evasion', 'hold_for_auditor')]
    assert [(e['event'], e['date']) for e in out['flags'][0]['successor_chain']] == [('insured_active', '2025-04-01'), ('formed', '2025-10-15')]


def test_the_same_successor_goes_to_underwriting_when_the_audit_is_already_non_compliant_or_it_is_an_application():
    s = scene(pair(['officer_overlap', 'address_continuity']), roles=('named_insured', 'employer_in_records'), events=EV)
    assert kinds(*s, audit={'audit_id': 'A', 'outcome': 'non_compliant', 'findings': []}) == [('successor_evasion', 'refer_underwriting')]
    s = scene(pair(['officer_overlap', 'address_continuity']), roles=('applicant', 'employer_in_records'), events=EV, trigger='new_business')
    assert kinds(*s) == [('successor_evasion', 'refer_underwriting')]


def test_a_party_formed_before_the_other_was_known_is_not_a_successor():
    ev = {'P1': [{'event': 'insured_active', 'date': '2025-04-01'}], 'P2': [{'event': 'formed', 'date': '2019-01-01'}]}
    assert kinds(*scene(pair(['officer_overlap', 'address_continuity']), roles=('named_insured', 'employer_in_records'), events=ev)) == [('family_enterprise', 'aggregate_exposure_for_underwriting')]


def test_a_flag_raised_before_is_reported_again_and_a_dismissed_one_is_not_raised():
    req, resp = scene(pair(['officer_overlap', 'ownership']), roles=('named_insured', 'co_insured'))
    first = PI.decide(req, resp, None, [])['flags'][0]
    prior = [{'flag_id': first['flag_id'], 'type': first['type'], 'raised_in': 'EARLIER', 'raised_on': '2025-01-01', 'decision': 'noted'}]
    again = PI.decide(req, resp, None, prior)['flags'][0]
    assert again['previously_reported'] and again['prior_decision'] == 'noted' and again['flag_id'] == first['flag_id']
    assert PI.decide(req, resp, None, [dict(prior[0], decision='dismissed')])['flags'] == []


def test_the_flag_number_follows_the_pattern_and_the_parties_not_their_place_in_the_request():
    req, resp = scene(pair(['officer_overlap', 'ownership']), roles=('named_insured', 'co_insured'))
    a = PI.decide(req, resp, None, [])['flags'][0]['flag_id']
    resp2 = copy.deepcopy(resp); resp2['per_party'][0]['party_id'] = 'P9'; req2 = copy.deepcopy(req); req2['parties'][0]['party_id'] = 'P9'
    for r in resp2['relationships']: r['party_a'] = 'P9'
    assert PI.decide(req2, resp2, None, [])['flags'][0]['flag_id'] == a


def test_party_intelligence_never_changes_the_premium():
    req, resp = scene(pair(['officer_overlap']), roles=('named_insured', 'subcontractor'))
    assert PI.decide(req, resp, None, [])['audit_effect']['premium_changed'] is False


# ---------------------------------------------------------------- the pipeline on the 24 inputs
def test_the_pipeline_matches_the_key_on_every_input():
    import run_pipeline as RP
    rows = RP.run(reuse_audit=True)
    assert len(rows) == len(glob.glob(os.path.join(ROOT, 'cases', 'c*'))) + 1 and [r['case'] for r in rows if r['differences']] == []
    assert sorted(f for r in rows for f in r['flags'] if 'successor' in f) == ['successor_evasion (hold_for_auditor)', 'successor_evasion (refer_underwriting)', 'successor_evasion (refer_underwriting) again']


def test_a_changed_fact_in_the_master_changes_the_pattern_the_pipeline_finds():
    """W13: the parent owns the subsidiary, and both are insured, so the pattern is a holding company. Take the ownership out of the registry and the same two insureds under one officer are an officer network.
    The stored pattern of their group still says holding company, and is not read."""
    req = request('c13-holding-company-wi'); audit = {'audit_id': 'A', 'outcome': 'complete_auditor_review', 'findings': ['F1']}
    assert kinds(req, MS.respond(req, MS.Master(MASTER)), audit) == [('holding_company', 'none')]
    changed = copy.deepcopy(MASTER)
    changed['links'] = [l for l in changed['links'] if not (l['type'] in ('owner_of', 'added_by_endorsement') and 'ORG-0017' in (l['from'], l['to']))]
    assert kinds(req, MS.respond(req, MS.Master(changed)), audit) == [('officer_network', 'none')]
