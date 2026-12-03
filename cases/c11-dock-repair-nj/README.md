# W11. Raritan Marine Construction, Inc.

A dock and bulkhead builder in Perth Amboy, New Jersey, whose crew spent part of 2025 repairing a pier over water and barges afloat. That work may fall under the federal Longshore Act, and the policy has no federal endorsement, so the federal share of five carpenters' payroll is held for an auditor.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-NJ-6610288, 2025-01-01 to 2026-01-01, states NJ |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Raritan Bay Insurance Agency |
| Outcome | Complete, auditor review needed |
| Final premium | 59,903.95, against a deposit of 55,908.92 |
| Adjustment | 3,995.03 |
| Files received | 11 files holding 16 documents |
| Planted data quality issues | 3 |

## The scenario

Raritan Marine Construction, Inc. builds residential docks, boardwalks and bulkheads, normally from land. Its policy with Allegheny Atlantic ran from 1 January 2025 to 1 January 2026, for New Jersey only, with the crew in class 5403 and the office in 8810. The underwriting submission says the company does no work over water or on vessels.

In 2025 the records tell a different story:

| Job | Where | Work |
| --- | --- | --- |
| 25-021 | Perth Amboy ferry slip | Pier deck and pile caps replaced from a rented barge, over water, April to September |
| 25-033 | Arthur Kill Towing, Linden | Decks and bulwarks of two barges afloat at the client's dock, August to November |
| Four others | Keyport, Sewaren, Highlands | Docks and bulkheads built from land |

Five of the eight carpenters spent between 30 and 50 percent of their hours on the pier and barge jobs, as the crew hours by job location show. Work on piers and vessels may fall under the federal Longshore and Harbor Workers' Compensation Act. The policy information page lists no longshore endorsement, WC 00 01 06, among its forms.

The audit rates all crew payroll in 5403 under the state act and holds the federal share of each of the five carpenters' payroll under F10. It flags a coverage gap and refers the account to underwriting. The insured's own payroll report calls the whole crew land based, which the office manager's email and the job list contradict.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Raritan Marine Construction, Inc. (ORG-0065) | named insured | 18-1388593 | 550 Front Street, Perth Amboy NJ 08861 (street) | yes |
| Frank Raritano (PER-0047) | officer |  |  | yes |
| Allegheny Atlantic Insurance Company (ORG-0023) | carrier |  | PO Box 2810, Harrisburg PA 17105 (mailing) | no |
| Raritan Bay Insurance Agency (ORG-0078) | agent |  |  | no |
| Arthur Kill Towing Co. (ORG-0089) | customer |  | None, Linden NJ None (location) | no |
| Gina Caruso (PER-0048) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0065["Raritan Marine Construction, Inc."]
  PER0047["Frank Raritano"]
  PER0047 -->|officer of, President| ORG0065
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Frank Raritano | officer of, President | Raritan Marine Construction, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-01-01, 2026-01-01
  section Claims
  NJ-25-55102 dock carpenter :milestone, 2025-09-03, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Raritan Marine - audit.pdf](documents/Raritan%20Marine%20-%20audit.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Raritan 941s 2025.pdf](documents/Raritan%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2025 |
| D003 | [Raritan 941s 2025.pdf](documents/Raritan%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2025 |
| D004 | [Raritan 941s 2025.pdf](documents/Raritan%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025 |
| D005 | [Raritan 941s 2025.pdf](documents/Raritan%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025 |
| D006 | [WR-30 2025.pdf](documents/WR-30%202025.pdf) | State wage report | PDF, 1 page | New Jersey WR-30 wage report, first quarter 2025 |
| D008 | [WR-30 2025.pdf](documents/WR-30%202025.pdf) | State wage report | PDF, 1 page | WR-30, third quarter 2025 |
| D009 | [WR-30 2025.pdf](documents/WR-30%202025.pdf) | State wage report | PDF, 1 page | WR-30, fourth quarter 2025. The second quarter report is missing, as planted |
| D010 | [Raritan payroll register 2025.xlsx](documents/Raritan%20payroll%20register%202025.xlsx) | Payroll register | XLSX | The 2025 payroll register. Planted: two gross pay cells stored as text |
| D011 | [Crew hours by job location 2025.pdf](documents/Crew%20hours%20by%20job%20location%202025.pdf) | Job list | scanned PDF, 1 page | Crew hours by job location: each carpenter's hours on land jobs and on pier and barge jobs. Scanned |
| D012 | [2025 job list.pdf](documents/2025%20job%20list.pdf) | Job list | PDF, 1 page | The 2025 job list, with the kind of work on each job |
| D013 | [Payroll report form Raritan.pdf](documents/Payroll%20report%20form%20Raritan.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Planted: it calls the crew land based. Scanned |
| D014 | [Information page WC-NJ-6610288.pdf](documents/Information%20page%20WC-NJ-6610288.pdf) | Policy information page | PDF, 1 page | The policy information page. Its forms schedule shows no longshore endorsement |
| D015 | [NJ annual report Raritan Marine 2025.pdf](documents/NJ%20annual%20report%20Raritan%20Marine%202025.pdf) | State annual registration | PDF, 1 page | The New Jersey annual report, naming Frank Raritano as president and director |
| D016 | [RE Pier and barge work.eml](documents/RE%20Pier%20and%20barge%20work.eml) | Email | EML | The office manager's email describing the work over water at the ferry slip and on the barges |
| D017 | [Certified payroll - Perth Amboy ferry slip.pdf](documents/Certified%20payroll%20-%20Perth%20Amboy%20ferry%20slip.pdf) | Certified payroll for prevailing wage work | PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 9 | quality | Two gross pay cells in the register are stored as text | D010 | corrected value |
| DQ1 | 13 | conflicting | The payroll report describes the dock crew as land based. The job list and crew hours show pier and barge work | D013 | used independent source, affects premium |
| DQ2 | 1 | missing | The second quarter WR-30 is missing. The 941 and the register cover the quarter | D007 | used independent source |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-NJ-5403 | confirmed | 47,041.00 | 4,387.98 |
| F1 Exposure differs from estimate | F1-NJ-8810 | confirmed | 3,000.00 | 7.00 |
| F8 Pay component error | F8-OT | confirmed | -14,274.50 | -1,210.35 |
| F8 Pay component error | F8-PREVAILING_WAGE_TRUST | confirmed | -12,000.00 | -1,017.50 |
| F10 Unlisted state or federal exposure | F10-FED-100 | indeterminate | 41,580.00 | within class totals |
| F10 Unlisted state or federal exposure | F10-FED-101 | indeterminate | 43,741.00 | within class totals |
| F10 Unlisted state or federal exposure | F10-FED-102 | indeterminate | 31,906.00 | within class totals |
| F10 Unlisted state or federal exposure | F10-FED-103 | indeterminate | 34,144.00 | within class totals |
| F10 Unlisted state or federal exposure | F10-FED-104 | indeterminate | 27,106.50 | within class totals |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | NJ |  |  | 61,060.21 |
| experience mod | NJ |  | 1.06 | 64,723.82 |
| standard premium | NJ |  |  | 64,723.82 |
| premium discount | NJ |  |  | 59,743.95 |
| expense constant | NJ |  |  | 59,903.95 |
| terrorism | NJ |  |  | 59,903.95 |
| minimum premium | NJ |  |  | 59,903.95 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-F10-FED | underwriting | Decide with underwriting whether to add the longshore endorsement and how to treat the federal exposure for the expired term | confirm: Underwriting will add the longshore endorsement at renewal and has referred the federal exposure of the expired term to coverage counsel. The figures in this audit do not change. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c11-dock-repair-nj. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 261 |
| Derived, with formula and every input verified | 253 |
| Carrier system record | 69 |
| Date printed where its validity says, and matching | 55 |
| Unverified | 0 |

Two values show how W11's evidence is traced.

The operations description, read from the job list's work column and the office manager's email:

```json
{
  "status": "stated",
  "raw": null,
  "value": "Docks, bulkheads and pier repair, including work over water and on vessels",
  "confidence": 0.99,
  "source": {
    "source_class": "derived",
    "formula": "A summary of the operations the records show",
    "parts": [
      {
        "document_id": "D012",
        "raw": "Residential dock and boardwalk",
        "page": 1,
        "box": [
          232,
          72.5,
          354.0,
          83.0
        ]
      },
      {
        "document_id": "D012",
        "raw": "Pier deck and pile cap repair, over water",
        "page": 1,
        "box": [
          232,
          87.5,
          387.6,
          98.0
        ]
      },
      {
        "document_id": "D012",
        "raw": "Deck and bulwark repair on two barges, afloat at the client dock",
        "page": 1,
        "box": [
          232,
          117.5,
          478.7,
          128.0
        ]
      },
      {
        "document_id": "D016",
        "raw": "from a barge we rented, replacing deck planks and pile caps over the water, from",
        "line": 13
      },
      {
        "document_id": "D016",
        "raw": "of two barges tied up at the client's dock, from August to November.",
        "line": 15
      }
    ]
  }
}
```

A held federal exposure finding, for one carpenter:

```json
{
  "instance_id": "F10-FED-101",
  "finding_id": "F10",
  "status": "indeterminate",
  "state": "NJ",
  "class_code": "5403",
  "exposure_change": 43741.0,
  "missing_signals": [
    {
      "field": "policy.federal_endorsements",
      "who_supplies": "carrier"
    }
  ]
}
```

## The quality check

tools/quality_check.py checked 11 files and 2985 labelled values.

| Check | What it confirms | Errors | Warnings |
| --- | --- | --- | --- |
| files | Every file opens, and files and labels match | 0 | 0 |
| labels | Each labelled value is in its file where the label says | 0 | 1 |
| schemas | Payload and result validate | 0 | 0 |
| provenance | Every value is traced | 0 | 0 |
| parties | Every printed party fact is in the master | 0 | 0 |
| dates | No printed date after the audit | 0 | 0 |
| wording | No forbidden wording | 0 | 0 |
| cross source | Claims, policy extract and information page agree with the master | 0 | 0 |
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1688 of 1688 confirmed (1540 exactly, 144 by OCR of the page, 4 by OCR of the value's region) | 0 | 0 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D002 p1 line_1: OCR reads 'Be', label says '11'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
