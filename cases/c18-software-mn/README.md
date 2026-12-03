# W18. Northstar Ledger Software, Inc.

An accounting software developer in Minneapolis that cut sixteen positions in March 2025, so its payroll fell well below the estimate. Its two field hardware technicians install equipment at client sites and belong in an installation class, not the clerical one, but that correction applies only to the renewal policy. The outcome is a return premium.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, telephone audit |
| Policy | WC-MN-4410876, 2025-01-01 to 2026-01-01, states MN |
| Carrier and agent | Prairie Shield Casualty Company, through North Star Business Insurance |
| Outcome | Complete, return premium |
| Final premium | 3,777.00, against a deposit of 7,110.58 |
| Adjustment | -3,333.58 |
| Files received | 12 files holding 18 documents |
| Planted data quality issues | 3 |

## The scenario

Northstar Ledger Software, Inc. develops accounting software. Its policy with Prairie Shield ran from 1 January 2025 to 1 January 2026, with staff in the clerical class 8810 and outside sales in 8742.

In March 2025 the company closed its hosting business and cut sixteen positions, fourteen in engineering and two in sales. The staff reduction notice records it. Clerical and sales payroll fell well below the estimates, and the audit raises F1 downward for both.

Two field hardware technicians, Lars Nygaard and Tomas Rivera, install and repair point-of-sale terminals, receipt printers and servers at client sites. Their job description says so, and the service tickets show 48 site visits through the year, each with the work done and the hours on site. Work installing equipment at client premises is not clerical. The audit finds that both belong in 5191 and raises F3 upward. The insured's payroll report and the prior audit kept them in 8810, and the case treats that as no misrepresentation of their duties. The audit is completed on 12 February 2026, after the policy ended, so the correction timing rule applies it only to the renewal policy. F3 changes no premium in this term. The result records the renewal date as the day the correction takes effect, and the next term estimate puts the technicians in 5191.

The net effect is a return premium.

A possible rule, shown in this case only. The bureau's manual rule on corrections in classification (NCCI Basic Manual Rule 1-F) lets a correction that lowers premium apply from the start of the policy. A correction that raises premium applies from the start only if it is found in the first 120 days. From day 121 until the last 90 days of the term it applies from the date of discovery. In the last 90 days of the term, or after the term, it applies only to the renewal policy. Two exceptions take it back to the start: the insured misrepresented its operations, or the risk is construction, oil and gas field, employee leasing or labor contracting. W18 applies this rule, and it is the only case that does. Two things are not confirmed. The table that holds the rule is marked needs_licensed_confirmation, and it is not confirmed that the rule governs a class error found at a final audit, as opposed to a correction made during the term. Other cases that raise premium by reclassifying workers at audit, for example W2 and W10, are rated from the start of the policy, as they were designed before the rule was added. If the licensed text confirms this reading, those cases would change and their premiums would fall.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Northstar Ledger Software, Inc. (ORG-0069) | named insured | 49-4583274 | 250 Marquette Avenue South, Suite 900, Minneapolis MN 55401 (street) | yes |
| Ingrid Solberg (PER-0054) | officer |  |  | yes |
| Erik Fjelstad (PER-0081) | officer |  |  | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| North Star Business Insurance (ORG-0082) | agent |  |  | no |
| Holly Peterson (PER-0055) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0069["Northstar Ledger Software, Inc."]
  PER0054["Ingrid Solberg"]
  PER0081["Erik Fjelstad"]
  PER0054 -->|officer of, Chief Executive Officer| ORG0069
  PER0081 -->|officer of, Chief Executive Officer| ORG0069
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Ingrid Solberg | officer of, Chief Executive Officer | Northstar Ledger Software, Inc. | audit records |
| Erik Fjelstad | officer of, Chief Executive Officer | Northstar Ledger Software, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-01-01, 2026-01-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Northstar WC audit 2025.pdf](documents/Northstar%20WC%20audit%202025.pdf) | Email | PDF, 1 page | The office manager's email with the records |
| D002 | [Northstar 941s 2025.pdf](documents/Northstar%20941s%202025.pdf) | Form 941 | PDF, 3 pages |  |
| D003 | [Northstar 941s 2025.pdf](documents/Northstar%20941s%202025.pdf) | Form 941 | PDF, 3 pages |  |
| D004 | [Northstar 941s 2025.pdf](documents/Northstar%20941s%202025.pdf) | Form 941 | PDF, 3 pages |  |
| D005 | [Northstar 941s 2025.pdf](documents/Northstar%20941s%202025.pdf) | Form 941 | PDF, 3 pages |  |
| D006 | [MN UI wage detail 2025.pdf](documents/MN%20UI%20wage%20detail%202025.pdf) | State wage report | PDF, 1 page |  |
| D007 | [MN UI wage detail 2025.pdf](documents/MN%20UI%20wage%20detail%202025.pdf) | State wage report | PDF, 1 page |  |
| D008 | [MN UI wage detail 2025.pdf](documents/MN%20UI%20wage%20detail%202025.pdf) | State wage report | PDF, 1 page |  |
| D009 | [MN UI wage detail 2025.pdf](documents/MN%20UI%20wage%20detail%202025.pdf) | State wage report | PDF, 1 page |  |
| D010 | [Northstar payroll register 2025.xlsx](documents/Northstar%20payroll%20register%202025.xlsx) | Payroll register | XLSX | The 2025 payroll register. Planted: the fourth quarter total 900.00 high |
| D011 | [Job description - Field Hardware Technician.pdf](documents/Job%20description%20-%20Field%20Hardware%20Technician.pdf) | Job description | PDF, 1 page | The job description for the field hardware technicians |
| D012 | [Staff reduction notice March 2025.pdf](documents/Staff%20reduction%20notice%20March%202025.pdf) | Email | PDF, 1 page | The staff reduction notice of March 2025 |
| D013 | [Payroll report form Northstar.pdf](documents/Payroll%20report%20form%20Northstar.pdf) | Insured payroll report | PDF, 1 page | The insured's payroll report. Planted: the technicians in 8810 |
| D014 | [Information page WC-MN-4410876.pdf](documents/Information%20page%20WC-MN-4410876.pdf) | Policy information page | PDF, 1 page | The policy information page |
| D015 | [MN SOS annual renewal Northstar 2025.pdf](documents/MN%20SOS%20annual%20renewal%20Northstar%202025.pdf) | State annual registration | PDF, 1 page | The Minnesota annual renewal, naming Ingrid Solberg as chief executive officer |
| D016 | [Field service tickets 2025.xlsx](documents/Field%20service%20tickets%202025.xlsx) | Time record | XLSX | Field service tickets for 2025: 48 visits to client sites by the two technicians |
| D017 | [Board resolution June 2025.pdf](documents/Board%20resolution%20June%202025.pdf) | Officer record | PDF, 1 page | The board resolution of 20 June 2025: the chief executive resigns effective 30 June, and a successor is appointed effective 1 July |
| D018 | [MN SOS amended annual renewal Northstar 2025.pdf](documents/MN%20SOS%20amended%20annual%20renewal%20Northstar%202025.pdf) | State annual registration | PDF, 1 page | The amended annual renewal filed 14 July 2025, naming the successor as chief executive |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 18 | quality | The fourth quarter total in the register is 900.00 higher than its check date totals | D010 | corrected value, affects premium |
| DQ1 | 13 | conflicting | The payroll report places the two field hardware technicians in 8810. Their job description puts most of their time at client sites | D013 | used independent source, affects premium |
| DQ2 | 12 | conflicting | The prior audit placed all staff except sales in 8810 | D013 | no effect |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-MN-8742 | confirmed | -159,692.36 | -595.81 |
| F1 Exposure differs from estimate | F1-MN-8810 | confirmed | -1,880,334.84 | -2,737.77 |
| F8 Pay component error | F8-OT | confirmed | -1,453.00 | -2.12 |
| F8 Pay component error | F8-SEVERANCE-RELEASE_PAYMENT | confirmed | -48,000.00 | -69.89 |
| F3 Wrong classification | F3-300 | confirmed | 0.00 | 0.00 |
| F3 Wrong classification | F3-301 | confirmed | 0.00 | 0.00 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | MN |  |  | 3,974.73 |
| experience mod | MN |  | 0.91 | 3,617.00 |
| standard premium | MN |  |  | 3,617.00 |
| premium discount | MN |  |  | 3,617.00 |
| expense constant | MN |  |  | 3,777.00 |
| terrorism | MN |  |  | 3,777.00 |
| minimum premium | MN |  |  | 3,777.00 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 269 |
| Derived, with formula and every input verified | 133 |
| Carrier system record | 68 |
| Date printed where its validity says, and matching | 137 |
| Unverified | 0 |

Two values show W18's evidence.

One technician's reclassification. It applies only to the renewal policy, so it changes no premium in this term:

```json
{
  "instance_id": "F3-300",
  "finding_id": "F3",
  "status": "confirmed",
  "state": "MN",
  "class_code": "5191",
  "exposure_change": 0.0,
  "premium_change": 0.0
}
```

The first service ticket, each cell labelled where it sits:

```json
[
  {
    "field": "row[SR-4133].ticket",
    "raw": "SR-4133",
    "sheet": "Tickets",
    "cell": "A6"
  },
  {
    "field": "row[SR-4133].date",
    "raw": "01/12/2025",
    "sheet": "Tickets",
    "cell": "B6"
  },
  {
    "field": "row[SR-4133].client",
    "raw": "Client 1268",
    "sheet": "Tickets",
    "cell": "C6"
  },
  {
    "field": "row[SR-4133].city",
    "raw": "St. Paul",
    "sheet": "Tickets",
    "cell": "D6"
  },
  {
    "field": "row[SR-4133].technician",
    "raw": "Tomas Rivera",
    "sheet": "Tickets",
    "cell": "E6"
  },
  {
    "field": "row[SR-4133].work",
    "raw": "Install six workstations and cabling",
    "sheet": "Tickets",
    "cell": "F6"
  },
  {
    "field": "row[SR-4133].hours",
    "raw": "6.0",
    "sheet": "Tickets",
    "cell": "G6"
  }
]
```

## The quality check

tools/quality_check.py checked 12 files and 4422 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1351 of 1351 confirmed (1351 exactly, 0 by OCR of the page, 0 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
