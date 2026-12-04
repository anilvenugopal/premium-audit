# W34. Dogwood Lawn & Landscape, Inc.

A Georgia landscaper on an 18 month policy, so the audit splits the policy into two 12 month units, rates each at the rates in force on its first day, and adds the two premiums.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-GA-9164028, 2025-03-01 to 2026-09-01, states GA |
| Carrier and agent | Peachstate Mutual Insurance Company, through Caloosahatchee Insurance Group |
| Outcome | Complete, additional premium |
| Final premium | 15,109.80, against a deposit of 12,345.94 |
| Adjustment | 2,763.86 |
| Files received | 8 files holding 20 documents |
| Planted data quality issues | 1 |

## The scenario

Dogwood Lawn & Landscape, Inc. has a workers' compensation policy with Peachstate Mutual Insurance Company from 1 March 2025 to 1 September 2026, 18 months. The case tests the rule for a policy longer than one year and 16 days.

| Unit | From | To | Rates of | Payroll in the unit | Premium |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 March 2025 | 1 March 2026 | 1 March 2025 | $285,059.86 | $10,271.60 |
| 2 | 1 March 2026 | 1 September 2026 | 1 March 2026 | $144,151.58 | $4,838.20 |

The audited payroll of $429,211.44 is shared between the units by the pay of the checks in each. Each unit runs the whole premium chain on its share: the manual premium at the carrier rate of its edition, the experience modification, the discount, the expense constant, the terrorism charge and the minimum premium. The two premiums, $15,109.80, are the final premium. The estimate of the policy is shared by the days of each unit, and the deposit of $12,345.94 is the premium of the two shares.

The result lists the units and marks each premium step with the unit it belongs to. The first quarter 2026 wage report arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Dogwood Lawn & Landscape, Inc. (ORG-0102) | named insured | 18-7745203 | 4260 Lawrenceville Highway, Tucker GA 30084 (street) | yes |
| Hollis Merchant (PER-0099) | officer |  |  | yes |
| Gwen Strickland (PER-0100) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0102["Dogwood Lawn & Landscape, Inc."]
  PER0099["Hollis Merchant"]
  PER0099 -->|officer of, President| ORG0102
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Hollis Merchant | officer of, President | Dogwood Lawn & Landscape, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-03-01, 2026-09-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Dogwood Lawn audit records.pdf](documents/Dogwood%20Lawn%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2025, March only |
| D003 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2025 |
| D004 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2025 |
| D005 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, fourth quarter 2025 |
| D006 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026, which spans the start of the second unit |
| D007 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2026 |
| D008 | [Dogwood Lawn 941s.pdf](documents/Dogwood%20Lawn%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2026, July and August |
| D009 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, first quarter 2025 |
| D010 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, second quarter 2025 |
| D011 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, third quarter 2025 |
| D012 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, fourth quarter 2025 |
| D013 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, first quarter 2026. Planted: it arrived twice |
| D014 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, second quarter 2026 |
| D015 | [GA wage reports.pdf](documents/GA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Georgia wage report, third quarter 2026 |
| D016 | [Dogwood Lawn payroll register.xlsx](documents/Dogwood%20Lawn%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register for the 18 months |
| D017 | [Payroll report form Dogwood Lawn.pdf](documents/Payroll%20report%20form%20Dogwood%20Lawn.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D018 | [Information page WC-GA-9164028.pdf](documents/Information%20page%20WC-GA-9164028.pdf) | Policy information page | PDF, 1 page | The policy information page, 03/01/2025 to 09/01/2026 |
| D019 | [GA annual registration Dogwood Lawn and Landscape 2026.pdf](documents/GA%20annual%20registration%20Dogwood%20Lawn%20and%20Landscape%202026.pdf) | State annual registration | PDF, 1 page | The Georgia annual registration, naming the President |
| D020 | [DOL-4N Q1 2026 copy.pdf](documents/DOL-4N%20Q1%202026%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The first quarter 2026 Georgia wage report arrived twice, once by fax | D013, D020 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-GA-0042 | confirmed | 69,211.50 | 2,830.47 |
| F1 Exposure differs from estimate | F1-GA-8810 | confirmed | 9,999.94 | 13.44 |
| F8 Pay component error | F8-OT | confirmed | -7,751.75 | -289.67 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | GA |  |  | 10,495.55 |
| experience mod | GA |  | 0.96 | 10,075.73 |
| standard premium | GA |  |  | 10,075.73 |
| premium discount | GA |  |  | 10,068.84 |
| expense constant | GA |  |  | 10,228.84 |
| terrorism | GA |  |  | 10,271.60 |
| minimum premium | GA |  |  | 10,271.60 |
| manual premium | GA |  |  | 4,849.09 |
| experience mod | GA |  | 0.96 | 4,655.13 |
| standard premium | GA |  |  | 4,655.13 |
| premium discount | GA |  |  | 4,655.13 |
| expense constant | GA |  |  | 4,815.13 |
| terrorism | GA |  |  | 4,838.20 |
| minimum premium | GA |  |  | 4,838.20 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 303 |
| Derived, with formula and every input verified | 302 |
| Carrier system record | 70 |
| Date printed where its validity says, and matching | 73 |
| Unverified | 0 |

Two values show W34's evidence.

The units the policy is rated in:

```json
[
  {"from": "2025-03-01", "to": "2026-03-01", "rates_as_of": "2025-03-01"},
  {"from": "2026-03-01", "to": "2026-09-01", "rates_as_of": "2026-03-01"}
]
```

The first premium step of each unit:

```json
[
  {"unit": 1, "step": "manual_premium", "input": 285059.86, "output": 10495.55},
  {"unit": 2, "step": "manual_premium", "input": 144151.58, "output": 4849.09}
]
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
