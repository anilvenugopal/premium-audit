# Rule records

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
| id | The rule's stable name. It is never reused. The function in evaluate.py is bound to it with @rule("<id>"). |
| title | The rule in a few plain words. |
| kind | The stage the rule runs in. The engine runs the stages in this order: date_check, check, classification, exposure_adjustment, finding, premium_step, outcome, collectability. |
| line | The line of business the rule applies to: WC for workers compensation, GL for general liability, or both. |
| function | The function that runs this rule, as <file>::<name>. It is the only code that implements the rule. tools/rule_catalogue_check.py checks that the function exists and is bound to this id. |
| jurisdiction | Where the rule has force: the states it covers (all, or a list) and the rating bureau whose manual it follows. |
| layer | The kind of authority the rule rests on. When two rules apply to the same facts, statute outranks bureau_rule, which outranks carrier_filing, which outranks carrier_guideline. |
| overrides | The ids of rules this rule replaces where both apply. Needed when a narrower rule replaces a general one. |
| depends_on | The ids of rules whose output this rule reads. The engine runs them first. The list must not form a cycle. |
| sequence | The place of the rule among rules of its kind that no data dependency orders. Lower numbers run first. It keeps the findings in every result in one documented order. |
| carrier_option | For a rule a carrier adopts by choice, the option name and its default. |
| explanation | What the rule does, written for an auditor. |
| explanation_template | The sentence the trace shows after a run. Each {name} is filled from what the rule wrote to its output. |
| owner | The role accountable for the rule: premium audit, actuarial or compliance. |
| status | Where the record is in its life: draft (written, authority not yet confirmed), in_review, approved (a second person reviewed it), published (in a rule set) or retired. |
| versions | One entry for each version of the rule's method. The engine picks the version whose dates contain the selection date. |
| history | Every change to the record, with who made it, who approved it and why. |

## Fields of a version

A record holds one or more versions. The engine selects the version by the date named in effective_basis.

| Field | Meaning |
| --- | --- |
| version | MAJOR.MINOR. MAJOR changes when the method or the outputs change. MINOR changes for a correction that changes no result. |
| effective_from | First date the version applies, inclusive. |
| effective_to | Date the version stops applying, exclusive. Null means it is still in force. |
| effective_basis | Which date of the audit selects the version: policy_effective_date, exposure_date, audit_completed_date, notice_date or transaction_date. |
| applies_when | An extra condition, written in the expression language of reference/rules/EXPRESSIONS.md. The engine reads it against the facts of the run. |
| operator | The kind of calculation, from the list in the specification. The value custom means a bound function holds a calculation no operator expresses. |
| inputs | The facts the rule reads, as paths in payload 0.4 with [*] for every item of a list. The engine uses them to report in the trace how many values the rule had and from where. A name is the key the function reads the value by. |
| parameters | The reference tables the rule may read, with the key columns it searches by and the value columns it takes. The engine refuses a read of any other table. |
| decision_table | For a rule that picks its result from a dated table of conditions, the file in reference/rules/tables. |
| outputs | What the rule writes into the result: findings, premium steps, data quality issues, records requests or flags. |
| rounding | For a rule that produces money: the step, the mode and the stage at which amounts are rounded. |
| authority | The legal or manual basis of the rule. Each entry names its source, the section cited, the edition, the date it was retrieved, a hash of the cited text (null until retrieved) and the licence. |
| tests | The unit tests of this version, as <file>::<test name>. The checker requires each one to exist. |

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
