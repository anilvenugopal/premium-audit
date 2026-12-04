# W27. Harlow & Voss Construction Corp.

A New York carpentry contractor with a project in an owner's wrap-up program, weekly pay above the New York cap, a one-family house outside the cap, a construction wage credit and a deductible larger than the table holds, with a project entity between the developer and the project.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-NY-5330941, 2025-10-01 to 2026-10-01, states NY |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Raritan Bay Insurance Agency |
| Outcome | Complete, auditor review needed |
| Final premium | 64,207.29, against a deposit of 55,920.08 |
| Adjustment | 8,287.21 |
| Files received | 11 files holding 17 documents |
| Planted data quality issues | 1 |

## The scenario

Harlow & Voss Construction Corp. is a commercial carpenter in Long Island City. Its policy with Allegheny Atlantic Insurance Company ran from 1 October 2025 to 1 October 2026 and is experience rated.

| Job | Type | Treatment in the audit |
| --- | --- | --- |
| Harbor Point Tower | Commercial, enrolled in an OCIP from 15 December 2025 to 30 June 2026 | The pay of the weeks worked on it is removed: $137,880.00 |
| Atlantic Avenue fit-out | Commercial | The weekly pay is limited to $1,833.63 a week: $60,363.03 comes out of payroll |
| Maple Street house | One or two family house | Outside the cap, in class 5645 |

The audit applies the wrap-up first, and then the cap to the pay that remains. The hours of the weeks removed leave the hours of the class, so the average hourly wage of the class is right. The commercial carpenters' average wage is above the qualifying wage of $45.00, and the credit of its band, 2 percent of the manual premium of the class, is a step of the premium: $890.36.

The policy has a $10,000 deductible. The reference tables hold per-claim deductibles up to $2,500, and a table is not interpolated, so the rule raises a review item and the answer sheet has one decision for it. The result also carries a pattern from the matching steps: the program sponsor owns the single-purpose company that holds the project. The first quarter return arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Harlow & Voss Construction Corp. (ORG-0103) | named insured | 89-4457106 | 31-18 Northern Boulevard, Long Island City NY 11101 (street) | yes |
| Meridian Waterfront Development LLC (ORG-0104) | program sponsor | 28-7714063 | 90 Broad Street, Floor 14, New York NY 10004 (street) | yes |
| Harbor Point Tower Owner LLC (ORG-0105) | other | 96-1140529 | 90 Broad Street, Floor 14, New York NY 10004 (street) | yes |
| Stefan Voss (PER-0101) | officer |  |  | yes |
| Irene Kowal (PER-0102) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0103["Harlow & Voss Construction Corp."]
  ORG0104["Meridian Waterfront Development LLC"]
  ORG0105["Harbor Point Tower Owner LLC"]
  PER0101["Stefan Voss"]
  PER0101 -->|officer of, President| ORG0103
  ORG0104 -->|owner of| ORG0105
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Stefan Voss | officer of, President | Harlow & Voss Construction Corp. | audit records |
| Meridian Waterfront Development LLC | owner of | Harbor Point Tower Owner LLC | audit records and public registry |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| project entity | Meridian Waterfront Development LLC, Harbor Point Tower Owner LLC | note | The developer owns the single-purpose company that holds the Harbor Point project, and sponsors its wrap-up program |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-10-01, 2026-10-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Harlow Voss audit records.pdf](documents/Harlow%20Voss%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Harlow Voss 941s.pdf](documents/Harlow%20Voss%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, fourth quarter 2025 |
| D003 | [Harlow Voss 941s.pdf](documents/Harlow%20Voss%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026 |
| D004 | [Harlow Voss 941s.pdf](documents/Harlow%20Voss%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2026 |
| D005 | [Harlow Voss 941s.pdf](documents/Harlow%20Voss%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2026 |
| D006 | [NY wage reports.pdf](documents/NY%20wage%20reports.pdf) | State wage report | PDF, 1 page | New York return, fourth quarter 2025 |
| D007 | [NY wage reports.pdf](documents/NY%20wage%20reports.pdf) | State wage report | PDF, 1 page | New York return, first quarter 2026. Planted: it arrived twice |
| D008 | [NY wage reports.pdf](documents/NY%20wage%20reports.pdf) | State wage report | PDF, 1 page | New York return, second quarter 2026 |
| D009 | [NY wage reports.pdf](documents/NY%20wage%20reports.pdf) | State wage report | PDF, 1 page | New York return, third quarter 2026 |
| D010 | [Harlow Voss payroll register.xlsx](documents/Harlow%20Voss%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register, with the job site of each week |
| D011 | [Payroll report form Harlow Voss.pdf](documents/Payroll%20report%20form%20Harlow%20Voss.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D012 | [Information page WC-NY-5330941.pdf](documents/Information%20page%20WC-NY-5330941.pdf) | Policy information page | PDF, 1 page | The policy information page |
| D013 | [NY biennial statement Harlow and Voss Construction 2026.pdf](documents/NY%20biennial%20statement%20Harlow%20and%20Voss%20Construction%202026.pdf) | State annual registration | PDF, 1 page | The New York biennial statement, naming the President |
| D014 | [Job list October 2025 to September 2026.pdf](documents/Job%20list%20October%202025%20to%20September%202026.pdf) | Job list | PDF, 1 page | The job list: three jobs with their type and dates |
| D015 | [OCIP enrollment certificate Harbor Point.pdf](documents/OCIP%20enrollment%20certificate%20Harbor%20Point.pdf) | Other | PDF, 1 page | The OCIP enrollment certificate for Harbor Point Tower, naming the sponsor and the owner of the project |
| D016 | [Deductible endorsement.pdf](documents/Deductible%20endorsement.pdf) | Endorsement | PDF, 1 page | The deductible endorsement, $10,000 for each claim |
| D017 | [NYS-45 Q1 2026 copy.pdf](documents/NYS-45%20Q1%202026%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The first quarter 2026 New York return arrived twice, once by fax | D007, D017 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-NY-5403 | confirmed | 71,500.97 | 7,896.00 |
| F1 Exposure differs from estimate | F1-NY-5645 | confirmed | 12,720.00 | 2,105.62 |
| F1 Exposure differs from estimate | F1-NY-8810 | confirmed | 2,000.12 | 5.60 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | NY |  |  | 62,811.01 |
| experience mod | NY |  | 1.12 | 70,348.33 |
| construction wage credit | NY |  | 2.0 | 69,457.97 |
| standard premium | NY |  |  | 69,457.97 |
| premium discount | NY |  |  | 64,047.29 |
| expense constant | NY |  |  | 64,207.29 |
| terrorism | NY |  |  | 64,207.29 |
| minimum premium | NY |  |  | 64,207.29 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-DEDUCTIBLE-POLICY-NY-10000 | auditor | The loss elimination ratio of a 10000 deductible for hazard group F in NY is not in the reference tables | confirm: The $10,000 deductible is on the policy. Its loss elimination ratio is not in the reference tables, so billing prices the deductible credit from the carrier filing. The audit result stands. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c27-contractor-new-york. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 134 |
| Derived, with formula and every input verified | 1409 |
| Carrier system record | 524 |
| Date printed where its validity says, and matching | 1399 |
| Unverified | 0 |

Two values show W27's evidence.

The wrap-up and the weekly cap, as the audit read them:

```json
[
  {"rule": "WRAP-UP-CARVE-OUT", "explanation": "Wrap-up projects: 137880.00 removed"},
  {"rule": "NY-PAYROLL-LIMITATION", "explanation": "New York limitation: 60363.03 excluded from payroll at a weekly cap of 1833.63"}
]
```

The project entity pattern:

```json
{"type": "project_entity", "severity": "info", "recommended_action": "none"}
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
