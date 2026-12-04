# W32. Catawba Valley Smokehouse, Inc.

A North Carolina smokehouse with a retail store, consigned goods, finance charges and goods moved to its own store, and a rented warehouse rated by area, so the audit builds gross sales line by line from the ledger and counts the warehouse area.

| Item | Value |
| --- | --- |
| Line and audit | General liability, field audit |
| Policy | GL-NC-4410763, 2025-04-01 to 2026-04-01, states NC |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Catawba Valley Insurance |
| Outcome | Complete, additional premium |
| Final premium | 8,663.05, against a deposit of 7,275.23 |
| Adjustment | 1,387.82 |
| Files received | 8 files holding 8 documents |
| Planted data quality issues | 1 |

## The scenario

Catawba Valley Smokehouse, Inc. smokes and cures meats in Hickory. Its general liability policy with Allegheny Atlantic Insurance Company ran from 1 April 2025 to 1 April 2026 and rates three classes.

| Class | Basis | Estimate | Audited |
| --- | --- | --- | --- |
| 53374 Food Products Mfg.—Dry | Gross sales | $2,200,000 | $2,509,950.00 |
| 15224 Meat Stores | Gross sales | $640,000 | $773,600.00 |
| 99001 Warehouse, rated by area (test class) | Square feet | 18,000 | 25,800 |

The rule for gross sales builds each class's sales from its ledger lines with the Rule 24 table. A line the table includes is added and a line it deducts is subtracted. Goods the smokehouse moves to its own store count at wholesale value. The rule for area counts every space except a floor used only for mechanical equipment, where that use is at least half of it. The insured's worksheet reported the gross receipts of the ledger, $2,738,400 for the smokehouse, and 28,800 square feet, and both differ from the audited figures. The space schedule arrived twice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Catawba Valley Smokehouse, Inc. (ORG-0101) | named insured | 07-3318264 | 312 Industrial Park Drive, Hickory NC 28601 (street) | yes |
| Calvin Rhyne (PER-0098) | officer |  |  | yes |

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
| D001 | [Catawba Valley Smokehouse GL audit.pdf](documents/Catawba%20Valley%20Smokehouse%20GL%20audit.pdf) | Email | PDF, 1 page | The president's note with the records |
| D002 | [GL audit worksheet Catawba Valley.pdf](documents/GL%20audit%20worksheet%20Catawba%20Valley.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's audit worksheet, with the basis it reports for each class. Scanned |
| D003 | [Sales ledger summary manufacturing Apr25-Mar26.pdf](documents/Sales%20ledger%20summary%20manufacturing%20Apr25-Mar26.pdf) | Sales record | PDF, 1 page | The sales ledger summary of the smokehouse, by item |
| D004 | [Sales ledger summary company store Apr25-Mar26.pdf](documents/Sales%20ledger%20summary%20company%20store%20Apr25-Mar26.pdf) | Sales record | PDF, 1 page | The sales ledger summary of the company store, by item |
| D005 | [Warehouse lease space schedule.pdf](documents/Warehouse%20lease%20space%20schedule.pdf) | Other | PDF, 1 page | The space schedule of the rented warehouse. Planted: it arrived twice |
| D006 | [CGL declarations GL-NC-4410763.pdf](documents/CGL%20declarations%20GL-NC-4410763.pdf) | General liability declarations | PDF, 1 page | The general liability declarations |
| D007 | [NC SOS annual report Catawba Valley Smokehouse 2025.pdf](documents/NC%20SOS%20annual%20report%20Catawba%20Valley%20Smokehouse%202025.pdf) | State annual registration | PDF, 1 page | The North Carolina annual report, naming the President |
| D008 | [Warehouse lease space schedule copy.pdf](documents/Warehouse%20lease%20space%20schedule%20copy.pdf) | Other | faxed PDF, 1 page |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 16 | duplicated | The space schedule of the warehouse lease arrived twice, once by fax | D005, D008 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F12 General liability basis error | F12-NC-15224 | confirmed | 133,600.00 | 461.05 |
| F12 General liability basis error | F12-NC-53374 | confirmed | 309,950.00 | 611.22 |
| F1 Exposure differs from estimate | F1-NC-99001 | confirmed | 7,800.00 | 315.55 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| gl class premium | NC | 15224 | 3.451 | 2,669.69 |
| gl class premium | NC | 53374 | 1.972 | 4,949.62 |
| gl class premium | NC | 99001 | 40.455 | 1,043.74 |
| minimum premium | NC |  |  | 8,663.05 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 39 |
| Derived, with formula and every input verified | 31 |
| Carrier system record | 66 |
| Date printed where its validity says, and matching | 42 |
| Unverified | 0 |

Two values show W32's evidence.

The gross sales and the area the rules built:

```json
[
  {"class_code": "53374", "audited": 2509950.0},
  {"class_code": "15224", "audited": 773600.0},
  {"class_code": "99001", "audited": 25800.0}
]
```

One ledger line, with its printed text and place:

```json
{"item": "Goods moved to the insureds own store, at wholesale value", "amount": 412000.0, "wholesale_value": 398500.0}
```

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
