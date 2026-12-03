# W22. Lone Star Clean Team LLC

A night office cleaning company in Houston that pays eight cleaners a weekly route fee on Form 1099. The company assigns their routes and shifts, supplies their equipment and requires no insurance, so all eight are charged as employees.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-TX-5590318, 2025-07-01 to 2026-07-01, states TX |
| Carrier and agent | Prairie Shield Casualty Company, through Bayou Business Insurance |
| Outcome | Complete, additional premium |
| Final premium | 7,826.58, against a deposit of 2,534.52 |
| Adjustment | 5,292.06 |
| Files received | 13 files holding 27 documents |
| Planted data quality issues | 3 |

## The scenario

Lone Star Clean Team LLC cleans offices and stores at night, rated in Texas class 9014, with two office staff in 8810. Its policy with Prairie Shield ran from 1 July 2025 to 1 July 2026.

Three crew supervisors and two office staff are on the payroll. Eight cleaners are paid a weekly route fee and receive Form 1099-NEC. Whether a cleaner is an employee for premium depends on how she works:

| Test | What the records show |
| --- | --- |
| Who directs the work | The route schedule assigns each cleaner's buildings and shift, under a company supervisor |
| Whose equipment | The company supplies vacuums, chemicals and uniforms, as the agreement says |
| Own business | None. Each W-9 gives the tax classification of an individual |
| Own insurance | None, and the agreement does not ask for any |

The audit charges each cleaner's payments in 9014 under F6, eight findings in all. The insured's own payroll report lists the cleaners as subcontractors without coverage and leaves them out of payroll. The outcome is additional premium.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Lone Star Clean Team LLC (ORG-0038) | named insured | 97-8095345 | 9550 Westheimer Road, Suite 210, Houston TX 77063 (street) | yes |
| Yolanda Villegas (PER-0022) | officer |  |  | yes |
| Ana Lucia Paredes (PER-0023) | payee 1099 | SSN ending 3310 | 1200 Gessner Rd, Houston TX 77030 (street) | yes |
| Blanca Ortiz (PER-0024) | payee 1099 | SSN ending 3351 | 1237 Bellaire Blvd, Houston TX 77031 (street) | yes |
| Carmen Solis (PER-0025) | payee 1099 | SSN ending 3392 | 1274 Fondren Rd, Houston TX 77032 (street) | yes |
| Delia Castaneda (PER-0026) | payee 1099 | SSN ending 3433 | 1311 Hillcroft Ave, Houston TX 77033 (street) | yes |
| Esperanza Rios (PER-0027) | payee 1099 | SSN ending 3474 | 1348 Beechnut St, Houston TX 77034 (street) | yes |
| Fabiola Marin (PER-0028) | payee 1099 | SSN ending 3515 | 1385 Wilcrest Dr, Houston TX 77035 (street) | yes |
| Gloria Benavides (PER-0029) | payee 1099 | SSN ending 3556 | 1422 Kirkwood Rd, Houston TX 77036 (street) | yes |
| Hilda Zamora (PER-0030) | payee 1099 | SSN ending 3597 | 1459 Bissonnet St, Houston TX 77037 (street) | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Bayou Business Insurance (ORG-0048) | agent |  |  | no |
| Patricia Lowell (PER-0020) | employee |  |  | no |
| Reggie Tolliver (PER-0021) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0038["Lone Star Clean Team LLC"]
  PER0022["Yolanda Villegas"]
  PER0023["Ana Lucia Paredes"]
  PER0024["Blanca Ortiz"]
  PER0025["Carmen Solis"]
  PER0026["Delia Castaneda"]
  PER0027["Esperanza Rios"]
  PER0028["Fabiola Marin"]
  PER0029["Gloria Benavides"]
  PER0030["Hilda Zamora"]
  PER0022 -->|officer of, Managing Member| ORG0038
  PER0023 -->|paid on 1099 by| ORG0038
  PER0024 -->|paid on 1099 by| ORG0038
  PER0025 -->|paid on 1099 by| ORG0038
  PER0026 -->|paid on 1099 by| ORG0038
  PER0027 -->|paid on 1099 by| ORG0038
  PER0028 -->|paid on 1099 by| ORG0038
  PER0029 -->|paid on 1099 by| ORG0038
  PER0030 -->|paid on 1099 by| ORG0038
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Yolanda Villegas | officer of, Managing Member | Lone Star Clean Team LLC | audit records |
| Ana Lucia Paredes | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Blanca Ortiz | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Carmen Solis | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Delia Castaneda | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Esperanza Rios | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Fabiola Marin | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Gloria Benavides | paid on 1099 by | Lone Star Clean Team LLC | audit records |
| Hilda Zamora | paid on 1099 by | Lone Star Clean Team LLC | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-07-01, 2026-07-01
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Lone Star Clean Team - audit.pdf](documents/Lone%20Star%20Clean%20Team%20-%20audit.pdf) | Email | PDF, 1 page | The office manager's email with the records |
| D002 | [LSCT 941s.pdf](documents/LSCT%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D003 | [LSCT 941s.pdf](documents/LSCT%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D004 | [LSCT 941s.pdf](documents/LSCT%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D005 | [LSCT 941s.pdf](documents/LSCT%20941s.pdf) | Form 941 | scanned PDF, 3 pages |  |
| D006 | [TWC C-3 reports.pdf](documents/TWC%20C-3%20reports.pdf) | State wage report | PDF, 1 page |  |
| D007 | [TWC C-3 reports.pdf](documents/TWC%20C-3%20reports.pdf) | State wage report | PDF, 1 page |  |
| D008 | [TWC C-3 reports.pdf](documents/TWC%20C-3%20reports.pdf) | State wage report | PDF, 1 page |  |
| D009 | [TWC C-3 reports.pdf](documents/TWC%20C-3%20reports.pdf) | State wage report | PDF, 1 page |  |
| D010 | [LSCT payroll register Jul25-Jun26.xlsx](documents/LSCT%20payroll%20register%20Jul25-Jun26.xlsx) | Payroll register | XLSX | The payroll register, July 2025 to June 2026. Planted: two cells stored as text |
| D011 | [Vendor detail Jul25-Jun26.csv](documents/Vendor%20detail%20Jul25-Jun26.csv) | General ledger | CSV | The vendor detail, with the weekly route fees |
| D012 | [2025 1099-NEC cleaners.pdf](documents/2025%201099-NEC%20cleaners.pdf) | Form 1099-NEC | scanned PDF, 3 pages | The 1099-NEC forms issued to the eight cleaners, three to a page. Scanned |
| D013 | [Independent cleaner agreement.pdf](documents/Independent%20cleaner%20agreement.pdf) | Contract driver agreement | PDF, 1 page | The independent cleaner agreement |
| D014 | [Route schedule.pdf](documents/Route%20schedule.pdf) | Job list | PDF, 1 page | The nightly route schedule: buildings, cleaners and supervisors |
| D015 | [Payroll report form LSCT.pdf](documents/Payroll%20report%20form%20LSCT.pdf) | Insured payroll report | PDF, 1 page | The insured's payroll report. Planted: the cleaners left out of payroll |
| D016 | [Information page WC-TX-5590318.pdf](documents/Information%20page%20WC-TX-5590318.pdf) | Policy information page | PDF, 1 page | The policy information page |
| D017 | [TX franchise tax PIR Lone Star Clean Team 2025.pdf](documents/TX%20franchise%20tax%20PIR%20Lone%20Star%20Clean%20Team%202025.pdf) | State annual registration | PDF, 1 page | The Texas franchise tax public information report, naming Yolanda Villegas as managing member |
| D018 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Email | EML | The office manager's email sending the cleaners' W-9s |
| D019 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 1.pdf inside the email | Cleaner 1's W-9, attached to the email |
| D020 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 2.pdf inside the email | Cleaner 2's W-9, attached to the email |
| D021 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 3.pdf inside the email | Cleaner 3's W-9, attached to the email |
| D022 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 4.pdf inside the email | Cleaner 4's W-9, attached to the email |
| D023 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 5.pdf inside the email | Cleaner 5's W-9, attached to the email |
| D024 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 6.pdf inside the email | Cleaner 6's W-9, attached to the email |
| D025 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 7.pdf inside the email | Cleaner 7's W-9, attached to the email |
| D026 | [W-9s for our cleaners.eml](documents/W-9s%20for%20our%20cleaners.eml) | Form W-9 | attachment W9 cleaner 8.pdf inside the email | Cleaner 8's W-9, attached to the email |
| D027 | [cleaner agreement signed copy.pdf](documents/cleaner%20agreement%20signed%20copy.pdf) | Contract driver agreement | scanned PDF, 2 pages | The cleaner agreement again, as a signed scan. Planted duplicate |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ3 | 9 | quality | Two gross pay cells in the register are stored as text | D010 | corrected value |
| DQ1 | 13 | conflicting | The payroll report leaves the cleaners out of payroll and lists them as subcontractors without coverage | D015 | used independent source, affects premium |
| DQ2 | 16 | duplicated | The cleaner agreement arrived twice, once as a signed scan | D013, D027 | counted once |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-TX-9014 | confirmed | 274,769.22 | 5,250.84 |
| F6 Independent contractor | F6-P01 | confirmed | 35,223.37 | 678.42 |
| F6 Independent contractor | F6-P02 | confirmed | 34,987.71 | 673.87 |
| F6 Independent contractor | F6-P03 | confirmed | 35,375.22 | 681.34 |
| F6 Independent contractor | F6-P04 | confirmed | 34,639.58 | 667.17 |
| F6 Independent contractor | F6-P05 | confirmed | 35,689.72 | 687.39 |
| F6 Independent contractor | F6-P06 | confirmed | 34,571.85 | 665.87 |
| F6 Independent contractor | F6-P07 | confirmed | 35,419.17 | 682.19 |
| F6 Independent contractor | F6-P08 | confirmed | 34,774.60 | 669.77 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | TX |  |  | 7,232.10 |
| experience mod | TX |  | 1.05 | 7,593.71 |
| standard premium | TX |  |  | 7,593.71 |
| premium discount | TX |  |  | 7,593.71 |
| expense constant | TX |  |  | 7,753.71 |
| terrorism | TX |  |  | 7,826.58 |
| minimum premium | TX |  |  | 7,826.58 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 1412 |
| Derived, with formula and every input verified | 117 |
| Carrier system record | 67 |
| Date printed where its validity says, and matching | 1353 |
| Unverified | 0 |

One cleaner's evidence, as the payload holds it: her name, amount and number from the 1099, and her lack of a business from her W-9:

```json
{
  "payee_id": "P01",
  "name": {
    "status": "stated",
    "raw": "ANA LUCIA PAREDES",
    "value": "ANA LUCIA PAREDES",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        50.2,
        149.6,
        148.9,
        163.7
      ]
    }
  },
  "ssn_last4": {
    "status": "stated",
    "raw": "3310",
    "value": "3310",
    "confidence": 0.97,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        215.9,
        124.0,
        279.1,
        137.2
      ]
    }
  },
  "amount": {
    "status": "stated",
    "raw": "$34,402.66",
    "value": 34402.66,
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        386.4,
        142.1,
        459.0,
        158.0
      ]
    }
  },
  "own_business_registration": {
    "status": "stated",
    "raw": null,
    "value": false,
    "confidence": 0.99,
    "source": {
      "source_class": "derived",
      "formula": "The W-9 gives the federal tax classification of an individual, not a business",
      "parts": [
        {
          "document_id": "D019",
          "raw": "Individual or sole proprietor",
          "page": 1,
          "box": [
            48,
            149,
            186.8,
            161
          ],
          "attachment": "W9 cleaner 1.pdf"
        }
      ]
    }
  }
}
```

## The quality check

tools/quality_check.py checked 13 files and 4077 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1703 of 1703 confirmed (1645 exactly, 54 by OCR of the page, 4 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
