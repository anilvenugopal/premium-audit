# W10. Prairie Ridge Precision LLC

A precision machining shop in Rockford, Illinois, that took six temporary machinists from a staffing firm for a large order. The firm's certificate of workers compensation ran out at the end of June, three months before the temporaries left, so the labor cost of the later invoices is held for an auditor.

| Item | Value |
| --- | --- |
| Line and audit | Workers compensation, field audit |
| Policy | WC-IL-7731406, 2025-01-01 to 2026-01-01, states IL |
| Carrier and agent | Prairie Shield Casualty Company, through Northern Illinois Insurance Agency |
| Outcome | Complete, auditor review needed |
| Final premium | 37,349.73, against a deposit of 29,949.64 |
| Adjustment | 7,400.09 |
| Files received | 14 files holding 21 documents |
| Planted data quality issues | 4 |

## The scenario

Prairie Ridge Precision LLC machines parts on CNC equipment, rated in Illinois class 3632, with its office in 8810 and its sales manager in 8742. Its policy with Prairie Shield ran from 1 January 2025 to 1 January 2026.

From February to September 2025, Lakefront Staffing Solutions supplied six machinists for a large order. They worked on Prairie Ridge's floor under its shop foreman. The staffing agreement sets their pay at 19.00 and Lakefront's bill rate at 27.55 an hour, so the labor in each invoice is 0.6897 of its amount. A staffing firm's workers are charged to the client unless the firm covers them.

| Months | Lakefront's coverage | Treatment |
| --- | --- | --- |
| February to June | Its certificate is in force to 30 June 2025 | Not charged |
| July to September | No certificate. Lakefront's account manager writes that its policy renewed on 1 July with a new carrier and that the certificate will follow, but it never arrives | Held under F9 for an auditor to decide |

The certificate shows no alternate employer endorsement naming Prairie Ridge, so even a covered period gives Prairie Ridge no protection beyond Lakefront's own policy.

The July time summary, attached to the account manager's email, shows each temporary's weekly hours approved by the shop foreman. It totals 7.89 hours fewer than the July invoice, and the audit keeps to the invoice.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Prairie Ridge Precision LLC (ORG-0064) | named insured | 69-1143552 | 4120 Kishwaukee Street, Rockford IL 61109 (street) | yes |
| Lakefront Staffing Solutions, Inc. (ORG-0071) | staffing firm |  | 1 North Wacker Drive, Suite 900, Chicago IL 60606 (street) | yes |
| Victor Sandoval (PER-0045) | officer |  |  | yes |
| Meredith Kane (PER-0075) | staffing firm officer |  |  | yes |
| Prairie Shield Casualty Company (ORG-0025) | carrier |  | PO Box 1150, Peoria IL 61601 (mailing) | no |
| Northern Illinois Insurance Agency (ORG-0075) | agent |  |  | no |
| Lakeshore Risk Partners (ORG-0076) | agent |  | 200 West Madison Street, Chicago IL 60606 (street) | no |
| Midwest Workers Indemnity Company (ORG-0077) | insurer |  |  | no |
| Donna Pruitt (PER-0046) | employee |  |  | no |
| Andre Fontaine (PER-0068) | staffing firm staff |  |  | no |
| Dwight Mercado (PER-0069) | leased worker |  |  | no |
| Scott Bramwell (PER-0070) | leased worker |  |  | no |
| Luis Cardenas (PER-0071) | leased worker |  |  | no |
| Malik Duncan (PER-0072) | leased worker |  |  | no |
| Pavel Hruby (PER-0073) | leased worker |  |  | no |
| Terrence Quill (PER-0074) | leased worker |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0064["Prairie Ridge Precision LLC"]
  ORG0071["Lakefront Staffing Solutions, Inc."]
  PER0045["Victor Sandoval"]
  PER0075["Meredith Kane"]
  PER0045 -->|officer of, President| ORG0064
  ORG0071 -->|staffing firm for| ORG0064
  PER0075 -->|officer of, Branch Manager| ORG0071
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Victor Sandoval | officer of, President | Prairie Ridge Precision LLC | audit records |
| Lakefront Staffing Solutions, Inc. | staffing firm for | Prairie Ridge Precision LLC | audit records |
| Meredith Kane | officer of, Branch Manager | Lakefront Staffing Solutions, Inc. | audit records |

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
| D001 | [Prairie Ridge audit records.pdf](documents/Prairie%20Ridge%20audit%20records.pdf) | Email | PDF, 1 page | The office manager's note with the records |
| D002 | [scan_2026_0316.pdf](documents/scan_2026_0316.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, first quarter 2025, scanned |
| D003 | [scan_2026_0316.pdf](documents/scan_2026_0316.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, second quarter 2025 |
| D004 | [scan_2026_0316.pdf](documents/scan_2026_0316.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, third quarter 2025 |
| D005 | [scan_2026_0316.pdf](documents/scan_2026_0316.pdf) | Form 941 | scanned PDF, 3 pages | Form 941, fourth quarter 2025 |
| D006 | [IDES wage reports 2025.pdf](documents/IDES%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Illinois wage report, first quarter 2025 |
| D007 | [IDES wage reports 2025.pdf](documents/IDES%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Illinois wage report, second quarter 2025 |
| D008 | [IDES wage reports 2025.pdf](documents/IDES%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Illinois wage report, third quarter 2025 |
| D009 | [IDES wage reports 2025.pdf](documents/IDES%20wage%20reports%202025.pdf) | State wage report | PDF, 1 page | Illinois wage report, fourth quarter 2025 |
| D010 | [Prairie Ridge payroll register 2025.xlsx](documents/Prairie%20Ridge%20payroll%20register%202025.xlsx) | Payroll register | XLSX | The 2025 payroll register |
| D011 | [Lakefront Staffing services agreement.pdf](documents/Lakefront%20Staffing%20services%20agreement.pdf) | Staffing invoice or agreement | PDF, 1 page | The staffing agreement, setting the pay and bill rates, signed by Victor Sandoval and Lakefront's branch manager |
| D012 | [Lakefront statement of account 2025.pdf](documents/Lakefront%20statement%20of%20account%202025.pdf) | Staffing invoice or agreement | PDF, 1 page | Lakefront's statement of account: the eight monthly invoices from February to September |
| D013 | [Lakefront COI.pdf](documents/Lakefront%20COI.pdf) | Certificate of insurance | PDF, 1 page | Lakefront's certificate. Planted: workers compensation expires on 30 June 2025 |
| D014 | [Payroll report form.pdf](documents/Payroll%20report%20form.pdf) | Insured payroll report | scanned PDF, 1 page | The insured's payroll report. Planted: it treats Lakefront as insured throughout. Scanned |
| D015 | [Information page WC-IL-7731406.pdf](documents/Information%20page%20WC-IL-7731406.pdf) | Policy information page | PDF, 1 page | The policy information page with the three Illinois classes |
| D016 | [IL SOS annual report Prairie Ridge Precision 2025.pdf](documents/IL%20SOS%20annual%20report%20Prairie%20Ridge%20Precision%202025.pdf) | State annual registration | PDF, 1 page | The Illinois annual report, naming Victor Sandoval as manager |
| D017 | [RE Lakefront certificate and July hours.eml](documents/RE%20Lakefront%20certificate%20and%20July%20hours.eml) | Email | EML | Lakefront's account manager on the missing renewal certificate, with the July time summary attached |
| D018 | [RE Lakefront certificate and July hours.eml](documents/RE%20Lakefront%20certificate%20and%20July%20hours.eml) | Time record | attachment Prairie Ridge time summary July 2025.xlsx inside the email | The July time summary for the six machinists. Planted: 7.89 hours fewer than the invoice |
| D019 | [Job description - Maintenance Mechanic.pdf](documents/Job%20description%20-%20Maintenance%20Mechanic.pdf) | Job description | PDF, 1 page |  |
| D020 | [Job description - Draftsman.pdf](documents/Job%20description%20-%20Draftsman.pdf) | Job description | PDF, 1 page |  |
| D021 | [IMG_7710.jpg](documents/IMG_7710.jpg) | Form 941 | phone photograph | The second-quarter 941 again, photographed on a phone. Planted duplicate |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 8 | conflicting | The staffing firm certificate expires 06/30/2025. Invoices for temporary machinists run to 09/30/2025, and no alternate employer endorsement is shown | D013 | sent for review, affects premium |
| DQ2 | 13 | conflicting | The payroll report lists the staffing firm as insured for all its work | D014 | used independent source, affects premium |
| DQ3 | 16 | duplicated | The second quarter 941 arrived twice, once as a phone photo | D003, D021 | counted once |
| DQ4 | 18 | quality | The July time summary totals 917.75 hours, 7.89 fewer than the 925.64 hours on the July invoice. The invoice is the record the charge rests on | D018 | used independent source |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-IL-3632 | confirmed | 227,074.90 | 7,944.44 |
| F1 Exposure differs from estimate | F1-IL-8810 | confirmed | 66,000.20 | 148.10 |
| F8 Pay component error | F8-OT | confirmed | -26,103.00 | -834.05 |
| F8 Pay component error | F8-DOUBLE_TIME | confirmed | -1,980.00 | -63.26 |
| F9 Leased or temporary labor | F9-L01 | indeterminate | 55,245.52 | within class totals |
| F3 Wrong classification | F3-190 | confirmed | 54,080.00 | 1,609.56 |
| F3 Wrong classification | F3-191 | confirmed | 45,760.00 | 1,361.94 |
| F3 Wrong classification | F3-192 | confirmed | 62,000.12 | -1,845.27 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| manual premium | IL |  |  | 38,901.47 |
| experience mod | IL |  | 1.02 | 39,679.50 |
| standard premium | IL |  |  | 39,679.50 |
| premium discount | IL |  |  | 36,978.67 |
| expense constant | IL |  |  | 37,138.67 |
| terrorism | IL |  |  | 37,349.73 |
| minimum premium | IL |  |  | 37,349.73 |

## Human review

The engine does not guess what it cannot conclude. It lists a review item for an auditor, and the item names who confirms it.

| Item | Who confirms | What the auditor decides | Answer sheet |
| --- | --- | --- | --- |
| RV-F9-L01 | auditor | Confirm whether Lakefront Staffing Solutions, Inc. covered its workers at the insured's premises after 2025-06-30, or charge the labor portion of its invoices | confirm: The staffing firm sent no certificate for the months after its coverage ended. The auditor has asked for it, and the labor portion stays held until it arrives. |

The answer sheet is hitl.json in the case folder. To see the decisions applied, run python tools/hitl_demo.py c10-manufacturer-staffing-il. The committed result shows the audit before the decisions.

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 444 |
| Derived, with formula and every input verified | 363 |
| Carrier system record | 81 |
| Date printed where its validity says, and matching | 190 |
| Unverified | 0 |

The July invoice from the leased labor section shows how a staffing invoice is traced.

Its period and amount are read from the statement row, the firm's address from its certificate, and the two judgements are derived from the certificate:

```json
{
  "firm_name": {
    "status": "stated",
    "raw": "Lakefront Staffing Solutions, Inc.",
    "value": "Lakefront Staffing Solutions, Inc.",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        66,
        29.0,
        226.8,
        42.0
      ]
    }
  },
  "firm_addresses": [
    {
      "use": "street",
      "address": {
        "status": "stated",
        "raw": "1 North Wacker Drive, Suite 900, Chicago IL 60606",
        "value": {
          "street": "1 North Wacker Drive, Suite 900",
          "city": "Chicago",
          "state": "IL",
          "zip": "60606"
        },
        "confidence": 0.95,
        "source": {
          "source_class": "document",
          "document_id": "D013",
          "parts": [
            {
              "document_id": "D013",
              "raw": "1 North Wacker Drive, Suite 900",
              "page": 1,
              "box": [
                44,
                207,
                190.0,
                218
              ]
            },
            {
              "document_id": "D013",
              "raw": "Chicago IL 60606",
              "page": 1,
              "box": [
                44,
                219,
                122.2,
                230
              ]
            }
          ]
        }
      }
    }
  ],
  "period_start": {
    "status": "stated",
    "raw": "07/01/2025 - 07/31/2025",
    "value": "2025-07-01",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        116,
        172.0,
        209.7,
        183.0
      ]
    }
  },
  "period_end": {
    "status": "stated",
    "raw": "07/01/2025 - 07/31/2025",
    "value": "2025-07-31",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        116,
        172.0,
        209.7,
        183.0
      ]
    }
  },
  "amount": {
    "status": "stated",
    "raw": "25,501.38",
    "value": 25501.38,
    "confidence": 0.98,
    "source": {
      "source_class": "document",
      "document_id": "D012",
      "page": 1,
      "box": [
        485.6,
        172.0,
        522.0,
        183.0
      ]
    }
  },
  "firm_covers_workers": {
    "status": "stated",
    "raw": null,
    "value": false,
    "confidence": null,
    "source": {
      "source_class": "derived",
      "formula": "The invoice period starts after the workers compensation on the firm's certificate expired",
      "parts": [
        {
          "document_id": "D013",
          "raw": "07/01/2024",
          "page": 1,
          "box": [
            338,
            281.5,
            389.2,
            292
          ]
        },
        {
          "document_id": "D013",
          "raw": "06/30/2025",
          "page": 1,
          "box": [
            398,
            281.5,
            449.2,
            292
          ]
        }
      ]
    }
  },
  "alternate_employer_endorsement": {
    "status": "stated",
    "raw": null,
    "value": false,
    "confidence": null,
    "source": {
      "source_class": "derived",
      "formula": "The firm's certificate shows no alternate employer endorsement naming the insured",
      "parts": [
        {
          "document_id": "D013",
          "raw": "06/30/2025",
          "page": 1,
          "box": [
            398,
            281.5,
            449.2,
            292
          ]
        }
      ]
    }
  }
}
```

## The quality check

tools/quality_check.py checked 14 files and 5682 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 3236 of 3236 confirmed (3213 exactly, 18 by OCR of the page, 5 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
