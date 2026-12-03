# W21. Cascade Ridge Builders, Inc.

An Oregon builder whose carpenters spent a quarter to two fifths of their hours on an apartment project in Vancouver, Washington. Washington's workers' compensation runs through its state fund, so that payroll is left out of the policy's premium and charged only for stop gap employers liability.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-OR-1180462, 2025-01-01 to 2026-01-01, states OR |
| Carrier and agent | Pacific Crest Indemnity Company, through Columbia Gorge Insurance |
| Outcome | Complete, additional premium |
| Final premium | 21,890.97, against a deposit of 21,016.06 |
| Adjustment | 874.91 |
| Files received | 11 files holding 16 documents |
| Planted data quality issues | 3 |

## The scenario

Cascade Ridge Builders, Inc. frames and finishes residential and light commercial buildings in Oregon, rated in class 5403 with its office in 8810. Its policy with Pacific Crest ran from 1 January 2025 to 1 January 2026, with Oregon in Item 3A.

In Washington, workers' compensation is written only by the state fund, to which the insured reports its Washington hours every quarter. A private policy can still give employers liability there, by the stop gap endorsement, WC 00 03 03 C, which this policy carries.

| Work | Where | In the audit |
| --- | --- | --- |
| Oregon jobs | Oregon | Rated in 5403 under the policy, F1 by class |
| Fourth Plain apartments, Vancouver | Washington | Left out of workers' compensation premium. Charged at the carrier's stop gap rate for Washington |

Six of the eight carpenters split their time, as the crew hours by state show. The Washington quarterly reports to the state fund give the same Washington hours, quarter by quarter. The insured's own payroll report places all crew hours in Oregon. In the reconciliation, the stop gap charge is a separate step outside the class premium.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Cascade Ridge Builders, Inc. (ORG-0070) | named insured | 78-7885099 | 7420 SE Foster Road, Portland OR 97206 (street) | yes |
| Dean Kowalski (PER-0056) | officer |  |  | yes |
| Pacific Crest Indemnity Company (ORG-0057) | carrier |  | PO Box 60418, Sacramento CA 95860 (mailing) | no |
| Columbia Gorge Insurance (ORG-0083) | agent |  |  | no |
| Kim Halverson (PER-0057) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0070["Cascade Ridge Builders, Inc."]
  PER0056["Dean Kowalski"]
  PER0056 -->|officer of, President| ORG0070
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Dean Kowalski | officer of, President | Cascade Ridge Builders, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-01-01, 2026-01-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Cascade Ridge audit records.pdf](documents/Cascade%20Ridge%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's email with the records |
| D002 | [Cascade Ridge 941s 2025.pdf](documents/Cascade%20Ridge%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [Cascade Ridge 941s 2025.pdf](documents/Cascade%20Ridge%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [Cascade Ridge 941s 2025.pdf](documents/Cascade%20Ridge%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [Cascade Ridge 941s 2025.pdf](documents/Cascade%20Ridge%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [Oregon OQ reports 2025.pdf](documents/Oregon%20OQ%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D007 | [Oregon OQ reports 2025.pdf](documents/Oregon%20OQ%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D009 | [Oregon OQ reports 2025.pdf](documents/Oregon%20OQ%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D010 | [Cascade Ridge payroll register 2025.xlsx](documents/Cascade%20Ridge%20payroll%20register%202025.xlsx) | Payroll register | XLSX | The 2025 payroll register |
| D011 | [Crew hours by state 2025.pdf](documents/Crew%20hours%20by%20state%202025.pdf) | Job list | PDF, 1 page | Crew hours by state and quarter, from the daily time sheets |
| D012 | [WC 00 03 03 C Employers Liability Coverage Endorsement.pdf](documents/WC%2000%2003%2003%20C%20Employers%20Liability%20Coverage%20Endorsement.pdf) | Other | PDF, 1 page | The stop gap endorsement, WC 00 03 03 C, for Washington |
| D013 | [Payroll report form Cascade Ridge.pdf](documents/Payroll%20report%20form%20Cascade%20Ridge.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Planted: all crew hours in Oregon. Scanned |
| D014 | [Information page WC-OR-1180462.pdf](documents/Information%20page%20WC-OR-1180462.pdf) | Policy information page | PDF, 1 page | The policy information page: Oregon in Item 3A and the stop gap endorsement |
| D015 | [OR SOS annual report Cascade Ridge 2025.pdf](documents/OR%20SOS%20annual%20report%20Cascade%20Ridge%202025.pdf) | State annual registration | PDF, 1 page | The Oregon annual report, naming Dean Kowalski as president |
| D016 | [WA L&I quarterly reports 2025.pdf](documents/WA%20L%26I%20quarterly%20reports%202025.pdf) | Quarterly report to a state workers compensation fund: hours or payroll by risk class | PDF, 1 page | The quarterly reports to Washington's state fund: worker hours in risk class 0510 |
| D017 | [scan_0202_2.pdf](documents/scan_0202_2.pdf) | Form 941 | scanned PDF, 3 pages |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 13 | conflicting | The payroll report places all crew hours in Oregon. The crew hours by state show about 30 percent in Washington | D013 | used independent source, affects premium |
| DQ2 | 1 | missing | The third quarter Oregon report is missing. The 941 and the register cover the quarter | D008 | used independent source |
| DQ3 | 16 | duplicated | The first quarter 941 arrived twice | D002, D017 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-OR-5403 | confirmed | 15,820.95 | 883.95 |
| F8 Pay component error | F8-OT | confirmed | -10,815.50 | -410.91 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | OR |  |  | 23,062.49 |
| experience mod | OR |  | 0.97 | 22,370.62 |
| increased limits | OR |  | 0.011 | 22,624.31 |
| standard premium | OR |  |  | 22,624.31 |
| premium discount | OR |  |  | 21,475.50 |
| expense constant | OR |  |  | 21,635.50 |
| terrorism | OR |  |  | 21,723.07 |
| minimum premium | OR |  |  | 21,723.07 |
| stop gap | WA |  | 0.12 | 167.90 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 111 |
| Derived, with formula and every input verified | 186 |
| Carrier system record | 62 |
| Date printed where its validity says, and matching | 49 |
| Unverified | 0 |

Two values show W21's evidence and pricing.

Worker hours on the Washington state fund reports, read from each quarter's row:

```json
[
  {
    "field": "row[2025 Q1].worker_hours",
    "raw": "1,115.50",
    "page": 1,
    "box": [
      449.2,
      82.5,
      482.0,
      93.0
    ]
  },
  {
    "field": "row[2025 Q2].worker_hours",
    "raw": "943.30",
    "page": 1,
    "box": [
      456.2,
      96.5,
      482.0,
      107.0
    ]
  },
  {
    "field": "row[2025 Q3].worker_hours",
    "raw": "1,134.60",
    "page": 1,
    "box": [
      449.2,
      110.5,
      482.0,
      121.0
    ]
  },
  {
    "field": "row[2025 Q4].worker_hours",
    "raw": "922.80",
    "page": 1,
    "box": [
      456.2,
      124.5,
      482.0,
      135.0
    ]
  }
]
```

The reconciliation, with the stop gap charge as its own step:

```json
{
  "estimated_premium": 20686.57,
  "steps": [
    {
      "order": 1,
      "kind": "finding",
      "ref": "F8-OT",
      "description": "Payroll rule, overtime premium",
      "amount": -406.32,
      "running_total": 20280.25
    },
    {
      "order": 2,
      "kind": "finding",
      "ref": "F1",
      "description": "Payroll differences from the estimate not explained by other findings",
      "amount": 1212.21,
      "running_total": 21492.46
    },
    {
      "order": 3,
      "kind": "charge",
      "ref": "outside_class_premium",
      "description": "Charges outside the class premium, such as stop gap",
      "amount": 167.9,
      "running_total": 21660.36
    }
  ],
  "final_premium": 21660.36,
  "residual": 0.0
}
```

## The quality check

tools/quality_check.py checked 11 files and 2108 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1023 of 1023 confirmed (1000 exactly, 18 by OCR of the page, 5 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
