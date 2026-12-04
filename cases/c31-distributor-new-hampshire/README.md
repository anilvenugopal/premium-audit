# W31. Granite State Building Supply, Inc.

A New Hampshire building supply distributor that ignored three requests for its records, then sent them, so the noncompliance charge is priced and removed, and whose audit was completed after the state's 120-day deadline, so its additional premium cannot be collected.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, mail audit |
| Policy | WC-NH-4402176, 2025-04-01 to 2026-04-01, states NH |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Raritan Bay Insurance Agency |
| Outcome | Complete, additional premium |
| Final premium | 12,103.80, against a deposit of 9,258.81 |
| Adjustment | 2,844.99 |
| Files received | 12 files holding 18 documents |
| Planted data quality issues | 1 |

## The scenario

Granite State Building Supply, Inc. is a wholesale distributor in Manchester with a yard, a counter and three delivery trucks. Its policy with Allegheny Atlantic Insurance Company carries the Audit Noncompliance Charge Endorsement.

| Date | Event |
| --- | --- |
| 1 April 2026 | The policy ends |
| 14 April 2026 | First audit request, by mail |
| 12 May 2026 | Second request, certified mail. The receipt is signed |
| 9 June 2026 | Telephone call, no answer |
| 2 July 2026 | The insured sends its records |
| 30 July 2026 | The 120 day deadline for the audit |
| 12 August 2026 | The audit is completed |

Two rules apply. The rule for the noncompliance charge of the state checks that the endorsement was attached at inception and that the carrier made the required attempts, and prices the charge at three times the estimated premium ($27,776.43). Its conditions are met, but the insured then sent the records and the audit was completed, so the endorsement removes the charge. The rule for audit deadlines marks the additional premium refund only, because the audit was completed after 30 July 2026. The result carries both, in its noncompliance and collectability sections.

The fourth quarter 2025 wage report arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Granite State Building Supply, Inc. (ORG-0099) | named insured | 69-1936052 | 415 Gold Street, Manchester NH 03103 (street) | yes |
| Russell Bouchard (PER-0094) | officer |  |  | yes |
| Linda Pelkey (PER-0095) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0099["Granite State Building Supply, Inc."]
  PER0094["Russell Bouchard"]
  PER0094 -->|officer of, President| ORG0099
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Russell Bouchard | officer of, President | Granite State Building Supply, Inc. | audit records |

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
| D001 | [Granite State audit records.pdf](documents/Granite%20State%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's apology and the records |
| D002 | [Granite State 941s.pdf](documents/Granite%20State%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2025 |
| D003 | [Granite State 941s.pdf](documents/Granite%20State%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2025 |
| D004 | [Granite State 941s.pdf](documents/Granite%20State%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, fourth quarter 2025 |
| D005 | [Granite State 941s.pdf](documents/Granite%20State%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026 |
| D006 | [NH wage reports.pdf](documents/NH%20wage%20reports.pdf) | State wage report | PDF, 1 page | New Hampshire wage report, second quarter 2025 |
| D007 | [NH wage reports.pdf](documents/NH%20wage%20reports.pdf) | State wage report | PDF, 1 page | New Hampshire wage report, third quarter 2025 |
| D008 | [NH wage reports.pdf](documents/NH%20wage%20reports.pdf) | State wage report | PDF, 1 page | New Hampshire wage report, fourth quarter 2025. Planted: it arrived twice |
| D009 | [NH wage reports.pdf](documents/NH%20wage%20reports.pdf) | State wage report | PDF, 1 page | New Hampshire wage report, first quarter 2026 |
| D010 | [Granite State payroll register.xlsx](documents/Granite%20State%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register for the policy year |
| D011 | [Payroll report form Granite State.pdf](documents/Payroll%20report%20form%20Granite%20State.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D012 | [Information page WC-NH-4402176.pdf](documents/Information%20page%20WC-NH-4402176.pdf) | Policy information page | PDF, 1 page | The policy information page with the three classes and the endorsement |
| D013 | [NH annual report Granite State Building Supply 2026.pdf](documents/NH%20annual%20report%20Granite%20State%20Building%20Supply%202026.pdf) | State annual registration | PDF, 1 page | The New Hampshire annual report, naming the President |
| D014 | [Audit request 04-14-2026.pdf](documents/Audit%20request%2004-14-2026.pdf) | Audit request | PDF, 1 page | The first audit request, 14 April 2026 |
| D015 | [Second request certified 05-12-2026.pdf](documents/Second%20request%20certified%2005-12-2026.pdf) | Audit request | PDF, 1 page | The second request by certified mail, 12 May 2026 |
| D016 | [WC 00 04 24 Audit Noncompliance Charge Endorsement.pdf](documents/WC%2000%2004%2024%20Audit%20Noncompliance%20Charge%20Endorsement.pdf) | Endorsement | PDF, 1 page | The Audit Noncompliance Charge Endorsement, WC 00 04 24 |
| D017 | [Audit activity log.pdf](documents/Audit%20activity%20log.pdf) | Other | PDF, 1 page | The carrier's audit activity log |
| D018 | [NHES Q4 2025 copy.pdf](documents/NHES%20Q4%202025%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The fourth quarter 2025 New Hampshire wage report arrived twice, once by fax | D008, D018 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-NH-7380 | confirmed | 41,365.00 | 1,604.96 |
| F1 Exposure differs from estimate | F1-NH-8018 | confirmed | 62,874.54 | 1,396.63 |
| F1 Exposure differs from estimate | F1-NH-8810 | confirmed | 10,000.08 | 13.58 |
| F8 Pay component error | F8-OT | confirmed | -7,615.75 | -199.23 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | NH |  |  | 12,431.43 |
| experience mod | NH |  | 0.97 | 12,058.49 |
| standard premium | NH |  |  | 12,058.49 |
| premium discount | NH |  |  | 11,871.17 |
| expense constant | NH |  |  | 12,031.17 |
| terrorism | NH |  |  | 12,103.80 |
| minimum premium | NH |  |  | 12,103.80 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 184 |
| Derived, with formula and every input verified | 194 |
| Carrier system record | 85 |
| Date printed where its validity says, and matching | 52 |
| Unverified | 0 |

Two values show W31's evidence.

The noncompliance charge the rule priced, and what became of it:

```json
{
  "state": "NH",
  "method": "multiple_of_premium",
  "factor": 3.0,
  "amount": 27776.43,
  "conditions_met": true,
  "applied": false
}
```

The audit deadline the audit clock set:

```json
{"audit_deadline": "2026-07-30", "completed_on_time": false, "collectable": "refund_only"}
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
