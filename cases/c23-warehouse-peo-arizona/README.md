# W23. Desert Sun Logistics LLC

A Phoenix fulfillment warehouse that moved all its staff to a professional employer organization on 1 April 2025. The organization was to cover them under its master workers' compensation policy, but no certificate or client endorsement shows that it did, so the wages it invoiced are held for an auditor.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-AZ-6640215, 2025-01-01 to 2026-01-01, states AZ |
| Carrier and agent | Pacific Crest Indemnity Company, through Sonoran Desert Insurance |
| Outcome | Complete, auditor review needed |
| Final premium | 3,060.76, against a deposit of 10,919.84 |
| Adjustment | -7,859.08 |
| Files received | 11 files holding 11 documents |
| Planted data quality issues | 3 |

## The scenario

Desert Sun Logistics LLC runs a fulfillment warehouse in Phoenix, rated in 8292 with an office in 8810. Its policy with Pacific Crest ran from 1 January 2025 to 1 January 2026.

| Period | Employer of record | Workers' compensation | In the audit |
| --- | --- | --- | --- |
| January to March 2025 | Desert Sun, on its own payroll | Desert Sun's policy | Rated, with F1 by class against the full-year estimates |
| April to December 2025 | Saguaro HR Partners, under a client service agreement | Saguaro's master policy, if the carrier accepted the client. No certificate or client endorsement shows it did | The invoiced wages are held under F9, with a request for proof of coverage |

The client service agreement makes Saguaro the employer of record and promises coverage under its master policy, subject to the carrier's acceptance of the client. Saguaro's account representative writes that Desert Sun was submitted and that the acceptance has not arrived. The insured's own payroll report treats all staff as covered from April.

The audit rates the first quarter and holds the rest. Because the estimates were for the full year, the outcome shows a large return of premium on the rated part, and the review decides the held wages.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Desert Sun Logistics LLC (ORG-0053) | named insured | 69-4109709 | 4420 West Buckeye Road, Phoenix AZ 85043 (street) | yes |
| Saguaro HR Partners, Inc. (ORG-0054) | staffing firm |  | 2800 North Central Avenue, Suite 1400, Phoenix AZ 85004 (street) | yes |
| Victor Arellano (PER-0039) | officer |  |  | yes |
| Victor Salas (PER-0079) | staffing firm officer |  |  | yes |
| Sonoran Desert Insurance (ORG-0056) | agent |  |  | no |
| Pacific Crest Indemnity Company (ORG-0057) | carrier |  | PO Box 60418, Sacramento CA 95860 (mailing) | no |
| Janet Cordova (PER-0038) | employee |  |  | no |
| Nadia Quintero (PER-0040) | employee |  |  | no |
| Joanna Pemberton (PER-0078) | staffing firm staff |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0053["Desert Sun Logistics LLC"]
  ORG0054["Saguaro HR Partners, Inc."]
  PER0039["Victor Arellano"]
  PER0079["Victor Salas"]
  PER0039 -->|officer of, Managing Member| ORG0053
  ORG0054 -->|staffing firm for| ORG0053
  PER0079 -->|officer of, Vice President, Sales| ORG0054
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Victor Arellano | officer of, Managing Member | Desert Sun Logistics LLC | audit records |
| Saguaro HR Partners, Inc. | staffing firm for | Desert Sun Logistics LLC | audit records |
| Victor Salas | officer of, Vice President, Sales | Saguaro HR Partners, Inc. | audit records |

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
| D001 | [Desert Sun audit records.pdf](documents/Desert%20Sun%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's email with the records |
| D002 | [941 Q1 2025 Desert Sun.pdf](documents/941%20Q1%202025%20Desert%20Sun.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2025. Scanned |
| D003 | [AZ DES report Q1 2025.pdf](documents/AZ%20DES%20report%20Q1%202025.pdf) | State wage report | PDF, 1 page | Arizona DES wage report, first quarter 2025 |
| D004 | [Desert Sun payroll register Jan-Mar 2025.xlsx](documents/Desert%20Sun%20payroll%20register%20Jan-Mar%202025.xlsx) | Payroll register | XLSX | The payroll register, January to March 2025 |
| D005 | [Saguaro client service agreement.pdf](documents/Saguaro%20client%20service%20agreement.pdf) | Staffing invoice or agreement | PDF, 1 page | The client service agreement with Saguaro HR Partners |
| D006 | [Saguaro invoices Apr-Dec 2025.pdf](documents/Saguaro%20invoices%20Apr-Dec%202025.pdf) | Staffing invoice or agreement | scanned PDF, 2 pages | Saguaro's invoice summary, April to December 2025. Scanned |
| D007 | [Payroll report form Desert Sun.pdf](documents/Payroll%20report%20form%20Desert%20Sun.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Planted: staff treated as covered from April. Scanned |
| D008 | [Information page WC-AZ-6640215.pdf](documents/Information%20page%20WC-AZ-6640215.pdf) | Policy information page | PDF, 1 page | The policy information page |
| D009 | [ACC entity information Desert Sun Logistics.pdf](documents/ACC%20entity%20information%20Desert%20Sun%20Logistics.pdf) | State annual registration | PDF, 1 page | Arizona's record for Desert Sun: active, warehousing and fulfillment, Victor Arellano as managing member |
| D010 | [RE Workers comp coverage for Desert Sun.eml](documents/RE%20Workers%20comp%20coverage%20for%20Desert%20Sun.eml) | Email | EML | Saguaro's account representative on the coverage still pending |
| D011 | [IMG_8841.jpg](documents/IMG_8841.jpg) | Form 941 | phone photograph |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 1 | missing | No certificate or client endorsement shows that the professional employer organization covered the worksite employees from April 1, 2025 | D005 | requested record, affects premium |
| DQ2 | 13 | conflicting | The payroll report states the professional employer organization covered all staff from April 1. The agreement makes coverage subject to underwriting acceptance | D007 | sent for review, affects premium |
| DQ3 | 16 | duplicated | The first quarter 941 arrived twice, once as a phone photo | D002, D011 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-AZ-8292 | confirmed | -263,574.00 | -7,775.43 |
| F1 Exposure differs from estimate | F1-AZ-8810 | confirmed | -73,076.88 | -102.31 |
| F8 Pay component error | F8-OT | confirmed | -1,387.00 | -41.13 |
| F9 Leased or temporary labor | F9-L01 | indeterminate | 345,750.44 | within class totals |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | AZ |  |  | 2,882.26 |
| experience mod | AZ |  | 1.0 | 2,882.26 |
| standard premium | AZ |  |  | 2,882.26 |
| premium discount | AZ |  |  | 2,882.26 |
| expense constant | AZ |  |  | 3,042.26 |
| terrorism | AZ |  |  | 3,060.76 |
| minimum premium | AZ |  |  | 3,060.76 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-F9-L01 | auditor | Confirm whether Saguaro HR Partners, Inc. covered its workers at the insured's premises, or charge the labor portion of its invoices | confirm: The auditor has asked the professional employer organization for its certificate and client endorsement. The invoiced wages stay held under F9 until they arrive. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c23-warehouse-peo-arizona. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 104 |
| Derived, with formula and every input verified | 85 |
| Carrier system record | 50 |
| Date printed where its validity says, and matching | 91 |
| Unverified | 0 |

The held finding, and one invoice as the payload carries it.

The held finding for the invoiced wages:

```json
{
  "instance_id": "F9-L01",
  "finding_id": "F9",
  "status": "indeterminate",
  "exposure_change": 345750.44,
  "missing_signals": [
    {
      "field": "leased_labor[L01].coverage",
      "who_supplies": "insured"
    }
  ]
}
```

The first invoice, its period and amount read from the statement row:

```json
{
  "invoice_ref": {
    "status": "stated",
    "raw": "SHR-58052",
    "value": "SHR-58052",
    "confidence": 0.98,
    "source": {
      "source_class": "document",
      "document_id": "D006",
      "page": 1,
      "box": [
        38.2,
        90.0,
        85.2,
        101.3
      ]
    }
  },
  "period_start": {
    "status": "stated",
    "raw": "04/01/2025 - 04/30/2025",
    "value": "2025-04-01",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D006",
      "page": 1,
      "box": [
        118.2,
        90.6,
        215.9,
        102.3
      ]
    }
  },
  "period_end": {
    "status": "stated",
    "raw": "04/01/2025 - 04/30/2025",
    "value": "2025-04-30",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D006",
      "page": 1,
      "box": [
        118.2,
        90.6,
        215.9,
        102.3
      ]
    }
  },
  "amount": {
    "status": "stated",
    "raw": "46,355.03",
    "value": 46355.03,
    "confidence": 0.98,
    "source": {
      "source_class": "document",
      "document_id": "D006",
      "page": 1,
      "box": [
        524.4,
        93.6,
        564.3,
        104.9
      ]
    }
  },
  "firm_covers_workers": {
    "status": "not_stated",
    "raw": null,
    "value": null,
    "confidence": null,
    "source": null
  }
}
```

## The quality check

tools/quality_check.py checked 11 files and 811 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 415 of 416 confirmed (356 exactly, 57 by OCR of the page, 2 by OCR of the value's region) | 0 | 1 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D006 page 1: OCR does not find '46,355.03'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
