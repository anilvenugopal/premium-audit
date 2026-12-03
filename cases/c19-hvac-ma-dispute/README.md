# W19. Fenway Comfort Systems, Inc.

A heating and cooling contractor in Boston audited twice. The first audit found no certificate for a subcontractor and charged half its price as payroll. The insured disputed the bill and sent the certificate, which showed the subcontractor insured all year, and the revised audit removed the charge.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-MA-3307741, 2025-07-01 to 2026-07-01, states MA |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Harborside Insurance Brokers |
| Outcome | Complete, no material change |
| Final premium | 15,228.62, against a deposit of 15,220.82 |
| Adjustment | 7.80 |
| Files received | 11 files holding 17 documents |
| Planted data quality issues | 3 |

## The scenario

Fenway Comfort Systems, Inc. installs and services heating and cooling systems in Boston, rated in Massachusetts class 5537 with its office in 8810. Its policy with Allegheny Atlantic ran from 1 July 2025 to 1 July 2026. Bay State Sheet Metal Inc. fabricates and installs ductwork on its larger jobs, furnishing labor and materials.

| Date | Event | Result |
| --- | --- | --- |
| 4 August 2026 | The insured sends its records. No certificate for Bay State is among them | |
| 20 August 2026 | First audit completed | Half of Bay State's price charged as payroll under Rule 2-H (F5). Additional premium; final premium 17,439.92 |
| 25 August 2026 | The bill goes out | |
| 10 September 2026 | The insured disputes the charge and encloses Bay State's certificate, issued in June 2025 and covering the whole policy period | |
| 6 October 2026 | Revised audit completed | F5 removed. No material change; final premium 15,228.62 |

expected/first holds the first audit, made only with the records as they stood on 20 August. expected holds the revision, whose lifecycle points back to the first audit's run. The two audits carry their own reason codes: the first charges an uninsured subcontractor, the second is revised after the certificate.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Fenway Comfort Systems, Inc. (ORG-0036) | named insured | 70-2484505 | 88 Dorchester Avenue, Boston MA 02127 (street) | yes |
| Bay State Sheet Metal Inc. (ORG-0037) | subcontractor | 04-3318842 | 410 Waverly Oaks Road, Waltham MA 02452 (street) | yes |
| Brendan Keane (PER-0018) | officer |  |  | yes |
| Paul Riordan (PER-0077) | subcontractor officer |  |  | yes |
| Allegheny Atlantic Insurance Company (ORG-0023) | carrier |  | PO Box 2810, Harrisburg PA 17105 (mailing) | no |
| Harborside Insurance Brokers (ORG-0044) | agent |  | 1 Federal Street, Boston MA 02110 (street) | no |
| Commonwealth Mutual Casualty (ORG-0045) | insurer |  |  | no |
| Patriot Workers Indemnity (ORG-0046) | insurer |  |  | no |
| Charles River Mechanical Supply Co. (ORG-0047) | supplier |  |  | no |
| Maureen Walsh (PER-0019) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0036["Fenway Comfort Systems, Inc."]
  ORG0037["Bay State Sheet Metal Inc."]
  PER0018["Brendan Keane"]
  PER0077["Paul Riordan"]
  PER0018 -->|officer of, President| ORG0036
  ORG0037 -->|subcontractor of| ORG0036
  PER0077 -->|officer of, Treasurer| ORG0037
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Brendan Keane | officer of, President | Fenway Comfort Systems, Inc. | audit records |
| Bay State Sheet Metal Inc. | subcontractor of | Fenway Comfort Systems, Inc. | audit records |
| Paul Riordan | officer of, Treasurer | Bay State Sheet Metal Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-07-01, 2026-07-01
  section Bay State Sheet Metal Inc.
  general liability on certificate :2025-07-01, 2026-07-01
  workers compensation on certificate :2025-07-01, 2026-07-01
  paid 41,800.00 :milestone, 2025-09-12, 0d
  paid 44,600.00 :milestone, 2025-11-21, 0d
  paid 39,900.00 :milestone, 2026-02-06, 0d
  paid 43,200.00 :milestone, 2026-05-01, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Fenway Comfort - audit records.pdf](documents/Fenway%20Comfort%20-%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's email with the records |
| D002 | [Fenway 941s.pdf](documents/Fenway%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [Fenway 941s.pdf](documents/Fenway%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [Fenway 941s.pdf](documents/Fenway%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [Fenway 941s.pdf](documents/Fenway%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [DUA quarterly reports.pdf](documents/DUA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D007 | [DUA quarterly reports.pdf](documents/DUA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D008 | [DUA quarterly reports.pdf](documents/DUA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D009 | [DUA quarterly reports.pdf](documents/DUA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D010 | [Fenway payroll register Jul25-Jun26.xlsx](documents/Fenway%20payroll%20register%20Jul25-Jun26.xlsx) | Payroll register | XLSX | The payroll register, July 2025 to June 2026. Planted: two cells stored as text |
| D011 | [Vendor detail Jul25-Jun26.csv](documents/Vendor%20detail%20Jul25-Jun26.csv) | General ledger | CSV | The vendor detail, with Bay State's payments and supplier purchases |
| D012 | [Bay State Sheet Metal subcontract.pdf](documents/Bay%20State%20Sheet%20Metal%20subcontract.pdf) | Subcontract agreement | PDF, 2 pages | The subcontract with Bay State Sheet Metal, signed by Brendan Keane and Bay State's treasurer |
| D013 | [Payroll report form Fenway.pdf](documents/Payroll%20report%20form%20Fenway.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D014 | [Letter disputing audit - Fenway Comfort.pdf](documents/Letter%20disputing%20audit%20-%20Fenway%20Comfort.pdf) | Email | PDF, 1 page | The insured's letter disputing the first audit's charge. Received after the first audit |
| D015 | [Bay State Sheet Metal COI 2025-26.pdf](documents/Bay%20State%20Sheet%20Metal%20COI%202025-26.pdf) | Certificate of insurance | scanned PDF, 2 pages | Bay State's certificate, enclosed with the dispute, covering the whole policy period. Received after the first audit. Scanned |
| D016 | [Information page WC-MA-3307741.pdf](documents/Information%20page%20WC-MA-3307741.pdf) | Policy information page | PDF, 1 page | The policy information page |
| D017 | [MA annual report Fenway Comfort 2025.pdf](documents/MA%20annual%20report%20Fenway%20Comfort%202025.pdf) | State annual registration | PDF, 1 page | The Massachusetts annual report: Brendan Keane as president and treasurer, and the character of the business |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 9 | quality | Two gross pay cells in the register are stored as text | D010 | corrected value |
| DQ1 | 1 | missing | No certificate for Bay State Sheet Metal among the records received. The subcontract requires one | D012 | requested record, affects premium |
| DQ2 | 17 | corrected | The certificate supplied with the dispute shows coverage for the whole policy period. It settles the missing certificate of the first audit | D015 | used correction, affects premium |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-MA-5537 | confirmed | 299.00 | 8.58 |
| F8 Pay component error | F8-OT | confirmed | -12,459.50 | -325.10 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | MA |  |  | 16,225.04 |
| experience mod | MA |  | 0.96 | 15,576.04 |
| standard premium | MA |  |  | 15,576.04 |
| premium discount | MA |  |  | 15,068.62 |
| expense constant | MA |  |  | 15,228.62 |
| terrorism | MA |  |  | 15,228.62 |
| minimum premium | MA |  |  | 15,228.62 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 202 |
| Derived, with formula and every input verified | 176 |
| Carrier system record | 60 |
| Date printed where its validity says, and matching | 73 |
| Unverified | 0 |

The two audits side by side.

The first audit's findings and reconciliation:

```json
{
  "outcome": {
    "code": "complete_additional_premium",
    "reason_code": "uninsured_subcontractor_charged",
    "review_items": []
  },
  "findings": [
    {
      "instance_id": "F1-MA-5537",
      "status": "confirmed",
      "premium_change": 2441.25
    },
    {
      "instance_id": "F8-OT",
      "status": "confirmed",
      "premium_change": -325.08
    },
    {
      "instance_id": "F5-S01",
      "status": "confirmed",
      "premium_change": 2211.3
    }
  ],
  "reconciliation": {
    "estimated_premium": 15220.82,
    "steps": [
      {
        "order": 1,
        "kind": "finding",
        "ref": "F8-OT",
        "description": "Payroll rule, overtime premium",
        "amount": -325.09,
        "running_total": 14895.73
      },
      {
        "order": 2,
        "kind": "finding",
        "ref": "F5-S01",
        "description": "2-H Uninsured subcontractors",
        "amount": 2211.29,
        "running_total": 17107.02
      },
      {
        "order": 3,
        "kind": "finding",
        "ref": "F1",
        "description": "Payroll differences from the estimate not explained by other findings",
        "amount": 332.9,
        "running_total": 17439.92
      }
    ],
    "final_premium": 17439.92,
    "residual": 0.0
  }
}
```

The revised audit's findings and lifecycle:

```json
{
  "outcome": {
    "code": "complete_no_material_change",
    "reason_code": "revised_after_certificate",
    "review_items": []
  },
  "findings": [
    {
      "instance_id": "F1-MA-5537",
      "status": "confirmed",
      "premium_change": 8.58
    },
    {
      "instance_id": "F8-OT",
      "status": "confirmed",
      "premium_change": -325.1
    }
  ],
  "lifecycle": {
    "billed_date": "2026-10-08",
    "dispute_status": "resolved",
    "revised_from_run_id": "RUN-2026-08-20-0412",
    "close_reason": "Certificate supplied with the dispute shows workers compensation in force for the subcontractor for the whole policy period"
  }
}
```

## The quality check

tools/quality_check.py checked 11 files and 2666 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1441 of 2866 confirmed (1405 exactly, 32 by OCR of the page, 4 by OCR of the value's region) | 0 | 2 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D003 page 4: OCR does not find '213,224.89'
- D003 page 4: OCR does not find '213,224.89'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
