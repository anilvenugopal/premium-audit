"""Writes schemas/rule_record.v0.1.schema.json. Every property description comes from the field guide in tools/rule_record_docs.py."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rule_record_docs import TOP, VERSION, SUB

D = {"type": "string", "format": "date"}
def d(text, **kw): return {**kw, "description": text}
inp = {"type": "object", "additionalProperties": False, "required": ["path", "type", "required", "when_missing"], "description": SUB['inputs'], "properties": {
    "name": d("The key the rule's function reads this input by", type="string"), "path": d("A path in payload 0.4, with [*] for every item of a list", type="string"), "type": d("The kind of value", type="string"),
    "required": d("Whether the rule needs the input", type="boolean"), "accepted_validity": d("The kinds of validity the rule accepts for this input", type="array", items={"enum": ["period", "as_of", "unknown", "none"]}),
    "min_confidence": d("The least extraction confidence the rule accepts", type=["number", "null"], minimum=0, maximum=1), "when_missing": d("What the engine does when the input is missing", enum=["hold", "skip", "use_default", "request_records"])}}
par = {"type": "object", "additionalProperties": False, "required": ["table", "key", "columns"], "description": SUB['parameters'], "properties": {
    "table": d("A table in reference/data", type="string"), "key": d("The columns the rule searches by", type="array", items={"type": "string"}), "columns": d("The columns the rule takes values from", type="array", items={"type": "string"})}}
auth = {"type": "object", "additionalProperties": False, "required": ["source", "citation", "edition", "retrieved_on", "text_hash", "licence"], "description": SUB['authority'], "properties": {
    "source": d("The document the authority is in", type="string"), "citation": d("The section cited. A primer citation starts with Section and the number", type="string"), "edition": d("The edition or date of the source", type="string"),
    "retrieved_on": {**D, "description": "The date the cited text was read"}, "text_hash": d("A hash of the cited text. Null until the text has been retrieved. Licensed text is cited and hashed, never copied into the repository", type=["string", "null"]),
    "licence": d("Whether the source is public or licensed", enum=["public", "licensed_reference_only"])}}
ver = {"type": "object", "additionalProperties": False, "required": ["version", "effective_from", "effective_to", "effective_basis", "operator", "inputs", "parameters", "outputs", "authority", "tests"], "properties": {
    "version": d(VERSION['version'], type="string", pattern="^[0-9]+\\.[0-9]+$"), "effective_from": {**D, "description": VERSION['effective_from']}, "effective_to": {"anyOf": [D, {"type": "null"}], "description": VERSION['effective_to']},
    "effective_basis": d(VERSION['effective_basis'], enum=["policy_effective_date", "exposure_date", "audit_completed_date", "notice_date", "transaction_date"]), "applies_when": d(VERSION['applies_when'], type="string"),
    "operator": d(VERSION['operator'], enum=["include", "exclude", "exclude_fraction", "clamp", "prorate", "cap_per_period", "reclassify", "split_by_records", "rate", "factor", "flat_charge", "minimum", "band_credit", "share_of_cost", "threshold", "date_window", "decision_table", "custom"]),
    "inputs": d(VERSION['inputs'], type="array", items=inp), "parameters": d(VERSION['parameters'], type="array", items=par), "decision_table": d(VERSION['decision_table'], type="string"),
    "outputs": d(VERSION['outputs'], type="array", items={"type": "object", "additionalProperties": False, "required": ["kind", "id"], "properties": {"kind": {"enum": ["finding", "premium_step", "exposure_change", "data_quality_issue", "records_request", "flag"]}, "id": {"type": "string"}}}),
    "rounding": d(VERSION['rounding'], type="object", additionalProperties=False, required=["step", "mode", "stage"], properties={"step": {"type": "string"}, "mode": {"enum": ["half_up", "half_even", "down", "up"]}, "stage": {"enum": ["per_worker", "per_class", "per_policy"]}}),
    "authority": d(VERSION['authority'], type="array", minItems=1, items=auth), "tests": d(VERSION['tests'], type="array", items={"type": "string"})}}
rec = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "rule_record.v0.1", "title": "Rule record, version 0.1",
 "description": "The record of one rule of the premium audit answer key. The record holds the rule's identity, authority, dates, inputs, parameters and outputs, and names the function that runs it. The calculation is in that function. The numbers are in reference tables. reference/rules/README.md explains how they fit together.",
 "type": "object", "additionalProperties": False, "required": ["id", "title", "kind", "line", "function", "jurisdiction", "layer", "depends_on", "versions", "explanation", "explanation_template", "owner", "status", "history"], "properties": {
 "id": d(TOP['id'], type="string", pattern="^[A-Z0-9-]+$"), "title": d(TOP['title'], type="string"),
 "kind": d(TOP['kind'], enum=["date_check", "check", "classification", "exposure_adjustment", "finding", "premium_step", "outcome", "collectability"]), "line": d(TOP['line'], enum=["WC", "GL", "both"]),
 "function": d(TOP['function'], type="string", pattern="^tools/builder/[a-z_]+\\.py::[A-Za-z_0-9]+$"),
 "jurisdiction": d(TOP['jurisdiction'], type="object", additionalProperties=False, required=["states", "bureau"], properties={"states": {"anyOf": [{"const": "all"}, {"type": "array", "items": {"type": "string", "pattern": "^[A-Z]{2}$"}}]}, "bureau": {"type": "string"}}),
 "layer": d(TOP['layer'], enum=["statute", "bureau_rule", "carrier_filing", "carrier_guideline"]), "overrides": d(TOP['overrides'], type="array", items={"type": "string"}), "depends_on": d(TOP['depends_on'], type="array", items={"type": "string"}),
 "sequence": d(TOP['sequence'], type="integer"), "carrier_option": d(TOP['carrier_option'], type="object", additionalProperties=False, required=["option_id", "default"], properties={"option_id": {"type": "string"}, "default": {}}),
 "versions": d(TOP['versions'], type="array", minItems=1, items=ver), "explanation": d(TOP['explanation'], type="string"), "explanation_template": d(TOP['explanation_template'], type="string"),
 "owner": d(TOP['owner'], enum=["premium audit", "actuarial", "compliance"]), "status": d(TOP['status'], enum=["draft", "in_review", "approved", "published", "retired"]),
 "history": d(TOP['history'] + ' ' + SUB['history'], type="array", minItems=1, items={"type": "object", "additionalProperties": False, "required": ["date", "change", "author", "approver", "reason", "ticket"], "properties": {"date": D, "change": {"type": "string"}, "author": {"type": "string"}, "approver": {"type": ["string", "null"]}, "reason": {"type": "string"}, "ticket": {"type": ["string", "null"]}}})}}
json.dump(rec, open(os.path.join(os.path.dirname(HERE), 'schemas', 'rule_record.v0.1.schema.json'), 'w'), indent=2)
print('schema written')
