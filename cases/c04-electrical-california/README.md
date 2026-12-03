# W4. Bright Circuit Electric, Inc.

An electrical contractor in San Jose, California, whose electricians also pull low-voltage cable. The audit applies California's wage-based split between classes 5140 and 5190, and divides payroll into cabling, 5195, only for the workers whose time records support it.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-CA-2290471, 2025-09-01 to 2026-09-01, states CA |
| Carrier and agent | Pacific Crest Indemnity Company, through Santa Clara Valley Insurance Services |
| Outcome | Complete, additional premium |
| Final premium | 51,364.63, against a deposit of 47,423.13 |
| Adjustment | 3,941.50 |
| Files received | 12 files holding 21 documents |
| Planted data quality issues | 5 |

## The scenario

Bright Circuit Electric, Inc. wires commercial and residential buildings, and its electricians pull low-voltage voice and data cable on most jobs. Its policy with Pacific Crest ran from 1 September 2025 to 1 September 2026 and charged five California classes.

California rates electrical wiring as a pair of classes chosen by each worker's regular hourly wage:

| Class | Applies to | Workers |
| --- | --- | --- |
| 5140 | Wiring, regular wage of 36.00 an hour or more | Five journeymen, 49.50 to 58.00 |
| 5190 | Wiring, regular wage below 36.00 | Three apprentices, 27.50 to 31.00 |
| 5195 | Low-voltage cabling within buildings | The cabling technician, and a share of the electricians where records support it |
| 8810 and 8742 | Clerical, and outside sales and estimating | The office, the estimator and the president |

The insured's own payroll report puts every electrician in 5190 and places 30 percent of everyone's pay in cabling, as its agent suggested. The audit corrects both. A worker's payroll may be divided between wiring and cabling only where time records by task support it. The task time report covers four workers, whose shares follow their recorded hours. The others go wholly to the wiring class their wage decides.

The new records support the wage split and the cabling work. The contractor licence shows both classes of work, C-10 Electrical and C-7 Low Voltage Systems, and the workers compensation policy on file with the licensing board. The apprentice agreements, attached to the office manager's email, show each apprentice's starting wage under the state program. The pay rate list attached to the same email is out of date for one apprentice, which the audit must notice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Bright Circuit Electric, Inc. (ORG-0062) | named insured | 97-8316731 | 1880 Lundy Avenue, Suite 120, San Jose CA 95131 (street) | yes |
| Ramon Velasco (PER-0041) | officer |  |  | yes |
| Lucia Velasco (PER-0066) | officer |  |  | yes |
| Pacific Crest Indemnity Company (ORG-0057) | carrier |  | PO Box 60418, Sacramento CA 95860 (mailing) | no |
| Santa Clara Valley Insurance Services (ORG-0072) | agent |  |  | no |
| Valley Payroll Co (ORG-0073) | service provider |  |  | no |
| South Bay Electrical Apprenticeship Committee (ORG-0087) | program sponsor |  |  | no |
| Gloria Esparza (PER-0042) | employee |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0062["Bright Circuit Electric, Inc."]
  PER0041["Ramon Velasco"]
  PER0066["Lucia Velasco"]
  PER0041 -->|officer of, President| ORG0062
  PER0066 -->|officer of, Secretary| ORG0062
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Ramon Velasco | officer of, President | Bright Circuit Electric, Inc. | audit records |
| Lucia Velasco | officer of, Secretary | Bright Circuit Electric, Inc. | audit records |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-09-01, 2026-09-01
  section Claims
  CA-26-11408 apprentice electrician :milestone, 2026-02-10, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Bright Circuit - WC audit records.pdf](documents/Bright%20Circuit%20-%20WC%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records. It says the agent suggested reporting 30 percent of pay as cabling |
| D002 | [scan_20261014_0931.pdf](documents/scan_20261014_0931.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025, scanned |
| D003 | [scan_20261014_0931.pdf](documents/scan_20261014_0931.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025, scanned |
| D004 | [scan_20261014_0931.pdf](documents/scan_20261014_0931.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2026, scanned. The second quarter 2026 941 was not sent, as planted |
| D006 | [EDD DE 9C filings.pdf](documents/EDD%20DE%209C%20filings.pdf) | State wage report | PDF, 1 page | California DE 9C wage report, third quarter 2025 |
| D007 | [EDD DE 9C filings.pdf](documents/EDD%20DE%209C%20filings.pdf) | State wage report | PDF, 1 page | DE 9C, fourth quarter 2025 |
| D008 | [EDD DE 9C filings.pdf](documents/EDD%20DE%209C%20filings.pdf) | State wage report | PDF, 1 page | DE 9C, first quarter 2026 |
| D009 | [EDD DE 9C filings.pdf](documents/EDD%20DE%209C%20filings.pdf) | State wage report | PDF, 1 page | DE 9C, second quarter 2026 |
| D010 | [Bright Circuit payroll register Jul25-Jun26.xlsx](documents/Bright%20Circuit%20payroll%20register%20Jul25-Jun26.xlsx) | Payroll register | XLSX | The payroll register for July 2025 to June 2026. Planted: two apprentices' overtime printed inside regular pay |
| D011 | [Payroll journal Jul-Sep 2026.pdf](documents/Payroll%20journal%20Jul-Sep%202026.pdf) | Payroll register | PDF, 3 pages | The check-date journal for July to September 2026 |
| D012 | [Job time by task - crew.pdf](documents/Job%20time%20by%20task%20-%20crew.pdf) | Time record | scanned PDF, 2 pages | Job time by task for four of the crew, with hours by class each quarter. Scanned |
| D013 | [Corporate minutes 2025.pdf](documents/Corporate%20minutes%202025.pdf) | Officer record | PDF, 1 page | Corporate minutes for 2025, with the president's salary |
| D014 | [Payroll report form Bright Circuit.pdf](documents/Payroll%20report%20form%20Bright%20Circuit.pdf) | Insured payroll report | scanned PDF, 2 pages | The insured's payroll report. Planted: every electrician in 5190, and 30 percent of everyone in 5195 |
| D015 | [Information page WC-CA-2290471.pdf](documents/Information%20page%20WC-CA-2290471.pdf) | Policy information page | PDF, 1 page | The policy information page with the five California classes and their published wording |
| D016 | [CA statement of information 2025.pdf](documents/CA%20statement%20of%20information%202025.pdf) | State annual registration | PDF, 1 page | California Statement of Information. Ramon Velasco is chief executive, secretary and chief financial officer |
| D017 | [CSLB license detail 1024587.pdf](documents/CSLB%20license%20detail%201024587.pdf) | A state contractor's licence record | PDF, 1 page | Contractor licence detail: classes C-10 Electrical and C-7 Low Voltage Systems, and the workers compensation policy on file |
| D018 | [Apprentice agreements and pay rates.eml](documents/Apprentice%20agreements%20and%20pay%20rates.eml) | Email | EML | The office manager's email sending the apprentice agreements and the pay rate list |
| D019 | [Apprentice agreements and pay rates.eml](documents/Apprentice%20agreements%20and%20pay%20rates.eml) | Payroll register | attachment Field pay rates.xlsx inside the email | The field pay rate list, a spreadsheet attached to the email. Planted: Marisol Ochoa at 27.50, her rate before her last step increase |
| D020 | [Apprentice agreements and pay rates.eml](documents/Apprentice%20agreements%20and%20pay%20rates.eml) | State apprentice agreement | attachment DAS 1 Tyler Vang.pdf inside the email | Tyler Vang's apprentice agreement, attached to the email |
| D021 | [Apprentice agreements and pay rates.eml](documents/Apprentice%20agreements%20and%20pay%20rates.eml) | State apprentice agreement | attachment DAS 1 Jordan Pruitt.pdf inside the email | Jordan Pruitt's apprentice agreement, attached to the email |
| D022 | [Apprentice agreements and pay rates.eml](documents/Apprentice%20agreements%20and%20pay%20rates.eml) | State apprentice agreement | attachment DAS 1 Marisol Ochoa.pdf inside the email | Marisol Ochoa's apprentice agreement, attached to the email |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 1 | missing | The 941 for the second quarter of 2026 was not sent. The register and the DE 9C cover the quarter | D005 | used independent source |
| DQ2 | 7 | missing | The register shows overtime for apprentices Jordan Pruitt and Marisol Ochoa inside regular pay. The payroll report excludes their overtime premium, which needs overtime shown by employee | D010 | requested record, affects premium |
| DQ3 | 4 | conflicting | The payroll report puts all electricians in 5190. In California 5190 is the low wage class. Journeymen paid 36.00 an hour or more take 5140 | D014 | corrected value, affects premium |
| DQ4 | 13 | conflicting | The payroll report places 30 percent of every electrician in 5195. Time records by task support a split for four of the eight | D014 | used independent source, affects premium |
| DQ5 | 13 | conflicting | The pay rate list shows apprentice Marisol Ochoa at 27.50, her rate before her last step increase. The register pays her 31.00 throughout the policy year. Both rates are below 36.00, so her class is unchanged | D019 | used independent source |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-CA-5140 | confirmed | 88,170.85 | 4,612.39 |
| F1 Exposure differs from estimate | F1-CA-5190 | confirmed | 43,897.80 | 4,661.24 |
| F1 Exposure differs from estimate | F1-CA-5195 | confirmed | -108,350.15 | -4,834.15 |
| F1 Exposure differs from estimate | F1-CA-8742 | confirmed | -12,200.04 | -112.92 |
| F1 Exposure differs from estimate | F1-CA-8810 | confirmed | 2,079.88 | 9.52 |
| F8 Pay component error | F8-OT | confirmed | -18,996.75 | -928.29 |
| F8 Pay component error | F8-DOUBLE_TIME | confirmed | -3,936.00 | -181.49 |
| F7 Officer or owner error | F7-3001 | confirmed | -19,199.88 | -161.54 |
| F3 Wrong classification | F3-1101 | confirmed | 5,811.10 | 40.65 |
| F4 Unsupported split or exception class | F4-1102 | confirmed | 35,047.20 | 245.18 |
| F3 Wrong classification | F3-1103 | confirmed | 6,393.40 | -44.72 |
| F4 Unsupported split or exception class | F4-1105 | confirmed | 35,460.00 | 248.07 |
| F3 Wrong classification | F3-1201 | confirmed | 6,021.10 | 336.98 |
| F4 Unsupported split or exception class | F4-1202 | confirmed | 18,432.00 | 1,031.55 |
| F4 Unsupported split or exception class | F4-1203 | confirmed | 20,786.70 | 1,163.33 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | CA |  |  | 53,370.81 |
| experience mod | CA |  | 1.04 | 55,505.64 |
| standard premium | CA |  |  | 55,505.64 |
| premium discount | CA |  |  | 51,364.63 |
| expense constant | CA |  |  | 51,364.63 |
| terrorism | CA |  |  | 51,364.63 |
| minimum premium | CA |  |  | 51,364.63 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 194 |
| Derived, with formula and every input verified | 520 |
| Carrier system record | 103 |
| Date printed where its validity says, and matching | 69 |
| Unverified | 0 |

Two values from the expected payload show how judgements and splits are traced.

Whether a journeyman's payroll may be divided between wiring and cabling. This is a judgement on the record, so it is derived, and it cites every printed hour by class it rests on:

```json
{
  "status": "stated",
  "raw": null,
  "value": true,
  "confidence": null,
  "source": {
    "source_class": "derived",
    "formula": "The task time report gives the worker's hours by class code for each quarter",
    "parts": [
      {
        "document_id": "D012",
        "raw": "127.50",
        "page": 1,
        "box": [
          307.7,
          93.0,
          332.9,
          103.1
        ]
      },
      {
        "document_id": "D012",
        "raw": "0.00",
        "page": 1,
        "box": [
          406.9,
          93.3,
          422.9,
          103.4
        ]
      },
      {
        "document_id": "D012",
        "raw": "42.50",
        "page": 1,
        "box": [
          492.3,
          93.6,
          512.9,
          103.6
        ]
      },
      {
        "note": "and the rest of the worker's rows"
      }
    ]
  }
}
```

An apprentice's regular pay in the low-wage class. The insured reports 70 percent of it in 5190, so the entry is derived from the register cells it adds:

```json
{
  "status": "stated",
  "raw": null,
  "value": 7795.2,
  "confidence": null,
  "source": {
    "source_class": "derived",
    "formula": "0.7 of the amount, by the share of payroll the insured reports in class 5190",
    "parts": [
      {
        "document_id": "D010",
        "raw": "2,320.00",
        "sheet": "Payroll Register",
        "cell": "G11"
      },
      {
        "document_id": "D010",
        "raw": "2,320.00",
        "sheet": "Payroll Register",
        "cell": "G25"
      },
      {
        "note": "and the other check dates in the entry"
      }
    ]
  }
}
```

## The quality check

tools/quality_check.py checked 12 files and 3652 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 2677 of 2677 confirmed (2539 exactly, 135 by OCR of the page, 3 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
