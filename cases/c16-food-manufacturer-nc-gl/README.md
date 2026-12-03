# W16. Blue Ridge Pantry Foods, Inc.

A maker of dry baking mixes in Hickory, North Carolina, audited for general liability on gross sales. Its worksheet reports total receipts, which include sales tax and sales to its own retail affiliate on the same policy. Both are excluded, so premium is returned.

| Item | Value |
| --- | --- |
| Line and audit | General liability, field audit |
| Policy | GL-NC-3391842, 2025-04-01 to 2026-04-01, states NC |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Catawba Valley Insurance |
| Outcome | Complete, return premium |
| Final premium | 9,325.86, against a deposit of 10,928.82 |
| Adjustment | -1,602.96 |
| Files received | 12 files holding 12 documents |
| Planted data quality issues | 3 |

## The scenario

Blue Ridge Pantry Foods, Inc. makes dry baking mixes and pantry goods. It sells them wholesale to grocers, at its factory store, and to its affiliate, Blue Ridge Pantry Retail LLC, which runs the Blue Ridge Pantry Market. Both companies are named insureds on one general liability policy with Allegheny Atlantic, from 1 April 2025 to 1 April 2026, rated in class 53374 on gross sales.

Gross sales exclude the sales tax a business collects and its returns. Under the carrier's rule, sales between named insureds on the same policy are excluded too, since the same goods would otherwise be rated twice.

| Amount | In the worksheet | In gross sales |
| --- | --- | --- |
| Sales to grocers and at the factory store | Yes | Yes |
| Sales tax collected at the factory store | Yes | No |
| Intercompany sales to the Market | Yes | No |

The audit raises F12 downward for the two excluded amounts, and the outcome is a return premium. The income statement covers calendar 2025, not the policy year, so the sales journal and the quarterly E-500 sales tax returns are the sources.

For the party matching service, Frances Lowe is the parent's chief financial officer and the retail company's manager, as the North Carolina annual reports show. The ownership of the retail company appears only in the public registry, for the service to find.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Blue Ridge Pantry Foods, Inc. (ORG-0019) | named insured | 28-2046764 | 2150 Highland Avenue NE, Hickory NC 28601 (street) | yes |
| Blue Ridge Pantry Retail LLC (ORG-0020) | named insured | 70-4984408 | 615 Main Avenue SE, Hickory NC 28602 (street) | yes |
| Frances Lowe (PER-0007) | officer |  |  | yes |
| Allegheny Atlantic Insurance Company (ORG-0023) | carrier |  | PO Box 2810, Harrisburg PA 17105 (mailing) | no |
| Catawba Valley Insurance (ORG-0026) | agent |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0019["Blue Ridge Pantry Foods, Inc."]
  ORG0020["Blue Ridge Pantry Retail LLC"]
  PER0007["Frances Lowe"]
  PER0007 -->|officer of, Chief Financial Officer| ORG0019
  PER0007 -->|officer of, Manager| ORG0020
  ORG0019 -->|owner of| ORG0020
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Frances Lowe | officer of, Chief Financial Officer | Blue Ridge Pantry Foods, Inc. | audit records |
| Frances Lowe | officer of, Manager | Blue Ridge Pantry Retail LLC | audit records |
| Blue Ridge Pantry Foods, Inc. | owner of | Blue Ridge Pantry Retail LLC | public registry |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| holding company | Blue Ridge Pantry Foods, Inc., Blue Ridge Pantry Retail LLC, Frances Lowe | note | The retail company is owned by the food manufacturer. Both are named insureds |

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
| D001 | [Blue Ridge Pantry GL audit.pdf](documents/Blue%20Ridge%20Pantry%20GL%20audit.pdf) | Email | PDF, 1 page | The chief financial officer's email with the records, explaining the intercompany sales |
| D002 | [GL audit worksheet BRP.pdf](documents/GL%20audit%20worksheet%20BRP.pdf) | Insured payroll report | scanned PDF, 1 page | The carrier's general liability worksheet. Planted: it reports total receipts. Scanned |
| D003 | [Sales journal summary Apr25-Mar26.pdf](documents/Sales%20journal%20summary%20Apr25-Mar26.pdf) | Sales record | PDF, 1 page | The sales journal summary for the policy year |
| D004 | [E-500 2025 Q2.pdf](documents/E-500%202025%20Q2.pdf) | Sales record | PDF, 1 page | North Carolina E-500 sales tax return, second quarter 2025 |
| D005 | [E-500 2025 Q3.pdf](documents/E-500%202025%20Q3.pdf) | Sales record | PDF, 1 page | E-500, third quarter 2025 |
| D006 | [E-500 2025 Q4.pdf](documents/E-500%202025%20Q4.pdf) | Sales record | PDF, 1 page | E-500, fourth quarter 2025 |
| D007 | [E-500 2026 Q1.pdf](documents/E-500%202026%20Q1.pdf) | Sales record | PDF, 1 page | E-500, first quarter 2026 |
| D008 | [2025 income statement.pdf](documents/2025%20income%20statement.pdf) | Financial statement | PDF, 1 page | The 2025 income statement. Planted: it covers the calendar year |
| D009 | [CGL declarations GL-NC-3391842.pdf](documents/CGL%20declarations%20GL-NC-3391842.pdf) | General liability declarations | PDF, 1 page | The general liability declarations, naming both companies |
| D010 | [NC SOS annual report Blue Ridge Pantry Foods 2025.pdf](documents/NC%20SOS%20annual%20report%20Blue%20Ridge%20Pantry%20Foods%202025.pdf) | State annual registration | PDF, 1 page | The North Carolina annual report for the parent, naming Frances Lowe |
| D011 | [NC SOS annual report Blue Ridge Pantry Retail 2025.pdf](documents/NC%20SOS%20annual%20report%20Blue%20Ridge%20Pantry%20Retail%202025.pdf) | State annual registration | PDF, 1 page | The North Carolina annual report for the retail company, naming Frances Lowe as manager |
| D012 | [E500 Q3 2025 (2).pdf](documents/E500%20Q3%202025%20%282%29.pdf) | Sales record | scanned PDF, 1 page | The third quarter E-500 again. Planted duplicate |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 13 | conflicting | The worksheet reports total receipts, which include factory store sales tax and intercompany sales to Blue Ridge Pantry Retail LLC | D002 | used independent source, affects premium |
| DQ2 | 2 | quality | The income statement covers calendar 2025. The policy runs April 2025 to March 2026 | D008 | used independent source |
| DQ3 | 16 | duplicated | The third quarter E-500 arrived twice | D005, D012 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F12 General liability basis error | F12-NC-53374 | confirmed | -812,862.46 | -1,602.96 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| gl class premium | NC | 53374 | 1.972 | 9,325.86 |
| minimum premium | NC |  |  | 9,325.86 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 41 |
| Derived, with formula and every input verified | 141 |
| Carrier system record | 51 |
| Date printed where its validity says, and matching | 5 |
| Unverified | 0 |

The basis finding and its reconciliation.

The finding that removes sales tax and intercompany sales from the basis:

```json
{
  "instance_id": "F12-NC-53374",
  "finding_id": "F12",
  "status": "confirmed",
  "direction": "down",
  "class_code": "53374",
  "exposure_change": -812862.46,
  "premium_change": -1602.96
}
```

The reconciliation from the estimated premium to the final premium:

```json
{
  "estimated_premium": 10928.82,
  "steps": [
    {
      "order": 1,
      "kind": "finding",
      "ref": "F1",
      "description": "Payroll differences from the estimate not explained by other findings",
      "amount": -1602.96,
      "running_total": 9325.86
    }
  ],
  "final_premium": 9325.86,
  "residual": 0.0
}
```

## The quality check

tools/quality_check.py checked 12 files and 297 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 207 of 207 confirmed (199 exactly, 8 by OCR of the page, 0 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
