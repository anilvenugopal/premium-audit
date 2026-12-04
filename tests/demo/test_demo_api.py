"""The demonstration server: library, runs, the order of steps, the hidden key, reset and upload. A real server runs on a free port and the tests call it over HTTP."""
import os, sys, json, glob, socket, threading, time, tempfile, shutil, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.dirname(os.path.abspath(__file__))]
import pytest
from conftest import call, ok
SHEETS = sorted(('w%d' % int(os.path.basename(os.path.dirname(f))[1:3]) for f in glob.glob(os.path.join(ROOT, 'cases', 'c*', 'hitl.json'))), key=lambda x: int(x[1:]))      # the cases that have an answer sheet


def test_the_library_lists_every_audit_in_the_suite_and_the_application_in_case_order(server):
    cs = ok(call(server, 'GET', '/api/cases'))
    audits = [int(os.path.basename(f)[1:3]) for f in glob.glob(os.path.join(ROOT, 'cases', 'c*'))]
    assert [c['id'] for c in cs] == [f'w{i}' for i in sorted(audits + [24])]
    assert [c['kind'] for c in cs].count('application') == 1 and next(c for c in cs if c['id'] == 'w24')['kind'] == 'application'
    assert {c['id'] for c in cs if c['has_sheet']} == set(SHEETS)


def test_the_payload_is_served_and_is_the_library_payload(server):
    p = ok(call(server, 'GET', '/api/cases/w5/payload'))
    assert p == json.load(open(os.path.join(ROOT, 'cases', 'c05-general-contractor-ny-gl', 'expected', 'payload.json')))


def test_a_document_is_served_from_the_library(server):
    docs = ok(call(server, 'GET', '/api/cases/w1/documents')); assert len(docs) == 41
    status, body = call(server, 'GET', f"/api/cases/w1/documents/{docs[0]['document_id']}/file", raw=True)
    assert status == 200 and len(body) > 100
    assert call(server, 'GET', '/api/cases/w1/documents/D999/file')[0] == 404


def test_an_audit_runs_in_the_engine_and_the_key_stays_hidden_until_it_is_revealed(server):
    st = ok(call(server, 'POST', '/api/runs/w4/audit'))
    assert 'audit' in st['steps'] and 'result' in st['artifacts'] and st['revealed'] is False
    res = ok(call(server, 'GET', '/api/runs/w4/output/result')); assert res['premium']['final_premium'] == 51364.63
    for path in ('/api/runs/w4/key', '/api/runs/w4/compare/audit'): assert call(server, 'GET', path)[0] == 403
    ok(call(server, 'POST', '/api/runs/w4/reveal'))
    cmp = ok(call(server, 'GET', '/api/runs/w4/compare/audit'))
    assert cmp['open'] == 0 and cmp['accepted'] == 3 and {r['kind'] for r in cmp['rows']} == {'input_gap', 'design_choice'}
    assert ok(call(server, 'GET', '/api/runs/w4/key'))['result']['premium']['final_premium'] == 51364.63
    ok(call(server, 'POST', '/api/runs/w4/hide')); assert call(server, 'GET', '/api/runs/w4/key')[0] == 403


def test_the_engine_run_folder_holds_the_payload_and_no_answer(server):
    ok(call(server, 'POST', '/api/runs/w2/audit')); d = os.path.join(os.environ['DEMO_RUNS'], 'w2')
    files = sorted(os.path.relpath(os.path.join(a, f), d) for a, _, fs in os.walk(d) for f in fs)
    assert files == ['engine/result.json', 'expected/payload.json', 'profile.json', 'state.json']


def test_the_steps_come_in_order(server):
    assert call(server, 'POST', '/api/runs/w2/mdm')[0] == 400
    assert call(server, 'POST', '/api/runs/w2/hitl')[0] == 400
    ok(call(server, 'POST', '/api/runs/w2/audit')); assert call(server, 'POST', '/api/runs/w5/hitl')[0] in (400, 404)
    assert call(server, 'POST', '/api/runs/w24/audit')[0] == 400
    assert call(server, 'POST', '/api/runs/w99/audit')[0] == 404


def test_the_answer_sheet_closes_the_review_items_and_the_result_matches_the_key_after_the_decisions(server):
    ok(call(server, 'POST', '/api/runs/w2/audit'))
    assert [i['item_id'] for i in ok(call(server, 'GET', '/api/runs/w2/output/result'))['outcome']['review_items']]
    st = ok(call(server, 'POST', '/api/runs/w2/hitl'))
    assert st['steps']['hitl']['applied'] == 1
    after = ok(call(server, 'GET', '/api/runs/w2/output/hitl_result')); assert after['outcome']['review_items'] == [] and len(after['overrides']) == 1
    ok(call(server, 'POST', '/api/runs/w2/reveal')); c = ok(call(server, 'GET', '/api/runs/w2/compare/hitl')); assert c['open'] == 0


def test_decisions_can_be_applied_one_at_a_time(server):
    ok(call(server, 'POST', '/api/runs/w13/audit'))
    n = len(ok(call(server, 'GET', '/api/cases/w13/sheet'))); assert n == 2
    ok(call(server, 'POST', '/api/runs/w13/hitl', {'count': 1}))
    assert len(ok(call(server, 'GET', '/api/runs/w13/output/hitl_result'))['overrides']) == 1
    ok(call(server, 'POST', '/api/runs/w13/hitl', {'count': 2}))
    assert len(ok(call(server, 'GET', '/api/runs/w13/output/hitl_result'))['overrides']) == 2


def test_a_decision_that_is_not_valid_is_refused(server):
    ok(call(server, 'POST', '/api/runs/w2/audit'))
    r = call(server, 'POST', '/api/runs/w2/hitl', {'decisions': [{'item_id': 'RV-X', 'decision': 'shrug'}]}); assert r[0] == 400


def test_matching_runs_after_the_audit_and_equals_the_key(server):
    ok(call(server, 'POST', '/api/runs/w9/audit')); ok(call(server, 'POST', '/api/runs/w9/mdm'))
    pi = ok(call(server, 'GET', '/api/runs/w9/output/party_intelligence')); assert [f['type'] for f in pi['flags']] == ['successor_evasion']
    ok(call(server, 'POST', '/api/runs/w9/reveal')); c = ok(call(server, 'GET', '/api/runs/w9/compare/mdm')); assert c['open'] == 0


def test_the_application_has_matching_only_and_remembers_the_flag_of_the_earlier_case(server):
    st = ok(call(server, 'POST', '/api/runs/w24/start')); assert st['kind'] == 'application'
    ok(call(server, 'POST', '/api/runs/w24/mdm'))
    pi = ok(call(server, 'GET', '/api/runs/w24/output/party_intelligence'))
    assert pi['flags'][0]['previously_reported'] and 'audit_result' not in pi['inputs']
    ok(call(server, 'POST', '/api/runs/w24/reveal')); assert ok(call(server, 'GET', '/api/runs/w24/compare/mdm'))['open'] == 0


def test_a_reset_deletes_the_run_and_the_case_can_be_run_again(server):
    ok(call(server, 'POST', '/api/runs/w7/audit')); d = os.path.join(os.environ['DEMO_RUNS'], 'w7'); assert os.path.isdir(d)
    ok(call(server, 'DELETE', '/api/runs/w7')); assert not os.path.exists(d) and call(server, 'GET', '/api/runs/w7')[0] == 404
    ok(call(server, 'POST', '/api/runs/w7/audit')); a = ok(call(server, 'GET', '/api/runs/w7/output/result'))
    ok(call(server, 'DELETE', '/api/runs/w7')); ok(call(server, 'POST', '/api/runs/w7/audit'))
    assert ok(call(server, 'GET', '/api/runs/w7/output/result'))['premium'] == a['premium']


def test_a_new_audit_clears_what_followed_the_old_one(server):
    ok(call(server, 'POST', '/api/runs/w2/audit')); ok(call(server, 'POST', '/api/runs/w2/hitl')); ok(call(server, 'POST', '/api/runs/w2/mdm'))
    st = ok(call(server, 'POST', '/api/runs/w2/audit')); assert st['artifacts'] == ['result'] and list(st['steps']) == ['audit']


def test_an_uploaded_payload_runs_through_the_steps_and_has_no_key(server):
    p = json.load(open(os.path.join(ROOT, 'cases', 'c05-general-contractor-ny-gl', 'expected', 'payload.json')))
    st = ok(call(server, 'POST', '/api/runs/upload', p)); rid = st['id']; assert rid == 'upload-1' and st['source'] == 'upload'
    ok(call(server, 'POST', f'/api/runs/{rid}/audit')); ok(call(server, 'POST', f'/api/runs/{rid}/mdm'))
    assert ok(call(server, 'GET', f'/api/runs/{rid}/output/result'))['premium']['final_premium'] == 36563.65
    assert call(server, 'POST', f'/api/runs/{rid}/reveal')[0] == 400 and call(server, 'GET', f'/api/runs/{rid}/key')[0] == 403


def test_a_payload_that_does_not_match_the_schema_is_refused_with_the_reason(server):
    p = json.load(open(os.path.join(ROOT, 'cases', 'c05-general-contractor-ny-gl', 'expected', 'payload.json'))); del p['workers']
    status, body = call(server, 'POST', '/api/runs/upload', p); assert status == 400 and 'workers' in body['error']
    assert call(server, 'POST', '/api/runs/upload', {'x': 1})[0] == 400


def test_the_page_and_its_script_are_served(server):
    for path, marker in (('/', b'Premium audit demonstration'), ('/app.js', b'hashchange')):
        status, body = call(server, 'GET', path, raw=True); assert status == 200 and marker in body


@pytest.mark.parametrize('case', SHEETS)
def test_after_the_answer_sheet_every_case_matches_the_key_after_the_same_decisions(server, case):
    ok(call(server, 'POST', f'/api/runs/{case}/audit')); ok(call(server, 'POST', f'/api/runs/{case}/hitl')); ok(call(server, 'POST', f'/api/runs/{case}/reveal'))
    c = ok(call(server, 'GET', f'/api/runs/{case}/compare/hitl')); assert c['open'] == 0, c['rows']
    assert ok(call(server, 'GET', f'/api/runs/{case}/output/hitl_result'))['outcome']['review_items'] == []


def test_the_definitions_come_with_their_source_and_the_rules_that_read_a_field(server):
    d = ok(call(server, 'GET', '/api/definitions'))
    assert set(d) == {'payload', 'result', 'rules_reading', 'rule_titles'} and len(d['rule_titles']) == 100
    assert d['payload']['policy.period.effective_date']['source'] in ('field guide', 'payload schema')
    assert 'DATE-CHECK' in d['rules_reading']['workers[].pay_components[].amount']


def test_the_explorer_modules_are_served(server):
    for path, marker in (('/js/render.js', b'renderPayload'), ('/js/method.js', b'METHOD_NAV'), ('/css/tokens.css', b'--brand'), ('/css/shell.css', b'.lpanel'), ('/css/viewer.css', b'.verdict'), ('/css/app.css', b'.chip')):
        status, body = call(server, 'GET', path, raw=True); assert status == 200 and marker in body, path


def test_the_payload_after_the_decisions_marks_the_values_an_auditor_decided_and_the_original_is_unchanged(server):
    decided = lambda p: sum(1 for _ in _walk(p))
    ok(call(server, 'POST', '/api/runs/w17/audit')); before = ok(call(server, 'GET', '/api/runs/w17/payload/effective'))
    ok(call(server, 'POST', '/api/runs/w17/hitl')); after = ok(call(server, 'GET', '/api/runs/w17/payload/effective'))
    assert decided(before) == 0 and decided(after) > 0
    assert ok(call(server, 'GET', '/api/runs/w17/payload')) == before        # the run's own payload is not changed by a decision
    ok(call(server, 'POST', '/api/runs/w2/audit')); ok(call(server, 'POST', '/api/runs/w2/hitl'))
    assert decided(ok(call(server, 'GET', '/api/runs/w2/payload/effective'))) == 0      # a confirmation changes no fact


def _walk(o):
    if isinstance(o, dict):
        if 'status' in o and 'source' in o and 'value' in o:
            if (o.get('valid') or {}).get('basis') == 'auditor_decision' or 'auditor' in str((o.get('source') or {}).get('formula', '')).lower(): yield o
            return
        for v in o.values(): yield from _walk(v)
    elif isinstance(o, list):
        for v in o: yield from _walk(v)


def test_a_rule_record_and_the_documentation_pages_are_served(server):
    assert len(ok(call(server, 'GET', '/api/rules'))) == 100
    r = ok(call(server, 'GET', '/api/rules/DIVISION-OF-PAYROLL')); assert r['status'] == 'draft' and r['versions'][0]['parameters'][0]['table'] == 'loss_costs' and r['versions'][0]['authority']
    assert call(server, 'GET', '/api/rules/NOPE')[0] == 404
    assert any(p['slug'] == 'engine-architecture' for p in ok(call(server, 'GET', '/api/pages')))
    assert '# How the audit engine works' in ok(call(server, 'GET', '/api/pages/engine-architecture'))['markdown']
    assert len(ok(call(server, 'GET', '/api/tables'))) == 42 and '# loss_costs' in ok(call(server, 'GET', '/api/pages/table-loss_costs'))['markdown']
    assert call(server, 'GET', '/api/pages/nothing')[0] == 404 and call(server, 'GET', '/docs.html', raw=True)[0] == 200


def test_the_comparison_counts_the_rules_that_ran_and_explains_each_difference(server):
    ok(call(server, 'POST', '/api/runs/w1/audit')); ok(call(server, 'POST', '/api/runs/w1/reveal'))
    c = ok(call(server, 'GET', '/api/runs/w1/compare/audit')); rows = {r['path']: r for r in c['rows']}
    assert c['open'] == 0 and c['rules_ran'] == {'key': 46, 'engine': 46}
    assert rows['/rules/MULTIPLE-BASIC-CLASSES']['kind'] == 'input_gap' and rows['/rules/STANDARD-EXCEPTION-FIELD-DUTIES']['kind'] == 'design_choice'


def test_the_method_data_is_served_from_the_build(server):
    import subprocess, sys, os, http.client
    if not os.path.exists(os.path.join(ROOT, 'dist', 'method-data.json')): subprocess.run([sys.executable, os.path.join(ROOT, 'site', 'build.py')], check=True)
    d = ok(call(server, 'GET', '/api/method')); assert d['knowledge']['jurisdictions'] and d['knowledge']['ref_tables'] and d['network']['clusters']
    assert set(d) == {'knowledge', 'network'}   # the data holds no case and no case result
    host, port = server.replace('http://', '').split(':'); c = http.client.HTTPConnection(host, int(port)); c.request('GET', '/method'); r = c.getresponse()
    assert r.status == 307 and r.getheader('Location') == '/#/method'; c.close()
    assert call(server, 'GET', '/examples')[0] == 404
    pages = [p['slug'] for p in ok(call(server, 'GET', '/api/pages'))]; assert 'demonstration' in pages
    page = ok(call(server, 'GET', '/api/pages/demonstration')); assert 'The demonstration' in page['markdown']


def test_the_example_upload_payload_uploads_runs_and_matches(server):
    import copy
    path = os.path.join(ROOT, 'docs', 'examples', 'upload-payload-minimal.json'); doc = json.load(open(path))
    st = ok(call(server, 'POST', '/api/runs/upload', doc)); rid = st['id']
    assert st['kind'] == 'audit' and st['insured'] == 'Alex Example' and rid.startswith('upload-')
    assert 'complete_zero_exposure' in ok(call(server, 'POST', f'/api/runs/{rid}/audit'))['steps']['audit']['line']
    assert ok(call(server, 'POST', f'/api/runs/{rid}/mdm'))['steps']['mdm']['flags'] == 0
    # a payload that leaves out what matching reads is refused with a reason, not a server error
    broken = copy.deepcopy(doc); del broken['records']['other_parties']
    rid2 = ok(call(server, 'POST', '/api/runs/upload', broken))['id']; ok(call(server, 'POST', f'/api/runs/{rid2}/audit'))
    status, body = call(server, 'POST', f'/api/runs/{rid2}/mdm'); assert status == 400 and 'other_parties' in body['error']


def test_the_reference_tables_are_read_from_their_files(server):
    import csv
    data = os.path.join(ROOT, 'reference', 'data')
    lst = ok(call(server, 'GET', '/api/data')); assert [t['name'] for t in lst] == sorted(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(data, 'schemas', '*.json')))
    n = lambda name: sum(1 for _ in csv.DictReader(open(os.path.join(data, name + '.csv'), newline='', encoding='utf-8-sig')))
    assert all(t['rows'] == n(t['name']) for t in lst)
    t = ok(call(server, 'GET', '/api/data/loss_costs'))
    assert len(t['rows']) == n('loss_costs') and t['key'] == ['state', 'class_code', 'effective_from'] and t['effective_dated']
    assert any(c['name'] == 'value' and c['description'] and c.get('unit') for c in t['columns']) and set(t['rows'][0]) == {c['name'] for c in t['columns']}
    assert call(server, 'GET', '/api/data/nothing')[0] == 404 and call(server, 'GET', '/api/data/..%2Fschemas%2Floss_costs')[0] == 404


def test_the_rules_index_has_what_a_browser_filters_on(server):
    idx = ok(call(server, 'GET', '/api/rules')); assert len(idx) >= 100
    r = next(x for x in idx if x['id'] == 'PS-MANUAL')
    assert r['kind'] == 'premium_step' and r['status'] and r['owner'] and r['versions'] >= 1 and 'loss_costs' in r['tables']
    assert all({'id', 'title', 'kind', 'line', 'layer', 'status', 'states', 'tables'} <= set(x) for x in idx)


def test_each_guide_has_its_own_slug_and_area(server):
    pages = {p['slug']: p for p in ok(call(server, 'GET', '/api/pages'))}
    assert not [s for s in pages if s.startswith(('rule-', 'table-'))], 'a page slug must not look like a rule or a table'
    assert {s: p['area'] for s, p in pages.items() if p['area'] != 'docs'} == {'rules-guide': 'rules', 'rules-expressions': 'rules', 'data-pack': 'data'}
    assert {p['area'] for p in pages.values()} == {'docs', 'rules', 'data'} and all(p['title'] for p in pages.values())
    for slug in pages: assert ok(call(server, 'GET', f'/api/pages/{slug}'))['markdown'].startswith('#')
    assert call(server, 'GET', '/api/pages/specification')[0] == 404
