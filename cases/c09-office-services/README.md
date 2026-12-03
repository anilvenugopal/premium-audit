# W9. Commonwealth Office Solutions, Inc.

An office services company in Richmond, Virginia, with a clean audit and no material change. Its interest lies outside the audit: in October 2025 its president formed another company at the same suite, which only the public registry shows.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, telephone audit |
| Policy | WC-VA-2208815, 2025-04-01 to 2026-04-01, states VA |
| Carrier and agent | Peachstate Mutual Insurance Company, through Capital City Insurance Group |
| Outcome | Complete, no material change |
| Final premium | 2,569.68, against a deposit of 2,125.95 |
| Adjustment | 443.73 |
| Files received | 11 files holding 20 documents |
| Planted data quality issues | 1 |

## The scenario

Commonwealth Office Solutions, Inc. runs business process and office services from Suite 1100 at 901 East Byrd Street in Richmond. Its policy with Peachstate Mutual ran from 1 April 2025 to 1 April 2026 and charged three Virginia classes:

| Class | Applies to | Staff |
| --- | --- | --- |
| 8810 | Clerical office employees | Twelve team leads and office associates |
| 8742 | Outside salespersons | Three account executives |
| 8803 | Office systems consultants who travel to client premises | Two systems consultants |

The records agree with each other and with the insured's report, so the audit makes only small adjustments for the difference between estimated and actual payroll and closes with no material change. The mileage log, attached to the team lead's email, shows the sales and consulting staff visiting clients around Virginia, which supports their classes.

For the party matching service, W9 tests a successor company found during a clean audit. On 15 October 2025, mid-term, Stephanie Moreau, the president, formed Commonwealth Office Partners LLC at the insured's own suite. Nothing in the audit records mentions it. The lease puts the suite in the records, and the registry gives the new company the same address and the same officer. The service should report a successor company, which holds the audit for an auditor without changing the premium. It should also find no link to the landlord, Riverfront Tower Associates LP.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Commonwealth Office Solutions, Inc. (ORG-0063) | named insured | 78-8167589 | 901 East Byrd Street, Suite 1100, Richmond VA 23219 (street) | yes |
| Riverfront Tower Associates LP (ORG-0088) | landlord |  | 1021 East Cary Street, Suite 400, Richmond VA 23219 (street) | yes |
| Stephanie Moreau (PER-0043) | officer |  |  | yes |
| Peachstate Mutual Insurance Company (ORG-0012) | carrier |  | PO Box 7720, Macon GA 31209 (mailing) | no |
| Capital City Insurance Group (ORG-0074) | agent |  |  | no |
| Allison Whitaker (PER-0044) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0063["Commonwealth Office Solutions, Inc."]
  ORG0088["Riverfront Tower Associates LP"]
  PER0043["Stephanie Moreau"]
  PER0043 -->|officer of, President| ORG0063
  ORG0088 -->|none| ORG0063
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Stephanie Moreau | officer of, President | Commonwealth Office Solutions, Inc. | audit records |
| Riverfront Tower Associates LP | none | Commonwealth Office Solutions, Inc. | neither |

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
| D001 | [Commonwealth Office Solutions - audit documents.pdf](documents/Commonwealth%20Office%20Solutions%20-%20audit%20documents.pdf) | Email | PDF, 1 page | The team lead's email with the records. Everyone works from the office except the sales team and the consultants |
| D002 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2025 |
| D003 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2025 |
| D004 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | Form 941 | PDF, 3 pages | Form 941, fourth quarter 2025 |
| D005 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026 |
| D006 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | State wage report | PDF, 1 page | Virginia wage report, second quarter 2025 |
| D007 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | State wage report | PDF, 1 page | Virginia wage report, third quarter 2025 |
| D008 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | State wage report | PDF, 1 page | Virginia wage report, fourth quarter 2025 |
| D009 | [COS 941 and VEC reports.pdf](documents/COS%20941%20and%20VEC%20reports.pdf) | State wage report | PDF, 1 page | Virginia wage report, first quarter 2026 |
| D010 | [Payroll register Apr 2025 - Mar 2026.xlsx](documents/Payroll%20register%20Apr%202025%20-%20Mar%202026.xlsx) | Payroll register | XLSX | The payroll register for April 2025 to March 2026, by department |
| D011 | [2025 W-3 transmittal.pdf](documents/2025%20W-3%20transmittal.pdf) | Form W-3 | PDF, 1 page | Form W-3 for 2025 |
| D012 | [Officer resolution 2025.pdf](documents/Officer%20resolution%202025.pdf) | Officer record | PDF, 1 page | The board resolution of 2025 on the president's salary |
| D013 | [Payroll report form COS.pdf](documents/Payroll%20report%20form%20COS.pdf) | Insured payroll report | PDF, 1 page | The insured's payroll report by class |
| D014 | [Information page WC-VA-2208815.pdf](documents/Information%20page%20WC-VA-2208815.pdf) | Policy information page | PDF, 1 page | The policy information page with the three Virginia classes |
| D015 | [VA SCC annual report Commonwealth Office Solutions 2025.pdf](documents/VA%20SCC%20annual%20report%20Commonwealth%20Office%20Solutions%202025.pdf) | State annual registration | PDF, 1 page | The Virginia annual report, naming Stephanie Moreau as president and director |
| D016 | [RE Where our staff work.eml](documents/RE%20Where%20our%20staff%20work.eml) | Email | EML | The team lead's email explaining where staff work, with two attachments |
| D017 | [RE Where our staff work.eml](documents/RE%20Where%20our%20staff%20work.eml) | Lease | attachment Office lease Suite 1100.docx inside the email | The office lease for Suite 1100, as a Word file attached to the email |
| D018 | [RE Where our staff work.eml](documents/RE%20Where%20our%20staff%20work.eml) | Mileage or travel log | attachment Mileage log Apr25-Mar26.xlsx inside the email | The mileage log of client visits for the policy year, a spreadsheet attached to the email |
| D019 | [Payroll register 2024.xlsx](documents/Payroll%20register%202024.xlsx) | Payroll register | XLSX |  |
| D020 | [Job description - Day Care Teacher.pdf](documents/Job%20description%20-%20Day%20Care%20Teacher.pdf) | Job description | PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 2 | quality | The office manager also sent the 2024 payroll register by mistake. It covers 2024, before the policy period, and is set aside | D019 | no effect |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-VA-8742 | confirmed | 1,000.12 | 2.76 |
| F1 Exposure differs from estimate | F1-VA-8803 | confirmed | -8,000.00 | -4.56 |
| F1 Exposure differs from estimate | F1-VA-8810 | confirmed | -2,401.22 | -2.74 |
| F1 Exposure differs from estimate | F1-VA-99010 | confirmed | 44,000.06 | 443.08 |
| F3 Wrong classification | F3-120 | confirmed | 23,000.12 | 205.39 |
| F3 Wrong classification | F3-121 | confirmed | 20,999.94 | 187.53 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | VA |  |  | 2,322.62 |
| experience mod | VA |  | 0.95 | 2,206.49 |
| standard premium | VA |  |  | 2,206.49 |
| premium discount | VA |  |  | 2,206.49 |
| expense constant | VA |  |  | 2,366.49 |
| terrorism | VA |  |  | 2,569.68 |
| minimum premium | VA |  |  | 2,569.68 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 386 |
| Derived, with formula and every input verified | 93 |
| Carrier system record | 78 |
| Date printed where its validity says, and matching | 79 |
| Unverified | 0 |

Two values show the evidence W9 adds.

The landlord, an other party the records name, with its address cited to the lease paragraph that prints it:

```json
{
  "party_ref": "OP-L1",
  "role": "landlord",
  "related_to": "E1",
  "name": {
    "status": "stated",
    "raw": "This lease is made on November 14, 2022 between Riverfront Tower Associates LP, 1021 East Cary Street, Suite 400, Richmond, VA 23219 (\"Landlord\"), and Commonwealth Office Solutions, Inc., a Virginia corporation (\"Tenant\").",
    "value": "Riverfront Tower Associates LP",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D017",
      "paragraph": 2,
      "attachment": "Office lease Suite 1100.docx"
    }
  }
}
```

The first trip in the mileage log, each cell labelled where it sits in the attached spreadsheet:

```json
[
  {
    "field": "row[T-001].trip",
    "raw": "T-001",
    "sheet": "Mileage",
    "cell": "A6"
  },
  {
    "field": "row[T-001].date",
    "raw": "04/07/2025",
    "sheet": "Mileage",
    "cell": "B6"
  },
  {
    "field": "row[T-001].employee",
    "raw": "Priya Raman",
    "sheet": "Mileage",
    "cell": "C6"
  },
  {
    "field": "row[T-001].destination",
    "raw": "Roanoke VA",
    "sheet": "Mileage",
    "cell": "D6"
  },
  {
    "field": "row[T-001].purpose",
    "raw": "Client onboarding",
    "sheet": "Mileage",
    "cell": "E6"
  },
  {
    "field": "row[T-001].miles",
    "raw": "382",
    "sheet": "Mileage",
    "cell": "F6"
  },
  {
    "field": "row[T-001].reimbursed",
    "raw": "267.40",
    "sheet": "Mileage",
    "cell": "G6"
  }
]
```

## The quality check

tools/quality_check.py checked 11 files and 8045 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 2220 of 2220 confirmed (2220 exactly, 0 by OCR of the page, 0 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
