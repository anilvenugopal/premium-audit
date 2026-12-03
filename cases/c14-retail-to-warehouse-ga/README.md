# W14. Peach Belt Supply Co.

A home goods store in Augusta, Georgia, that closed its retail floor in July 2025 and reopened in August as a distribution warehouse for a client, with the same staff. An endorsement changed the class on 4 August, and the audit splits each worker's pay at that date.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-GA-7740158, 2025-03-01 to 2026-03-01, states GA |
| Carrier and agent | Peachstate Mutual Insurance Company, through Augusta Business Insurance |
| Outcome | Complete, additional premium |
| Final premium | 8,566.28, against a deposit of 7,861.45 |
| Adjustment | 704.83 |
| Files received | 11 files holding 18 documents |
| Planted data quality issues | 3 |

## The scenario

Peach Belt Supply Co. ran a retail home goods store, rated in Georgia class 8017, with its office in 8810. Its policy with Peachstate Mutual ran from 1 March 2025 to 1 March 2026.

| Date | Event | Record |
| --- | --- | --- |
| 21 July 2025 | Peach Belt signs a warehouse services agreement with Carolina Home Centers, to store and ship home goods for the client's stores from 4 August | The agreement |
| End of July 2025 | The retail floor closes | The bookkeeper's email |
| 4 August 2025 | The building reopens as a distribution warehouse with the same staff. An endorsement moves the staff from 8017 to 8292 | The endorsement and the information page |

Payroll is cut by check date. The check of 1 August pays for work before the change and stays in 8017. From the check of 15 August, each worker's pay is in 8292, and the audit raises F3 for each worker who moved. The insured's own payroll report keeps everyone in 8017 all year, and the prior audit and the underwriting submission describe retail only. The retail sales by department for March to July show no merchandise above half of sales (furniture is the largest at 36.5 percent), so the mercantile classification rule puts the retail store in the class for stores not otherwise classified, 8017, which is the class the insured had.

For the party matching service, W14 carries a shared executive. Daniel Kessler is Peach Belt's president, and in W1 he is the managing member of Summit Roofing LLC. Both companies are insured by the same carrier and both are properly insured, so the service should note the link and hold neither audit.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Peach Belt Supply Co. (ORG-0067) | named insured | 17-4676951 | 3110 Washington Road, Augusta GA 30907 (street) | yes |
| Daniel Kessler (PER-0001) | officer |  |  | yes |
| Peachstate Mutual Insurance Company (ORG-0012) | carrier |  | PO Box 7720, Macon GA 31209 (mailing) | no |
| Augusta Business Insurance (ORG-0080) | agent |  |  | no |
| Carolina Home Centers, Inc. (ORG-0090) | customer |  | 2200 Westinghouse Boulevard, Charlotte NC 28273 (street) | no |
| Dwight Coleman (PER-0058) | employee |  |  | no |
| Sherry Pope (PER-0059) | employee |  |  | no |
| Celia Whitmore (PER-0076) | customer officer |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0067["Peach Belt Supply Co."]
  ORG0090["Carolina Home Centers, Inc."]
  PER0001["Daniel Kessler"]
  PER0076["Celia Whitmore"]
  PER0001 -->|officer of, President| ORG0067
  PER0076 -->|officer of, Vice President, Logistics| ORG0090
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Daniel Kessler | officer of, President | Peach Belt Supply Co. | audit records |
| Celia Whitmore | officer of, Vice President, Logistics | Carolina Home Centers, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-03-01, 2026-03-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Peach Belt - audit records.pdf](documents/Peach%20Belt%20-%20audit%20records.pdf) | Email | PDF, 1 page | The bookkeeper's email explaining the change to a warehouse |
| D002 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | State wage report | scanned PDF, 1 page |  |
| D007 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | State wage report | scanned PDF, 1 page |  |
| D008 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | State wage report | scanned PDF, 1 page |  |
| D009 | [scan_peachbelt_941.pdf](documents/scan_peachbelt_941.pdf) | State wage report | scanned PDF, 1 page |  |
| D010 | [Peach Belt register 2025.xlsx](documents/Peach%20Belt%20register%202025.xlsx) | Payroll register | XLSX | The payroll register, March 2025 to February 2026. Planted: two gross pay cells stored as text |
| D011 | [Check journal Jan-Mar 2026.pdf](documents/Check%20journal%20Jan-Mar%202026.pdf) | Payroll register | PDF, 3 pages | The check journal for January to March 2026 |
| D012 | [Endorsement 08-04-2025 class change.pdf](documents/Endorsement%2008-04-2025%20class%20change.pdf) | Other | PDF, 1 page | The endorsement changing the class from 8017 to 8292 on 4 August 2025 |
| D013 | [Payroll report form Peach Belt.pdf](documents/Payroll%20report%20form%20Peach%20Belt.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Planted: everyone in 8017 all year. Scanned |
| D014 | [Information page WC-GA-7740158.pdf](documents/Information%20page%20WC-GA-7740158.pdf) | Policy information page | PDF, 1 page | The policy information page, with the class change endorsement in its forms schedule |
| D015 | [GA annual registration Peach Belt 2025.pdf](documents/GA%20annual%20registration%20Peach%20Belt%202025.pdf) | State annual registration | PDF, 1 page | The Georgia annual registration, naming Daniel Kessler as president and secretary |
| D016 | [Warehouse services agreement - Carolina Home Centers.pdf](documents/Warehouse%20services%20agreement%20-%20Carolina%20Home%20Centers.pdf) | Service or facility use agreement | PDF, 1 page | The warehouse services agreement with Carolina Home Centers, from 4 August 2025 |
| D017 | [Mezzanine job log August 2025.pdf](documents/Mezzanine%20job%20log%20August%202025.pdf) | Other | PDF, 1 page |  |
| D018 | [Retail sales by department Mar-Jul 2025.pdf](documents/Retail%20sales%20by%20department%20Mar-Jul%202025.pdf) | Other | PDF, 1 page | The store's retail sales by department for March to July 2025. No department gives more than half of sales |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 9 | quality | Two gross pay cells in the register are stored as text | D010 | corrected value |
| DQ1 | 13 | conflicting | The payroll report places all store and warehouse staff in 8017 for the whole year. The endorsement moves them to 8292 from 08/04/2025 | D013 | used independent source, affects premium |
| DQ2 | 12 | conflicting | The prior audit and the underwriting submission describe retail only. The current records show the change to warehouse operations | D013 | no effect |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-GA-5403 | confirmed | 4,960.00 | 281.73 |
| F1 Exposure differs from estimate | F1-GA-8017 | confirmed | -46,809.53 | -599.16 |
| F1 Exposure differs from estimate | F1-GA-8292 | confirmed | 32,808.05 | 1,023.61 |
| F8 Pay component error | F8-OT | confirmed | -3,443.25 | -107.94 |
| F3 Wrong classification | F3-100-20250815 | confirmed | 18,972.00 | 349.09 |
| F3 Wrong classification | F3-101-20250815 | confirmed | 18,210.00 | 335.07 |
| F3 Wrong classification | F3-102-20250815 | confirmed | 19,520.00 | 359.17 |
| F3 Wrong classification | F3-103-20250815 | confirmed | 18,510.00 | 340.59 |
| F3 Wrong classification | F3-104-20250815 | confirmed | 17,951.00 | 330.30 |
| F3 Wrong classification | F3-105-20250815 | confirmed | 17,546.00 | 322.85 |
| F3 Wrong classification | F3-105-20250829 | confirmed | 1,240.00 | 54.56 |
| F3 Wrong classification | F3-106-20250815 | confirmed | 16,667.50 | 306.68 |
| F3 Wrong classification | F3-106-20250829 | confirmed | 1,180.00 | 51.92 |
| F3 Wrong classification | F3-107-20250815 | confirmed | 18,975.00 | 349.14 |
| F3 Wrong classification | F3-107-20250829 | confirmed | 1,320.00 | 58.08 |
| F3 Wrong classification | F3-108-20250815 | confirmed | 17,995.00 | 331.11 |
| F3 Wrong classification | F3-108-20250829 | confirmed | 1,220.00 | 53.68 |
| F3 Wrong classification | F3-201-20250815 | confirmed | 33,461.55 | 615.70 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | GA |  |  | 8,347.78 |
| experience mod | GA |  | 1.0 | 8,347.78 |
| standard premium | GA |  |  | 8,347.78 |
| premium discount | GA |  |  | 8,347.78 |
| expense constant | GA |  |  | 8,507.78 |
| terrorism | GA |  |  | 8,566.28 |
| minimum premium | GA |  |  | 8,566.28 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 290 |
| Derived, with formula and every input verified | 156 |
| Carrier system record | 73 |
| Date printed where its validity says, and matching | 147 |
| Unverified | 0 |

Two values show W14's evidence.

One worker's class change, with its premium change computed with and without it:

```json
{
  "instance_id": "F3-100-20250815",
  "finding_id": "F3",
  "status": "confirmed",
  "state": "GA",
  "class_code": "8292",
  "exposure_change": 18972.0,
  "premium_change": 349.08
}
```

Daniel Kessler as the matching request sends him, with his address from the Georgia registration:

```json
{
  "party_id": "P2",
  "kind": "person",
  "names": [
    {
      "name": "Daniel Kessler",
      "type": "as_printed",
      "evidence": "officers[0].name"
    }
  ],
  "roles": [
    "officer"
  ],
  "addresses": [
    {
      "street": "3110 Washington Road",
      "city": "Augusta",
      "state": "GA",
      "zip": "30907",
      "use": "street",
      "evidence": "officers[0].addresses[0].address"
    }
  ]
}
```

## The quality check

tools/quality_check.py checked 11 files and 3191 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1126 of 1128 confirmed (1081 exactly, 43 by OCR of the page, 2 by OCR of the value's region) | 0 | 2 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D003 page 4: OCR does not find '88,214.48'
- D005 page 10: OCR does not find '97,074.98'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
