# W33. Gulf Breeze Taxi & Shuttle, Inc.

A Florida taxicab company whose drivers lease the cabs, so the state sets the payroll for each vehicle, and whose drug-free workplace certificate lapsed in the middle of the policy, so the credit it claimed is reversed.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, telephone audit |
| Policy | WC-FL-7210946, 2026-01-01 to 2026-07-01, states FL |
| Carrier and agent | Peachstate Mutual Insurance Company, through Caloosahatchee Insurance Group |
| Outcome | Complete, additional premium |
| Final premium | 46,087.78, against a deposit of 39,130.62 |
| Adjustment | 6,957.16 |
| Files received | 10 files holding 12 documents |
| Planted data quality issues | 1 |

## The scenario

Gulf Breeze Taxi & Shuttle, Inc. runs twelve cabs in Fort Myers, rated in Florida class 7370 with its office in 8810. Its policy with Peachstate Mutual Insurance Company ran from 1 January 2026 to 1 July 2026.

Its drivers lease the cabs and are not on payroll. For such a company Florida sets payroll for each vehicle, $101,000 a year from 1 January 2026. The fleet schedule gives the days each cab was in service, and the audit turns the days into vehicle years.

| Item | Value |
| --- | --- |
| Cabs | 12 |
| Days in service, all cabs | 2,086 |
| Vehicle years | 5.7151 |
| Payroll set per vehicle year | $101,000 |
| Payroll set for the fleet | $577,225.10 |

The policy claims the drug-free workplace credit at 5 percent of the manual premium. The certificate runs to 31 March 2026, which is before the end of the audited period, so the audit reverses the credit. The result shows two premium credit steps: the credit the policy claimed, and its reversal. The first quarter 2026 wage report arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Gulf Breeze Taxi & Shuttle, Inc. (ORG-0096) | named insured | 96-7210385 | 3318 Cleveland Avenue, Fort Myers FL 33901 (street) | yes |
| Nestor Villaverde (PER-0090) | officer |  |  | yes |
| Patrice Ouellette (PER-0091) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0096["Gulf Breeze Taxi & Shuttle, Inc."]
  PER0090["Nestor Villaverde"]
  PER0090 -->|officer of, President| ORG0096
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Nestor Villaverde | officer of, President | Gulf Breeze Taxi & Shuttle, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2026-01-01, 2026-07-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Gulf Breeze audit records.pdf](documents/Gulf%20Breeze%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Gulf Breeze 941s.pdf](documents/Gulf%20Breeze%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2026 |
| D003 | [Gulf Breeze 941s.pdf](documents/Gulf%20Breeze%20941s.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2026 |
| D004 | [FL wage reports.pdf](documents/FL%20wage%20reports.pdf) | State wage report | PDF, 1 page | Florida RT-6 wage report, first quarter 2026. Planted: it arrived twice |
| D005 | [FL wage reports.pdf](documents/FL%20wage%20reports.pdf) | State wage report | PDF, 1 page | RT-6, second quarter 2026 |
| D006 | [Gulf Breeze payroll register.xlsx](documents/Gulf%20Breeze%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register for January to June 2026, for the dispatchers, mechanics and office |
| D007 | [Payroll report form Gulf Breeze.pdf](documents/Payroll%20report%20form%20Gulf%20Breeze.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Scanned |
| D008 | [Information page WC-FL-7210946.pdf](documents/Information%20page%20WC-FL-7210946.pdf) | Policy information page | PDF, 1 page | The policy information page with the two classes |
| D009 | [FL annual report Gulf Breeze Taxi 2026.pdf](documents/FL%20annual%20report%20Gulf%20Breeze%20Taxi%202026.pdf) | State annual registration | PDF, 1 page | The Florida annual report, naming the President |
| D010 | [Cab fleet schedule January to June 2026.pdf](documents/Cab%20fleet%20schedule%20January%20to%20June%202026.pdf) | Other | PDF, 1 page | The cab fleet schedule, with the days each cab was in service |
| D011 | [Drug-free workplace certificate.pdf](documents/Drug-free%20workplace%20certificate.pdf) | Other | PDF, 1 page | The drug-free workplace certificate, from 1 April 2025 to 31 March 2026 |
| D012 | [RT-6 Q1 2026 copy.pdf](documents/RT-6%20Q1%202026%20copy.pdf) | State wage report | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The first quarter 2026 Florida wage report arrived twice, once by fax | D004, D012 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-FL-7370 | confirmed | 82,107.06 | 5,612.28 |
| F8 Pay component error | F8-OT | confirmed | -1,895.00 | -118.04 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | FL |  |  | 45,734.59 |
| experience mod | FL |  | 1.08 | 49,393.36 |
| premium credit | FL |  | -5.0 | 47,106.63 |
| premium credit | FL |  | 5.0 | 49,393.36 |
| standard premium | FL |  |  | 49,393.36 |
| premium discount | FL |  |  | 45,808.56 |
| expense constant | FL |  |  | 45,968.56 |
| terrorism | FL |  |  | 46,087.78 |
| minimum premium | FL |  |  | 46,087.78 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 78 |
| Derived, with formula and every input verified | 85 |
| Carrier system record | 64 |
| Date printed where its validity says, and matching | 37 |
| Unverified | 0 |

Two values show W33's evidence.

The vehicle years the rule read, as a derived value citing the days printed for each cab:

```json
{
  "unit": "vehicle",
  "count": 5.7151
}
```

The two premium steps for the credit:

```json
[
  {"step": "premium_credit", "input": 45734.59, "factor": -5.0, "output": 47106.63},
  {"step": "premium_credit", "input": 45734.59, "factor": 5.0, "output": 49393.36}
]
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
