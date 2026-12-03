# W7. Hearthside Bakery LLC

A retail bakery in Kirkwood, Missouri, audited for general liability by mail. The owner returned the audit report with sales that include sales tax, and sent only half the sales tax returns. The audit cannot finish, and the two missing returns are requested.

| Item | Value |
| --- | --- |
| Line and audit | General liability, mail audit |
| Policy | GL-MO-4402917, 2025-02-01 to 2026-02-01, states MO |
| Carrier and agent | Prairie Shield Casualty Company, through Gateway Business Insurance |
| Outcome | Incomplete, records requested |
| Final premium | 2,543.88, against a deposit of 2,543.88 |
| Adjustment | 0.00 |
| Files received | 9 files holding 9 documents |
| Planted data quality issues | 3 |

## The scenario

Hearthside Bakery LLC sells bread and pastry over the counter in Kirkwood. Its general liability policy with Prairie Shield ran from 1 February 2025 to 1 February 2026 and is rated in class 10100, Bakeries, on gross sales.

A mail audit runs on paper. The carrier writes asking for the audit report and the sales tax returns for the policy period. The owner fills in the report, writes a note by hand, and posts what she can find.

| Record | What it shows |
| --- | --- |
| The carrier's request | Asks for the completed report and every quarter's sales tax return, and explains that gross sales exclude sales tax |
| The owner's report | Gross sales of 1,016,008, which include the sales tax she collected |
| Sales tax returns | The first two quarters of 2025. The third and fourth quarters are missing |
| The owner's handwritten note | She will send the rest when her accountant returns |
| A register summary for January 2026 | The last month of the policy |

The missing returns cover half the year and its busiest months, November and December. The audit cannot correct the reported sales without them, so it raises no finding, ends incomplete and asks for the two returns. The reported figure is also wrong in kind, since it includes sales tax, and the returns are needed to separate the two.

The declarations, the Missouri business entity record and the Kirkwood business license complete the file. Missouri limited liability companies file no annual report, so the Secretary of State's record shows the company, its status and its registered agent, and lists no officers.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Hearthside Bakery LLC (ORG-0049) | named insured | 08-5037110 | 118 North Kirkwood Road, Kirkwood MO 63122 (street); 118 N. Kirkwood Rd, Kirkwood MO 63122 (abbreviated) | yes |
| Claire Mondale (PER-0031) | officer |  |  | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Gateway Business Insurance (ORG-0055) | agent |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0049["Hearthside Bakery LLC"]
  PER0031["Claire Mondale"]
  PER0031 -->|owner of, Owner| ORG0049
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Claire Mondale | owner of, Owner | Hearthside Bakery LLC | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-02-01, 2026-02-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [scan_mail_0219.pdf](documents/scan_mail_0219.pdf) | Email | scanned PDF, 1 page | The owner's handwritten note on the bakery's letterhead. Scanned |
| D002 | [scan_mail_0219_2.pdf](documents/scan_mail_0219_2.pdf) | Insured payroll report | scanned PDF, 2 pages | The carrier's audit report form, completed by the owner. Planted: the sales include sales tax. Scanned |
| D003 | [Form 53-1 Q1 2025.pdf](documents/Form%2053-1%20Q1%202025.pdf) | Sales record | PDF, 1 page | Missouri sales tax return, first quarter 2025 |
| D004 | [Form 53-1 Q2 2025.pdf](documents/Form%2053-1%20Q2%202025.pdf) | Sales record | scanned PDF, 2 pages | Missouri sales tax return, second quarter 2025. Scanned |
| D007 | [Register Z report January 2026.pdf](documents/Register%20Z%20report%20January%202026.pdf) | Sales record | PDF, 1 page | The register's monthly sales summary for January 2026 |
| D008 | [CGL declarations GL-MO-4402917.pdf](documents/CGL%20declarations%20GL-MO-4402917.pdf) | General liability declarations | PDF, 1 page | The general liability declarations: class 10100 on gross sales, with the estimate and rate |
| D009 | [Prairie Shield audit request 02-03-2026.pdf](documents/Prairie%20Shield%20audit%20request%2002-03-2026.pdf) | Audit request | PDF, 1 page | The carrier's letter asking for the report and the sales tax returns |
| D010 | [MO SOS business entity Hearthside Bakery.pdf](documents/MO%20SOS%20business%20entity%20Hearthside%20Bakery.pdf) | State annual registration | PDF, 1 page | The Missouri Secretary of State's record of the company: active, with Claire Mondale as registered agent |
| D011 | [Kirkwood business license 2025.pdf](documents/Kirkwood%20business%20license%202025.pdf) | City or county business licence | PDF, 1 page | The City of Kirkwood business license for 2025: retail bakery |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 1 | missing | The sales tax return for the third quarter of 2025 was not sent | D005 | requested record |
| DQ2 | 1 | missing | The sales tax return for the fourth quarter of 2025 was not sent | D006 | requested record |
| DQ3 | 13 | conflicting | The sales on the audit report include sales tax collected. Gross sales for this class exclude sales tax | D002 | used independent source, affects premium |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| gl class premium | MO |  |  | 2,543.88 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 4 |
| Derived, with formula and every input verified | 28 |
| Carrier system record | 45 |
| Date printed where its validity says, and matching | 4 |
| Unverified | 0 |

Two values show how a mail audit's evidence is traced.

The gross sales the owner reported, read from its cell on the scanned report form:

```json
{
  "status": "stated",
  "raw": "1,016,008",
  "value": 1016008.0,
  "confidence": 0.9,
  "source": {
    "source_class": "document",
    "document_id": "D002",
    "page": 1,
    "box": [
      498.6,
      96.3,
      538.8,
      108.2
    ]
  }
}
```

The operations description, summarized from the report's class description and the license's type of business:

```json
{
  "status": "stated",
  "raw": null,
  "value": "Retail bakery",
  "confidence": null,
  "source": {
    "source_class": "derived",
    "formula": "A summary of the operations the records show",
    "parts": [
      {
        "document_id": "D002",
        "raw": "Bakeries",
        "page": 1,
        "box": [
          102.7,
          87.3,
          137.4,
          99.1
        ]
      },
      {
        "document_id": "D011",
        "raw": "Retail bakery",
        "page": 1,
        "box": [
          220,
          213.5,
          291.2,
          226
        ]
      }
    ]
  }
}
```

## The quality check

tools/quality_check.py checked 9 files and 155 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 22 of 24 confirmed (14 exactly, 8 by OCR of the page, 0 by OCR of the value's region) | 0 | 2 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D001: handwriting reads 'relyruary 1. Zo07¢', payload says 'February 18, 2026'
- D001: handwriting reads 'relyruary 1. Zo07¢', payload says 'February 18, 2026'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
