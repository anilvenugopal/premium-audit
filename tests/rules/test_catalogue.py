"""The catalogue and the engine: version selection, run order, the content hash and the decision table."""
import datetime as dt, os, csv
import pytest
from harness import *

CAT = E.catalogue()

def test_every_record_has_a_function_and_every_function_a_record():
    CAT.bound()

def test_a_missing_function_stops_the_engine():
    saved = R.REGISTRY.pop('F1')
    try:
        with pytest.raises(R.RuleError): R.Engine(CAT, PACK, {'policy_effective_date': ON})
    finally: R.REGISTRY['F1'] = saved

def test_order_follows_kind_then_depends_on_then_sequence_then_id():
    findings = CAT.order('finding')
    assert findings.index('F1') < findings.index('F8-TIPS') < findings.index('F8-OT') < findings.index('F7-LIMIT') < findings.index('F11') < findings.index('F2-MONTH')
    assert CAT.order('finding') == CAT.order('finding')   # the same on every run
    assert R.STAGES.index('date_check') < R.STAGES.index('check') < R.STAGES.index('finding') < R.STAGES.index('premium_step') < R.STAGES.index('outcome')

def test_depends_on_orders_before_sequence():
    assert CAT.order('outcome').index('OUT-CHECK-RESULTS') > CAT.order('outcome').index('OUT-INCOMPLETE')

def test_a_cycle_is_an_error():
    import copy
    cat = copy.deepcopy(CAT); cat.records['OUT-DECISION']['depends_on'] = ['OUT-CHECK-RESULTS']; cat.records['OUT-CHECK-RESULTS']['depends_on'] = ['OUT-DECISION']
    with pytest.raises(R.RuleError): cat.order('outcome')

def test_a_rule_reads_only_the_tables_its_record_declares():
    ev = make(); ctx = E.Ctx(ev, {}, {}, work())
    reader = R.ParamReader(PACK, ON, {'rule_parameters'}, [])
    assert reader.value('rule_parameters', rule_id='federal_minimum_wage') == D('7.25')
    with pytest.raises(R.RuleError): reader.one('premium_discount', carrier=CARRIER, state='GA', table_type='type_a', band_from=0)

def test_an_undeclared_input_is_an_error():
    inputs = R.Inputs({'exp': 1}, {'exp'}, 'X')
    assert inputs['exp'] == 1
    with pytest.raises(R.RuleError): inputs['aud']

def test_the_content_hash_is_stable_and_follows_the_records():
    assert CAT.content_hash() == R.Catalogue().content_hash() and CAT.content_hash().startswith('sha256:')

def test_decision_table_last_row_must_be_true(tmp_path):
    p = tmp_path / 'T.csv'; p.write_text('row_id,state,effective_from,effective_to,condition,formula,source,verified\n1,ALL,2024-01-01,,due > 0,\'a\',s,public_fact\n')
    with pytest.raises(R.RuleError): R.decision_table(str(p), {'due': 1}, ON)

def test_decision_table_takes_the_first_matching_row_in_its_dates(tmp_path):
    p = tmp_path / 'T.csv'
    p.write_text('row_id,state,effective_from,effective_to,condition,formula,source,verified\n'
                 '1,ALL,2024-01-01,2025-12-31,due > 0,\'old\',s,public_fact\n2,ALL,2026-01-01,,due > 0,\'new\',s,public_fact\n3,ALL,2024-01-01,,true,\'else\',s,public_fact\n')
    assert R.decision_table(str(p), {'due': 5}, dt.date(2025, 12, 31)) == ('1', 'old')
    assert R.decision_table(str(p), {'due': 5}, dt.date(2026, 1, 1)) == ('2', 'new')
    assert R.decision_table(str(p), {'due': -5}, dt.date(2026, 1, 1)) == ('3', 'else')

def test_a_trace_entry_records_the_rows_read_and_the_date_that_selected_the_version():
    ev = make(); ctx, entry = run('F1', ev, aud={('GA', '5551'): D(100000)})
    assert entry['selected_by'] == {'date': '2025-03-01', 'basis': 'policy_effective_date'}
    assert entry['parameters'] == [{'table': 'rule_parameters', 'key': {'rule_id': 'finding_rounding_floor', 'effective_from': '2024-01-01'}}]
    assert 'floor' in entry['output']

def test_quiet_runs_write_no_trace():
    ev = make(estimates={('GA', '5551'): D(100000)}); ev.engine.trace = []
    ev.premium({('GA', '5551'): D(120000)})
    assert ev.engine.trace == []
    ev.premium({('GA', '5551'): D(120000)}, [])
    assert len(ev.engine.trace) == 7
