# W17. Great Lakes Lawn & Landscape LLC

A seasonal landscaping company in Grand Rapids, Michigan, whose payroll register leaves out four laborers that its own tax filings list, and whose ledger shows weekly cash payments for crew labor. One of the missing laborers was injured in July. Both payroll gaps are held, with a referral to special investigations.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-MI-6620183, 2025-04-01 to 2026-04-01, states MI |
| Carrier and agent | Prairie Shield Casualty Company, through Grand Valley Insurance |
| Outcome | Complete, auditor review needed |
| Final premium | 9,832.51, against a deposit of 10,093.06 |
| Adjustment | -260.55 |
| Files received | 11 files holding 17 documents |
| Planted data quality issues | 4 |

## The scenario

Great Lakes Lawn & Landscape LLC runs landscaping crews from April to November, rated in Michigan class 0042, with an office in 8810. Its policy with Prairie Shield ran from 1 April 2025 to 1 April 2026.

The records do not agree with each other:

| Record | What it shows |
| --- | --- |
| Payroll register given to the auditor | Eight crew members and the office manager |
| Forms 941 and the state wage reports | Four more laborers, paid through the payroll service in the second and third quarters |
| Vendor ledger | Weekly payments to cash marked crew labor, May to October |
| Report of injury | Mateo Alvarez, one of the four missing laborers, hurt on a job in July |

The audit cannot settle either gap from the records it has. It raises F2 twice, once for the payroll missing from the register and once for the cash payments, and holds both. With laborers left off the register, cash wages and a claim from an unlisted worker, it flags the account for special investigations. The outcome is complete, auditor review needed.

For the party matching service, Doug Brinks, the owner, signs the 941s as Member but has no officer record. The payload and the matching request leave him out, and the service should find his ownership in the registry. A laborer, Nate Brinks, shares his surname.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Great Lakes Lawn & Landscape LLC (ORG-0051) | named insured | 28-6291752 | 4180 Plainfield Avenue NE, Grand Rapids MI 49525 (street) | yes |
| Doug Brinks (PER-0034) | owner not in officer records |  |  | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Grand Valley Insurance (ORG-0058) | agent |  |  | no |
| Lakeshore Payroll Co (ORG-0059) | service provider |  |  | no |
| Tammy Vos (PER-0035) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0051["Great Lakes Lawn & Landscape LLC"]
  PER0034["Doug Brinks"]
  PER0034 -->|officer of, Member| ORG0051
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Doug Brinks | officer of, Member | Great Lakes Lawn & Landscape LLC | public registry |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-04-01, 2026-04-01
  section Claims
  MI-25-18830 landscape laborer :milestone, 2025-07-17, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [GLLL audit.pdf](documents/GLLL%20audit.pdf) | Email | PDF, 1 page | The office manager's email with the records |
| D002 | [GLLL 941s.pdf](documents/GLLL%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [GLLL 941s.pdf](documents/GLLL%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [GLLL 941s.pdf](documents/GLLL%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [GLLL 941s.pdf](documents/GLLL%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [UIA quarterly reports.pdf](documents/UIA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D007 | [UIA quarterly reports.pdf](documents/UIA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D008 | [UIA quarterly reports.pdf](documents/UIA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D009 | [UIA quarterly reports.pdf](documents/UIA%20quarterly%20reports.pdf) | State wage report | PDF, 1 page |  |
| D010 | [GLLL payroll register Apr25-Mar26.xlsx](documents/GLLL%20payroll%20register%20Apr25-Mar26.xlsx) | Payroll register | XLSX | The payroll register given to the auditor. Planted: four laborers left out |
| D011 | [Vendor transaction detail 2025.csv](documents/Vendor%20transaction%20detail%202025.csv) | General ledger | CSV | The vendor ledger. Planted: weekly cash payments for crew labor |
| D012 | [Payroll report form GLLL.pdf](documents/Payroll%20report%20form%20GLLL.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D013 | [Information page WC-MI-6620183.pdf](documents/Information%20page%20WC-MI-6620183.pdf) | Policy information page | PDF, 1 page | The policy information page |
| D014 | [MI LARA annual statement Great Lakes Lawn 2025.pdf](documents/MI%20LARA%20annual%20statement%20Great%20Lakes%20Lawn%202025.pdf) | State annual registration | PDF, 1 page | Michigan's annual statement: the resident agent only, as Michigan prints for limited liability companies |
| D015 | [Form 100 Alvarez.pdf](documents/Form%20100%20Alvarez.pdf) | First report of injury | scanned PDF, 1 page | The employer's basic report of injury for Mateo Alvarez, July 2025. Scanned |
| D016 | [IMG_2231.jpg](documents/IMG_2231.jpg) | Time record | phone photograph |  |
| D017 | [IMG_2209.jpg](documents/IMG_2209.jpg) | Form 941 | phone photograph |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 13 | conflicting | Line 5c of the 941s exceeds the register in the second and third quarters. The UIA reports list four laborers who do not appear in the register | D010 | sent for review, affects premium |
| DQ2 | 13 | conflicting | The vendor detail shows weekly cash payments with crew labor memos from May to October. No payroll record accounts for them | D011 | sent for review, affects premium |
| DQ3 | 16 | duplicated | The third quarter 941 arrived twice, once as a phone photo | D003, D017 | counted once |
| DQ4 | 1 | missing | A phone photo of a handwritten crew list carries no date. The audit cannot tell which weeks it covers, so its figures cannot set premium | D016 | requested record |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-MI-0042 | confirmed | -6,074.00 | -260.55 |
| F8 Pay component error | F8-OT | confirmed | -5,669.00 | -243.17 |
| F2 Unreconciled payroll or sales | F2-941 | indeterminate | 73,791.00 | within class totals |
| F2 Unreconciled payroll or sales | F2-CASH | indeterminate | 75,335.99 | within class totals |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | MI |  |  | 8,636.17 |
| experience mod | MI |  | 1.12 | 9,672.51 |
| standard premium | MI |  |  | 9,672.51 |
| premium discount | MI |  |  | 9,672.51 |
| expense constant | MI |  |  | 9,832.51 |
| terrorism | MI |  |  | 9,832.51 |
| minimum premium | MI |  |  | 9,832.51 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-DATE-crewlist | auditor | The time and overtime record has no date, so its 4 figures are not used to set premium. Decide the period it covers, or ask for dated records | assign_period: The owner confirmed that the list shows the weekly cash crew pay from May to October. |
| RV-F2 | special_investigations | Refer to special investigations. Request the full payroll register and an explanation of the cash payments | confirm: The case is referred to special investigations. The full payroll register and an explanation of the cash payments are requested. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c17-landscaping-mi. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 111 |
| Derived, with formula and every input verified | 127 |
| Carrier system record | 65 |
| Date printed where its validity says, and matching | 70 |
| Unverified | 0 |

Two values show W17's evidence.

One cash payment, read from its amount cell in the ledger:

```json
{
  "period": "2025-Q2",
  "amount": {
    "status": "stated",
    "raw": "-3,335.25",
    "value": 3335.25,
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D011",
      "sheet": "csv",
      "cell": "F10"
    }
  }
}
```

The held finding for the cash payments, with the checks made before raising it:

```json
{
  "instance_id": "F2-CASH",
  "finding_id": "F2",
  "status": "indeterminate",
  "exposure_change": 75335.99,
  "checks_before_raising": [
    {
      "check": "cash payments in the ledger matched to payroll",
      "result": "failed",
      "note": "25 payments to cash with crew or labor memos"
    },
    {
      "check": "payments explained by supplier invoices",
      "result": "failed"
    }
  ],
  "missing_signals": [
    {
      "field": "sources.payroll",
      "who_supplies": "insured"
    }
  ]
}
```

## The quality check

tools/quality_check.py checked 11 files and 1672 labelled values.

| Check | What it confirms | Errors | Warnings |
| --- | --- | --- | --- |
| files | Every file opens, and files and labels match | 0 | 0 |
| labels | Each labelled value is in its file where the label says | 0 | 2 |
| schemas | Payload and result validate | 0 | 0 |
| provenance | Every value is traced | 0 | 0 |
| parties | Every printed party fact is in the master | 0 | 0 |
| dates | No printed date after the audit | 0 | 0 |
| wording | No forbidden wording | 0 | 0 |
| cross source | Claims, policy extract and information page agree with the master | 0 | 0 |
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 639 of 640 confirmed (610 exactly, 21 by OCR of the page, 5 by OCR of the value's region) | 0 | 1 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D002 p1 line_1: OCR reads 'ix', label says '13'
- D003 p4 line_1: OCR reads 'ix', label says '13'
- D016: handwriting reads 'wis H. &sC', payload says 'Luis H. 850'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
