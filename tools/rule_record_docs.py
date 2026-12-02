"""The field guide of a rule record, and the one way a record is written to disk.

The guide is used three times: as the comments above each field in every reference/rules/<id>.yaml, as the descriptions in
schemas/rule_record.v0.1.schema.json, and in reference/rules/README.md. A record is in canonical form when render(record) equals its file,
which tools/rule_catalogue_check.py checks. To change a record, edit the data and run: python tools/rule_record_docs.py <rule_id> ...
"""
import os, sys, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RULES_DIR = os.path.join(ROOT, 'reference', 'rules')

HEADER = """# Rule record {id}. Every field is explained in the comment above it, and in reference/rules/README.md.
# The record says what the rule is, where it comes from, when it applies and which tables it reads.
# The function named in the field "function" holds the calculation. The tables in reference/data hold the numbers.
"""

TOP = {
 'id': 'The rule\'s stable name. It is never reused. The function in evaluate.py is bound to it with @rule("<id>").',
 'title': 'The rule in a few plain words.',
 'kind': 'The stage the rule runs in. The engine runs the stages in this order: date_check, check, classification, exposure_adjustment, finding, premium_step, outcome, collectability.',
 'line': 'The line of business the rule applies to: WC for workers compensation, GL for general liability, or both.',
 'function': 'The function that runs this rule, as <file>::<name>. It is the only code that implements the rule. tools/rule_catalogue_check.py checks that the function exists and is bound to this id.',
 'jurisdiction': 'Where the rule has force: the states it covers (all, or a list) and the rating bureau whose manual it follows.',
 'layer': 'The kind of authority the rule rests on. When two rules apply to the same facts, statute outranks bureau_rule, which outranks carrier_filing, which outranks carrier_guideline.',
 'overrides': 'The ids of rules this rule replaces where both apply. Needed when a narrower rule replaces a general one.',
 'depends_on': 'The ids of rules whose output this rule reads. The engine runs them first. The list must not form a cycle.',
 'sequence': 'The place of the rule among rules of its kind that no data dependency orders. Lower numbers run first. It keeps the findings in every result in one documented order.',
 'carrier_option': 'For a rule a carrier adopts by choice, the option name and its default.',
 'versions': 'One entry for each version of the rule\'s method. The engine picks the version whose dates contain the selection date.',
 'explanation': 'What the rule does, written for an auditor.',
 'explanation_template': 'The sentence the trace shows after a run. Each {name} is filled from what the rule wrote to its output.',
 'owner': 'The role accountable for the rule: premium audit, actuarial or compliance.',
 'status': 'Where the record is in its life: draft (written, authority not yet confirmed), in_review, approved (a second person reviewed it), published (in a rule set) or retired.',
 'history': 'Every change to the record, with who made it, who approved it and why.',
}
VERSION = {
 'version': 'MAJOR.MINOR. MAJOR changes when the method or the outputs change. MINOR changes for a correction that changes no result.',
 'effective_from': 'First date the version applies, inclusive.',
 'effective_to': 'Date the version stops applying, exclusive. Null means it is still in force.',
 'effective_basis': 'Which date of the audit selects the version: policy_effective_date, exposure_date, audit_completed_date, notice_date or transaction_date.',
 'applies_when': 'An extra condition, written in the expression language of reference/rules/EXPRESSIONS.md. The engine reads it against the facts of the run.',
 'operator': 'The kind of calculation, from the list in the specification. The value custom means a bound function holds a calculation no operator expresses.',
 'inputs': 'The facts the rule reads, as paths in payload 0.4 with [*] for every item of a list. The engine uses them to report in the trace how many values the rule had and from where. A name is the key the function reads the value by.',
 'parameters': 'The reference tables the rule may read, with the key columns it searches by and the value columns it takes. The engine refuses a read of any other table.',
 'decision_table': 'For a rule that picks its result from a dated table of conditions, the file in reference/rules/tables.',
 'outputs': 'What the rule writes into the result: findings, premium steps, data quality issues, records requests or flags.',
 'rounding': 'For a rule that produces money: the step, the mode and the stage at which amounts are rounded.',
 'authority': 'The legal or manual basis of the rule. Each entry names its source, the section cited, the edition, the date it was retrieved, a hash of the cited text (null until retrieved) and the licence.',
 'tests': 'The unit tests of this version, as <file>::<test name>. The checker requires each one to exist.',
}
SUB = {
 'inputs': 'name (optional): the key the function reads. path: where the fact is in payload 0.4. type: the kind of value. required: whether the rule needs it. accepted_validity: the date kinds the rule accepts. min_confidence: the least extraction confidence. when_missing: hold, skip, use_default or request_records.',
 'parameters': 'table: the reference table. key: the columns the rule searches by. columns: the columns it takes values from.',
 'outputs': 'kind: finding, premium_step, exposure_change, data_quality_issue, records_request or flag. id: the id of what it writes.',
 'authority': 'source, citation, edition, retrieved_on, text_hash and licence (public or licensed_reference_only).',
 'history': 'date, change, author, approver, reason and ticket.',
}
TOP_ORDER = ['id', 'title', 'kind', 'line', 'function', 'jurisdiction', 'layer', 'overrides', 'depends_on', 'sequence', 'carrier_option', 'explanation', 'explanation_template', 'owner', 'status', 'versions', 'history']
VERSION_ORDER = ['version', 'effective_from', 'effective_to', 'effective_basis', 'applies_when', 'operator', 'inputs', 'parameters', 'decision_table', 'outputs', 'rounding', 'authority', 'tests']

def _dump(key, value, indent):
    text = yaml.safe_dump({key: value}, sort_keys=False, width=100000, allow_unicode=True).rstrip('\n').split('\n')
    return [(' ' * indent + l) for l in text]

def _comment(text, indent):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > 118 - indent and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: lines.append(cur)
    return [' ' * indent + '# ' + l for l in lines]

def render(rec):
    rec = {k: v for k, v in rec.items() if not k.startswith('_')}
    out = [HEADER.format(id=rec['id']).rstrip('\n'), '']
    for k in TOP_ORDER:
        if k not in rec: continue
        out += _comment(TOP[k], 0)
        if k == 'versions':
            out.append('versions:')
            for v in rec['versions']:
                first = True
                for vk in VERSION_ORDER:
                    if vk not in v: continue
                    out += _comment(VERSION[vk] + (' ' + SUB[vk] if vk in SUB else ''), 4)
                    block = _dump(vk, v[vk], 4)
                    if first: block[0] = '  - ' + block[0][4:]; first = False
                    out += block
                out.append('')
            out.pop()
        else:
            if k in SUB: out += _comment(SUB[k], 0)
            out += _dump(k, rec[k], 0)
        out.append('')
    return '\n'.join(out).rstrip('\n') + '\n'

def write_record(rec, path=None):
    open(path or os.path.join(RULES_DIR, rec['id'] + '.yaml'), 'w').write(render(rec))

README = '''# Rule records

Every rule of the answer key has one record in this folder, written in YAML. This file explains how to read a record, how a record connects to the function and the tables it uses, and how to add a rule. The comment above each field in a record gives the same explanations.

## What a record holds and what it does not

| Part of the system | What it holds | Where it is |
| --- | --- | --- |
| The rule record | The rule's name, its explanation in plain words, its authority, the dates it applies, the facts it reads, the tables it may read, what it writes, and the name of its function | reference/rules/<rule id>.yaml |
| The function | The calculation: the steps that turn the inputs and the table rows into the output | tools/builder/evaluate.py, bound to the record with @rule("<rule id>") |
| The reference tables | Every rate, limit, threshold, divisor and rounding place, by state and date | reference/data/<table>.csv, each with a companion .md file |
| The engine | The order the rules run in, the choice of version by date, the control of which tables a rule may read, and the trace | tools/builder/rules.py |

The record points at the function by name, in the field function. The function points back at the record by id, in its decorator. tools/rule_catalogue_check.py fails if either link is missing or the two disagree.

## Fields of a record

| Field | Meaning |
| --- | --- |
{top}

## Fields of a version

A record holds one or more versions. The engine selects the version by the date named in effective_basis.

| Field | Meaning |
| --- | --- |
{version}

## Add a rule

1. Write the function in tools/builder/evaluate.py, or in a rules_*.py module that evaluate.py imports at its end, and bind it with @rule("<rule id>"). Read every number through params, never as a literal.
2. Add any new numbers as rows in a table, in tools/build_reference_pack.py, and regenerate the pack and the table files.
3. Write the record. Copy a record of the same kind, change its fields, then run python tools/rule_record_docs.py <rule id> to put it in canonical form.
4. Write the unit tests in tests/rules/test_<rule id>.py. The record lists them in tests.
5. Run python tools/rule_catalogue_check.py and python -m pytest tests.
6. Rebuild the cases and compare every result with the committed one. A change in premium, outcome or findings must be intended.
7. Publish a new row in RULESETS.md, because the content hash has changed.

## Files in this folder

| File | Content |
| --- | --- |
| <rule id>.yaml | One rule record |
| tables/ | Decision tables, such as OUTCOME.csv, which the rule OUT-DECISION reads |
| EXPRESSIONS.md | The expression language of conditions and decision tables |
| CUSTOM.md | The rules whose calculation is a bound function and no operator |
| RULESETS.md | The published rule sets and their content hashes |
'''

def render_readme():
    row = lambda d: '\n'.join(f"| {k} | {v} |" for k, v in d.items())
    return README.format(top=row({k: TOP[k] for k in TOP_ORDER}), version=row(VERSION))

CUSTOM_HEAD = """# Custom rules

These rules use the operator `custom`: a bound function holds the calculation, because no operator in the specification expresses it. Release 3 moves each rule it can onto an operator. This file is generated by tools/rule_record_docs.py from the rule records. Do not edit it by hand.

| Rule | Kind | Reason |
| --- | --- | --- |
"""
CUSTOM_REASON = {
 'check': 'A check only declares the fields it reads. Its result comes from the findings that name it, so no operator describes it.',
 'finding': 'A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step.',
 'outcome': 'The rule rewrites several parts of the result at once.',
 'premium_step': 'The step reads a table by band, state or carrier in a way the generic operators do not yet cover, or records a value for later steps.',
}
OLD_CUSTOM = {'CHK-COMPLETENESS', 'CHK-OUTCOME', 'CHK-SETUP', 'F-DECLARED', 'F10-FED', 'F10-STATE', 'F11', 'F2-REFERRAL', 'F7-EXCL', 'F9', 'OUT-CHECK-RESULTS', 'OUT-DATE-HOLDS', 'OUT-INCOMPLETE', 'OUT-NONCOMPLIANT', 'PS-GL-HOLD', 'PS-RECONCILIATION', 'PS-STANDARD'}

def render_custom():
    import glob
    rows = []
    for f in sorted(glob.glob(os.path.join(RULES_DIR, '*.yaml'))):
        r = yaml.safe_load(open(f))
        if any(v['operator'] == 'custom' for v in r['versions']):
            reason = CUSTOM_REASON.get(r['kind']) if r['id'] in OLD_CUSTOM else 'The rule weighs several facts and writes several results, or reads a table in a way no operator expresses. Its record explains it.'
            rows.append(f"| {r['id']} | {r['kind']} | {reason} |")
    return CUSTOM_HEAD + '\n'.join(rows) + '\n'

if __name__ == '__main__':
    import glob
    ids = sys.argv[1:]
    for f in sorted(glob.glob(os.path.join(RULES_DIR, '*.yaml'))):
        rec = yaml.safe_load(open(f))
        if not ids or rec['id'] in ids: write_record(rec, f)
    open(os.path.join(RULES_DIR, 'README.md'), 'w').write(render_readme())
    open(os.path.join(RULES_DIR, 'CUSTOM.md'), 'w').write(render_custom())
    print('records and README rewritten in canonical form')
