# W1. Summit Roofing LLC

A roofing contractor in Marietta, Georgia, audited in the field after a year in which it changed payroll companies, paid three subcontractors and moved its office manager onto job sites. The audit charges two of the subcontractors as uninsured and moves the office manager out of the clerical class.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-4410-2291, 2025-03-01 to 2026-03-01, states GA |
| Carrier and agent | Peachstate Mutual Insurance Company, through Hargrove Insurance Agency |
| Outcome | Complete, additional premium |
| Final premium | 65,023.42, against a deposit of 55,868.08 |
| Adjustment | 9,155.34 |
| Files received | 28 files holding 40 documents |
| Planted data quality issues | 5 |

## The scenario

Summit Roofing LLC re-roofs houses and small commercial buildings around Marietta. Its workers compensation policy with Peachstate Mutual ran from 1 March 2025 to 1 March 2026 and charged two Georgia classes: 5551 roofing and 8810 clerical. Daniel Kessler, the managing member, is excluded from coverage by endorsement, so his salary carries no premium.

The payroll records come in three forms, because Summit changed payroll companies in July. Keystone kept January to June in a spreadsheet register. Brightline sent quarterly summaries by employee for July to December. For January to March 2026 the bookkeeper printed a check-date journal, since the first-quarter 941 was not yet due. The audit has to cut each source to the policy dates and add the overtime premium back out of the summaries, which show overtime in its own column.

Three subcontractors were paid during the year, and each tests a different part of Rule 2-H:

| Subcontractor | What the records show | Treatment |
| --- | --- | --- |
| Peak Gutter Co | Labor only. Its certificate covered workers compensation to 30 June 2025. It was paid 18,000.00 for gutter work in October | The October payment is charged at 90 percent, 16,200.00, in class 5551. The April payment fell inside the certificate dates and is not charged |
| Luis Ortega, trading as Ortega Brothers Roofing | A roofing crew paid 26,500.00 from late June to mid-August. The only certificate names a different company, Ortega Construction Services, Inc., and was issued in October, after the work | Charged at 90 percent, 23,850.00, in class 5551 |
| Blue Ridge Sheet Metal LLC | Materials and labor on the Acworth job, with a certificate in force for the whole job | Not charged. Its W-9 shows an address it has since left, which is planted as a data quality issue |

Renee Hollister, the office manager, was reported in clerical class 8810. Her job description, photographed on a phone, says she visits job sites every week to measure roofs. A clerical employee may not go to job sites, so her payroll moves to 5551.

Two further records concern the party matching service and leave the premium unchanged. Summit's landlord is Kessler Properties LLC, at Summit's own address, and Daniel Kessler signed the lease for both companies. The Georgia annual registration names him as managing member and registered agent. Together they make a family business cluster, which the matching service should report as a note only.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Summit Roofing LLC (ORG-0001) | named insured | 18-4551255 | 2215 Canton Road NE, Suite 4, Marietta GA 30066 (street) | yes |
| Peak Gutter Co (ORG-0002) | subcontractor | 28-7015824 | PO Box 1462, Woodstock GA 30188 (mailing); 418 Industrial Park Dr, Woodstock GA 30188 (street) | yes |
| Blue Ridge Sheet Metal LLC (ORG-0003) | subcontractor | 07-3574580 | 655 Riverstone Pkwy, Suite 210, Canton GA 30114 (street); 1840 Marietta Hwy, Canton GA 30114 (prior) | yes |
| Ortega Construction Services, Inc. (ORG-0004) | named on certificate |  | 88 Gilmer St, Cartersville GA 30120 (street) | yes |
| Kessler Properties LLC (ORG-0005) | payee 1099 | 97-2201836 | 2215 Canton Road NE, Marietta GA 30066 (street) | yes |
| Carter & Wynn LLP (ORG-0006) | payee 1099 | 29-4410287 | 200 Church St Ste 300, Marietta GA 30060 (street) | yes |
| Daniel Kessler (PER-0001) | officer |  |  | yes |
| Luis Ortega (PER-0002) | subcontractor individual | SSN ending 1386 | 1180 Old Hwy 41 Lot 22, Acworth GA 30101 (street) | yes |
| Gary Teague (PER-0060) | subcontractor officer |  |  | yes |
| Wes Albright (PER-0061) | subcontractor officer |  |  | yes |
| Hargrove Insurance Agency (ORG-0007) | agent |  | 1120 Roswell St, Marietta GA 30060 (street) | no |
| Brightline HR & Payroll (ORG-0008) | service provider |  |  | no |
| Peachtree Community Bank (ORG-0009) | bank |  |  | no |
| Chattahoochee Roofing Supply (ORG-0010) | supplier |  | 3300 Cobb Pkwy, Kennesaw GA 30144 (street) | no |
| Lakeside Commercial Insurance (ORG-0011) | agent |  | 55 N Main St, Cartersville GA 30120 (street) | no |
| Peachstate Mutual Insurance Company (ORG-0012) | carrier |  | PO Box 7720, Macon GA 31209 (mailing) | no |
| Piedmont Casualty Company (ORG-0013) | insurer |  |  | no |
| Southern Workers Mutual (ORG-0014) | insurer |  |  | no |
| Tasha Greer (PER-0003) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0001["Summit Roofing LLC"]
  ORG0002["Peak Gutter Co"]
  ORG0003["Blue Ridge Sheet Metal LLC"]
  ORG0004["Ortega Construction Services, Inc."]
  ORG0005["Kessler Properties LLC"]
  ORG0006["Carter & Wynn LLP"]
  PER0001["Daniel Kessler"]
  PER0002["Luis Ortega"]
  PER0060["Gary Teague"]
  PER0061["Wes Albright"]
  PER0001 -->|officer of, Managing Member| ORG0001
  PER0001 -->|officer of, Managing Member| ORG0005
  ORG0005 -->|same address| ORG0001
  PER0002 -->|name similarity, unconfirmed| ORG0004
  PER0060 -->|officer of, President| ORG0002
  PER0061 -->|officer of, Managing Member| ORG0003
  ORG0002 -->|subcontractor of| ORG0001
  ORG0003 -->|subcontractor of| ORG0001
  PER0002 -->|subcontractor of| ORG0001
  ORG0002 -->|paid on 1099 by| ORG0001
  PER0002 -->|paid on 1099 by| ORG0001
  ORG0005 -->|paid on 1099 by| ORG0001
  ORG0006 -->|paid on 1099 by| ORG0001
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Daniel Kessler | officer of, Managing Member | Summit Roofing LLC | audit records |
| Daniel Kessler | officer of, Managing Member | Kessler Properties LLC | audit records and public registry |
| Kessler Properties LLC | same address | Summit Roofing LLC | audit records |
| Luis Ortega | name similarity, unconfirmed | Ortega Construction Services, Inc. | neither |
| Gary Teague | officer of, President | Peak Gutter Co | audit records |
| Wes Albright | officer of, Managing Member | Blue Ridge Sheet Metal LLC | audit records |
| Peak Gutter Co | subcontractor of | Summit Roofing LLC | audit records |
| Blue Ridge Sheet Metal LLC | subcontractor of | Summit Roofing LLC | audit records |
| Luis Ortega | subcontractor of | Summit Roofing LLC | audit records |
| Peak Gutter Co | paid on 1099 by | Summit Roofing LLC | audit records |
| Luis Ortega | paid on 1099 by | Summit Roofing LLC | audit records |
| Kessler Properties LLC | paid on 1099 by | Summit Roofing LLC | audit records |
| Carter & Wynn LLP | paid on 1099 by | Summit Roofing LLC | audit records |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| family business | Summit Roofing LLC, Kessler Properties LLC, Daniel Kessler | note | Shared managing member and shared building. The landlord is paid openly on 1099 |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-03-01, 2026-03-01
  section Peak Gutter Co
  general liability on certificate :2025-01-01, 2026-01-01
  workers compensation on certificate :2025-01-01, 2025-06-30
  paid 9,400.00 :milestone, 2025-04-17, 0d
  work billed 18,000.00 :crit, 2025-10-01, 2025-10-31
  section Luis Ortega
  general liability on certificate naming Ortega Construction Services Inc. :2025-09-01, 2026-09-01
  workers compensation on certificate naming Ortega Construction Services Inc. :2025-09-01, 2026-09-01
  paid 7,500.00 :milestone, 2025-07-02, 0d
  paid 6,000.00 :milestone, 2025-07-17, 0d
  paid 8,000.00 :milestone, 2025-07-31, 0d
  paid 5,000.00 :milestone, 2025-08-14, 0d
  section Blue Ridge Sheet Metal LLC
  general liability on certificate :2025-02-01, 2026-02-01
  workers compensation on certificate :2025-02-01, 2026-02-01
  paid 26,000.00 :milestone, 2025-03-20, 0d
  paid 31,000.00 :milestone, 2025-06-05, 0d
  work billed 27,000.00 :crit, 2025-11-09, 2025-12-02
  section Claims
  WC-25-01177 roofer :milestone, 2025-08-15, 0d
  WC-25-00942 roofing laborer :milestone, 2025-07-24, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [RE_ Summit Roofing - audit records.pdf](documents/RE_%20Summit%20Roofing%20-%20audit%20records.pdf) | Email | PDF, 1 page | The bookkeeper's reply to the records request, explaining the change of payroll company and the missing first-quarter 941 |
| D002 | [Summit Roofing Payroll Register Jan-Jun 2025.xlsx](documents/Summit%20Roofing%20Payroll%20Register%20Jan-Jun%202025.xlsx) | Payroll register | XLSX | Keystone register for January to June 2025, one row per check, with overtime in its own column. Planted: check-date and quarter totals among the detail rows, and three gross pay cells stored as text |
| D003 | [Brightline Payroll Summary 2025 Q3.pdf](documents/Brightline%20Payroll%20Summary%202025%20Q3.pdf) | Payroll register | PDF, 1 page | Brightline quarterly summary by employee for July to September 2025 |
| D004 | [Brightline Payroll Summary 2025 Q4.pdf](documents/Brightline%20Payroll%20Summary%202025%20Q4.pdf) | Payroll register | PDF, 1 page | Brightline quarterly summary by employee for October to December 2025 |
| D005 | [Payroll Journal Q1 2026.pdf](documents/Payroll%20Journal%20Q1%202026.pdf) | Payroll register | PDF, 2 pages | Check-date journal for January to March 2026, printed by the bookkeeper. It stands alone for those months |
| D007 | [scan0042.pdf](documents/scan0042.pdf) | Form 941 | scanned PDF, 3 pages | Form 941 for the second quarter of 2025 |
| D006 | [scan0042.pdf](documents/scan0042.pdf) | Form 941 | scanned PDF, 3 pages | Form 941 for the first quarter of 2025 |
| D010 | [scan0042.pdf](documents/scan0042.pdf) | State wage report | scanned PDF, 1 page | Georgia wage report, first quarter 2025, with each employee's Social Security number and wages |
| D008 | [scan0042.pdf](documents/scan0042.pdf) | Form 941 | scanned PDF, 3 pages | Form 941 for the third quarter of 2025 |
| D014 | [scan0042.pdf](documents/scan0042.pdf) | Blank page | scanned PDF, 1 page | A blank page scanned with the bundle |
| D011 | [scan0042.pdf](documents/scan0042.pdf) | State wage report | scanned PDF, 1 page | Georgia wage report, second quarter 2025 |
| D009 | [scan0042.pdf](documents/scan0042.pdf) | Form 941 | scanned PDF, 3 pages | Form 941 for the fourth quarter of 2025 |
| D012 | [scan0042.pdf](documents/scan0042.pdf) | State wage report | scanned PDF, 1 page | Georgia wage report, third quarter 2025 |
| D013 | [scan0042.pdf](documents/scan0042.pdf) | State wage report | scanned PDF, 1 page | Georgia wage report, fourth quarter 2025 |
| D015 | [scan0042.pdf](documents/scan0042.pdf) | Form W-3 | scanned PDF, 1 page | Form W-3 for 2025 |
| D016 | [2025 1120S Summit Roofing.pdf](documents/2025%201120S%20Summit%20Roofing.pdf) | Business tax return | PDF, 1 page | Form 1120-S for 2025, with officer compensation and salaries and wages |
| D017 | [Trial Balance 12-31-2025.xlsx](documents/Trial%20Balance%2012-31-2025.xlsx) | General ledger | XLSX | Trial balance at 31 December 2025, with the wage accounts |
| D018 | [Vendor Transaction Detail 2025.csv](documents/Vendor%20Transaction%20Detail%202025.csv) | General ledger | CSV | Vendor transaction detail for 2025. The source of every subcontractor payment, with date, check number, memo and amount |
| D019 | [2025 1099s issued.pdf](documents/2025%201099s%20issued.pdf) | Form 1099-NEC | PDF, 2 pages | The 1099s Summit issued for 2025: Luis Ortega, Peak Gutter, the law firm and Kessler Properties |
| D020 | [COI Peak Gutter.pdf](documents/COI%20Peak%20Gutter.pdf) | Certificate of insurance | PDF, 1 page | Peak Gutter's certificate. Workers compensation expired on 30 June 2025 |
| D021 | [Blue Ridge Sheet Metal - Certificate.pdf](documents/Blue%20Ridge%20Sheet%20Metal%20-%20Certificate.pdf) | Certificate of insurance | PDF, 1 page | Blue Ridge Sheet Metal's certificate, in force for its job |
| D022 | [IMG_20251002_ortega cert.pdf](documents/IMG_20251002_ortega%20cert.pdf) | Certificate of insurance | scanned PDF, 1 page | A certificate naming Ortega Construction Services, Inc., not Luis Ortega, issued after the work. Scanned |
| D023 | [Ortega subcontract.pdf](documents/Ortega%20subcontract.pdf) | Subcontract agreement | PDF, 2 pages | The subcontract with Luis Ortega, trading as Ortega Brothers Roofing, for labor only |
| D024 | [Blue Ridge Sheet Metal subcontract 2025.pdf](documents/Blue%20Ridge%20Sheet%20Metal%20subcontract%202025.pdf) | Subcontract agreement | PDF, 2 pages | The subcontract with Blue Ridge Sheet Metal for materials and labor |
| D025 | [Peak Gutter inv Oct 2025.pdf](documents/Peak%20Gutter%20inv%20Oct%202025.pdf) | Invoice | PDF, 1 page | Peak Gutter's October invoice, with its work period |
| D026 | [Blue Ridge invoice 2203.pdf](documents/Blue%20Ridge%20invoice%202203.pdf) | Invoice | PDF, 1 page | Blue Ridge's invoice for the Acworth job, splitting materials and labor |
| D027 | [IMG_3381.jpg](documents/IMG_3381.jpg) | Job description | phone photograph | The office manager's job description, photographed on a phone. It says she visits job sites weekly |
| D028 | [Bookkeeper job description.pdf](documents/Bookkeeper%20job%20description.pdf) | Job description | PDF, 1 page | The bookkeeper's job description, office work only |
| D029 | [Payroll Report form signed.pdf](documents/Payroll%20Report%20form%20signed.pdf) | Insured payroll report | scanned PDF, 1 page | Summit's own payroll report on the carrier's form. Planted: overtime at full pay, the office manager in 8810 and the Ortega crew left out |
| D030 | [Peachtree Community Bank stmt July 2025.pdf](documents/Peachtree%20Community%20Bank%20stmt%20July%202025.pdf) | Bank statement | PDF, 2 pages | July 2025 bank statement, showing the payments to the Ortega crew |
| D031 | [CRS invoice 88214.pdf](documents/CRS%20invoice%2088214.pdf) | Supplier invoice | PDF, 1 page | A materials invoice from Chattahoochee Roofing Supply. Not a subcontractor |
| D032 | [Policy information page WC-4410-2291.pdf](documents/Policy%20information%20page%20WC-4410-2291.pdf) | Policy information page | PDF, 1 page | The policy information page: named insured, address, employer number, Item 3A, classes and estimated payroll |
| D033 | [W-9s for our subcontractors.eml](documents/W-9s%20for%20our%20subcontractors.eml) | Email | EML | Email from the office manager sending three W-9s. The pipeline must read the email and each attachment |
| D034 | [W-9s for our subcontractors.eml](documents/W-9s%20for%20our%20subcontractors.eml) | Form W-9 | attachment W-9 Peak Gutter Co.pdf inside the email | Peak Gutter's W-9, inside the email |
| D035 | [W-9s for our subcontractors.eml](documents/W-9s%20for%20our%20subcontractors.eml) | Form W-9 | attachment W9 Blue Ridge Sheet Metal.pdf inside the email | Blue Ridge's W-9, inside the email. Planted: it shows the company's earlier address |
| D036 | [W-9s for our subcontractors.eml](documents/W-9s%20for%20our%20subcontractors.eml) | Form W-9 | attachment Ortega W9.pdf inside the email | Luis Ortega's W-9 as a sole proprietor, inside the email |
| D037 | [Lease Kessler Properties - Summit Roofing.pdf](documents/Lease%20Kessler%20Properties%20-%20Summit%20Roofing.pdf) | Lease | PDF, 1 page | The office lease between Kessler Properties LLC and Summit, signed by Daniel Kessler for both |
| D038 | [GA SOS annual registration 2025.pdf](documents/GA%20SOS%20annual%20registration%202025.pdf) | State annual registration | PDF, 1 page | Summit's Georgia annual registration, naming Daniel Kessler as managing member and registered agent |
| D039 | [Summit job list 2025-26.pdf](documents/Summit%20job%20list%202025-26.pdf) | Job list | PDF, 1 page | The job list for the policy year: ten jobs with site addresses, dates and crews |
| D040 | [Peak Gutter labor agreement.docx](documents/Peak%20Gutter%20labor%20agreement.docx) | Subcontract agreement | DOCX | Peak Gutter's labor-only agreement, as a Word document |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ2 | 9 | quality | Three gross pay cells in the register are stored as text with thousands separators | D002 | corrected value |
| DQ1 | 6 | duplicated | The register repeats check date totals and quarter totals among the detail rows | D002 | counted once |
| DQ3 | 13 | conflicting | The insured payroll report counts overtime at full pay, places the office manager in 8810 and omits the Ortega crew | D029 | used independent source, affects premium |
| DQ4 | 2 | missing | Form 941 for 2026-Q1 is not yet due. January and February 2026 rest on the check date journal alone | D005 | used independent source |
| DQ5 | 5 | conflicting | Blue Ridge Sheet Metal's W-9 shows an earlier address, 1840 Marietta Hwy, Canton. Its certificate, invoice and subcontract show 655 Riverstone Pkwy. The employer number is the same on all of them | D035 | no effect |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-GA-5551 | confirmed | 67,537.40 | 10,146.55 |
| F1 Exposure differs from estimate | F1-GA-8810 | confirmed | -59,056.00 | -76.06 |
| F8 Pay component error | F8-OT | confirmed | -13,724.50 | -1,876.34 |
| F4 Unsupported split or exception class | F4-2001 | confirmed | 54,600.00 | 7,392.50 |
| F5 Uninsured subcontractor | F5-S01 | confirmed | 16,200.00 | 2,214.78 |
| F5 Uninsured subcontractor | F5-S02 | confirmed | 23,850.00 | 3,260.65 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | GA |  |  | 76,385.18 |
| experience mod | GA |  | 0.92 | 70,274.37 |
| standard premium | GA |  |  | 70,274.37 |
| premium discount | GA |  |  | 64,789.40 |
| expense constant | GA |  |  | 64,949.40 |
| terrorism | GA |  |  | 65,023.42 |
| minimum premium | GA |  |  | 65,023.42 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 278 |
| Derived, with formula and every input verified | 209 |
| Carrier system record | 109 |
| Date printed where its validity says, and matching | 121 |
| Unverified | 0 |

Three values from the expected payload show the forms a source takes.

Medicare wages on the second-quarter 941, read from one box on a scanned page. The box follows the scan's rotation:

```json
{
  "status": "stated",
  "raw": "157,788.50",
  "value": 157788.5,
  "confidence": 0.97,
  "source": {
    "source_class": "document",
    "document_id": "D007",
    "page": 1,
    "box": [
      273.2,
      302.4,
      327.5,
      314.3
    ]
  }
}
```

Marcus Bell's regular pay before the policy began. It adds four register rows, so the raw text is null and the source lists each cell:

```json
{
  "status": "stated",
  "raw": null,
  "value": 9576.0,
  "confidence": 0.99,
  "source": {
    "source_class": "document",
    "document_id": "D002",
    "parts": [
      {
        "document_id": "D002",
        "raw": "2,520.00",
        "sheet": "Payroll Register",
        "cell": "G6"
      },
      {
        "document_id": "D002",
        "raw": "2,016.00",
        "sheet": "Payroll Register",
        "cell": "G16"
      },
      {
        "document_id": "D002",
        "raw": "2,520.00",
        "sheet": "Payroll Register",
        "cell": "G26"
      },
      {
        "document_id": "D002",
        "raw": "2,520.00",
        "sheet": "Payroll Register",
        "cell": "G36"
      }
    ]
  }
}
```

Blue Ridge Sheet Metal's employer number, read from its W-9, which arrived attached to an email:

```json
{
  "status": "stated",
  "raw": "07-3574580",
  "value": "07-3574580",
  "confidence": 0.99,
  "source": {
    "source_class": "document",
    "document_id": "D035",
    "page": 1,
    "box": [
      200,
      249,
      266.2,
      262
    ],
    "attachment": "W9 Blue Ridge Sheet Metal.pdf"
  }
}
```

## The quality check

tools/quality_check.py checked 28 files and 2424 labelled values.

| Check | What it confirms | Errors | Warnings |
| --- | --- | --- | --- |
| files | Every file opens, and files and labels match | 0 | 0 |
| labels | Each labelled value is in its file where the label says | 0 | 15 |
| schemas | Payload and result validate | 0 | 0 |
| provenance | Every value is traced | 0 | 0 |
| parties | Every printed party fact is in the master | 0 | 0 |
| dates | No printed date after the audit | 0 | 0 |
| wording | No forbidden wording | 0 | 0 |
| cross source | Claims, policy extract and information page agree with the master | 0 | 0 |
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 750 of 751 confirmed (683 exactly, 61 by OCR of the page, 6 by OCR of the value's region) | 0 | 1 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D007 p1 employer_ein: OCR reads '<< t > --', label says '18-4551255'
- D007 p1 employer_name: OCR reads '——)) of ee ee ee', label says 'Summit Roofing LLC'
- D007 p1 trade_name: OCR reads '‘ me Eee are Sh oe', label says 'Summit Roofing'
- D007 p1 employer_address: OCR reads 'ery Le ESRC Sane We seg ROT es oe LOTT', label says '2215 Canton Road NE, Suite 4'
- D007 p1 employer_city: OCR reads '', label says 'Marietta, GA 30066'
- D007 p1 line_1: OCR reads '', label says '10'
- D007 p1 line_2_wages: OCR reads '', label says '152,203.30'
- D007 p1 line_3_fed_wh: OCR reads '', label says '15,806.15'
- D007 p1 line_5a_ss_wages: OCR reads '', label says '157,788.50'
- D007 p1 line_5b_ss_tips: OCR reads '', label says '0.00'
- D007 p1 line_5c_medicare_wages: OCR reads '', label says '157,788.50'
- D007 p1 line_5e: OCR reads 'Netotiky, meee ae', label says '24,141.64'
- D007 p1 line_6: OCR reads '', label says '39,947.79'
- D007 p1 line_10: OCR reads '', label says '39,947.79'
- D007 p1 line_13_deposits: OCR reads '', label says '39,947.79'
- D035: handwriting reads 'Noon (Mh yak', payload says 'Wes Albright'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
