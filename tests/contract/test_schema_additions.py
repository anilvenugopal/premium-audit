"""Payload 0.4 and result 0.3: every field added for release 2 accepts a good value and refuses a bad one."""
import os, json, copy
import pytest
from jsonschema import Draft202012Validator as V
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAYLOAD = V(json.load(open(os.path.join(ROOT, 'schemas', 'premium_audit.payload.v0.4.schema.json'))))
RESULT = V(json.load(open(os.path.join(ROOT, 'schemas', 'premium_audit.result.v0.3.schema.json'))))
BASE_P = json.load(open(os.path.join(ROOT, 'cases', 'c09-office-services', 'expected', 'payload.json')))
BASE_R = json.load(open(os.path.join(ROOT, 'cases', 'c09-office-services', 'expected', 'result.json')))
SRC = {'source_class': 'policy_system', 'system_file': 'systems/policy.json', 'record_id': 'PP-1'}
def e(v): return {'status': 'stated', 'raw': str(v), 'value': v, 'confidence': None, 'source': SRC, 'valid': None}
EV = [SRC]

def payload(**edits):
    p = copy.deepcopy(BASE_P)
    for path, v in edits.items():
        node = p; parts = path.split('.')
        for k in parts[:-1]: node = node[int(k)] if k.isdigit() else node[k]
        node[int(parts[-1]) if parts[-1].isdigit() else parts[-1]] = v
    return p
def ok(p): assert not list(PAYLOAD.iter_errors(p)), list(PAYLOAD.iter_errors(p))[0].message[:200]
def bad(p): assert list(PAYLOAD.iter_errors(p))

def test_the_base_files_are_valid():
    ok(BASE_P); assert not list(RESULT.iter_errors(BASE_R))

POLICY_FIELDS = {
 'policy.employers_liability_limits': {'each_accident': e(500000), 'policy_limit': e(500000), 'each_employee': e(500000)},
 'policy.audit_period': {'from': e('2025-03-01'), 'to': e('2026-03-01')},
 'policy.premium_credits': [{'type': e('safety_committee'), 'state': e('PA'), 'certified_from': e('2025-04-01'), 'certified_to': e('2026-03-31'), 'evidence': EV}],
 'policy.long_term': {'months': e(18), 'fixed_rate': e(False)},
 'policy.voluntary_compensation': [{'group': e('Volunteer firefighters'), 'state_law': e('NC')}],
 'policy.deductible': {'amount': e(5000), 'percent': e(None) if False else e(2.5), 'evidence': EV},
 'policy.schedule_rating': {'percent': e(-10), 'evidence': EV},
 'policy.assigned_risk': {'is_assigned_risk': e(True), 'plan_name': e('Georgia Workers Compensation Insurance Plan')},
 'policy.cancellation.reason': e('Nonpayment'), 'policy.cancellation.pro_rata_endorsement': e(True),
 'operations': {'mercantile_receipts': [{'merchandise_type': e('Groceries'), 'wholesale': e(False), 'amount': e(120000.5)}], 'farm_acreage': [{'operation': e('Vegetables'), 'acres': e(40)}]},
 'exposure_units': [{'state': e('FL'), 'class_code': e('7370'), 'unit': e('vehicle'), 'count': e(12), 'evidence': EV}],
 'contract_vehicles': [{'vendor': e('Haul Co'), 'contract_price': e(30000), 'fuel_maintenance': e(4000), 'coverage_evidence': EV}],
 'audit_workflow.notice': {'sent_at': e('2026-09-01'), 'method': e('certified_mail')},
 'leased_labor.0.policy_model': e('multiple_peo'),
 'gl': {'sales_ledger': [{'item': e('Sales tax collected'), 'amount': e(1200), 'include': e(False), 'evidence': EV}], 'area': e(5000), 'admissions': e(300),
        'subline_exposures': [{'subline': e('premises_operations'), 'class_code': e('91580'), 'basis': e('payroll'), 'amount': e(100000)}], 'basis_amounts': [], 'subcontract_cost': []},
}
@pytest.mark.parametrize('path', sorted(POLICY_FIELDS))
def test_a_new_payload_field_accepts_a_good_value(path):
    p = payload()
    if path == 'leased_labor.0.policy_model': p['leased_labor'] = [{'firm_id': 'L1', 'firm_name': e('Temp Co'), 'invoices': [{'amount': e(1)}]}]
    node = p; parts = path.split('.')
    for k in parts[:-1]: node = node[int(k)] if k.isdigit() else node[k]
    node[int(parts[-1]) if parts[-1].isdigit() else parts[-1]] = POLICY_FIELDS[path]; ok(p)

def test_new_pay_component_values_and_details():
    p = payload(); pc = p['workers'][0]['pay_components'][0]
    for comp in ('equity_vesting','prevailing_wage_trust','military_pay','third_party_sick_pay','perquisite','store_certificate','group_insurance','idle_time','retroactive_wage','deferred_compensation','guaranteed_wage','shift_differential','per_diem','piecework','tool_allowance','annuity','employee_discount','supper_money','uniform_allowance','employer_plan_contribution'):
        pc['component'] = comp; ok(p)
    pc['component'] = 'regular'; pc['detail'] = e('overnight_documented'); ok(p)
    pc['detail'] = e('golf_trip'); bad(p)
    pc['component'] = 'made_up'; pc.pop('detail'); bad(p)

def test_new_worker_and_officer_fields():
    p = payload(); w = p['workers'][0]
    w['overtime'] = [{'period': '2025-Q2', 'period_start': '2025-04-01', 'period_end': '2025-06-30', 'overtime_total': e(100), 'premium_portion': e(33), 'shown_separately': e(True), 'double_time_hours': e(4), 'double_time_pay': e(80), 'record_basis': e('combined_total'), 'rate_increase': e(True)}]; ok(p)
    w['overtime'][0]['record_basis'] = e('guess'); bad(p)
    p = payload(); p['workers'][0]['weekly_pay'] = [{'week_ending': e('2025-04-04'), 'class_code': e('5551'), 'amount': e(2500), 'hours': e(40)}]
    p['workers'][0]['class_assignments'][0]['hours'] = e(2080); ok(p)
    p['officers'][0].update(weeks_served=e(26), unpaid=e(False), other_corporations=['E2']); ok(p)

def test_new_jobsite_fields_and_source_types():
    p = payload(); p['jobsites'] = [{'jobsite_id': 'J1', 'state': e('NY'), 'project_type': e('one_two_family_residential'), 'wrap_up': {'program': e('ocip'), 'enrolled_from': e('2025-05-01'), 'enrolled_to': e('2025-12-31'), 'certificate': EV}}]; ok(p)
    p['jobsites'][0]['project_type'] = e('castle'); bad(p)
    p = payload(); p['sources']['payroll'].append({'source_type': 'form_940', 'amount': e(1)}); p['sources']['payroll'].append({'source_type': 'form_943', 'amount': e(1)}); ok(p)
    p['sources']['payroll'][-1]['source_type'] = 'form_999'; bad(p)

@pytest.mark.parametrize('bad_edit', [{'exposure_units': [{'unit': e('furlong'), 'count': e(1)}]}, {'audit_workflow.notice': {'method': e('pigeon')}}, {'policy.premium_credits': [{'type': e('lucky_charm')}]}])
def test_a_bad_value_is_refused(bad_edit):
    bad(payload(**bad_edit))

def test_the_endorsement_change_types():
    p = payload(); p['policy']['endorsements'] = [{'endorsement_id': 'E1', 'effective_date': e('2025-04-01'), 'change_type': e(t)} for t in ('waiver_of_subrogation', 'wrap_up_exclusion', 'noncompliance_charge')]; ok(p)

RESULT_FIELDS = {
 'collectability': {'state': 'NY', 'audit_deadline': '2026-08-28', 'completed_on_time': True, 'notice_deadline': None, 'notice_given': None, 'lookback_limit': None, 'collectable': 'refund_only', 'reason': 'The audit finished after the deadline'},
 'noncompliance': {'state': 'NC', 'method': 'multiple_of_premium', 'factor': 3, 'amount': 9000.0, 'conditions_met': True},
 'audit_type_check': {'required': 'physical', 'performed': 'telephone', 'compliant': False, 'reason': 'Premium above the physical audit threshold'},
 'statistical_report': {'report_level': 'first', 'valuation_date': '2026-09-30', 'due_date': '2026-11-30', 'exposure_records': [{'state': 'GA', 'class_code': '5551', 'exposure': 1000.0, 'rate': 16.33, 'premium': 163.3, 'statistical_code': '5551'}], 'no_exposure': False, 'correction_type': 'none'},
 'classification_corrections': [{'finding_id': 'F3', 'direction': 'up', 'discovered_on': '2026-09-01', 'applies_from': '2027-01-01', 'window': 'last_90_days', 'reason': 'Raised premium found late in the term'}],
}
@pytest.mark.parametrize('key', sorted(RESULT_FIELDS))
def test_a_new_result_field_accepts_a_good_value(key):
    r = copy.deepcopy(BASE_R); r[key] = RESULT_FIELDS[key]; assert not list(RESULT.iter_errors(r))

def test_new_result_fields_refuse_bad_values():
    for key, edit in (('collectability', {'collectable': 'maybe'}), ('noncompliance', {'method': 'guess'}), ('audit_type_check', {'required': 'sometimes'}), ('classification_corrections', None)):
        r = copy.deepcopy(BASE_R); v = copy.deepcopy(RESULT_FIELDS[key])
        if key == 'classification_corrections': v[0]['direction'] = 'sideways'
        else: v.update(edit)
        r[key] = v; assert list(RESULT.iter_errors(r)), key

def test_the_new_premium_steps():
    r = copy.deepcopy(BASE_R); base = r['premium']['steps'][0]
    for step in ('ny_payroll_limitation','territory_differential','construction_wage_credit','premium_credit','increased_limits','waiver_of_subrogation','ny_security_fund'):
        r['premium']['steps'] = [dict(base, step=step)]; assert not list(RESULT.iter_errors(r)), step
    r['premium']['steps'] = [dict(base, step='made_up')]; assert list(RESULT.iter_errors(r))

def test_the_format_versions_follow_the_files():
    p = copy.deepcopy(BASE_P); p['header']['format_version'] = '0.3'; ok(p); p['header']['format_version'] = '0.9'; bad(p)
