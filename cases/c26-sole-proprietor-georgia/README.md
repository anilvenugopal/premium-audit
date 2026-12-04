# W26. Dale Whitlock

A Georgia sole proprietor who works alone, has no employees and is excluded from the policy, so every class has no exposure and the minimum premium applies.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, mail audit |
| Policy | WC-GA-3318204, 2025-03-01 to 2026-03-01, states GA |
| Carrier and agent | Peachstate Mutual Insurance Company, through Caloosahatchee Insurance Group |
| Outcome | complete_zero_exposure |
| Final premium | 1,296.00, against a deposit of 3,577.00 |
| Adjustment | -2,281.00 |
| Files received | 4 files holding 4 documents |
| Planted data quality issues | 0 |

## The scenario

Whitlock Finish Carpentry is the trade name of Dale Whitlock, a sole proprietor in Gainesville, Georgia. His policy with Peachstate Mutual Insurance Company ran from 1 March 2025 to 1 March 2026. He estimated $60,000 of payroll in class 5403 and the carrier billed a deposit of $3,577.00.

He worked alone, paid no wages and has no employees. As a sole proprietor he is excluded from the policy, so his own earnings are not payroll. Nothing else enters the audit: no subcontractor, no leased labor, no payroll record exists.

| Fact | Value |
| --- | --- |
| Audited exposure, class 5403 | $0.00 |
| Deposit billed | $3,577.00 |
| Minimum premium | $1,296.00 |
| Return premium | $2,281.00 |

The result has the new outcome code for an audit with no exposure. The rule for zero exposure says that every class has none and that the minimum premium applies. The minimum premium is the carrier's multiple of the highest rate of the classes the policy was written for, plus the expense constant, up to the carrier's maximum. The unit statistical report is a no-exposure report, valued 18 months after the policy effective month.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Dale Whitlock (ORG-0097) | named insured | 89-6104772 | 1417 Dogwood Lane, Gainesville GA 30501 (street) | yes |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-03-01, 2026-03-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Whitlock audit records.pdf](documents/Whitlock%20audit%20records.pdf) | Email | PDF, 1 page | The insured's note: he works alone, hired nobody and paid no wages |
| D002 | [Payroll report form Whitlock.pdf](documents/Payroll%20report%20form%20Whitlock.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report form, with no payroll. Scanned |
| D003 | [Information page WC-GA-3318204.pdf](documents/Information%20page%20WC-GA-3318204.pdf) | Policy information page | PDF, 1 page | The policy information page, an individual with one class |
| D004 | [Georgia Department of Labor no wages letter.pdf](documents/Georgia%20Department%20of%20Labor%20no%20wages%20letter.pdf) | Other | PDF, 1 page | The state employer account statement: no wages reported for four quarters |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | GA |  |  | 0.00 |
| experience mod | GA |  | 1.0 | 0.00 |
| standard premium | GA |  |  | 0.00 |
| premium discount | GA |  |  | 0.00 |
| expense constant | GA |  |  | 160.00 |
| terrorism | GA |  |  | 160.00 |
| minimum premium | GA |  |  | 1,296.00 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 0 |
| Derived, with formula and every input verified | 11 |
| Carrier system record | 41 |
| Date printed where its validity says, and matching | 1 |
| Unverified | 0 |

Two values show W26's evidence.

The outcome and the statistical report:

```json
{
  "outcome": "complete_zero_exposure",
  "statistical_report": {"report_level": "no_exposure", "valuation_date": "2026-09-01", "due_date": "2026-11-01", "exposure_records": []}
}
```

The minimum premium step:

```json
{"step": "minimum_premium", "input": 160.0, "output": 1296.0}
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
