# W15. Gulf Plains Distribution, Inc.

A building products distributor with warehouses in Louisiana, Texas and Oklahoma, on a retrospective rating plan. The audit splits payroll by state and class, applies no premium discount because the plan replaces it, and passes the audited standard premium to the plan.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-LA-8810452, 2025-07-01 to 2026-07-01, states LA, TX, OK |
| Carrier and agent | Prairie Shield Casualty Company, through Ark-La-Tex Commercial Insurance |
| Outcome | Complete, additional premium |
| Final premium | 28,787.73, against a deposit of 26,690.46 |
| Adjustment | 2,097.27 |
| Files received | 14 files holding 26 documents |
| Planted data quality issues | 3 |

## The scenario

Gulf Plains Distribution, Inc. runs three warehouses, rated in 8018, with company delivery drivers based at each in 7380 and an office in Shreveport in 8810. Its policy with Prairie Shield ran from 1 July 2025 to 1 July 2026, with Louisiana, Texas and Oklahoma in Item 3A, on a one-year retrospective rating plan.

| Location | State | Warehouse staff | Drivers | Office |
| --- | --- | --- | --- | --- |
| Shreveport | Louisiana | 6 | 2 | 3 |
| Texarkana | Texas | 11, two shifts from October 2025 | 3 | |
| Ardmore | Oklahoma | 6 | 2 | |

The state wage reports and the location list put each worker in his state. The insured's own payroll report places the Ardmore warehouse in Texas and every driver in Louisiana, which the audit corrects. The insured also pays an outside hauler, Cypress Bend Hauling, 48,000.00 for the year plus 7,200.00 of fuel and maintenance, and has no certificate of insurance or payroll records for it. The rule for vehicles under contract adds one third of the price and the fuel and maintenance, 18,400.00, to Texas driver payroll (class 7380) in finding F5. Two Ardmore drivers also spent three weeks on a delivery job in Joplin, Missouri, which Item 3C of the policy lists. The audit counts their Missouri pay (6 percent of their pay) in Missouri at the Missouri rate, and the rule for additions at audit allows the state because Item 3C lists it.

Under a retrospective plan, the final premium depends on the insured's own losses, calculated after the rating period. The audit's part is to fix the audited standard premium, with no premium discount, which the plan replaces. The plan then computes the retrospective premium later.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Gulf Plains Distribution, Inc. (ORG-0068) | named insured | 29-4488113 | 7800 Mansfield Road, Shreveport LA 71108 (street); 4100 Summerhill Road, Texarkana TX 75503 (location); 1800 Veterans Boulevard, Ardmore OK 73401 (location) | yes |
| Paul Doucet (PER-0052) | officer |  |  | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Ark-La-Tex Commercial Insurance (ORG-0081) | agent |  |  | no |
| Cypress Bend Hauling, LLC (ORG-0091) | contract carrier |  | 418 Industrial Loop, Monroe LA 71203 (street) | no |
| Rachel Cormier (PER-0053) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0068["Gulf Plains Distribution, Inc."]
  PER0052["Paul Doucet"]
  PER0052 -->|officer of, President| ORG0068
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Paul Doucet | officer of, President | Gulf Plains Distribution, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-07-01, 2026-07-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Gulf Plains - audit package.pdf](documents/Gulf%20Plains%20-%20audit%20package.pdf) | Email | PDF, 1 page | The payroll manager's email with the audit package |
| D002 | [Gulf Plains 941s.pdf](documents/Gulf%20Plains%20941s.pdf) | Form 941 | PDF, 3 pages |  |
| D003 | [Gulf Plains 941s.pdf](documents/Gulf%20Plains%20941s.pdf) | Form 941 | PDF, 3 pages |  |
| D004 | [Gulf Plains 941s.pdf](documents/Gulf%20Plains%20941s.pdf) | Form 941 | PDF, 3 pages |  |
| D005 | [Gulf Plains 941s.pdf](documents/Gulf%20Plains%20941s.pdf) | Form 941 | PDF, 3 pages |  |
| D006 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D007 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D008 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D009 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D010 | [TX wage reports.pdf](documents/TX%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D011 | [TX wage reports.pdf](documents/TX%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D012 | [TX wage reports.pdf](documents/TX%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D013 | [TX wage reports.pdf](documents/TX%20wage%20reports.pdf) | State wage report | PDF, 1 page |  |
| D014 | [OK wage reports.pdf](documents/OK%20wage%20reports.pdf) | State wage report | scanned PDF, 1 page |  |
| D015 | [OK wage reports.pdf](documents/OK%20wage%20reports.pdf) | State wage report | scanned PDF, 1 page |  |
| D016 | [OK wage reports.pdf](documents/OK%20wage%20reports.pdf) | State wage report | scanned PDF, 1 page |  |
| D017 | [OK wage reports.pdf](documents/OK%20wage%20reports.pdf) | State wage report | scanned PDF, 1 page |  |
| D018 | [Gulf Plains payroll register FY26.xlsx](documents/Gulf%20Plains%20payroll%20register%20FY26.xlsx) | Payroll register | XLSX | The payroll register for the policy year. Planted: one quarter total 1,800.00 low |
| D019 | [WC 00 05 03 D Retrospective Premium Endorsement.pdf](documents/WC%2000%2005%2003%20D%20Retrospective%20Premium%20Endorsement.pdf) | Other | PDF, 1 page | The retrospective premium endorsement, WC 00 05 03 D |
| D020 | [Payroll report form Gulf Plains.pdf](documents/Payroll%20report%20form%20Gulf%20Plains.pdf) | Insured payroll report | PDF, 1 page | The insured's payroll report. Planted: Ardmore in Texas and all drivers in Louisiana |
| D021 | [Information page WC-LA-8810452.pdf](documents/Information%20page%20WC-LA-8810452.pdf) | Policy information page | PDF, 1 page | The policy information page: three states and the retrospective endorsement |
| D022 | [LA SOS annual report Gulf Plains 2025.pdf](documents/LA%20SOS%20annual%20report%20Gulf%20Plains%202025.pdf) | State annual registration | PDF, 1 page | The Louisiana annual report, naming Paul Doucet as president |
| D023 | [Gulf Plains locations and staff.xlsx](documents/Gulf%20Plains%20locations%20and%20staff.xlsx) | Job list | XLSX | The location list: each warehouse's address, state, staff and drivers |
| D024 | [Contract hauling summary Cypress Bend.pdf](documents/Contract%20hauling%20summary%20Cypress%20Bend.pdf) | Other | PDF, 1 page | The monthly summary of the outside hauler's trucks for the Texarkana deliveries. No certificate of insurance |
| D025 | [Out of state deliveries Joplin Missouri.pdf](documents/Out%20of%20state%20deliveries%20Joplin%20Missouri.pdf) | Other | PDF, 1 page | The hours of two Ardmore drivers on a three week delivery job in Joplin, Missouri |
| D026 | [TWC C-3 Q4 2025 copy.pdf](documents/TWC%20C-3%20Q4%202025%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ2 | 18 | quality | The first quarter 2026 total in the register is 1,800.00 lower than its check date totals | D018 | corrected value, affects premium |
| DQ1 | 13 | conflicting | The payroll report puts the Ardmore warehouse in Texas and all drivers in Louisiana. The state wage reports place each worker in the state where they work | D020 | used independent source, affects premium |
| DQ3 | 16 | duplicated | The fourth quarter Texas wage report arrived twice, once by fax | D011, D026 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-LA-7380 | confirmed | -3,193.20 | -134.04 |
| F1 Exposure differs from estimate | F1-LA-8018 | confirmed | 11,342.98 | 272.50 |
| F1 Exposure differs from estimate | F1-LA-8810 | confirmed | -14,000.02 | -20.94 |
| F1 Exposure differs from estimate | F1-MO-7380 | confirmed | 6,211.29 | 217.54 |
| F1 Exposure differs from estimate | F1-OK-7380 | confirmed | -2,689.83 | -96.10 |
| F1 Exposure differs from estimate | F1-OK-8018 | confirmed | 17,085.92 | 348.83 |
| F1 Exposure differs from estimate | F1-TX-7380 | confirmed | 19,183.66 | 371.40 |
| F1 Exposure differs from estimate | F1-TX-8018 | confirmed | 99,153.00 | 1,099.41 |
| F8 Pay component error | F8-OT | confirmed | -25,746.91 | -535.56 |
| F8 Pay component error | F8-GROUP_INSURANCE | confirmed | -7,560.00 | -85.72 |
| F5 Uninsured subcontractor | F5-V1 | confirmed | 18,400.00 | 362.22 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | LA |  |  | 31,942.31 |
| experience mod | LA |  | 0.88 | 28,109.23 |
| increased limits | LA |  | 0.008 | 28,364.77 |
| standard premium | LA |  |  | 28,364.77 |
| expense constant | OK |  |  | 28,539.77 |
| terrorism | LA |  |  | 28,787.73 |
| minimum premium | LA |  |  | 28,787.73 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 358 |
| Derived, with formula and every input verified | 636 |
| Carrier system record | 104 |
| Date printed where its validity says, and matching | 183 |
| Unverified | 0 |

Two values show W15's evidence and pricing.

The Ardmore row of the location list, each cell labelled where it sits:

```json
[
  {
    "field": "row[L3].location",
    "raw": "L3",
    "sheet": "Locations",
    "cell": "A8"
  },
  {
    "field": "row[L3].street",
    "raw": "1800 Veterans Boulevard",
    "sheet": "Locations",
    "cell": "B8"
  },
  {
    "field": "row[L3].city",
    "raw": "Ardmore, OK 73401",
    "sheet": "Locations",
    "cell": "C8"
  },
  {
    "field": "row[L3].operation",
    "raw": "Warehouse",
    "sheet": "Locations",
    "cell": "D8"
  },
  {
    "field": "row[L3].warehouse_staff",
    "raw": "6",
    "sheet": "Locations",
    "cell": "E8"
  },
  {
    "field": "row[L3].drivers",
    "raw": "2",
    "sheet": "Locations",
    "cell": "F8"
  },
  {
    "field": "row[L3].office_staff",
    "raw": "0",
    "sheet": "Locations",
    "cell": "G8"
  },
  {
    "field": "row[L3].shifts",
    "raw": "One",
    "sheet": "Locations",
    "cell": "H8"
  }
]
```

The first premium steps, by state, without a premium discount step:

```json
[
  {
    "order": 1,
    "step": "manual_premium",
    "state": "LA",
    "output": 31542.48
  },
  {
    "order": 2,
    "step": "experience_mod",
    "state": "LA",
    "output": 27757.38
  },
  {
    "order": 3,
    "step": "standard_premium",
    "state": "LA",
    "output": 27757.38
  },
  {
    "order": 4,
    "step": "expense_constant",
    "state": "LA",
    "output": 27917.38
  },
  {
    "order": 5,
    "step": "terrorism",
    "state": "LA",
    "output": 28162.58
  },
  {
    "order": 6,
    "step": "minimum_premium",
    "state": "LA",
    "output": 28162.58
  }
]
```

## The quality check

tools/quality_check.py checked 14 files and 6734 labelled values.

| Check | What it confirms | Errors | Warnings |
| --- | --- | --- | --- |
| files | Every file opens, and files and labels match | 0 | 0 |
| labels | Each labelled value is in its file where the label says | 0 | 0 |
| schemas | Payload and result validate | 0 | 0 |
| provenance | Every value is traced | 0 | 0 |
| parties | Every printed party fact is in the master | 0 | 0 |
| dates | No printed date after the audit | 0 | 0 |
| wording | No forbidden wording | 0 | 0 |
| cross source | Claims, policy extract and information page agree with the master | 0 | 0 |
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 3522 of 3522 confirmed (3494 exactly, 28 by OCR of the page, 0 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
