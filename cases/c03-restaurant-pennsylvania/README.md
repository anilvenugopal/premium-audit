# W3. Copper Kettle West Chester, Inc.

The West Chester restaurant company owned by the W2 group, audited under Pennsylvania's rules. Its workers and hours mirror W2's, and the premium differs because Pennsylvania counts overtime in full, counts tips up to the federal minimum wage and uses its own class codes.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-PA-552091, 2025-04-01 to 2026-04-01, states PA |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Brandywine Valley Insurance Agency |
| Outcome | Complete, return premium |
| Final premium | 13,154.69, against a deposit of 14,241.46 |
| Adjustment | -1,086.77 |
| Files received | 13 files holding 23 documents |
| Planted data quality issues | 7 |

## The scenario

W3 tests routing: its workers and hours mirror W2's, and it asks what changes when Pennsylvania's rules apply. Copper Kettle West Chester, Inc., a Pennsylvania corporation owned by the Nashville company of W2, runs a full-service restaurant and bar and a counter-service restaurant at 18 West Gay Street in West Chester. Its policy with Allegheny Atlantic ran from 1 April 2025 to 1 April 2026 and charged three Pennsylvania classes.

| Rule | Tennessee, W2 | Pennsylvania, W3 |
| --- | --- | --- |
| Overtime | The extra pay for overtime is excluded | Overtime counts in full |
| Tips | Excluded | Counted up to the federal minimum wage, which is the tip credit the employer takes: 4.42 an hour above the 2.83 cash wage |
| Classes | NCCI codes 9082, 9083 and 8810 | Pennsylvania codes 0899, 0897 and 0953 |
| Executive officer payroll | The Tennessee maximum | The Pennsylvania weekly maximum |

The insured's own payroll report uses the NCCI codes, leaves out the tip credit and reports the president at full salary, so the audit corrects all three. The payroll service's tip credit report, attached to its email, supports the tip credit, but its fourth-quarter rows repeat the third quarter's figures, so the audit takes those hours and tips from the register.

Three records serve the party matching service. The Pennsylvania annual report names Marcus Delaney as president and gives his address at the parent's office on Division Street in Nashville. The lease of the West Chester space carries a guaranty from Copper Kettle Hospitality, Inc., which owns the tenant, signed by Delaney. Together they make a holding company cluster with W2's insured, which the service should report as a note, since each company has its own policy. The lease also names an unrelated landlord, Borough Court Properties LP, which the service should not link to either company.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Copper Kettle Hospitality, Inc. (ORG-0015) | parent company | 18-7586408 | 1408 Division Street, Nashville TN 37203 (street) | yes |
| Borough Court Properties LP (ORG-0084) | landlord |  | 120 North Church Street, West Chester PA 19380 (street) | yes |
| Copper Kettle West Chester, Inc. (ORG-0086) | named insured | 17-5530286 | 18 West Gay Street, West Chester PA 19380 (street) | yes |
| Marcus Delaney (PER-0004) | officer |  |  | yes |
| Helen Ashbury (PER-0062) | officer |  |  | yes |
| Ruth Delaney (PER-0065) | officer |  |  | yes |
| Brandywine Valley Insurance Agency (ORG-0022) | agent |  | 220 North High Street, West Chester PA 19380 (street) | no |
| Allegheny Atlantic Insurance Company (ORG-0023) | carrier |  | PO Box 2810, Harrisburg PA 17105 (mailing) | no |
| Chesterbrook Payroll Services (ORG-0085) | service provider |  |  | no |
| Lena Ortiz (PER-0005) | employee |  |  | no |
| Dana Prescott (PER-0063) | service provider staff |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0015["Copper Kettle Hospitality, Inc."]
  ORG0084["Borough Court Properties LP"]
  ORG0086["Copper Kettle West Chester, Inc."]
  PER0004["Marcus Delaney"]
  PER0062["Helen Ashbury"]
  PER0065["Ruth Delaney"]
  PER0004 -->|officer of, President| ORG0015
  PER0062 -->|officer of, General Partner| ORG0084
  ORG0084 -->|none| ORG0086
  PER0004 -->|officer of, President| ORG0086
  ORG0015 -->|owner of| ORG0086
  PER0065 -->|officer of, Secretary| ORG0015
  PER0065 -->|officer of, Secretary| ORG0086
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Marcus Delaney | officer of, President | Copper Kettle Hospitality, Inc. | audit records |
| Helen Ashbury | officer of, General Partner | Borough Court Properties LP | audit records |
| Borough Court Properties LP | none | Copper Kettle West Chester, Inc. | neither |
| Marcus Delaney | officer of, President | Copper Kettle West Chester, Inc. | audit records |
| Copper Kettle Hospitality, Inc. | owner of | Copper Kettle West Chester, Inc. | audit records and public registry |
| Ruth Delaney | officer of, Secretary | Copper Kettle Hospitality, Inc. | audit records |
| Ruth Delaney | officer of, Secretary | Copper Kettle West Chester, Inc. | audit records |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| holding company | Copper Kettle Hospitality, Inc., Copper Kettle West Chester, Inc., Marcus Delaney | note | The Nashville company owns the West Chester restaurant company. Marcus Delaney is president of both. Each company is insured under its own policy |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-04-01, 2026-04-01
  section Claims
  PA-25-71834 line cook :milestone, 2025-08-22, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Audit records - Copper Kettle West Chester.pdf](documents/Audit%20records%20-%20Copper%20Kettle%20West%20Chester.pdf) | Email | PDF, 1 page | The bookkeeper's note with the records, mentioning the faxed wage report and the agent's estimate |
| D002 | [scan0388.pdf](documents/scan0388.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2025, in the scanned bundle |
| D003 | [scan0388.pdf](documents/scan0388.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2025 |
| D004 | [scan0388.pdf](documents/scan0388.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025. Planted: a shortened company name, Copper Kettle W Chester Inc, with the correct employer number |
| D005 | [scan0388.pdf](documents/scan0388.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025 |
| D006 | [scan0388.pdf](documents/scan0388.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2026 |
| D007 | [scan0388.pdf](documents/scan0388.pdf) | State wage report | scanned PDF, 1 page | Pennsylvania wage report, first quarter 2025 |
| D008 | [scan0388.pdf](documents/scan0388.pdf) | State wage report | scanned PDF, 1 page | Pennsylvania wage report, second quarter 2025 |
| D009 | [scan0388.pdf](documents/scan0388.pdf) | State wage report | scanned PDF, 1 page | Pennsylvania wage report, third quarter 2025 |
| D010 | [scan0388.pdf](documents/scan0388.pdf) | State wage report | scanned PDF, 1 page | Pennsylvania wage report, fourth quarter 2025 |
| D011 | [scan0388.pdf](documents/scan0388.pdf) | State wage report | scanned PDF, 1 page | Pennsylvania wage report, first quarter 2026 |
| D012 | [Copper Kettle WC Payroll Register 2025.xlsx](documents/Copper%20Kettle%20WC%20Payroll%20Register%202025.xlsx) | Payroll register | XLSX | The 2025 register, one row per check, with tips and overtime in their own columns |
| D013 | [Payroll Summary Q1 2026.pdf](documents/Payroll%20Summary%20Q1%202026.pdf) | Payroll register | PDF, 1 page | Payroll summary by employee, first quarter 2026 |
| D014 | [2025 8027.pdf](documents/2025%208027.pdf) | Form 8027 | scanned PDF, 2 pages | Form 8027 for 2025, the tip report. Scanned |
| D015 | [Board minutes January 2025.pdf](documents/Board%20minutes%20January%202025.pdf) | Officer record | PDF, 1 page | Board minutes of January 2025, setting Marcus Delaney's salary |
| D016 | [Renewal premium estimate.pdf](documents/Renewal%20premium%20estimate.pdf) | Premium estimate | PDF, 1 page | The agent's renewal premium estimate. Planted: it uses the loss costs of the year before |
| D017 | [Payroll report form.pdf](documents/Payroll%20report%20form.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Planted: NCCI class codes, no tip credit, and the president at full salary |
| D018 | [Information page WC-PA-552091.pdf](documents/Information%20page%20WC-PA-552091.pdf) | Policy information page | PDF, 1 page | The policy information page, with the three Pennsylvania classes |
| D019 | [PA annual report Copper Kettle West Chester 2025.pdf](documents/PA%20annual%20report%20Copper%20Kettle%20West%20Chester%202025.pdf) | State annual registration | PDF, 1 page | The 2025 Pennsylvania annual report of Copper Kettle West Chester, Inc. It names Marcus Delaney as president, at the parent's Nashville address |
| D020 | [Lease 18 West Gay Street.docx](documents/Lease%2018%20West%20Gay%20Street.docx) | Lease | DOCX | The lease of the West Chester restaurant space, as a Word file. The parent company guarantees it. The landlord has no link to either company |
| D021 | [Tip credit report for your audit.eml](documents/Tip%20credit%20report%20for%20your%20audit.eml) | Email | EML | The payroll service's email sending the tip credit report |
| D022 | [Tip credit report for your audit.eml](documents/Tip%20credit%20report%20for%20your%20audit.eml) | Form 8027 | attachment Copper Kettle tip credit Apr25-Mar26.xlsx inside the email | The tip credit report by server and quarter, a spreadsheet attached to the email. Planted: the fourth quarter repeats the third |
| D023 | [Fax from Chesterbrook Payroll 05062026.pdf](documents/Fax%20from%20Chesterbrook%20Payroll%2005062026.pdf) | State wage report | faxed PDF, 1 page | The fourth-quarter wage report again, as a fax from the payroll service. Planted duplicate |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ2 | 5 | quality | The third quarter 941 shows a shortened company name. The employer identification number matches the named insured | D004 | corrected value |
| DQ1 | 16 | duplicated | The fourth quarter 2025 wage report arrived twice: in the scanned set and by fax from the payroll service | D010, D023 | counted once |
| DQ3 | 4 | conflicting | The insured payroll report uses NCCI codes 9082, 9083 and 8810. Pennsylvania codes are 0899, 0897 and 0953 | D017 | corrected value, affects premium |
| DQ4 | 3 | quality | The agent estimate uses loss costs effective 04/01/2024. The policy takes the edition effective 04/01/2025 | D016 | corrected value, affects premium |
| DQ5 | 12 | conflicting | The prior audit placed counter staff in 0899. Current records place them at the counter location, which takes 0897 | D017 | used independent source |
| DQ6 | 13 | conflicting | The payroll report leaves out the tip credit and reports the President at full salary | D017 | used independent source, affects premium |
| DQ7 | 18 | quality | The fourth-quarter rows of the tip credit report repeat the third quarter's hours, credit and tips. The register gives each server's fourth-quarter hours and tips | D022 | used independent source |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-PA-0897 | confirmed | -44,199.50 | -673.11 |
| F1 Exposure differs from estimate | F1-PA-0899 | confirmed | -28,957.42 | -522.45 |
| F8 Pay component error | F8-TIPS | confirmed | 38,306.56 | 628.23 |
| F7 Officer or owner error | F7-101 | confirmed | -38,857.22 | -637.26 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | PA |  |  | 13,705.66 |
| experience mod | PA |  | 0.97 | 13,294.49 |
| standard premium | PA |  |  | 13,294.49 |
| premium discount | PA |  |  | 12,994.69 |
| expense constant | PA |  |  | 13,154.69 |
| terrorism | PA |  |  | 13,154.69 |
| minimum premium | PA |  |  | 13,154.69 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 483 |
| Derived, with formula and every input verified | 259 |
| Carrier system record | 86 |
| Date printed where its validity says, and matching | 127 |
| Unverified | 0 |

Three values from the expected payload show the forms a source takes.

Marcus Delaney's title, read from the Pennsylvania foreign registration:

```json
{
  "status": "stated",
  "raw": "President",
  "value": "President",
  "confidence": 0.99,
  "source": {
    "source_class": "document",
    "document_id": "D019",
    "page": 1,
    "box": [
      220,
      237,
      258.1,
      248
    ]
  }
}
```

Wages on the first-quarter 941, read from one box on a scanned page:

```json
{
  "status": "stated",
  "raw": "275,518.65",
  "value": 275518.65,
  "confidence": 0.97,
  "source": {
    "source_class": "document",
    "document_id": "D002",
    "page": 1,
    "box": [
      273.5,
      302.3,
      327.9,
      314.4
    ]
  }
}
```

A server's tips for a quarter, added from the register cells. Pennsylvania counts them up to the tip credit:

```json
{
  "status": "stated",
  "raw": null,
  "value": 6468.0,
  "confidence": 0.99,
  "source": {
    "source_class": "document",
    "document_id": "D012",
    "parts": [
      {
        "document_id": "D012",
        "raw": "840.00",
        "sheet": "Payroll Register",
        "cell": "L15"
      },
      {
        "document_id": "D012",
        "raw": "1,008.00",
        "sheet": "Payroll Register",
        "cell": "L40"
      },
      {
        "document_id": "D012",
        "raw": "924.00",
        "sheet": "Payroll Register",
        "cell": "L65"
      },
      {
        "document_id": "D012",
        "raw": "840.00",
        "sheet": "Payroll Register",
        "cell": "L90"
      },
      {
        "document_id": "D012",
        "raw": "1,008.00",
        "sheet": "Payroll Register",
        "cell": "L115"
      },
      {
        "document_id": "D012",
        "raw": "924.00",
        "sheet": "Payroll Register",
        "cell": "L140"
      },
      {
        "document_id": "D012",
        "raw": "924.00",
        "sheet": "Payroll Register",
        "cell": "L165"
      }
    ]
  }
}
```

## The quality check

tools/quality_check.py checked 13 files and 6589 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 2863 of 2863 confirmed (2791 exactly, 67 by OCR of the page, 5 by OCR of the value's region) | 0 | 0 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D011 p20 total_gross_wages: OCR reads 'CER UST', label says '211,777.41'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
