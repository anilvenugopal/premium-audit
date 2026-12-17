# Premium audit primer, extract of the sections the rule records cite

Source: "Premium audit primer for workers' compensation and general liability", by Anil Venugopal, 14 November 2026, kept in Product Documantation. This file holds the sections that the rule records in `reference/rules/` cite as their authority, verbatim and under their original numbers. The rest of the primer (business case, market analysis, document and extraction design, glossary and source list) is not copied here.

Each rule record cites a section by its number and gives a text hash. The hash is the SHA-256 of the section's text, from its heading line to the line before the next heading of the same or a higher level, with line ends as in this file. `tools/rule_catalogue_check.py` recomputes the hashes, so a change to this file that changes a cited section shows up as a mismatch in the records that cite it.

## How to use this primer

### Main points of the primer

1. The policy is priced on the insured's forecast of payroll or sales. After the policy ends, the audit replaces the forecast with the actual figures and the premium is recalculated.
2. Exposure is the quantity the rate is applied to. For workers' compensation it is payroll per $100, split by class and state. For general liability it is the basis each class sets, usually sales, payroll or the cost of subcontracted work.
3. Each class carries its own rate, and rates for different classes can differ many times over. The same payroll placed in a different class produces a very different premium.
4. Written manual rules decide whether overtime, tips, officer pay, subcontractor costs and many other items are included, excluded or limited. States change these rules.
5. The state decides which manual applies. NCCI states, states with their own rating bureau, and general liability under ISO rules each define pay, classes and limits in their own way. A wrong state value applies the wrong manual to every later step.
6. Payroll registers, quarterly federal tax returns, state unemployment reports and W-2 forms are prepared for different purposes and should report the same wages. A difference between them is a signal that payroll may be understated.
7. If a subcontractor had no valid coverage during the work, the insured's policy covered the subcontractor's workers, and the cost of that labor is charged to the insured.
8. Every adjusted figure must cite the page or cell it came from. Insureds dispute audits and regulators review them, and an adjustment without a citation cannot be defended on appeal.
9. The system records an absent fact as "not provided" and requests the missing record. It changes premium on stated values alone.
10. Audit results set next year's estimate, correct underwriting information, feed experience rating data, and identify operations the policy does not describe.

## 2. Rules and jurisdictions

### 2.1 Workers' compensation rule-making bodies

Private policies for employers with operations in a monopolistic state usually carry an employers liability ("stop gap") endorsement for that state. The standard form is WC 00 03 03 C, and Ohio uses WC 34 03 01. Employers liability is rated on payroll per $100 by class, and stop gap has no bureau advisory rate. The audit therefore measures payroll in the scheduled state and applies the carrier's own stop gap rate.

### 2.2 Where state workers' compensation rules differ

The NCCI Basic Manual defines payroll as money or substitutes for money and lists what is included and excluded. States change these rules. The table lists the main differences. Each must be checked against the bureau's current manual before the build.

| Rule | General NCCI treatment | Known state differences |
| --- | --- | --- |
| Overtime | The extra pay for overtime is excluded when records show it separately by employee | Pennsylvania, Delaware and Nevada do not allow the exclusion. |
| Tips | Tips and gratuities received by employees are excluded | Delaware and Pennsylvania include tips up to the federal minimum wage |
| Service charges and automatic gratuities | Included as payroll for policies effective on or after 1 January 2024 (NCCI Item B-1448) | Oregon applies its own law to tips |
| Payroll cap per employee | Executive officers and some owners have state minimum and maximum payrolls | Nevada caps payroll counted per employee. The cap rose from $36,000 to $98,433.60 for new and renewal policies from 1 October 2026 |
| Officer limits | Minimum and maximum payroll for officers, set by state and updated periodically | Amounts differ in every state. Kentucky used $57,200 to $234,000 in 2026 |
| Uninsured subcontractors | Charged on payroll, or on a minimum share of the contract price when payroll is not available (Rule 2-H) | Florida filed its own changes to Rule 2-H |
| Audit noncompliance charge | Up to two times the estimated annual premium, after at least two attempts to obtain records (NCCI Item B-1429) | Montana and Nevada use one times the estimated premium. Wisconsin and Massachusetts apply two times as a uniform charge |

### 2.3 General liability rules

Most carriers rate commercial general liability on the Insurance Services Office (ISO) Commercial Lines Manual, either as filed or with their own deviations. Each ISO class carries one premium basis, and the class decides what the auditor measures. ISO offers admissions, area, each, gross sales, payroll, total cost, total operating expenditures and units as bases.

| Premium basis | What is measured | Typical classes |
| --- | --- | --- |
| Gross sales | Total charged for goods, products, operations and rentals during the period, per $1,000 | Manufacturing, retail, restaurants |
| Payroll | Total wages, per $1,000, with the class's own inclusion rules | Contractors and service businesses |
| Total cost | Total cost of all work let or sublet, including labor, materials and equipment, per $1,000 | General contractors who subcontract work |
| Area | Square feet of floor space, per 1,000 square feet | Premises such as offices and buildings |
| Units | Number of persons or items described in the class | Apartments, vehicles, other counted items |
| Admissions | Number of people admitted to events | Venues and events |
| Each | A unit defined in the class footnote, such as each person | Classes defined case by case |
| Total operating expenditures | Total spending of the operation | Some public and nonprofit entities |

General liability payroll is defined differently from workers' compensation payroll, and treatment of subcontractors differs again. Some carriers charge uninsured subcontractor costs under the subcontracted-work class, and the rules are carrier-specific. The system must hold the general liability rules for each carrier client as configuration.

### 2.4 Federal programs

Some work falls under federal compensation acts. These include the Longshore and Harbor Workers' Compensation Act for work on or near navigable waters, the Jones Act for seamen, and the Federal Employers' Liability Act for railroad workers. A workers' compensation policy covers these through an endorsement, and the exposure is charged under separate codes or rates. The system must flag payroll that suggests federal exposure for an auditor to review. The auditor decides how that payroll is classified.

## 3. How premium is calculated from audited exposure

The audit changes the exposure and, where needed, the classification. The rates and rating factors stay as they were set on the policy at inception or by later endorsement. Final premium is the policy's own rating steps run again on the audited exposure.

The result shows how the final premium is reached. A reconciliation starts at the premium on the estimated exposure, applies each finding's own change to the exposure in turn, then the payroll difference no finding explains, then any charge outside the class premium, and ends at the final premium with nothing left over. The F1 findings themselves still show each class's whole difference from the estimate, as auditors expect.

### 3.1 Workers' compensation

The usual order of steps is shown below. Each state publishes its own premium algorithm, so the order and the items differ by state.

1. For each state and class, divide audited payroll by 100 and multiply by the class rate. The sum is manual premium.
2. Add any per-capita or flat charges for classes that are not rated on payroll.
3. Apply increased limits for employers liability, if the policy carries them.
4. Apply the experience modification factor. This factor compares the employer's own loss history with the average for its classes and size.
5. Apply schedule rating credits or debits where the state and carrier allow them. The result is standard premium.
6. Apply the premium discount, which reduces the expense loading on larger premiums.
7. Add the expense constant, terrorism and catastrophe charges, and state assessments and surcharges.
8. Compare with the policy minimum premium and take the higher amount.
9. Subtract the deposit premium and any interim adjustments already billed. The difference is the additional or return premium.

Standard premium feeds the experience rating data reported to the rating bureau, and it is the starting point for loss-sensitive plans.

The audit changes only the input at step 1 and, where needed, the classes. Every later step is the policy's own, run again.

### 3.2 General liability

For each class, the audited exposure is divided by the class's unit (per $1,000 of sales, payroll or cost, per 1,000 square feet, or per unit) and multiplied by the rate. Premises and operations and products and completed operations can carry separate rates for the same class. Increased limits factors, schedule rating, package modification factors and minimum premiums then apply as the policy states. The carrier's own rating plan decides the exact order.

### 3.3 Loss-sensitive plans

Larger accounts are often written on plans where the final cost depends on losses as well as exposure. Under a retrospective rating plan, the premium is recalculated after the policy ends using standard premium and incurred losses, within agreed minimum and maximum limits. Under a large deductible plan, the insured repays losses up to the deductible, and premium is reduced accordingly. In both, the audited standard premium is an input. An audit error therefore moves the retrospective premium and the collateral the insured posts, sometimes years after the policy ended.

### 3.4 Cancellations and short periods

When a policy is cancelled before its end date, the audit covers only the period the policy was in force. Premium is earned pro rata, or on a short-rate basis when the insured cancels and the policy or state rules allow a penalty. Minimum premium may still apply. The system must take the audit period from the cancellation notice and endorsements.

## 4. The audit process

### 4.2 Branches in the process

The stages above describe a cooperative insured with complete records. The system must also handle the branches below.

1. Records arrive incomplete. The system lists exactly what is missing and why it matters, and the request goes out again. The audit resumes when the records arrive.
2. The insured does not respond. After the attempts the state requires, the carrier may apply the audit noncompliance charge where the endorsement was attached at inception, or estimate the audit under state rules. If the insured later allows the audit, the charge is refunded or applied to the balance.
3. The audit finds operations, entities or states the policy does not describe. The premium is computed under the rules, and the matter is referred to underwriting because it may be a coverage or appetite question.

## 5. What an audit must establish

A complete audit answers the eleven questions below, each with documented evidence. The system's job is to find those answers in the records, to compute what follows from them, and to say plainly which answers are missing.

- Questions 1 to 3 establish the insured entities, the audit period and the rules that apply.
- Questions 4 and 5 test the evidence.
- Questions 6 to 9 determine the exposure.
- Questions 10 and 11 compute the premium and the actions that follow it.

An error in an early stage carries into every later one, so the system answers the stages in this order.

| # | Question | What proves it | Attributes that feed it (Section 8) | Effect of a wrong answer |
| --- | --- | --- | --- | --- |
| 1 | Who is covered? Named insureds, legal entities, trade names, entities added or acquired during the term | Declarations, named insured endorsement, state business registry, tax filings by employer identification number | named_insureds, entity_ein, entities_in_records | Payroll from an entity not on the policy is charged, or an entity's payroll is missed |
| 2 | Which period? Policy dates, cancellations, mid-term changes, interim or final audit | Declarations, cancellation notice, endorsements | policy_period, cancellation, endorsements, audit_type | Exposure counted outside the policy dates, or the wrong rates applied after a mid-term change |
| 3 | Which rules apply? Line, state, rating bureau, rating plan, manual edition | Declarations, information page Item 3, rating worksheet | line, states_on_policy, bureau, rating_plan, manual_effective_date | The wrong manual is applied to every later step |
| 4 | Are the records complete and reliable for the whole period? | Request letter against records received, by quarter and by record type | records_requested, records_received, period_coverage | Exposure is understated by missing months or unsupported by records |
| 5 | Do independent sources agree? | Payroll register, Form 941, state unemployment wage reports, W-2 and W-3, general ledger, tax return | payroll_by_source, sales_by_source, reconciliation_differences | Understated payroll or sales goes unnoticed |
| 6 | Who counts as a worker for premium? | Payroll register, 1099 forms, subcontractor invoices, certificates of insurance, officer list, staffing invoices | workers[], officers[], subcontractors[], leased_labor[] | Uninsured subcontractors, misclassified independent contractors and officers are wrongly charged or missed |
| 7 | What counts as exposure? | Payroll detail by pay type, overtime records, tip reports, expense records, sales journals, job cost reports | pay_components[], overtime_premium, tips, expense_allowances, gl_basis_amounts | Overtime, tips, allowances or sales are included or excluded against the rules |
| 8 | Where was the work done? | State unemployment wage reports, job lists, location schedules, travel records | payroll_by_state, locations[], jobsites[], federal_exposure_indicators | Exposure is placed under the wrong state's rates, or unlisted states and federal exposure are missed |
| 9 | Which class? | Job descriptions, payroll by job, operations description, website, licences, prior audit | class_assignments[], governing_class, division_support | Payroll is charged at the wrong rate |
| 10 | What is the final premium, and how does it differ from the estimate? | Rating worksheet, policy factors, audited exposure | exposure_by_state_class, rating_factors, premium_result | A wrong bill, a wrong refund, or wrong data sent to the bureau |
| 11 | What happens next? | Audit outcome, findings, flags | outcome, flags[], next_term_estimate | Coverage gaps and repeated understatement continue into the next term |

## 9. Findings

A finding is a documented difference between the estimate, or the insured's own report, and what the records and rules support. The system detects twelve kinds. Each finding carries its amount, its direction, the rule applied, and the citations that support it. When the system cannot cite support for a finding, it raises a question for an auditor and makes no adjustment.

| # | Finding | How it is detected | Attributes used | Checks before raising it | Direction |
| --- | --- | --- | --- | --- | --- |
| F1 | Exposure differs from the estimate | Audited exposure by state and class compared with estimated exposure | estimated_exposure, exposure_by_state_class | Period cut correctly, mid-term endorsements applied | Up or down |
| F2 | Unreconciled payroll or sales | Totals from independent sources differ beyond tolerance | payroll_by_source, sales_by_source, reconciliation_differences | Timing differences explained (quarters versus policy dates, accruals), entities matched by identification number, tips and exempt pay accounted for | Usually up |
| F3 | Wrong classification | Duties, operations or job descriptions point to a different class than the one charged | operations_description, class_assignments, governing_class | Class scope wording read in full, state code system used, prior audit decisions considered | Up or down |
| F4 | Unsupported payroll split or exception class | Payroll split between classes without records by class, or clerical and sales classes used for workers who do not qualify | division_support, standard_exception_support | Time or job records searched for before the split is rejected | Usually up |
| F5 | Uninsured subcontractor | Payments in the period to a subcontractor without valid coverage for the dates of the work | subcontractors, subcontractor_coverage, subcontract_type | Certificate dates against invoice and job dates, exemption certificates, labor and materials split on invoices, state version of Rule 2-H | Up |
| F6 | Independent contractor treated as an employee would be | Individuals paid on 1099 who show no separate business, no coverage, and work like employees | independent_contractor_evidence | State law on employment status, contract terms, own business registration | Up |
| F7 | Officer or owner error | Officer pay included or excluded against elections, or outside the state minimum and maximum | officers, rating state tables | Election forms on file, state table for the policy year, partial-year officers | Up or down |
| F8 | Pay component error | Overtime, tips, service charges, allowances, deferrals or severance treated against the rule for the state | pay_components, overtime_premium, tips_and_service_charges, expense_allowances | Overtime premium shown separately by employee, records support expense exclusions | Up or down |
| F9 | Leased or temporary labor not accounted for | Staffing payments with no proof that the staffing firm's policy covered the workers | leased_labor | Staffing firm's certificate and any alternate employer endorsement | Up |
| F10 | Unlisted state or federal exposure | Payroll or job sites in states not on Item 3A or 3C, or work suggesting federal acts | payroll_by_state, jobsites, federal_exposure_indicators, states_on_policy | Wage report state compared with work state, short assignments, incidental travel | Up, plus a coverage flag |
| F11 | Unlisted entity or operation | An employer number, trade name or line of business in the records that the policy does not describe | entities_in_records, operations_description, named_insureds | Common ownership, payroll company filings, name changes | Coverage flag, premium per rules |
| F12 | General liability basis error | Wrong basis for a class, sales or subcontracted cost left out, total cost classes not charged | gl_basis_amounts, gl_subcontract_cost | Class footnotes read, exclusions such as sales tax and intercompany sales applied | Up or down |

Missing or unreliable records produce the outcome Incomplete, records requested (Section 10). Indicators of deliberate understatement produce a referral flag (Section 9.2).

### 9.1 Uninsured subcontractors in detail

This finding combines payments, certificates and subcontract agreements with a rule table. Under NCCI Rule 2-H, the contractor must show that each subcontractor had workers' compensation coverage in force. When it cannot, the subcontractor's payroll for the work is charged. When that payroll is not available, a share of the subcontract price is charged, subject to minimums that depend on the type of work. Typical minimums are 33⅓% for mobile equipment with operators, 50% for labor and materials, and 90% for labor only. The minimums must be taken from each state's current manual, because states change the rule, as Florida did.

The system must match each payment to a subcontractor, each subcontractor to its certificates, and each certificate's dates to the dates of the work. A certificate that names a different legal entity, shows no workers' compensation coverage, or expired before the work finished does not establish coverage for the unmatched period.

### 9.2 Indicators of deliberate understatement

The patterns below justify a referral to the carrier's special investigations unit. None of them is proof, and none changes the premium by itself.

- Payroll falls while sales rise.
- Form 941 totals exceed the payroll register.
- Large cash payments or contract labor appear with no 1099s.
- A related entity with the same owners and address pays workers.
- The insured repeatedly refuses to provide specific records.
- Certificates of insurance show altered dates, or details that do not match the issuing agent's records.

Some carriers publish longer lists of premium fraud indicators grouped by audit stage. The carrier's investigators should adapt this list to their own practice.

## 10. How attributes determine the audit outcome

The evaluation runs fixed checks in a fixed order and returns one outcome per audit, with any flags beside it. Each check depends on the results of the checks before it. A model may propose a class or point to a passage. Every amount comes from rules applied to cited values.

### 10.1 Outcomes and flags

| Outcome | Meaning | Typical cause |
| --- | --- | --- |
| Complete, no material change | Audited premium is within the carrier's tolerance of the deposit | Records complete and reconciled, classes confirmed |
| Complete, additional premium | Audited premium exceeds deposit beyond tolerance, every component cited | F1, F5, F8 and similar findings |
| Complete, return premium | Audited premium is below deposit beyond tolerance, every component cited | Payroll lower than estimated, overtime premium or officer limits not applied in the estimate |
| Complete, auditor review needed | Premium computed. An auditor must confirm a named judgment | Class change, independent contractor status, federal exposure, unexplained reconciliation difference |
| Incomplete, records requested | Specific records are missing, and the system lists them and why | Missing quarters, no certificates for paid subcontractors, no overtime detail |
| Non-compliant | The insured has not provided records after the required attempts | Leads to the audit noncompliance charge or an estimated audit under state rules |

The tolerance for no material change is a carrier setting. As a reference point, the California bureau's Premium Audit Accuracy Program allows a 10% variance between insurer and bureau test audits.

| Flag | Raised when |
| --- | --- |
| Refer to underwriting | Operations, classes, entities or states outside what the policy describes or the carrier's appetite |
| Possible coverage gap | Unlisted state, unlisted entity, federal exposure without endorsement |
| Refer for suspected fraud | Indicators in Section 9.2 |

### 10.2 Order of checks

1. Setup. Line, states, bureau, manual edition, policy period and rating plan must be present. A missing setup item stops the evaluation as a data error.
2. Scope. Every employer entity in the records is matched to a named insured. Unmatched entities raise F11 and a coverage flag, and their payroll is held out pending review.
3. Completeness. Every required record is present for every part of the period. Missing mandatory records produce Incomplete, records requested. When the required attempts are exhausted, the outcome is Non-compliant.
4. Reconciliation. Independent totals are compared. Explained differences are recorded. Unexplained differences above tolerance raise F2 and send the case to auditor review.
5. Workers. Officers, subcontractors, independent contractors and leased labor are resolved. F5, F6, F7 and F9 are raised here.
6. Exposure measures. Pay components are included, excluded or limited by the state's rules. F8 and F12 are raised here.
7. Location. Payroll and job sites are allocated to states and checked against the policy. F10 is raised here.
8. Classification. Governing class, exception classes and splits are confirmed or changed. F3 and F4 are raised here.
9. Premium. The policy's rating steps run on audited exposure, giving final premium and the adjustment. F1 is measured here.
10. Outcome. The system returns one outcome, any flags, the findings with citations, and the list of judgments an auditor must confirm.

## 11. Data quality rules

Errors in data handling produce audits that look correct and are wrong. These rules prevent the errors that yield a plausible premium on lost or misread data.

| # | Rule | Why | Failure it prevents |
| --- | --- | --- | --- |
| 1 | Declare every required field as stated, not_stated, not_extractable or not_returned | An omitted field is indeterminate | A premium change built on a guess |
| 2 | Record the period of every source value and cut every figure to the policy period | Tax filings follow calendar quarters and years. Policy periods can start on any date | Payroll counted outside the policy dates |
| 3 | Apply the rule edition in force at the policy effective date | Manuals change every year | New rules applied to old policies |
| 4 | Store every class code with its state. Map codes across states only through a crosswalk table | Bureaus use different code systems | A California code read as an NCCI code |
| 5 | Match entities by employer identification number first, name second | Trade names and spellings vary | Payroll attached to the wrong entity |
| 6 | Detect subtotal and total rows in spreadsheets and count detail once | Registers repeat totals by department and period | Payroll counted twice |
| 7 | Apply an exclusion when the records the rule requires are present | Overtime and expense exclusions depend on separate records | Unearned return premium |
| 8 | Check every certificate against the payee's legal name and the dates of the work | Certificates lapse, and names differ | Uninsured work treated as insured |
| 9 | Store amounts as decimals without symbols or separators, dates as YYYY-MM-DD, states as two-letter codes, quarters as YYYY-Qn | Calculations parse these values | Silent misreads |
| 10 | Cite the document and page and box, or sheet and cell, for every stated value | Audits are disputed and reviewed | An adjustment nobody can defend |
| 11 | Mask Social Security numbers to their last four digits at extraction. Keep a company's employer identification number in full. Keep field values out of logs | Payroll records hold sensitive personal data | Privacy exposure |
| 12 | Treat the prior audit as context. Take evidence for the current period from current records | Each period stands on its own records | Last year's facts carried forward |
| 13 | Corroborate the insured's self-audit figures with independent records | The form is the insured's own statement | Understatement accepted at face value |
| 14 | A model may propose a class. Amounts come from rules, and final classes from an auditor's decision | Amounts must follow rules and citations | An adjustment that cannot be explained |
| 15 | Do not rename fields or change paths in the schema without a version change | Unrecognized fields are dropped | A populated field that the evaluation ignores |
| 16 | Count a fact once when the same record arrives more than once | Insureds resend records, and bundles overlap | Payroll or payments counted twice |
| 17 | Use a correcting record in place of the record it corrects, and keep both as evidence | Amended filings, corrected wage statements and reissued certificates replace earlier ones | A superseded figure used in premium |
| 18 | Check that totals agree with their detail and that printed periods and identifiers match the content | Hand-prepared and re-keyed records carry errors | A mistyped total or mislabeled period taken as fact |

### 11.1 The silent-failure test

The author of every pipeline change states whether the change could produce a complete-looking audit from lost data. If it could, the change adds a loud failure, such as a named error, a non-zero exit or a case routed to review. If it could not, the author records the reason in a code comment.

## 14. Open points

| # | Issue | Why it matters | Recommended action |
| --- | --- | --- | --- |
| 4 | Tolerance for no material change | Sets the line between accepting and adjusting | Obtain the client carrier's tolerance by premium size |
| 5 | Which outcomes may close without an auditor | Regulators expect insurers to govern AI used in decisions about policyholders. The NAIC Model Bulletin on the use of AI by insurers sets out these expectations | Agree which outcomes need sign-off. The bulletin had been adopted in 25 jurisdictions as of March 2026 |
| 7 | Monopolistic states and stop gap coverage | Payroll in those states needs separate treatment | Confirm the client carrier's audit practice for stop gap endorsements |
