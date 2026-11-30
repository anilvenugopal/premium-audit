---
name: case-data-quality
description: Checks the documents and data of a premium audit case in this repository, and triages what the checks report. Use after building or changing a case, before handing a case over, or when asked whether a case's documents, labels, payload and party facts agree. It confirms files open, labels match files, schemas validate, every payload value is traced and readable in its document, party facts match the master, and dates, wording and sources agree.
---

# Checking case data quality

Three tools check the cases. tools/quality_check.py runs eight checks on one case's documents, labels, extracts and
expected files. tools/payload_document_check.py reads every value the expected payload cites straight from the document,
without the labels, which tests the payload against the documents themselves. tools/cross_case_check.py checks party
facts across cases against the party master. Run all three. The first two save their results in the case's labels
folder, and the case guide reports them.

## The checks

| Check | What it confirms | How |
| --- | --- | --- |
| files | Every file opens, every file has a label and every label has a file | Opens PDFs, spreadsheets, CSV, email files with their attachments, Word documents and images |
| labels | Each labelled value is in its file where the label says | Text layer inside the box for native PDFs. The cell as displayed. The email line. The Word paragraph. OCR of the box for scanned or photographed pages |
| schemas | The expected payload and result validate | JSON Schema |
| provenance | Every stated value is exact, derived or from a system, and agrees with its printed text | Matches each value to the label at its place, and each part of a sum or derivation |
| parties | Every printed company name, employer number and street is in the party master or the case's job sites | Reads all text, including inside emails and Word files |
| dates | No printed date falls after the audit was completed | Expiry and end-of-term dates are exempt |
| wording | No file uses words that mark it as invented | synthetic, dummy, sample, fake, test data, placeholder, generated |
| cross source | Claims carry the last four digits of the person they name. The policy extract and information page agree with the master | Compares the three |
| payload against documents | Each value the payload cites is printed where it says | Reads the place directly: words in the box, the cell, the line, the paragraph. Scans by OCR of the whole page, then of the value's region |

## Reading the results

An error means the data, the documents or the check is wrong. A warning is an OCR reading on a scanned or photographed
page that differs from the label. Warnings show what an extractor faces and are acceptable. Errors are not.

Decide first whether the check or the data is wrong. These have each happened:

| Report | Who was wrong |
| --- | --- |
| A spreadsheet cell holds 2000, the label says 2,000.00 | The check. It ignored the cell's display format |
| A spreadsheet total holds 219298.41, the label says 219,298.41 | The data. The total had no money format |
| 103 Graham Pike reported as an address | The check. It is employee 103, Graham Pike |
| A certificate expiry after the audit date | The check. Certificates run past audits |
| A coverage line's box ends partway through the text | The data. The text ran into the next column and the box was too narrow |
| Claimants' last four digits all 0000 | The data. The extract used a placeholder |
| Whole-page OCR misses a boxed amount | Neither. The engine drops boxed text. Region OCR finds it |
| A name cited to a signature reads as nothing from the text layer | Neither. A signature is handwriting. Labels mark it, the check reads it by OCR and reports a warning, and the payload gives it lower confidence |
| An officer's title cited to a row that prints a different title | The data. The payload cited the first row with the officer's name |
| OCR reads nothing for page 2 values on a photographed form | The data. A photograph shows one page, so its label must hold only that page |
| OCR reads a scanned "11" as "1]" | The check. A box border next to a digit reads as a bracket. For numeric values the check maps OCR's usual confusions (bracket, bar or letter l as 1, letter O as 0), as an extractor would |
| OCR misreads a box that holds two lines | The check. A box of two or more lines is read as a block, not a single line |
| OCR reads nothing on a page scanned upside down | The check, unless it turns the page. Labels record the orientation, and the checks read the page the right way up, as an extractor's orientation step would |
| A result's findings do not add up to the change in premium | The data. F1 measures each class's whole change, so it overlaps the other findings. The result's reconciliation applies each finding's own exposure by class in turn, then the remaining payroll difference, and its residual must be zero |
| A record type outside the closed list | The data. Every label and payload uses the 55 types in tools/builder/doctypes.py, the same list as the workbook's Document Types sheet. A document whose type the renderer cannot know carries record_type in its case definition |
| A secretary signs the board minutes but is in no record | The data. Everyone who signs or holds an office must be in the master. The cross-case check now looks for them |

Fix the data at its source, never in the output: in the master, the case definition, the renderer or the payload builder.
Then rebuild and rerun both tools.

## Checks across cases

Some faults only show across cases. Look for them whenever parties are added:

| Fault | Test |
| --- | --- |
| One employer number on two legal entities, or two numbers on one | Each number in the master belongs to one party |
| One employer with two different 941s for the same quarter | Cases sharing an employer must not hold conflicting filings. Give each restaurant or branch its own company when the cases differ |
| The same person in unrelated cases | Full names and surnames are unique across the suite, apart from declared links |
| Two unrelated parties at one address | Shared addresses only through a declared link |
| The same person with two email domains | One person, one address per employer |
| A party marked for matching that the payload does not hold | Every party sent to matching must appear in the case's payload, since the matching request is built from it |
| A company's staff copied into another company | Staff of different companies have different names and numbers. Only a person the master records in both cases may appear in both, with one number |

## Visual review

Render every new or changed page and look at it. Checks do not see text that runs off a page, into another column or
over a box. Render the guide's diagrams with the diagram library and confirm they parse.

## Running the tools

| Tool | Command | Typical time |
| --- | --- | --- |
| Quality check | python tools/quality_check.py cases/<folder> | 1 to 3 minutes |
| Payload against documents | python tools/payload_document_check.py cases/<folder> | 2 minutes |
| Across cases | python tools/cross_case_check.py cases/<folder> cases/<folder> ... | 1 minute for four cases |

Run one case per command. Load each file once: Python's setdefault evaluates its default before checking, so use an
explicit check before loading. Read a PDF's words with their boxes once per file and search in memory.
