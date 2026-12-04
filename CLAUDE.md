# Premium audit cases

Case files for an AI-assisted premium audit of US workers' compensation and general liability policies: 34 audit cases (W1 to W23 and W25 to W36) and one new business application (W24), each with the records an auditor receives, the carrier's system extracts, labels, the expected payload and result, the expected MDM request and response, and the expected party intelligence result. The method page in `site/` explains the method and shows every case.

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
| Run the payload engine on one case (reads the payload and the reference pack only) | `python tools/run_engine.py cases/<folder> [--decisions cases/<folder>/hitl.json]` |
| Run the engine on every case, run the answer sheets, and print the 23-case table | `python tools/engine_batch.py --hitl --table` |
| Compare an engine result with the answer key | `python tools/compare_to_key.py cases/<folder>` (or `--all`) |
| Run the whole pipeline on every input (audit, MDM request, MDM response, party intelligence), compare each step with the key, and print the table | `python tools/run_pipeline.py [--reuse-audit] --table` |
| Build the method data (party networks and the knowledge tables) into dist/ | `python site/build.py` |
| Prepare the library for the demonstration (the key after the answer sheets, the stored results, the method data in dist/) | `python tools/demo/prepare.py` |
| Start the demonstration server on http://127.0.0.1:8080 | `python tools/demo/serve.py` |

## Working rules

- A change to the builder can change every case. After one, rebuild the cases it touches and compare each `expected/result.json` with the committed version: premiums, outcomes and findings must not move unless the change means them to. Then run the quality and independent checks on those cases.
- Every value in a payload cites its source: a document box or cell, a system record, or the parts it was derived from. `provenance_check.py` must report no document-only or unmatched values.
- Every company and person printed in a document is in `reference/parties.json`. Names are invented; a real company's name is replaced.
- Documents a pipeline reads never say they are synthetic, test, sample or generated.
- Three steps, three contracts. The audit sets the premium. MDM answers who is who: the MDM request is built from the payload alone and holds identity only. Party intelligence reads MDM's answer, the audit result and the flags raised before, and decides patterns and actions. Neither MDM nor party intelligence changes the premium.
- After matching changes, rebuild the suite (`--suite`), then validate against `schemas/mdm.request.v0.3`, `schemas/mdm.response.v0.3` and `schemas/party_intelligence.result.v0.1`.
- The method page must not name the tools or documents used to make it. Its sections are drawn by `tools/demo/static/js/method.js` from the data `site/build.py` writes. After editing `method.js` or `css/method.css`, open every method section in a browser to check for script errors. `tests/demo/test_ui.py` draws every section with no page at all and catches script errors and broken values, but not layout. The method page shows case facts only and never a case's result.
- The demonstration page is a shell (`tools/demo/static/`): a hash router in `app.js`, a rail, a left panel, a step bar, and the renderers in `js/render.js`. Colours come from `css/tokens.css` and nothing else. The step bar never loads the answer key before the reveal, and `tests/demo/ui_check.mjs` checks it. After a change to the page, run `python -m pytest tests/demo` and open the case grid, a case, the method page and the documentation in a browser at 1280 and 1440 pixels wide, in light and dark.
- The engine (`tools/engine/`) reads one payload and the reference pack and nothing else of a case. It must not import `truth`, open `spec.json`, the truth files, the labels or the answer key. `tests/engine/test_guard.py` enforces it. A change to the builder, the payload or a rule must keep the engine result equal to the key: run `python tools/engine_batch.py --hitl`, then `python tools/compare_to_key.py --all`. A difference that cannot be removed goes in `tools/engine/accepted/<case>.json` with a written reason.
- The matching steps of the pipeline read less than the key does. The matching service (`tools/engine/mdm_service.py`) reads the party master and, of each group of related parties in it, only the members. Party intelligence (`tools/engine/party_intelligence.py`) reads the MDM request, the MDM response, the audit result and the flags raised before, and opens no file. The pattern, action, reason and chain that the master stores with each group are the expected answers, used only by the key (`tools/matching_response.py`). `tests/engine/test_matching_engine.py` enforces it. After a change to the party master, the matching schemas or either step, run `python tools/matching_request.py --suite`, then `python tools/run_pipeline.py --table`: the pipeline's files must equal the key's.
- The demonstration server (`tools/demo/`) never changes a case. A run is a folder under `runs/` (ignored by git) that holds a copy of the payload and what each step wrote, so a reset is the deletion of the folder. No endpoint returns the answer key, or a comparison with it, until the presenter reveals it for that run. `tests/demo/` checks this. After a change to a rule, the builder or a payload, run `python tools/demo/prepare.py --force`.
- Writing in documents, guides and pages: plain English, no em dashes, no emoji.
