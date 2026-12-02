# How the audit rules, tables and checks work together

This document explains how the premium audit rules are built, what lives in a rule record, in code and in a table, how the engine reads them, and how the parts check each other. It follows one case, W1 (Summit Roofing), from a printed cell to a finding in the result. Every snippet is taken from the repository as it stands.

## Summary of the rule design

The case suite holds invented audit cases and, for each, the answer an auditor should reach. A small rule engine produces the answer. Each rule has three parts. The record is a YAML file that says what the rule is, where it comes from and which tables it may read. The function is Python code that does the calculation. The rows are lines in CSV tables that hold the numbers. The engine reads the records and picks the version of each rule that applies on the policy date. It runs the function, hands it only the table rows the record allows, and writes a trace of what it did.

Today the engine, the records, the tables and the checks all work together for the 97 rules of the answer key, and every case reproduces its release 1 premium. 47 of the rules run in every case. The other 50 were added in release 2 work package 5 and run only when a case gives them their facts, which no case does yet. The answer key still computes some exposure amounts in code beside the rules, so the trace leaves out a few table reads, and the gap section lists each one. All 47 records are drafts, because the licensed manuals they cite are not yet confirmed.

## Context and scope

A premium audit compares what a policy charged at the start with what the insured's records show was owed at the end. The suite gives pipelines and reviewers a case with the documents an auditor receives, the carrier's own extracts, and the expected payload and result. Release 2 moves the rules out of one large Python file and into records and tables, so that a maintainer can read a rule, see its authority, change a rate and know which results move.

This document covers the answer key (the rules, the engine, the tables and their checks) and the human review step. It does not cover how documents are drawn or how parties are matched.

## Goals and non-goals

Goals:

- A person who reads one rule record knows what the rule is, where its authority is, when it applies, which tables it reads and which function runs it.
- No rate, limit, divisor or threshold appears in code. Each sits in a dated table row with a source.
- A result carries a trace made by the engine at run time, so no explanation is typed by hand.
- Every guard can fail loudly: a record without a function, a function without a record, a table read the record does not declare.
- A reviewer's decision on an open item can be applied by a script and shows in the result.

Non-goals:

- The engine does not infer the answer from the documents. The answer key is computed from each case's hidden truth, and the payload is what a pipeline would read. The rules reproduce the audit on that truth.
- The records do not hold the arithmetic. A record names the kind of calculation (its operator) and the function that does it, and the function holds the steps.
- Neither MDM (party identity) nor party intelligence changes the premium.

## Where each kind of content lives

The one-line version of the design is this: code says how to calculate, the record says what the rule is and when it applies, and the tables say which numbers to use. The table below is the same statement in full.

| Question | Answered by | Example from the overtime rule |
| --- | --- | --- |
| What is this rule called, and what does it do in words? | Record: id, title, explanation | F8-OT, "Overtime premium excluded" |
| Where does it come from? | Record: authority | Primer sections 9, 2.2 and 11, with a hash of each cited text |
| Which versions exist and on what date does each apply? | Record: versions, effective_basis | Version 1.0 from 2024-01-01 on the policy effective date |
| Which function runs it? | Record: function | tools/builder/evaluate.py::f8_overtime |
| Which facts does it read from the payload? | Record: inputs | workers[*].overtime[*].premium_portion |
| Which tables may it read, and by which columns? | Record: parameters | rule_parameters by rule_id, payroll_rules by state and rule_id |
| What does it write? | Record: outputs | A finding F8 |
| How is the excluded amount worked out? | Function | Sum the premium part, raise a downward finding |
| What is the divisor? | Table | rule_parameters: overtime_premium_divisor = 3 |
| In which states does the exclusion apply? | Table | payroll_rules: one row per state |
| Which rule version applies to this policy? | Engine | Compares the policy effective date with each version's dates |
| Is the rule allowed to read this table? | Engine | Refuses any table the record does not declare |

The record does name the function. The field `function` holds `tools/builder/evaluate.py::f8_overtime`, and the function carries the decorator `@rule("F8-OT")`. Each side names the other, and `tools/rule_catalogue_check.py` fails if either name is missing or the two disagree.

Why this split: a rate changes by date and by state, so it belongs where an effective date can end one row and start the next. The meaning and authority of a rule change rarely and need a reviewer, so they sit in a file a person can read and approve. The steps of a calculation need a programming language, so they sit in code. A change to a rate then touches one CSV row and no code. A change to a method touches a function and a record version.

## System overview

### Context diagram

The first diagram shows the suite as one box with the people and files around it.

```mermaid
flowchart LR
  maint["Maintainer<br/>(person)"]
  reviewer["Reviewer<br/>(person who decides open items)"]
  pipeline["Pipeline under test<br/>(outside system)"]
  primer["Premium audit primer<br/>(authority text, copied into the repo)"]
  suite["Premium audit case suite<br/>(Python tools, YAML, CSV, JSON)"]
  maint -->|"edits records, tables, functions"| suite
  primer -->|"cited sections, with hashes"| suite
  reviewer -->|"answer sheet hitl.json"| suite
  suite -->|"documents, extracts, expected payload and result"| pipeline
```

*Figure 1. Context of the case suite.*

### Containers

The second diagram opens the box. Each part is a folder or a file type, and each arrow names what crosses it.

```mermaid
flowchart TB
  spec["Case spec<br/>cases/&lt;case&gt;/spec.json"]
  builder["Builder<br/>tools/builder/build.py<br/>(draws documents, writes extracts, calls the evaluator)"]
  truth["Case truth<br/>cases/&lt;case&gt;/truth"]
  eval["Answer key<br/>tools/builder/evaluate.py<br/>(97 rule functions in six files)"]
  engine["Rule engine<br/>tools/builder/rules.py<br/>(catalogue, version choice, trace)"]
  records["Rule records<br/>reference/rules/*.yaml"]
  tables["Reference tables<br/>reference/data/*.csv and *.md"]
  out["Case outputs<br/>documents, systems, expected/payload.json, expected/result.json"]
  hitl["Answer sheet<br/>cases/&lt;case&gt;/hitl.json"]
  apply["apply_hitl.py"]
  spec -->|"what the case contains"| builder
  builder -->|"payroll rows, facts"| truth
  truth -->|"facts the rules work on"| eval
  eval -->|"run this rule with these inputs"| engine
  engine -->|"record, version, declared tables"| records
  engine -->|"the dated rows the record allows"| tables
  engine -->|"findings, premium steps, trace"| eval
  eval -->|"assembled result"| out
  builder -->|"documents and payload"| out
  hitl --> apply
  apply -->|"decisions written under hitl"| spec
```

*Figure 2. Containers of the suite and what crosses each arrow.*

The folders, in plain terms:

| Path | What it is |
| --- | --- |
| reference/rules/*.yaml | One record per rule, 97 in all, and reference/rules/README.md that explains every field |
| reference/rules/tables/OUTCOME.csv | A decision table: the rule OUT-DECISION picks the audit outcome from it |
| reference/data/*.csv | 42 reference tables of rates, limits, thresholds and state rules |
| reference/data/*.md | One companion file for each CSV, generated, saying what a row is, how it is found, who reads it and what is missing |
| reference/data/schemas/*.json | The columns, types and key of each table |
| reference/metadata/ | The lists of allowed values (code lists) and the dataset description |
| reference/primer/ | The cited authority text and this document |
| tools/builder/rules.py | The engine |
| tools/builder/evaluate.py | The 47 rule functions that run in every case, and the assembly of a result |
| tools/builder/rules_payroll.py, rules_class.py, rules_charges.py, rules_process.py, rules_gl.py | The 50 rule functions of work package 5: what counts as payroll, which class applies, charges and credits, the audit process and general liability. Each runs only when its inputs are given |
| tools/builder/expr.py | The small expression language of conditions and decision tables |
| cases/<case>/ | One case: documents, extracts, truth, labels, expected files and, where review items exist, hitl.json |

## Following W1 from a printed cell to a finding

W1 is Summit Roofing, a Georgia roofing contractor on policy WC-4410-2291 that took effect on 2025-03-01. The carrier is Peachstate Mutual Insurance Company. The example follows the overtime exclusion rule, F8-OT, because it touches a document, the payload, a record, a function and two tables.

### Step 1, the document prints overtime pay

Document D002 is the payroll register spreadsheet. On the sheet "Payroll Register", cell H67 prints `283.50`. That is overtime pay for one pay period of worker 1001, Marcus Bell, class 5551.

### Step 2, the payload cites the cell

The expected payload (cases/c01-summit-roofing/expected/payload.json) turns the printed cells into values. Each value is an envelope that says where it came from and what dates it covers. For worker 1001, the first overtime entry reads:

```json
{
  "period": "2025-Q2",
  "period_start": "2025-04-04",
  "period_end": "2025-06-27",
  "overtime_total": {
    "value": 2929.5,
    "source": {
      "source_class": "document",
      "document_id": "D002",
      "parts": [
        { "document_id": "D002", "raw": "283.50", "sheet": "Payroll Register", "cell": "H67" },
        { "document_id": "D002", "raw": "283.50", "sheet": "Payroll Register", "cell": "H77" }
      ]
    },
    "valid": {
      "kind": "period", "basis": "inferred", "from": "2025-04-04", "to": "2025-06-27",
      "note": "The span of the 7 printed values it is built from"
    }
  },
  "premium_portion": {
    "value": 976.5,
    "source": {
      "source_class": "derived",
      "formula": "One third of the overtime pay printed for the worker"
    }
  }
}
```

The snippet shows two of the seven parts. `overtime_total` is 2,929.50, the sum of seven printed cells. `premium_portion` is 976.50, one third of it. The field `valid` says the figure covers 2025-04-04 to 2025-06-27, and the basis is `inferred` because no document prints that span as one date range.

### Step 3, the rule record says what the rule reads and where

The record reference/rules/F8-OT.yaml carries these fields (comments removed here for length):

```yaml
id: F8-OT
kind: finding
function: tools/builder/evaluate.py::f8_overtime
versions:
  - version: '1.0'
    effective_from: '2024-01-01'
    effective_to: null
    effective_basis: policy_effective_date
    operator: exclude_fraction
    inputs:
      - path: workers[*].overtime[*].premium_portion
    parameters:
      - table: rule_parameters
        key: [rule_id]
        columns: [value]
      - table: payroll_rules
        key: [state, rule_id]
        columns: [value]
    outputs:
      - kind: finding
        id: F8
    authority:
      - source: Premium audit primer for workers' compensation and general liability
        citation: Section 2.2, overtime row
        text_hash: sha256:ab79df78...
explanation_template: 'F8: overtime premium of {excluded} excluded, one in {divisor} of overtime pay'
```

The record holds no divisor and no state list. It holds the names of the two tables, and the columns to search them by.

### Step 4, the tables hold the numbers

Two tables answer the two questions the rule has. The first is "does this state exclude the overtime premium?" The row for Georgia in reference/data/payroll_rules.csv has these columns:

| state | rule_id | value | condition | effective_from | effective_to | source | verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GA | overtime_premium_excluded | true | overtime premium shown separately by employee | 2024-01-01 | (blank) | NCCI payroll rule; bureau equivalents to confirm | public_fact |

The second is "what fraction is the premium part?" The row in reference/data/rule_parameters.csv is:

| state | rule_id | value | unit | effective_from | effective_to | source | verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ALL | overtime_premium_divisor | 3 | divisor | 2024-01-01 | (blank) | The premium part of overtime paid at time and a half is one third of the overtime pay. NCCI Basic Manual Rule 2-C, as described in the primer Section 2.2. To confirm against the licensed manual | needs_licensed_confirmation |

The `verified` column states how far the number can be trusted. `public_fact` means the source was opened and read. `needs_licensed_confirmation` means the value matches what the primer says and the licensed manual has not been checked. `design_decision` means the project chose the value for the suite.

### Step 5, the function does the calculation

The function is short. It reads the divisor through `params`, which is the engine's guarded reader, and raises the finding:

```python
@rule('F8-OT')
def f8_overtime(ctx, inputs, params):
    work = ctx.work
    if not work['ot_premium']: return {}
    divisor = params.value('rule_parameters', rule_id='overtime_premium_divisor')
    ctx.acc['findings'].append({'instance_id': 'F8-OT', 'finding_id': 'F8', 'status': 'confirmed',
        'direction': 'down', 'exposure_change': float(-work['ot_premium']),
        'premium_change': ctx.ev.delta(ctx.aud, [(k, v) for k, v in work.get('ot_by', {}).items()]),
        ...})
    return {'excluded': work['ot_premium'], 'divisor': divisor}
```

The function does not hold the number 3. It asks for the row.

One part is not in this function. The division that makes `ot_premium` (overtime pay divided by the divisor, only where the state's row says true) runs earlier, in the exposure step of the answer key, in `add_segment` in the same file. That step reads `payroll_rules` and `rule_parameters` through its own helper, so the trace of F8-OT lists the divisor read and does not list the `payroll_rules` read. The number is still read from the tables, and the gap section records that the arithmetic has not yet moved into the rule.

### Step 6, the engine chooses the row

A table row applies when the policy date falls inside its dates. Figure 3 shows the fields the engine compares.

```mermaid
flowchart TB
  d["Policy effective date<br/>2025-03-01<br/>(from the policy extract)"]
  k["Key columns of the table<br/>rule_parameters: state, rule_id<br/>payroll_rules: state, rule_id"]
  rows["All rows in the table"]
  f1["Keep rows where the key columns match<br/>state = GA (or ALL), rule_id = overtime_premium_excluded"]
  f2["Keep rows where effective_from is on or before 2025-03-01"]
  f3["Keep rows where effective_to is blank or on or after 2025-03-01"]
  one["Exactly one row left<br/>value = true"]
  fail["Zero rows or more than one<br/>the run stops with an error"]
  rows --> f1 --> f2 --> f3 --> one
  d --> f2
  d --> f3
  k --> f1
  f3 -->|"not exactly one"| fail
```

*Figure 3. How the engine selects one table row. The fields compared are the key columns, effective_from and effective_to.*

The engine does this for every read, and a read that finds zero rows or more than one fails the run. Tables whose answer depends on an amount, such as the premium discount, add one more step. They have a band, so the key includes `band_from` and the row says `band_to`, and the engine takes the band the amount falls in. For W1 the discount on a standard premium of 70,274.37 is read from the Peachstate Mutual Georgia type A table:

| carrier | state | table_type | band_from | band_to | discount | effective_from | effective_to |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Peachstate Mutual Insurance Company | GA | type_a | 0 | 10000 | 0 | 2025-03-01 | 2026-02-28 |
| Peachstate Mutual Insurance Company | GA | type_a | 10000 | 200000 | 9.1 | 2025-03-01 | 2026-02-28 |
| Peachstate Mutual Insurance Company | GA | type_a | 200000 | 1750000 | 11.3 | 2025-03-01 | 2026-02-28 |

The same bands appear again with effective dates from 2026-03-01 to 2027-02-28, so a policy that took effect a year later would read that copy. Rows with the same key never overlap in dates, and a check reports a gap in dates.

The rule versions are chosen the same way, one level up. `Catalogue.select` takes the date that the version's `effective_basis` names (here the policy effective date), and picks the version whose `effective_from` is on or before it and whose `effective_to` is blank or after it. F8-OT has one version, so any date from 2024-01-01 selects it.

### Step 7, the engine writes the trace and the finding appears

After the function returns, the engine writes a trace entry. The entry for F8-OT in W1 reads:

```json
{
  "rule_id": "F8-OT",
  "version": "1.0",
  "inputs": [{
    "path": "workers[*].overtime[*].premium_portion",
    "values": 21, "from": "2025-04-04", "to": "2025-12-31",
    "documents": ["D002", "D003", "D004"]
  }],
  "parameters": [{ "table": "rule_parameters",
                   "key": { "rule_id": "overtime_premium_divisor", "effective_from": "2024-01-01" } }],
  "selected_by": { "date": "2025-03-01", "basis": "policy_effective_date" },
  "output": { "findings": 1, "excluded": "13724.50", "divisor": "3" },
  "explanation": "F8: overtime premium of 13724.50 excluded, one in 3 of overtime pay"
}
```

The engine made every field of this entry. The `inputs` counts come from the payload paths the record declares. The `parameters` list is the rows the function read through the guarded reader. The `explanation` is the record's template filled with the function's output.

The finding in the result is:

| Field | Value |
| --- | --- |
| instance_id | F8-OT |
| finding_id | F8 |
| status | confirmed |
| direction | down |
| exposure_change | -13,724.50 |
| premium_change | -1,876.34 |

The premium steps then run in order for W1. Manual premium is 76,385.18. The experience modification of 0.92 gives 70,274.37, which is also the standard premium. The premium discount gives 64,789.40, the expense constant gives 64,949.40 and the terrorism charge gives 65,023.42. The minimum premium check leaves 65,023.42 as the final premium. The outcome is `complete_additional_premium`. The result names its rule set, `RS-R2-0002`, which is a content hash of every record, decision table and reference table, so a reader can tell exactly which rules produced it.

## Key scenarios

### Building one case

```mermaid
sequenceDiagram
  title Building case c01 (builder, answer key, engine)
  participant U as Maintainer
  participant B as build.py
  participant E as Answer key
  participant G as Engine
  participant R as Records and tables
  U->>B: python tools/builder/build.py cases/c01-summit-roofing
  B->>B: read spec.json and apply the hitl block if present
  B->>B: draw documents, write carrier extracts, write labels
  B->>E: truth, payload facts, policy dates
  E->>G: run stage "finding" with the case facts
  G->>R: records for the stage, in order
  R-->>G: version chosen by date, declared tables
  G->>E: call f8_overtime with inputs and a guarded reader
  E->>R: params.value(rule_parameters, overtime_premium_divisor)
  R-->>E: row dated 2024-01-01, value 3
  E-->>G: findings and output
  G-->>E: trace entry
  E-->>B: result with findings, premium steps, outcome, trace
  B->>B: validate payload and result against the schemas
  B-->>U: expected/payload.json and expected/result.json
```

*Figure 4. A rule run inside a case build.*

1. The maintainer starts the build for one case folder.
2. The builder reads spec.json. If the case has an answer sheet applied, the decisions are under `hitl` in the spec and the builder reads them as facts.
3. The builder draws the documents, writes the carrier extracts and writes the labels that say where each value is printed.
4. The answer key receives the case truth and runs the stages in a fixed order: date check, checks, classification, exposure adjustment, findings, premium steps, outcome, collectability.
5. For each stage the engine lists the records of that kind, orders them by `depends_on`, then by `sequence`, then by id, and runs each one.
6. For each rule the engine selects the version by date, builds a guarded reader and the inputs, calls the function and writes the trace entry.
7. The answer key assembles the result and the builder validates the payload and result against their schemas.

Failure path. If a function reads a table its record does not declare, the reader raises an error and the build stops before it writes the expected files. If a table read finds no row or two rows, the build stops the same way, naming the table and the key. If the payload or result breaks its schema, the builder prints the schema errors and still writes the files. `python tools/run_checks.py .` then fails on them, so the check run catches a schema error and the build does not.

### Rule record, function and tables, as the engine joins them

```mermaid
flowchart LR
  rec["Record F8-OT.yaml<br/>function, inputs, parameters, versions"]
  fn["Function f8_overtime<br/>evaluate.py, decorator @rule('F8-OT')"]
  t1["rule_parameters.csv<br/>overtime_premium_divisor"]
  t2["payroll_rules.csv<br/>overtime_premium_excluded by state"]
  eng["Engine rules.py"]
  tr["Trace entry in result.json"]
  rec -->|"names the function and the allowed tables"| eng
  fn -->|"registered under the id"| eng
  eng -->|"calls with inputs and a reader limited to the declared tables"| fn
  fn -->|"asks for a row by key"| eng
  eng -->|"the dated row"| t1
  eng -->|"the dated row"| t2
  eng -->|"inputs, rows read, version, output, explanation"| tr
```

*Figure 5. How one rule's record, function and tables are joined by the engine.*

The record and the function never call each other. The engine holds both: it loads the record, finds the function by id, and sits between the function and the tables.

### Applying a reviewer's decision

Some results cannot be finished by the engine. A figure with no date, or two documents that disagree, becomes a review item in `outcome.review_items`. An auditor decides each item, and the decision is written on an answer sheet.

```mermaid
sequenceDiagram
  title Review item, answer sheet and rebuild (case c17)
  participant A as Auditor
  participant S as hitl.json
  participant P as apply_hitl.py
  participant C as spec.json
  participant B as build.py
  A->>S: decision for item RV-DATE-crewlist (period 2025-05-02 to 2025-10-31)
  P->>S: read decisions
  P->>P: check each decision against the open items in expected/result.json
  P->>C: write the effect under "hitl"
  P->>B: rebuild the case
  B-->>A: result shows the override, item no longer open
```

*Figure 6. How an answer sheet reaches a result.*

The steps are: the engine raises the item, the auditor writes a decision in the case's `hitl.json`, `tools/apply_hitl.py cases/<case> --build` validates it against `schemas/hitl.decisions.v0.1.schema.json` and against the open items, writes its effect into spec.json, and rebuilds. The result then shows an entry in `overrides[]` and no longer lists the item.

The suite holds answer sheets for the seven cases that have review items: W2, W6, W10, W11, W13, W17 and W23. Each decision records who decided, when and why. To see the effect without changing the committed case, run `python tools/hitl_demo.py c17-landscaping-mi`, or `python tools/hitl_demo.py --all`. The demo copies the case to a scratch folder, applies the sheet, rebuilds and prints the difference.

There are three kinds of decision. `assign_period` gives a value with no date a period. `resolve_conflict` chooses which of two statements to use. `confirm` records that a human accepted the held item. Only the first two change facts the date check reads. A `confirm` answers the item and moves nothing else, because the rules that would price a held finding do not exist yet. Failure path. A decision that names an item the result does not hold, or that uses a kind the item does not allow, is skipped and the script prints its item id and the reason. The other decisions on the sheet are still applied. A sheet that does not match its schema is refused as a whole, and spec.json is left unchanged.

## Detailed design

### What a record holds

The fields are explained in the comment above each field in every record, and in reference/rules/README.md. In short:

| Group | Fields |
| --- | --- |
| Identity | id, title, kind, line, owner, status |
| Binding | function |
| Where it applies | jurisdiction, layer, overrides |
| Order | depends_on, sequence |
| Versions, each with | version, effective_from, effective_to, effective_basis, applies_when, operator, inputs, parameters, decision_table, outputs, rounding, authority, tests |
| Words | explanation, explanation_template |
| Change record | history |

### Operators and the function field

Each version carries an `operator`, which names the kind of calculation (for example `exclude_fraction` for F8-OT). The `function` field names the code that performs it. The operator tells a reader and the checks what kind of calculation to expect. The function is what runs. Where no operator expresses the calculation, the operator is `custom`, and reference/rules/CUSTOM.md lists those rules.

### Conditions and decision tables

A condition in a record (`applies_when`) or a row in a decision table is written in a small expression language, defined in reference/rules/EXPRESSIONS.md and implemented in tools/builder/expr.py. It allows paths, numbers, dates, strings, the arithmetic and comparison operators, `and`, `or`, `not`, `in`, and eight functions (min, max, sum, round, days_between, weeks_between, prorate, lookup). Arithmetic is decimal. The parser rejects anything else, so a record cannot run arbitrary code. The audit outcome is chosen this way: OUT-DECISION reads reference/rules/tables/OUTCOME.csv from the top and takes the first row whose condition is true. The last row must have the condition `true`.

### Rule sets

A rule set is a fingerprint of all 97 records, the decision table and every reference table. reference/rules/RULESETS.md lists each published fingerprint under an id. Every result names the id of the rule set that produced it. Changing one rate or one record changes the fingerprint, so a new row must be published.

### Table conventions

Every parameter table has the columns state, effective_from, effective_to, source and verified. Percentages are stored as percentages (9.1 means 9.1 percent). A table's schema in reference/data/schemas/<table>.json names its key columns and its lookup kind (exact, band or other). Each table's companion file lists known gaps.

## How the parts check each other

"The parts check each other" means that each link between two parts has a check that fails when the link breaks. No single check proves the audit is right. Together they catch a record that points at nothing, a function nobody can reach, a table nobody declared and a result that drifted from the last release.

| Link | Check that guards it | What it catches |
| --- | --- | --- |
| Record to function | tools/rule_catalogue_check.py | A record with no function, a function with no record, a `function` field that names a different function |
| Record to payload | tools/rule_catalogue_check.py | An input path that does not exist in the payload schema |
| Record to tables | tools/rule_catalogue_check.py and the engine | A declared table or column that does not exist, and at run time a read of an undeclared table |
| Record to primer | tools/rule_catalogue_check.py and tools/primer.py | A cited primer section that does not exist, or whose text changed since the hash was taken |
| Record to its own file | tools/rule_catalogue_check.py | A record not in canonical form, or a README out of date |
| Record to tests | tools/rule_catalogue_check.py | A listed test that does not exist |
| Record to rounding | tools/rule_catalogue_check.py | A rule that produces money and states no rounding |
| Record to record | tools/rule_catalogue_check.py | Overlapping versions, a cycle in depends_on, two rules of one layer on the same facts with no override |
| Table to its schema | tools/rule_catalogue_check.py and the pack validator | A row with a missing source, a `verified` value not allowed, a gap or overlap in dates |
| Table to its companion file | tools/table_docs.py --check | A companion file out of date |
| Function to table values | the engine's guarded reader and the unit tests in tests/rules | A function that reads an undeclared table. A hardcoded number would still run, so the tests compare the value in the trace with the table row, which fails if the function used a different number |
| Payload to documents | tools/provenance_check.py and tools/payload_document_check.py | A value whose cited cell does not print it, a derived value whose parts are not printed, a date with no printed source |
| Documents to labels and files | tools/quality_check.py | A file that does not open, a label with no file, a printed company not in the party master, wording that marks a document as made up |
| Cases to each other | tools/cross_case_check.py | A person or employer number shared where it must not be |
| Results to the last release | the baseline comparison in the work package routine | A change in premium, outcome or findings that nobody meant |
| Payload and result to schemas | tools/run_checks.py | A value outside its contract |
| MDM and party intelligence | tools/matching_request.py --suite and the schemas | Identity requests and responses that no longer validate |

The checks that matter most to a person changing a rate are the last three rows of the middle block: rebuild the cases, compare the results with the committed ones, and see which premiums moved. tools/rule_impact.py lists the rules and cases a change in a table can touch.

What the checks do not do. They do not confirm that a rate is right. They confirm that the rate has a source, a date and a status. The `verified` column holds that judgement.

## Coverage and gaps

The answer is that coverage is complete for the cases that exist and has known gaps beyond them. The list below is exact as of this commit.

What is covered:

- Every rule the answer key applies has a record, a bound function, unit tests and a cited authority. The count is 97 records and 97 functions, and 654 tests pass.
- Every finding the 23 cases raise (F1 to F12) is produced by a rule with a record. Finding F4 is raised by the function of rule F3, which chooses the finding id from the case's class entry.
- All 23 audit cases reproduce their release 1 premium, outcome and findings, apart from the changes already reported.

Gaps in how it works:

- The 50 rules of work package 5 are tested and have records, but they run on no case yet. Work package 6 plants the facts they read, adds the payload fields they need, and places their results in the exposure arithmetic and the premium chain. Until then they skip, and no result changes.
- The exposure arithmetic is still in `Evaluation.exposure` and its helpers in evaluate.py. The finding rules report it and the premium rules read it. Because of this, a trace shows the table reads that the rule's own function makes and omits the reads made earlier in the exposure step (the `payroll_rules` read for F8-OT is one). Moving this arithmetic into the rules is later work.
- Money rounding to 0.01 is in code, not in a table.
- The answer key is computed from the case's truth. It is not inferred from documents, so it shows what a correct audit reaches, not how a pipeline reads a page.
- All 97 records have the status `draft`, and the `text_hash` of every licensed source is null. Nothing is approved.
- The decisions on an answer sheet that would price a held finding (a `confirm`) are only recorded.

Gaps in the tables, listed in each table's companion file under Known gaps. Rows marked `design_decision` below are test values the project set, because the real value was not found in a source that could be read:

- Employers liability increased limits: the national Table 1 of NCCI Item B-1425 is loaded for three limit combinations in 28 states, from the 2011 filing. Louisiana and Oregon have a state exception that was not found, so their rows are test values that copy the national table (cases W15 and W21).
- Waiver of subrogation: the uniform North Carolina charge is loaded from the rate bureau's circular. The Florida rows for W12 are test values that copy it.
- Construction wage credits: the Pennsylvania bands for policies from 1 October 2026 come from the PCRB filing as filed, and approval was not read. The New Jersey 2026 bands (W29) and the New York bands (W27) are test values, because the NJCRIB table and the NYCIRB table by class code were not found.
- Still empty: gl_class_versions. No planned case needs it.
- Not loaded: the domestic per capita amounts, the interchange of labor states, the short-rate tables and the Pennsylvania credit bands for 2025. The South Carolina noncompliance basis is loaded as a multiple of payroll, and the answer key cannot price that.
- Many rows are marked `needs_licensed_confirmation`, so those numbers can move when the licensed source is read.

Work not yet done is work packages 5 to 11 of the release 2 specification. They cover the rules fully in the answer key, changes to existing cases, new cases W25 to W36, more checks, the method page, documentation and outside documents.

## Companion files

Every file that holds data has a companion that says what it is and how to maintain it. The index is reference/README.md.

| Files | Companion | Made by |
| --- | --- | --- |
| reference/data/*.csv (42 tables) | reference/data/<table>.md and reference/data/README.md | tools/table_docs.py, run by the pack build |
| reference/data/schemas/*.json | reference/data/schemas/README.md, and the description fields inside each schema | the pack build |
| reference/metadata/dataset.json and code_lists/*.json | reference/metadata/README.md, and the description field inside each file | tools/table_docs.py |
| reference/rules/*.yaml (97 rules) | the comment above every field, and reference/rules/README.md | tools/rule_record_docs.py |
| reference/rules/tables/*.csv (decision tables) | reference/rules/tables/<table>.md and README.md | tools/table_docs.py |
| reference/primer/*.md | reference/primer/README.md | written by hand |

tools/rule_catalogue_check.py reports any companion that is missing or out of date, so a maintainer who changes a table or a record learns at once if the explanation no longer matches.

## How to work with the parts

| To do this | Edit | Then run |
| --- | --- | --- |
| Change a rate or a limit | The row in tools/build_reference_pack.py (end the old row, add a new one) | python tools/build_reference_pack.py reference (it also rewrites the companion files), python tools/rule_catalogue_check.py, rebuild the cases |
| Change what a rule says or reads | The record, then python tools/rule_record_docs.py <id> | python tools/rule_catalogue_check.py, python -m pytest tests |
| Change how a rule calculates | The function in evaluate.py, and a new version of the record if the method changed | The same, then compare every result with the committed one |
| Add a rule | A function, a record, tests | The steps in reference/rules/README.md |
| Answer a review item | cases/<case>/hitl.json | python tools/apply_hitl.py cases/<case> --build |
| Show a decision's effect | Nothing | python tools/hitl_demo.py <case> |

After any change, publish a new row in reference/rules/RULESETS.md, because the rule set fingerprint has changed.

## Alternatives considered

| Alternative | Why it was not chosen |
| --- | --- |
| Keep every rule and number in the Python file | A rate could not be changed without a code change, nobody could see a rule's authority, and no result named the rules it used |
| Put the arithmetic in the record, as expressions, for every rule | Most rules need loops over workers and classes, which the expression language deliberately cannot do. Records stayed readable by keeping the steps in functions |
| Write the trace by hand in each result | The user rejected this. A trace must come from the run so it cannot disagree with what ran |
| Infer the answer from the documents | That is the work of the pipeline under test. The answer key must not share its errors |
| One table for all parameters | Tables differ in key and shape. A band table, a state table and a limits table cannot share one key without empty columns |

## Open questions

Owner of each is the project owner.

- The real Louisiana and Oregon increased limits tables, the Florida waiver charge, the New Jersey credit table and the New York wage and credit table, to replace the test values.
- The South Carolina noncompliance basis, and whether Pennsylvania Filing 347 was approved as filed.
- When to approve records, which needs a second reviewer and the licensed manuals.
