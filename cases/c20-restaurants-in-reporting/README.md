# W20. Hoosier Grill Group LLC

A restaurant group in and around Indianapolis on a monthly payroll reporting plan. Its payroll service filed August's report for one store only, about 30 percent of the payroll. The audit trues up the year against the premium billed each month, and the outcome is additional premium.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-IN-2209184, 2025-01-01 to 2026-01-01, states IN |
| Carrier and agent | Prairie Shield Casualty Company, through Crossroads Insurance Group |
| Outcome | Complete, additional premium |
| Final premium | 4,856.04, against a deposit of 0.00 |
| Adjustment | 657.43 |
| Files received | 12 files holding 18 documents |
| Planted data quality issues | 3 |

## The scenario

Hoosier Grill Group LLC runs full-service grills in Indianapolis and Fishers, in class 9082, a counter-service restaurant in Carmel, in 9083, and a small office in 8810. Its policy with Prairie Shield ran from 1 January 2025 to 1 January 2026 with no deposit. Instead, the payroll service reports each month's payroll, excluding overtime premium and tips, and the carrier bills premium on it.

Servers earn the tipped wage and report tips, which Indiana does not count as payroll.

| Month | What the report shows | The register |
| --- | --- | --- |
| Every month but August | All three stores | Agrees |
| August 2025 | The Indianapolis store only, about 30 percent of payroll | All three stores |

The audit raises F2 for August, raises F1 by class against the estimates, and compares the final premium with the 4,164.25 billed on the monthly reports. The difference, 525.66, is additional premium.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Hoosier Grill Group LLC (ORG-0052) | named insured | 19-3827630 | 1102 East Washington Street, Indianapolis IN 46202 (street); 11650 Olio Road, Fishers IN 46037 (location); 830 East Carmel Drive, Carmel IN 46032 (location) | yes |
| Dale Whitacre (PER-0037) | officer |  |  | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Crossroads Insurance Group (ORG-0060) | agent |  |  | no |
| Lori Kemper (PER-0036) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0052["Hoosier Grill Group LLC"]
  PER0037["Dale Whitacre"]
  PER0037 -->|officer of, Managing Member| ORG0052
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Dale Whitacre | officer of, Managing Member | Hoosier Grill Group LLC | audit records |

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
| D001 | [Hoosier Grill - audit.pdf](documents/Hoosier%20Grill%20-%20audit.pdf) | Email | PDF, 1 page | The bookkeeper's email with the records |
| D002 | [HGG 941s 2025.pdf](documents/HGG%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [HGG 941s 2025.pdf](documents/HGG%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [HGG 941s 2025.pdf](documents/HGG%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [HGG 941s 2025.pdf](documents/HGG%20941s%202025.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [DWD wage reports 2025.pdf](documents/DWD%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D007 | [DWD wage reports 2025.pdf](documents/DWD%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D008 | [DWD wage reports 2025.pdf](documents/DWD%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D009 | [DWD wage reports 2025.pdf](documents/DWD%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page |  |
| D010 | [Hoosier Grill payroll register 2025.xlsx](documents/Hoosier%20Grill%20payroll%20register%202025.xlsx) | Payroll register | XLSX | The 2025 payroll register. Planted: two cells stored as text |
| D011 | [Monthly WC payroll reports filed 2025.pdf](documents/Monthly%20WC%20payroll%20reports%20filed%202025.pdf) | Payroll register | PDF, 1 page | The monthly payroll reports the payroll service filed. Planted: August covers one store |
| D012 | [Information page WC-IN-2209184.pdf](documents/Information%20page%20WC-IN-2209184.pdf) | Policy information page | PDF, 1 page | The policy information page, with the monthly payroll reporting endorsement |
| D013 | [IN business entity report Hoosier Grill 2025.pdf](documents/IN%20business%20entity%20report%20Hoosier%20Grill%202025.pdf) | State annual registration | PDF, 1 page | Indiana's business entity report, naming Dale Whitacre as managing member |
| D014 | [Hoosier Grill stores.xlsx](documents/Hoosier%20Grill%20stores.xlsx) | Job list | XLSX | The three restaurants: address, kind of service and seats |
| D015 | [Staff meal log 2025.pdf](documents/Staff%20meal%20log%202025.pdf) | Other | PDF, 1 page |  |
| D016 | [Automatic gratuity report 2025.pdf](documents/Automatic%20gratuity%20report%202025.pdf) | Other | PDF, 1 page | The automatic gratuity report: the service charge on large parties, paid to each server in 2025. Planted: not in the payroll register |
| D017 | [Menu notice parties of eight or more.pdf](documents/Menu%20notice%20parties%20of%20eight%20or%20more.pdf) | Other | PDF, 1 page | The menu notice: a 20 percent service charge on parties of eight or more, paid to the server |
| D018 | [IMG_5520.jpg](documents/IMG_5520.jpg) | Form 941 | phone photograph |  |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 9 | quality | Two gross pay cells in the register are stored as text | D010 | corrected value |
| DQ1 | 13 | conflicting | The August monthly report shows about 30 percent of the payroll the register shows for August checks. The Carmel and Fishers stores are missing from it | D011 | used independent source, affects premium |
| DQ2 | 16 | duplicated | The third quarter 941 arrived twice, once as a phone photo | D004, D018 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-IN-9082 | confirmed | 25,989.12 | 243.60 |
| F1 Exposure differs from estimate | F1-IN-9083 | confirmed | 1,578.00 | 11.70 |
| F8 Pay component error | F8-OT | confirmed | -6,426.00 | -60.23 |
| F8 Pay component error | F8-UNIFORM_ALLOWANCE | confirmed | -2,400.00 | -22.49 |
| F8 Pay component error | F8-EMPLOYEE_DISCOUNT | confirmed | -1,600.00 | -11.86 |
| F8 Pay component error | F8-STORE_CERTIFICATE | confirmed | 7,800.00 | 73.11 |
| F8 Pay component error | F8-AUTOMATIC_GRATUITIES | confirmed | 9,924.00 | 93.02 |
| F2 Unreconciled payroll or sales | F2-2025-08 | confirmed | 50,121.99 | within class totals |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | IN |  |  | 4,559.26 |
| experience mod | IN |  | 1.03 | 4,696.04 |
| standard premium | IN |  |  | 4,696.04 |
| premium discount | IN |  |  | 4,696.04 |
| expense constant | IN |  |  | 4,856.04 |
| terrorism | IN |  |  | 4,856.04 |
| minimum premium | IN |  |  | 4,856.04 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 1190 |
| Derived, with formula and every input verified | 567 |
| Carrier system record | 105 |
| Date printed where its validity says, and matching | 318 |
| Unverified | 0 |

The August finding and the year's reconciliation.

The finding for the understated August report:

```json
{
  "instance_id": "F2-2025-08",
  "finding_id": "F2",
  "status": "confirmed",
  "exposure_change": 50121.99,
  "checks_before_raising": [
    {
      "check": "monthly report against payroll register by check date",
      "result": "failed",
      "note": "Reported 21,480.00, register 71,601.99"
    },
    {
      "check": "timing between months",
      "result": "passed",
      "note": "Adjacent months agree"
    }
  ]
}
```

Premium billed on the monthly reports against the final premium:

```json
{
  "final_premium": 4689.91,
  "deposit": 0.0,
  "interim_billed": 4164.25,
  "adjustment": 525.66
}
```

## The quality check

tools/quality_check.py checked 12 files and 7040 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 3154 of 3154 confirmed (3133 exactly, 16 by OCR of the page, 5 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
