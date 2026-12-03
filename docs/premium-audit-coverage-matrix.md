# Coverage matrix for the AI-assisted premium audit solution

This matrix checks the premium audit solution against complete reference structures, so that a missing rule or obligation shows as a row rather than being found in a later conversation. It covers the workers compensation and general liability rules an audit applies, and the reporting an audit feeds. It also covers the regulation of an insurer's use of AI and data, and the quality attributes and architecture sections of a production system.

Each row has one status:

| Status | Meaning |
| --- | --- |
| Covered | A rule in the answer key and at least one case that tests it |
| Specified | Specified in release 2 (`premium-audit-enhancement-spec.md`), with its work package |
| Deferred | Planned for a later release, with the reason |
| Out of scope | Outside the product, with the reason |
| Gap | Neither covered nor specified. Each gap is numbered G14 onward, continuing the gap list in the work plan |

State of the matrix: 29 November 2026. Reference structures used:

| Frame | Reference |
| --- | --- |
| Workers compensation rules | NCCI Basic Manual structure as published in the North Carolina Basic Manual (Rules 1 to 6 and appendices), which reproduces NCCI's rules with North Carolina exceptions |
| Statistical reporting | NCCI Statistical Plan as published by the North Carolina Rate Bureau and the PCRB, WCIRB and WCRIBMA unit statistical data pages |
| General liability | ISO Commercial Lines Manual Division Six rules named in public summaries, and the premium audit condition of the CGL coverage form |
| Regulation | NAIC Model Bulletin on the Use of AI Systems by Insurers, NAIC Insurance Data Security Model Law (#668), state premium audit statutes from the research report of 29 November 2026 |
| System quality | ISO/IEC 25010, 2023 edition, product quality characteristics |
| Architecture documentation | arc42 template sections |

The rule references below follow the North Carolina copy of the NCCI manual. Other NCCI states use the same structure with their own exceptions. The independent bureau states differ and have their own section.

## Workers compensation classification rules (Basic Manual Rule 1)

| ID | Rule | What it governs at audit | Status | Where |
| --- | --- | --- | --- | --- |
| C1 | 1-A Classification system | The business is classified, not each job | Covered | All WC cases |
| C2 | 1-B-1 Basic classifications | Class describing the business | Covered | All WC cases |
| C3 | 1-B-2-a Clerical 8810 and telecommuter 8871 | Duties, site separation and disqualifying duties | Covered for 8810. 8871 Specified | W1, W9. Spec WP5 (R10) |
| C4 | 1-B-2-b Drivers 7380 | Not used when the basic class includes drivers | Covered | W15 |
| C5 | 1-B-2-c Outside salespersons 8742 | Excludes delivery by vehicle | Covered | W13, W18 |
| C6 | 1-B-2-d Automobile salespersons 8748 | Treated as 8742 | Specified | Spec WP5, G6 |
| C7 | 1-B-3 General inclusions | Employee cafeterias, own containers, own clinics, own maintenance, own printing, with exceptions | Specified | Spec WP5, G6 |
| C8 | 1-B-4 General exclusions | Aviation, new construction or alterations, stevedoring, sawmills, employer-operated day care | Specified for new construction. Others Gap | G14 |
| C9 | 1-B-5 Governing classification | Class with the largest payroll other than a standard exception, by location or job | Specified | Spec WP5, G5 |
| C10 | 1-B-6 Principal business | Basic class with the largest payroll across all operations | Gap | G15 |
| C11 | 1-C Classification wording | Captions and notes. "All employees", "includes" or "&", "No" or "Not", NOC, "To be separately rated", stories in height, local manager | Gap. No case tests a wording phrase | G16 |
| C12 | 1-D-1 Separate legal entities | Rules applied separately to each entity on one policy | Covered | W2, W13, W16 |
| C13 | 1-D-2 Businesses not described by a class | Closest class, wording shown on the information page | Gap | G17 |
| C14 | 1-D-3 More than one basic classification | Three conditions for a separate operation. Otherwise the higher or principal class | Gap. No case tests the three conditions | G18 |
| C15 | 1-D-3-d Construction operations | Separate records per operation, otherwise the highest rated class at the job | Gap | G18 |
| C16 | 1-D-3-d(1) and (2) Insured and uninsured subcontractor classes | Insured subs by their own work. Uninsured subs as if the contractor's employees | Covered for uninsured. Insured Gap | W5, W19. G18 |
| C17 | 1-D-3-e Farm operations | Division by records, otherwise by acreage | Gap | G19 |
| C18 | 1-D-3-f Employee leasing and temporary labor | Leased workers classed as the client's own | Covered | W10, W23 |
| C19 | 1-D-3-g Mercantile businesses | Class by the merchandise giving more than 50 percent of receipts, wholesale or retail | Gap | G20 |
| C20 | 1-D-4 and 1-D-5 Standard exceptions and businesses described by one | Standard exceptions apply even with "all employees". Museum example | Partly covered | W9 |
| C21 | 1-D-7 and 1-D-8 Repair and recycling operations | Class of the product made | Out of scope for release 2. Low frequency | Later |
| C22 | 1-E Miscellaneous employees | Assigned to the governing class | Specified | Spec WP5, G5 |
| C23 | 1-F-1 Changes in operations | Class change applied from the date of change | Covered | W14 |
| C24 | 1-F-2 and 1-F-3 Corrections in classification | A correction that lowers premium applies from inception. One that raises premium applies from inception in the first 120 days, from discovery until the last 90 days, then only to renewal. Exceptions for misrepresentation, construction, leasing and temporary labor | Gap | G21 |
| C25 | 1-F-4 Reallocation of payroll | Moving payroll between classes already on the policy is not a correction | Covered | W18 |
| C26 | 1-F-5 Classification appeals and re-audit window | Applications within the term or 12 months after. Audit or re-audit within three years after the policy ends | Gap for the appeal window. Re-audit window Specified for Louisiana only | G22. Spec R3 |

## Workers compensation premium and payroll rules (Basic Manual Rule 2)

| ID | Rule | What it governs at audit | Status | Where |
| --- | --- | --- | --- | --- |
| P1 | 2-A Premium basis | Total payroll paid or payable. Domestic workers per capita | Covered for payroll. Per capita Specified | All. Spec R12 |
| P2 | 2-B-1-a Salary or wages, including retroactive | Included | Covered for wages. Retroactive Specified | Spec R17 |
| P3 | 2-B-1-b Commissions and draws | Included | Gap. No case pays commissions | G23 |
| P4 | 2-B-1-c Bonuses and stock bonus plans | Included | Covered for bonuses. Stock Specified | W1. Spec G2 |
| P5 | 2-B-1-d Overtime extra pay | Included except as Rule 2-C allows | Covered | W1, W2, W4, W10 |
| P6 | 2-B-1-e Holiday, sick and vacation pay | Included | Gap. Not separated in any register | G23 |
| P7 | 2-B-1-f Statutory withholdings | Included | Covered implicitly through gross wages | All |
| P8 | 2-B-1-g Piecework, profit sharing, incentives | Included | Gap | G23 |
| P9 | 2-B-1-h Hand tool allowances | Included | Gap | G23 |
| P10 | 2-B-1-i to l Housing, lodging, meals, store certificates | Included at value | Specified | Spec G2 |
| P11 | 2-B-1-m Salary reductions to retirement or cafeteria plans | Included | Covered | Reference pack rule `salary_deferrals_included` |
| P12 | 2-B-1-n Davis-Bacon and prevailing wages | Included | Specified | Spec G2, W11 |
| P13 | 2-B-1-o Annuity plans | Included | Gap | G23 |
| P14 | 2-B-1-p Undocumented expense reimbursements and per diem | Included except a per diem for documented overnight travel without receipts, paid in addition to wages. $75 a day under NCCI (Items B-1433 and B-1448), North Carolina, Indiana, New York, Minnesota and Wisconsin. No daily allowance in Pennsylvania, Delaware and New Jersey. A reasonableness test in California. North Carolina's 2016 figure of $30 is superseded | Specified | Spec R7, G24 |
| P15 | 2-B-1-q Payment for filming commercials | Included, residuals excluded | Out of scope. Rare | Later |
| P16 | 2-B-2-a Tips and gratuities | Excluded | Covered | W3 |
| P17 | 2-B-2-b Group insurance and pension payments | Excluded | Specified | Spec G2 |
| P18 | 2-B-2-c Prevailing wage trust payments | Excluded | Specified | Spec G2 |
| P19 | 2-B-2-d Rewards for invention | Excluded | Out of scope. Rare | Later |
| P20 | 2-B-2-e Severance | Excluded except time worked and accrued vacation | Specified | Spec G2, W18 |
| P21 | 2-B-2-f Active military duty pay | Excluded | Specified | Spec G2 |
| P22 | 2-B-2-g Employee discounts | Excluded | Gap | G23 |
| P23 | 2-B-2-h Documented business expenses | Excluded under three conditions | Covered | W9 mileage |
| P24 | 2-B-2-i and j Supper money, uniform allowance | Excluded | Gap | G23 |
| P25 | 2-B-2-k Third-party disability benefits | Excluded | Specified | Spec G2 |
| P26 | 2-B-2-l Perquisites | Company car, flights, incentive vacations, discounts, clubs, tickets, excluded | Specified | Spec G2 |
| P27 | 2-B-2-m Employer contributions to benefit plans | Excluded | Gap | G23 |
| P28 | 2-C-1 Overtime definition | Rate increase required. Short normal week. Guaranteed wage. Shift differential is not overtime | Specified | Spec R8 |
| P29 | 2-C-2 Overtime exclusion | Extra pay shown separately, one third of combined time and a half, one half of double time, no exclusion for F classes | Covered for one third. Others Specified | Spec G3, R8 |
| P30 | 2-D Payroll limitations | After overtime. Partial weeks count as full. Bonuses prorated over weeks employed | Specified | Spec R8, R9 |
| P31 | 2-E-1 Executive officers | Class by duties, governing class for working officers, minimum and maximum, unpaid officers, multiple corporations, flight duties | Covered for limits and inclusion. Edge cases Specified | W4, W12. Spec R9 |
| P32 | 2-E-2 and 2-E-3 LLC members, partners, sole proprietors | Election and fixed payroll amount | Covered | W17, W26 planned |
| P33 | 2-F-1 Idle time | Included in the normal class. Non-striking idle employees to 8810 | Specified | Spec R16 |
| P34 | 2-F-2 Key employees of construction risks | Classed by actual duties between jobs | Specified | Spec R16 |
| P35 | 2-G Interchange of labor | Division by actual time records only. Unallocable pay to the class with the most payroll. Standard exceptions not divisible | Specified | Spec G5 |
| P36 | 2-H-1 and 2 Uninsured subcontractors | Certificate evidence. Payroll, or share of price: 33 1/3 percent equipment with operators, 50 percent labor and material, 90 percent labor only, 100 percent piecework | Covered | W1, W5, W19 |
| P37 | 2-H-3 Vehicles under contract | One third of contract price, with fuel and maintenance added | Gap | G25 |
| P38 | 2-H-5 Experience modification on subcontractor premium | Applied | Covered | W5, W19 |
| P39 | 2-I Voluntary compensation | Premium on manual rules for a designated group | Gap | G26 |
| P40 | 2-J Volunteer workers | Payroll of comparable paid employees | Specified | Spec R13 (deferred to release 3 in the spec) |
| P41 | 2-K Migrant and seasonal agricultural workers | Carrier-determined premium | Gap, with G19 | G19 |

## Workers compensation rating rules (Basic Manual Rule 3)

| ID | Rule | What it governs at audit | Status | Where |
| --- | --- | --- | --- | --- |
| R1 | 3-A-1 Loss costs and rates | Rate per 100 of payroll | Covered | All |
| R2 | 3-A-2 Anniversary rating date and long-term policies | Removed for NCCI policies from 1 May 2017. 12-month units for long-term policies | Specified | Spec R15, W34 |
| R3 | 3-A-3 Cancellation by the carrier | Pro rata, with pro rata expense constant and minimum premium | Covered | W8 |
| R4 | 3-A-3 Cancellation by the insured | Short rate unless the insured retired from business or a pro rata endorsement applies | Gap. Spec W28 cancels by the insured without stating short rate | G27 |
| R5 | 3-A-4 Admiralty, FELA, USL&H | F classes, or the non-F class rate raised by the USL&H percentage on the federal share of payroll | Covered as a held finding. The rate increase is a Gap | W11. G28 |
| R6 | 3-A-5 Combination of entities | Majority ownership allows one policy, classes applied per entity | Covered | W2, W13 |
| R7 | 3-A-6 Deposit premium | Initial payment and installments | Covered as an input | All |
| R8 | 3-A-7 Disease loadings | Specific (D classes), supplemental, supplementary | Gap | G29 |
| R9 | 3-A-10 Expense constant | Not discounted or modified. Highest across states. Full on short-term policies with exceptions, minimum $15 pro rata in North Carolina | Covered for a single state. Multistate rule Gap | G30 |
| R10 | 3-A-11 Coal mine disease | Federal Mine Safety and Health Act | Out of scope | |
| R11 | 3-A-12 Final earned premium | Actual payroll at rates with all elements | Covered | All |
| R12 | 3-A increased limits | Charge for employers liability limits above the standard | Specified | Spec G1 |
| R13 | 3-A minimum premium | Per class, the highest applies | Covered | All |
| R14 | 3-A premium discount | By standard premium, with retrospective rating rules | Covered | All, W15 |
| R15 | 3-A terrorism and catastrophe | Charged per payroll | Covered | All |
| R16 | Schedule rating (Appendix D) | Credits and debits set at inception, kept at audit unless the carrier's filing says otherwise | Gap. Not modelled | G31 |
| R17 | 3-B Three-year fixed-rate policy | Inception rates fixed, with one exception | Specified | Spec R15 |
| R18 | 3-C Domestic workers | Per capita | Specified | Spec R12 |
| R19 | 3-D Employee leasing | Client-level reporting | Specified | Spec R20 |

## Workers compensation plan, policy and dispute rules (Basic Manual Rules 4 to 6)

| ID | Rule | What it governs at audit | Status | Where |
| --- | --- | --- | --- | --- |
| A1 | 4 Assigned risk plan | Residual market policies: audit timing, premium rules | Gap | G32 |
| A2 | 4-B PEO arrangements | Policy models and reporting | Specified | Spec R20 |
| A3 | 4-C Loss sensitive rating plan | Assigned risk loss-sensitive adjustment | Gap, with G32 | G32 |
| A4 | 4-D Assigned risk adjustment program | Surcharge on assigned risk premium | Gap, with G32 | G32 |
| A5 | 4-E Take-out credit | Credit for taking a risk out of the residual market | Out of scope | |
| A6 | 5-B Information page | Items 1 to 4: insured, period, states, classes and estimates | Covered | All, information pages |
| A7 | 5-C Additional coverages | Voluntary compensation, USL&H, stop gap and others | Partly covered | W11, W21. G26 |
| A8 | 5-E Deductible insurance | Deductible credit, and how deductibles affect audited premium | Gap | G33 |
| A9 | 6 Dispute resolution and appeals | Bureau dispute procedures | Partly covered by the revised audit | W19. G22 |

## Statistical reporting fed by the audit

| ID | Obligation | Status | Where |
| --- | --- | --- | --- |
| S1 | Unit statistical report, first report: audited exposure and premium by class, valued 18 months after the policy effective month and due by month 20 | Gap. Results carry some statistical codes but no exposure records in report format | G34 |
| S2 | Subsequent reports at 30, 42 and later months, for losses | Out of scope. Losses are not part of the audit | |
| S3 | Policy with no exposure: a first report with no exposure records, or class code 1111 (PCRB) | Gap, with G8 zero exposure | G34 |
| S4 | Corrections after audit revisions: correction reports with a correction type | Gap. W19's revision would need one | G34 |
| S5 | Statistical codes for charges outside class premium: noncompliance 9757, CPAP 9046, others | Partly covered | W8. G34 |
| S6 | Three-year fixed-rate policies first reported at 42 months | Gap, with G34 | G34 |
| S7 | Independent bureau statistical plans (California, New York, Pennsylvania, Delaware, New Jersey, Minnesota, Michigan, Wisconsin, Massachusetts, North Carolina, Texas) | Gap, with G34 | G34 |

## General liability rules

| ID | Rule | Status | Where |
| --- | --- | --- | --- |
| L1 | Premium audit condition in the CGL coverage form: deposit, final premium, records the insured must keep | Covered | W5, W7, W16 |
| L2 | Premium bases: gross sales, payroll, total cost | Covered | W5, W7, W16 |
| L3 | Gross sales inclusions and deductions item by item (Rule 24) | Specified | Spec R4, W32 |
| L4 | Area, admissions, units | Specified | Spec R18, W32 |
| L5 | Intercompany sales and wholesale value | Covered for intercompany. Wholesale value Specified | W16. Spec R19 |
| L6 | GL payroll definition, which differs from WC | Gap. The GL cases use the WC definition | G35 |
| L7 | Executive officer flat amount on payroll classes | Gap | G35 |
| L8 | Subcontracted work classes and total cost | Covered | W5 |
| L9 | Minimum premiums by subline | Gap | G35 |
| L10 | Products-completed operations, owners and contractors protective, liquor liability, additional insured charges, per project aggregates | Gap | G36 |
| L11 | If-any rating and flat charges | Gap | G36 |

## Independent bureau states

| ID | Bureau | Differences that matter at audit | Status | Where |
| --- | --- | --- | --- | --- |
| B1 | California (WCIRB) | Own classes and dual wage classes, officer limits, audit thresholds, test audits, dispute route | Partly covered | W4. Spec R9, R11 |
| B2 | New York (NYCIRB) | Construction payroll cap, CPAP, audit deadline, physical audit thresholds, Security Fund | Specified | Spec R1, R2, R3, R11, R25 |
| B3 | Pennsylvania (PCRB) | No overtime exclusion, own classes, PCCPAP, safety committee credit, test audits | Partly covered | W3. Spec R1, R14 |
| B4 | Delaware (DCRB) | No overtime exclusion, DCCPAP | Gap. No Delaware case | G37 |
| B5 | New Jersey (NJCRIB) | CCPAP | Specified | Spec W29 |
| B6 | Minnesota, Michigan, Wisconsin, Indiana, Massachusetts, North Carolina | Own manuals, procedures and statistical plans | Partly covered | W10 (Illinois is NCCI), W13 Wisconsin, W17 Michigan, W19 Massachusetts, W20 Indiana. Bureau differences not checked. G37 |
| B7 | Texas | NCCI manual with Texas exceptions | Covered at the rule level | W14, W22 |
| B8 | Monopolistic states (Ohio, North Dakota, Washington, Wyoming) | No private coverage, stop gap only | Covered for Washington | W21 |

## Audit procedure obligations

| ID | Obligation | Status | Where |
| --- | --- | --- | --- |
| Q1 | Audit deadlines by state | Specified | Spec R3 |
| Q2 | Notice of additional premium and collection limits | Specified | Spec R3 |
| Q3 | Noncompliance charges by state | Specified | Spec R6 |
| Q4 | Physical audit thresholds and audit report format | Specified | Spec R11 |
| Q5 | Return premium timing | Specified for California | Spec R3. G38 for other states |
| Q6 | Insured's dispute and appeal rights, with notice of reclassification | Deferred | Spec R22, release 3 |
| Q7 | Test audits by the bureaus | Deferred | Spec R21, release 3 |
| Q8 | Record-keeping and record access | Specified | Spec R24 |

## Regulation of AI and data

| ID | Obligation | Applies | Status | Where |
| --- | --- | --- | --- | --- |
| X1 | A written AI systems program under the NAIC model bulletin, adopted December 2023, now adopted by about half the states | Insurers in adopting states, for AI that supports regulated practices | Gap | G39 |
| X2 | AI governance framework: roles, accountability, board oversight | As X1 | Gap | G39 |
| X3 | Risk management and internal controls for AI: data quality, model validation, testing for accuracy and unfair discrimination, drift monitoring | As X1 | Gap. The case suite tests rules, not extraction accuracy | G39, G41 |
| X4 | Inventory and documentation of AI systems | As X1 | Gap | G39 |
| X5 | Oversight of third-party AI vendors and data providers | As X1 | Gap | G39 |
| X6 | Internal audit of the AI program | As X1 | Gap | G39 |
| X7 | New York DFS guidance on AI and external data (2024) | New York | Gap | G39 |
| X8 | Written information security program under the Insurance Data Security Model Law (#668), adopted in 28 jurisdictions as of March 2026 | Licensees in adopting states | Gap | G40 |
| X9 | Risk assessment, access controls, encryption, audit logs | As X8 | Gap | G40 |
| X10 | Oversight of third-party service providers holding nonpublic information | As X8, including the MDM service | Gap | G40 |
| X11 | Incident response and notice to the commissioner | As X8 | Gap | G40 |
| X12 | New York 23 NYCRR 500 cybersecurity rules | New York | Gap | G40 |
| X13 | Federal and state privacy rules for consumer financial information, and Social Security numbers | All | Gap. The payload holds last-four digits only, but wages and full employer numbers too | G40 |
| X14 | Retention of audit workpapers | All | Gap | G40 |

## Product quality against ISO/IEC 25010, 2023 edition

| ID | Characteristic | Meaning for the audit system | Status | Where |
| --- | --- | --- | --- | --- |
| Y1 | Functional suitability | Correct and complete results | Covered for rules by the case suite. Extraction Gap | G41 |
| Y2 | Performance efficiency | Time and cost per audit, throughput at peak season | Gap | G42 |
| Y3 | Compatibility | Interfaces with policy, billing, documents, MDM | Covered for contracts. Integration Gap | G43 |
| Y4 | Interaction capability | The auditor's workbench | Gap | G44 |
| Y5 | Reliability | Failure handling, retries, partial data, reruns | Gap | G43 |
| Y6 | Security | As X8 to X13 | Gap | G40 |
| Y7 | Maintainability | Rule records, effective-dated tables, tests | Specified | Spec WP1, WP2 |
| Y8 | Flexibility | New states, lines and carriers by configuration | Partly specified | Spec WP2 carrier options |
| Y9 | Safety | Human oversight: holds, auditor overrides, no premium change from MDM | Covered for holds. Overrides Specified | Spec WP2 |

## Architecture documentation (arc42)

| ID | Section | Status | Where |
| --- | --- | --- | --- |
| Z1 | Introduction and goals | Covered | Method page, primer |
| Z2 | Constraints | Gap | G45 |
| Z3 | Context and scope | Covered | Architecture and interfaces page |
| Z4 | Solution strategy | Covered | Method page |
| Z5 | Building block view | Covered | Architecture diagram |
| Z6 | Runtime view | Covered | Interface sequence diagram |
| Z7 | Deployment view | Gap | G45 |
| Z8 | Cross-cutting concepts: provenance, dates, rules, security | Partly covered | Schema guide, spec WP1 and WP2. Security Gap |
| Z9 | Architecture decisions | Partly covered in the work plan's decisions table | G45 |
| Z10 | Quality requirements | Gap | G42, G45 |
| Z11 | Risks and technical debt | Gap | G45 |
| Z12 | Glossary | Partly covered | Primer |

## Validation of realism

| ID | Item | Status |
| --- | --- | --- |
| V1 | Review of cases and rules by practicing premium auditors | Gap. Needs people the user can reach | 
| V2 | Comparison with real audit files, masked | Gap |

## Gaps found by this matrix

| Gap | Description | Rows | Kind |
| --- | --- | --- | --- |
| G14 | General exclusions other than new construction: aviation, stevedoring as an exclusion, sawmills, employer-operated day care | C8 | Rule and case |
| G15 | Principal business determination | C10 | Rule |
| G16 | Classification wording phrases | C11 | Rules and cases |
| G17 | Businesses not described by any class | C13 | Rule |
| G18 | More than one basic classification, construction separate records, insured subcontractor classes | C14 to C16 | Rules and a case |
| G19 | Farm operations and migrant and seasonal workers | C17, P41 | Rules and a case |
| G20 | Mercantile classification by receipts | C19 | Rule, W14 |
| G21 | Timing of classification corrections | C24 | Rule. Affects every reclassification finding |
| G22 | Classification appeal window and three-year re-audit limit | C26, A9 | Rule |
| G23 | Remaining payroll inclusions and exclusions: commissions, holiday and vacation pay, piecework, hand tool allowances, annuity plans, employee discounts, supper money, uniform allowances, employer plan contributions | P3, P6, P8, P9, P13, P22, P24, P27 | Reference rows and pay components |
| G24 | Per diem amount by state: $30 in North Carolina's 2016 manual against $75 in the research report | P14 | Value to confirm |
| G25 | Vehicles under contract | P37 | Rule |
| G26 | Voluntary compensation | P39, A7 | Rule |
| G27 | Short-rate cancellation by the insured | R4 | Rule. Affects spec case W28 |
| G28 | USL&H rate increase on the federal share of payroll | R5 | Rule. Affects W11 once its federal exposure is settled |
| G29 | Disease loadings | R8 | Rule |
| G30 | Expense constant across states and on short-term policies | R9 | Rule |
| G31 | Schedule rating at audit | R16 | Rule |
| G32 | Assigned risk plan rules, loss sensitive rating, adjustment program | A1, A3, A4 | Rules and a case |
| G33 | Deductible policies | A8 | Rule |
| G34 | Unit statistical reporting of audited exposure and premium | S1, S3 to S7 | New output contract |
| G35 | GL payroll definition, officer amounts, subline minimum premiums | L6, L7, L9 | Rules |
| G36 | GL coverage parts and flat or if-any charges | L10, L11 | Rules and a case |
| G37 | Independent bureau differences not yet checked: Delaware, Minnesota, Michigan, Wisconsin, Indiana, Massachusetts, North Carolina | B4, B6 | Research and rules |
| G38 | Return premium timing outside California | Q5 | Reference rows |
| G39 | AI governance program and documentation | X1 to X7 | Documentation and controls |
| G40 | Information security, privacy and retention | X8 to X14, Y6 | Requirements and controls |
| G41 | Measured accuracy of extraction and classification | X3, Y1 | Test design |
| G42 | Performance and quality requirements | Y2, Z10 | Requirements |
| G43 | Integration and failure handling | Y3, Y5 | Requirements |
| G44 | Auditor's workbench | Y4 | Design |
| G45 | Architecture constraints, deployment view, decision log, risks | Z2, Z7, Z9, Z11 | Documentation |

## Status of the gaps after the specification update of 29 November 2026

| Gaps | Status |
| --- | --- |
| G14 to G23, G25 to G38 | Specified in release 2, with rules, contract fields, reference tables and cases (`premium-audit-enhancement-spec.md`, traceability table) |
| G24 per diem | Resolved by research: $75 under NCCI and in five bureau states, no daily allowance in three states, a reasonableness test in California. Specified as a state table |
| G37 independent bureau differences | Specified for Delaware as a Pennsylvania variant. The rest needs the licensed bureau manuals |
| G39 to G45 | Assigned to a separate governance and architecture document |

Status on 3 December 2026, after work packages 0 to 6 of release 2:

| Gaps | Status |
| --- | --- |
| G14 to G38 | Rules implemented in the answer key (98 rule records). 71 of the 98 rules appear in the trace of at least one case. 27 are covered by unit tests only, or wait for the new cases of work package 7: ASSIGNED-RISK, AUDIT-CLOCK, AUDIT-PERIOD, AUDIT-TYPE-CHECK, BUREAU-OVERRIDES, CANCELLATION-METHOD, CONSTRUCTION-WAGE-CREDIT, DEDUCTIBLE-POLICY, DISEASE-LOADING, EXPENSE-ALLOWANCE, FARM-OPERATIONS, GL-AREA-ADMISSIONS-TOTAL-COST, GL-GROSS-SALES, LONG-TERM-POLICY-UNITS, NON-PAYROLL-BASIS, NONCOMPLIANCE-BY-STATE, NY-PAYROLL-LIMITATION, OFFICER-EDGE-CASES, PEO-POLICY-MODEL, PREMIUM-CREDIT-VERIFICATION, SCHEDULE-RATING-AT-AUDIT, TELECOMMUTER-8871, UNCLASSIFIED-BUSINESS, USLH-LOADING, VOLUNTARY-COMPENSATION, WRAP-UP-CARVE-OUT and ZERO-EXPOSURE |
| G29 disease loading | Rule implemented. Not planted in W10, because no abrasive blasting class or loading could be confirmed. Two test rows only |
| G18 multiple basic classes | Insured subcontractor planted in W1. The construction operation without separate records is covered by unit tests only |
| G21 timing of classification corrections | Applied in W18 only, as a possible reading. The table is unconfirmed, and it is not confirmed that the rule governs a class error found at a final audit |
| Payload carries the facts the rules read | Not met. 18 of the 39 facts planted in work package 6 exist only in the builder's record. Work packages E1 to E4 of the specification fix this |

The counts below are those of the first pass, before the update.

## Counts by status

The matrix has 166 rows. A row partly covered and partly specified or missing is counted by its first status.

| Status | Rows |
| --- | --- |
| Covered or partly covered | 59 |
| Specified in release 2 | 37 |
| Deferred or out of scope | 8 |
| Gap | 62 rows, grouped into 32 gaps (G14 to G45) |

The matrix itself is incomplete in three places, which are stated here so they are not mistaken for coverage. The ISO general liability rules are listed from public summaries, not from the manual. The independent bureau rows name differences without checking each rule. Validation by practicing auditors has not happened. Each of these needs a source the project does not yet hold: the licensed manuals, the bureau manuals, and auditors.
