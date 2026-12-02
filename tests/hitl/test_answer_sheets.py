"""The answer sheets in the case folders: each one answers every open review item of its case, and nothing else."""
import os, sys, json, glob, shutil, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import pytest
from jsonschema import Draft202012Validator
import hitl_demo

SHEETS = sorted(glob.glob(os.path.join(ROOT, 'cases', 'c*', 'hitl.json')))
SCHEMA = json.load(open(os.path.join(ROOT, 'schemas', 'hitl.decisions.v0.1.schema.json')))
CASES_WITH_ITEMS = sorted(os.path.basename(os.path.dirname(os.path.dirname(f))) for f in glob.glob(os.path.join(ROOT, 'cases', 'c*', 'expected', 'result.json')) if json.load(open(f))['outcome']['review_items'])

def test_every_case_with_review_items_has_an_answer_sheet():
    assert CASES_WITH_ITEMS == sorted(os.path.basename(os.path.dirname(f)) for f in SHEETS)

@pytest.mark.parametrize('sheet', SHEETS, ids=lambda f: os.path.basename(os.path.dirname(f)))
def test_the_sheet_is_valid_and_answers_exactly_the_open_items(sheet):
    data = json.load(open(sheet)); assert not list(Draft202012Validator(SCHEMA).iter_errors(data))
    result = json.load(open(os.path.join(os.path.dirname(sheet), 'expected', 'result.json')))
    assert sorted(d['item_id'] for d in data['decisions']) == sorted(i['item_id'] for i in result['outcome']['review_items'])

@pytest.mark.parametrize('case', CASES_WITH_ITEMS)
def test_applying_the_sheet_answers_every_item_and_keeps_the_premium(case):
    before, after = hitl_demo.demo(case)
    assert before['items'] and after['items'] == [] and after['overrides'] == len(before['items'])
    assert after['premium'] == before['premium'] and after['outcome'] == before['outcome']
    assert after['review']['decision'] in ('accepted', 'amended') and after['review']['reviewer']
