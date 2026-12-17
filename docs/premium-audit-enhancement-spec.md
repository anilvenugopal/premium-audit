# Premium audit enhancement specification, release 2

This specification extends the premium audit case suite to cover rules found missing in two reviews of 29 November 2026. The first is the workers compensation overview review, with gaps G1 to G13. The second is the research report on premium audit rules, with items R1 to R25. It is written for a Claude Code session working in the `premium-audit` repository. The session reads `CLAUDE.md` first, then this file, and works through the work packages in order.

Release 2 first gives every document and every fact a date and a period, so the engine can tell one year's records from another, and sets the record format every rule will use. It then changes the payload schema to 0.4 and the result schema to 0.3, adds effective-dated reference tables, extends the answer key (`tools/builder/evaluate.py`), plants new facts in existing cases, and adds new cases. The MDM request and response (0.3) and the party intelligence result (0.1) do not change shape.

## Status on 3 December 2026

Work packages 0 to 6 are done on branch `release-2`, and so are the stages of the payload engine (E1 to E4) and the end-to-end pipeline that adds the matching steps (`docs/end-to-end-run.md`). There are 100 rule records, 42 reference tables and 930 tests. 71 of the first 98 rules appear in the trace of at least one case, and so do the two rules added after them. The other 27 are covered by unit tests only, or wait for the new cases of work package 7: ASSIGNED-RISK, AUDIT-CLOCK, AUDIT-PERIOD, AUDIT-TYPE-CHECK, BUREAU-OVERRIDES, CANCELLATION-METHOD, CONSTRUCTION-WAGE-CREDIT, DEDUCTIBLE-POLICY, DISEASE-LOADING, EXPENSE-ALLOWANCE, FARM-OPERATIONS, GL-AREA-ADMISSIONS-TOTAL-COST, GL-GROSS-SALES, LONG-TERM-POLICY-UNITS, NON-PAYROLL-BASIS, NONCOMPLIANCE-BY-STATE, NY-PAYROLL-LIMITATION, OFFICER-EDGE-CASES, PEO-POLICY-MODEL, PREMIUM-CREDIT-VERIFICATION, SCHEDULE-RATING-AT-AUDIT, TELECOMMUTER-8871, UNCLASSIFIED-BUSINESS, USLH-LOADING, VOLUNTARY-COMPENSATION, WRAP-UP-CARVE-OUT and ZERO-EXPOSURE.

Work package 6 is done except two items that were not planted: the abrasive blasting disease loading in W10 (no class or loading could be confirmed) and the construction operation without separate records in W12 (it would change nothing). The deviations from this specification are in `CHANGELOG.md`.

Goal 2 below, that the payload carries every fact the rules need, each with its source, is not met. A check on 3 December 2026 found that 18 of the 39 facts planted in work package 6 exist only in the builder's private record of the case (`spec.json`) and not in the payload. The payload also lacks several facts the rules read for every case, such as the carrier name and the audit completion date. Working rule 11 and work packages E1 to E4 below fix this.

Decision of 3 December 2026: the engine that reads only the payload and the reference pack moves from release 3 into release 2, as work packages E1 to E4. The answer key stays computed from the builder's record, so it is still the independent check. The generic evaluator that reads the rule records directly stays in release 3.

## Goals of release 2

1. Every rule in the two reviews that moves premium, or decides whether premium can be collected, is implemented in the answer key. Its values sit in an effective-dated reference table with a cited source, and at least one case tests it.
2. The payload carries every fact those rules need, each with its source, as payload 0.3 does today.
3. Every existing result that changes, changes on purpose: each change is listed in this specification and in the change log before the case is rebuilt.
4. Every document records its own date, the period it covers and how each was found. Every fact in the payload records the period or date it is true for, and the basis of that date.
5. Facts that change over time, such as officers, addresses and ownership, are kept as dated statements, so a change of chief executive shows as two terms of office.
6. Before any rule runs, the answer key sets aside facts outside the audit period and reports them, and refuses to set premium from facts with no known period.
7. Every rule, old and new, has an approved record holding all its details, bound to its answer-key function, with unit tests for its boundaries. Every result records the rule set that produced it and a trace of every rule run.
8. All checks pass at the end of each work package.

## Non-goals of release 2

- The generic evaluator and its operator library, which read the rule records directly. It comes in release 3, and must reproduce the answer key's results. Changed on 3 December 2026: the engine that reads the payload and the reference pack and calls the same rule functions as the answer key is part of release 2 (work packages E1 to E4). The answer key is still computed from the builder's record, so it is still the independent check.
- Rule change management: watching sources, impact reports and approvals. It comes in release 4.
- A separate store of record history. Dates live on the facts themselves in this release.
- The governance and architecture gaps from the coverage matrix, G39 to G45. They cover the AI systems program, information security and privacy, accuracy measurement, performance, integration and failure handling, the auditor's workbench, and the architecture documentation. They are documents and controls, not case suite code, and go into a separate governance and architecture document.
- Licensed manual content. Values that come from NCCI, ISO or bureau manuals behind a licence are loaded only where a public filing or bureau page states them. Every other value is marked `needs_licensed_confirmation`.
- The claims classifier, the document extractors and the MDM service.
- Updates to the Product Documantation outside the repository (data requirements workbook, schema guide, primer, work plan). Work package 11 lists what must change in them. That work is done in a claude.ai session.

## Alternatives considered for release 2

| Alternative | Decision |
| --- | --- |
| Change only results, with no new documents or payload fields | Rejected. The answer key would apply rules to facts no document shows, so an extractor could never be tested against them |
| One new case per rule | Rejected for most rules. Planting a rule in an existing case of the right trade and state keeps the suite realistic and small. New cases only where no existing case fits |
| Make new payload fields required | Rejected. All new fields are optional, so payload 0.3 files stay valid under 0.4 until rebuilt |
| Fill missing dates with a best guess and carry on | Rejected. An inferred date is always marked as inferred, and rules decide which bases they accept |
| Date only the documents, not each fact | Rejected. One document can hold facts for several periods: a register row has its own check date, and an annual report names officers as of its filing |
| Build the engine in this release alongside the new rules | Rejected on 29 November 2026. Accepted on 3 December 2026 for the payload engine only, because the answer key is not an engine that reads inputs, and nothing else tests whether the payload holds what the result needs. The key stays computed from the builder's record, so the two routes still check each other |

## Release plan for the audit engine

| Release | Content |
| --- | --- |
| 2, this specification | Date model. Rule record format and parameter table conventions. New rules in the answer key, each with its catalogue record. New and changed cases. From 3 December 2026: the payload engine, which produces the audit result from the payload alone (work packages E1 to E4) |
| 3 | The generic evaluator and operator library, reading the catalogue records and parameter tables. It must reproduce every answer-key result. A rule catalogue generated from the records |
| 4 | Rule change management: a watch list of sources, comparison of changed source text with the stored text hash, impact reports run over the case suite, approvals |

## Parts of the repository this release touches

```mermaid
flowchart LR
  REF[reference/data/*.csv<br>effective-dated tables] -->|rows read by state and date| EVAL[tools/builder/evaluate.py<br>answer key]
  RULES[reference/rules/*.yaml<br>rule records] -->|one record per rule function| EVAL
  SPEC[cases/*/spec.json<br>case definitions] -->|planted facts| DOCS[tools/builder/documents.py<br>tools/forms.py<br>renderers]
  SPEC -->|truth| EVAL
  DOCS -->|documents and labels| PAY[tools/builder/payload.py<br>expected payload 0.4]
  EVAL -->|date check, findings, steps, collectability| RES[expected result 0.3]
  GEN[tools/schema_gen.py] -->|payload 0.4, result 0.3| SCH[schemas/]
  PAY --> CHK[tools/run_checks.py<br>quality_check.py<br>payload_document_check.py<br>cross_case_check.py]
  RES --> CHK
  RES --> SITE[site/build.py<br>method page]
```

## Order of work for each work package

```mermaid
flowchart TD
  A[Read the work package] --> B[Add reference rows with source and effective dates]
  B --> C[Add schema fields in tools/schema_gen.py]
  C --> D[Add or change the rule in evaluate.py]
  D --> E[Plant facts in spec.json and renderers]
  E --> F[Rebuild each affected case]
  F --> G{Result change matches<br>the expected change table?}
  G -->|no| H[Stop. Find the cause before going on]
  G -->|yes| I[Run provenance, quality,<br>independent and cross-case checks]
  I --> J[Rebuild matching suite, guides and method page]
  J --> K[Commit with the change log entry]
```

## Working rules for the session

These add to the rules in `CLAUDE.md`.

1. Before work package 1, copy every `cases/*/expected/**/result.json` to `baseline/release-1/` and commit. Every later comparison uses this baseline.
2. A rebuilt case must match its baseline in final premium, outcome and finding ids, except for the changes this specification lists for that case. Any other difference stops the work until it is explained.
3. Every reference row carries `effective_from`, `effective_to`, `source` and `verified`. `verified` is `public_fact` when a public bureau page, filing or statute states the value, and `needs_licensed_confirmation` otherwise.
4. Rules read values only from reference tables. No rate, limit, threshold or date appears in code.
5. A rule picks reference rows by the policy effective date, unless the rule itself says otherwise. NCCI changes apply to policies effective on or after their date.
6. Every new document follows the realism rules in `skills/case-document-construction/SKILL.md`. Every company and person printed is in `reference/parties.json`, with an invented name.
7. Every value cited in a payload must resolve to its document box or cell. `provenance_check.py` must report no document-only or unmatched values.
8. Write `CHANGELOG.md` entries in the form: date, work package, cases rebuilt, each result change with old and new premium.
9. Every fact the builder writes into a payload carries a validity, with its basis. A date the documents do not show is marked `inferred` or the period is `unknown`. The builder never fills a date silently.
10. Every rule function in `evaluate.py` is bound to its record with `@rule("<rule_id>")`. Rule details live only in the record. No rate, date, threshold or authority is written in code.
11. Added 3 December 2026. Every fact a work package plants is visible in the payload with a source citation. A fact that exists only in `spec.json` or the builder's record is a defect, because no engine can read it.
12. Added 3 December 2026. The engine never reads the answer key, `spec.json` or the builder's record. A test fails if an engine module imports them or opens `spec.json`.

## Decisions needed before starting

| # | Question | Default if not answered |
| --- | --- | --- |
| D1 | Several rules take effect for policies that cannot yet be audited (New Jersey $40 threshold from 1 January 2027; Pennsylvania wage credits from 1 October 2026). Test them by a cancelled policy audited now, or by cases dated in the future? | Use a policy cancelled mid-term and audited in November 2026 for Pennsylvania. Defer the New Jersey 2027 threshold to a later release |
| D2 | Values marked `needs_licensed_confirmation`: load them for testing, or leave the rule untested until confirmed? | Load them, marked, so the rule is tested. Confirmation replaces the value later |
| D3 | Does the method page show rules whose values are unconfirmed? | Yes, with the label "value awaiting confirmation" |
| D4 | May a fact with an unknown period still be used for identity, in the MDM request? | Yes. It may identify a party, but never set premium |
| D5 | How long is an as-of fact, such as an officer named on an annual report, taken to hold? | Until the next dated statement about the same subject, and no longer than 12 months, unless a later document confirms it |
| D6 | Under the correction timing rule, W18's reclassification of its technicians, found at audit, may apply only to the renewal policy, unless the insured misrepresented their duties. Its insured's report kept them in 8810, as did the prior audit. Does W18 treat that as misrepresentation? | Treat it as no misrepresentation: the reclassification applies to the renewal, and W18's result returns more premium than today. The case then tests the timing rule directly |
| D7 | New Jersey's reported $40.00 minimum for 2027 is unconfirmed. Load it? | Load it marked `needs_licensed_confirmation`, and do not use it in any case until confirmed |

## Baseline and branch (work package 0)

1. Create branch `release-2`.
2. Run the full checks and confirm all pass:

```
python tools/run_checks.py .
python tools/cross_case_check.py cases/c*
python tools/matching_request.py --suite
```

3. Copy the expected results to `baseline/release-1/` and commit.

Acceptance: the baseline folder holds 24 result files (23 audits, W19 twice). All checks pass.

## Dates for documents and facts (work package 1)

Today a payload cannot tell one year's records from another. Each received record has a date received and, for some, a period covered. No fact carries the period it is true for, and officers carry no dates. A 2024 payroll sent with the 2025 records would be read as 2025, and a change of chief executive would show as two officers at once. This work package gives every document and every fact a time, says how each time was found, and adds a check that runs before any rule.

### Dates on each received document

Add these to `records.received[]`. Each date carries a `basis`.

| Field | Meaning | Example |
| --- | --- | --- |
| `document_date` | The date the document was issued, signed or filed | An annual report filed 11 March 2025 |
| `period_start`, `period_end` (exist) | The period the document covers | Form 941 for July to September 2025 |
| `as_of_date` | The date a snapshot describes | A state registry record printed 30 September 2025 |
| `received_date` (exists) | The date the carrier received it | From the audit workflow |
| `date_basis` | How the dates were found, from the list below | `printed` |

### Validity on each fact

Add an optional `valid` object to the value envelope.

| Field | Type | Rule |
| --- | --- | --- |
| `kind` | enum: `period`, `as_of`, `unknown` | `period` when the fact holds for a span, `as_of` for a snapshot, `unknown` when no date can be found |
| `from`, `to` | date | Required when `kind` is `period` |
| `as_of` | date | Required when `kind` is `as_of` |
| `basis` | enum, below | How the date was found |
| `source` | location, as in the envelope's source | The box, cell or line where the date is printed. Required when `basis` is `printed` |

The builder assigns `basis` from this list, taking the first that applies:

| Basis | Meaning | Examples in the suite |
| --- | --- | --- |
| `printed` | The date is printed with the fact | A check date on a register row. The quarter on a 941 or state wage report. The tax year on a W-2, 1099 or 940. Policy dates on a certificate of insurance |
| `document_period` | The fact takes the period printed on its document | Every line of a quarterly payroll summary |
| `document_date` | The fact takes its document's date, as an as-of date | An officer named on an annual report. A signer's title on an agreement |
| `message_date` | The fact takes the sent date of the email or letter carrying it | An office manager's description of the work in an email |
| `received_date` | Only the date received is known | An undated phone photo |
| `inferred` | The builder derived the date from other facts, with a note saying how | A job's dates taken from the crew hours by job |

Facts with basis `received_date` get `kind: unknown` for their period, because the date received says nothing about when the fact was true.

### Timelines for facts that change

Add `timelines[]` to the payload for officers, addresses, ownership, company names and classes:

| Field | Content |
| --- | --- |
| `subject` | The entity or person the timeline describes |
| `attribute` | `title`, `address`, `ownership_pct`, `legal_name`, `class_code` |
| `statements[]` | Each dated statement: value, `valid`, source |
| `intervals[]` | Derived: each value with the dates it held, built by decision D5 |
| `conflicts[]` | Statements that give different values for the same date |

Officers keep their place in `officers[]`. Each officer entry gains a `valid` period taken from its timeline, so a chief executive who left in June and a successor who started in July are two entries with two periods.

### The date check before any rule

Add `date_check` as the first step of the answer key, before the 10 checks. It sorts every fact the rules read:

| Fact | Treatment | Recorded in the result |
| --- | --- | --- |
| Valid within the audit period | Used | Count only |
| Valid wholly outside the audit period | Set aside. Raises a data quality issue for an out-of-period record | `date_check.out_of_period[]`, with the document and the period |
| Partly inside | Used for the part inside, by check date or by proration where the rule allows | `date_check.split[]` |
| Period unknown | Not used to set premium. Raises a records request for dated records, or an auditor decision | `date_check.unknown_period[]` |
| Two statements in conflict | The earlier timeline interval holds. The finding that depends on it is held for an auditor | `date_check.conflicts[]` |

Add `date_check` to result 0.3 with these four lists and their counts.

### Builder changes for dates

1. `tools/builder/documents.py` and `tools/forms.py`: every renderer records the document's own date, period and as-of date in the labels, with the box or cell where each is printed.
2. `tools/builder/payload.py`: assign `valid` to every value by the basis list. Register rows take their check date. Forms take their printed period. Registry records, agreements and annual reports give as-of dates. Emails give their sent date. Undated photos give `unknown`.
3. Build `timelines[]` from the statements, and derive intervals and conflicts.
4. `tools/builder/evaluate.py`: add `date_check`. The answer key's own truth must not be used to exclude a record. Only the payload's dates decide.
5. `tools/provenance_check.py`: check that every `valid` with basis `printed` points at a printed date that matches.

### Cases that test the date model

| Test | Case | What is planted | Expected |
| --- | --- | --- | --- |
| T1 | W9 Commonwealth Office | The office manager also sends the 2024 payroll register, by mistake | Set aside as out of period, with a data quality issue. Premium unchanged |
| T2 | W18 Northstar | Ingrid Solberg is chief executive until 30 June 2025. A successor, newly mastered, takes office on 1 July, as the annual renewal and a board resolution show | Two officer periods. Officer payroll limits prorated by weeks served |
| T3 | W17 Great Lakes Lawn | A phone photo of a handwritten crew list with no date | Period unknown. Not used for premium. A records request for dated crew records |
| T4 | W13 Lakeshore | The Wisconsin record names Robert Lindqvist as Badger's manager. A Badger letter of the same month is signed by a different manager | A timeline conflict. The finding resting on Badger's management is held |

The existing out-of-period records keep their planted issues. `date_check` now raises them from the payload's dates: W5's May 2025 payment before the policy period, and W6's dispatch summary past it.

### Order of work and acceptance for the date model

1. Add the fields to `tools/schema_gen.py` and regenerate.
2. Change the renderers and the payload builder.
3. Rebuild all 23 cases. Premiums, outcomes and findings must match the baseline, except T2.
4. Plant T1 to T4 and rebuild those four cases.

Acceptance: every value in every expected payload has a `valid`. `provenance_check.py` confirms every printed date. `date_check` reproduces the out-of-period issues in W5 and W6 without the case builder's truth. The results for T1 to T4 match the table.

## Rule records, rule sets and parameter tables (work package 2)

Every rule in the answer key gets a catalogue record in a fixed format. The engine in release 3 reads rules from these records, and every rule is governed, tested and explained the same way. This work package fixes the format and its semantics, binds every answer-key function to its record, writes records for the existing rules, and adds the checks. Work package 5 writes a record for each new rule as it is added.

### Rule details held once, in the record

Each rule's details live once, in its record: `reference/rules/<rule_id>.yaml`, validated by `schemas/rule_record.v0.1.schema.json`. Code holds no rule details. An answer-key function is bound to its record by a decorator that names the record and nothing else:

```python
@rule("F8-OT")
def overtime_exclusion(ctx, inputs, params):
    """Body only. Authority, dates, inputs and parameters are in reference/rules/F8-OT.yaml."""
```

At start-up `tools/builder/rules.py` loads every record, validates it, checks that each bound function's inputs and parameters match the record, and registers the function for the record's versions. The answer key refuses to run if any record lacks a function or any function lacks a record. In release 3 most records run on the engine's operators with no function. The decorator then remains only for rules no operator can express, and those are listed in `reference/rules/CUSTOM.md` with the reason.

### Rule record fields

| Field | Type | Content |
| --- | --- | --- |
| `id` | string, pattern `^[A-Z0-9-]+$` | Stable for the life of the rule. Never reused |
| `title` | string | Plain-language name |
| `kind` | enum: `date_check`, `check`, `classification`, `exposure_adjustment`, `finding`, `premium_step`, `outcome`, `collectability` | The stage the rule acts in, which also sets its order |
| `line` | enum: `WC`, `GL`, `both` | |
| `jurisdiction` | object: `states` (list or `all`), `bureau` (`NCCI`, `WCIRB`, `NYCIRB`, `PCRB`, `DCRB`, `NJCRIB`, `MWCIA`, `ISO`, others) | Where the rule has force |
| `layer` | enum: `statute`, `bureau_rule`, `carrier_filing`, `carrier_guideline` | Its source of authority, which sets precedence |
| `overrides` | list of rule ids, optional | Rules this rule replaces where both apply. Required when a narrower rule replaces a general one |
| `depends_on` | list of rule ids | Rules whose outputs this rule reads. Must form no cycle |
| `carrier_option` | object, optional: `option_id`, `default` | For rules a carrier adopts by choice or by endorsement, such as the noncompliance charge |
| `versions[]` | list | One entry per version of the rule's method. Fields below |
| `explanation` | string | What the rule does, written for an auditor |
| `explanation_template` | string | The sentence shown in a result, with placeholders filled from the trace, such as `Overtime premium of {excluded} removed from {worker} in class {class_code}` |
| `owner` | string | The role accountable for the rule: premium audit, actuarial, or compliance |
| `status` | enum: `draft`, `in_review`, `approved`, `published`, `retired` | Lifecycle state, below |
| `history[]` | list: `date`, `change`, `author`, `approver`, `reason`, `ticket` | Every change to the record |

Each version holds:

| Field | Type | Content |
| --- | --- | --- |
| `version` | string, `MAJOR.MINOR` | MAJOR when the method or outputs change, MINOR for corrections that change no result |
| `effective_from`, `effective_to` | date, date or null | The span in which the version applies, inclusive at the start and exclusive at the end |
| `effective_basis` | enum: `policy_effective_date`, `exposure_date`, `audit_completed_date`, `notice_date`, `transaction_date` | Which date selects this version. Required, never assumed |
| `applies_when` | expression | Further conditions: classes, policy types, facts in the payload |
| `operator` | enum, below | The calculation, or `custom` for a bound function |
| `inputs[]` | list: `path`, `type`, `required`, `accepted_validity`, `min_confidence`, `when_missing` | The facts the rule reads, with what it accepts. `when_missing` is one of `hold`, `skip`, `use_default`, `request_records` |
| `parameters[]` | list: `table`, `key`, `columns` | The reference values it reads |
| `decision_table` | file name, optional | For a method that varies by condition |
| `outputs[]` | list: `kind` (`finding`, `premium_step`, `exposure_change`, `data_quality_issue`, `records_request`, `flag`), `id` | What the version writes into the result |
| `rounding` | object: `step`, `mode` (`half_up`, `half_even`, `down`, `up`), `stage` (`per_worker`, `per_class`, `per_policy`) | How results are rounded. Required for any version that produces money |
| `authority[]` | list: `source`, `citation`, `edition`, `retrieved_on`, `text_hash`, `licence` (`public`, `licensed_reference_only`) | The legal or bureau basis. Licensed text is cited and hashed, never copied into the repository |
| `tests[]` | list of test ids | Unit tests for this version, and the cases that raise it |

### How the answer key selects a rule version

For each rule, in this order:

1. Take the versions whose `jurisdiction` covers the state of the exposure.
2. Read the date named by `effective_basis` and take the version whose span contains it. For `exposure_date`, select per item: per check date for payroll, per week for weekly caps.
3. Test `applies_when` against the payload.
4. Where two rules both apply and one lists the other in `overrides`, run only the overriding rule. Otherwise, where layers differ, `statute` outranks `bureau_rule`, which outranks `carrier_filing`, which outranks `carrier_guideline`.
5. Two applicable rules with no override and the same layer are an error in the catalogue, never resolved at run time. `rule_catalogue_check.py` reports them.

A policy that spans a version change uses the version selected by its `effective_basis`. A rule whose authority applies changes by policy effective date, as NCCI items do, uses `policy_effective_date`, so a policy keeps one version for its whole term.

### Order in which rules run

The answer key runs rules by `kind`, in this fixed order:
1. `date_check`
2. `check`
3. `classification`
4. `exposure_adjustment`
5. `finding`
6. `premium_step`
7. `outcome`
8. `collectability`

Within a stage it runs them in the order `depends_on` gives, with ties broken by rule id. The order is therefore the same on every run.

### Expression language for conditions and formulas

Conditions in `applies_when`, decision tables and formulas use one small expression language, defined in `reference/rules/EXPRESSIONS.md`:

| Part | Allowed |
| --- | --- |
| Values | Payload paths, parameter columns, literals of type decimal, integer, date, string, boolean |
| Operators | `+ - * /`, comparisons, `and`, `or`, `not`, `in` |
| Functions | `min`, `max`, `sum`, `round`, `days_between`, `weeks_between`, `prorate`, `lookup(table, key)` |
| Arithmetic | Decimal, never binary floating point |
| Not allowed | Loops, assignment, user functions, file or network access |

The parser rejects anything outside this list, so a record can never run arbitrary code.

### Operator names

Each version names one operator. Release 2 fixes their names and meanings. Release 3 implements them:

| Operator | Meaning |
| --- | --- |
| `include`, `exclude` | Count or remove a pay component or amount |
| `exclude_fraction` | Remove a fraction of an amount, such as one third of overtime pay |
| `clamp` | Hold a value between a minimum and a maximum |
| `prorate` | Scale a value by weeks or days |
| `cap_per_period` | Cap a value per employee per period |
| `reclassify` | Move exposure to another class |
| `split_by_records` | Divide exposure between classes by time records |
| `rate` | Multiply exposure by a rate per 100 or per unit |
| `factor` | Multiply premium by a factor |
| `flat_charge`, `minimum` | Add a fixed charge, or raise premium to a minimum |
| `band_credit` | Apply a credit chosen from bands |
| `share_of_cost` | Charge a share of a contract price |
| `threshold` | Decide by comparing a value with a limit |
| `date_window` | Decide by comparing dates, such as an audit deadline |
| `decision_table` | Take the first matching row of a dated table, then apply its formula |
| `custom` | A bound function, for a calculation no operator expresses |

### Trace of every rule run

Every rule run writes a trace entry into the result under `trace[]`, defined in result 0.3:

| Field | Content |
| --- | --- |
| `rule_id`, `version` | The version that ran |
| `inputs` | Each input path with its value, validity and source |
| `parameters` | Each parameter row used, by table and row key |
| `selected_by` | The date used to select the version, and its basis |
| `output` | What the rule wrote |
| `explanation` | The filled `explanation_template` |

The result's `ruleset` field records the rule set id and its content hash. The same payload and the same rule set always give the same result and the same trace.

### Rule set releases

A rule set is a numbered release of the whole catalogue: every record version and every parameter table, as of one commit. Each release is recorded in `reference/rules/RULESETS.md` with its id, the content hash of all records and tables, its date and its approver. Every result names the rule set that produced it. An audit rerun later can name an older rule set and get the same result.

### Lifecycle and approval

| Status | Meaning | Who moves it on |
| --- | --- | --- |
| `draft` | Written, authority not yet checked | Author |
| `in_review` | Authority checked against the source, tests written | Author |
| `approved` | Reviewed by a second person. The author never approves their own record | Reviewer, from the rule's `owner` role |
| `published` | Included in a rule set | Release step |
| `retired` | No version applies to new audits. Kept for reruns | Owner |

Records for rules that change premium need approval from the actuarial or compliance owner. In this release, approval is recorded in `history[]` by pull request review. The workflow tooling comes in release 4.

### Rule corrections that apply to past audits

A correction to a published version that changes results is a new version, with a `history[]` entry stating that it applies to the past and why. `tools/rule_impact.py` lists every case, and in production every completed audit, that the old version produced and that the new one would change. Those audits are rerun as revised audits with the reason code `revised_after_rule_correction`. The original result and its rule set are kept.

### Decision table format

A CSV file in `reference/rules/tables/`, with the columns `row_id`, `state`, `effective_from`, `effective_to`, `condition`, `formula`, `source`, `verified`. The answer key takes the first row, in `row_id` order, whose dates contain the selection date and whose condition is true. A final row with condition `true` is required, so every case has an answer. Old rows are ended, never edited or deleted.

### Parameter table standard

These apply to every file in `reference/data/`:

1. Each table has a schema in `reference/data/schemas/<table>.json`, giving each column's type and unit, the key columns and the lookup kind: `exact`, or `band` with inclusive or exclusive bounds stated.
2. Required columns: `state` (or `all`), `effective_from`, `effective_to`, `source`, `verified`.
3. Rows with the same key never overlap in dates. Gaps in dates are reported unless the table allows them.
4. A changed value ends its row and adds a new row. Rows are never edited after a rule set is published.
5. `verified` is `public_fact` or `needs_licensed_confirmation`, as in working rule 3.
6. Money is stored with its currency and number of decimal places. Percentages are stored as percentages, never as fractions.

### Tests for every rule version

| Test | Required |
| --- | --- |
| Unit tests in `tests/rules/test_<rule_id>.py` | One for the normal case, one for each boundary: the day before and the day of `effective_from`, the value just below and at each threshold, the first and last band |
| Missing input | One test for each `when_missing` behavior the version declares |
| Case suite | At least one case that raises the version |
| Regression | The whole case suite, compared with the last published rule set |

`pytest tests/rules` runs the unit tests. `rule_catalogue_check.py` fails any version without them.

### Auditor overrides

An auditor may override a rule's output for one audit, with a reason. The override is recorded in the result under `overrides[]` with the rule id, the original output, the new output, the auditor and the reason. An override never changes a record or a parameter table. Overrides are reported by rule, so a rule overridden often is reviewed.

### Records for the existing rules

Write records for every rule the answer key applies today:
- the 10 checks
- the 12 findings
- each premium step
- the outcomes

The authority for each comes from the reference pack's `source` columns and the primer's rule list. Where a source is not yet confirmed, `status` is `draft`. Bind each answer-key function with `@rule`, and move any value still held in code into a parameter table.

### Check on the rule catalogue

Add `tools/rule_catalogue_check.py`. It reports:
- any record failing its schema
- any function without a record, or record without a function
- any input path that does not exist in payload 0.4
- any parameter column or table that does not exist
- versions of one rule that overlap in dates
- rules of the same layer applying to the same facts with no override
- any cycle in `depends_on`
- any version that produces money without `rounding`
- any version without an authority, or without unit tests
- any parameter table row breaking the conventions
- any decision table without a final `true` row

### What this release builds and what it defers

| Part | Release 2 | Later |
| --- | --- | --- |
| Record format, schema and checker | Built | |
| `@rule` binding and start-up validation | Built | |
| Version selection, precedence, execution order | Built in the answer key | Engine in release 3 |
| Expression language | Defined, and used by decision tables in the answer key | Engine in release 3 |
| Trace, rule set id and hash in results | Built | |
| Unit tests per version | Built | |
| Operators run without code | | Release 3 |
| Lifecycle tooling and approval workflow | Recorded in `history[]` and pull requests | Release 4 |
| Impact report for corrections | `rule_impact.py` over the case suite | Over production audits in release 4 |
| Watching sources for changes | | Release 4 |

### Acceptance for the rule records

Every rule function in `evaluate.py` is bound with `@rule` to a valid record. `rule_catalogue_check.py` and `pytest tests/rules` report nothing. Every result carries its `ruleset` and a `trace[]`. No premium, outcome or finding changes in this work package.

## Contract changes for payload 0.4 and result 0.3 (work package 3)

All new fields are optional. Add them in `tools/schema_gen.py`, regenerate, and confirm every existing payload and result still validates. The date fields, `timelines[]` and `date_check` are added in work package 1 and are not repeated here.

### Payload 0.4 additions

| Path | Type | Purpose | Gaps |
| --- | --- | --- | --- |
| `policy.employers_liability_limits` | object: `each_accident`, `policy_limit`, `each_employee`, all money envelopes | Limits printed on the information page | G1 |
| `policy.audit_period` | object: `from`, `to`, date envelopes | Audit period when it differs from the policy period | G7 |
| `policy.premium_credits[]` | object: `type` (`safety_committee`, `drug_free_workplace`, `safety_program`), `state`, `certified_from`, `certified_to`, `evidence` | Credits that need proof at audit | R14 |
| `policy.long_term` | object: `months`, `fixed_rate` boolean | Policies longer than one year and 16 days | R15 |
| `policy.endorsements[].change_type` | add values `waiver_of_subrogation`, `wrap_up_exclusion`, `noncompliance_charge` | Endorsements the new rules read | G9, R5, R6 |
| `workers[].pay_components[].component` | add values `equity_vesting`, `prevailing_wage_trust`, `military_pay`, `third_party_sick_pay`, `perquisite`, `store_certificate`, `group_insurance`, `idle_time`, `retroactive_wage`, `deferred_compensation`, `guaranteed_wage`, `shift_differential`, `per_diem` | Payroll inclusions and exclusions | G2, R7, R8, R16, R17 |
| `workers[].pay_components[].detail` | string enum: for `perquisite`, `company_auto`, `incentive_vacation`, `education`, `relocation`. For `per_diem`, `overnight_documented`, `overnight_undocumented` | Sub-type that decides the treatment | G2, R7 |
| `workers[].overtime` | add `double_time_hours`, `double_time_pay`, `record_basis` (`extra_pay_separate`, `combined_total`), `rate_increase` boolean | Double time and the overtime edge cases | G3, R8 |
| `workers[].class_assignments[].hours` | number envelope | Hours by class, needed for wage credits and splits | R1, G5 |
| `workers[].weekly_pay[]` | object: `week_ending`, `class_code`, `amount`, `hours` | Weekly pay for the New York payroll cap | R2 |
| `officers[].weeks_served`, `officers[].unpaid` | number envelope, boolean | Proration and unpaid officers | R9 |
| `officers[].other_corporations[]` | list of entity references | Several corporations paying one officer | R9 |
| `jobsites[].wrap_up` | object: `program` (`ocip`, `ccip`), `enrolled_from`, `enrolled_to`, `certificate` evidence | Wrap-up carve-out | R5 |
| `jobsites[].project_type` | enum: `commercial`, `one_two_family_residential`, `public_works` | New York cap exclusion, prevailing wage | R2, G2 |
| `exposure_units[]` | object: `state`, `class_code`, `unit` (`vehicle`, `passenger_seat`, `per_capita`, `volunteer`, `athlete_week`), `count`, `evidence` | Bases other than payroll | R12, R13 |
| `sources[].source_type` | add `form_940`, `form_943` | Verification records | G11 |
| `gl.sales_ledger[]` | object: `item` (closed list from ISO Rule 24), `amount`, `include` boolean, `evidence` | Gross sales built item by item | R4, R19 |
| `gl.area`, `gl.admissions` | measure envelopes | Area and admissions bases | R18 |
| `audit_workflow.notice` | object: `sent_at`, `method` (`certified_mail`, `courier`, `electronic`) | Notice of additional premium | R3 |
| `leased_labor[].policy_model` | enum: `master`, `multiple_coordinated`, `multiple_peo` | PEO policy model | R20 |
| `workers[].pay_components[].component` | add values `commission`, `holiday_vacation_sick`, `piecework`, `tool_allowance`, `annuity`, `employee_discount`, `supper_money`, `uniform_allowance`, `employer_plan_contribution` | The remaining payroll items of Rule 2-B | G23 |
| `policy.cancellation` | object: `cancelled_by` (`carrier`, `insured`), `reason`, `effective_date`, `pro_rata_endorsement` boolean | Choosing pro rata or short rate | G27 |
| `policy.voluntary_compensation[]` | object: `group`, `state_law` | Voluntary compensation endorsement | G26 |
| `policy.deductible`, `policy.schedule_rating` | objects with amount or percent and evidence | Deductible and schedule rating | G31, G33 |
| `policy.assigned_risk` | boolean, with plan name | Assigned risk rules | G32 |
| `operations.mercantile_receipts[]` | object: `merchandise_type`, `wholesale` boolean, `amount` | Mercantile classification | G20 |
| `operations.farm_acreage[]` | object: `operation`, `acres` | Farm division by acreage | G19 |
| `contract_vehicles[]` | object: `vendor`, `contract_price`, `fuel_maintenance`, `coverage_evidence` | Vehicles under contract | G25 |
| `gl.subline_exposures[]` | object: `subline` (`premises_operations`, `products_completed_operations`), `class_code`, `basis`, `amount` | GL sublines and their minimum premiums | G35, G36 |

### Result 0.3 additions

| Path | Type | Purpose |
| --- | --- | --- |
| `premium.steps[].step` | add values `ny_payroll_limitation`, `territory_differential`, `construction_wage_credit`, `premium_credit`, `increased_limits`, `waiver_of_subrogation`, `ny_security_fund` | New premium steps |
| `collectability` | object: `state`, `audit_deadline`, `completed_on_time` boolean, `notice_deadline`, `notice_given` boolean, `lookback_limit`, `collectable` (`yes`, `refund_only`, `no`), `reason` | State audit clock |
| `noncompliance` | object: `state`, `method` (`multiple_of_premium`, `multiple_of_payroll`, `audit_cost`), `factor`, `amount`, `conditions_met` boolean | State noncompliance rules |
| `audit_type_check` | object: `required` (`physical`, `mail_or_physical`, `waivable`), `performed`, `compliant` boolean, `reason` | Audit type thresholds |
| `statistical_report` | object: `report_level`, `valuation_date`, `due_date`, `exposure_records[]` (state, class code, exposure, rate, premium, statistical code), `no_exposure` boolean, `correction_type` | The first unit statistical report the audit produces, for G34 |
| `classification_corrections[]` | object: `finding_id`, `direction`, `discovered_on`, `applies_from`, `window`, `reason` | When each reclassification takes effect, for G21 |
| `trace[]` | list, defined in work package 2 | Every rule run, with inputs, parameters and explanation |
| `ruleset` | object: `id`, `content_hash` | The rule set that produced the result |
| `overrides[]` | list, defined in work package 2 | Auditor overrides of rule outputs |

Acceptance: `schemas/premium_audit.payload.v0.4.schema.json` and `schemas/premium_audit.result.v0.3.schema.json` exist. `python tools/run_checks.py .` reports no errors for all 24 expected payloads and results under the new versions. `format_version` stays 0.3 and 0.2 in existing files until each case is rebuilt.

## Reference tables (work package 4)

Add these files under `reference/data/`, each with the columns `state`, `effective_from`, `effective_to`, `source`, `verified`, plus the columns listed. Update `reference/loader.py` and `reference/COVERAGE.md`.

| File | Columns | Content to load | Gaps |
| --- | --- | --- | --- |
| `payroll_rules.csv` (extend) | `rule_id`, `value` | Inclusion or exclusion for each new pay component. Equity at vesting included from 1 January 2024 (NCCI B-1448). Service charges and automatic gratuities included from 1 January 2024 (B-1449). State exceptions from research item A10 | G2, G4, R23 |
| `overtime_rules.csv` | `rule_id`, `value` | One third excluded for time and a half, one half for double time, no exclusion in Pennsylvania and Delaware, no exclusion for F classes, no exclusion without a rate increase | G3, R8 |
| `expense_allowance.csv` | `method` (`daily_cap`, `substantiated_only`, `reasonable`), `per_day_undocumented` | Per diem for documented overnight travel without receipts, paid in addition to wages. NCCI: $75 a day (Item B-1433, restated by B-1448 for policies from 1 January 2024), also North Carolina, Indiana, New York, Minnesota and Wisconsin. Pennsylvania, Delaware and New Jersey: no daily allowance, only substantiated expense is excluded. California: reasonable subsistence, no cap, sent to an auditor. Texas, Mississippi, Massachusetts and Michigan: open, `needs_licensed_confirmation`. The $30 in North Carolina's 2016 manual is superseded | R7, G24 |
| `el_increased_limits.csv` | `limits`, `factor` | Factors for limits above $100,000 / $500,000 / $100,000 | G1 |
| `waiver_of_subrogation.csv` | `type` (`blanket`, `specific`), `percent`, `minimum` | Charge for each waiver type, as filed by the carrier | G9 |
| `ny_payroll_limitation.csv` | `weekly_cap`, `territory_differential` | $1,757.19 a week from 1 July 2024 and $1,833.63 a week from 1 July 2025 (NYCIRB R.C. 2601, R.C. 2633), and $1,922.25 a week from 1 July 2026 (R.C. 2659). Territory differential 0.0 percent | R2 |
| `construction_wage_credit.csv` | `program`, `class_code`, `min_hourly_wage`, `wage_band_from`, `wage_band_to`, `credit_percent`, `overtime_in_wage` | New York CPAP tables for policies from 1 October 2025 and 1 October 2026 (R.C. 2633, R.C. 2659). New Jersey CCPAP minimum $34.00 from 1 January 2024 and $38.00 from 1 January 2026, credits 5 to 25 percent, overtime premium pay excluded from the wage. A $40.00 minimum for 2027 is reported but unconfirmed (NJCRIB Circular 2517 not read). Pennsylvania PCCPAP qualifying rate $40.15 for policies 1 October 2025 to 30 September 2026 and $38.40 for 1 October 2026 to 30 September 2027, overtime premium pay included in the wage. Delaware DCCPAP. NCCI CCPAP states | R1 |
| `premium_credits.csv` | `type`, `percent` | Pennsylvania safety committee 5 percent. Florida drug-free workplace 5 percent. Florida safety program up to 2 percent | R14 |
| `misc_values.csv` (extend `state_misc_values.csv`) | `item`, `value` | Code 7370 payroll per vehicle (Florida $101,000 from 1 January 2026; Connecticut $129,000 employee-operated and $86,000 leased, 2025). Athlete weekly maximum (Connecticut $1,650, 2025). Volunteer ambulance minimum $300 a year (NCCI B-1397). Domestic per capita amounts | R12, R13 |
| `officer_limits.csv` (extend) | | California from 1 September 2026: minimum $66,300, maximum $171,600 | R9 |
| `audit_clock.csv` | `audit_deadline_days`, `notice_deadline_days`, `notice_methods`, `lookback_years`, `refund_deadline_business_days` | New York 180 days (11 NYCRR 161.10). New Hampshire 120 days (RSA 412:35). Georgia assigned risk 90 days, extendable if applied for within 95. Louisiana notice within 90 days and three-year limit, from 1 July 2025 (Act 490 of 2025, R.S. 23:1172.3). California refund within 80 business days (Ins. Code 481.5) | R3 |
| `noncompliance.csv` (replace) | `method`, `factor`, `conditions` | NCCI up to two times estimated premium (B-1429), North Carolina up to three times (Rule 3-A-12-b), Missouri one times, New Hampshire and Florida three times, North and South Carolina up to three times estimated payroll, Massachusetts two times, California audit cost recovery (Ins. Code 11760.1) | R6 |
| `audit_type_rules.csv` | `physical_threshold`, `class_rule`, `waiver_threshold` | Florida physical audit at $10,000 and for all new construction business. California physical audit at $10,500 and for C-39 roofers. New York physical audit at $10,000, waivable under $1,500 | R11 |
| `telecommuter_rules.csv` | `rule_id`, `value` | Code 8871 tests, Texas added by NCCI B-1451, Wisconsin from 1 July 2026 | R10 |
| `gl_sales_items.csv` | `item`, `include` | ISO Rule 24 items to include and to deduct (research item D1) | R4 |
| `classification_rules.csv` | `rule_id`, `value` | States where interchange of labor applies to all business and where only to construction, erection or stevedoring. Governing class applied to miscellaneous employees | G5 |
| `classification_correction.csv` | `direction`, `window`, `applies_from` | NCCI Rule 1-F: a correction that lowers premium applies from inception. One that raises premium applies from inception in the first 120 days, from the date of discovery until the last 90 days, then only to renewal. Exceptions for misrepresentation by the insured and for construction, oil and gas field, employee leasing and labor contracting risks. Florida: the middle period runs from the date the policy is endorsed. California: prospective unless within three months of inception or after notice of review. North Carolina: a request must come within the term or 12 months after | G21, G22 |
| `cancellation_rules.csv` | `reason`, `method`, `table`, `expense_constant_minimum` | Pro rata when the carrier cancels, when the insured retires from the business, or when an assigned risk policy is replaced in the voluntary market. Short rate when the insured otherwise cancels, by the state's short-rate table, unless a pro rata cancellation endorsement applies. Alaska: pro rata, with a fee of no more than 7.5 percent of unearned premium. California uses its own table. Pro rata expense constant no less than $15 in North Carolina | G27 |
| `uslh_percentages.csv` | `percent` or `factor` | North Carolina 58 percent (assigned risk, 1 April 2023). Connecticut 50 percent (2026). Michigan facility 63 percent (2025). Alabama 29 percent (assigned risk, 1 March 2025). New Jersey 50 percent (1 January 2025). Colorado factor 1.75 (1 January 2026) | G28 |
| `expense_constant_rules.csv` | `rule_id`, `value` | The highest expense constant across states, even an if-any state. A tie goes to the state with the largest standard premium. Unchanged when a state is added or deleted. Full on short-term policies except binder replacement or aligning policy dates | G30 |
| `statistical_reporting.csv` | `report`, `valuation_months`, `due_months` | First report valued at 18 months and due at 20. Later reports every 12 months, due 2 months after valuation, to the tenth. Three-year fixed-rate policies first reported at 42 months, due at 44. No-exposure policies reported with no exposure records, or class code 1111 in Pennsylvania | G34 |
| `gl_class_versions.csv` | `class_code`, `iso_revision`, `adopted_from` | The ISO classification revision filed from June 2024, effective about 24 months after filing, by state adoption date | G35, G36 |

Every value above came from the research report of 29 November 2026. Mark each `public_fact` only after opening the cited source. The research report flags the state payroll exceptions (A10) and the GL Rule 24 items as secondary sources, so they start as `needs_licensed_confirmation`.

Acceptance: every new row has a source and an effective date. `reference/COVERAGE.md` lists each new table and its states.

## Rules in the answer key (work package 5)

Add each rule to `tools/builder/evaluate.py` as its own function, bound with `@rule` to a record written in the format of work package 2, with its unit tests. Each rule that changes premium adds a step to `premium.steps`, an entry in `trace[]` and a step in the reconciliation. The rule names below become record ids in upper case.

| Rule | Logic | Reads | Gaps |
| --- | --- | --- | --- |
| `payroll_component_treatment` | Include or exclude each pay component by state and policy date. Perquisites by detail. Severance excluded except pay for time worked and accrued vacation | `payroll_rules.csv` | G2, R16, R17, R23 |
| `overtime_exclusion` | Extra pay shown separately: exclude it all. Combined total at time and a half: exclude one third. Double time: exclude one half. Nothing where the state, the class or the absent rate increase says so | `overtime_rules.csv` | G3, R8 |
| `expense_allowance` | Exclude documented business expenses. For overnight travel without receipts, apply the state's method: a daily cap, substantiated expense only, or a reasonableness review sent to an auditor. The rest is payroll | `expense_allowance.csv` | R7, G24 |
| `governing_class_assignment` | Assign miscellaneous employees and working officers to the governing class of their location | `classification_rules.csv` | G5 |
| `interchange_of_labor` | Split one employee's pay across classes only with time records, and only in states that allow it for that business | `classification_rules.csv` | G5 |
| `standard_exception_8748_drafting` | Classify automobile salespersons in 8748 and draftsmen in 8810, when the records support it | `class_codes.csv` | G6 |
| `general_inclusion_exclusion` | Keep own maintenance and employee cafeterias in the basic class. Classify new construction by own staff separately | `class_codes.csv` | G6 |
| `telecommuter_8871` | Apply 8871 when more than half of time is clerical work at home, never where the basic class includes clerical | `telecommuter_rules.csv` | R10 |
| `officer_edge_cases` | Prorate limits by weeks served. Charge unpaid officers at the minimum. Treat several corporations paying one officer as one | `officer_limits.csv` | R9 |
| `non_payroll_basis` | Price per vehicle, per seat, per capita, per volunteer and athlete weekly caps from `exposure_units` | `misc_values.csv` | R12, R13 |
| `ny_payroll_limitation` | Cap weekly pay per employee in eligible New York construction classes after all other inclusions and exclusions. Skip one and two family residential work. Add the territory differential | `ny_payroll_limitation.csv` | R2 |
| `construction_wage_credit` | Compute average hourly wage by class from payroll without overtime premium, divided by hours. Apply the credit band | `construction_wage_credit.csv` | R1 |
| `premium_credit_verification` | Allow a credit only when its certificate covers the audited period. Otherwise reverse it | `premium_credits.csv` | R14 |
| `increased_limits_charge` | Charge the factor for limits above the standard | `el_increased_limits.csv` | G1 |
| `waiver_of_subrogation_charge` | Charge the filed percent, with its minimum | `waiver_of_subrogation.csv` | G9 |
| `wrap_up_carve_out` | Remove payroll and subcontract cost of enrolled projects from WC and GL, only with a certificate for the period and project payroll records. Otherwise include them | none | R5 |
| `audit_period` | Use the audit period when it is within 30 days of the policy period. Otherwise use the policy period and raise a data quality issue | none | G7 |
| `zero_exposure` | When every class has no exposure, produce the outcome `complete_zero_exposure`, apply the minimum premium, and record why | `premium_algorithm.csv` | G8 |
| `add_class_or_state_at_audit` | Allow a new class when the operations support it. Allow a new state when it is in Item 3C. Otherwise hold the finding | none | G10 |
| `verification_940_943` | Reconcile annual payroll to Form 940, and farm payroll to Form 943 | none | G11 |
| `long_term_policy_units` | Split a policy longer than one year and 16 days into 12-month units, each rated as its own policy. Keep inception rates for three-year fixed-rate policies. Use no anniversary rating date for NCCI policies from 1 May 2017 (NCCI B-1430) | none | R15 |
| `noncompliance_by_state` | Replace the fixed two-times charge with the state method from the table, checking the endorsement at inception and two record requests | `noncompliance.csv` | R6 |
| `audit_clock` | Set the audit and notice deadlines from the state table. Mark the result collectable, refund only, or not collectable, with the reason | `audit_clock.csv` | R3 |
| `audit_type_check` | Compare the audit type performed with the type the state requires | `audit_type_rules.csv` | R11 |
| `gl_gross_sales` | Build gross sales item by item from the ledger, applying Rule 24 inclusions and deductions. Intercompany sales included unless an endorsement removes them. Wholesale value for goods moved to the insured's own store | `gl_sales_items.csv` | R4, R19 |
| `gl_area_admissions_total_cost` | Area and admissions as defined in research item D3. Total cost includes labor, materials and equipment | `gl_classes.csv` | R18 |
| `peo_policy_model` | Audit at client level for multiple coordinated policies | none | R20 |
| `general_exclusions` | Classify aviation, new construction or alterations, stevedoring, sawmills and employer-operated day care separately, unless the basic class includes them | `class_codes.csv` | G14 |
| `principal_business` | Determine the basic class with the largest payroll across all operations | none | G15 |
| `classification_wording` | Apply "all employees", "includes" or "&", "No" or "Not", NOC, "to be separately rated", "stories in height" and local manager | `class_codes.csv` | G16 |
| `unclassified_business` | Use the class that most closely describes a business no class describes, and record its wording | `class_codes.csv` | G17 |
| `multiple_basic_classes` | Allow a second basic class only when all three conditions hold. Otherwise the principal or the higher class. Construction operations by separate records, otherwise the highest rated class at the job. Insured subcontractors by their own work | `classification_rules.csv` | G18 |
| `farm_operations` | Divide payroll by records for each farm operation, otherwise by acreage. Price migrant and seasonal workers as the carrier's filing sets | `class_codes.csv` | G19 |
| `mercantile_classification` | Class a store by the merchandise giving more than 50 percent of receipts, and as wholesale or retail by the majority of receipts | `class_codes.csv` | G20 |
| `classification_correction_timing` | Apply each reclassification from the date the correction table gives. A correction that raises premium may reach only the renewal, unless the insured misrepresented the operations. A reallocation between classes already on the policy is exempt | `classification_correction.csv` | G21 |
| `appeal_and_reaudit_windows` | Reject classification requests outside the state window. Refuse to complete or revise an audit after the state's look-back limit, with its exceptions | `classification_correction.csv`, `audit_clock.csv` | G22 |
| `vehicles_under_contract` | Count one third of the contract price, with fuel and maintenance added, as drivers' payroll when the owner shows no coverage and payroll cannot be obtained | none | G25 |
| `voluntary_compensation` | Price a designated group of workers outside the statute under the manual rules of the named state | `premium_algorithm.csv` | G26 |
| `cancellation_method` | Choose pro rata or short rate by the cancellation reason and endorsements, and apply the state's table and expense constant minimum | `cancellation_rules.csv` | G27 |
| `uslh_loading` | Raise the non-F class rate and minimum premium by the state percentage, on the federal share of payroll only, never on the expense constant | `uslh_percentages.csv` | G28 |
| `disease_loading` | Apply specific, supplemental and supplementary disease loadings | `class_codes.csv` | G29 |
| `expense_constant_policy` | Apply the multistate and short-term expense constant rules | `expense_constant_rules.csv` | G30 |
| `schedule_rating_at_audit` | Keep the schedule credit or debit set at inception unless the carrier's filing says otherwise, and apply it to audited premium | `premium_algorithm.csv` | G31 |
| `assigned_risk` | Apply assigned risk audit timing, the adjustment program surcharge and loss-sensitive rating | `audit_clock.csv`, `premium_algorithm.csv` | G32 |
| `deductible_policy` | Apply the deductible credit to audited premium | `premium_algorithm.csv` | G33 |
| `statistical_report` | Produce the first unit statistical report from the audited result: exposure records by state and class, statistical codes, no-exposure reports and correction reports | `statistical_reporting.csv` | G34 |
| `gl_payroll_definition` | Apply GL payroll, which differs from WC: overtime premium excluded in all states, flat amounts for officers, partners and sole proprietors, and minimum premiums by subline | `gl_classes.csv` | G35 |
| `gl_coverage_parts` | Price products-completed operations, owners and contractors protective, liquor liability, additional insured charges, per project aggregates, if-any rating and flat charges | `gl_classes.csv` | G36 |
| `bureau_overrides` | Apply independent bureau rules where they differ from NCCI, starting with Delaware as a Pennsylvania variant | All tables | G37 |
| `return_premium_timing` | Set the deadline to return unearned premium by state | `audit_clock.csv` | G38 |

Acceptance: each rule is bound to an approved record, has unit tests for its boundaries, and is raised by at least one case in work packages 6 or 7. `rule_catalogue_check.py` and `pytest tests/rules` report nothing.

## Changes to existing cases (work package 6)

Each row plants new facts, so the documents, payload and result change. Rebuild one case at a time and record the old and new final premium in the change log. Cases not listed do not change.

| Case | Facts to plant | Documents that change | Rules tested | Expected result change |
| --- | --- | --- | --- | --- |
| W1 Summit Roofing | Forms 940 for 2025 | New 940 | `verification_940_943` | None |
| W2 Copper Kettle Hospitality | Staff meals as part of pay. A maintenance worker serving the restaurant and the catering operation | Register, cover email | `payroll_component_treatment`, `governing_class_assignment` | Premium rises |
| W3 Copper Kettle West Chester | Overtime for cooks, which Pennsylvania keeps in payroll | Register | `overtime_exclusion` | Premium rises slightly |
| W4 Bright Circuit, California | Double time over 12 hours a day | Register, time records | `overtime_exclusion` | Premium falls slightly |
| W5 Hudson Ridge | The registry prints "Greg Haines" for Pinnacle's managing member | NY registry record | MDM nickname match | MDM response only |
| W6 Delta Line | None. Write the rule behind its held Tennessee finding | None | `add_class_or_state_at_audit` | None |
| W10 Prairie Ridge | Weekend double time. In-house maintenance staff. A draftsman | Register, job descriptions | `overtime_exclusion`, `general_inclusion_exclusion`, `standard_exception_8748_drafting` | Premium changes |
| W11 Raritan Marine | The ferry pier is a public job: prevailing wage pay, fringe paid to a trust | Certified payroll, register | `payroll_component_treatment` | Premium changes |
| W12 Sawgrass Framing | Blanket waiver of subrogation. Carpenters split between framing and finish carpentry by time records. Forms 940 | Information page forms schedule, time records, 940s | `waiver_of_subrogation_charge`, `interchange_of_labor`, `verification_940_943` | Premium rises |
| W13 Lakeshore | A company car for the sales manager, relocation pay for a new machinist | Register | `payroll_component_treatment` | Premium falls slightly |
| W14 Peach Belt | Own staff building the warehouse mezzanine in August 2025 | Job log, register | `general_inclusion_exclusion` | Premium rises |
| W15 Gulf Plains | Group insurance paid by the employer. Increased limits charge. Texas added through Item 3C for a short job | Register, information page | `payroll_component_treatment`, `increased_limits_charge`, `add_class_or_state_at_audit` | Premium changes |
| W18 Northstar | Severance for the March layoffs. Restricted stock vesting in 2025 | Register, layoff notice | `payroll_component_treatment` | Premium changes |
| W20 Hoosier Grill | Automatic gratuities on parties of eight or more. Staff meals | Register, menu notice | `payroll_component_treatment` | Premium rises |
| W21 Cascade Ridge | Increased employers liability limits charge | None, the page already prints the limits | `increased_limits_charge` | Premium rises |

After each case: provenance, quality, independent and cross-case checks, then `python tools/matching_request.py --suite`, `python tools/case_readme.py cases/<folder>` and `python site/build.py`.

## Engine that reads the payload (work packages E1 to E4)

Added on 3 December 2026. The goal is an engine that produces the audit result from its input, and never reads the answer key. The input is the payload, the reference pack and, in the test run, a file of auditor decisions. The answer key stays as it is, computed from the builder's record. Two routes to the same result are the test. The rule functions are shared by both routes. Only how they get their inputs differs.

### Rules for the engine

1. It reads `payload.json`, the reference pack and an optional `--decisions` file. It reads nothing else.
2. It is not allowed to import the builder's `truth` or `case` modules or to open `spec.json`. A test fails if it does.
3. Where the key reads a typed answer, such as the audited class of a worker, the engine derives it from facts in the payload by a rule. Where it cannot decide, it raises a review item. It never guesses.
4. A decision file holds three kinds of decision, as in `apply_hitl.py`: `assign_period`, `resolve_conflict` and `confirm`. A decision adds no fact. A missing record becomes a records request.
5. Review items made from a document are named with the document id, which is the only name the payload holds.

### E1. Payload additions

Each addition is optional in the schema, carries a source and a validity, and is cited to a document box or cell, a system record, or the parts it is derived from. Most of the fields already existed in payload 0.4 from work package 3 and were never filled. Done on 3 December 2026, except where the table says otherwise.

| Fact | Payload field | Cited to | Status |
| --- | --- | --- | --- |
| Carrier name | `policy.carrier` | policy system record | Done |
| Audit completion date | `audit_workflow.completed_on` | audit workflow record | Done |
| Dispute date of a revised audit | `audit_workflow.dispute_date` | audit workflow record | Done |
| Worker location | `workers[].location_id`, for a policy with more than one location | the worker's department cell on the register | Done |
| Activity, role, basic class, separate class, construction class | `workers[].duties[]` | position description paragraph, or job log cell, and the department cell | Done |
| Pay split at a date | pay rows are cut at every date the payload names: an endorsement effective date, the weeks of a job log, the day after an officer's exclusion ends, the first day of each month a monthly report covers | register cells | Done. A quarterly summary register prints no check dates, so it cannot be cut |
| Hours by class | `workers[].class_assignments[].hours`, one entry for each class and quarter | task time report cell | Done |
| A worker's or payee's split by state | `workers[].class_assignments[]` with `state`, `hours` or `miles`, and `share` (to two decimals); `payees_1099[].state_split[]` | mileage, hours or delivery record cell | Done |
| Hours at each kind of work location | `workers[].work_locations[]` | hours by location record cell | Done |
| Pay a register leaves out | `pay_components[].in_payroll_records` | the document that shows it | Done |
| Leased labor rates and invoice detail | `leased_labor[].pay_rate`, `bill_rate`; `invoices[].hours`, `bill_rate`, `wages` | agreement paragraph and statement cells | Done |
| A vehicle under contract | `contract_vehicles[]` (vendor, state, class, price, fuel and maintenance, coverage shown) | contract summary cells | Done |
| Sales ledger lines | `gl.sales_ledger[]` (item, amount, include, month) | sales journal cell | Done for W16. W7 cannot be done: its records give only quarterly totals |
| Work a subcontractor did | `gl.subcontract_cost[].work_performed` | ledger memo cell | Done |
| Waiver type, classes, additional insured count | `policy.endorsements[].waiver_type`, `classes`, `count` | policy system record | Done |
| Receipts by merchandise | `operations.mercantile_receipts[]` | sales report cells | Done |
| Acquisition date of an entity | `records.entities_in_records[].acquired_on` | purchase agreement paragraph | Done |
| Hire and termination dates | none | | Not added. No rule reads them. An officer's term comes from `officers[].valid` |
| Owner type of an officer | none | | Not added. It is derived from `officers[].entity_type` (llc, corporation, partnership, sole proprietorship) |
| Class of work and dated payments of a 1099 payee | none | | Open |
| Tolerance for the outcome | none | | Not a payload field. Every case uses the default of 500.00 in the reference table |

### E2. The engine

Built on 3 December 2026. `python tools/run_engine.py cases/<folder> [--decisions cases/<folder>/hitl.json] [--profile file]` reads `cases/<folder>/expected/payload.json` and the reference pack and writes `cases/<folder>/engine/result.json`. It does not copy the payload. The result header carries the payload fingerprint.

The code is in `tools/engine/`. The front end is new: `evaluation.py` (workers, pay components, officers, tips, overtime, held payroll, the facts the rules read), `classification.py` (duties, hours by class, exception and division support, change of operations), `contractors.py` (subcontractors, 1099 payees, leased labor, vehicles, the split by state, federal share), `gl.py` (the general liability route), `guard.py` and `run.py`. The rules, the finding functions, the premium chain and the outcome stage are the answer key's own and are shared: `tools/builder/evaluate.py` and the rule modules. They read a payload-built stand-in for the case, never `truth`. The rule modules no longer import the document tools, so the engine runs without reportlab.

Rule set profile. A few optional rules are chosen when the engine runs, not by a fact of the case: the principal business test, the refund deadline, and the timing of classification corrections. A profile file (`cases/<folder>/profile.json`) turns them on, and the result header records the profile. The default profile turns them all off.

### E3. Comparison and decisions

`tools/compare_to_key.py` compares the engine result with the key's result on final premium and the steps, outcome, review items, findings (status, direction, exposure and premium change), the ten checks, exposure by state and class, flags and records requests. Money is compared to the cent. Run ids, fingerprints, trace text, reason codes and data quality are left out: a reason code is a label the case author wrote, and the data quality list is the author's record of the defects planted in the documents. A difference listed with a written reason in `tools/engine/accepted/<case>.json` is reported as accepted. The comparison is part of `tools/run_checks.py` and of the tests (`tests/engine/`).

`tools/engine_batch.py --hitl --table` runs every case, writes the engine results, runs each answer sheet through `--decisions` (a first run lists the review items, a second applies each decision to the facts it answers), and prints the table. A guard (`tools/engine/guard.py` and `tests/engine/test_guard.py`) fails the run if an engine module imports `truth` or opens a specification, the truth files, the labels or the answer key, and the engine gives the same result on a copy of a case that holds only its payload.

### E4. Milestone

Met on 3 December 2026. All 23 cases reproduce the key's final premium, outcome, finding ids and amounts, checks and review items from the payload. Nineteen cases have no difference. W4, W7, W13 and W18 have differences that are listed with a reason in `tools/engine/accepted/`. The viewer shows the key and the engine side by side on a new Engine result tab.

Where the engine and the key could not agree, the project owner's decisions were: W13 splits the second quarter of the acquired company by days, W18 raises a review item for the field technicians, and the three optional rules are chosen by a profile. W7 and W4 are explained in the accepted files.

### Stages

1. Confirm what the key reads and what the payload holds, with no code changes. Done on 3 December 2026.
2. Add the E1 fields and make every planted fact visible in the payload. Fix W11, W13, W18 and W20 first. Done on 3 December 2026.
3. A short run of the payload route for exposure on W17, W13, W18, W11 and W20 only. Sort each difference into an engine bug, a payload gap or a key bug. Done on 3 December 2026.
4. The milestone build: E2, E3 and E4. Done on 3 December 2026, awaiting approval.
5. Only after the project owner approves the milestone, the new cases of work package 7. Each also tests the engine path.

One commit for each stage, and a stop for approval after each.

## New cases (work package 7)

Each new case follows the structure of the existing cases: `spec.json`, documents, systems, labels, expected results, guide. New companies and people go into the party master first.

| Case | Insured and situation | Rules tested | Notes |
| --- | --- | --- | --- |
| W25 | A sign maker whose policy starts on 16 March 2025 and whose payroll runs on calendar months. The audit uses 1 March 2025 to 1 March 2026 | `audit_period` | G7 |
| W26 | A sole proprietor with officers excluded and no employees in the year. Zero exposure | `zero_exposure` | G8 |
| W27 | A New York commercial contractor in New York City. Weekly pay above the cap for some carpenters. One project enrolled in an owner's wrap-up. A one-family house job outside the cap. Experience rated, with a CPAP credit | `ny_payroll_limitation`, `construction_wage_credit`, `wrap_up_carve_out` | R1, R2, R5. Also the MDM project entity test: the developer's single-purpose company for the wrap-up project |
| W28 | A Pennsylvania mechanical contractor, policy effective 1 October 2026, cancelled by the insured on 1 November 2026 and audited at cancellation. Certified safety committee. No pro rata cancellation endorsement, so short rate applies | `construction_wage_credit`, `premium_credit_verification`, `cancellation_method` | R1, R14, G27. Uses decision D1 |
| W29 | A New Jersey electrical contractor, 2026 policy, average wages above $38 in one class | `construction_wage_credit` | R1 |
| W30 | A Louisiana contractor whose audit completed on time, but whose notice of additional premium went out 120 days later | `audit_clock` | R3. Outcome: not collectable |
| W31 | A New Hampshire distributor that does not answer the audit request, then sends records within the 10-day waiver window | `noncompliance_by_state`, `audit_clock` | R6, R3 |
| W32 | A GL manufacturer with its own retail store, consigned goods and finance charges, renting an area-rated warehouse | `gl_gross_sales`, `gl_area_admissions_total_cost` | R4, R18, R19 |
| W33 | A Florida taxicab company with employee-operated vehicles, and a drug-free workplace credit whose certificate lapsed mid-year | `non_payroll_basis`, `premium_credit_verification` | R12, R14 |
| W34 | An 18-month policy for a Georgia landscaper | `long_term_policy_units` | R15 |
| W35 | A North Carolina farm with a vegetable operation and a hog operation, payroll divided by acreage where records are missing, migrant seasonal workers, and voluntary compensation for a group the statute excludes | `farm_operations`, `voluntary_compensation` | G19, G26 |
| W36 | A Georgia assigned risk retailer whose sales mix decides its store class, part of whose business no class describes, with the assigned risk adjustment surcharge | `assigned_risk`, `mercantile_classification`, `unclassified_business` | G32, G20, G17 |

Build W27, W28 and W30 first: they carry the largest premium effect and the collectability rules. Added 3 December 2026: each new case is also run through the payload engine, and every fact it plants is visible in the payload with a citation (working rule 11).

The rules from the coverage matrix are planted in existing cases where the trade fits:

| Case | Facts to plant | Rules | Gaps |
| --- | --- | --- | --- |
| Every case | A first unit statistical report in the result. W26 gives a no-exposure report and W19's revision a correction report | `statistical_report` | G34 |
| W1 | Supper money on overtime nights | `payroll_component_treatment` | G23 |
| W2 | Principal business across the restaurant and catering operations | `principal_business` | G15 |
| W3, W16 | Return premium paid within the state's deadline | `return_premium_timing` | G38 |
| W5, W7, W16 | GL payroll, officer flat amounts and subline minimums. W5 also gets an additional insured charge | `gl_payroll_definition`, `gl_coverage_parts` | G35, G36 |
| W6, W15 | Expense constant across states | `expense_constant_policy` | G30 |
| W9 | An employer-operated day care, separately classified | `general_exclusions` | G14 |
| W10 | Piecework, tool allowances, abrasive blasting with its disease rate, and a class wording "includes" test | `payroll_component_treatment`, `disease_loading`, `classification_wording` | G23, G29, G16 |
| W11 | Unit tests only: the USL&H loading if the federal exposure were confirmed. The case stays held | `uslh_loading` | G28 |
| W12, W1 | Construction operations divided by records, and an insured subcontractor classed by its own work | `multiple_basic_classes` | G18 |
| W13 | Commissions for the sales manager | `payroll_component_treatment` | G23 |
| W14 | Retail receipts by merchandise before the change | `mercantile_classification` | G20 |
| W15 | A contract hauler without coverage. A schedule credit set at inception | `vehicles_under_contract`, `schedule_rating_at_audit` | G25, G31 |
| W18 | Holiday and vacation pay. The technicians' reclassification tested against the correction timing rule | `payroll_component_treatment`, `classification_correction_timing` | G23, G21. Uses decision D6 |
| W19 | The dispute filed within the state window | `appeal_and_reaudit_windows` | G22 |
| W20 | Employee discounts and uniform allowances | `payroll_component_treatment` | G23 |
| W27 | A large deductible | `deductible_policy` | G33 |
| W28 | Delaware treated as a Pennsylvania variant in unit tests | `bureau_overrides` | G37 |

Acceptance: each new case passes every check, and its guide states what it tests.

## Changes to the checks (work package 8)

| Check | Change |
| --- | --- |
| `quality_check.py` | Read 940 and 943 forms in the reconciliation test. Check that every `weekly_pay` entry sums to the register by quarter |
| `cross_case_check.py` | Report any reference row without a source or effective date. Report any rule in `evaluate.py` with no case raising it |
| `run_checks.py` | Validate under payload 0.4 and result 0.3 |
| `rule_catalogue_check.py` | Run after every rule change, as defined in work package 2 |
| `provenance_check.py` | Confirm every printed date, as defined in work package 1 |
| New `tools/rule_coverage.py` | List every rule, its reference tables, its cases and whether its values are confirmed |

## Method page changes (work package 9)

In `site/site.js`:

1. Add the new findings and premium steps to the findings and premium sections.
2. Add a collectability panel to each example's result view.
3. Add a short section on state audit timing and noncompliance under "The audit process".
4. Mark values awaiting confirmation (decision D3).

Rebuild with `python site/build.py` and open every section and every example view in a browser before committing.

## Documentation in the repository (work package 10)

Update `README.md`, `CLAUDE.md` (new commands, new tables) and `reference/COVERAGE.md`. Write `CHANGELOG.md` for release 2.

## Documents outside the repository (work package 11)

These are Product Documantation and are updated in a claude.ai session after the code is merged:

| Document | Change |
| --- | --- |
| Data requirements workbook | Fields sheet rows for every new payload and result field. Vocabularies for new enums. Reference Tables sheet for the new tables |
| Schema guide | Payload 0.4 and result 0.3 sections, with one worked example each for the New York cap, a wage credit and collectability |
| Primer | Rules, findings and data quality sections for the new rules. Section 10 for W25 to W34 |
| Work plan | Mark G1 to G13 and R1 to R25 done or deferred |

## Traceability of gaps to work packages

| Gap | Description | Work packages | Cases |
| --- | --- | --- | --- |
| D-model | Dates on documents and facts, timelines, date check | 1 | All cases. T1 W9, T2 W18, T3 W17, T4 W13 |
| Rule records | Rule records, rule sets, version selection, trace, tests and parameter tables | 2, 5 | All rules |
| G1 | Increased employers liability limits | 3, 4, 5, 6 | W15, W21 |
| G2 | Payroll inclusions and exclusions | 3, 4, 5, 6 | W2, W11, W13, W15, W18, W20 |
| G3 | Double time, Pennsylvania and Delaware overtime | 3, 4, 5, 6 | W3, W4, W10 |
| G4 | Service charges and automatic gratuities | 4, 5, 6 | W20 |
| G5 | Governing class, interchange of labor | 3, 4, 5, 6 | W2, W12 |
| G6 | Standard exceptions, general inclusions and exclusions | 5, 6 | W10, W14 |
| G7 | Audit period | 3, 5, 7 | W25 |
| G8 | Zero exposure | 5, 7 | W26 |
| G9 | Waiver of subrogation | 3, 4, 5, 6 | W12 |
| G10 | Adding classes and states at audit | 5, 6 | W6, W15 |
| G11 | Forms 940 and 943 | 3, 5, 6, 8 | W1, W12 |
| G12 | MDM nickname match and project entity | 6, 7 | W5, W27 |
| G13 | Licensed sources | 4 | All, through the `verified` column |
| R1 | Construction wage credits | 3, 4, 5, 7 | W27, W28, W29 |
| R2 | New York payroll limitation | 3, 4, 5, 7 | W27 |
| R3 | Audit deadlines and collectability | 3, 4, 5, 7 | W30, W31 |
| R4 | GL gross sales items | 3, 4, 5, 7 | W32 |
| R5 | Wrap-up carve-out | 3, 5, 7 | W27 |
| R6 | Noncompliance by state | 3, 4, 5, 7 | W31 |
| R7 | Expense allowance | 3, 4, 5 | W27 (per diem for out-of-town crews) |
| R8 | Overtime edge cases | 3, 4, 5, 6 | W3, W4, W10 |
| R9 | Officer edge cases | 3, 4, 5 | W26 (unpaid officer), W29 |
| R10 | Telecommuter 8871 | 4, 5 | W18 (a remote clerk) |
| R11 | Audit type thresholds | 3, 4, 5 | W27, W33 |
| R12 | Bases other than payroll | 3, 4, 5, 7 | W33 |
| R13 | Athletes and volunteers | 3, 4, 5 | Deferred to release 3 |
| R14 | Credits needing proof | 3, 4, 5, 7 | W28, W33 |
| R15 | Long-term policies | 3, 5, 7 | W34 |
| R16 | Idle time and strike pay | 3, 5 | W27 |
| R17 | Retroactive wages and deferred compensation | 3, 5 | W18 |
| R18 | GL area, admissions, total cost | 3, 5, 7 | W32 |
| R19 | GL wholesale value, intercompany | 3, 5, 7 | W32, W16 |
| R20 | PEO policy models | 3, 5 | W23 |
| R21 | Test audits | Deferred to release 3 | |
| R22 | Dispute and reclassification notices | Deferred to release 3 | |
| R23 | State payroll exceptions | 4, 5 | W2, W20 |
| R24 | Record-keeping rules | 8 | All, through the quality check |
| R25 | New York special items | 4, 5 | W27 |
| G14 | General exclusions | 5, 6 | W9 |
| G15 | Principal business | 5, 6 | W2 |
| G16 | Classification wording | 5, 6 | W10 |
| G17 | Businesses no class describes | 5, 7 | W36 |
| G18 | More than one basic class, construction records, insured subcontractors | 5, 6 | W1, W12 |
| G19 | Farm operations, migrant and seasonal workers | 3, 5, 7 | W35 |
| G20 | Mercantile classification | 3, 5, 6, 7 | W14, W36 |
| G21 | Classification correction timing | 3, 4, 5, 6 | W18 |
| G22 | Appeal window and re-audit limit | 4, 5, 6 | W19 |
| G23 | Remaining payroll items | 3, 4, 5, 6 | W1, W10, W13, W18, W20 |
| G24 | Per diem by state | 4, 5 | W27 |
| G25 | Vehicles under contract | 3, 5, 6 | W15 |
| G26 | Voluntary compensation | 3, 5, 7 | W35 |
| G27 | Short-rate cancellation | 3, 4, 5, 7 | W28 |
| G28 | USL&H loading | 4, 5 | W11 unit tests |
| G29 | Disease loadings | 5, 6 | W10 |
| G30 | Expense constant across states | 4, 5, 6 | W6, W15 |
| G31 | Schedule rating at audit | 3, 5, 6 | W15 |
| G32 | Assigned risk rules | 3, 5, 7 | W36 |
| G33 | Deductible policies | 3, 5, 6 | W27 |
| G34 | Unit statistical report | 3, 4, 5, 6 | All cases, W19, W26 |
| G35 | GL payroll, officer amounts, subline minimums | 3, 4, 5, 6 | W5, W7, W16 |
| G36 | GL coverage parts and charges | 3, 4, 5, 6 | W5, W32 |
| G37 | Independent bureau differences | 5 | W28 unit tests. The rest needs licensed manuals |
| G38 | Return premium timing | 4, 5, 6 | W3, W16 |
| G39 to G45 | Governance, security, accuracy, performance, integration, workbench, architecture | Separate document | Not in this release |

## Sources for the values in work package 4

| Value | Source |
| --- | --- |
| Payroll inclusions and exclusions from 1 January 2024 | NCCI Item B-1448, Texas Department of Insurance order |
| Service charges and automatic gratuities | NCCI Item B-1449 |
| New York construction payroll cap | NYCIRB R.C. 2601, R.C. 2633 and R.C. 2659, New York Manual Rule V(G) |
| New York CPAP | NYCIRB 2025 CPAP rule and R.C. 2633 |
| Pennsylvania PCCPAP qualifying rates | PCRB PCCPAP application (January 2026) and 2025 analysis of experience. Circular 1843, Filing 347, as cited by a broker |
| New Jersey CCPAP | NJCRIB CCPAP program information (changes from 1 January 2026). The 2027 figure from WorkCompCentral, 7 April 2026, unconfirmed |
| Louisiana audit notice and look-back | Act 490 of 2025, R.S. 23:1172.3 |
| New York audit deadline | 11 NYCRR 161.10 |
| New Hampshire audit deadline and penalty | RSA 412:35 |
| California officer limits from 1 September 2026 | WCIRB quick reference guide |
| Noncompliance charges | NCCI B-1429, NCCI Unit Reporting State Programs and Exceptions, Cal. Ins. Code 11760.1, Fla. Stat. 440.381 |
| Audit type thresholds | Fla. Admin. Code 69O-189.003, WCIRB USRP Part 3 Section VI Rule 4, NYCIRB R.C. 2482 and 2617 |
| Anniversary rating date removal | NCCI B-1430 |
| Code 8871 | NCCI B-1451, NCRB Circular C-25-9, WCRB Circular 3267 |
| Taxicab and athlete values | Florida and Connecticut NCCI filings |
| Expense allowance and overtime edge cases | NCCI Basic Manual Rule 2, as published by the North Carolina Rate Bureau |
| Per diem amounts | NCCI Item B-1448 Exhibit 6 (ICRB Circular 2023-08, MWCIA Circular 23-1832), NCCI Item B-1433, NCRB Circular C-23-6, New York Manual Rule V, PCRB and DCRB Manual Section 1 Rule V F.1, New Jersey Manual 3:3-47.1, WCIRB USRP Part 3 Section V |
| Classification correction timing | North Carolina Basic Manual Rule 1-F, NCCI Item B-1433, NCCI Item B-1438 Florida exhibit, WCIRB Bulletin 2017-11, NCRB Circular C-21-12 |
| Cancellation methods | North Carolina Basic Manual Rule 3-A-3, NCCI Basic Manual Rule 3-A revision of 1 January 2013, Alaska Order R95-02 |
| USL&H percentages | State loss cost and assigned risk filings: North Carolina, Connecticut, Michigan, Alabama, New Jersey, Colorado |
| Statistical reporting | NCCI Statistical Plan as published by the NCRB, PCRB Statistical Plan Section II, WCIRB and WCRIBMA unit statistical pages |
| GL classification revision | Verisk General Liability Hub and its May 2024 article on the classification revision |
| GL gross sales items | ISO Commercial Lines Manual Rule 24, through secondary training material. Needs licensed confirmation |
