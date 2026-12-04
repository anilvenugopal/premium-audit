# W35. Pender Creek Farms, Inc.

A North Carolina farm with a vegetable operation and a hog operation and no records that divide its payroll, so the audit divides the payroll by acres, with seasonal harvest workers the carrier's filing must price and a voluntary compensation group for the owner's family.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, telephone audit |
| Policy | WC-NC-6015233, 2025-04-01 to 2026-04-01, states NC |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Catawba Valley Insurance |
| Outcome | Complete, auditor review needed |
| Final premium | 16,405.70, against a deposit of 7,685.58 |
| Adjustment | 8,720.12 |
| Files received | 10 files holding 16 documents |
| Planted data quality issues | 1 |

## The scenario

Pender Creek Farms, Inc. grows vegetables on 120 acres and raises hogs on 40 acres. Its policy with Allegheny Atlantic Insurance Company ran from 1 April 2025 to 1 April 2026.

| Operation | Acres | Share | Class |
| --- | --- | --- | --- |
| Vegetable crops | 120 | 75 percent | 99030 |
| Hog production | 40 | 25 percent | 99031 |

The farm reported all its payroll in the vegetable class. The same crew does both kinds of work and the insured has no records that divide the pay, so the audit divides the farm payroll of $381,342.57 by acres: $286,006.93 stays in class 99030 and $95,335.64 moves to class 99031.

Three more things are in the case. Four seasonal harvest workers are listed in the register's harvest department. The carrier's filing for such workers is not loaded in the reference tables, so the rule for farm operations raises a review item, and the answer sheet has one decision for it. The owner's wife and two children work on the farm and are not employees. The voluntary compensation endorsement covers them, and the audit prices their $42,000 at North Carolina's loss cost for class 99030, $1,134.00, as a premium step. The third quarter wage report arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Pender Creek Farms, Inc. (ORG-0100) | named insured | 96-3340818 | 6118 Rocky Point Road, Burgaw NC 28425 (street) | yes |
| Everett Sholar (PER-0096) | officer |  |  | yes |
| Wanda Merritt (PER-0097) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0100["Pender Creek Farms, Inc."]
  PER0096["Everett Sholar"]
  PER0096 -->|officer of, President| ORG0100
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Everett Sholar | officer of, President | Pender Creek Farms, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-04-01, 2026-04-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Pender Creek audit records.pdf](documents/Pender%20Creek%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Pender Creek 941s.pdf](documents/Pender%20Creek%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2025 |
| D003 | [Pender Creek 941s.pdf](documents/Pender%20Creek%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2025 |
| D004 | [Pender Creek 941s.pdf](documents/Pender%20Creek%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, fourth quarter 2025 |
| D005 | [Pender Creek 941s.pdf](documents/Pender%20Creek%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026 |
| D006 | [NC wage reports.pdf](documents/NC%20wage%20reports.pdf) | State wage report | PDF, 1 page | North Carolina wage report, second quarter 2025 |
| D007 | [NC wage reports.pdf](documents/NC%20wage%20reports.pdf) | State wage report | PDF, 1 page | North Carolina wage report, third quarter 2025. Planted: it arrived twice |
| D008 | [NC wage reports.pdf](documents/NC%20wage%20reports.pdf) | State wage report | PDF, 1 page | North Carolina wage report, fourth quarter 2025 |
| D009 | [NC wage reports.pdf](documents/NC%20wage%20reports.pdf) | State wage report | PDF, 1 page | North Carolina wage report, first quarter 2026 |
| D010 | [Pender Creek payroll register.xlsx](documents/Pender%20Creek%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register, with a harvest department for the seasonal workers |
| D011 | [Payroll report form Pender Creek.pdf](documents/Payroll%20report%20form%20Pender%20Creek.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D012 | [Information page WC-NC-6015233.pdf](documents/Information%20page%20WC-NC-6015233.pdf) | Policy information page | PDF, 1 page | The policy information page with the endorsement |
| D013 | [NC annual report Pender Creek Farms 2025.pdf](documents/NC%20annual%20report%20Pender%20Creek%20Farms%202025.pdf) | State annual registration | PDF, 1 page | The North Carolina annual report, naming the President |
| D014 | [Farm acreage by operation 2025.pdf](documents/Farm%20acreage%20by%20operation%202025.pdf) | Other | PDF, 1 page | The farm acreage by operation |
| D015 | [Family members who work on the farm.pdf](documents/Family%20members%20who%20work%20on%20the%20farm.pdf) | Other | PDF, 1 page | The owner's family members who work on the farm, and what each was paid |
| D016 | [NC wage report Q3 2025 copy.pdf](documents/NC%20wage%20report%20Q3%202025%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The third quarter 2025 North Carolina wage report arrived twice, once by fax | D007, D016 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-NC-99030 | confirmed | 86,006.93 | 3,218.55 |
| F1 Exposure differs from estimate | F1-NC-99031 | confirmed | 95,335.64 | 4,992.82 |
| F7 Officer or owner error | F7-301 | confirmed | 5,178.63 | 176.15 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | NC |  |  | 15,895.92 |
| experience mod | NC |  | 0.99 | 15,736.96 |
| manual premium | NC |  | 2.7 | 16,870.96 |
| standard premium | NC |  |  | 16,870.96 |
| premium discount | NC |  |  | 16,245.70 |
| expense constant | NC |  |  | 16,405.70 |
| terrorism | NC |  |  | 16,405.70 |
| minimum premium | NC |  |  | 16,405.70 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-FARM-OPERATIONS-NC-migrant | auditor | Migrant and seasonal workers in NC are priced as the carrier filing sets. The filing is not loaded | confirm: The four seasonal workers are rated in the farm classes at the payroll the register shows. The carrier filing for migrant and seasonal workers will be applied by underwriting when it is loaded. The audit result stands. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c35-farm-north-carolina. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 146 |
| Derived, with formula and every input verified | 62 |
| Carrier system record | 66 |
| Date printed where its validity says, and matching | 58 |
| Unverified | 0 |

Two values show W35's evidence.

The acres the division used, read from the acreage table:

```json
[
  {"operation": "Vegetable crops", "acres": 120},
  {"operation": "Hog production", "acres": 40}
]
```

The review item for the seasonal workers:

```json
{
  "item_id": "RV-FARM-OPERATIONS-NC-migrant",
  "who_confirms": "auditor"
}
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
