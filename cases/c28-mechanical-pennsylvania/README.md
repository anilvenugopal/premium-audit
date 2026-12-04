# W28. Keystone Mechanical Services, Inc.

A Pennsylvania mechanical contractor whose policy was cancelled by the insured after one month and audited at cancellation, with the construction classification premium credit for its crew, a certified safety committee, and a short-rate cancellation the audit cannot price.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-PA-613480, 2026-10-01 to 2027-10-01, states PA |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Brandywine Valley Insurance Agency |
| Outcome | Complete, auditor review needed |
| Final premium | 1,922.06, against a deposit of 14,335.99 |
| Adjustment | 704.48 |
| Files received | 8 files holding 8 documents |
| Planted data quality issues | 1 |

## The scenario

Keystone Mechanical Services, Inc. installs and services heating, cooling and piping systems in Montgomery County, rated in Pennsylvania class 5537 with its office in 0953. Its policy with Allegheny Atlantic Insurance Company took effect on 1 October 2026. The insured cancelled it on 1 November 2026.

| Fact | Value |
| --- | --- |
| Policy term | 1 October 2026 to 1 October 2027 |
| Cancelled by the insured | 1 November 2026 |
| Audit period | 1 October 2026 to 31 October 2026 |
| Deposit billed | $14,335.99 for the whole term |
| Return premium credited | $13,118.41, pro rata on the 334 unearned days |

The audit covers only the days the policy ran, and the estimate is cut to the same days. The case tests three rules. The construction classification premium credit: the crew's average hourly wage is between $43.60 and $44.29, in the band that earns 13 percent. The safety committee credit: the certificate covers the audited period, so the credit stands and the rule reverses nothing. The cancellation method: the insured cancelled and the policy has no pro rata endorsement, so the return premium is short rate, but the short-rate table is not loaded, so the audit raises a review item and the outcome is auditor review.

The case also shows that no 941 or state wage report exists yet for the month audited, because the fourth quarter return is not due until the end of January 2027. The audit rests on the payroll register and the payroll service's quarter-to-date summary.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Keystone Mechanical Services, Inc. (ORG-0095) | named insured | 17-5530482 | 880 Valley Forge Road, Suite 12, Norristown PA 19401 (street) | yes |
| Frank Dellacroce (PER-0088) | officer |  |  | yes |
| Joanne Wiczek (PER-0089) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0095["Keystone Mechanical Services, Inc."]
  PER0088["Frank Dellacroce"]
  PER0088 -->|officer of, President| ORG0095
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Frank Dellacroce | officer of, President | Keystone Mechanical Services, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2026-10-01, 2027-10-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Keystone Mechanical audit records.pdf](documents/Keystone%20Mechanical%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Keystone Mechanical payroll register.xlsx](documents/Keystone%20Mechanical%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register, September to November 2026 |
| D003 | [Payroll report form Keystone Mechanical.pdf](documents/Payroll%20report%20form%20Keystone%20Mechanical.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D004 | [Information page WC-PA-613480.pdf](documents/Information%20page%20WC-PA-613480.pdf) | Policy information page | PDF, 1 page | The policy information page with the two classes |
| D005 | [PA annual report Keystone Mechanical 2026.pdf](documents/PA%20annual%20report%20Keystone%20Mechanical%202026.pdf) | State annual registration | PDF, 1 page | The Pennsylvania annual report, naming the President |
| D006 | [Safety committee certification.pdf](documents/Safety%20committee%20certification.pdf) | Other | PDF, 1 page | The certificate of the workplace safety committee, certified from 15 September 2026 to 14 September 2027. Planted: it arrived twice |
| D007 | [Payroll Summary Q4 2026 to date.pdf](documents/Payroll%20Summary%20Q4%202026%20to%20date.pdf) | Payroll register | PDF, 1 page | The payroll service's summary of the fourth quarter to date |
| D008 | [Safety committee certification fax copy.pdf](documents/Safety%20committee%20certification%20fax%20copy.pdf) | Other | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The safety committee certificate arrived twice, once by fax | D006, D008 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-PA-0953 | confirmed | 13,000.22 | 26.18 |
| F1 Exposure differs from estimate | F1-PA-5537 | confirmed | 28,691.74 | 770.29 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | PA |  |  | 2,143.12 |
| experience mod | PA |  | 0.95 | 2,035.96 |
| construction wage credit | PA |  | 13.0 | 1,762.06 |
| standard premium | PA |  |  | 1,762.06 |
| premium discount | PA |  |  | 1,762.06 |
| expense constant | PA |  |  | 1,922.06 |
| terrorism | PA |  |  | 1,922.06 |
| minimum premium | PA |  |  | 1,922.06 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-CANCELLATION-METHOD-PA-short-rate | auditor | The short-rate table state_short_rate_table is not loaded, so the return premium of the cancellation cannot be priced | confirm: The insured cancelled and the policy has no pro rata endorsement, so the cancellation is short rate. Billing prices the return premium from the filed table. The audit result stands. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c28-mechanical-pennsylvania. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 108 |
| Derived, with formula and every input verified | 106 |
| Carrier system record | 64 |
| Date printed where its validity says, and matching | 122 |
| Unverified | 0 |

Two values show W28's evidence.

The review item the cancellation raised:

```json
{
  "item_id": "RV-CANCELLATION-METHOD-PA-short-rate",
  "text": "The short-rate table state_short_rate_table is not loaded, so the return premium of the cancellation cannot be priced",
  "who_confirms": "auditor"
}
```

The dates the safety committee certificate covers, read from the certificate:

```json
{
  "certified_from": "2026-09-15",
  "certified_to": "2027-09-14"
}
```

## The quality check

tools/quality_check.py checked 8 files and 589 labelled values.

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

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
