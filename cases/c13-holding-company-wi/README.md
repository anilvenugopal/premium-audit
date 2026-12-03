# W13. Lakeshore Industrial Products, Inc.

A Milwaukee machine shop that bought another machine shop in March 2025 and had it named on the policy only from May. The bought company's payroll for the two months in between, and a claim in that gap, are held for an auditor.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-WI-5507219, 2024-10-01 to 2025-10-01, states WI |
| Carrier and agent | Prairie Shield Casualty Company, through Brew City Insurance Partners |
| Outcome | Complete, auditor review needed |
| Final premium | 15,708.62, against a deposit of 15,237.97 |
| Adjustment | 470.65 |
| Files received | 18 files holding 28 documents |
| Planted data quality issues | 3 |

## The scenario

Lakeshore Industrial Products, Inc. runs a machine shop in Milwaukee, rated in 3632 with its office in 8810 and a sales manager in 8742. Its policy with Prairie Shield ran from 1 October 2024 to 1 October 2025.

| Date | Event | Record |
| --- | --- | --- |
| 3 March 2025 | Lakeshore buys Badger Precision Machining LLC of Elm Grove. Badger keeps its own employer number and payroll | The purchase agreement |
| 10 April 2025 | Joe Kaminski, a Badger machinist, is injured setting up a milling job | The first report of injury, under Badger's employer number |
| 1 May 2025 | A policy change endorsement names Badger as an insured | The endorsement |

Badger's payroll from 1 May is rated with Lakeshore's. Its payroll from 3 March to 30 April fell in a gap: owned by the insured but not yet named on the policy. The audit holds it under F11, flags a coverage gap, and names the April claim in the finding, so an auditor can decide how the claim and the gap payroll are treated.

The Wisconsin records show the relationship plainly: Robert Lindqvist is Lakeshore's president and, from the purchase, Badger's manager. For the party matching service the two companies are two parties, linked by Lindqvist and by the endorsement, and never merged.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Lakeshore Industrial Products, Inc. (ORG-0017) | named insured | 79-9779315 | 4400 West Burnham Street, Milwaukee WI 53219 (street) | yes |
| Badger Precision Machining LLC (ORG-0018) | named insured | 96-7486271 | 1250 Pilgrim Parkway, Elm Grove WI 53122 (street) | yes |
| Robert Lindqvist (PER-0006) | officer |  |  | yes |
| Brew City Insurance Partners (ORG-0024) | agent |  |  | no |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Karen Vogel (PER-0008) | employee |  |  | no |
| Laura Becker (PER-0009) | employee |  |  | no |
| Dale Hartmann (PER-0080) | officer |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0017["Lakeshore Industrial Products, Inc."]
  ORG0018["Badger Precision Machining LLC"]
  PER0006["Robert Lindqvist"]
  PER0006 -->|officer of, President| ORG0017
  PER0006 -->|officer of, Manager| ORG0018
  ORG0017 -->|owner of| ORG0018
  ORG0018 -->|added by endorsement| ORG0017
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Robert Lindqvist | officer of, President | Lakeshore Industrial Products, Inc. | audit records |
| Robert Lindqvist | officer of, Manager | Badger Precision Machining LLC | audit records |
| Lakeshore Industrial Products, Inc. | owner of | Badger Precision Machining LLC | audit records and public registry |
| Badger Precision Machining LLC | added by endorsement | Lakeshore Industrial Products, Inc. | audit records |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| holding company | Lakeshore Industrial Products, Inc., Badger Precision Machining LLC, Robert Lindqvist | note | Lakeshore bought Badger on 3 March 2025 and added it to the policy by endorsement |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2024-10-01, 2025-10-01
  section Claims
  WI-25-40271 machinist :milestone, 2025-04-10, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Lakeshore - WC audit 2024-25.pdf](documents/Lakeshore%20-%20WC%20audit%202024-25.pdf) | Email | PDF, 1 page | The controller's email with the records, explaining the purchase and the endorsement |
| D002 | [Lakeshore 941s.pdf](documents/Lakeshore%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [Lakeshore 941s.pdf](documents/Lakeshore%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [Lakeshore 941s.pdf](documents/Lakeshore%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [Lakeshore 941s.pdf](documents/Lakeshore%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [Badger 941s 2025.pdf](documents/Badger%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D007 | [Badger 941s 2025.pdf](documents/Badger%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D008 | [Badger 941s 2025.pdf](documents/Badger%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D009 | [DWD reports Lakeshore.pdf](documents/DWD%20reports%20Lakeshore.pdf) | State wage report | PDF, 1 page |  |
| D010 | [DWD reports Lakeshore.pdf](documents/DWD%20reports%20Lakeshore.pdf) | State wage report | PDF, 1 page |  |
| D011 | [DWD reports Lakeshore.pdf](documents/DWD%20reports%20Lakeshore.pdf) | State wage report | PDF, 1 page |  |
| D012 | [DWD reports Lakeshore.pdf](documents/DWD%20reports%20Lakeshore.pdf) | State wage report | PDF, 1 page |  |
| D013 | [DWD reports Badger.pdf](documents/DWD%20reports%20Badger.pdf) | State wage report | PDF, 1 page |  |
| D014 | [DWD reports Badger.pdf](documents/DWD%20reports%20Badger.pdf) | State wage report | PDF, 1 page |  |
| D015 | [DWD reports Badger.pdf](documents/DWD%20reports%20Badger.pdf) | State wage report | PDF, 1 page |  |
| D016 | [Lakeshore payroll register Oct24-Sep25.xlsx](documents/Lakeshore%20payroll%20register%20Oct24-Sep25.xlsx) | Payroll register | XLSX | Lakeshore's payroll register, October 2024 to September 2025 |
| D017 | [Badger payroll summary 2025 Q1.pdf](documents/Badger%20payroll%20summary%202025%20Q1.pdf) | Payroll register | PDF, 1 page | Badger's payroll summary, first quarter 2025, starting in March |
| D018 | [Badger payroll summary 2025 Q2.pdf](documents/Badger%20payroll%20summary%202025%20Q2.pdf) | Payroll register | PDF, 1 page | Badger's payroll summary, second quarter 2025 |
| D019 | [Badger payroll summary 2025 Q3.pdf](documents/Badger%20payroll%20summary%202025%20Q3.pdf) | Payroll register | PDF, 1 page | Badger's payroll summary, third quarter 2025 |
| D020 | [Badger asset purchase agreement - excerpt.pdf](documents/Badger%20asset%20purchase%20agreement%20-%20excerpt.pdf) | Other | PDF, 1 page | The asset purchase agreement, closing on 3 March 2025 |
| D021 | [Policy change endorsement 05-01-2025.pdf](documents/Policy%20change%20endorsement%2005-01-2025.pdf) | Other | PDF, 1 page | The policy change endorsement naming Badger from 1 May 2025 |
| D022 | [Payroll report Lakeshore and Badger.pdf](documents/Payroll%20report%20Lakeshore%20and%20Badger.pdf) | Insured payroll report | scanned PDF, 2 pages | The insured's payroll report. Planted: it starts Badger's payroll in May. Scanned |
| D023 | [Information page WC-WI-5507219.pdf](documents/Information%20page%20WC-WI-5507219.pdf) | Policy information page | PDF, 1 page | The policy information page as issued, naming Lakeshore only |
| D024 | [WI DFI annual report Lakeshore 2025.pdf](documents/WI%20DFI%20annual%20report%20Lakeshore%202025.pdf) | State annual registration | PDF, 1 page | The Wisconsin annual report, naming Robert Lindqvist as president |
| D025 | [WI DFI entity record Badger Precision.pdf](documents/WI%20DFI%20entity%20record%20Badger%20Precision.pdf) | State annual registration | PDF, 1 page | The state's record for Badger, naming Lindqvist as manager |
| D026 | [WKC-12 Kaminski.pdf](documents/WKC-12%20Kaminski.pdf) | First report of injury | scanned PDF, 2 pages | The first report of injury for Joe Kaminski, 10 April 2025, under Badger's employer number. Scanned |
| D027 | [Badger Precision - letter to payroll service.pdf](documents/Badger%20Precision%20-%20letter%20to%20payroll%20service.pdf) | Email | PDF, 1 page | A letter from Badger to its payroll service, 27 March 2025, signed by a different person as Badger's manager. Planted: the state record of 14 March names Lindqvist as manager |
| D028 | [Badger DWD Q2 resend.pdf](documents/Badger%20DWD%20Q2%20resend.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 5 | quality | The first Badger 941 shows the name without LLC. The employer number matches the entity named by endorsement | D006 | corrected value |
| DQ2 | 13 | conflicting | The payroll report starts Badger payroll at May 1, 2025. The Badger 941s and summaries start in March | D022 | used independent source, affects premium |
| DQ3 | 16 | duplicated | The second quarter Badger wage report arrived twice, once by fax | D014, D028 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-WI-3632 | confirmed | 19,212.00 | 465.93 |
| F1 Exposure differs from estimate | F1-WI-8742 | confirmed | 10,800.00 | 40.61 |
| F1 Exposure differs from estimate | F1-WI-8810 | confirmed | 7,461.63 | 11.22 |
| F8 Pay component error | F8-OT | confirmed | -13,864.00 | -305.63 |
| F8 Pay component error | F8-PERQUISITE-RELOCATION | confirmed | -7,500.00 | -165.34 |
| F8 Pay component error | F8-PERQUISITE-COMPANY_AUTO | confirmed | -4,800.00 | -16.41 |
| F11 Unlisted entity | F11-E2-GAP | indeterminate | 53,926.92 | within class totals |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | WI |  |  | 17,132.01 |
| experience mod | WI |  | 0.94 | 16,104.09 |
| standard premium | WI |  |  | 16,104.09 |
| premium discount | WI |  |  | 15,548.62 |
| expense constant | WI |  |  | 15,708.62 |
| terrorism | WI |  |  | 15,708.62 |
| minimum premium | WI |  |  | 15,708.62 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-CONFLICT-E2-title-1 | auditor | Two statements disagree about who holds the office of Manager at Badger Precision Machining LLC: Robert Lindqvist and Dale Hartmann. The earlier statement holds for now. Decide which statement is right | resolve_conflict: The later letter is the current statement of who manages Badger. The auditor uses it from 27 March. |
| RV-E2-GAP | underwriting | Decide whether the endorsement naming Badger Precision Machining LLC applies from the acquisition date, and how the payroll and claim in the gap are treated | confirm: Underwriting will decide the endorsement date with the carrier. The payroll and the claim in the gap stay held in this audit. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c13-holding-company-wi. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 240 |
| Derived, with formula and every input verified | 399 |
| Carrier system record | 100 |
| Date printed where its validity says, and matching | 106 |
| Unverified | 0 |

The gap finding, and the matching request the payload produces.

The held finding for Badger's payroll before the endorsement:

```json
{
  "instance_id": "F11-E2-GAP",
  "finding_id": "F11",
  "status": "indeterminate",
  "exposure_change": 53926.92,
  "checks_before_raising": [
    {
      "check": "entity named on the policy",
      "result": "passed",
      "note": "Named from 05/01/2025 by endorsement"
    },
    {
      "check": "payroll under the entity before the endorsement date",
      "result": "failed",
      "note": "Payroll from 03/03/2025 to 04/30/2025"
    },
    {
      "check": "claims in the gap",
      "result": "failed",
      "note": "WI-25-40271"
    }
  ]
}
```

The links in the party matching request: Lindqvist is one person serving both companies, and Badger was added by endorsement:

```json
[
  {
    "from": "P3",
    "to": "P1",
    "type": "officer_of",
    "title": "President",
    "evidence": "officers[0].title"
  },
  {
    "from": "P3",
    "to": "P2",
    "type": "officer_of",
    "title": "Manager",
    "evidence": "officers[1].title"
  },
  {
    "from": "P2",
    "to": "P1",
    "type": "added_by_endorsement",
    "from_date": "2025-05-01",
    "evidence": "policy.endorsements[0]"
  }
]
```

## The quality check

tools/quality_check.py checked 18 files and 3334 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1605 of 1608 confirmed (1567 exactly, 34 by OCR of the page, 4 by OCR of the value's region) | 0 | 3 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D006 page 1: OCR does not find '28,018.96'
- D007 page 4: OCR does not find '81,676.63'
- D008 page 7: OCR does not find '95,797.36'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
