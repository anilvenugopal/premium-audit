# W8. Cactus Corner Market, Inc.

A convenience store in Mesa, Arizona, whose policy was cancelled for non-payment in July 2025. The insured never answered two requests for its records, the second sent by certified mail and signed for. No audit can be made, and the noncompliance charge applies.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, mail audit |
| Policy | WC-AZ-5520734, 2025-01-01 to 2026-01-01, states AZ |
| Carrier and agent | Pacific Crest Indemnity Company, through Sonoran Desert Insurance |
| Outcome | Non-compliant |
| Final premium | 5,649.60, against a deposit of 2,824.80 |
| Adjustment | 4,140.46 |
| Files received | 8 files holding 8 documents |
| Planted data quality issues | 0 |

## The scenario

Cactus Corner Market, Inc. runs a grocery and convenience store on East Main Street in Mesa. Its policy with Pacific Crest ran from 1 January 2025 and was cancelled by the carrier for non-payment on 15 July 2025. The policy carries the Audit Noncompliance Charge Endorsement, WC 00 04 24, from inception.

The file holds only the carrier's own papers, because the insured sent nothing:

| Date | Record |
| --- | --- |
| 25 June 2025 | Notice of cancellation, effective 15 July, for non-payment |
| 5 August 2025 | First request for the payroll records |
| 22 August 2025 | Telephone attempt, in the activity log |
| 8 September 2025 | Second request, by certified mail |
| 11 September 2025 | The return receipt, signed by Rafael Ochoa |
| 30 September 2025 | The Arizona Corporation Commission's record, printed by the auditor: the company is active, a retail grocery and convenience store |
| 8 October 2025 | The audit closes as non-compliant |

With no records, no audit can be made. The charge is the Arizona multiple in the reference pack times the estimated annual premium, and the return premium credited at cancellation shows as interim billing. If the insured later sends its records, an audit replaces the charge.

For the party matching service, W8 is the first half of the successor test. A new company, Cactus Corner Grocery LLC, is formed at the same address under the same officer in August 2025, after the cancellation, and applies for its own policy in W24.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Cactus Corner Market, Inc. (ORG-0050) | named insured | 96-1521321 | 2731 East Main Street, Mesa AZ 85213 (street) | yes |
| Rafael Ochoa (PER-0032) | officer |  |  | yes |
| Sonoran Desert Insurance (ORG-0056) | agent |  |  | no |
| Pacific Crest Indemnity Company (ORG-0057) | carrier |  | PO Box 60418, Sacramento CA 95860 (mailing) | no |
| Hector Aguilar (PER-0033) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0050["Cactus Corner Market, Inc."]
  PER0032["Rafael Ochoa"]
  PER0032 -->|officer of, President| ORG0050
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Rafael Ochoa | officer of, President | Cactus Corner Market, Inc. | audit records |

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
| D001 | [WC 00 04 24 Audit Noncompliance Charge Endorsement.pdf](documents/WC%2000%2004%2024%20Audit%20Noncompliance%20Charge%20Endorsement.pdf) | Endorsement | PDF, 1 page | The Audit Noncompliance Charge Endorsement, WC 00 04 24, attached at inception |
| D002 | [Notice of cancellation WC-AZ-5520734.pdf](documents/Notice%20of%20cancellation%20WC-AZ-5520734.pdf) | Notice of cancellation from an insurer | PDF, 1 page | The notice cancelling the policy on 15 July 2025 for non-payment |
| D003 | [Audit request 08-05-2025.pdf](documents/Audit%20request%2008-05-2025.pdf) | Audit request | PDF, 1 page | The first request for payroll records, 5 August 2025 |
| D004 | [Second request certified 09-08-2025.pdf](documents/Second%20request%20certified%2009-08-2025.pdf) | Audit request | PDF, 1 page | The second request, sent by certified mail on 8 September 2025 |
| D005 | [Audit activity log.pdf](documents/Audit%20activity%20log.pdf) | Audit activity log | PDF, 1 page | The audit activity log: the requests, the call and the closing |
| D006 | [Information page WC-AZ-5520734.pdf](documents/Information%20page%20WC-AZ-5520734.pdf) | Policy information page | PDF, 1 page | The policy information page, with the noncompliance charge endorsement in the schedule of forms |
| D007 | [Return receipt 9590 9402 8814 5112.pdf](documents/Return%20receipt%209590%209402%208814%205112.pdf) | Certified mail return receipt | scanned PDF, 2 pages | The certified mail return receipt, signed by Rafael Ochoa on 11 September 2025. Scanned |
| D008 | [ACC entity information Cactus Corner Market.pdf](documents/ACC%20entity%20information%20Cactus%20Corner%20Market.pdf) | State annual registration | PDF, 1 page | The Arizona Corporation Commission's record: active, retail grocery and convenience store, Rafael Ochoa as president |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| assessment | AZ |  | 2.0 | 5,649.60 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 1 |
| Derived, with formula and every input verified | 19 |
| Carrier system record | 55 |
| Date printed where its validity says, and matching | 2 |
| Unverified | 0 |

W8's evidence is the proof that the insured was asked and received the request.

The delivery date on the return receipt, as labelled on the scanned card:

```json
{
  "field": "delivery_date",
  "raw": "09/11/2025",
  "page": 1,
  "box": [
    327.5,
    155.2,
    385.2,
    167.8
  ]
}
```

The operations description, taken from the commission's character of business:

```json
{
  "status": "stated",
  "raw": null,
  "value": "Convenience and grocery store",
  "confidence": null,
  "source": {
    "source_class": "derived",
    "formula": "A summary of the operations the records show",
    "parts": [
      {
        "document_id": "D008",
        "raw": "Retail grocery and convenience store",
        "page": 1,
        "box": [
          330,
          141,
          498.6,
          152
        ]
      }
    ]
  }
}
```

## The quality check

tools/quality_check.py checked 8 files and 115 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 12 of 12 confirmed (10 exactly, 2 by OCR of the page, 0 by OCR of the value's region) | 0 | 0 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D007 p1 signature: OCR reads 'Ondbaok Wtken', label says 'Rafael Ochoa'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
