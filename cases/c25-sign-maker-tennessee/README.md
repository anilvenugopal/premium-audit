# W25. Cumberland Sign & Graphics, Inc.

A Tennessee sign maker whose policy starts on 16 March 2025 and whose payroll runs on calendar months, so the audit uses 1 March 2025 to 1 March 2026 and the records outside it are set aside or split.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, telephone audit |
| Policy | WC-TN-905276, 2025-03-16 to 2026-03-16, states TN |
| Carrier and agent | Peachstate Mutual Insurance Company, through Volunteer State Insurance Agency |
| Outcome | Complete, additional premium |
| Final premium | 15,506.05, against a deposit of 11,564.57 |
| Adjustment | 3,941.48 |
| Files received | 8 files holding 16 documents |
| Planted data quality issues | 1 |

## The scenario

Cumberland Sign & Graphics, Inc. makes and installs commercial signs, rated in the project's test class 99020 with its office in 8810. Its policy with Peachstate Mutual Insurance Company ran from 16 March 2025 to 16 March 2026.

Its payroll runs by calendar month, so the carrier set the audit period to whole months: 1 March 2025 to 28 February 2026. That is 15 days from the policy period at each end, and the rule for the audit period accepts a period within 30 days.

| Period | From | To |
| --- | --- | --- |
| Policy | 16 March 2025 | 15 March 2026 |
| Audit period used | 1 March 2025 | 28 February 2026 |

The register runs from February 2025 to April 2026 and the 941s and wage reports cover five quarters, so some records fall outside the audit period. The date check sets aside checks paid outside it, splits a quarterly record that crosses it by check date, and counts only what is inside it. The audited payroll in class 99020 is $454,365 against an estimate of $330,000, so F1 raises an additional premium. The third quarter 2025 wage report arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Cumberland Sign & Graphics, Inc. (ORG-0094) | named insured | 07-2284916 | 2204 Memorial Boulevard, Suite 6, Murfreesboro TN 37129 (street) | yes |
| Wesley Tackett (PER-0086) | officer |  |  | yes |
| Marcy Gaither (PER-0087) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0094["Cumberland Sign & Graphics, Inc."]
  PER0086["Wesley Tackett"]
  PER0086 -->|officer of, President| ORG0094
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Wesley Tackett | officer of, President | Cumberland Sign & Graphics, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-03-16, 2026-03-16
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Cumberland Sign audit records.pdf](documents/Cumberland%20Sign%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Cumberland Sign 941s.pdf](documents/Cumberland%20Sign%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2025, which spans the start of the audit period |
| D003 | [Cumberland Sign 941s.pdf](documents/Cumberland%20Sign%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2025 |
| D004 | [Cumberland Sign 941s.pdf](documents/Cumberland%20Sign%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025 |
| D005 | [Cumberland Sign 941s.pdf](documents/Cumberland%20Sign%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025 |
| D006 | [Cumberland Sign 941s.pdf](documents/Cumberland%20Sign%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2026, which spans the end of the audit period |
| D007 | [TN wage reports.pdf](documents/TN%20wage%20reports.pdf) | State wage report | PDF, 1 page | Tennessee wage report, first quarter 2025 |
| D008 | [TN wage reports.pdf](documents/TN%20wage%20reports.pdf) | State wage report | PDF, 1 page | Tennessee wage report, second quarter 2025 |
| D009 | [TN wage reports.pdf](documents/TN%20wage%20reports.pdf) | State wage report | PDF, 1 page | Tennessee wage report, third quarter 2025. Planted: it arrived twice |
| D010 | [TN wage reports.pdf](documents/TN%20wage%20reports.pdf) | State wage report | PDF, 1 page | Tennessee wage report, fourth quarter 2025 |
| D011 | [TN wage reports.pdf](documents/TN%20wage%20reports.pdf) | State wage report | PDF, 1 page | Tennessee wage report, first quarter 2026 |
| D012 | [Cumberland Sign payroll register.xlsx](documents/Cumberland%20Sign%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register by calendar month, February 2025 to April 2026 |
| D013 | [Payroll report form Cumberland Sign.pdf](documents/Payroll%20report%20form%20Cumberland%20Sign.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D014 | [Information page WC-TN-905276.pdf](documents/Information%20page%20WC-TN-905276.pdf) | Policy information page | PDF, 1 page | The policy information page with the two classes |
| D015 | [TN annual report Cumberland Sign 2025.pdf](documents/TN%20annual%20report%20Cumberland%20Sign%202025.pdf) | State annual registration | PDF, 1 page | The Tennessee annual report, naming the President |
| D016 | [TN wage report Q3 2025 copy.pdf](documents/TN%20wage%20report%20Q3%202025%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The third quarter 2025 Tennessee wage report arrived twice, once by fax | D009, D016 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-TN-8810 | confirmed | 2,000.04 | 2.24 |
| F1 Exposure differs from estimate | F1-TN-99020 | confirmed | 124,364.54 | 4,312.96 |
| F8 Pay component error | F8-OT | confirmed | -6,064.25 | -192.08 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | TN |  |  | 15,490.19 |
| experience mod | TN |  | 1.02 | 15,799.99 |
| standard premium | TN |  |  | 15,799.99 |
| premium discount | TN |  |  | 15,272.19 |
| expense constant | TN |  |  | 15,432.19 |
| terrorism | TN |  |  | 15,506.05 |
| minimum premium | TN |  |  | 15,506.05 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 322 |
| Derived, with formula and every input verified | 301 |
| Carrier system record | 66 |
| Date printed where its validity says, and matching | 170 |
| Unverified | 0 |

Two values show W25's evidence.

The audit period the rule accepted:

```json
{
  "from": "2025-03-01",
  "to": "2026-02-28"
}
```

The audit period the carrier set, read from its workflow record:

```json
{
  "raw": "2025-03-01",
  "source": {"source_class": "audit_workflow", "system_file": "systems/audit_workflow.json", "record_id": "AP"}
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
