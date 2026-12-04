# W29. Meadowlands Electrical Services, Inc.

A New Jersey electrical contractor on a six-month policy, whose crew earned an average hourly wage above the program's qualifying wage, so the audit gives the construction classification premium credit for the electrical class.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-NJ-7420615, 2026-01-01 to 2026-07-01, states NJ |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Raritan Bay Insurance Agency |
| Outcome | Complete, additional premium |
| Final premium | 11,772.83, against a deposit of 9,585.07 |
| Adjustment | 2,187.76 |
| Files received | 9 files holding 11 documents |
| Planted data quality issues | 2 |

## The scenario

Meadowlands Electrical Services, Inc. does electrical wiring in Bergen County, rated in New Jersey class 5190, with its office in 8810. Its policy with Allegheny Atlantic Insurance Company ran from 1 January 2026 to 1 July 2026.

The audited electrical payroll is $307,326 against an estimate of $235,000, so F1 raises an additional premium. The case tests the New Jersey construction classification premium adjustment program. The audit divides the payroll of each construction class by the hours worked in it. If the average hourly wage reaches the qualifying wage for the policy year ($38.00 in 2026), the credit of the wage band the average falls in applies to the manual premium of the class.

| Class | Payroll | Hours | Average hourly wage | Credit |
| --- | --- | --- | --- | --- |
| 5190 Electrical wiring | 307,326 | see the trace | 41.60 | 4 percent of the manual premium |
| 8810 Clerical | 63,999.91 | | Not a construction class | None |

The credit comes off after the experience modification and before the standard premium. The result shows it as its own premium step, and the trace shows the hours it read, with their documents, and the table rows it used. The second quarter 2026 wage report arrived twice, and the first quarter 941 had two Medicare digits transposed, which a 941-X corrects.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Meadowlands Electrical Services, Inc. (ORG-0093) | named insured | 70-4418293 | 62 Mercer Street, Hackensack NJ 07601 (street) | yes |
| Anthony Villano (PER-0084) | officer |  |  | yes |
| Denise Rutkowski (PER-0085) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0093["Meadowlands Electrical Services, Inc."]
  PER0084["Anthony Villano"]
  PER0084 -->|officer of, President| ORG0093
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Anthony Villano | officer of, President | Meadowlands Electrical Services, Inc. | audit records |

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
| D001 | [Meadowlands audit records.pdf](documents/Meadowlands%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [Meadowlands 941s.pdf](documents/Meadowlands%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026. Planted: two Medicare digits transposed |
| D003 | [Meadowlands 941s.pdf](documents/Meadowlands%20941s.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2026 |
| D004 | [NJ wage reports.pdf](documents/NJ%20wage%20reports.pdf) | State wage report | PDF, 1 page | New Jersey WR-30 wage report, first quarter 2026 |
| D005 | [NJ wage reports.pdf](documents/NJ%20wage%20reports.pdf) | State wage report | PDF, 1 page | New Jersey WR-30 wage report, second quarter 2026. Planted: it arrived twice |
| D006 | [Meadowlands payroll register.xlsx](documents/Meadowlands%20payroll%20register.xlsx) | Payroll register | XLSX | The payroll register for January to June 2026, with hours for each pay entry |
| D007 | [Payroll report form Meadowlands.pdf](documents/Payroll%20report%20form%20Meadowlands.pdf) | Insured payroll report | scanned PDF, 2 pages | The insured's payroll report. Scanned |
| D008 | [Information page WC-NJ-7420615.pdf](documents/Information%20page%20WC-NJ-7420615.pdf) | Policy information page | PDF, 1 page | The policy information page with the two New Jersey classes |
| D009 | [NJ annual report Meadowlands Electrical 2026.pdf](documents/NJ%20annual%20report%20Meadowlands%20Electrical%202026.pdf) | State annual registration | PDF, 1 page | The New Jersey annual report, naming the President |
| D010 | [WR-30 Q2 2026 copy.pdf](documents/WR-30%20Q2%202026%20copy.pdf) | State wage report | faxed PDF, 1 page |  |
| D011 | [941-X Q1 2026.pdf](documents/941-X%20Q1%202026.pdf) | Form 941-X adjusted quarterly return | scanned PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ2 | 17 | corrected | Two digits of the Medicare wages on the first quarter 2026 941 were transposed. A 941-X corrects them | D002 | used correction |
| DQ1 | 16 | duplicated | The second quarter 2026 New Jersey wage report arrived twice, once by fax | D005, D010 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-NJ-5190 | confirmed | 72,326.00 | 2,862.91 |
| F1 Exposure differs from estimate | F1-NJ-8810 | confirmed | 1,999.91 | 3.97 |
| F8 Pay component error | F8-OT | confirmed | -7,115.00 | -124.74 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | NJ |  |  | 13,076.54 |
| experience mod | NJ |  | 0.94 | 12,291.95 |
| construction wage credit | NJ |  | 4.0 | 11,774.29 |
| standard premium | NJ |  |  | 11,774.29 |
| premium discount | NJ |  |  | 11,612.83 |
| expense constant | NJ |  |  | 11,772.83 |
| terrorism | NJ |  |  | 11,772.83 |
| minimum premium | NJ |  |  | 11,772.83 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 97 |
| Derived, with formula and every input verified | 102 |
| Carrier system record | 60 |
| Date printed where its validity says, and matching | 43 |
| Unverified | 0 |

Two values show W29's evidence.

The premium step for the program credit:

```json
{
  "step": "construction_wage_credit",
  "input": 12941.5,
  "factor": 4.0,
  "output": 11774.29
}
```

The hours the rule read, as the trace lists them:

```json
{
  "path": "workers[*].pay_components[*].hours",
  "values": 32,
  "documents": ["D006"]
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
