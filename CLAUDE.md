# Premium audit cases

Case files for an AI-assisted premium audit of US workers' compensation and general liability policies: 23 audit cases (W1 to W23) and one new business application (W24), each with the records an auditor receives, the carrier's system extracts, labels, the expected payload and result, the expected MDM request and response, and the expected party intelligence result. The method page in `site/` explains the method and shows every case.

## Setup

```
pip install reportlab openpyxl pillow numpy jsonschema python-docx pypdf playwright
python -m playwright install chromium
```

The checks also use `pdftotext`, `pdftoppm`, `tesseract` and LibreOffice (`soffice`).

## Commands

| Task | Command |
| --- | --- |
| Build one case (documents, labels, payload, result) | `python tools/builder/build.py cases/<folder>` |
| Validate every case against the schemas | `python tools/run_checks.py .` |
| Trace every payload value to its source | `python tools/provenance_check.py cases/<folder> --detail` |
| Quality check of one case (eight checks) | `python tools/quality_check.py cases/<folder>` |
| Confirm every cited value in its document, by text and OCR | `python tools/payload_document_check.py cases/<folder>` |
| Check across cases: party master, numbers, people, audit ids | `python tools/cross_case_check.py cases/c*` |
| Build every MDM request, MDM response and party intelligence result | `python tools/matching_request.py --suite` |
| Write the MDM and party intelligence schemas | `python tools/matching_schema_gen.py` |
| Write the payload and result schemas | `python tools/schema_gen.py` |
| Write a case guide | `python tools/case_readme.py cases/<folder>` |
| Build the method page and examples viewer into dist/ | `python site/build.py` |

## Working rules

- A change to the builder can change every case. After one, rebuild the cases it touches and compare each `expected/result.json` with the committed version: premiums, outcomes and findings must not move unless the change means them to. Then run the quality and independent checks on those cases.
- Every value in a payload cites its source: a document box or cell, a system record, or the parts it was derived from. `provenance_check.py` must report no document-only or unmatched values.
- Every company and person printed in a document is in `reference/parties.json`. Names are invented; a real company's name is replaced.
- Documents a pipeline reads never say they are synthetic, test, sample or generated.
- Three steps, three contracts. The audit sets the premium. MDM answers who is who: the MDM request is built from the payload alone and holds identity only. Party intelligence reads MDM's answer, the audit result and the flags raised before, and decides patterns and actions. Neither MDM nor party intelligence changes the premium.
- After matching changes, rebuild the suite (`--suite`), then validate against `schemas/mdm.request.v0.3`, `schemas/mdm.response.v0.3` and `schemas/party_intelligence.result.v0.1`.
- The method page must not name the tools or documents used to make it. After editing `site/site.js`, rebuild and open every section and every example view in a browser to check for script errors.
- Writing in documents, guides and pages: plain English, no em dashes, no emoji.
