# W2. Copper Kettle Hospitality, Inc.

A restaurant group in Nashville, Tennessee, whose owner started a catering company during the policy year under its own employer number. The policy never named it, one of its staff was hurt at an event, and the audit holds its payroll for an auditor to decide.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-TN-883104, 2025-04-01 to 2026-04-01, states TN |
| Carrier and agent | Peachstate Mutual Insurance Company, through Volunteer State Insurance Agency |
| Outcome | Complete, auditor review needed |
| Final premium | 7,837.10, against a deposit of 8,454.07 |
| Adjustment | -616.97 |
| Files received | 19 files holding 32 documents |
| Planted data quality issues | 8 |

## The scenario

Copper Kettle Hospitality, Inc. runs a full-service restaurant and bar on Division Street in Nashville and a counter-service restaurant. Its policy with Peachstate Mutual ran from 1 April 2025 to 1 April 2026 and charged three Tennessee classes: 9082 restaurants, 9083 fast-food restaurants and 8810 clerical.

The payroll is ordinary for a restaurant and full of details the rules treat differently. Servers and bartenders earn the tipped wage and report their tips, which Tennessee leaves out of payroll. Large parties carry a service charge paid out through payroll, which counts. Cooks work overtime in November and December, and only the straight-time part counts. The president, Marcus Delaney, draws 310,000.00, above the Tennessee maximum for an executive officer, so his payroll is limited to that maximum.

In March 2025 Delaney formed Copper Kettle Catering LLC for private events. It has its own employer number and its own staff, uses the restaurant's kitchen under a written agreement, and was never added to the policy. The records show it in five ways:

| Record | What it shows |
| --- | --- |
| The scanned 941s | The payroll service filed for both companies, so the catering company's 941s sit in the same bundle |
| The catering payroll summaries | Its event chef and staff, by quarter |
| The Tennessee annual report attached to Delaney's email | Formed in March 2025, principal office in Franklin, Delaney as managing member |
| The kitchen use agreement, a Word file attached to the same email | Delaney signs for both companies |
| The first report of injury | Owen Pratt, event staff, hurt on 4 October 2025. The report names the employer only as Copper Kettle, but gives the catering company's employer number |

The audit cannot decide whether the catering payroll belongs on this policy, so it holds that payroll under F11, raises a coverage gap flag and sends the case to an auditor. The adjustment shown, a return of 1,125.43, is provisional until that decision.

For the party matching service, the two companies share their owner and their name. They are a family business cluster, which it should report as a note, since the audit already holds the catering payroll.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Copper Kettle Hospitality, Inc. (ORG-0015) | named insured | 18-7586408 | 1408 Division Street, Nashville TN 37203 (street) | yes |
| Copper Kettle Catering LLC (ORG-0016) | employer in records | 78-9738118 | 230 Mallory Station Road, Franklin TN 37067 (street) | yes |
| Marcus Delaney (PER-0004) | officer |  |  | yes |
| Ruth Delaney (PER-0065) | officer |  |  | yes |
| Peachstate Mutual Insurance Company (ORG-0012) | carrier |  | PO Box 7720, Macon GA 31209 (mailing) | no |
| Volunteer State Insurance Agency (ORG-0021) | agent |  |  | no |
| Lena Ortiz (PER-0005) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0015["Copper Kettle Hospitality, Inc."]
  ORG0016["Copper Kettle Catering LLC"]
  PER0004["Marcus Delaney"]
  PER0065["Ruth Delaney"]
  PER0004 -->|officer of, President| ORG0015
  PER0004 -->|officer of, Managing Member| ORG0016
  PER0065 -->|officer of, Secretary| ORG0015
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Marcus Delaney | officer of, President | Copper Kettle Hospitality, Inc. | audit records |
| Marcus Delaney | officer of, Managing Member | Copper Kettle Catering LLC | audit records |
| Ruth Delaney | officer of, Secretary | Copper Kettle Hospitality, Inc. | audit records |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| family business | Copper Kettle Hospitality, Inc., Copper Kettle Catering LLC, Marcus Delaney | note | Common owner and shared name. The catering company is not on the policy, and the audit already holds its payroll under F11 |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-04-01, 2026-04-01
  section Not on the policy
  Copper Kettle Catering LLC payroll :crit, 2025-04-01, 2026-04-01
  section Claims
  TN-25-30418 line cook :milestone, 2025-08-22, 0d
  TN-25-31102 event staff :milestone, 2025-10-04, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [RE_ Copper Kettle audit - payroll records.pdf](documents/RE_%20Copper%20Kettle%20audit%20-%20payroll%20records.pdf) | Email | PDF, 1 page | The bookkeeper's reply to the records request. It explains that the payroll service files 941s for both companies, and mentions the 941-X |
| D003 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | Hospitality's 941, second quarter 2025 |
| D002 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | Hospitality's 941, first quarter 2025, in the scanned bundle |
| D007 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | The catering company's 941, second quarter 2025, its first quarter of payroll, under its own employer number |
| D004 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | Hospitality's 941, third quarter 2025. Planted: two digits of the Medicare wages transposed |
| D008 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | The catering company's 941, third quarter 2025 |
| D005 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | Hospitality's 941, fourth quarter 2025 |
| D009 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | The catering company's 941, fourth quarter 2025 |
| D006 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | Hospitality's 941, first quarter 2026 |
| D010 | [scan0215.pdf](documents/scan0215.pdf) | Form 941 | scanned PDF, 3 pages | The catering company's 941, first quarter 2026 |
| D011 | [TN wage reports Hospitality.pdf](documents/TN%20wage%20reports%20Hospitality.pdf) | State wage report | PDF, 1 page | Tennessee wage report, first quarter 2025 |
| D012 | [TN wage reports Hospitality.pdf](documents/TN%20wage%20reports%20Hospitality.pdf) | State wage report | PDF, 1 page | Tennessee wage report, second quarter 2025 |
| D013 | [TN wage reports Hospitality.pdf](documents/TN%20wage%20reports%20Hospitality.pdf) | State wage report | PDF, 1 page | Tennessee wage report, third quarter 2025 |
| D015 | [TN wage reports Hospitality.pdf](documents/TN%20wage%20reports%20Hospitality.pdf) | State wage report | PDF, 1 page | Tennessee wage report, first quarter 2026. The fourth quarter 2025 report is missing, as planted |
| D016 | [Copper Kettle Payroll Register 2025.xlsx](documents/Copper%20Kettle%20Payroll%20Register%202025.xlsx) | Payroll register | XLSX | The 2025 register, one row per check, with service charges, tips and overtime in their own columns. Planted: a second-quarter total 1,000.00 too high, and three amounts stored as text |
| D017 | [Hospitality Payroll Summary Q1 2026.pdf](documents/Hospitality%20Payroll%20Summary%20Q1%202026.pdf) | Payroll register | PDF, 1 page | Hospitality's payroll summary by employee, first quarter 2026 |
| D018 | [Catering Payroll Summary 2025 Q2.pdf](documents/Catering%20Payroll%20Summary%202025%20Q2.pdf) | Payroll register | PDF, 1 page | The catering company's payroll summary, second quarter 2025 |
| D019 | [Catering Payroll Summary 2025 Q3.pdf](documents/Catering%20Payroll%20Summary%202025%20Q3.pdf) | Payroll register | PDF, 1 page | The catering company's payroll summary, third quarter 2025. Planted: headed Quarter 2 |
| D020 | [Catering Payroll Summary 2025 Q4.pdf](documents/Catering%20Payroll%20Summary%202025%20Q4.pdf) | Payroll register | PDF, 1 page | The catering company's payroll summary, fourth quarter 2025 |
| D021 | [Catering Payroll Summary 2026 Q1.pdf](documents/Catering%20Payroll%20Summary%202026%20Q1.pdf) | Payroll register | PDF, 1 page | The catering company's payroll summary, first quarter 2026 |
| D022 | [2025 8027 Copper Kettle.pdf](documents/2025%208027%20Copper%20Kettle.pdf) | Form 8027 | scanned PDF, 2 pages | Form 8027 for 2025, the tip report. Scanned |
| D023 | [Officer compensation 2025.pdf](documents/Officer%20compensation%202025.pdf) | Officer record | PDF, 1 page | Officer compensation for 2025, with Marcus Delaney's salary |
| D024 | [Payroll report form.pdf](documents/Payroll%20report%20form.pdf) | Insured payroll report | scanned PDF, 1 page | Hospitality's own payroll report on the carrier's form. Planted: tips and full overtime included, and the president at full salary |
| D025 | [Information page WC-TN-883104.pdf](documents/Information%20page%20WC-TN-883104.pdf) | Policy information page | PDF, 1 page | The policy information page. Only Copper Kettle Hospitality, Inc. is named |
| D026 | [TN annual report Copper Kettle Hospitality 2025.pdf](documents/TN%20annual%20report%20Copper%20Kettle%20Hospitality%202025.pdf) | State annual registration | PDF, 1 page | Hospitality's Tennessee annual report, naming Marcus Delaney as president |
| D027 | [RE Catering company question.eml](documents/RE%20Catering%20company%20question.eml) | Email | EML | Marcus Delaney's email explaining the catering company, with two attachments |
| D028 | [RE Catering company question.eml](documents/RE%20Catering%20company%20question.eml) | State annual registration | attachment Copper Kettle Catering annual report.pdf inside the email | The catering company's Tennessee annual report, attached to the email |
| D029 | [RE Catering company question.eml](documents/RE%20Catering%20company%20question.eml) | Service or facility use agreement | attachment Kitchen use agreement.docx inside the email | The kitchen use agreement between the two companies, a Word file attached to the email. Delaney signs for both |
| D030 | [First report of injury Pratt.pdf](documents/First%20report%20of%20injury%20Pratt.pdf) | First report of injury | scanned PDF, 2 pages | The first report of injury for Owen Pratt. Planted: the employer is named only as Copper Kettle, beside the catering company's employer number. Scanned |
| D031 | [Kitchen staff meal log.pdf](documents/Kitchen%20staff%20meal%20log.pdf) | Other | PDF, 1 page |  |
| D032 | [IMG_4471.jpg](documents/IMG_4471.jpg) | Form 941 | phone photograph | The second-quarter 941 again, photographed on a phone. Planted duplicate |
| D033 | [941X Q3 2025 Copper Kettle.pdf](documents/941X%20Q3%202025%20Copper%20Kettle.pdf) | Form 941-X adjusted quarterly return | PDF, 1 page | The 941-X correcting the third-quarter Medicare wages |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ2 | 17 | corrected | Two digits of the Medicare wages on the third quarter 941 were transposed. The 941-X corrects them | D004 | used correction |
| DQ5 | 18 | quality | The second quarter total in the 2025 register is 1,000.00 higher than its check date totals | D016 | corrected value, affects premium |
| DQ6 | 9 | quality | Three gross pay cells in the register are stored as text | D016 | corrected value |
| DQ4 | 18 | quality | The catering summary for the third quarter is headed Quarter 2. The check dates show the third quarter | D019 | corrected value |
| DQ1 | 16 | duplicated | The second quarter 941 arrived twice: in the scanned set and as a phone photo | D003, D032 | counted once |
| DQ3 | 1 | missing | The fourth quarter 2025 Tennessee wage report is missing from the set. The 941 and the register cover the quarter | D014 | used independent source |
| DQ7 | 13 | conflicting | The payroll report includes reported tips and full overtime pay in class 9082, reports the President at full salary, and leaves out the catering company | D024 | used independent source, affects premium |
| DQ8 | 5 | conflicting | The first report of injury names the employer only as Copper Kettle, a name both companies use. The employer number on the report is Copper Kettle Catering LLC's, so the claim belongs to the catering company | D030 | no effect |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-TN-9082 | confirmed | -21,471.72 | -220.77 |
| F1 Exposure differs from estimate | F1-TN-9083 | confirmed | -46,812.00 | -385.96 |
| F8 Pay component error | F8-OT | confirmed | -4,714.50 | -45.26 |
| F8 Pay component error | F8-STORE_CERTIFICATE | confirmed | 6,500.00 | 67.81 |
| F7 Officer or owner error | F7-101 | confirmed | -33,642.94 | -350.96 |
| F11 Unlisted entity | F11-E2 | indeterminate | 99,274.00 | within class totals |
| F3 Wrong classification | F3-190 | confirmed | 42,240.00 | 389.24 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | TN |  |  | 7,788.70 |
| experience mod | TN |  | 0.97 | 7,555.04 |
| standard premium | TN |  |  | 7,555.04 |
| premium discount | TN |  |  | 7,555.04 |
| expense constant | TN |  |  | 7,715.04 |
| terrorism | TN |  |  | 7,837.10 |
| minimum premium | TN |  |  | 7,837.10 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-E2 | underwriting | Confirm whether Copper Kettle Catering LLC should be added as a named insured, and from what date | confirm: Underwriting will review adding Copper Kettle Catering LLC as a named insured from the policy effective date. This audit keeps its payroll held until the endorsement is issued. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c02-restaurant-group. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 369 |
| Derived, with formula and every input verified | 284 |
| Carrier system record | 104 |
| Date printed where its validity says, and matching | 114 |
| Unverified | 0 |

Three values from the expected payload show the forms a source takes.

Marcus Delaney's title, read from one box on Hospitality's Tennessee annual report:

```json
{
  "status": "stated",
  "raw": "President",
  "value": "President",
  "confidence": 0.99,
  "source": {
    "source_class": "document",
    "document_id": "D026",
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

The catering company's employer number, read from its scanned 941. This is the fact behind F11:

```json
{
  "status": "stated",
  "raw": "78-9738118",
  "value": "78-9738118",
  "confidence": 0.97,
  "source": {
    "source_class": "document",
    "document_id": "D007",
    "page": 3,
    "box": [
      196.4,
      61.4,
      262.7,
      75.2
    ]
  }
}
```

A server's reported tips for a quarter, added from each register cell. Tennessee excludes tips, so this entry is recorded and then left out of exposure:

```json
{
  "status": "stated",
  "raw": null,
  "value": 6552.0,
  "confidence": 0.99,
  "source": {
    "source_class": "document",
    "document_id": "D016",
    "parts": [
      {
        "document_id": "D016",
        "raw": "840.00",
        "sheet": "Payroll Register",
        "cell": "L15"
      },
      {
        "document_id": "D016",
        "raw": "924.00",
        "sheet": "Payroll Register",
        "cell": "L40"
      },
      {
        "document_id": "D016",
        "raw": "1,008.00",
        "sheet": "Payroll Register",
        "cell": "L65"
      },
      {
        "document_id": "D016",
        "raw": "840.00",
        "sheet": "Payroll Register",
        "cell": "L90"
      },
      {
        "document_id": "D016",
        "raw": "1,008.00",
        "sheet": "Payroll Register",
        "cell": "L115"
      },
      {
        "document_id": "D016",
        "raw": "1,008.00",
        "sheet": "Payroll Register",
        "cell": "L140"
      },
      {
        "document_id": "D016",
        "raw": "924.00",
        "sheet": "Payroll Register",
        "cell": "L165"
      }
    ]
  }
}
```

## The quality check

tools/quality_check.py checked 19 files and 5815 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 2125 of 2129 confirmed (2084 exactly, 35 by OCR of the page, 6 by OCR of the value's region) | 0 | 4 |

The warnings are OCR readings of scanned or photographed pages that differ from the label. They show what an extractor faces on those pages:

- D024 p1 class_rows[0].payroll: OCR reads '7¥Z,.00C', label says '982,000'
- D007 page 7: OCR does not find '20,078.00'
- D004 page 10: OCR does not find '829,994.43'
- D005 page 16: OCR does not find '244,261.26'
- D009 page 19: OCR does not find '24,584.00'

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
