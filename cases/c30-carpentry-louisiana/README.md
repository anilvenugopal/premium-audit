# W30. Teche Valley Carpentry, Inc.

A Louisiana carpentry contractor whose payroll grew well above its estimate, so the audit finds an additional premium. The carrier's notice of that premium went out 120 days after the audit was completed, past Louisiana's 90 days, so the premium cannot be collected.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-LA-5403118, 2025-07-01 to 2026-07-01, states LA |
| Carrier and agent | Prairie Shield Casualty Company, through Ark-La-Tex Commercial Insurance |
| Outcome | Complete, additional premium |
| Final premium | 29,175.52, against a deposit of 19,037.82 |
| Adjustment | 10,137.70 |
| Files received | 9 files holding 15 documents |
| Planted data quality issues | 2 |

## The scenario

Teche Valley Carpentry, Inc. does residential remodelling and finish carpentry in Lafayette, rated in Louisiana class 5403, with its office in 8810. Its policy with Prairie Shield Casualty Company ran from 1 July 2025 to 1 July 2026.

It hired three carpenters in the fall for two large remodels, so audited carpentry payroll is $469,804 against an estimate of $300,000. The audit finds an additional premium under F1. The overtime premium is excluded under F8.

The case tests the audit clock. Louisiana's rule in force from 1 July 2025 gives the carrier 90 days from the day the audit is completed to send the notice of additional premium, and limits an audit to three years after the policy ends.

| Step | Date | Days |
| --- | --- | --- |
| Policy ends | 1 July 2026 | |
| Audit completed | 3 August 2026 | |
| Notice due | 1 November 2026 | 90 |
| Notice sent, by certified mail | 1 December 2026 | 120 |

The notice is 30 days late, so the additional premium is refund only: the carrier keeps the audit result but cannot collect an additional premium. The result records the deadlines, whether the notice was given in time, and the reason, in its collectability section. The first quarter 2026 wage report arrived twice, and the fourth quarter 2025 941 had two Medicare digits transposed, which a 941-X corrects.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Teche Valley Carpentry, Inc. (ORG-0092) | named insured | 49-3340721 | 4721 Johnston Street, Suite B, Lafayette LA 70503 (street) | yes |
| Marcus Thibodeaux (PER-0082) | officer |  |  | yes |
| Renee Guidry (PER-0083) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0092["Teche Valley Carpentry, Inc."]
  PER0082["Marcus Thibodeaux"]
  PER0082 -->|officer of, President| ORG0092
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Marcus Thibodeaux | officer of, President | Teche Valley Carpentry, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-07-01, 2026-07-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Teche Valley audit records.pdf](documents/Teche%20Valley%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Teche Valley 941s.pdf](documents/Teche%20Valley%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025 |
| D003 | [Teche Valley 941s.pdf](documents/Teche%20Valley%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025. Planted: two Medicare digits transposed |
| D004 | [Teche Valley 941s.pdf](documents/Teche%20Valley%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2026 |
| D005 | [Teche Valley 941s.pdf](documents/Teche%20Valley%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2026 |
| D006 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Louisiana wage report, third quarter 2025 |
| D007 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Louisiana wage report, fourth quarter 2025 |
| D008 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Louisiana wage report, first quarter 2026. Planted: it arrived twice |
| D009 | [LA wage reports.pdf](documents/LA%20wage%20reports.pdf) | State wage report | PDF, 1 page | Louisiana wage report, second quarter 2026 |
| D010 | [Teche Valley payroll register FY26.xlsx](documents/Teche%20Valley%20payroll%20register%20FY26.xlsx) | Payroll register | XLSX | The payroll register for July 2025 to June 2026 |
| D011 | [Payroll report form Teche Valley.pdf](documents/Payroll%20report%20form%20Teche%20Valley.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D012 | [Information page WC-LA-5403118.pdf](documents/Information%20page%20WC-LA-5403118.pdf) | Policy information page | PDF, 1 page | The policy information page with the two Louisiana classes |
| D013 | [LA SOS annual report Teche Valley Carpentry 2025.pdf](documents/LA%20SOS%20annual%20report%20Teche%20Valley%20Carpentry%202025.pdf) | State annual registration | PDF, 1 page | The Louisiana annual report, naming the President |
| D014 | [LA ULS-1 Q1 2026 copy.pdf](documents/LA%20ULS-1%20Q1%202026%20copy.pdf) | State wage report | faxed PDF, 1 page |  |
| D015 | [941-X Q4 2025.pdf](documents/941-X%20Q4%202025.pdf) | Form 941-X adjusted quarterly return | scanned PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ2 | 17 | corrected | Two digits of the Medicare wages on the fourth quarter 2025 941 were transposed. A 941-X corrects them | D003 | used correction |
| DQ1 | 16 | duplicated | The first quarter 2026 Louisiana wage report arrived twice, once by fax | D008, D014 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-LA-5403 | confirmed | 169,803.56 | 11,117.38 |
| F1 Exposure differs from estimate | F1-LA-8810 | confirmed | 3,999.98 | 6.53 |
| F8 Pay component error | F8-OT | confirmed | -8,365.75 | -499.15 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | LA |  |  | 32,118.80 |
| experience mod | LA |  | 0.96 | 30,834.05 |
| standard premium | LA |  |  | 30,834.05 |
| premium discount | LA |  |  | 28,938.15 |
| expense constant | LA |  |  | 29,098.15 |
| terrorism | LA |  |  | 29,175.52 |
| minimum premium | LA |  |  | 29,175.52 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 185 |
| Derived, with formula and every input verified | 188 |
| Carrier system record | 66 |
| Date printed where its validity says, and matching | 51 |
| Unverified | 0 |

Two values show W30's evidence.

The collectability result, with the deadline the audit clock set and the reason:

```json
{
  "state": "LA",
  "notice_deadline": "2026-11-01",
  "notice_given": false,
  "lookback_limit": "2029-07-01",
  "collectable": "refund_only",
  "reason": "The notice of additional premium was not given by 2026-11-01"
}
```

The day the notice was sent, read from the carrier's workflow log:

```json
{
  "raw": "2026-12-01",
  "source": {"source_class": "audit_workflow", "system_file": "systems/audit_workflow.json", "record_id": "NTC"}
}
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
