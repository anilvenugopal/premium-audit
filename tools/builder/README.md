# Case builder

The case builder produces one audit case from a specification file. It writes the documents an auditor receives, the carrier system extracts, the page labels, the defect register, the expected payload and the expected result. A build with the same specification and the same reference pack produces identical files.

```
python tools/builder/build.py cases/c02-restaurant-group
```

## Build steps

| Step | Module | Output |
| --- | --- | --- |
| 1. Read the specification and the reference pack | build.py | In memory |
| 2. Build the insured's true year | truth.py | truth/payroll_rows.csv, truth/facts.json |
| 3. Compute each planned document's values from the truth | documents.py, MODELS | In memory |
| 4. Apply value defects to a copy of those values | defects.py | Entries in the defect register |
| 5. Print each document and apply its treatment | documents.py, RENDERERS | documents/ |
| 6. Apply plan defects: omitted documents, missing bundle parts, second copies, correction documents | build.py, defects.py | documents/, defect register |
| 7. Write carrier system extracts and case settings | build.py | systems/, reference/case.json |
| 8. Write labels, the defect register and the narrative | build.py | labels/documents.json, labels/defects.json, narrative.md |
| 9. Compute the expected result from the truth and the pack | evaluate.py | expected/result.json |
| 10. Build the expected payload from the labels | payload.py | expected/payload.json |
| 11. Validate both against the schemas | build.py | Console report |
| 12. For a revised audit, repeat steps 9 to 11 for the first audit, as its records stood, into expected/first | build.py | expected/first/payload.json, expected/first/result.json |

The truth is never changed after step 2. Defects change copies of document values. The expected result comes from the truth, so it states the correct handling of every defect. The expected payload comes from the labels, so it carries what the documents print, defects included.

## Specification file

Each case folder holds spec.json. Top-level fields:

| Field | Type | Content |
| --- | --- | --- |
| case, folder | string | Case code and folder name, for example W2 and c02-restaurant-group |
| seed | integer | Random seed. Fixes every generated identifier, hour count and scan effect |
| carrier, producer | string | Carrier name as listed in the reference pack, and the agency |
| policy | object | stop_gap_states and stop_gap_estimates for monopolistic states covered by the Employers Liability Coverage Endorsement. deposit_share where the deposit is a share of the estimated premium, or 0 where none is held. named_insureds entries are an entity id, or an entity id with the date an endorsement names it from. Line (WC or GL, default WC), number, effective and expiration dates, primary state, Item 3A and 3C states, rating plan, experience modification, named insureds, estimated exposure by state, class and basis, endorsements, federal_endorsements, and cancellation (date and who initiated it) where the policy was cancelled |
| gl_sales | array | For general liability sales classes: state, class code and, by month, gross receipts, sales tax collected, returns and sales to affiliates |
| revision | object | For a revised audit: late_documents (keys received after the first audit), uncovered_in_first_audit (subcontractors the first audit treated as uninsured), run ids, completion and billing dates of both audits, and the close reason |
| monthly_reporting | object | For a policy billed on monthly payroll reports: the share reported for any understated month, and the day after month end the report is filed. The builder computes each month's reported payroll and billed premium from the truth |
| acquisition | object | For an entity named from a date: the date it was acquired, as printed |
| cash_payments | array | Payments to cash in the ledger: date, check, amount, memo |
| leased_labor | array | Staffing firms: id, firm, state, class code, pay_to_bill_ratio, covered_through, alternate_employer, monthly invoices, and the keys of the invoice and certificate documents |
| entities | array | Each employer: id, name, trade name, address, state, unemployment account, signer and signer title, payroll preparer |
| locations | array | Location id, state and city |
| state_forms | object | For each state: agency name, wage report title, taxable wage base, unemployment rate |
| people | array | Each worker. See the people table |
| pay_schedule | object | First and last check dates. Checks are biweekly |
| overtime_hours | object | Overtime hours per check for workers marked field, by month number, with a default |
| extras | array | Bonuses, retroactive pay and voided checks: date, person, kind, amount, memo |
| subcontractors | array | See the subcontractors table |
| payees_1099 | array | See the 1099 payees table |
| ledger_doc, self_audit_doc | string | Keys of the vendor ledger and the insured's self-audit document |
| source_documents | object | Keys of the W-3, trial balance and business tax return that the payload reads as payroll sources |
| gl_payload | object | For general liability: the worksheet fields that hold the insured's reported basis amounts |
| claims | array | Claim id, date of loss, claimant, employer entity, occupation, accident state, status |
| underwriting, prior_audit | object | Submission answers and the previous audit, written to systems/ |
| audit | object | Audit and engagement ids, audit type (field, telephone or mail), dates, records requested, contact attempts, and response none where the insured never answered |
| operations_description, operations_source, officer_source | string | Operations text and the document keys that state it |
| tolerance | object | Carrier tolerance for no material change |
| documents | array | The document plan. See the document plan table |
| defects | array | The defect plan. See the defect operators table |
| expected | object | Reason code for the outcome, extra findings, requests_block_completion where missing records stop the audit, and fraud_flag with its reason where the case carries fraud indicators |
| narrative | string | Markdown written to narrative.md |

### People

| Field | Type | Content |
| --- | --- | --- |
| id, name, entity, state, location, title, dept | string | Identity and placement. state is the worker's base state. dept groups workers on payroll reports |
| ui_state | string | State whose wage report lists the worker, where it differs from state |
| state_shares | object | Share of the worker's payroll by state, from job records. Absent means all in state |
| driver | boolean | The worker appears on dispatch summaries |
| overtime_shown_separately | boolean | False where the payroll records print overtime inside regular pay. Overtime premium is then included |
| regular_wage_verified | boolean | False where records do not verify the regular hourly wage for a dual wage class |
| kind, rate | string, number | hourly with an hourly rate, or salary with an annual salary |
| part_time, field | boolean | Part-time hours, and whether the worker receives seasonal overtime |
| hire, term | date | First and last day employed, or null |
| k401, fed, state_rate | number | Deferral share, federal and state withholding shares. state_rate is 0 where the state has no wage income tax |
| tips_per_hour, service_charge_per_hour | number | Reported tips and service charges paid through payroll, per hour worked |
| on_register | boolean | False for a worker paid through payroll and reported on the 941s whom the register given to the auditor leaves out |
| class | object | audited_periods lists dated class changes, each with a from date and a code. insured: the class under the policy or the insured's records. audited: the correct class. Each is a code, or a mapping of codes to shares of the worker's payroll. Optional finding (F3 or F4), rule, checks and missing_signals describe the class finding |
| exception_support, division_support | object | Evidence for a standard exception or a division of payroll: the document key, the fields that show it, and whether records by class exist |
| officer | object | Title, entity type, owner type and election (included or excluded). excluded_until ends an exclusion on a date, and checks records the evidence |
| federal_share, location_shares | number, object | Share of payroll for work that may fall under a federal act, and shares of hours by work location for the hours report |

### Subcontractors

| Field | Content |
| --- | --- |
| id, name, legal_name, ledger_name, tin, state | Identity. ledger_name is the name in the vendor ledger where it differs |
| class_code, subcontract_type | Workers' compensation class of the work and the Rule 2-H type |
| total_cost_class, gl_trade_class | General liability: the total cost class for insured work, and the class of the work performed for uninsured work |
| payments | Date, check, amount, memo, work dates. covered (workers' compensation) and gl_covered (general liability) state whether coverage was in force for the payment |
| certificate, certificate_doc, invoice_docs, type_doc | The certificate content and the keys of the documents that show coverage, work dates and subcontract type |
| checks | The checks a finding records |

### 1099 payees

| Field | Content |
| --- | --- |
| payee_id, name, display_name, doc | Identity and the 1099 document key |
| payments, ledger_payments | Payments, and whether the vendor ledger lists them |
| treat_as_employee, state, class_code, state_shares | Where true, payments count as payroll in the class, divided by state |
| own_coverage, written_contract, own_business_registration, works_like_employee | Evidence values, each with the key of the document that shows it |
| driver, pay_per_mile | The payee appears on dispatch summaries at this rate |

### Document plan

Each entry has a unique key and a type. A standalone document has a file name. A bundle part names the bundle file it belongs to, and the bundle entry lists its parts in page order.

| Type | Values computed from | Extra fields |
| --- | --- | --- |
| irs_941 | Payroll by entity and quarter | entity, quarter |
| state_ui_wage_report | Payroll by worker, entity and quarter, and the state's wage base | entity, quarter |
| irs_8027 | Reported tips by location and year | entity, year, location, establishment, address, city, gross_receipts |
| payroll_register_xlsx | Payroll rows by check date | entity, provider, client_id, from, to |
| payroll_summary_pdf | Payroll by worker for a quarter | entity, quarter, provider |
| voluntary_audit_form | The form values written in the specification | form |
| officer_record | The record written in the specification | record |
| correspondence | The lines written in the specification | lines |
| irs_w3 | Payroll by entity and year | entity, year |
| tax_return_business | Wages by department from the truth, other lines from the specification | entity, year, officer_depts, wage_depts, accrual, values |
| trial_balance_xlsx | Accounts from the specification. Wage accounts by department and subcontract labor from the truth | entity, year, accounts, note |
| vendor_detail_csv | Subcontractor and 1099 payments from the truth, plus recurring and other rows | entity, year, recurring, other |
| irs_1099_set | Forms listed in the specification | entity, year, forms |
| certificate_of_insurance | The subcontractor's certificate, or a certificate written in the document entry | entity, subcontractor or certificate |
| payroll_journal_pdf | Payroll by check date for a quarter | entity, quarter, provider |
| bank_statement | Ledger checks and payroll deposits for a month | entity, ledger_doc, month, bank, account, opening, payroll_payee, deposits |
| task_time_report | Hours by class for workers with time records by task, from their audited shares | people, codes, labels, header |
| dispatch_summary | Miles by state by quarter for drivers and contract drivers | states, pay_per_mile, from, to, header |
| hours_by_location | Hours by work location by quarter, from each worker's location shares | people, locations, header |
| text_document, table_document | Content written in the specification | content |
| blank_page | Nothing | none |
| monthly_reports_statement | The monthly payroll reports the builder computed | header |
| bundle | Its parts, printed in the order given | file, order, treatment |

Any document entry may carry received, the date it reached the auditor, where that differs from the audit's records received date.

The type irs_941x is printed only as a correction document by the transposed_digits operator.

### Treatments

| Treatment | Effect |
| --- | --- |
| native | The printed PDF, unchanged |
| scanned | Rasterized at 150 dots per inch, skewed, with noise and slight blur |
| faxed | Halved in resolution and reduced to black and white |
| phone_photo | The first page photographed on a desk, with perspective and shadow, saved as JPEG |

### Defect operators

| Operator | Acts on | Effect | Rule | Kind | Resolution the result must show |
| --- | --- | --- | --- | --- | --- |
| transposed_digits | Values | Swaps two adjacent digits of a field. With a correction, a 941-X is printed and linked by "corrects" | 17 with correction, 18 without | corrected or quality | used_correction, or used_independent_source |
| wrong_period_label | Values | Prints a wrong period in the header | 18 | quality | corrected_value |
| total_not_footing | Values | Prints a quarter total that differs from its detail by a set amount | 18 | quality | corrected_value |
| numbers_as_text | Values | Stores chosen register cells as text with separators | 9 | quality | corrected_value |
| override_value | Values | Prints a set value in place of a computed one, such as a trade name variant | Set in the specification | Set in the specification | Set in the specification |
| omit_document | Plan | Leaves a planned document out | 1 | missing | Set in the specification |
| missing_part | Plan | Leaves a part out of a bundle | 1 | missing | Set in the specification |
| duplicate_document | Plan | Prints a second copy under another file name and treatment, linked by "duplicates" | 16 | duplicated | counted_once |
| declare | Content | Records a defect written into document content by the specification, such as a conflicting self-audit form | Set in the specification | Set in the specification | Set in the specification |

Each defect must carry an id, a description and, for plan and declared defects, a resolution. In a revised audit, first_only marks an issue that belongs to the first audit and is settled by the late records. Value defects must name the payload field they affect in payload_field.

## Defect register

labels/defects.json holds one record for each defect. The expected result copies each record into data_quality, with the true value as resolved_value where a value changed.

| Field | Content |
| --- | --- |
| issue_id | Identifier from the specification |
| rule | Data quality rule number in Section 11 of the premium audit primer |
| kind | missing, conflicting, duplicated, quality or corrected |
| documents | Document identifiers involved |
| fields | Payload paths or document fields involved |
| description | What is wrong |
| true_value, shown_value | The correct value and the printed value, where a value changed |
| resolution | The handling the result must show |
| affects_premium | Whether a wrong handling would change premium |

## Evaluation rules for workers' compensation

evaluate.py applies these rules to each worker of a named insured, for checks dated inside the policy period. Its module docstring gives the same table with the reference pack table behind each rule.

| Order | Rule |
| --- | --- |
| 1 | Exposure starts from gross pay through payroll. Reported tips are not in gross pay. Where the state includes tips up to the federal minimum wage, the tip credit is added: hours times the gap between 7.25 and the cash wage, limited to tips reported |
| 2 | One third of overtime pay is removed where the state excludes overtime premium and records show it by employee |
| 3 | Included executive officers are held between the weekly minimum and maximum times the weeks worked |
| 4 | Payroll goes to the audited class for its state |
| 5 | Payroll of employers the policy does not name is held, with finding F11 and a coverage flag |
| 6 | Uninsured subcontract work is charged at the Rule 2-H minimum share |
| 7 | Premium follows the reference pack: carrier rate, experience modification, Type A discount, expense constant, terrorism and catastrophe charges by state, minimum premium |
| 8 | Payroll divides by state_shares. Payroll in a state on neither Item 3A nor Item 3C is held, with finding F10 and a coverage flag |
| 9 | Payments to 1099 payees marked treat_as_employee count as payroll, with finding F6 |
| 10 | Where a worker's insured and audited class shares differ, a class finding is raised: F4 where division of payroll is not supported by records, otherwise F3 |
| 11 | An officer exclusion that ends on a date includes the officer's checks after that date, within the officer limits for the weeks after it, with finding F7 |
| 12 | The labor portion of staffing invoices for periods after the staffing firm's coverage ends is held under F9 for auditor review |
| 13 | Where the policy has no federal endorsement, each worker's federal_share of payroll is held under F10, with a coverage flag and an underwriting referral. The payroll stays rated under the state act |
| 14 | Where missing records block completion, no finding is raised and the outcome is incomplete with records requested |
| 15 | Where the insured never answered, the outcome is non-compliant. The charge is the state's noncompliance multiple times the estimated annual premium. Return premium at cancellation, pro rata, is shown as interim billing |
| 16 | A named insured endorsement with a date splits the entity's payroll at that date. Payroll before it is held under F11 with a coverage flag, naming any claim in the gap |
| 17 | A worker's checks split at each dated class change. Checks on or after the change take the new class, with F3 where it differs from the insured's class |
| 18 | Payroll on the 941s but left off the register, and cash payments for labor, are held under F2. With fraud_flag set, a fraud referral and a review item for special investigations follow |
| 19 | Under a retrospective rating plan, premium discount does not apply. The audited standard premium is what the plan uses |
| 20 | Claims are matched against the workers the payroll records show |
| 21 | Payroll in a state on stop_gap_states leaves workers' compensation premium and is charged at the carrier's stop gap rate, as its own rating step |
| 22 | Under monthly reporting, premium billed on the monthly reports is interim billing. A month whose reported payroll differs from the register by more than 1,000.00 and 2 percent raises F2 |
| 23 | The outcome follows the amount still due: final premium less the deposit and less interim billing |
| 24 | A revised audit's lifecycle gives the first audit's run id, a resolved dispute and the close reason |

The build stops when a worker's audited class is on the wrong side of a dual wage pair for the worker's regular hourly wage. The threshold comes from class_codes in the reference pack.

An exposure difference below one dollar comes from dividing salaries across pay dates and raises no finding.

Each check shows raised_findings when a finding it owns is raised: scope (F11), reconciliation (F2), workers (F5, F6, F7, F9), exposure measures (F8, F12), location (F10), classification (F3, F4) and premium (F1). Completeness is indeterminate while records are requested.

The outcome is complete with auditor review when any finding is indeterminate or any flag is raised. Otherwise the adjustment is compared with the tolerance in the specification.

## Evaluation rules for general liability

GLEvaluation in evaluate.py applies these rules when policy.line is GL.

| Order | Rule |
| --- | --- |
| 1 | Payroll classes take gross pay of workers in the class. Clerical office payroll is rated only where the carrier rule clerical_payroll_rated is true |
| 1a | Sales classes take gross receipts by month in the policy period, less sales tax collected and returns, and less sales to affiliates where the carrier rule excludes them |
| 2 | Cost paid to subcontractors with general liability in force for the work goes to their total_cost_class |
| 3 | Cost paid to subcontractors without it is rated under their gl_trade_class, by the carrier rule uninsured_subcontractor_treatment, with finding F5 |
| 4 | Differences from the estimate raise F12 for total cost and gross sales classes, and F1 for payroll classes |
| 5 | Premium is exposure divided by 1,000 times the carrier rate: premises and operations plus products and completed operations loss costs, times the carrier multiplier |
| 6 | The carrier's general liability minimum premium applies |
| 7 | Where missing records block completion, no finding is raised, premium stays at the deposit, and the outcome is incomplete with records requested |

## Adding a document type

1. Add a model function in documents.py with the decorator @model('type'). It must compute every printed value from the truth.
2. Add a draw function with @renderer('type'), or a new function in forms.py that it calls. Every value the payload reads must be drawn with Recorder.text or Recorder.rtext and a field name.
3. If the payload reads the new type, add its mapping in payload.py.
4. Document the type in the document plan table above.

## Adding a defect operator

1. Add the operator to defects.py. Value operators change only the copy of values passed to them. Plan operators are handled in build.py.
2. Every operator must append a register record with rule, kind and resolution.
3. Document the operator in the defect operators table above.

