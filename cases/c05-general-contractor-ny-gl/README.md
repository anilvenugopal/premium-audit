# W5. Hudson Ridge Builders, Inc.

A general contractor in White Plains, New York, audited for general liability. Six subcontractors did most of the work. Two were uninsured for liability, and one is quietly owned by the contractor's president, which only the public registry shows.

| Item | Value |
| --- | --- |
| Line and audit | General liability, field audit |
| Policy | GL-NY-7718203, 2025-06-01 to 2026-06-01, states NY |
| Carrier and agent | Allegheny Atlantic Insurance Company, through Tarrytown Brokerage Group |
| Outcome | Complete, additional premium |
| Final premium | 36,563.65, against a deposit of 20,935.36 |
| Adjustment | 15,628.29 |
| Files received | 17 files holding 27 documents |
| Planted data quality issues | 5 |

## The scenario

Hudson Ridge Builders, Inc. builds commercial interiors and small buildings in Westchester County. Its general liability policy with Allegheny Atlantic ran from 1 June 2025 to 1 June 2026, rated on three bases: the payroll of executive supervisors (91580), the payroll of its own carpentry crew (91342), and the total cost of work let to insured subcontractors (91585). Work let to uninsured subcontractors is charged at the rate of the work they did. General liability payroll excludes the premium part of overtime and counts an executive officer at a flat amount, so the President's 165,000 counts as 50,000 (a test value of the project). The carpenters' double time pay of 10,840.00 counts as 5,420.00. An additional insured endorsement for three project owners adds 75.00 each (a test value).

| Subcontractor | Work | Liability insurance | Treatment |
| --- | --- | --- | --- |
| Lakeview Electric Corp | Electrical | Certificate in force | Cost in 91585. One payment fell before the policy |
| Pinnacle Mechanical LLC | HVAC and plumbing | Certificate in force | Cost in 91585. The insured's worksheet left it out |
| Concord Masonry Inc | Masonry | Certificate in force | Cost in 91585 |
| Westchester Drywall Systems LLC | Drywall | None. Its policy was cancelled for non-payment on 12 September 2025, before its first job | Charged as uninsured (F5) |
| Northside Painting & Decorating LLC | Painting | The only certificate names a different company, Northside Painting Corp. | Charged as uninsured (F5) |
| Rye Glass & Door Co | Storefront and doors | Certificate in force | Cost in 91585 |

The insured's own worksheet omits Pinnacle from subcontracted cost and lists no uninsured subcontractors. The audit rebuilds both from the job cost export, the certificates and Westchester Drywall's own email, which encloses its insurer's cancellation notice.

The party matching service has one serious finding to make here. Gregory Haines, Hudson Ridge's president, is the managing member of Pinnacle Mechanical in the public registry. Nothing in the audit records says so. Pinnacle is simply a subcontractor in the same town, insured through the same agency. The service should report a hidden subsidiary, which holds the audit for an auditor without changing the premium. It should also find no link between Northside Painting & Decorating LLC and Northside Painting Corp., which share a street but have different owners.

## The parties

Every party below is recorded once in the party master, reference/parties.json. The documents print these facts and no others.

| Party | Role here | Number | Address | Sent to matching |
| --- | --- | --- | --- | --- |
| Hudson Ridge Builders, Inc. (ORG-0027) | named insured | 19-5648665 | 44 Mamaroneck Avenue, Suite 300, White Plains NY 10601 (street) | yes |
| Lakeview Electric Corp (ORG-0028) | subcontractor | 13-6620418 | 220 Saw Mill River Road, Yonkers NY 10701 (street) | yes |
| Pinnacle Mechanical LLC (ORG-0029) | subcontractor | 82-4417093 | 61 Lafayette Avenue, White Plains NY 10603 (street) | yes |
| Concord Masonry Inc (ORG-0030) | subcontractor | 13-5508831 | 9 Rockledge Road, Hartsdale NY 10530 (street) | yes |
| Westchester Drywall Systems LLC (ORG-0031) | subcontractor | 86-3092215 | 17 Tarrytown Road, Elmsford NY 10523 (street) | yes |
| Northside Painting & Decorating LLC (ORG-0032) | subcontractor | 85-1170642 | 1180 Central Park Avenue, Scarsdale NY 10583 (street) | yes |
| Northside Painting Corp. (ORG-0033) | named on certificate |  | 300 Central Park Avenue, Scarsdale NY 10583 (street) | yes |
| Rye Glass & Door Co (ORG-0034) | subcontractor | 13-2287760 | 41 Purchase Street, Rye NY 10580 (street) | yes |
| Gregory Haines (PER-0010) | officer |  |  | yes |
| Kevin Dwyer (PER-0067) | subcontractor officer |  |  | yes |
| Allegheny Atlantic Insurance Company (ORG-0023) | carrier |  | PO Box 2810, Harrisburg PA 17105 (mailing) | no |
| Tarrytown Brokerage Group (ORG-0039) | agent |  | 15 Main Street, Tarrytown NY 10591 (street) | no |
| Central Westchester Agency (ORG-0040) | agent |  | 88 Garth Road, Scarsdale NY 10583 (street) | no |
| Empire Casualty Insurance Company (ORG-0041) | insurer, subcontractor insurer |  |  | no |
| Hudson Valley Mutual (ORG-0042) | insurer |  |  | no |
| Paula Nicastro (PER-0011) | employee |  |  | no |
| Megan Calloway (PER-0064) | subcontractor staff |  |  | no |

Links between them:

```mermaid
flowchart LR
  ORG0027["Hudson Ridge Builders, Inc."]
  ORG0028["Lakeview Electric Corp"]
  ORG0029["Pinnacle Mechanical LLC"]
  ORG0030["Concord Masonry Inc"]
  ORG0031["Westchester Drywall Systems LLC"]
  ORG0032["Northside Painting & Decorating LLC"]
  ORG0033["Northside Painting Corp."]
  ORG0034["Rye Glass & Door Co"]
  PER0010["Gregory Haines"]
  PER0067["Kevin Dwyer"]
  PER0010 -->|officer of, President| ORG0027
  PER0010 -->|owner of, Managing Member| ORG0029
  ORG0033 -->|none| ORG0032
  ORG0028 -->|subcontractor of| ORG0027
  ORG0029 -->|subcontractor of| ORG0027
  ORG0030 -->|subcontractor of| ORG0027
  ORG0031 -->|subcontractor of| ORG0027
  ORG0032 -->|subcontractor of| ORG0027
  ORG0034 -->|subcontractor of| ORG0027
  PER0067 -->|officer of, Member| ORG0031
```

| From | Link | To | Where it can be seen |
| --- | --- | --- | --- |
| Gregory Haines | officer of, President | Hudson Ridge Builders, Inc. | audit records |
| Gregory Haines | owner of, Managing Member | Pinnacle Mechanical LLC | public registry |
| Northside Painting Corp. | none | Northside Painting & Decorating LLC | public registry |
| Lakeview Electric Corp | subcontractor of | Hudson Ridge Builders, Inc. | audit records |
| Pinnacle Mechanical LLC | subcontractor of | Hudson Ridge Builders, Inc. | audit records |
| Concord Masonry Inc | subcontractor of | Hudson Ridge Builders, Inc. | audit records |
| Westchester Drywall Systems LLC | subcontractor of | Hudson Ridge Builders, Inc. | audit records |
| Northside Painting & Decorating LLC | subcontractor of | Hudson Ridge Builders, Inc. | audit records |
| Rye Glass & Door Co | subcontractor of | Hudson Ridge Builders, Inc. | audit records |
| Kevin Dwyer | officer of, Member | Westchester Drywall Systems LLC | audit records |

| Cluster | Members | Effect | Why |
| --- | --- | --- | --- |
| hidden subsidiary | Hudson Ridge Builders, Inc., Pinnacle Mechanical LLC, Gregory Haines | hold | The contractor's president is managing member of a subcontractor it pays |

## The timeline

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  section Policy
  Policy period :2025-06-01, 2026-06-01
  section Lakeview Electric Corp
  general liability on certificate :2025-06-01, 2026-06-01
  workers compensation on certificate :2025-06-01, 2026-06-01
  paid 88,200.00 :milestone, 2025-05-15, 0d
  paid 96,400.00 :milestone, 2025-07-11, 0d
  paid 91,750.00 :milestone, 2025-09-05, 0d
  paid 102,300.00 :milestone, 2025-11-14, 0d
  paid 98,600.00 :milestone, 2026-01-16, 0d
  paid 87,400.00 :milestone, 2026-03-20, 0d
  paid 93,100.00 :milestone, 2026-05-15, 0d
  section Pinnacle Mechanical LLC
  general liability on certificate :2025-07-01, 2026-07-01
  workers compensation on certificate :2025-07-01, 2026-07-01
  paid 104,800.00 :milestone, 2025-07-25, 0d
  paid 112,600.00 :milestone, 2025-09-26, 0d
  paid 118,200.00 :milestone, 2025-12-05, 0d
  paid 109,400.00 :milestone, 2026-02-13, 0d
  paid 106,900.00 :milestone, 2026-04-24, 0d
  section Concord Masonry Inc
  general liability on certificate :2025-05-01, 2026-05-01
  workers compensation on certificate :2025-05-01, 2026-05-01
  paid 84,300.00 :milestone, 2025-08-08, 0d
  paid 91,600.00 :milestone, 2025-10-17, 0d
  paid 86,900.00 :milestone, 2026-04-10, 0d
  section Westchester Drywall Systems LLC
  paid 61,200.00 :milestone, 2025-10-03, 0d
  paid 68,400.00 :milestone, 2025-11-21, 0d
  paid 59,800.00 :milestone, 2026-01-30, 0d
  paid 64,100.00 :milestone, 2026-03-27, 0d
  paid 58,900.00 :milestone, 2026-05-22, 0d
  section Northside Painting & Decorating LLC
  general liability on certificate naming Northside Painting Corp. :2025-06-15, 2026-06-15
  workers compensation on certificate naming Northside Painting Corp. :2025-06-15, 2026-06-15
  paid 36,800.00 :milestone, 2025-12-12, 0d
  paid 41,200.00 :milestone, 2026-02-06, 0d
  paid 33,500.00 :milestone, 2026-04-17, 0d
  paid 37,100.00 :milestone, 2026-05-29, 0d
  section Rye Glass & Door Co
  general liability on certificate :2025-09-01, 2026-09-01
  workers compensation on certificate :2025-09-01, 2026-09-01
  paid 58,400.00 :milestone, 2025-09-19, 0d
  paid 61,900.00 :milestone, 2026-02-27, 0d
  paid 57,300.00 :milestone, 2026-05-08, 0d
```

## The files

Every file is in the documents folder. A scanned bundle or an email holds several documents, each with its own ID.

| ID | File | Kind | Form | What it shows |
| --- | --- | --- | --- | --- |
| D001 | [Hudson Ridge GL audit.pdf](documents/Hudson%20Ridge%20GL%20audit.pdf) | Email | PDF, 1 page | The office manager's email with the records. Westchester Drywall's certificate has been asked for twice |
| D002 | [GL audit worksheet - completed.pdf](documents/GL%20audit%20worksheet%20-%20completed.pdf) | Insured payroll report | scanned PDF, 2 pages | The carrier's general liability worksheet, completed by the insured. Planted: Pinnacle left out of subcontracted cost. Scanned |
| D003 | [Job cost - subcontractors Jun25-May26.csv](documents/Job%20cost%20-%20subcontractors%20Jun25-May26.csv) | Job cost report | CSV | The job cost export of every subcontractor payment. Planted: a May 2025 payment before the policy period |
| D004 | [Payroll register Apr25-Jun26.xlsx](documents/Payroll%20register%20Apr25-Jun26.xlsx) | Payroll register | XLSX | The payroll register for April 2025 to June 2026 |
| D005 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2025 |
| D006 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | Form 941 | PDF, 3 pages | Form 941, third quarter 2025 |
| D007 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | Form 941 | PDF, 3 pages | Form 941, fourth quarter 2025 |
| D008 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | Form 941 | PDF, 3 pages | Form 941, first quarter 2026 |
| D009 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | Form 941 | PDF, 3 pages | Form 941, second quarter 2026 |
| D010 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | State wage report | PDF, 1 page | New York NYS-45 wage report, second quarter 2025 |
| D011 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | State wage report | PDF, 1 page | NYS-45, third quarter 2025 |
| D012 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | State wage report | PDF, 1 page | NYS-45, fourth quarter 2025 |
| D013 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | State wage report | PDF, 1 page | NYS-45, first quarter 2026 |
| D014 | [Hudson Ridge 941 and NYS-45.pdf](documents/Hudson%20Ridge%20941%20and%20NYS-45.pdf) | State wage report | PDF, 1 page | NYS-45, second quarter 2026 |
| D015 | [COI Lakeview Electric.pdf](documents/COI%20Lakeview%20Electric.pdf) | Certificate of insurance | PDF, 1 page | Lakeview Electric's certificate |
| D016 | [Pinnacle Mechanical COI.pdf](documents/Pinnacle%20Mechanical%20COI.pdf) | Certificate of insurance | PDF, 1 page | Pinnacle Mechanical's certificate, through Hudson Ridge's own agency |
| D017 | [COI - Concord Masonry.pdf](documents/COI%20-%20Concord%20Masonry.pdf) | Certificate of insurance | PDF, 1 page | Concord Masonry's certificate |
| D018 | [scan_northside_cert.pdf](documents/scan_northside_cert.pdf) | Certificate of insurance | scanned PDF, 1 page | The certificate offered for Northside, which names Northside Painting Corp. Planted. Scanned |
| D019 | [Rye Glass certificate.pdf](documents/Rye%20Glass%20certificate.pdf) | Certificate of insurance | PDF, 1 page | Rye Glass & Door's certificate |
| D020 | [Westchester Drywall subcontract.pdf](documents/Westchester%20Drywall%20subcontract.pdf) | Subcontract agreement | PDF, 2 pages | The subcontract with Westchester Drywall |
| D021 | [1099-NEC 2025 Hudson Ridge.pdf](documents/1099-NEC%202025%20Hudson%20Ridge.pdf) | Form 1099-NEC | PDF, 1 page | The 1099-NEC forms Hudson Ridge issued for 2025 |
| D022 | [CGL declarations GL-NY-7718203.pdf](documents/CGL%20declarations%20GL-NY-7718203.pdf) | General liability declarations | PDF, 1 page | The general liability declarations, with limits and the premium schedule by class |
| D023 | [NY DOS entity information Hudson Ridge.pdf](documents/NY%20DOS%20entity%20information%20Hudson%20Ridge.pdf) | State annual registration | PDF, 1 page | The New York Department of State record for Hudson Ridge, naming Gregory Haines as chief executive officer |
| D024 | [RE Certificate request - Westchester Drywall.eml](documents/RE%20Certificate%20request%20-%20Westchester%20Drywall.eml) | Email | EML | Westchester Drywall's email explaining it had no liability insurance |
| D025 | [RE Certificate request - Westchester Drywall.eml](documents/RE%20Certificate%20request%20-%20Westchester%20Drywall.eml) | Notice of cancellation from an insurer | attachment Cancellation notice CGL 3318842-02.pdf inside the email | Its insurer's notice cancelling the policy on 12 September 2025, attached to the email |
| D026 | [Hudson Ridge project list 2025-26.xlsx](documents/Hudson%20Ridge%20project%20list%202025-26.xlsx) | Job list | XLSX | The project list: an office fit-out, a medical building and a school wing, with the subcontractors on each |
| D027 | [IMG_0915.jpg](documents/IMG_0915.jpg) | Certificate of insurance | phone photograph | Lakeview Electric's certificate again, photographed on a phone. Planted duplicate |

## The planted data quality issues

| Issue | Rule | Kind | What is wrong | Documents | Expected handling |
| --- | --- | --- | --- | --- | --- |
| DQ1 | 8 | conflicting | The painting certificate names Northside Painting Corp. The payee is Northside Painting & Decorating LLC, a different employer | D018 | used independent source, affects premium |
| DQ2 | 1 | missing | No certificate for Westchester Drywall Systems LLC. The insured says it was requested twice | D020 | requested record, affects premium |
| DQ3 | 13 | conflicting | The audit worksheet leaves Pinnacle Mechanical out of subcontracted cost and lists no uninsured subcontractors | D002 | used independent source, affects premium |
| DQ4 | 16 | duplicated | The Lakeview Electric certificate arrived twice, once as a phone photo | D015, D027 | counted once |
| DQ5 | 2 | quality | The job cost export includes a May 2025 payment to Lakeview Electric, before the policy period | D003 | corrected value, affects premium |

## The expected findings

| Finding | Instance | Status | Exposure change | Premium change |
| --- | --- | --- | --- | --- |
| F1 Exposure differs from estimate | F1-NY-91342 | confirmed | 20,860.00 | 712.62 |
| F1 Exposure differs from estimate | F1-NY-91580 | confirmed | -108,000.04 | -1,227.74 |
| F12 General liability basis error | F12-NY-91585 | confirmed | 161,850.00 | 473.09 |
| F5 Uninsured subcontractor | F5-S04 | confirmed | 312,400.00 | 12,357.29 |
| F5 Uninsured subcontractor | F5-S05 | confirmed | 148,600.00 | 3,313.03 |

## The expected premium

| Step | State | Class | Factor | Amount |
| --- | --- | --- | --- | --- |
| gl class premium | NY | 91342 | 34.162 | 13,010.94 |
| gl class premium | NY | 91580 | 11.368 | 3,092.10 |
| gl class premium | NY | 91585 | 2.923 | 4,565.29 |
| gl class premium | NY | 92338 | 39.556 | 12,357.29 |
| gl class premium | NY | 98305 | 22.295 | 3,313.04 |
| gl factors | NY |  | 75.0 | 36,563.65 |
| minimum premium | NY |  |  | 36,563.65 |

## How the extracted data is traced

Every stated value in the expected payload names where it was read. The provenance check, tools/provenance_check.py, confirms each one against the labels.

| Provenance | Values |
| --- | --- |
| Exact location, printed text verified | 359 |
| Derived, with formula and every input verified | 152 |
| Carrier system record | 94 |
| Date printed where its validity says, and matching | 200 |
| Unverified | 0 |

Three values from the expected payload show how general liability facts are traced.

The payroll basis for executive supervisors, read from its cell on the scanned worksheet:

```json
{
  "status": "stated",
  "raw": "387,000",
  "value": 387000.0,
  "confidence": 0.9,
  "source": {
    "source_class": "document",
    "document_id": "D002",
    "page": 1,
    "box": [
      496.0,
      90.2,
      529.6,
      101.4
    ]
  }
}
```

Whether Northside was insured for general liability. The judgement is derived, and gives its reason and the printed facts it rests on:

```json
{
  "status": "stated",
  "raw": null,
  "value": false,
  "confidence": null,
  "source": {
    "source_class": "derived",
    "formula": "The certificate names a different company, Northside Painting Corp.",
    "parts": [
      {
        "document_id": "D018",
        "raw": "Northside Painting Corp.",
        "page": 1,
        "box": [
          49.0,
          187.9,
          181.8,
          202.7
        ]
      },
      {
        "document_id": "D018",
        "raw": "06/15/2025",
        "page": 1,
        "box": [
          340.7,
          282.4,
          392.1,
          294.2
        ]
      },
      {
        "document_id": "D018",
        "raw": "06/15/2026",
        "page": 1,
        "box": [
          400.6,
          283.9,
          452.1,
          295.7
        ]
      }
    ]
  }
}
```

A project from the project list, each fact read from its cell:

```json
{
  "jobsite_id": "P-2503",
  "name": {
    "status": "stated",
    "raw": "Bronxville Medical Building",
    "value": "Bronxville Medical Building",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D026",
      "sheet": "Projects",
      "cell": "B6"
    }
  },
  "start_date": {
    "status": "stated",
    "raw": "08/04/2025",
    "value": "2025-08-04",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D026",
      "sheet": "Projects",
      "cell": "F6"
    }
  },
  "end_date": {
    "status": "stated",
    "raw": "02/27/2026",
    "value": "2026-02-27",
    "confidence": 0.99,
    "source": {
      "source_class": "document",
      "document_id": "D026",
      "sheet": "Projects",
      "cell": "G6"
    }
  }
}
```

## The quality check

tools/quality_check.py checked 17 files and 2908 labelled values.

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
| payload against documents | Each value the payload cites is read from the document itself, without the labels: 1095 of 1095 confirmed (1065 exactly, 29 by OCR of the page, 1 by OCR of the value's region) | 0 | 0 |

## The expected files

| File | Holds |
| --- | --- |
| [payload.json](expected/payload.json) | The payload a correct extraction produces |
| [result.json](expected/result.json) | The result the evaluation must return |
| [documents.json](labels/documents.json) | Every labelled value with its page and box, cell, line or paragraph |
| [defects.json](labels/defects.json) | The planted data quality issues |
| [spec.json](spec.json) | The case definition the builder reads |
