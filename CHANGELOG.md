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
