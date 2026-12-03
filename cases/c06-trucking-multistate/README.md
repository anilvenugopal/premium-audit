# W6. Delta Line Freight, Inc.

A truckload carrier in Columbus, Mississippi, with drivers based in Mississippi and Alabama. Three contract drivers paid on 1099 work like employees, and about a fifth of the miles run through Tennessee, a state the policy does not list.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-MS-3317702, 2025-03-01 to 2026-03-01, states MS, AL |
| Carrier and agent | Peachstate Mutual Insurance Company, through Golden Triangle Insurance Agency |
| Outcome | Complete, auditor review needed |
| Final premium | 29,719.01, against a deposit of 25,499.14 |
| Adjustment | 4,219.87 |
| Files received | 18 files holding 29 documents |
| Planted data quality issues | 6 |

## The scenario

Delta Line Freight, Inc. hauls dry van freight between the Gulf South and the Midwest. Its policy with Peachstate Mutual ran from 1 March 2025 to 1 March 2026 and lists Mississippi and Alabama in Item 3A and no states in Item 3C. Long-distance drivers are rated in 7229, local drivers in 7228 and the office in 8810. Drivers are exempt from federal overtime, so the payroll shows none.

Three questions decide this audit:

| Question | What the records show | Treatment |
| --- | --- | --- |
| Are the three contract drivers employees? | They drive company trucks under the company's operating authority, are paid by the mile, carry no insurance of their own, and their W-9s give the tax classification of individuals, not businesses | Each is charged as an employee (F6) |
| Where was the work done? | The dispatch summary and the fuel tax returns both show about a fifth of long-distance miles in Tennessee | Tennessee is on neither Item 3A nor 3C. The Tennessee share is held for an auditor (F10), and the case goes to auditor review |
| How is payroll divided between Mississippi and Alabama? | Each driver's miles by state, from the dispatch summary | Payroll follows the miles |

The new records add independent evidence. The federal carrier registration shows eleven power units and eleven drivers, which counts the three contract drivers, and general freight as cargo. The fuel tax returns give the fleet's miles by state each quarter. A settlement statement shows how one contract driver is paid: by the loaded mile, over loads through Tennessee, Georgia and Texas, less escrow and a fuel advance, netting to a payment in the ledger.

The third-quarter fuel tax return reports 1,850 more Tennessee miles than the dispatch summary. The audit notes the conflict and keeps to the dispatch summary for the state split.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Delta Line Freight, Inc. (ORG-0035) | named insured | 28-1218490 | 2100 Highway 45 North, Columbus MS 39705 (street) | yes |
| Wade Pruitt (PER-0012) | officer |  |  | yes |
| Curtis Langley (PER-0014) | payee 1099 | SSN ending 2210 | 412 Pine Bluff Rd, Vernon AL 35592 (street) | yes |
| Jamal Whitfield (PER-0015) | payee 1099 | SSN ending 2247 | 88 County Road 21, Aliceville AL 35442 (street) | yes |
| Ronnie Estes (PER-0016) | payee 1099 | SSN ending 2284 | 1704 Lehmberg Rd, Columbus MS 39702 (street) | yes |
| Peachstate Mutual Insurance Company (ORG-0012) | carrier |  | PO Box 7720, Macon GA 31209 (mailing) | no |
| Golden Triangle Insurance Agency (ORG-0043) | agent |  |  | no |
| Brenda Coker (PER-0013) | employee |  |  | no |
| Marcus Odom (PER-0017) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0035["Delta Line Freight, Inc."]
  PER0012["Wade Pruitt"]
  PER0014["Curtis Langley"]
  PER0015["Jamal Whitfield"]
  PER0016["Ronnie Estes"]
  PER0012 -->|officer of, President| ORG0035
  PER0014 -->|paid on 1099 by| ORG0035
  PER0015 -->|paid on 1099 by| ORG0035
  PER0016 -->|paid on 1099 by| ORG0035
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Wade Pruitt | officer of, President | Delta Line Freight, Inc. | audit records |
| Curtis Langley | paid on 1099 by | Delta Line Freight, Inc. | audit records |
| Jamal Whitfield | paid on 1099 by | Delta Line Freight, Inc. | audit records |
| Ronnie Estes | paid on 1099 by | Delta Line Freight, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-03-01, 2026-03-01
  section Claims
  MS-25-20117 truck driver :milestone, 2025-10-03, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Delta Line audit paperwork.pdf](documents/Delta%20Line%20audit%20paperwork.pdf) | Email | PDF, 1 page | The bookkeeper's note with the records |
| D002 | [scan_0415.pdf](documents/scan_0415.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2025, scanned |
| D003 | [scan_0415.pdf](documents/scan_0415.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2025 |
| D004 | [scan_0415.pdf](documents/scan_0415.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025 |
| D005 | [scan_0415.pdf](documents/scan_0415.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025 |
| D006 | [MS wage reports 2025.pdf](documents/MS%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Mississippi wage report, first quarter 2025 |
| D007 | [MS wage reports 2025.pdf](documents/MS%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Mississippi wage report, second quarter 2025 |
| D008 | [MS wage reports 2025.pdf](documents/MS%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Mississippi wage report, third quarter 2025 |
| D009 | [MS wage reports 2025.pdf](documents/MS%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Mississippi wage report, fourth quarter 2025 |
| D010 | [AL wage reports 2025.pdf](documents/AL%20wage%20reports%202025.pdf) | State wage report | scanned PDF, 1 page | Alabama wage report, first quarter 2025, scanned |
| D011 | [AL wage reports 2025.pdf](documents/AL%20wage%20reports%202025.pdf) | State wage report | scanned PDF, 1 page | Alabama wage report, second quarter 2025 |
| D013 | [AL wage reports 2025.pdf](documents/AL%20wage%20reports%202025.pdf) | State wage report | scanned PDF, 1 page | Alabama wage report, fourth quarter 2025. The third quarter report is missing, as planted |
| D014 | [Delta Line payroll register 2025.xlsx](documents/Delta%20Line%20payroll%20register%202025.xlsx) | Payroll register | XLSX | The 2025 payroll register. Planted: a third-quarter total 2,500.00 too high |
| D015 | [Payroll journal Q1 2026.pdf](documents/Payroll%20journal%20Q1%202026.pdf) | Payroll register | PDF, 2 pages | The check-date journal for January to March 2026 |
| D016 | [Dispatch miles by state 2025-2026.pdf](documents/Dispatch%20miles%20by%20state%202025-2026.pdf) | Job list | scanned PDF, 2 pages | Driver miles by state and quarter, contract drivers included. Planted: it runs past the policy period. Scanned |
| D017 | [Vendor detail - contract drivers Jan25-Apr26.csv](documents/Vendor%20detail%20-%20contract%20drivers%20Jan25-Apr26.csv) | General ledger | CSV | The vendor ledger of contract driver settlements, January 2025 to April 2026 |
| D018 | [2025 1099-NEC contract drivers.pdf](documents/2025%201099-NEC%20contract%20drivers.pdf) | Form 1099-NEC | PDF, 1 page | The 1099-NEC forms issued to the three contract drivers, three to a page |
| D019 | [Contract driver agreement.pdf](documents/Contract%20driver%20agreement.pdf) | Contract driver agreement | PDF, 1 page | The contract driver agreement |
| D020 | [Payroll report form Delta Line.pdf](documents/Payroll%20report%20form%20Delta%20Line.pdf) | Insured payroll report | faxed PDF, 1 page | The insured's payroll report. Planted: contract drivers and Tennessee left out. Faxed |
| D021 | [Information page WC-MS-3317702.pdf](documents/Information%20page%20WC-MS-3317702.pdf) | Policy information page | PDF, 1 page | The policy information page: Mississippi and Alabama in Item 3A, nothing in Item 3C |
| D022 | [FMCSA company snapshot USDOT 3401276.pdf](documents/FMCSA%20company%20snapshot%20USDOT%203401276.pdf) | Federal motor carrier registration | PDF, 1 page | The federal motor carrier registration: authority, cargo, power units and drivers |
| D023 | [MS annual report Delta Line Freight 2025.pdf](documents/MS%20annual%20report%20Delta%20Line%20Freight%202025.pdf) | State annual registration | PDF, 1 page | The Mississippi annual report, naming Wade Pruitt as president |
| D024 | [IFTA returns 2025.pdf](documents/IFTA%20returns%202025.pdf) | Quarterly fuel tax return | scanned PDF, 4 pages | Fuel tax returns for the four quarters of 2025, miles by state. Planted: third-quarter Tennessee miles differ. Scanned |
| D025 | [W-9s for contract drivers.eml](documents/W-9s%20for%20contract%20drivers.eml) | Email | EML | The bookkeeper's email sending the drivers' W-9s |
| D026 | [W-9s for contract drivers.eml](documents/W-9s%20for%20contract%20drivers.eml) | Form W-9 | attachment W9 Langley.pdf inside the email | Curtis Langley's W-9, attached to the email |
| D027 | [W-9s for contract drivers.eml](documents/W-9s%20for%20contract%20drivers.eml) | Form W-9 | attachment W9 Whitfield.pdf inside the email | Jamal Whitfield's W-9, attached to the email |
| D028 | [W-9s for contract drivers.eml](documents/W-9s%20for%20contract%20drivers.eml) | Form W-9 | attachment W9 Estes.pdf inside the email | Ronnie Estes's W-9, attached to the email |
| D029 | [Settlement C Langley 08-22-2025.pdf](documents/Settlement%20C%20Langley%2008-22-2025.pdf) | A contract driver's settlement statement | PDF, 1 page | Curtis Langley's settlement for 4 to 17 August 2025: loads, miles, pay by the mile and deductions |
| D030 | [MDES report Q2 fax.pdf](documents/MDES%20report%20Q2%20fax.pdf) | State wage report | faxed PDF, 1 page | The second-quarter Mississippi wage report again, by fax. Planted duplicate |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 18 | quality | The third quarter total in the register is 2,500.00 higher than its check date totals | D014 | corrected value, affects premium |
| DQ1 | 16 | duplicated | The second quarter Mississippi wage report arrived twice, once by fax | D007, D030 | counted once |
| DQ2 | 1 | missing | The third quarter Alabama wage report is missing. The 941 and the register cover the quarter | D012 | used independent source |
| DQ4 | 13 | conflicting | The payroll report leaves out the contract drivers and places all long distance payroll in Mississippi and Alabama | D020 | used independent source, affects premium |
| DQ5 | 2 | quality | The dispatch summary covers January 2025 to March 2026. Miles outside the policy period are left out of the state split | D016 | corrected value, affects premium |
| DQ6 | 13 | conflicting | The third quarter fuel tax return reports 1,850 more Tennessee miles than the dispatch summary. The state split keeps to the dispatch summary, and Tennessee is already held for an auditor | D024 | no effect |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-AL-7229 | confirmed | 80,299.20 | 5,506.92 |
| F1 Exposure differs from estimate | F1-MS-7228 | confirmed | 1,320.00 | 66.29 |
| F1 Exposure differs from estimate | F1-MS-7229 | confirmed | -14,948.26 | -950.89 |
| F1 Exposure differs from estimate | F1-MS-8810 | confirmed | 4,759.80 | 8.22 |
| F6 Independent contractor | F6-P-LANGLEY | confirmed | 61,710.98 | 3,029.27 |
| F6 Independent contractor | F6-P-WHITFIELD | confirmed | 61,543.73 | 3,021.06 |
| F6 Independent contractor | F6-P-ESTES | confirmed | 64,143.95 | 3,148.70 |
| F10 Unlisted state or federal exposure | F10-TN-7229 | indeterminate | 100,087.72 | within class totals |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | MS |  |  | 29,074.54 |
| experience mod | MS |  | 1.08 | 31,400.50 |
| standard premium | MS |  |  | 31,400.50 |
| premium discount | MS |  |  | 29,453.05 |
| expense constant | AL |  |  | 29,613.05 |
| terrorism | MS |  |  | 29,719.01 |
| minimum premium | MS |  |  | 29,719.01 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-F10 | underwriting | Decide how payroll for work in TN is treated, and whether Item 3C needs amending | confirm: Underwriting will amend Item 3C to list Tennessee at renewal. The Tennessee payroll stays held in this audit. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c06-trucking-multistate. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 552 |
| Derived, with formula and every input verified | 325 |
| Carrier system record | 105 |
| Date printed where its validity says, and matching | 261 |
| Unverified | 0 |

Three values show how W6's evidence is traced.

Whether a contract driver has a business of his own. The judgement cites the tax classification box on his W-9:

```json
{
  "status": "stated",
  "raw": null,
  "value": false,
  "confidence": null,
  "source": {
    "source_class": "derived",
    "formula": "The W-9 gives the federal tax classification of an individual, not a business",
    "parts": [
      {
        "document_id": "D026",
        "raw": "Individual or sole proprietor",
        "page": 1,
        "box": [
          48,
          149,
          186.8,
          161
        ],
        "attachment": "W9 Langley.pdf"
      }
    ]
  }
}
```

Tennessee miles on the third-quarter fuel tax return, as labelled on the scanned page. The page was scanned upside down, and its boxes turned with it:

```json
{
  "field": "row[TN].miles",
  "raw": "40,962",
  "page": 3,
  "box": [
    357.1,
    605.0,
    389.8,
    616.8
  ]
}
```

The net pay on the settlement statement, which equals the ledger payment of 22 August 2025:

```json
{
  "field": "net_settlement",
  "raw": "2,294.78",
  "page": 1,
  "box": [
    529.4,
    257.5,
    562.0,
    268.0
  ]
}
```

## The quality check

tools/quality_check.py checked 18 files and 3897 labelled values.

| Check | What it confirms | Errors | Warnings |
| --- | --- | --- | --- |
| files | Every file opens, and files and labels match | 0 | 0 |
| labels | Each labelled value is in its file where the label says | 0 | 6 |
| schemas | Payload and result validate | 0 | 0 |
| provenance | Every value is traced | 0 | 0 |
| parties | Every printed party fact is in the master | 0 | 0 |
| dates | No printed date after the audit | 0 | 0 |
| wording | No forbidden wording | 0 | 0 |
| cross source | Claims, policy extract and information page agree with the master | 0 | 0 |
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1507 of 1507 confirmed (924 exactly, 579 by OCR of the page, 4 by OCR of the value's region) | 0 | 0 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D003 p4 line_1: OCR reads 'th', label says '11'
- D004 p7 line_1: OCR reads 'he', label says '11'
- D020 p1 class_rows[0].payroll: OCR reads '16" COC', label says '168,000'
- D024 p4 row[TN].jurisdiction: OCR reads 'rh', label says 'TN'
- D030 p1 employee_ssn[0]: OCR reads '139.4]. 2 34€', label says '939-41-2346'
- D030 p1 employee_wages[4]: OCR reads '1t 488.9', label says '11,480.00'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
