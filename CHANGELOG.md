# Change log

Each entry gives the date, the work package, the cases rebuilt, and each result change with the old and new premium. Release 2 follows `docs/premium-audit-enhancement-spec.md`. Every comparison uses `baseline/release-1/`.

## Release 2

### 2026-11-30, work package 0: baseline and branch

Cases rebuilt: none.

Result changes: none.

- Created branch `release-2` from `master` at commit 9cea6ff.
- Ran `python tools/run_checks.py .`, `python tools/cross_case_check.py cases/c*` and `python tools/matching_request.py --suite`. All three passed. The suite rebuild left every file unchanged.
- Validated all 72 MDM requests, MDM responses and party intelligence results (24 cases, with the W24 application) against `schemas/mdm.request.v0.3`, `schemas/mdm.response.v0.3` and `schemas/party_intelligence.result.v0.1`. No errors.
- Copied the 24 expected result files to `baseline/release-1/`, keeping each case's path: 23 audits, with W19 twice (`expected/result.json` and `expected/first/result.json`). Each copy is byte-identical to its source.

### 2026-11-30, work package 1: dates for documents and facts

Cases rebuilt: all 23 (W1 to W23). W9, W13, W17 and W18 also carry the planted tests T1, T4, T3 and T2.

Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results. Each rebuilt result was compared with `baseline/release-1/`, field by field. Old and new final premium are equal in every case, for example W9 2,120.00 and 2,120.00, W17 9,832.51 and 9,832.51, W18 5,213.10 and 5,213.10. The only differences other than the fields this work package adds are listed below.

| Case | Difference from the baseline | Cause |
| --- | --- | --- |
| W9 | New data quality issue DQ1, set aside record | T1, the stray 2024 payroll register |
| W13 | Document id D027 becomes D028 in data quality issue DQ3 | The Badger letter takes the next document id, so the duplicate copy moves up one |
| W17 | New data quality issue DQ4 and one records request. The completeness check reads indeterminate instead of passed. Document id D016 becomes D017 in DQ3 | T3, the undated crew list. The completeness check is indeterminate whenever a records request exists |
| W2, W3 | Two new data quality issues each, for the first quarter 2025 Form 941 and state wage report, which lie wholly before the policy period of 1 April 2025 | The date check sets aside any record wholly outside the audit period and raises an issue for it |

Contract and reference changes:

- Payload schema 0.4 and result schema 0.3 written by `tools/schema_gen.py`. Every new field is optional. Format version is 0.4 and 0.3 in the rebuilt files, and every 0.3 and 0.2 file validated under the new schemas before it was rebuilt. The generator wrote to a fixed folder that does not exist here, and now writes to `schemas/`.
- Each value carries `valid`: kind, dates and basis, with the printed source where the basis is printed. A system value takes the date fields of its system record (basis `system_record`, a value added to the specification's list). A derived value takes the span of the values it is derived from, or null. A value with no content carries null.
- Each received record carries `document_date`, `as_of_date`, `date_basis`, and its period. The dates are found in `tools/builder/dates.py` from the dates printed and labelled on each document.
- `timelines[]` for the holder of each office, each company's name and each company's address, with the D5 intervals and the conflicts. Officers carry the term of office taken from their timeline.
- `date_check` in the result, with used, out of period, split, unknown period and conflict lists, built from the payload alone. It sorts each record and fact against the audit period.
- New table `reference/data/date_rules.csv`: the 12 month limit of decision D5 and the 31 day window for statements about the same date.
- `tools/provenance_check.py` confirms every printed validity is printed where it says and matches, and that every value has a `valid` key. 1,866 printed dates confirmed across the suite.
- The quality check and the case guides count a confirmed printed date as verified.

Planted tests:

| Test | Case | Result |
| --- | --- | --- |
| T1 | W9 | A 2024 payroll register sent by mistake. All 76 facts set aside as out of period, with issue DQ1. Premium unchanged |
| T2 | W18 | Ingrid Solberg is chief executive from 22 January to 30 June 2025. A newly mastered successor, Erik Fjelstad (PER-0081), takes office on 1 July at the same salary, shown by a board resolution and an amended annual renewal. Two officer terms. Premium unchanged, because the successor's salary matches and weeks served do not bind the Minnesota limits |
| T3 | W17 | An undated phone photo of a handwritten crew list. Four figures with no known period, not used for premium, with a records request for dated crew records |
| T4 | W13 | The state record of 14 March 2025 names Robert Lindqvist as Badger's manager. A Badger letter of 27 March names Dale Hartmann (PER-0080). One timeline conflict. The earlier interval holds and finding F11-E2-GAP, already held, stays held |

W5 and W6: their planted out-of-period issues are reproduced by `date_check` from the payload alone. W5's job cost export is split with 32 facts inside and 1 outside, and W6's dispatch summary is split, each linked to the existing issue DQ5.

Other changes:

- Two new people in `reference/parties.json`: PER-0080 (not sent to matching) and PER-0081 (sent to matching, with an `officer_of` link). The matching suite was rebuilt and validated.
- The case builder gains `pay_schedule.stray_first` and `added_people`, so a planted record or person is paid on a random stream of its own and no existing figure moves. `payroll.build` reads `final_pay_days`, 13 by default.
- `registration_doc` may be a list. A declared timeline statement may take its date from a printed line.
- `tools/run_checks.py`, `tools/quality_check.py` and the builder now validate under payload 0.4 and result 0.3.
- Documents are rebuilt with the fonts installed on the build machine, so line wrapping and some label boxes differ slightly from the committed files. Text, values and results are unchanged.

Not yet done, and left for later work packages: `date_check` runs on the finished payload. The answer key still computes premium from the case truth, so `date_check` reports and raises issues but does not yet stop a fact from entering a rule. Timelines are not populated for ownership or class. The date rules and the check are not yet written as catalogue records, which is work package 2.

Decisions recorded after this work package:

- The date check stays report-only until work package 2, where it gates the answer key. Facts with no known period, and anything inconclusive, are also flagged for review by a person.
- The new data quality issues in W2 and W3 stay, because the records they cover are wholly outside the policy period.
- Every reference table follows the specification's column convention, including the existing tables, which are converted in work package 2. The value `design_decision` is allowed in `verified` for a value the project sets itself.

### 2026-12-01, work package 2: rule records, rule sets and parameter tables

Cases rebuilt: all 23 (W1 to W23).

Result changes: none in final premium, outcome code, finding ids, finding amounts or premium steps for any of the 24 expected results. Each rebuilt result was compared with `baseline/release-1/` field by field. Old and new final premium are equal in every case. The differences beyond the work package 1 differences are these.

| Case | Difference | Cause |
| --- | --- | --- |
| Every case | The result carries `trace[]` and `ruleset` (RS-R2-0001) | New in result 0.3. The engine writes both |
| W13 | A new first review item, RV-CONFLICT-E2-title-1, asking an auditor which of two statements about Badger's manager is right. The existing review item RV-E2-GAP follows it | The date check sends statements in conflict to an auditor |
| W17 | A new first review item, RV-DATE-crewlist, asking an auditor which period the undated crew list covers. The existing review item RV-F2 follows it | The date check sends facts with no known period to an auditor |

Reference tables (stage 1, committed as 0fd110f):

- All 22 tables follow the parameter table standard: `state`, `effective_from`, `effective_to`, `source` and `verified` on every row, a schema per table in `reference/data/schemas/`, and a gap check in the loader beside the overlap check. `verified` is `public_fact`, `needs_licensed_confirmation` or `design_decision`. Every figure that was set near published levels is now `needs_licensed_confirmation`, and the invented carrier filings and the project's own settings are `design_decision`.
- Percentages are stored as percentages: the premium discount, the Rule 2-H minimum share, the loss elimination ratio, the rate deviation and the USL&H coverage percentage. The code that reads them divides by 100.
- New table `rule_parameters` holds the numbers the answer key had in code: the one dollar finding floor, the $7.25 federal minimum wage, the divisor for the overtime premium, 52.142857 weeks a year, the $1,000 and 2 percent monthly report test, the $500 default tolerance and the three places of the general liability rate. `date_rules` is now generated with the pack.
- The coverage report counts rows by table and by how they are verified.

Rule records and the engine:

- 47 records in `reference/rules/`, validated by `schemas/rule_record.v0.1.schema.json`: the date check, the 10 checks, 18 finding rules covering F1 to F12, 13 premium step rules, and 5 outcome rules. Each holds its explanation, owner, dates, inputs, parameters, outputs, rounding, authority and unit tests. Every record is `draft`.
- Authority cites the premium audit primer by section. The cited sections are saved in `reference/primer/premium-audit-primer-extract.md`, and each citation carries the SHA-256 of its section, which `tools/rule_catalogue_check.py` recomputes. Licensed sources are cited with a null text hash until the text is retrieved.
- `tools/builder/rules.py` holds `@rule`, the catalogue with start-up validation, version selection, run order, a parameter reader that records every row a rule reads, and the trace. `tools/builder/expr.py` holds the expression language, documented in `reference/rules/EXPRESSIONS.md`. The outcome is chosen by a decision table, `reference/rules/tables/OUTCOME.csv`.
- `tools/builder/evaluate.py` is now one bound function per rule. The answer key refuses to run if a record has no function or a function has no record. Findings are raised in the same order as before, so no list in any result moved.
- Every result carries a trace of every rule that ran. The engine writes it: the rows the rule read, the date that selected its version, what it wrote, its explanation filled from that output, and its inputs read from the payload, with the number of values, the dates they cover and the records they come from.
- `reference/rules/RULESETS.md` publishes rule set RS-R2-0001 with its content hash. It is a draft, because no approver has signed off. `reference/rules/CUSTOM.md` lists the 16 rules that use the operator `custom`, with the reason for each.
- New tools: `tools/rule_catalogue_check.py` (the eleven checks of the specification, plus a check of each primer hash) and `tools/rule_impact.py` (the results a rule touched, and with `--rebuild` the ones a change would change).
- 207 tests under `tests/`. Every rule has `tests/rules/test_<rule_id>.py` with a normal case, the version boundary, and its own boundaries, such as the floor at and just below its limit, each premium discount band edge and the tolerance in both directions. Expected values come from the reference tables.

Date check and human in the loop:

- The payload is now built before the rules run, so the date check is a rule that runs first. It gates the answer key: the build stops if the audit period the check used is not the window the rules read. A fact with no known period, and two statements in conflict, become review items for an auditor, and a finding that rests on conflicting statements is held. Any such item sends the outcome to auditor review.
- `tools/apply_hitl.py` applies an auditor's decisions from `cases/<folder>/hitl.json` (schema `schemas/hitl.decisions.v0.1.schema.json`) to the case configuration. A rebuild with `--build` then drops the answered item, applies the decision, and records it in the result under `overrides[]` with who decided, when and why. Decisions are `assign_period`, `resolve_conflict` and `confirm`. A new validity basis, `auditor_decision`, marks a period an auditor assigned. `tests/hitl/` proves each decision on W17 and W13.

Changes to the specification's record format, for the record: each input may carry a `name`, the key its function reads it by, and each record may carry a `sequence`, which orders rules of one kind that no data dependency orders, so that results keep their finding order. Three rules were added that the specification does not list: `PS-GL-HOLD`, `OUT-DATE-HOLDS` and `F-DECLARED`. Python needs `pyyaml` and `pytest`, and `pypdf` must be below version 7.

Not done in this work package:

- The exposure arithmetic (overtime, tips, officer limits, the split by state) is still computed from the case truth in `Evaluation.exposure()`, and the finding rules report it. The records name the tables it reads, and the numbers it used to hold now come from `rule_parameters`.
- The money rounding step of 0.01 is declared in each record but applied by one helper in code.
- The method page and the examples viewer were rebuilt but not opened in a browser, because no browser tooling is installed here. `site/site.js` was not changed.
- `CLAUDE.md` and `README.md` do not yet list the new commands. That is work package 10.

### 2026-12-01, work package 3: contract changes for payload 0.4 and result 0.3

Cases rebuilt: none. No rule fills the new fields yet, so no result changes. The rule set is unchanged (RS-R2-0001).

Result changes: none.

- Every field in the specification's two tables is in `tools/schema_gen.py`, optional, and in `schemas/premium_audit.payload.v0.4.schema.json` and `schemas/premium_audit.result.v0.3.schema.json`. The date fields, `timelines`, `date_check`, `trace`, `ruleset` and `overrides` were added in work packages 1 and 2.
- Payload additions: employers liability limits, audit period, premium credits, long-term policy, voluntary compensation, deductible, schedule rating and assigned risk on the policy. Cancellation reason and pro rata endorsement. The three new endorsement change types. Twenty new pay components and the sub-type of a perquisite or per diem. Double time and the overtime record basis. Hours by class, weekly pay, officer weeks served, unpaid officers and other corporations. Wrap-up and project type on job sites. Exposure units, contract vehicles, mercantile receipts and farm acreage. The notice of additional premium. The PEO policy model. Forms 940 and 943 as source types. The gross sales ledger, area, admissions and exposure by subline for general liability.
- Result additions: `collectability`, `noncompliance`, `audit_type_check`, `statistical_report`, `classification_corrections`, and seven new premium step names.
- Every one of the 48 current payloads and results validates under the new schemas. So do the 48 files as they stood at release 1, under payload 0.3 and result 0.2, which confirms that older files stay valid until they are rebuilt.
- `tests/contract/` puts every new field into a real payload or result and checks that a good value passes and a bad one is refused (32 tests).

Where the specification overlaps an existing field or leaves a type open, this is what was done:

| Item | Handled as |
| --- | --- |
| `policy.cancellation` `cancelled_by` and `effective_date` | Not added again. The existing `initiated_by` and `date` hold the same facts. Only `reason` and `pro_rata_endorsement` are new |
| `evidence` on credits, deductible, schedule rating, wrap-up, units, vehicles and the sales ledger | A list of sources, each in the shape of any other source |
| `gl.sales_ledger[].item` | A text value. The closed list of ISO Rule 24 items comes with the `gl_sales_items` table in work package 4 |
| `statistical_report.report_level` and `correction_type`, and the `window` of a classification correction | Text, because the specification names no values. Work package 5 fixes them when the rules use them |
| `officers[].other_corporations` | A list of entity ids |

### 2026-12-01, work package 4: reference tables

Cases rebuilt: all 23, to stamp the new rule set. No result changes: final premium, outcome, findings and premium steps are identical to `baseline/release-1`, and every payload and result matches the previous commit apart from the rule set id and the table rows the trace names. The new rule set is RS-R2-0002, a draft.

The pack now holds 40 tables and 3,335 rows, and validates with no problems. Every new row has a source and an effective date. Every new row is `needs_licensed_confirmation`, except the project's own settings, because a value is `public_fact` only after its cited source has been opened, and none of these sources was.

New tables, with what each holds:

| Table | Rows | Holds |
| --- | --- | --- |
| overtime_rules | 6 | One third at time and a half, one half at double time, a rate increase required, no exclusion for F classes, no exclusion in Pennsylvania and Delaware |
| expense_allowance | 14 | The per diem method by state: $75 a day under NCCI and in North Carolina, Indiana, New York, Minnesota and Wisconsin, substantiated expense only in Pennsylvania, Delaware and New Jersey, reasonable subsistence in California, and open in Texas, Mississippi, Massachusetts and Michigan |
| ny_payroll_limitation | 3 | The New York weekly cap from 1 July 2024, 2025 and 2026 |
| construction_wage_credit | 5 | New Jersey CCPAP qualifying wages of $34.00, $38.00 and, unconfirmed, $40.00 for 2027 (decision D7), and Pennsylvania PCCPAP rates of $40.15 and $38.40 |
| premium_credits | 3 | Pennsylvania safety committee, Florida drug-free workplace, Florida safety program |
| audit_clock | 5 | New York, New Hampshire, Georgia assigned risk, Louisiana notice and look-back, California refund |
| audit_type_rules | 3 | Florida, California and New York physical audit thresholds |
| telecommuter_rules | 3 | The 8871 tests, and Wisconsin from 1 July 2026 |
| gl_sales_items | 6 | The gross sales deductions and the total charged |
| classification_rules, classification_correction | 2, 9 | The governing class for miscellaneous employees, the North Carolina request window, and the correction timing windows with the misrepresentation and risk exceptions, Florida and California |
| cancellation_rules | 8 | Pro rata and short rate by reason, Alaska's fee, California's table, North Carolina's expense constant minimum |
| uslh_percentages | 6 | North Carolina, Connecticut, Michigan, Alabama, New Jersey and Colorado |
| expense_constant_rules, statistical_reporting | 6, 5 | The multistate and short-term rules, and the statistical report timing |
| el_increased_limits, waiver_of_subrogation, gl_class_versions | 0 | Structure only. See below |

Extended tables: `payroll_rules` gains the treatment of 22 pay components and automatic gratuities (B-1448 and B-1449 from 1 January 2024). `state_misc_values` gains the 7370 payroll per vehicle, the Connecticut athlete weekly maximum and the volunteer ambulance minimum. `noncompliance` is replaced by the specification's method and factor, with the NCCI two times as a countrywide row and exceptions by state. California's officer limits from 1 September 2026 were already in the pack.

The rule `PS-NONCOMPLIANCE` now reads the state's own row, else the countrywide row, and refuses a method it does not price yet. `COVERAGE.md` lists every new table and its states.

Values the specification asks for but does not state, so the tables are empty or incomplete and nothing was invented: increased limits factors for employers liability, waiver of subrogation charges, the New York CPAP and Delaware DCCPAP tables and the NCCI CCPAP states, the credit bands for the New Jersey and Pennsylvania programs, the domestic per capita amounts, the research item A10 state payroll exceptions, the research item D1 list of Rule 24 items (the six gross sales items come from the pack's own gl_basis_definitions), the states where interchange of labor applies, the short-rate tables themselves, the date North Carolina's B-1451 telecommuter rule starts for Texas, and the ISO classification revision adoption dates. The specification names North Carolina's noncompliance charge as a multiple of premium and of payroll, and the table holds payroll, to confirm.

### 2026-12-01, explanation of the rule design, self-documenting records and tables, and the human review demo

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. The expected payloads and results are the same as at the work package 4 commit, apart from the `trace` and `ruleset` entries. The review items of W13 and W17 are unchanged, because the committed results show each audit before an auditor's decisions.

Why: the design of the rule records, tables and checks was hard to follow. This entry adds the explanation and makes the files explain themselves. It adds no rule and changes no rate.

- Added `reference/primer/how-the-audit-bench-works.md`. It follows case W1 from a printed cell to a finding, with diagrams and snippets, says what lives in a record, in code and in a table, explains how the parts check each other, and lists the gaps.
- Every rule record now begins with a header and has a comment above each field. A new field, `function`, names the function that runs the rule, as `tools/builder/evaluate.py::<name>`. `tools/rule_catalogue_check.py` fails if a record has no function, names a different function from the one bound to it, or is not in the canonical form that `tools/rule_record_docs.py` writes. The same file writes `reference/rules/README.md`, and the rule record schema is built from the same field guide (`tools/rule_schema_gen.py`).
- Every reference table has a companion file, `reference/data/<table>.md`, and `reference/data/README.md` indexes them. `tools/table_docs.py` writes them from the table schemas, the rows and the rule records, and `--check` reports any that is missing or out of date. The checker runs it. The table schemas gained a `known_gaps` text and the code lists gained descriptions.
- Answer sheets for the seven cases that have review items: W2, W6, W10, W11, W13, W17 and W23 (`cases/<case>/hitl.json`). `tools/hitl_demo.py` applies a sheet to a scratch copy of a case, rebuilds it and prints the result before and after. `tests/hitl/test_answer_sheets.py` checks that each sheet answers exactly the open items and that applying it leaves premium and outcome as they were.
- A review item that an answer sheet has answered no longer appears in the rebuilt result's open list. It is recorded in `overrides[]`.
- Case guides gained a "Human review" section.
- Published rule set `RS-R2-0003` in `reference/rules/RULESETS.md`. The content hash changed because the record files changed. No rate or result changed.
- Tests: 255 pass.

Decisions waiting for the project owner: whether to fill the empty tables from licensed sources or to use labelled `design_decision` test values for W12, W15, W21, W27, W28 and W29; the North Carolina noncompliance base; the Texas B-1451 date.

### 2026-12-02, reference tables: researched values, test values and companion files for every data file

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. No rule reads the new rows yet. The results now name rule set `RS-R2-0004`.

Decisions from the project owner: source the real values where possible and otherwise use test values; research and confirm the North Carolina noncompliance base; the Texas date for NCCI Item B-1451 is 1 July 2026.

Values sourced from documents that were opened and read:

| Table | What was loaded | Source | Verified |
| --- | --- | --- | --- |
| noncompliance | North Carolina changed from a multiple of payroll to a multiple of estimated annual premium, up to three times, from 1 January 2017 | North Carolina Rate Bureau Circular C-16-29, Exhibit 1, NC Basic Manual Rule 3.A.12.b | public_fact |
| telecommuter_rules | Texas applies code 8871 from 1 July 2026, when the employee telecommutes at least 50 percent of the time | Texas Commissioner of Insurance Order No. 2026-9844, 18 March 2026, finding of fact 2 and the order | public_fact |
| waiver_of_subrogation | North Carolina blanket 2 percent of total manual premium, minimum 100 dollars a policy. Specific 5 percent, minimum 100 dollars a waiver. From 1 September 2006 | North Carolina Rate Bureau Circular C-06-13 | public_fact |
| el_increased_limits | The national Table 1 of NCCI Item B-1425 for three limit combinations (100,000/500,000/100,000 at 0, 500,000/500,000/500,000 at 0.8 percent with a 75 dollar minimum, 1,000,000/1,000,000/1,000,000 at 1.1 percent with a 120 dollar minimum) in 28 states | North Carolina Rate Bureau Circular C-12-4, Item B-1425 Exhibit 3. The table was filed in 2011 for 1 January 2013 | needs_licensed_confirmation |
| construction_wage_credit | The 27 Pennsylvania credit bands for policies from 1 October 2026, from 0 percent below 38.40 dollars to 30 percent from 58.75 dollars | PCRB Filing No. 347, Exhibit A, as filed on 13 February 2026. Approval was not read | needs_licensed_confirmation |

Differences between what the project owner supplied and the source: the Texas order says at least 50 percent of the time, and the all-states telecommuter row says more than half. The Texas rows follow the order. The Pennsylvania qualifying wage fell from 40.15 to 38.40 dollars, and the PCRB filing explains the fall as a reset of the starting wage.

Test values, marked `design_decision`, because the real value was not found in a source that could be read. Each says so in its source column and none is a real rate:

- waiver_of_subrogation: Florida blanket and specific charges for W12, copied from the North Carolina charge.
- el_increased_limits: Louisiana and Oregon (W15 and W21), copied from the national Table 1, because NCCI sets a state exception for both.
- construction_wage_credit: New Jersey 2026 bands (W29), 1 percent a dollar from 38 dollars to 10 percent, and New York bands (W27), five bands from 45 dollars to 10 percent.

Still not loaded: South Carolina noncompliance (loaded as a multiple of payroll from the specification, and unconfirmed), gl_class_versions (no planned case needs it), the Pennsylvania 2025 bands, the Delaware and NCCI program tables, and the domestic per capita amounts.

Companion files:

- Each decision table now has a companion (`reference/rules/tables/OUTCOME.md` and an index). New indexes for `reference/data/schemas/`, `reference/metadata/` and `reference/primer/`. `reference/README.md` lists every companion.
- The table schemas gained a `minimum_premium` column for `el_increased_limits`.
- `tools/table_docs.py` writes all of these, and the pack build now runs it, because the build removes the folders the companion files sit in. `tools/rule_catalogue_check.py` reports a missing or out of date companion.
- Published rule set `RS-R2-0004`.

### 2026-12-02, work package 5, batch A: rules for what counts as payroll

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. No case gives these rules their facts yet, so each rule skips and writes nothing. The results now name rule set `RS-R2-0005`. The slow document and quality checks were not rerun for this batch, because no document or label changed. They run again at the end of work package 5.

Seven rules, each with a record in `reference/rules/`, a function in `tools/builder/rules_payroll.py`, and eight unit tests in `tests/rules/`. All 313 tests pass.

| Rule | What it does |
| --- | --- |
| PAYROLL-COMPONENT-TREATMENT | Includes or excludes each pay component by state from the table of payroll rules. Severance is payroll only for pay for time worked or accrued vacation. A perquisite needs its detail. A component the table does not settle goes to an auditor |
| OVERTIME-EXCLUSION | Removes all extra pay shown separately, one third of a combined total at time and a half, one half of double time pay. Nothing where the state does not allow it, with no rate increase, or in a class with the F designation |
| EXPENSE-ALLOWANCE | Excludes documented expenses. For overnight travel without receipts applies the state method: a daily cap, substantiated only, or a review |
| OFFICER-EDGE-CASES | Limits officers to the weeks served, charges an unpaid officer at the minimum, adds up pay from several corporations, and counts a partner or sole proprietor at the flat amount |
| NON-PAYROLL-BASIS | Sets payroll for a count of vehicles, volunteers or athlete weeks from the state values. Seats and per capita go to review |
| NY-PAYROLL-LIMITATION | Caps weekly pay in eligible New York construction classes, and skips one and two family residential work |
| TELECOMMUTER-8871 | Moves a clerical telecommuter from 8810 to 8871 where the state has adopted it, at least 50 percent of the time in Texas and more than half elsewhere |

Engine and data changes:

- The answer key now runs the `exposure_adjustment` stage before the findings. Rules of that stage write `ctx.acc['adjustments']` (a change of payroll by state and class) and, where they cannot conclude, review items. No rule of this stage existed before.
- New rule modules register with `@rule` and are imported at the end of `evaluate.py`.
- `payroll_rules` gains severance, bonus and profit sharing, and the state exceptions of research item A10 from the report of 29 November 2026 (a secondary source, so `needs_licensed_confirmation`). A value of `conditional` goes to an auditor.
- `telecommuter_rules` gains rows that say Texas and Wisconsin do not use code 8871 before 1 July 2026.

Gaps and dataset needs found while building:

- Payload 0.4 has no field for the severance detail, the telecommute share, whether the basic class includes clerical, the overnight days of a per diem, the payments of an officer by corporation, or an athlete's weekly pay. The rules take these as inputs. Work package 6 must add the fields before a case can use them. The input path of TELECOMMUTER-8871 points at the nearest existing field, the class assignment share, and its explanation says so.
- No class in `class_codes` has the F designation, so OVERTIME-EXCLUSION never finds one.
- `class_codes` holds only class 8810 for New York, so every New York construction class goes to review.
- No amount is loaded for passenger seats or per capita bases.
- The meals and lodging minimums of Montana, Nevada, New Jersey and Wisconsin, and the holiday and vacation exceptions of Kansas and South Dakota, are not in the report.

### 2026-12-02, work package 5, batch B: rules for which class applies

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. No case gives these rules their facts yet, so each rule skips. The results now name rule set `RS-R2-0006`. The slow document and quality checks were not rerun, because no document or label changed.

Fourteen rules, each with a record, a function in `tools/builder/rules_class.py` and unit tests. All 423 tests pass.

| Rule | My reading of it |
| --- | --- |
| GOVERNING-CLASS-ASSIGNMENT | Miscellaneous employees take the class with the largest payroll at their location that is not a standard exception. A tie goes to review |
| INTERCHANGE-OF-LABOR | Split pay by hours only where the state allows it for the business and time records exist. Otherwise all pay goes to the highest rated class worked |
| STANDARD-EXCEPTION-8748-DRAFTING | Automobile salespersons in 8748 and draftsmen in 8810, when the records support it |
| GENERAL-INCLUSION-EXCLUSION | Cafeteria, containers, clinic, maintenance and printing stay in the basic class. New construction by own staff is classed separately |
| GENERAL-EXCLUSIONS | Aviation, alterations, stevedoring, sawmills and day care are classed separately unless the basic class wording includes them |
| PRINCIPAL-BUSINESS | The basic class with the largest payroll, ignoring standard exceptions |
| CLASSIFICATION-WORDING | Reads all employees, includes or &, No or Not, NOC, to be separately rated, stories in height and local manager |
| UNCLASSIFIED-BUSINESS | The candidate class with the highest score, with its wording recorded |
| MULTIPLE-BASIC-CLASSES | A second basic class needs all three conditions. Otherwise the principal class. Construction without records takes the highest rated class at the job |
| FARM-OPERATIONS | Divide by records, else by acreage. Migrant and seasonal workers go to review |
| MERCANTILE-CLASSIFICATION | The merchandise with more than 50 percent of receipts, and wholesale or retail by the larger share |
| CLASSIFICATION-CORRECTION-TIMING | A lowering correction from inception. A raising one from inception in 120 days, or for misrepresentation or construction, oil and gas, leasing and labor contracting risks. From discovery to the last 90 days, then renewal only. Florida from the endorsement date, California three months |
| APPEAL-AND-REAUDIT-WINDOWS | A request is accepted until the state months after the term. An audit is completed or revised within the look-back, three years by default |
| DISEASE-LOADING | Adds the loadings of a class for each 100 of payroll |

Engine and data changes:

- The answer key now runs the `classification` stage before `exposure_adjustment`. Rules of that stage write payroll moves between classes, and also `corrections`, `windows`, `wording` and `loadings` lists that work package 6 will turn into result fields.
- New table `disease_loadings` with two test rows (`design_decision`). `classification_rules` gains the re-audit look-back (three years), the request window for all states (12 months), the number of conditions for a second basic class (three), and a test value for the scope of interchange of labor (`construction_erection_stevedoring`).

Gaps and dataset needs found while building:

- The three conditions of Rule 1-D-3 are my reading (separate and distinct, not incidental, separate payroll records). They need the licensed text.
- The states where interchange of labor applies to all business are not loaded.
- The exceptions to the three-year re-audit limit are not loaded. The caller states whether one applies.
- The disease loadings by state and class were not found, and `disease_loadings` holds two test rows.
- The class table holds six or fewer classes in most states. There is no class 8748, and no class table for the farm and mercantile classes. The mercantile rule finds the class by the merchandise and channel in the wording, so it needs those classes loaded.
- The carrier filing for migrant and seasonal farm workers is not loaded.
- No payload field holds the facts these rules read, such as the activity of an employee or the three conditions. Work package 6 must add them.

### 2026-12-02, work package 5, batch C: rules for charges, credits and bureau rules

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. No case gives these rules their facts yet, so each rule skips. The results now name rule set `RS-R2-0007`. The slow document and quality checks were not rerun, because no document or label changed.

Eleven rules, each with a record, a function in `tools/builder/rules_charges.py` and unit tests. All 505 tests pass.

| Rule | My reading of it |
| --- | --- |
| CONSTRUCTION-WAGE-CREDIT | Average hourly wage is payroll (less overtime premium where the program excludes it) over hours. Below the qualifying wage no credit. Otherwise the credit of the band applies to the class manual premium |
| PREMIUM-CREDIT-VERIFICATION | A credit stands only when its certificate covers the whole audited period. Otherwise it is reversed. A credit above the table cap is reversed above the cap |
| INCREASED-LIMITS-CHARGE | The table percentage of total manual premium, and not less than the table minimum. Standard limits carry none |
| WAIVER-OF-SUBROGATION-CHARGE | The filed percent of the premium for each waiver, and not less than the filed minimum, from the case carrier row |
| USLH-LOADING | Raises a non-F class premium by the state percentage or factor on the federal share of payroll only |
| EXPENSE-CONSTANT-POLICY | One constant for a policy: the highest of the states at inception, a tie to the state with the larger standard premium, the full constant on a short term except for a binder replacement or aligned dates |
| SCHEDULE-RATING-AT-AUDIT | The schedule set at inception applies to audited premium unless the filing allows a change at audit |
| DEDUCTIBLE-POLICY | The loss elimination ratio of the deductible and hazard group as a credit. The table is not interpolated |
| VOLUNTARY-COMPENSATION | A designated group at the loss cost of the state the endorsement names, for each 100 of payroll |
| ASSIGNED-RISK | The assigned risk audit deadline from the state table, the adjustment program surcharge factor, and loss-sensitive rating to review |
| BUREAU-OVERRIDES | A national rating council state uses its own rules. Delaware follows Pennsylvania. Any other independent bureau goes to review |

Engine and data changes:

- Rules of this batch write `ctx.acc['charges']`: premium steps in the form of the result, a credit negative and a charge positive. Work package 6 places each step in the premium chain.
- `classification_rules` gains `bureau_variant_of` for Delaware (Pennsylvania), from the specification.

Gaps and dataset needs found while building:

- The result 0.3 step list has no value for the deductible credit or for voluntary compensation. The rules label them `deductible_credit` and `manual_premium`. Work package 6 must add `deductible_credit` and `voluntary_compensation` to the step list.
- The independent bureaus other than Delaware have no differences loaded. California, Michigan, Minnesota, New Jersey, New York, Pennsylvania, Wisconsin, Massachusetts, Indiana, North Carolina and the state funds all go to review when named.
- Loss-sensitive rating is not loaded.
- The adjustment program surcharge factor of an assigned risk policy is taken from the policy. It is not in a table.
- The credit tables for New Jersey and New York are test values, and the Pennsylvania table is as filed. The increased limits for Louisiana and Oregon, and the Florida waiver charge, are test values.
- Eligibility of a class for a construction wage credit is not in a table. The caller passes only eligible classes.
- No payload field holds the facts these rules read, such as the hours and payroll by construction class, the certificate dates of a credit, or the term days of a short policy. Work package 6 must add them.

### 2026-12-02, work package 5, batch D: rules for the audit process

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. No case gives these rules their facts yet, so each rule skips. The results now name rule set `RS-R2-0008`. The slow document and quality checks were not rerun, because no document or label changed.

Fourteen rules, each with a record, a function in `tools/builder/rules_process.py` and unit tests. All 614 tests pass.

| Rule | My reading of it |
| --- | --- |
| AUDIT-PERIOD | The audit period when it starts and ends within 30 days of the policy period. Otherwise the policy period and a data quality issue under primer Section 11 rule 2 |
| ZERO-EXPOSURE | When every class has no exposure, the outcome is complete_zero_exposure and the minimum premium applies |
| ADD-CLASS-OR-STATE-AT-AUDIT | A new class needs operations that support it. A new state must be in Item 3C. Otherwise the finding is held |
| VERIFICATION-940-943 | Audited payroll against Form 940, and farm payroll against Form 943. A difference above the larger of the floor and the percentage goes to review |
| LONG-TERM-POLICY-UNITS | A policy longer than 381 days is split into 12-month units. A three-year fixed-rate policy keeps inception rates. NCCI policies from 1 May 2017 have no anniversary rating date |
| NONCOMPLIANCE-BY-STATE | The state method of the table: a multiple of premium, of payroll, or the cost of the audit, only with the endorsement at inception and the required attempts |
| AUDIT-CLOCK | Audit and notice deadlines from the state table. A late audit or notice makes the additional premium refund only. An audit after the look-back limit is not collectable. The notice deadline counts from the day the audit is completed |
| AUDIT-TYPE-CHECK | Physical at or above the premium threshold or for the class the state names, waivable at or below the waiver threshold, otherwise mail or physical |
| RETURN-PREMIUM-TIMING | The state business days after the audit is completed. Holidays are not excluded |
| CANCELLATION-METHOD | Pro rata or short rate by the reason and the endorsements, with the state table, expense constant minimum and fee limit |
| STATISTICAL-REPORT | The first unit report: exposure records, valuation and due dates counted in months from the month the policy takes effect, and a no-exposure report |
| WRAP-UP-CARVE-OUT | Payroll and subcontract cost of an enrolled project removed only with a certificate for the period and project payroll records |
| VEHICLES-UNDER-CONTRACT | Contract price plus fuel and maintenance, divided by three, as drivers payroll when no coverage is shown and payroll cannot be obtained |
| PEO-POLICY-MODEL | Client level for multiple coordinated and multiple PEO policies. A master policy is at the PEO level and goes to review |

Engine and data changes:

- The answer key now runs the `collectability` stage after the outcome.
- New date rules: `audit_period_tolerance_days` (30), `long_term_policy_threshold_days` (381) and `no_anniversary_rating_date_from` (2017-05-01). The value column of `date_rules` changed from integer to string so it can hold a date. The readers already cast to integer.
- New rule parameters: `federal_form_difference_floor` (1,000 dollars) and `federal_form_difference_percent` (2), set by the project, and `vehicle_contract_payroll_divisor` (3), from the specification.

Gaps and dataset needs found while building:

- The outcome code `complete_zero_exposure` is not in the result 0.3 list. Work package 6 must add it.
- The statistical report object in the result takes `report_level` as free text, and the rule writes first, fixed_rate_first or no_exposure.
- The short-rate tables are named and not loaded, so a short-rate cancellation goes to review.
- No holiday table is loaded, so the refund deadline counts only weekends as non-business days.
- The Pennsylvania no-exposure class code is read from the text of a note in the table. A column for it would be cleaner.
- The specification does not say whether fuel and maintenance are inside the contract price of a vehicle, or how master policy payroll is allocated to clients. The rules take the reading above and send the second to review.
- The notice deadline of Louisiana counting from the completed audit is my reading of Act 490 of 2025.
- No payload field holds many of the facts these rules read. Work package 6 must add them.

### 2026-12-02, work package 5, batch E: general liability rules

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. No case gives these rules their facts yet, so each rule skips. The results now name rule set `RS-R2-0009`.

Four rules, each with a record, a function in `tools/builder/rules_gl.py` and unit tests. All 654 tests pass. This completes the 50 rules of work package 5: 7 in batch A, 14 in batch B, 11 in batch C, 14 in batch D and 4 in batch E.

| Rule | My reading of it |
| --- | --- |
| GL-GROSS-SALES | Gross sales line by line from the ledger with the Rule 24 table. A line the table includes is added (a discount or bad debt is added back, because gross sales are not net sales) and a line it deducts is subtracted. Intercompany sales are included unless an endorsement removes the line. Goods moved to the insured own store count at wholesale value. A rental receipt leaves the products and completed operations base only |
| GL-AREA-ADMISSIONS-TOTAL-COST | Area counts every space, and excludes the part of a floor used for building maintenance or mechanical equipment only where that use is at least 50 percent of the floor. Admissions count everyone admitted, paid or complimentary, except the insured own employees. Total cost counts labor, materials and equipment whoever furnishes them, except finished equipment installed by a subcontractor that does no other work on it |
| GL-PAYROLL-DEFINITION | Overtime premium is excluded in every state. An executive officer, partner or sole proprietor counts at a flat amount for the weeks served. The carrier minimum premium applies to each subline separately |
| GL-COVERAGE-PARTS | Products and completed operations are charged only for a class with a separate products rating. Owners and contractors protective, additional insured, liquor liability and per project aggregate use the table method. An if-any part is charged only with exposure |

Data changes:

- `gl_sales_items` is rebuilt from research item D1 of the report of 29 November 2026 (15 items, secondary sources) and gains a `base` column. `gl_basis_definitions` gains the area, admissions and total cost definitions of item D3.
- Two test classes in `gl_classes` (99001, rated by area, and 99002, rated by admissions), marked `design_decision`.
- New table `gl_coverage_charges` with test values for owners and contractors protective, liquor liability, additional insured, per project aggregate and an if-any flat charge, marked `design_decision`.
- New rule parameters: `area_mechanical_exclusion_percent` (50, from item D3) and `gl_flat_amount_executive_officer`, `gl_flat_amount_partner` and `gl_flat_amount_sole_proprietor` (test values).

Gaps and dataset needs found while building:

- The report gives no unit of rating, no treatment of part years and no records an auditor accepts for area or admissions. The rule divides by the unit written in the class (1,000) and does not handle part years.
- D1 and D3 rest on secondary sources, and the ISO manual itself was not read.
- The ISO classes for an area-rated warehouse and an admissions-rated venue were not found, so the two classes are test classes.
- The GL flat officer, partner and sole proprietor amounts, and every charge in `gl_coverage_charges`, are test values. The carrier filings are needed.
- The carrier rule in `gl_carrier_rules` says intercompany sales are excluded, and the specification says they are included unless an endorsement removes them. The rule follows the specification. The two need to be reconciled.
- No payload field holds the ledger totals by subline for coverage parts, or the per space area. Work package 6 must add them.

### 2026-12-02, work package 6, step 1: payroll model for pay components

Cases rebuilt: all 23 (W1 to W23). Result changes: none in final premium, outcome, finding ids, findings or premium steps for any of the 24 expected results, compared with `baseline/release-1/`. The expected payloads, truth files and documents are unchanged in content. The results now name rule set `RS-R2-0010`. All 656 tests pass.

This step prepares the cases of work package 6 and changes no case.

- A payroll row can now carry a pay component other than a bonus (a company car, relocation, severance), with its detail. A case lists it under `extras` with `kind: component`, `component` and `detail`. It prints in the Bonus/Other column of the register, counts in gross pay, and its memo says what it is. The payload lists it under its own component name, with the detail read from the memo.
- The truth file lists every column any row has, so a case without component rows is written as before.
- The detail of a pay component now allows `time_worked`, `accrued_vacation` and `release_payment` for severance.
- The rule PAYROLL-COMPONENT-TREATMENT now adds a component that the table includes and the payroll records leave out (staff meals, for example), as well as removing one the table excludes. It has two new unit tests.
- Document files were not committed. A rebuild re-saves every document with a new creation date. I compared the text of all 243 PDFs, the cells of the spreadsheets and the text of the emails against the committed files. Only creation dates and the zip dates inside email attachments differ, so I restored the committed files.

### 2026-12-02, work package 6, case W13

Cases rebuilt: all 23 for the code change, and W13 for its new facts. W13 is the only case whose payload, result and documents change. The other 22 expected payloads and results are unchanged, apart from `trace` and `ruleset`. The results now name rule set `RS-R2-0011`. All 661 tests pass. The quality and payload against document checks pass for W13, with 0 errors.

Facts planted in W13:

- The sales manager (Mark Ellison) has a company vehicle. His gross pay for 14 March 2025 includes 4,800, the personal use value, with the memo "Company vehicle, personal use value".
- A machinist (Paul Mertz) received a relocation allowance of 7,500 in his gross pay for 17 January 2025, with the memo "Relocation allowance". The specification asks for a new machinist. W13 has no new machinist, and adding one would add payroll, so the allowance goes to an existing machinist.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 15,675.12 | 15,675.12 |
| Outcome | complete_auditor_review | complete_auditor_review |
| Findings | F1 by class, F8-OT, F11-E2-GAP | The same, and F8-PERQUISITE-RELOCATION (down 7,500 of payroll, premium effect -165.34) and F8-PERQUISITE-COMPANY_AUTO (down 4,800, -16.41) |

The final premium does not move, and this is how the answer key works. The audited payroll is the register payroll less what the rules exclude. A pay item that the audit then excludes leaves the audited payroll where it was without the item, and the policy estimates are fixed. The two new findings state the premium effect of the exclusion on its own, as F8-OT does. The specification expected the premium to fall slightly, and it does not.

Code changes for this case:

- `Evaluation.apply_components` runs PAYROLL-COMPONENT-TREATMENT over each component row and applies what it adds or removes to the audited exposure.
- New finding rule F8-COMPONENT reports each component the audit changed. Its citations list the pay components of the workers.
- Documents of W13 are committed. The documents of the other cases were restored, because only creation dates changed.

### 2026-12-02, work package 6, case W18

Cases rebuilt: W18. No code changed in this step, so the other 22 cases are unchanged. The quality and payload against document checks pass for W18 with 0 errors, and the schema, cross-case and matching checks pass.

Facts planted in W18, all in the payroll register on 28 March and 6 June 2025, each on its own line with a memo:

- Four laid-off engineers received a severance payment of 12,000 each under a separation agreement. Minnesota does not count severance as payroll, so the audit removes it.
- Two laid-off engineers received 3,200 each for accrued vacation. Pay for accrued vacation is payroll, so it stays.
- Two engineers had restricted stock vest for 22,000 each. Equity at vesting is payroll for policies from 1 January 2024, so it stays.
- The layoff notice already in W18 mentions severance under the separation agreement, and is unchanged.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 5,213.10 | 5,286.49 |
| Outcome | complete_return_premium | complete_return_premium |
| New finding | | F8-SEVERANCE-RELEASE_PAYMENT, payroll down 48,000, premium effect -69.88 |

The final premium rises by 73.39. The kept payroll (6,400 of accrued vacation and 44,000 of stock) raises the audited payroll, and the removed severance does not change it. The deposit and the other findings keep their meaning. The classification findings F3 and the planted tests are unchanged.

### 2026-12-02, work package 6, case W11

Cases rebuilt: all 23, for a change in how the answer key applies pay components. W11 is the only case whose payload, result and documents change. The other 22 expected payloads and results, and W13 and W18 as already committed, are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0011`). All 661 tests pass. The quality check (the one warning is an OCR note on the first page of the 941 bundle, which was there before), the payload against document check, and the schema, cross-case and matching checks pass for W11.

Facts planted in W11:

- Five pier carpenters (the foreman and four carpenters, the same workers the case already holds under F10) received a prevailing wage fringe of 2,400 each, paid to a benefit trust on 6 June 2025. The register shows it on its own line with the memo "Prevailing wage fringe paid to benefit trust".
- A new document, the certified payroll for job 25-021 (the ferry slip pier repair), lists the same five amounts, with hours, wage rate and fringe rate. It is added at the end of the document plan, so no existing document number moves.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 59,903.95 | 59,903.95 |
| Outcome | complete_auditor_review | complete_auditor_review |
| New finding | | F8-PREVAILING_WAGE_TRUST, payroll down 12,000, premium effect -1,017.50 |
| F10 held federal exposure | 41,580.00, 43,741.00, 31,906.00, 34,144.00, 27,106.50 | the same |

The final premium does not move, as in W13, because the audit removes the fringe from payroll again. The held federal exposure does not include the fringe either.

Code change: the answer key now applies the pay component rule inside the worker's payroll, before the officer limits and the federal share, instead of on the class totals afterwards. The result is the same for W13 and W18, and it makes the held federal exposure agree with the rated exposure.

### 2026-12-02, work package 6, case W20

Cases rebuilt: all 23, for the new handling of pay that the payroll records leave out. W20 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0011`). All 661 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for W20 with 0 errors.

Facts planted in W20:

- The grills give each of five servers a free meal on every shift, valued at 5.00. A new document, the staff meal log, lists each server, 312 meals and 1,560.00 of value, and a total of 7,800.00. It is added at the end of the document plan, so no existing document number moves.
- The value is in no register, 941 or wage report, because the insured does not run it through payroll. Indiana counts the value of meals as payroll, so the audit adds 7,800.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 4,689.91 | 4,763.02 |
| Additional premium due | 525.66 | 598.77 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New finding | | F8-STORE_CERTIFICATE, payroll up 7,800, premium effect +73.11 |

The premium rises by 73.11, because the audit adds pay that no payroll record shows.

Not planted: automatic gratuities, employee discounts and uniform allowances. W20 already holds the payroll service's service charge column, and a change to it would move the monthly report understatement that the case is built around. They stay for a later step.

Mechanism: a case lists pay the payroll records leave out under `off_payroll`, with the person, the component, the amount, the date, and the document and cell that show it. The answer key runs the pay component rule over each item as not in payroll, and the payload cites the cell. The staff meal log needs a printed period line, because the date check otherwise treats the record as undated and sends the case to review.

W20 is not complete for the specification's row: its automatic gratuities, employee discounts and uniform allowances are not planted.

### 2026-12-02, work package 6, case W2

Cases rebuilt: all 23, for the new handling of a worker's governing class. W2 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0011`). All 661 tests pass. The quality check (its one warning is an OCR note on the self-audit form that was there before), the payload against document check, and the schema, cross-case and matching checks pass for W2.

Facts planted in W2:

- A maintenance technician (Darnell Whitfield, class 8810 as the insured reports him) was hired on 5 May 2025. He repairs equipment and the building at the restaurant and at the catering kitchen. He is a miscellaneous employee, so the audit gives him the governing class of the restaurant location, 9082. The rule GOVERNING-CLASS-ASSIGNMENT finds the class from the payroll of the location's other workers. He is added as a new worker on his own random stream, so no other worker's pay moves. The cover email has a new item that mentions him.
- The kitchen staff (five workers) eat a free meal on every shift, valued at 5.00. A new document, the kitchen staff meal log, lists 1,300.00 for each and 6,500.00 in all. It is added at the end of the document plan. The value is in no payroll record. Tennessee counts it as payroll, so the audit adds it.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 7,328.64 | 7,837.10 |
| Adjustment against the deposit (8,454.07) | -1,125.43 | -616.97 |
| Outcome | complete_auditor_review | complete_auditor_review |
| F1-TN-9082 premium effect | -721.92 | -220.77 |
| New findings | | F3-190 (technician moved from 8810 to 9082, payroll 42,240, +389.24) and F8-STORE_CERTIFICATE (payroll up 6,500, +67.81) |

The premium rises by 508.46. The technician's pay and the meals raise the audited payroll, and the technician's class moves to the restaurant class. The other findings keep their figures, apart from F1 for the restaurant class, which now includes the technician and the meals.

Code change: a worker whose audited class is the word `governing` takes the class the rule finds. The class is set before any amount is split by class, and the rule runs again, with its trace, in the classification stage.

### 2026-12-02, work package 6, case W1

Cases rebuilt: all 23, for the new Form 940 and the check against it. W1 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0011`). All 661 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for W1 with 0 errors (its one warning is the handwriting note that was there before).

Facts planted in W1:

- Four roofers received supper money of 150 on four overtime nights, 4 and 18 April and 2 and 16 May 2025, 2,400 in all. The register shows each on its own line with the memo "Supper money, overtime night". Supper money is not payroll for premium purposes, so the audit removes it.
- A new document, the 2025 Form 940 for the insured, is added at the end of the document plan. It prints the total payments to all employees for the calendar year (565,935.90), the part above 7,000 for each employee, the taxable FUTA wages and the FUTA tax. It is drawn from the payroll rows, so it agrees with the register and the W-3. The new form is in `tools/forms.py` and the model in `tools/builder/documents.py`.
- The rule VERIFICATION-940-943 compares the audited payroll with Form 940 line 3 and finds no difference. The check is in the trace and in `derived.reconciliation`.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 65,023.42 | 65,023.42 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New finding | | F8-SUPPER_MONEY, payroll down 2,400, premium effect -328.11 |
| Reconciliation | | form_940 line 3 against the register, difference 0.00 |

The final premium does not move, because the audit removes the supper money from payroll again. The case's own figures in the narrative are unchanged.

The payload lists the Form 940 under `sources.payroll` with the source type `form_940`.

### 2026-12-02, work package 6, case W4

Cases rebuilt: all 23, for the new handling of double time. W4 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0011`). All 661 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for W4 with 0 errors.

Facts planted in W4:

- Three journeymen (1101, 1102, 1103) worked days of more than 12 hours in October and November 2025. The payroll service paid double time pay on its own line of the register on 24 October, 7 November and 21 November: 864, 832 and 928 on each date, 7,872 in all. The memo reads "Double time, hours over 12 in a day". The register prints the total paid, not the premium part.
- The rule OVERTIME-EXCLUSION removes one half of the double time pay, as the table says (`double_time_divisor` 2). The payload lists each double time line as half straight pay and half premium, with the double time pay, `record_basis` of `combined_total` and a rate increase in `overtime[]`.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 51,183.14 | 51,364.63 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New finding | | F8-DOUBLE_TIME, payroll down 3,936, premium effect -181.49 |

The premium rises by 181.49, not falls as the specification says. The double time pay of 7,872 adds to gross pay. The audit removes one half of it, so the audited payroll rises by 3,936.

Code change: a payroll line of the component `double_time` is sent to the rule OVERTIME-EXCLUSION, not to the pay component rule. The finding rule F8-COMPONENT reports it as F8-DOUBLE_TIME. The time records for the double time are not planted. The case's task time report is unchanged.

### 2026-12-02, work package 6, case W10

Cases rebuilt: all 23, for the new rule-based classes. W10 is the only case whose payload, result and documents change. The other 22, including W2, are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0011`). All 661 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for W10 with 0 errors. The answer sheet of W10 still answers exactly its open review item.

Facts planted in W10:

- Two maintenance workers (a mechanic and a helper) and a draftsman join the plant on their own random stream, so no other worker's pay moves. The insured reports the maintenance workers in the clerical class (8810) and the draftsman in 3632. A job description for each of the mechanic and the draftsman is added at the end of the document plan.
- Own maintenance stays in the basic class, so the rule GENERAL-INCLUSION-EXCLUSION puts the two maintenance workers in 3632. A draftsman is a standard exception, so the rule STANDARD-EXCEPTION-8748-DRAFTING puts him in 8810. A worker's audited class in the case file can now be the word `rule:general_inclusion` or `rule:standard_exception`, and the answer key finds the class by running the rule.
- Three machinists were paid double time for weekend work on 14 March, 28 March and 11 April 2025: 412, 440 and 468 on each date, 3,960 in all. The memo reads "Double time, weekend work". The rule OVERTIME-EXCLUSION removes one half.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 33,435.12 | 36,824.27 |
| Outcome | complete_auditor_review | complete_auditor_review |
| New findings | | F3-190 (+1,609.56) and F3-191 (+1,361.94), the maintenance workers moved from 8810 to 3632, and F3-192 (-1,845.27), the draftsman moved from 3632 to 8810 |
| F8 | F8-OT | F8-OT and F8-DOUBLE_TIME (payroll down 1,980, premium effect -63.27) |

The premium rises by 3,389.15. The new workers' pay raises the audited payroll, and the maintenance workers move to the higher rated manufacturing class.

Not planted: piecework, tool allowances, abrasive blasting with its disease loading, and the class wording test. They are in the coverage matrix and not in the specification's row for W10, and they need table rows and a class that are not loaded.

### 2026-12-02, work package 6, case W14

Cases rebuilt: all 23, for the new rule-based class periods and the new Georgia class. W14 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is now `RS-R2-0012`, because the Georgia class table and loss costs gained a class. All 661 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for W14 with 0 errors (the payload check keeps two OCR notes on the scanned 941 bundle that were there before).

Facts planted in W14:

- Four store employees (105 to 108) built a new mezzanine floor inside the warehouse for the two weeks to 29 August 2025, 80 hours each. A job log, "Mezzanine job log August 2025", is added at the end of the document plan and prints "Period 08/18/2025 to 08/29/2025". The bookkeeper's cover email mentions the work. The payroll report keeps all four in 8017 for the year.
- The class of the mezzanine check is not typed into the case. The period in the case file says the activity is new construction, the basic class is 8292 and the construction class is 5403. The rule GENERAL-INCLUSION-EXCLUSION finds the class. A period of a worker's audited class can now be the word `rule:general_inclusion`, as a whole worker could since W10. The checks before and after return to 8292.
- Each of the four has a second F3 finding for the check of 29 August, with its own rule text and checks. The payload lists the 80 hours of each worker in `class_assignments`, cited to the job log cell.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 8,439.30 | 8,566.28 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New findings | | F3-105, F3-106, F3-107 and F3-108 for 29 August (+54.56, +51.92, +58.08, +53.68), and F1 for class 5403 (+281.73) |
| Changed findings | | F3 for 8292 of the four workers is lower, because the check of 29 August moved to 5403. F3 of workers 100, 101, 103 and 201 differ by one cent, from the rounding of the running premium |

Table change: class 5403 (carpentry NOC) is added to the Georgia class table and to the Georgia loss costs, 4.00 and 3.648 per 100 of payroll for the two editions. The loss costs are an approximation, marked `needs_licensed_confirmation`. This is a dataset need: replace them with the bureau filing.

Deviations from the specification: the job log is the only record of the work. The register is unchanged, because the pay of the 29 August check is whole hours. The specification names a register as a second source, and the register already prints the check.

### 2026-12-02, work package 6, premium chain charges and case W21

Cases rebuilt: all 23, for a change in the premium chain. W21 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is now `RS-R2-0013`. Four new unit tests cover the chain (the total is 665). The quality, payload against document, schema, cross-case and matching checks pass for W21.

Code change: the rules INCREASED-LIMITS-CHARGE and WAIVER-OF-SUBROGATION-CHARGE now sit in the premium chain, in sequence 22 and 24, between the experience modification and the standard premium.

- A policy gets a charge only when its policy record holds the fact: `employers_liability_limits` for the limits charge, and an endorsement with change type `waiver_of_subrogation` (with `waiver_type`) for the waiver. A policy with neither is priced as before.
- The charge is added to the standard premium, so it is subject to the premium discount. This is my reading. The specification gives no place in the chain, and the premium algorithm table lists no step for these charges. It is marked for licensed confirmation.
- The deposit, the quiet recomputations that size each finding, and the noncompliance charge all price the charge, because they use the same chain. Every finding's premium effect therefore carries a share of the charge.
- The policy system extract and the payload now carry `employers_liability_limits`, cited to the policy record.

Facts planted in W21: the policy record holds employers liability limits of 1,000,000 for each accident, each employee and the policy, which the information page already printed. The charge table row for Oregon (0.011 of manual premium, minimum 120) is a test value, copied from the national table. This is a dataset need: replace it with the Oregon filing.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 21,660.36 | 21,890.97 |
| Deposit | 20,794.57 | 21,016.06 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New step | | increased_limits, 253.69 on a manual premium of 23,062.49 |
| F8-OT premium effect | -406.33 | -410.91 |

The information page of W21 prints the new deposit. The Oregon audit reaches the charge through the chain, not through a finding, because the limits are on the policy and no record the auditor reads shows them.

Not changed, and a gap: W4 (California, 1,000,000 limits) and W10 (Illinois, 500,000 limits) print higher limits on their information pages but their policy records hold none, so they carry no charge. The table has no row for California or Illinois. California files its own charge. Both are dataset needs, and neither case's premium changes in this step.

### 2026-12-02, work package 6, case W15

Cases rebuilt: all 23. W15 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0013`). The quality, payload against document, schema, cross-case and matching checks pass for W15. The payload differences are large because the register has a new column of values, so every box on its pages moves.

Facts planted in W15:

- The policy record holds employers liability limits of 500,000 for each accident, each employee and the policy. The information page already printed them. The premium chain now charges 0.008 of the manual premium for Louisiana. The table row is a test value (copied from the national table), a dataset need.
- Six Texas warehouse employees (TX01 to TX06) show group term life as imputed income of 1,260 each on the check of 12 December 2025, in the register's other pay column. Group insurance is not payroll (Basic Manual Rule 2-B-2-b), so the audit removes it.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 28,162.58 | 28,414.92 |
| Deposit | 26,438.64 | 26,675.46 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New step | | increased_limits, 252.34 on a manual premium of 31,542.48 |
| New finding | | F8-GROUP_INSURANCE, payroll down 7,560, premium effect -85.72 |
| F8-OT premium effect | -530.87 | -535.66 |

The final premium rises by exactly the charge. The group insurance is in the register and is removed, so the audited payroll is the same as before.

Deviations from the specification:

- The specification adds Texas through Item 3C for a short job. In this case Texas is already on Item 3A with about half a million of estimated payroll, so a short job there would change nothing. I have not planted it. The rule ADD-CLASS-OR-STATE-AT-AUDIT is planted in W6, where a Tennessee finding is held for want of it.
- The matrix also names the expense constant across states for W15. Every state in the table carries the same constant (160), so the rule would change nothing. It is not planted.
- The vehicles under contract item is not planted.

### 2026-12-02, work package 6, case W12

Cases rebuilt: all 23, for the new rule-based class split and the new Florida class. W12 is the only case whose payload, result and documents change. The other 22 are unchanged apart from `trace` and `ruleset`. The rule set is now `RS-R2-0014`. The quality, payload against document, schema, cross-case and matching checks pass for W12.

Facts planted in W12:

- The policy has a blanket waiver of subrogation (WC 00 03 13, "where required by written contract"). It is on the policy record and on the forms schedule of the information page. The premium chain charges 2 percent of the manual premium, and not less than 100, as the table gives for the carrier in Florida. The table row is a test value, copied from the North Carolina uniform charge. This is a dataset need: replace it with the Florida filing.
- Three framers (105, 106 and 107) also install cabinet work and interior trim. The insured reports them in 5645. A time summary by task, "Job time by task - framing crew", gives their hours by class for each quarter. The case file says only that the insured keeps time records, that the business is construction, and the hours in each class. The rule INTERCHANGE-OF-LABOR splits each worker's pay by those hours. A worker's audited class in the case file can now be the word `rule:interchange_of_labor`.
- A Form 940 for 2025 is added. The Form 940 check passes.

Result change:

| | Before | After |
| --- | --- | --- |
| Final premium | 34,558.14 | 35,021.48 |
| Deposit | 33,760.85 | 34,426.56 |
| Outcome | complete_additional_premium | complete_additional_premium |
| New step | | waiver_of_subrogation, 745.42 on a manual premium of 37,270.78 |
| New findings | | F3-105 (-89.23), F3-106 (-43.79) and F3-107 (-85.61), the split of pay into 5437 |
| F7-302 | 3,440.54 | 3,510.63 |
| F8-OT | -895.49 | -907.37 |

The information page prints the new deposit. The share of each framer's time in finish carpentry is 6, 3 and 6 percent. I first set it at 40, 30 and 50 percent, and the outcome changed to a return premium. At 10, 5 and 10 percent it changed to no material change, because the adjustment fell under the 500 tolerance. The specification says the premium rises, so I kept the shares small.

Table change: class 5437 (carpentry for cabinet work or interior trim) is added to the Florida class table and the Florida loss costs, 5.08 and 4.923 per 100 of payroll for the two editions, with hazard group D. The phraseology, hazard group and rates are marked `needs_licensed_confirmation`. This is a dataset need.

Deviations from the specification: the time records are one summary by task, and not daily job time sheets. The insured's officer job logs are unchanged.

### 2026-12-02, work package 6, case W6

Cases rebuilt: all 23. No payload, document or result value changes in any case. W6's result gains one trace entry, and its result names rule set `RS-R2-0015`. The other 22 are unchanged apart from `trace` and `ruleset`, and their committed files are not rewritten. All 666 tests pass (one new). The schema, cross-case and matching checks pass.

Code change: the rule ADD-CLASS-OR-STATE-AT-AUDIT now runs in the classification stage of a result, for each state the payroll shows that is on neither Item 3A nor Item 3C. It holds the state, because the state is not on Item 3C. The finding F10-STATE reports the states the rule held, and its record now depends on the rule. The rule runs with a scratch context, so the review item RV-F10 stays the only one, as the answer sheet of W6 expects.

Result change for W6: none in premium (29,719.01), outcome (complete_auditor_review), findings or review items. The trace shows "Additions at audit: 0 allowed, 1 held" for Tennessee.

Not done: a class found at audit, which the rule also covers, has no case that plants it.

### 2026-12-02, work package 6, case W5

Cases rebuilt: none for documents, payload or audit result. The MDM requests, MDM responses and party intelligence results of the whole suite were rebuilt (`matching_request.py --suite`). Only the MDM response of W5 changes. All 669 tests pass (three new). The schema, cross-case and matching checks pass. The audit result, the payload and the documents of W5 are untouched, and its premium does not move.

Fact planted: the public registry prints Pinnacle Mechanical's managing member as "Greg Haines". Hudson Ridge's president is Gregory Haines. The party master (`reference/parties.json`) records the registry's form of the name on the link between the two (`registry_name`).

MDM response change for W5:

- The officer overlap between Hudson Ridge and Pinnacle still stands. Its evidence for Pinnacle now reads officer "Greg Haines", `matched_to` "Gregory Haines", `matched_by` "nickname".
- Its confidence is 0.88, not 0.93, because a nickname is a weaker match than the same printed name.
- The Pinnacle party carries the signal `nickname_match`.
- The party intelligence result is unchanged: it still reports the hidden subsidiary, still holds the audit for an auditor, and does not change the premium.

The simulation matches a short first name to the full name when the family name is the same, from a short list of common pairs (Greg, Bill, Bob, Jim, Mike, Tom and others). The list is a design decision of the project, and a dataset need if MDM is to be tested on more names. A name with a different family name is not matched.

The specification names a registry record document. The registry is a source MDM searches and not a record the auditor holds, so no document is added to W5.

### 2026-12-02, work package 6, matrix plants in W13, W18 and W20

Cases rebuilt: all 23. W13, W18 and W20 change in payload, result and documents. The other 20 are unchanged apart from `trace` and `ruleset`. The rule set is unchanged (`RS-R2-0015`). All 669 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for the three cases. The payload differences are large because each register has a new line, so boxes on its pages move.

Facts planted, all in the register's other pay column, each with a memo:

- **W13, commissions for the sales manager (the matrix row for G23).** 4,200 on 20 December 2024 and 5,600 on 20 June 2025. Commission is payroll, so the audit keeps it, and no finding is raised. The rule PAYROLL-COMPONENT-TREATMENT shows 9,800 kept in the trace.
- **W18, holiday and vacation pay.** The two field hardware technicians are paid 1,240 and 1,280 for vacation on 4 July 2025, and 960 and 1,024 for holiday pay on 19 December 2025. It is payroll, so the audit keeps it, and no finding is raised.
- **W20, employee discounts and uniform allowances.** Four cooks receive a uniform allowance of 600 each on 14 February 2025. Five counter staff show the taxable value of their meal discount, 320 each, on 5 December 2025. Neither is payroll, so the audit removes them.

Result change:

| Case | Final premium before | After | Outcome | Findings that change |
| --- | --- | --- | --- | --- |
| W13 | 15,675.12 | 15,708.62 | complete_auditor_review, unchanged | F1-WI-8742 3.76 to 40.61 |
| W18 | 5,286.49 | 5,345.92 | complete_return_premium, unchanged | F1-MN-5191 1,704.08 to 1,763.51, F3-300 747.47 to 773.29, F3-301 768.58 to 795.62, F8-SEVERANCE-RELEASE_PAYMENT -69.88 to -69.89 |
| W20 | 4,763.02 | 4,763.02 | complete_additional_premium, unchanged | New F8-UNIFORM_ALLOWANCE (-22.49) and F8-EMPLOYEE_DISCOUNT (-11.86) |

Pay that the audit keeps raises the premium, because it adds to payroll. Pay that the audit removes has no effect on the final premium, because the register held it and the audit takes it out again, so only the findings show it. The treatment of commission and of holiday and vacation pay in every state, and of discounts and uniform allowances, rests on test rows marked `needs_licensed_confirmation`. Kansas and South Dakota are marked conditional for holiday and vacation pay and no case uses them.

Not planted from the matrix: W10's piecework, tool allowances, abrasive blasting and class wording test. They need rows or a class that are not loaded yet.

### 2026-12-02, work package 6, cases W9 and W19

Cases rebuilt: all 23. W9 changes in payload, result and documents. W19 changes only in the trace of its two results and its rule set id. The other 21 are unchanged apart from `trace` and `ruleset`. The rule set is now `RS-R2-0016`. All 669 tests pass. The quality, payload against document, schema, cross-case and matching checks pass for W9.

**W9, an employer-operated day care.**

- The insured runs a day care for its employees' children on the second floor. A teacher and an assistant (120 and 121, salaries 23,000 and 21,000) are on payroll and the insured reports both in 8810. A job description for the teacher is added at the end of the document plan, and the cover email mentions the day care.
- The wording of 8810 does not include a day care, so the rule GENERAL-EXCLUSIONS puts both in a separate class. A worker's audited class in the case file can now be the word `rule:general_exclusion`, with the activity and the separate class named.
- The bureau class for such a day care could not be confirmed. The case uses a test class, 99010, added to the Virginia class table and rates as design decisions (0.72 and 0.698 per 100 of payroll for the two editions). This is a dataset need: replace it with the bureau class and rate.

| | Before | After |
| --- | --- | --- |
| Final premium | 2,120.00 | 2,569.68 |
| Deposit | 2,125.95 | 2,125.95 |
| Outcome | complete_no_material_change | complete_no_material_change |
| New findings | | F3-120 (+205.39), F3-121 (+187.53), F1-VA-99010 (+443.08) |

I first set the salaries at 28,000 and 26,000. The adjustment came to 545.93, above the tolerance of 500, and the outcome changed to additional premium. The case exists to show that the system raises nothing beyond the records and stays within tolerance, so I lowered the pay until the adjustment was 443.73.

**W19, the appeal window.** The spec for the revised audit now holds the date of the insured's dispute, 10 September 2026. The revised audit runs the rule APPEAL-AND-REAUDIT-WINDOWS, which allows a revised audit until three years after the policy ends (1 July 2029). The dispute is inside the window, so the trace shows "Windows: 0 requests refused". The first audit does not run the rule. Premium (15,228.62 revised, 17,439.92 first), outcome and findings are unchanged. A refused request, outside the window, is not planted. The three year limit is the NCCI rule, loaded for every state. Massachusetts is a WCRIBMA state and its own limit, if it differs, was not found. This is a dataset need.

### 2026-12-03, work package 6, cases W3 and W16

Cases rebuilt: all 23. W3 and W16 change only in the trace of their results and in the rule set id (RS-R2-0017), and their spec files gain one line. The other 21 are unchanged apart from `trace` and `ruleset`. Tests: 672. Checks on W3 and W16: quality, payload against document, schema, cross case, catalogue and matching report no errors. The one warning in W3 (an OCR misreading of a total on page 20) was already there.

**Return premium deadline, W3 (Pennsylvania) and W16 (North Carolina general liability).** Both audits return premium. The rule RETURN-PREMIUM-TIMING now runs for each, from the day the audit was completed, and the trace says when the return premium is due: 10 July 2026 for W3 (30 business days from 29 May 2026) and 8 July 2026 for W16 (45 business days from 6 May 2026). A case asks for the check with `return_premium_deadline` in its spec, because a state with no deadline in the table sends the case to review, and the other cases are not meant to change.

| | Before | After |
| --- | --- | --- |
| W3 final premium | unchanged | unchanged |
| W16 final premium | unchanged | unchanged |
| Outcome, findings, review items | unchanged | unchanged |

- The rule record now says the rule applies to general liability as well as workers compensation, because W16 is a general liability audit.
- Only California had a deadline in the audit clock table. The Pennsylvania and North Carolina deadlines (30 and 45 business days) are test values, marked `design_decision`. Searches found no statute or bureau rule that sets either. This is a dataset need.
- Holidays are not excluded, because no holiday table is loaded.
- The result does not hold the deadline in a field yet. It is in the trace only, and the result schema has no place for it (the flag list allows three kinds of flag). The case also has no record of the day the carrier paid the return premium, so "paid within the deadline" is not tested, only the deadline.

### 2026-12-03, work package 6, a first unit statistical report in the results

Cases rebuilt: all 23. Every result of a completed workers compensation audit gains a `statistical_report` block, and the trace gains one entry. The rule set is RS-R2-0018. Nothing else changes: I compared every rebuilt result with the committed one and found no difference apart from `trace`, `ruleset` and `statistical_report`. Premiums, outcomes, findings and review items are unchanged in all 23 cases. Tests: 675. Checks: schema, cross case, catalogue and matching report no errors. The quality check was run on W19. The documents and labels of the other cases did not change, so I did not run the slow quality and payload against document checks on them.

**What the report holds.** The audited exposure by state and class, with the manual rate and the manual premium of each class, the valuation date and the due date. The dates come from the table `statistical_reporting`: valued 18 months after the month the policy takes effect and due 2 months later. W3 (policy from 1 April 2025) is valued on 1 October 2026 and due on 1 December 2026.

| Case | Report |
| --- | --- |
| 20 workers compensation cases that completed an audit | First report, with one record for each state and class of the audited exposure |
| W19, revised audit | Correction report, correction type `revised_audit`. The first audit of W19 has the ordinary first report |
| W8, no response | No report. The audit was not completed, so there is no audited exposure |
| W5, W7 and W16 (general liability) | No report. The rule is for workers compensation |

- The no-exposure report and the report for a three-year fixed-rate policy are covered by unit tests only. No case has no exposure or a fixed-rate policy. W26 is the case planned for no exposure.
- The statistical code of a record is not given, because the case files hold no statistical codes.
- The report is built from the audited exposure of the result, not from the payload. This follows the rest of the answer key, which is built from the case truth.

### 2026-12-03, work package 6, case W18 (correction timing)

Cases rebuilt: all 23. W18 changes in its result, its spec text, its guide and its narrative. The other 22 cases are unchanged apart from `trace` and `ruleset` (RS-R2-0019). Tests: 681. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W18 report no errors. The documents of W18 did not change in content, and I ran the slow checks on W18 only.

**W18, the technicians' reclassification applies only to the renewal.** This follows decision D6. The two field hardware technicians (300 and 301) belong in 5191, but the audit is completed on 12 February 2026, after the policy ended on 1 January 2026. The rule CLASSIFICATION-CORRECTION-TIMING puts a correction that raises premium, found in the last 90 days or later, on the renewal policy only. The insured's payroll report and the prior audit kept the technicians in 8810, and the case treats that as no misrepresentation, so the exception that takes the correction back to inception does not apply. A case asks for the check with `classification_timing` in its spec.

| | Before | After |
| --- | --- | --- |
| Final premium | 5,345.92 | 3,777.00 |
| Deposit | 7,110.58 | 7,110.58 |
| Adjustment | -1,764.66 | -3,333.58 |
| Outcome | complete_return_premium | complete_return_premium, with reason code payroll_reduction |
| F1-MN-5191 | +1,763.51 | no longer raised, because no audited payroll is in 5191 |
| F1-MN-8810 | -2,932.36 | -2,737.77 |
| F3-300 and F3-301 | +773.29 and +795.62 | still raised, with no change to this term's premium (0.00) |
| F8-OT | -19.17 | -2.12 |

- The result gains a `classification_corrections` block for each technician: found on 12 February 2026, window last 90 days, applies from 1 January 2026 (the renewal date), reason "Only to the renewal policy". The result schema gives each entry a new optional field, `instance_id`, because the existing field `finding_id` holds only the finding type (F3).
- The next term estimate puts the technicians' payroll (133,650.00) in 5191.
- The reason code of the outcome changes from payroll_reduction_and_reclassification to payroll_reduction, because the reclassification no longer changes this term's premium.
- The F3 finding stays, because the class is wrong. Its premium effect is zero.
- The correction timing check runs in W18 only. Other cases with a reclassification that raises premium, found at audit, are not subject to it (for example W1, W2 and W10). The rule would defer those too if the same reading applied everywhere, and their premiums would fall. The specification lists W18 only, so I did not change them. This is an open question for you.
- Only the rows of the correction table that match the policy dates are tested. The NCCI timing rule is `needs_licensed_confirmation`, as before.

### 2026-12-03, work package 6, case W2 (principal business)

Cases rebuilt: all 23. No result changes in any case apart from `trace` and `ruleset` (RS-R2-0020). W2 gains one trace entry and a line in its spec (`principal_business`). Final premium of W2 is unchanged at 7,837.10. Tests: 682. Checks: schema, cross case, catalogue and matching report no errors. No document, label or payload changed, so I did not run the slow quality and payload against document checks.

**W2, the principal business.** The rule PRINCIPAL-BUSINESS runs on the payroll of every operation of the insured: the audited payroll of the restaurant and the payroll held for Copper Kettle Catering, which the policy does not name. The answer is class 9082, restaurant NOC, with 697,802.28 of payroll (598,528.28 audited and 99,274.00 held for the catering company). The clerical class 8810 never counts, because it is a standard exception.

- The answer has no effect on the result. The restaurant's own classes decide the same way, so the case does not show a principal business that differs from the governing class.
- The determination is in the trace only. The result schema has no field for it.
- The rule becomes an input to MULTIPLE-BASIC-CLASSES in the next step, for W1 and W12.

### 2026-12-03, work package 6, cases W1 and W12 (multiple basic classes)

Cases rebuilt: all 23. No result changes in any case apart from `trace` and `ruleset` (RS-R2-0021). W1 gains one trace entry and a line in its spec (`multiple_basic_classes`). W1's final premium is unchanged at 65,023.42. Tests: 683. Checks: schema, cross case, catalogue and matching report no errors. No document, label or payload changed, so I did not run the slow quality and payload against document checks.

**W1, an insured subcontractor is classed by its own work.** The rule MULTIPLE-BASIC-CLASSES runs for the subcontractor whose payments were all covered by its own workers compensation (S04, the sheet metal contractor, 57,000.00 paid). The rule moves nothing for such a subcontractor, so the trace says 0.00 of payroll moved.

**W12 is not planted.** The specification asks for construction operations divided by records. W12 already divides the framers' pay between framing and finish carpentry by the time records, through the interchange of labor rule. The other branch of the rule, a construction operation without separate records, sends the pay to the highest rated class at the job. In Florida that class is 5645 (framing, 8.70 per 100 for 2025), which is the class the framers already carry, so a worker without records would stay where he is. Planting it would add a person and documents and change nothing in the result. I did not do it. The branch is covered by unit tests.

- The determination of the three conditions for a second basic class has no case. The rule's three conditions are my reading of Rule 1-D-3 and need the licensed text, as before.
- The class of the insured subcontractor's own work is not tested against a table, because the rule does not move anything for it.

### 2026-12-03, work package 6, cases W6 and W15 (expense constant across states), and W11 unit tests

Cases rebuilt: all 23. W15 changes in its payload, result, billing record, info page and guide. W6 changes in one value of its result (the state shown on the expense constant step). The other 21 cases are unchanged apart from `trace` and `ruleset` (RS-R2-0022). Tests: 687. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W15 report no errors. I ran the slow checks on W15 only.

**The expense constant across states.** A policy that lists several states at inception now carries the highest expense constant of those states, set by the rule EXPENSE-CONSTANT-POLICY. The state with the larger standard premium decides a tie. Until now the chain used the constant of the primary state. The rule runs before PS-EXPENSE-CONSTANT, which depends on it, so I gave it sequence 45 (it was 150). The standard premium of a state is the policy's standard premium shared by the state's manual premium.

| | Before | After |
| --- | --- | --- |
| W15 final premium | 28,414.92 | 28,429.92 |
| W15 deposit | 26,675.46 | 26,690.46 |
| W15 expense constant | 160.00 (Louisiana) | 175.00 (Oklahoma) |
| W15 outcome | unchanged | unchanged |
| W6 final premium | 29,719.01 | 29,719.01 |
| W6 expense constant step | state MS, 160.00 | state AL, 160.00 |

- Every carrier expense constant in the table was 160 (a design decision of the project). For W15 I set the Oklahoma constant of Prairie Shield to 175, a test value marked `design_decision` (rows for 2025 and 2026), so the highest constant differs from the primary state. Replace the values with the carrier filings. This is a dataset need.
- W6 has the same constant, 160, in Mississippi and Alabama, so the amount does not change. The tie goes to Alabama, which has the larger standard premium, so the step names Alabama. This is an unlisted change to W6's result and follows from the tie rule.
- The info page of W15 prints the deposit, so I updated that text.
- The short-term policy exceptions are covered by unit tests only. No case has a short term.
- The 175 is the only value that makes this rule act. A case with equal constants cannot show it.

**W11, unit test only.** A new unit test of USLH-LOADING uses W11's facts. The five dock workers (178,477.50 of payroll, 26 percent of the 687,041.00 in class 5403) would carry a loading of 7,853.01 on a manual premium of 60,459.61 at the voluntary plan percentage of 50. W11 stays held: its outcome is complete_auditor_review and its premium has no loading. The test checks that. The New Jersey percentage is `needs_licensed_confirmation`, as before.

### 2026-12-03, work package 6, case W14 (retail receipts by merchandise)

Cases rebuilt: all 23. W14 changes in its payload (one new document), documents, labels, result trace and guide. The other 22 cases are unchanged apart from `trace` and `ruleset` (RS-R2-0023). W14's final premium is unchanged at 8,566.28, and so are its outcome and findings. Tests: 688. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W14 report no errors.

**W14, receipts by merchandise before the change.** A new document, the retail sales by department for March to July 2025, shows furniture 148,200.00, housewares 126,500.00, decor and gifts 94,800.00 and seasonal 36,500.00, a total of 406,000.00. No department gives more than half of sales. The bookkeeper's email mentions the attachment. The rule MERCANTILE-CLASSIFICATION classes the store as a retail store not otherwise classified, which is 8017, the class the insured had. A case asks for the check with `mercantile` in its spec.

- I changed the rule. Where no merchandise gives more than half of receipts, it used to send the store to review. It now takes the class for stores not otherwise classified, wholesale or retail, and goes to review only where the state has no such class. This follows Rule 1-D-3-g as the specification describes it, and the old behavior would have added a review item to W14. Two unit tests changed to match, and the record notes it.
- The trace carries the answer. The receipts are not in the payload, because the payload has no field for receipts by merchandise.
- The specification's case, a store classed by one merchandise that gives more than half of receipts, is covered by unit tests only. Georgia has a single store class (8017), so no merchandise class exists to match in the case.

### 2026-12-03, work package 6, case W15 (schedule credit and contract hauler)

Cases rebuilt: all 23. W15 changes in its payload, result, billing and policy records, documents and guide. The other 22 cases are unchanged apart from `trace` and `ruleset` (RS-R2-0024). Tests: 690. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W15 report no errors.

**W15, a schedule credit and a contract hauler.**

- The policy carries a schedule rating credit of 5 percent, set at inception. The rule SCHEDULE-RATING-AT-AUDIT keeps it at audit, because the carrier filing does not let it change. The premium chain runs it after the experience modification, on the modified premium, so the credit is in the standard premium. I gave the rule sequence 21 (it was 160) so it runs first among the charges. The credit is in the policy record and in the payload under the rating factors (policy.rating_factors schedule_rating). The deposit takes the same credit.
- The insured pays an outside hauler, Cypress Bend Hauling, 48,000.00 for the year plus 7,200.00 of fuel and maintenance. It has no certificate of insurance and no payroll records for the hauler. A new document, the hauler's monthly summary, and a line in the cover email show this. The rule VEHICLES-UNDER-CONTRACT adds one third of the price and the fuel and maintenance, 18,400.00, to Texas driver payroll (class 7380), and a new F5 finding, F5-V1, reports it (+344.42). The hauler is a new party in the party master (ORG-0091, not sent to matching).

| | Before | After |
| --- | --- | --- |
| Final premium | 28,429.92 | 27,386.47 |
| Deposit | 26,690.46 | 25,387.93 |
| Adjustment | 1,739.46 | 1,998.54 |
| Outcome | complete_additional_premium | complete_additional_premium |
| Schedule credit step | none | -1,405.68 |
| F5-V1 | none | +344.42 |
| F1-TX-7380 | +15.17 | +371.40 |
| F8-OT | -535.66 | -509.30 |
| F8-GROUP_INSURANCE | -85.72 | -81.53 |

- The info page prints the deposit, so I updated that text.
- The other findings move because each is sized against the whole premium, which now holds the credit and the hauler's payroll.
- A schedule credit on a retrospectively rated policy is odd, because the retrospective plan replaces schedule rating. I planted it because the specification asks for it. The note in the guide does not call this out. This is a point to confirm.
- The Texas short job through Item 3C is not planted. W15 would need a fourth state, wage reports for it and a worker who splits pay across states, and the carrier has no rates for a state outside its list. This is a gap.

### 2026-12-03, work package 6, case W20 (automatic gratuities)

Cases rebuilt: all 23. W20 changes in its payload, result, documents, labels and narrative. The other 22 cases do not change at all: no rule record changed, so the rule set stays RS-R2-0024 and no result moves. Tests: 690. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W20 report no errors.

**W20, automatic gratuities.** The restaurants add a 20 percent service charge to parties of eight or more and pay it to the server on the party. Two new documents show it: a menu notice, and the automatic gratuity report for 2025 (166 parties, 9,924.00 paid to five servers). The payroll register leaves the charge out. The rule PAYROLL-COMPONENT-TREATMENT includes automatic gratuities in payroll for policies from 1 January 2024 (NCCI Item B-1449), so the audit adds them. The cover email mentions both documents. A new finding, F8-AUTOMATIC_GRATUITIES, reports the amount.

| | Before | After |
| --- | --- | --- |
| Final premium | 4,763.02 | 4,856.04 |
| Adjustment | 564.41 | 657.43 |
| Outcome | complete_additional_premium | complete_additional_premium |
| F8-AUTOMATIC_GRATUITIES | none | +93.02 |
| F1-IN-9082 | +150.58 | +243.60 |

- The payload schema 0.4 lists the pay components a payload may hold. I added `automatic_gratuities` to it. The component was already in the payroll rules table and the rule.
- Tips the guest chooses to leave stay out of payroll as before. Only the automatic charge is added.

### 2026-12-03, work package 6, case W10 (piecework, tool allowances and class wording)

Cases rebuilt: all 23. W10 changes in its payload, result, documents and narrative. No rule record changed, so the rule set stays RS-R2-0024 and the other 22 cases do not move. The README of W20 was regenerated after its quality check, which it had missed in the W20 commit. Tests: 691. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W10 report no errors.

**W10, piecework and tool allowances in the register.** Five machinists (105 to 109) are paid piece rates on the defense order on 20 June and 5 December 2025 (12,220.00 in all), and thirteen machinists get a hand tool allowance of 325.00 on 17 January 2025 (4,225.00). Both are on the register as pay components. The rule PAYROLL-COMPONENT-TREATMENT includes both in payroll (Basic Manual Rule 2-B-1-g and 2-B-1-h), so the audit keeps 16,445.00 and the audited payroll rises. The cover email mentions both.

**W10, a class wording test.** The rule CLASSIFICATION-WORDING reads Machine Shop NOC (3632) for grinding. The wording names no grinding, and no more specific class exists, so grinding stays in 3632. The answer is in the trace.

| | Before | After |
| --- | --- | --- |
| Final premium | 36,824.27 | 37,349.73 |
| Deposit | 29,949.64 | 29,949.64 |
| Outcome | complete_auditor_review | complete_auditor_review |
| F1-IL-3632 | +7,369.10 | +7,944.44 |
| F8-DOUBLE_TIME | -63.27 | -63.26 |

- Abrasive blasting and its disease loading are not planted. The class table has no abrasive blasting class, and the disease loading table holds two test rows for other classes. I could not confirm a class or a loading, so I did not invent them. This is a gap and a dataset need: the bureau class for abrasive blasting and the disease loading by class.
- The disease loading rule also adds to a class rate, and the premium chain has no place for it yet. That is a second gap.

### 2026-12-03, work package 6, cases W5, W7 and W16 (general liability payroll, minimums and coverage parts)

Cases rebuilt: all 23. W5 changes in its payload, result, documents, labels, billing and policy records and narrative. W7 and W16 change only in their trace (the new subline test). The other 20 cases do not change at all: no rule record changed, so the rule set stays RS-R2-0024. Tests: 694. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W5 report no errors.

**General liability premium chain.** The chain was class premium, then the carrier minimum. It is now class premium, then the coverage parts the policy holds (GL-COVERAGE-PARTS), then the minimum. The minimum is tested twice: each subline (premises and operations, products and completed operations) against the carrier minimum of 500 (GL-PAYROLL-DEFINITION), and then the total. A subline below the minimum is raised to it. No case has a subline below 500, so the test changes no premium in W5, W7 or W16. Because the class premium rounds the combined rate once and each subline rounds its own, a raised policy can differ by one cent from twice the minimum.

**W5, general liability payroll and an additional insured charge.**

- General liability payroll excludes the premium part of overtime in every state. The four carpenters were paid double time on four checks (10,840.00, shown on the register and in the bookkeeper's email). The audit excludes half of it, 5,420.00, so class 91342 rises from 375,440.00 to 380,860.00.
- An executive officer counts at a flat amount, not at his pay. The President's 164,999.90 counts as 50,000.00, a test value in the rule parameters (`gl_flat_amount_executive_officer`). Class 91580 falls from 386,999.86 to 271,999.96. The President carries a new `gl_kind` in the case file, because the case records no officer election for general liability.
- The policy carries an additional insured endorsement for three project owners (form CG 20 26 07 04, change type `other` in the payload). The carrier charges 75.00 for each item, a test value in the table of coverage charges. The charge is 225.00, shown as a `gl_factors` step, and it is also in the deposit.

| | Before | After |
| --- | --- | --- |
| Final premium | 37,460.81 | 36,563.65 |
| Deposit | 20,710.36 | 20,935.36 |
| Adjustment | 16,750.45 | 15,628.29 |
| Outcome | complete_additional_premium | complete_additional_premium |
| F1-NY-91342 | +527.46 | +712.62 |
| F1-NY-91580 | +79.57 | -1,227.74 |

**W7 and W16.** Both run the subline minimum test, and no subline is short. The trace shows it. Officer flat amounts do not apply, because the payroll of both is not a rating basis (both are rated on sales).

- Test values: the flat amount for an officer (50,000.00), the charge for an additional insured (75.00 each) and the carrier minimum of 500.00 for each subline are values the project set. They need replacing with the carrier filing.
- The change type of the payload endorsement is `other`, because the payload schema has no value for an additional insured endorsement. This is a schema gap.
- The result has no finding for the officer flat amount. The effect is in F1.

### 2026-12-03, work package 6, what is left

Planted in work package 6: every row of the first table of the specification, and every fact of the second table except the three below. Not planted:

- W15's Texas short job through Item 3C. A short job in a fourth state needs that state's class and loss cost rows for the driver class, a wage report for the state and the carrier's rating values. The class table and loss costs hold class 7380 only for Georgia, Louisiana, Oklahoma and Texas, and the carrier (Prairie Shield) has no rows for Georgia. The rule for additions at audit is already tested by W6, which holds an unlisted state. This is a dataset need.
- W10's abrasive blasting with its disease loading. No class or loading could be confirmed, and the premium chain has no place for a disease loading yet.
- W12's construction operation without separate records. The highest rated class at the job is the class the framers already carry, so planting it changes nothing.

Planted but with a reading to confirm: the schedule credit on W15, a retrospectively rated policy, where the plan normally replaces schedule rating.

The method page and examples viewer build (`python site/build.py`). I did not open them in a browser, because none is available here, and I changed no part of the page.

### 2026-12-03, work package 6, case W18 (documentation of the possible rule)

Cases rebuilt: all 23. Only the rule set id (RS-R2-0025) changes in the results, and W18's narrative and guide gain the text below. No premium, outcome or finding changes. Tests: 694. Checks report no errors.

Decision of the project owner: the correction timing rule stays in W18 only, and W18 documents it clearly. W18's narrative and guide now have a section, "What this case illustrates", that says:

- what the rule is (NCCI Basic Manual Rule 1-F: a correction that lowers premium applies from the start of the policy; one that raises premium applies from the start in the first 120 days, from discovery until the last 90 days, and only to the renewal after that; misrepresentation and construction, oil and gas field, employee leasing and labor contracting risks are exceptions);
- that it is a possible reading, shown in W18 only: the table is `needs_licensed_confirmation`, and it is not confirmed that the rule governs a class error found at a final audit rather than a correction made during the term;
- that other cases that raise premium by reclassifying workers at audit (for example W2 and W10) are rated from the start of the policy, and would change, with lower premiums, if the licensed text confirms the reading.

The same statement is in the explanation of the rule record and in the notes of the reference table `classification_correction`.

### 2026-12-03, work package 6, case W15 (schedule credit removed, short job in Missouri under Item 3C)

Cases rebuilt: all 23. W15 changes in its payload, result, documents, labels and guide. The other 22 cases are unchanged apart from `trace` and `ruleset` (RS-R2-0026). Tests: 694. Checks: schema, cross case, catalogue and matching report no errors for all cases. The quality and payload against document checks on W15 report no errors.

Two decisions of the project owner.

**The schedule credit is removed from W15.** A retrospective rating plan normally replaces schedule rating, so the 5 percent credit did not suit W15. No case now carries a schedule credit, so SCHEDULE-RATING-AT-AUDIT and its place in the premium chain are covered by unit tests only. The credit could be moved to a guaranteed cost case later.

**W15 has a short job in Missouri, which Item 3C lists.** Two Ardmore drivers (OK07 and OK08) spent three weeks in September 2025 on a delivery job in Joplin, Missouri. A new document, the out of state delivery log, shows 120 hours in Missouri and 1,880 in Oklahoma for each, a Missouri share of 6 percent. The cover email mentions it. Item 3C of the information page and the policy record now list Missouri. The audit counts 6 percent of their pay (6,211.29) in Missouri at the Missouri rate, and the rule ADD-CLASS-OR-STATE-AT-AUDIT allows the state because Item 3C lists it. The rule now runs, with its trace, for any state that Item 3C lists and the payroll shows. Until now it ran only for states that were not listed, as in W6 (Tennessee, held).

| | Before (this morning's commit) | After |
| --- | --- | --- |
| Final premium | 27,386.47 | 28,787.73 |
| Deposit | 25,387.93 | 26,690.46 |
| Outcome | complete_additional_premium | complete_additional_premium |
| Schedule credit step | -1,405.68 | none |
| F1-MO-7380 | none | +217.54 |
| F1-OK-7380 | +125.81 | -96.10 |
| F5-V1 | +344.42 | +362.22 |
| F8-OT | -509.30 | -535.56 |
| F8-GROUP_INSURANCE | -81.53 | -85.72 |

- Without the two changes of work package 6 on this case (the hauler and the schedule credit), the premium was 28,429.92. The schedule credit is gone, the hauler's payroll stays, and Missouri adds a small amount.
- Class 7380, drivers, is added to the Missouri class table and loss costs, with approximate values (2.80 and 2.716 per 100, loss costs near published levels). This is a dataset need: replace them with the bureau filing.
- The expense constant is not changed by Missouri. The constant counts the states in Item 3A at inception only.
- The wage reports are unchanged. Wages are reported to the state where the work is localized, which is Oklahoma, so a short job elsewhere does not create a Missouri wage report.
- Both the schedule credit and the Texas short job from the first plan are settled: the credit is removed, and the short job is planted in Missouri instead of Texas, because Texas is already in Item 3A.

### 2026-12-03, work package 6, closing note

The entry "what is left" above is replaced by this one. Work package 6 is complete except for two items that were not planted: W10's abrasive blasting with its disease loading (no class or loading could be confirmed, and the premium chain has no place for a disease loading), and W12's construction operation without separate records (it would change nothing, because the highest rated class at the job is the class the framers already carry). W15's short job is planted, in Missouri. The correction timing rule is documented as a possible reading shown in W18 only.

### 2026-12-03, Stage 2 of the payload engine: facts the rules read are in the payload

Cases rebuilt: all 23. No premium, outcome, finding id or finding amount changes in any case. What changes is the payload (new fields), the labels of three document types, and the payload paths and counts that results cite. Tests: 755 (61 new, in `tests/contract/test_payload_facts.py`).

Result changes, all in references and counts and none in money:

- `date_check.counts.used` and `date_check.split` change in W4, W12, W13, W14 and W20, because pay rows are now cut at more dates, so more payload values are used.
- `cited_facts` of findings and `ledger.by_finding[].fields` change in W4, W12, W20 and others, because they point to payload rows that are now smaller or numbered differently. For example a W20 overtime finding cited one quarterly amount of 175.50 and now cites one monthly amount of 58.50.
- The rule set id is unchanged. No rule record or reference table changed.

**Fields now filled** (the specification's table E1 lists each with its source):

- policy.carrier, audit_workflow.completed_on and dispute_date;
- pay rows cut at the dates the payload names (endorsement dates, job log weeks, the day after an officer's exclusion ends, the first day of each month a monthly report covers);
- workers[].location_id, duties[], work_locations[], and class_assignments[] with hours, miles and share by class or by state;
- payees_1099[].state_split[], pay_components[].in_payroll_records, leased_labor pay and bill rates and invoice hours and wages;
- contract_vehicles[], operations.mercantile_receipts[], gl.sales_ledger[] and gl.subcontract_cost[].work_performed;
- policy.endorsements[].waiver_type, classes and count, and records.entities_in_records[].acquired_on.

Most of these fields were already in payload schema 0.4 from work package 3 and had never been filled. The new schema fields are `carrier`, `completed_on`, `dispute_date`, `location_id`, `duties`, `work_locations`, `miles`, `state_split`, `in_payroll_records`, `coverage_shown`, and the leased labor and endorsement detail fields. Three document renderers (the hours by location, dispatch summary and the task time report already had labels) now label their cells, so the payload can cite them.

**Evidence that was already printed in a document.** For each fact I cited a cell or paragraph of a document the case already had. I added no document. A fact whose value is a normalized category (for example the activity `own_maintenance`) is a derived value, cites the paragraph it comes from, and carries the formula.

**Not done, and why**

- W7's sales ledger: its documents give quarterly totals only, so the audited sales cannot be rebuilt from the payload.
- The class of work and dated payments of a 1099 payee (W1, W6, W22): not added yet.
- Hire and termination dates and the owner type of an officer: no rule reads the first, and the second is derived from `officers[].entity_type`.
- The tolerance: every case uses the default of 500.00 in the reference table, so it is not a payload field.

**Rounding by design.** Shares from hours or miles are written to two decimals. A record prints whole miles, so a share calculated from the printed numbers differs from the exact 0.55 by about one part in ten thousand. Two decimals give back the share the case was built with.

### 2026-12-03, Stage 4 of the payload engine: the milestone

Cases rebuilt: all 23 (W1 to W23). No premium, outcome, finding id or finding amount change in any expected result. Old and new final premium are equal in every case, for example W1 65,023.42, W15 28,787.73, W18 3,777.00 and W20 4,856.04. Only the payloads change (new fields, and entries that now add up to the printed pay), the labels of the payroll registers and the monthly reports, and the citations of W18's two findings.

**What was built.** An engine that reads a payload and the reference pack and produces an audit result (`tools/engine/`, `tools/run_engine.py`), a comparison with the answer key (`tools/compare_to_key.py`, part of `tools/run_checks.py`), a batch run with the answer sheets (`tools/engine_batch.py --hitl --table`), a guard that stops the engine from reading anything else in a case, and an Engine result tab on the method page. Each case now has `engine/result.json` (and `engine/hitl_result.json` where it has an answer sheet). The rule modules take `m` from `tools/money.py`, so they no longer need reportlab.

**Result of the comparison.** All 23 cases reproduce the key's final premium, outcome, finding ids and amounts, checks and review items from the payload. Nineteen have no difference. The other four have differences that are listed with a reason in `tools/engine/accepted/`:

| Case | Key and engine final premium | Difference and reason |
| --- | --- | --- |
| W4 | 51,364.63 and 51,364.63 | Three reclassification findings differ in amount, because the key sizes them on pay that still holds the double time half that the audit removes in another finding (a key defect, proposed for the next package). The register prints overtime of two apprentices inside regular hours, which the key records as a gap that needs a request. The engine cannot see it from run totals |
| W7 | 2,543.88 and 2,543.88 | The Q3 and Q4 sales tax returns were never sent. The key audits the full year from its own record, the engine holds the exposure at the estimate |
| W13 | 15,708.62 and 15,715.44 | The acquired company's second quarter comes as a quarterly summary with no check dates. The engine splits it at the endorsement date by days, as decided. The key splits it by the check dates of its own record |
| W18 | 3,777.00 and 3,777.00 | The key has the finding F3 for two field technicians in class 5191. No rule maps duties to a class, so the engine raises a review item, as decided. The outcome becomes an auditor review |

**Rule set profile.** The principal business test (W2), the refund deadline (W3, W16) and the timing of classification corrections (W18) are chosen by a profile file in the case folder, and the result header records the profile.

**Payload fields added or changed.**

- `pay_components[].hours`, `hours`-labelled register cells, `billing.interim_adjustments[].reported_payroll[]`, `officers[].election_expires`, `policy.stop_gap_estimates[]`, `payees_1099[].payments[]`, endorsement `class_from` and `class_to`, `duties.activity` for W2's technician, and `exception_support` and `division_support` for W18's technicians.
- A pay entry split among classes now adds up to the pay the record prints: the last class takes the rounding remainder.
- A quarterly summary entry now covers the quarter it is printed for, not the span of check dates the case's own record holds.

**Findings about the key.** W4's reclassification amounts include double time pay that another finding removes (see the table). The key's F2-941 note says that line 5c exceeds the register in every quarter, which is wrong for W17's first quarter 2026. Neither is changed here.

**Not done.** W10's classification wording test runs in the key only. The engine does not run the dual wage check. Four rules the engine needs as records (division of payroll, the standard exception for clerical staff with field duties, a failed exception with no governing class, and duties to class) exist only as engine functions and have no rule records yet.

**Tests.** 890 pass (135 new, in `tests/engine/`): the guard, the comparison with the key for every case, the answer sheets through the engine, and the engine routes for contractors, classification and general liability.

### 2026-12-03, engine follow-up: the W4 amounts and the rules behind four classification behaviors

Cases rebuilt: all 23 (W1 to W23). Only W4's result changes, as listed. No premium, outcome or finding id changes in any case.

**W4, the key.** The key sized three reclassification findings on the worker's gross pay less one third of overtime. That amount kept the double time half that another finding (F8-DOUBLE_TIME) already removes. The key now removes it too, so each finding moves the payroll the audit holds. The engine already did this, so six of W4's eight accepted differences are gone (two remain: the request for a register that shows overtime by employee, and the completeness check that follows from it).

| Finding | Exposure change before | after | Premium change before | after |
| --- | --- | --- | --- | --- |
| F3-1101 | 5,811.10 | 5,746.30 | 40.65 | 40.20 |
| F4-1102 | 35,047.20 | 34,672.80 | 245.18 | 242.56 |
| F3-1103 | 6,393.40 | 6,323.80 | -44.72 | -44.23 |

The final premium stays 51,364.63. Three premium steps move by the same amounts and the last step absorbs the difference, so the steps still add to the final premium.

**Rules behind the engine's classification behaviors.** Two new rule records (now 100) replace engine code. Both are drafts. Their authority is the primer and the coverage matrix, and the manual text needs licensed confirmation.

| Behavior in the engine | Now |
| --- | --- |
| Pay divided by hours for a worker reported in several classes, and all pay to the highest rated class where no records divide the hours | DIVISION-OF-PAYROLL |
| A standard exception class (clerical) that does not hold for a worker with field duties or no separate work area, and the worker then takes the governing class | STANDARD-EXCEPTION-FIELD-DUTIES |
| No governing class exists, so the worker keeps the reported class and a review item is raised | The same rule and GOVERNING-CLASS-ASSIGNMENT, through one shared function, with the same review item as before |
| Which rule reads which duty (aviation, own maintenance, draftsman, miscellaneous employee) | The sets of duties now live in the rules that read them (`tools/builder/rules_class.py`), and the engine imports them |

The engine result is unchanged in every case: 23 of 23 with no open difference. The new rules appear in the trace of W1, W4 and W18. Each has ten unit tests.

**Tests.** 910 pass (20 new).

### 2026-12-03, the matching steps in the pipeline: an end-to-end run on the 24 inputs

Cases rebuilt: none. The expected MDM responses of W1, W2, W3, W8, W9, W13, W14, W16 and W24 and the expected party intelligence results of W2, W3, W13 and W16 are regenerated, as listed below. No premium, outcome, finding or flag changes.

**What was built.** `tools/run_pipeline.py` runs, for each of the 23 audits and the application, the audit engine, the MDM request, the matching service and party intelligence, and compares each step with the expected file (`tools/compare_matching.py`). The run is part of `tools/run_checks.py`. `docs/end-to-end-run.md` records the result: 24 items, no open difference.

- **Matching service** (`tools/engine/mdm_service.py`). It answers a request from the party master. Of each group of related parties it reads the members only. The key's expected response is now made by the same service, so the two cannot differ.
- **Party intelligence** (`tools/engine/party_intelligence.py`). It decides each pattern from the relationships and dated facts in the response, the roles and trigger in the request, the audit result and the flags raised before. It opens no file. The decision for each pair is in the module text. The flag number is made from the pattern and the master ids of the parties, so the same pattern between the same parties has the same number in every case. The numbers of the key (FL-0001 and so on) are not compared.
- **Key side.** `tools/matching_response.py` still reads the pattern, action, reason and chain that the master stores with each group. Those are the expected answers.

**Changes to the data the service answers from.**

| Change | Why |
| --- | --- |
| The master gives four parties dated events: the cancellation and dissolution of Cactus Corner Market, the formation of Cactus Corner Grocery, the start of Commonwealth Office Solutions' policy and the formation of Commonwealth Office Partners | The chain of events of a successor is built from dated facts, and the master was the only place that held them (as part of the expected answer) |
| The response has a new relationship signal, `ownership`, from the registry or the audit records, and the name similarity signal appears for any two parties whose names share their first two words | A holding company is decided from ownership, and a family business is not told apart from a successor by the type of its group any more. The expected responses of W1, W2, W3, W13, W14 and W16 gain these entries, and the positions that a flag's `based_on` points to move |
| The response has optional `events` on a party and `carrier_book.insured` on a party found beyond the request | Party intelligence needs the dated facts and needs to know whether the carrier insures a party. Both fields are in `schemas/mdm.response.v0.3.schema.json` |

**Guards and tests.** `tools/engine/guard.py` gains a guard that forbids party intelligence from opening the party master or any file of a case. `tests/engine/test_matching_engine.py` (18 tests) checks that the response does not change when the stored patterns are overwritten, that neither module reads a pattern from a group, that party intelligence runs with every file closed, one test for each decision, and that the pipeline matches the key on the 24 inputs. 930 tests pass.

**Decisions played by a rule.** A flag raised before carries the decision taken on it. The pipeline plays that decision: confirmed for a high severity flag, noted for any other. It stands in for the person and adds no fact.

### 2026-12-04, demonstration phase 1: the server, the runs and the actions

Branch `release-2-demo`. Cases rebuilt: none. No result, premium or finding changes.

**What was built.** A server (`python tools/demo/serve.py`, FastAPI, files only) that serves the case library read-only and runs each step of the pipeline on request: the audit engine, the answer sheet of decisions, and the MDM request, matching service and party intelligence. A bare screen (`tools/demo/static/`) drives every step and shows each output as it is. The case explorer of phase 2 replaces it.

- **Runs.** A run is a folder, `runs/<case>/`, with a copy of the payload and what each step wrote. A reset deletes the folder. The library is never written.
- **Answer key.** No endpoint returns it, or a comparison with it, until the presenter reveals it for that run. The engine's run folder holds the payload and the case's profile, and nothing else.
- **Answer sheet.** Decisions apply all at once or one at a time. The key's result after the decisions is written once by `python tools/demo/prepare.py` (`cases/<folder>/expected/after_hitl/result.json`, seven cases), so the comparison after the decisions is instant.
- **MDM.** The carrier's memory of earlier matches and flags is made from the matching steps run on the stored results of the items received earlier. The same code makes it as in `tools/run_pipeline.py`, which was split into `match_item` and `memory_before`.
- **Upload.** A payload file is checked against the payload schema and runs through the same steps. It has no key and no answer sheet. Documents cannot be uploaded.
- **W24.** It appears as an application with the matching steps only.

**Accepted differences now have a kind.** Each note in `tools/engine/accepted/` says `input_gap` (W4, W7: the payload lacks a fact the key had), `design_choice` (W13, W18: the engine and the key follow different rules by design) or `key_limitation` (W17, after the decisions only: the engine drops the request for dated records once an auditor assigns the crew list its period, and the key's request is written with the case and is not recomputed). The comparison returns the kind with the reason.

**Changes to existing tools.** `tools/run_engine.py` takes `--labels` and translates an answer sheet only when it has labels. `tools/compare_to_key.py` has `compare_paths`, which compares two result files. `tools/compare_matching.py` accepts the key's files and the audit's rows as arguments.

**Tests.** `tests/demo/` (23 tests) runs a real server on a free port: the library, the hidden key, the order of steps, the answer sheet for each of the seven cases against the key after the same decisions, matching, reset, and upload.

### 2026-12-04, demonstration phase 2: the case explorer

Branch `release-2-demo`. Cases rebuilt: none. No result, premium or finding changes.

**What was built.** The page at `tools/demo/static/` is now a case explorer. It lists the 23 audits and the application along the top, shows the steps of the pipeline for the chosen case with a button on each, and draws every tab from the JSON the server returns. Nothing is written into the page. The look and the payload form and result view come from the examples viewer (`site/viewer_template.html`), ported into `static/js/render.js` so they read the payload and result files directly.

| Tab | What it shows |
| --- | --- |
| Documents | The documents received, with their type, form and page count, and how many payload values cite each one. Each opens from the library |
| Input payload | The payload as a form, or every field of it as a tree that opens a branch when you select it. The application opens as the tree |
| Engine output | The result the engine wrote, drawn as the examples viewer draws a result, with the rules that ran, in order, the profile and the decisions applied |
| After decisions | The result after the answer sheet, once it is applied |
| Matching | The request, the response and the patterns, as data. The full view is phase 4 |
| Answer key, Compare | Present only after the presenter reveals the key. The key is drawn by the same renderer from the key's own file |

**Information popups.** Each field label has an information button. The definition comes from the field guide where one exists, then from the description in the payload or result schema, and the popup also lists the rules that read the field, from the inputs the rule records declare (`tools/demo/definitions.py`, served at `/api/definitions`). The payload tab says how many kinds of value in the case have a definition: across the 23 audits, 174 of 188 kinds have one and 7 more show only the rules that read them. Seven kinds have neither: `officers[].entity_type`, `policy.endorsements[].waiver_type`, `prior_audit.exposure[].basis`, `records.received[].legibility`, `subcontractors[].coverage[].coverage_type`, `workers[].overtime[].record_basis` and `workers[].work_locations[].kind`. They need a description in the schema.

**Trace of a value.** Selecting a value opens its origin: as printed, the value, confidence, the period it is valid for and why, the document, page, box, sheet and cell, the formula of a derived value, every part of a summed value, a link that opens the document at the page, and the same definition as the popup. A payload with no documents loaded says so.

**Tests.** `tests/demo/render_check.mjs` renders the payload form, the tree, 400 origins, the document list and the engine and key results of all 23 audits in node. `tests/demo/ui_check.mjs` runs the page script against a live server with a small stand-in for the page, and drives case loading, the steps, the reveal, the comparison, the answer sheet, the application and reset. A browser is not part of the tests, so layout and the look are not checked. 27 tests in `tests/demo/` pass.

### 2026-12-04, demonstration phase 2 follow-up: the hollow sparkle

Branch `release-2-demo`. No result, premium or finding changes.

- **Sparkle for a decided value.** A value extracted from a document keeps its filled sparkle. After an auditor's decision gives a value its period, or supplies the value, the sparkle is hollow, the box has a dashed border, and the origin popup says "Extracted from a document, then decided by an auditor". The payload tab offers "As received" and "After the auditor's decisions" once decisions are applied. The second view comes from `/api/runs/<case>/payload/effective`, which applies the decisions in memory as the engine does. The payload file in the run does not change. W17 has six such values (the period of the crew list, and four casual labor amounts). A confirmation, as in W2, changes no value.
- **Payload form.** The records received table has the period each record covers. A line under the form names the sections it does not lay out (casual labor, for one), which the All fields view shows.
- **Tests.** 28 in `tests/demo/`.

### 2026-12-04, demonstration phase 3: the document viewer

Branch `release-2-demo`. No result, premium or finding changes.

**What was built.** A value read from a document opens in a new tab at the place it was read from (`tools/demo/static/viewer.html`, `js/viewer.js`). The origin popup of a value, each part of a summed value, and the Documents tab link to it.

| Document | What the viewer shows |
| --- | --- |
| PDF, scanned or faxed PDF | The page as an image, with the cited box outlined, page controls and zoom. A citation with a page and no box shows the page. A page that is cited with no position at all opens at page 1 |
| Spreadsheet or CSV file | A grid of the title and header rows and the rows around each cited cell, with the cells marked and the omitted rows counted. A button shows the whole sheet. A summed value marks every cell it was added from |
| Phone photo | The photo with the cited box, in pixels of the photo, scaled to the size shown |
| Word file, email | The text. The headers and attachments of an email are listed |
| Attachment of an email | Taken out of the email and shown as the document it is, as the labels list it |

The server draws a PDF page with `pdftoppm` once and keeps it in `.demo_cache/`, which git ignores.

**Citations all resolve.** A test checks every place that a payload value of the 23 audits says it was read from. All 2,253 cited PDF boxes lie inside their pages. All 22,571 sheet and CSV cells that carry the printed text hold that text. 2,291 cited cells have no printed text recorded, so only their existence is checked. 12 boxes are on photos. 11 values cite a Word file with no position, so they open the document as text.

**Tests.** `tests/demo/test_documents.py` (9 tests, including the citation check), `viewer_check.mjs` (the address parameters, the place of a box, the grid, the text view) and one more step in `ui_check.mjs` that opens the origin of a W1 value and finds the link to the viewer at its cell.

### 2026-12-04, the comparison counts the rules that ran

Branch `release-2-demo`. Cases rebuilt: none. No premium, outcome, finding or key change.

**Why.** W1's comparison showed no difference, yet the key's trace has 46 rules and the engine's 45. The comparison left the trace out, so a rule that ran in one route and wrote nothing could not show. It was a gap in the comparison and in the engine. The comparison now includes which rules ran and how often, and the demonstration's Compare tab says how many ran in each route.

**What it found.** Six cases ran different sets of rules.

| Case | Rule | In the key only, or the engine only | Resolution |
| --- | --- | --- | --- |
| W1, W12 | VERIFICATION-940-943 | Key only | Engine gap, fixed. The engine now reconciles each Form 940 in the payload with the pay of the same entity in the same year. The totals agree to the cent in both cases. The key's own check compared a total with itself |
| W19 | APPEAL-AND-REAUDIT-WINDOWS | Key only | Engine gap, fixed. The engine runs it on a revised audit from the dispute date in the payload |
| W1 | MULTIPLE-BASIC-CLASSES | Key only | Not fixed. The payload does not say what class each insured subcontractor's work is in. Accepted, input gap |
| W10 | CLASSIFICATION-WORDING | Key only | Not fixed. The payload does not hold the activity the employer describes. Accepted, input gap |
| W1, W18 | STANDARD-EXCEPTION-FIELD-DUTIES | Engine only | By design. The engine decides the class from the payload with the rule. The key holds the class in the case plan. Accepted, design choice |
| W4 | DIVISION-OF-PAYROLL | Engine only | By design, as above. Accepted, design choice |

**Rule explanations in the demonstration.** Each rule in "Rules that ran" has an information button. It opens the rule record (what it does, where it comes from, what it reads, the version, the unit tests) and what the rule did in this result: the version chosen and why, the facts it read with their documents, the reference rows it read and what it wrote. The same button is on the outcome, on each premium step (with its input, factor and output), on each check (with the facts it read), on the rules behind each finding and on a review item. Engine output, After decisions and Answer key each have "As a form" and "All fields". The engine output ends with a link to a page on how the engine works (`docs/engine-architecture.md`). Documentation pages are drawn from the Markdown files, the 100 rule records and the 42 reference table descriptions at `/docs.html`.

**Tests.** 41 in `tests/demo/`, including a render of the rule explanation for every rule in every trace of the 23 results, and a check that the Markdown reader draws every table of four documents.

### 2026-12-04, demonstration: a failed request is shown

Cases rebuilt: none. Result changes: none.

A server started before the rule and documentation routes were added returned "not found" for them. The rule button then showed only its tooltip and the documentation page stayed on "Loading." Both now show the error and say to restart the server. The fix is in `tools/demo/static/app.js` and `tools/demo/static/js/docs.js`. A fresh server returns every rule, page and table.

### 2026-12-04, demonstration phase 4: the review panel and the matching panel

Cases rebuilt: none. Result changes: none.

**Review panel.** A Review tab lists each review item of the audit with who confirms it, the rule behind it and its status. An open item shows a form with the decisions the item allows: a period for an undated record, which of two statements is right for a conflict, or a confirmation. The presenter gives who decided, the date and a reason, and applies one decision at a time. Where the case has an answer sheet, each open item shows what the sheet says and a button that uses it. A decision can be taken back, and each decision runs the engine again with every decision taken so far. The panel shows the effect: outcome, final premium, findings, records requests and items still open, before and after. An uploaded payload has no sheet, so its items are decided by hand. The server refuses a decision the item does not allow, such as a conflict ruling on an undated record, and a period that ends before it starts. The Compare tab says when a run's decisions are not the answer sheet's, because the key after the decisions assumes the sheet.

**Ladder buttons.** "Apply next" and "Apply all" take the next undecided sheet decision, or every one, and skip an item that was decided by hand. A new button, "Review", opens the panel.

**Matching panel.** Four views: who is who (each party sent, the master record answered, status, match basis, officers), relationships (stated in the documents, found by the service, parties kept apart), patterns (each flag with its action, the sequence of events and the relationships it rests on) and the three files. With the key revealed each party, relationship and flag says whether the key has it. Flags are matched to the key by pattern and parties, because the key numbers its flags differently.

**Interface.** `GET /api/runs/{id}/review`, `POST /api/runs/{id}/hitl/decide`, `POST /api/runs/{id}/hitl/undo`, `POST /api/runs/{id}/hitl/sheet`. The comparison of the state after decisions adds `follows_sheet`.

**Not in this phase.** The reviewer's decision on a flag is still played by a rule (high severity confirmed, others noted). The matching view does not yet link an evidence path to the value in the documents.

**Tests.** `tests/demo/test_review.py` (7), and the render and page-script checks now draw the review and matching panels for all 23 cases, with and without the key.

### 2026-12-04, demonstration phase 5: documentation, the method page and the field definitions

Cases rebuilt: none. Result changes: none.

**Method page.** Reviewed against what was built. Changed: the payload version in the contracts table (0.3 to 0.4) and the result version (0.2 to 0.3, in the table and the sequence diagram); the MDM request is now said to be built from the payload alone; a row for the review decisions (`hitl.decisions` 0.1) joins the contracts; the architecture caption says neither later step changes the audit result. A new section, "The audit engine", says what the engine reads, the order of a run, what a rule is, how a person reviews, and what it does not do. It names no tool or file. The other sections describe the audit method and are unchanged.

**Narrative stays in one place.** The method page's narrative stays in `site/site.js`, where its figures and its case-driven tables are built. It is not copied into Markdown. The demonstration server shows the built page at `/method` and the examples viewer at `/examples`, and the documentation page links to both, so nothing is written twice. `prepare.py` builds them into `dist/`.

**Documentation.** New page `docs/demonstration.md` (start, steps, tabs, a session, guarantees), listed first in the documentation. The main page header links to the documentation, the method page and the examples viewer.

**Definitions.** The seven kinds of value that had no definition now have one in the field guide (`site/knowledge.json`, ids ending in a): legibility, entity type of an officer's company, type of coverage on a certificate, basis of a prior audit exposure, record basis of an overtime figure, kind of work location, and waiver of subrogation type. Two of them (legibility and entity type) say plainly that no rule reads the value today. Every kind of value in the 23 payloads now has a definition, and a test fails if one does not.

**Tests.** `tests/demo` has 50: the routes for the method page, the examples viewer and the new page; the definition coverage over all 23 payloads; and a check that draws every section and example view of the method page (110 views) with a stand-in for the page. None of these checks layout.

### 2026-12-04, demonstration phase 6: a container image and one command to start

Cases rebuilt: none. Result changes: none.

- `tools/demo/start.sh` starts the demonstration with one command. It uses podman or docker, builds the image the first time and runs it on 127.0.0.1:8080. With neither, or with `NO_CONTAINER=1`, it installs `requirements-demo.txt`, runs `prepare.py` and uses the local Python. `PORT` and `REBUILD=1` are options.
- `Containerfile` (Python 3.13 slim with poppler) holds the library, the engine and the built method page, runs as a user without privileges, and writes runs and page images under `/data`, which is scratch space. Stopping the container deletes every run. `requirements-demo.txt` lists what the server and the engine need. The image is 495 MB.
- Checked by building the image and running a full path in it: audit, all decisions from the answer sheet, matching, reveal, and both comparisons with no open difference, plus a document page, the method page and the documentation.
- `README.md` has a section for running the demonstration, and its schema versions are current. `docs/demonstration.md` has the same instructions.
- The main page header is now two rows. The second holds View documentation, View method page, Load a payload file and Reset all runs. The examples viewer is no longer linked or served by the demonstration, because each case already shows its payload, result and matching in the explorer. `site/build.py` still builds it as a standalone file.

### 2026-12-04, the repository is renamed

The GitHub repository `premium-audit-cases` is now `premium-audit` and stays public. GitHub redirects the old address. The local remote, the README, the suite name in `cases/manifest.json` and one line of the enhancement specification use the new name. No case or result changed.

## Release 2, new cases (work package 7)

### 2026-12-04, case W30: a Louisiana carpentry contractor and a late notice

Cases rebuilt: W30 only (new). Result changes: none to W1 to W23. W30: final premium 29,175.52, deposit 19,037.82, additional premium 10,137.70, outcome complete with additional premium, collectability refund only.

W30 is the first case to exercise the audit clock. Teche Valley Carpentry, Inc. (Lafayette, class 5403 and 8810, policy 1 July 2025 to 1 July 2026) grew well beyond its estimate (F1, with the overtime premium excluded under F8). The audit was completed on 3 August 2026. Louisiana allows 90 days to send the notice, so the deadline was 1 November 2026. The carrier's workflow log shows the notice sent on 1 December 2026, 120 days after the audit. The result's new `collectability` section records the deadlines, `notice_given: false` and `collectable: refund_only`.

Changes this needed:
- **Reference pack.** Louisiana class 5403 (Carpentry NOC) and its loss costs for both editions, added through `tools/build_reference_pack.py`. They carry the same confirmation flags as the other approximations.
- **Parties.** ORG-0092 Teche Valley Carpentry, Inc., PER-0082 (President) and PER-0083 (office manager).
- **The answer key.** The audit clock rule now runs when the case's workflow records a notice. The result carries `collectability`. The notice is a record in the carrier's workflow extract (`NTC`) and a payload fact (`audit_workflow.notice`), dated as of the day it was sent.
- **The engine.** It reads `audit_workflow.notice` from the payload and runs the same rule. The comparison with the key now compares the `collectability` section.
- **The demonstration.** It lists every case in case order, so W30 appears between W24 and the next case with no change to the page. Tests that counted 23 or 24 inputs now count the cases in the folder.

Checks: quality check, provenance check and the document check on W30 have no errors. The engine equals the key with no accepted difference. `run_checks`, the pipeline and 985 tests pass.

### 2026-12-04, case W29: a New Jersey electrical contractor and the wage credit

Cases rebuilt: W29 (new). Result changes: none to W1 to W23 and W30. W29: final premium 11,772.83, deposit 9,585.07, additional premium 2,187.76, outcome complete with additional premium, construction classification premium credit of 4 percent on the electrical class.

Meadowlands Electrical Services, Inc. (Hackensack, classes 5190 and 8810, a six-month policy from 1 January to 1 July 2026, because a policy that runs the whole of 2026 cannot be audited by the date of this suite) takes part in the New Jersey construction classification premium adjustment program. Its electrical crew paid an average hourly wage of 41.60, above the 2026 qualifying wage of $38.00, so the credit of the $41 band applies to the manual premium of the class.

Changes this needed:
- **Reference pack.** New Jersey class 5190 and its rates for both years, added through `tools/build_reference_pack.py`.
- **Payload.** `policy.wage_credit_program` (`CCPAP` or `PCCPAP`) says that the policy takes part in a program. It comes from the policy system record. Schema 0.4 gains the field and nothing else changes.
- **The answer key and the engine.** The rule `CONSTRUCTION-WAGE-CREDIT` runs in the premium chain after the experience modification and before the standard premium, with the other charges, for a policy that takes part. Both routes work out the hours worked in each class from the payroll register (`workers[*].pay_components[*].hours` in the payload) and give the rule the class payroll, the hours and the manual premium. The overtime premium is already out of the payroll in a state that excludes it, so none is left for the rule to take out of the wage.
- **The rule record.** Its sequence is 23 (was 100), which is where the project places the credit in the chain, and its input path is the hours of the pay entries. The record's history says so.
- **Tests.** The tests that count the cases in the folder pass unchanged.

Checks: quality check, provenance check and document check on W29 have no errors, the engine equals the key with no accepted difference, and the pipeline shows no open difference.

### 2026-12-04, case W25: a Tennessee sign maker and an audit period of whole months

Cases rebuilt: W25 (new). Result changes: none to the other cases. W25: final premium 15,506.05, deposit 11,564.57, additional premium 3,941.48, outcome complete with additional premium, audit period 1 March 2025 to 28 February 2026.

Cumberland Sign & Graphics, Inc. (Murfreesboro, a shop class and a clerical class, policy 16 March 2025 to 16 March 2026) keeps its payroll by calendar month, so the carrier set the audit period to the months it touches. The rule for the audit period accepts it because both ends are 15 days from the policy period, inside the 30 day tolerance. The register covers February 2025 to April 2026 and the 941s and wage reports cover five quarters, so the date check sets aside the checks outside the audit period and splits the quarterly records that cross it.

Changes this needed:
- **Reference pack.** Test class 99020, Sign Manufacturing and Installation Shop, with Tennessee rates for the three editions, labelled `design_decision` like the W9 test class. The bureau class for a sign shop was not confirmed. The generator keeps a note for each test class, so W9's rows are unchanged.
- **Payload.** `policy.audit_period` (already in schema 0.4) is filled from the carrier's workflow record (`AP`), dated as of the day it was set.
- **The answer key and the engine.** The audit period replaces the policy period for every fact the rules read. The answer key's truth, the date check and the engine's payload reader take it from the case or the payload, and the rule `AUDIT-PERIOD` runs in the check stage and leaves the period it accepted in the trace. The comparison with the key now compares the audit period.
- **Tests.** Unchanged.

Checks: the quality check on W25 has no errors, with two OCR warnings on the faxed copy of a wage report. The provenance check has no errors. The engine equals the key with no accepted difference, and the pipeline shows no open difference.

### 2026-12-04, case W28: a Pennsylvania mechanical contractor cancelled after a month

Cases rebuilt: W28 (new). Result changes: none to the other cases. W28: final premium 1,922.06, deposit 14,335.99, return premium credited 13,118.41, adjustment 704.48, outcome complete with auditor review. One answer sheet decision (the short-rate review item). Construction classification credit 13 percent of the class manual premium.

Keystone Mechanical Services, Inc. (Norristown, classes 5537 and 0953, policy 1 October 2026 to 1 October 2027) cancelled on 1 November 2026 and was audited at cancellation, as decision D1 of the specification asks for a Pennsylvania policy, because the Pennsylvania credit table starts on 1 October 2026 and no policy that starts then can be audited at term. The audit covers 1 to 31 October. The crew's average hourly wage falls in the $43.60 band of the Pennsylvania construction classification premium credit program. A workplace safety committee certificate covers the audited period, so the credit stands. The insured cancelled and the policy has no pro rata endorsement, so the cancellation is short rate, and the state's short-rate table is not loaded, so the audit raises a review item.

Changes this needed:
- **Reference pack.** Pennsylvania class 5537 and its rates for both editions.
- **Payload.** `policy.premium_credits` (type and state from the policy system, the dates the certificate covers cited to the certificate) and `policy.audit_period` for the days the policy ran. Schema 0.4 is unchanged for these. The result schema 0.3 gains an optional `cancellation` section (state, reason, method, table, expense constant minimum, fee limit).
- **The answer key and the engine.** The audit period of a cancelled policy ends the day before the cancellation, and the rule for the audit period reads that day as the end of the policy. The estimate for the whole term is cut to the days the policy ran. The deposit is the premium on the estimate for the whole term, and the return premium credited at cancellation is the interim billing, as for a cancelled policy that sent no records, now for an audited one too. The rules `CANCELLATION-METHOD` and `PREMIUM-CREDIT-VERIFICATION` run, the second as a charge in the premium chain after the experience modification (sequence 26, was 110, with the record's history saying so). A review item of the cancellation rule sends the audit to an auditor. The comparison with the key now compares the cancellation section.
- **The wage credit.** An estimate earns no credit. A premium that is sized for a finding keeps the average hourly wage the audit found.
- **Quality check.** The date check accepts the scheduled end of a cancelled policy on the information page.
- **Tests.** The tests that name the cases with an answer sheet now read them from the folder.

W28 has no 941 and no state wage report, because the fourth quarter return is not due until the end of January 2027. The payroll register and the payroll service's summary are its payroll records.

Also for W28: the check for documents that carry a date after today now uses 2 December 2026, the date of the newest audit (it was 15 November 2026), and ignores a policy's scheduled end date, as for a policy cancelled in its term. The audit request of a cancelled policy that has an audit period names the days the policy ran. Every older case was rebuilt in a scratch copy and compared with the committed one: payload, premium, outcome, findings and every other part of the result are identical. The stored answer-sheet results and engine results of the older cases carry a new rule set fingerprint, because two rule records changed, and nothing else.

### 2026-12-04, W28 corrected: the claimed credit is in the premium

The first W28 build verified a safety committee credit that the premium never carried, so a credit that stands changed nothing and a credit that lapsed would have added a charge for a credit never given. The premium chain now applies each credit the policy claims (the percent the filing sets, on the manual premium) before the rule `PREMIUM-CREDIT-VERIFICATION` checks it, so the deposit carries it and the rule reverses it where the certificate does not cover the audited period. W28 now shows a 5 percent credit step: final premium 1,814.90 (was 1,922.06), deposit 13,637.78, return premium credited 12,479.50, adjustment 656.62. No other case claims a credit that needs proof.

### 2026-12-04, case W33: a Florida taxicab company

Cases rebuilt: W33 (new). Result changes: none to the other cases. W33: final premium 46,087.78, deposit 39,130.62, additional premium 6,957.16, outcome complete with additional premium, 5.7151 vehicle years counted at the state payroll per vehicle, and a drug-free workplace credit reversed.

Gulf Breeze Taxi & Shuttle, Inc. (Fort Myers, classes 7370 and 8810, a six-month policy from 1 January to 1 July 2026, so that the Florida payroll per vehicle in force from 1 January 2026 applies and the audit can be done) has twelve cabs that its drivers lease. Florida sets $101,000 of payroll for each vehicle for a year, and the cab fleet schedule gives the days each cab was in service, which the audit turns into vehicle years. The policy claims the drug-free workplace credit, and the certificate lapsed on 31 March 2026, before the end of the audited period.

Changes this needed:
- **Reference pack.** Florida class 7370 and its rates for both years.
- **Payload.** `exposure_units` (already in schema 0.4): the unit is a vehicle and the count is the vehicle years, a derived value that cites the days printed for each cab on the fleet schedule.
- **The answer key and the engine.** Both read the count and give it to the rule `NON-PAYROLL-BASIS`, which adds the state's payroll for each vehicle year to the class, run quietly while the exposure is built and again with its trace in the exposure adjustment stage. The payroll per vehicle is for a year and the count is in years, so a part year needs no change to the rule.
- **The premium chain.** Both credit steps show: the credit the policy claims (5 percent of the manual premium, in the deposit as well) and its reversal when the certificate does not cover the audited period.
- **Quality check.** "Taxicab Co." in a class description is not a company.
- **Definitions.** The field guide has an entry for `exposure_units[].unit`, so every kind of value in the payloads still has a definition.

### 2026-12-04, the start script without a container uses a virtual environment

`tools/demo/start.sh` installed the requirements into the system Python when no container tool was found, which Debian and Ubuntu refuse (PEP 668). It now makes a virtual environment in `.venv` (ignored by git), installs `requirements-demo.txt` there, and runs `prepare.py` and the server from it. It warns when `pdftoppm` is missing and says to install `python3-venv` when the environment cannot be made. Checked from a fresh environment: 29 cases listed, including W25, W28, W29, W30 and W33.

### 2026-12-04, case W26: a Georgia sole proprietor with no exposure

Cases rebuilt: W26 (new). Result changes: none to the other cases (each older case was rebuilt in a scratch copy and its payload and result are identical). W26: final premium 1,296.00 (the minimum premium), deposit 3,577.00, return premium 2,281.00, outcome `complete_zero_exposure`, no-exposure statistical report.

Dale Whitlock, a finish carpenter in Gainesville, works alone, paid no wages and is excluded from the policy as a sole proprietor. He estimated $60,000 of payroll in case he hired help. Every class has no audited exposure.

Changes this needed:
- **Result schema.** The outcome code `complete_zero_exposure` is added to schema 0.3, as the rule record for ZERO-EXPOSURE asked for.
- **The answer key and the engine.** The rule `ZERO-EXPOSURE` runs in the outcome stage with the audited exposure of every class the policy was written for, and it replaces the outcome of the decision table. It leaves a rule-set trace and the statistical report as a no-exposure report. The minimum premium of a policy with no audited exposure is taken from the classes the policy was written for.
- **The engine reads a reply.** A payroll report form the insured filled in counts as a reply to the audit request, so an insured who sent no payroll records because there was no payroll is not treated as having sent nothing.
- **The payload.** An officer who is on no payroll is listed with a name and an entity, not a worker id. Nothing else about officers changes.
- **The builder.** A case can have no payroll rows, and so no 941, wage report or register. W26 has a note from the insured, the payroll report form, the information page and the state employer account statement.
- **Display.** The outcome has a label in the demonstration and in the method page.

### 2026-12-04, demonstration: an application shell with a rail, a case panel and a case list

Cases rebuilt: none. Result changes: none. The engine, the matching steps and the answer key are untouched.

The demonstration page had four ways to move (a strip of case buttons, step cards, tabs and pill buttons) and three page designs (the cases, the documentation and the document viewer). It is now one shell built on the Lattice theme: a rail with Cases, Method and Documentation, a left panel that lists the cases (or the method sections, or the documentation), a top bar with a breadcrumb and a jump box on Ctrl K, and a status bar that always says whether the answer key is hidden.

- **Case list.** A grid of every case with search, state and progress filters, saved-view tabs, sortable columns, progress marks and the engine's outcome.
- **Case.** One step bar (Inputs, Audit, Review, Matching, Answer key) replaces the step cards and the tabs. Views of a step are a group of buttons, display options sit beside the step's action, and one button always names the next step. Every view has an address, so back, refresh and copied links work.
- **Presenter tools.** A switch, on by default, shows or hides the answer key step, the comparison, the answer sheet buttons and Reset all runs. Both resets and the reveal ask for confirmation. Toasts replace the red message line.
- **Method page.** It moved into the shell as code (`js/method.js`) instead of a built 11 MB page. The examples viewer is gone because the demonstration has the same views live. The method page used to carry every case's expected result and so the answer key. It now shows case facts only, with a link to the live case. The party networks section still shows the expected pattern, action and reason of each party group, so it is hidden with the presenter switch, and `/api/method` still returns it.
- **Old addresses.** `/method`, `/docs.html` and `/viewer.html` redirect to the shell.
- **Theme.** Lattice's tokens, in light and dark, with the old colour names kept as aliases so the renderers did not change. IBM Plex is named first and falls back to system fonts.
- **Tests.** `tests/demo/ui_check.mjs` is rewritten for the routes, and `site_check.mjs` draws every method section with no page.

### 2026-12-04, demonstration: a document library, documents in a new tab, and a clear error for a missing package

Cases rebuilt: none. Result changes: none.

- **Document library.** A new area in the rail lists every document of every audit case (`GET /api/documents`) with search and filters for case, type, form and legibility, sortable columns, and the count of payload values that cite each document. It reads the labels and the payload and never the answer key.
- **New tab.** Every link to a document opens in a new browser tab and carries an arrow that says so.
- **Missing packages.** A server whose Python lacked `pypdf` answered a document request with a 500 and a stack trace. The viewer now says which package is missing and to run `pip install -r requirements-demo.txt`, and the same for `openpyxl`, `pillow`, `python-docx` and the `pdftoppm` program. The status is 503.


### 2026-12-04, case W36: a Georgia assigned risk retailer

Cases rebuilt: W36 (new). Result changes: none to the other cases. W36: final premium 6,647.42, deposit 5,631.62, additional premium 1,015.80, outcome complete with additional premium, assigned risk surcharge of 15 percent, audit completed 10 days inside the assigned risk deadline.

Peach Corner Home & Garden, Inc. (Duluth, classes 8017 and 8810, policy 1 March 2025 to 1 March 2026, in the Georgia assigned risk plan) sells in four departments and none gives more than half of its sales, so the rule for mercantile classification gives the class for retail stores not otherwise classified. A back-room framing and engraving business that no class describes is classed by the rule for such a business. The audit was completed on 20 May 2026, inside the 90 days the plan allows.

Changes this needed:
- **Payload.** `operations.class_candidates` (new, schema 0.4): the classes offered for a business no class describes, each with a score of how closely its wording describes the business, as a derived value citing the lines that describe it. `policy.assigned_risk` and `rating_factors[].assessments` (the surcharge) were already in the schema.
- **The answer key and the engine.** The rules `ASSIGNED-RISK` and `UNCLASSIFIED-BUSINESS` run. The surcharge is a premium step (`assessment`) after the experience modification, in the deposit as well. The rule record's sequence is 27 (was 190), with its history saying so. The audit clock runs for an assigned risk policy even when no notice was sent, and says whether the audit was inside the plan's deadline.
- **Mercantile classification** runs as in W14 and confirms the class the insured reports.

### 2026-12-04, demonstration: an example payload to upload, and a reason when matching cannot read one

Cases rebuilt: none. Result changes: none.

- **Example payload.** `docs/examples/upload-payload-minimal.json` is a small audit payload for trying Load a payload file: a Georgia workers' compensation policy for a sole proprietor with no workers. It was trimmed from the smallest library case until the payload schema, the audit and matching all still accepted it, and then given invented names and ids. It validates, runs to the minimum premium (1,296.00, no findings, no review items) and matches with no flags.
- **Matching an uploaded payload.** A payload without `records.other_parties` passed the schema and the audit, and then matching failed with a server error. The matching step of an uploaded payload now answers 400 with the reason. A library case still raises the error, because for one it is a bug. `tests/demo/test_demo_api.py` uploads the example, runs it and checks the refusal.
- **README.** It now covers how to start the demonstration, running the server from your own Python, using the screens, the resets, loading a payload, the setup and commands for the builder, the tests, and the layout.

### 2026-12-04, case W31: a New Hampshire distributor that ignored the audit requests

Cases rebuilt: W31 (new). Result changes: none to the other cases. W31: final premium 12,103.80, deposit 9,258.81, additional premium 2,844.99, outcome complete with additional premium, collectability refund only, noncompliance charge of 27,776.43 priced and not applied.

The specification's "10-day waiver window" is not in any rule or table, so it is not in the case. The endorsement text says what happens: if the insured later allows the audit, the carrier computes the final premium on the audited exposure and removes the charge. Granite State Building Supply, Inc. (Manchester, classes 8018, 7380 and 8810) ignored three requests and sent its records on 2 July 2026. The audit was completed on 12 August 2026, after New Hampshire's 120 day deadline of 30 July.

Changes this needed:
- **Reference pack.** New Hampshire classes 8018, 7380 and 8810, its rates, officer limits, premium algorithm and the Allegheny Atlantic carrier's New Hampshire values, added through the generator.
- **Result.** The `noncompliance` section (already in schema 0.3) gains `applied` and `reason`.
- **The answer key and the engine.** The rule `NONCOMPLIANCE-BY-STATE` runs for an audit that was completed on a policy that carries the endorsement (change type `noncompliance_charge`, attached at inception), with the number of documented attempts and the estimated premium. A policy whose insured sent nothing keeps the existing path. The engine's facts now carry the attempts and the endorsement dates.
- **Audit clock.** W31 sets a notice, so the audit clock runs and marks the additional premium refund only because the audit was late.

### 2026-12-04, case W35: a North Carolina farm

Cases rebuilt: W35 (new). Result changes: none to the other cases. W35: final premium 16,405.70, deposit 7,685.58, additional premium 8,720.12, outcome complete with auditor review, one decision on the answer sheet.

Pender Creek Farms, Inc. (Burgaw, a vegetable operation on 120 acres and a hog operation on 40, policy 1 April 2025 to 1 April 2026) reported all farm payroll in one class and has no records that divide it. Four seasonal harvest workers are on its register. The owner's wife and two children work on the farm under a voluntary compensation endorsement.

Changes this needed:
- **Reference pack.** Test classes 99030 (Farm: Vegetable Crops) and 99031 (Farm: Hog Production) for North Carolina, labelled `design_decision`, because the bureau classes were not confirmed. The generator keeps a note for each test class.
- **Payload.** `workers[].worker_type` gains `migrant_seasonal`, and each voluntary compensation group carries a class and a payroll (both optional, so older payloads still validate). `operations.farm_acreage` (already in the schema) is filled from the acreage table.
- **The answer key and the engine.** The rule `FARM-OPERATIONS` divides the payroll of the farm's reported class between the operations by acres, run quietly while the exposure is built and again with its trace in the result. The classes of the operations are found from the class wording. A review item for migrant and seasonal workers sends the audit to an auditor, as the cancellation rule does. The rule `VOLUNTARY-COMPENSATION` is a charge in the premium chain (sequence 28, was 180, with the record's history saying so, and its input path is the group's payroll), priced from the group's payroll at the loss cost of the named state. The deposit does not carry it, because the payroll is known at audit.
- **Finding.** The division of payroll by acres is explained by F1, not a classification finding. The rule's trace and the exposure by class show it.

### 2026-12-04, demonstration: a rules browser and a reference data browser

Cases rebuilt: none. Result changes: none.

- **Rules.** A rail area with a grid of every rule record (`reference/rules`): search, filters for kind, line, layer, status and where it applies (a filter shows only when a column has more than one value), and a page for each rule. `GET /api/rules` now also returns owner, order, the states and bureau it applies to, whether it is a carrier option, the number of versions and the tables it reads.
- **Reference data.** A rail area with every reference table: a list, and for each table its rows, a search box, filters on the columns that have few values, an as-of date that keeps the rows in force that day, the meaning of each column, and the table's description page. `GET /api/data` and `GET /api/data/{name}` read `reference/data/*.csv` and the schemas beside them on each request. Nothing is copied or stored, and a change to a file shows on the next load. Both areas are visible with Presenter tools off, because neither holds the answer key.
- **From a result to a row.** In an engine result, the reference rows a rule read are links that open the table filtered to those rows. The links to tables and rules inside the rule drawer, which pointed at the old documentation page, now point at the new areas. Old links to a rule or table in Documentation redirect.
- **Documentation.** It now holds the pages only, with links to the two new areas.
