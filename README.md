# Premium audit

Case files for an AI-assisted premium audit of US workers' compensation and general liability policies. The suite holds audit cases (W1, W2 and on) and one new business application. Each case has what an auditor receives (the insured's records and the carrier's system extracts), page-level labels, the expected payload and result, the expected request and response of the party matching step, and the expected party intelligence result. A demonstration runs every case through the pipeline from its payload and compares the output with the answer key.

The design is described in the Premium audit primer, the data requirements workbook, and the payload and result schemas. `docs/premium-audit-enhancement-spec.md` is the specification of release 2.

## Three steps, three contracts

| Step | Question it answers | What it reads |
| --- | --- | --- |
| Audit | What is the premium? | The payload and the reference pack. Nothing else of a case |
| Matching (MDM) | Who is who? | The MDM request, which is built from the payload and holds identity only |
| Party intelligence | What do the relationships mean, and what should be done? | The MDM response, the audit result and the flags raised before |

Neither matching nor party intelligence changes the premium. The answer key is computed from the case record, and no step of the pipeline reads it.

## Getting the code

```
git clone https://github.com/anilvenugopal/premium-audit.git
cd premium-audit
```

## Run the demonstration

The easiest way is one command. It needs podman or docker, or Python 3.13 with poppler.

```
tools/demo/start.sh
```

The first run builds a container image, which takes a few minutes. Open http://127.0.0.1:8080 when it says it is ready. Stopping it deletes every run. `NO_CONTAINER=1 tools/demo/start.sh` runs it from a virtual environment in `.venv` instead, `REBUILD=1` rebuilds the image after a change, and `PORT=9000` chooses another port.

To run the server from your own Python, install the requirements into that Python first, then prepare the library and start the server:

```
pip install -r requirements-demo.txt
sudo apt install poppler-utils              # draws the pages of PDF documents (pdftoppm)
python tools/demo/prepare.py                # stored results and the method data in dist/
python tools/demo/serve.py                  # http://127.0.0.1:8080, or --port 9000
```

If a document will not open and the page names a missing Python package, the Python that runs the server lacks one of the requirements. Run `pip install -r requirements-demo.txt` in that same Python and restart the server. After a change to a rule, the builder or a payload, run `python tools/demo/prepare.py --force`. Restart the server after a change to its Python files. Changes to the page files in `tools/demo/static/` show on a reload.

### Using the demonstration

The page has a rail on the left with six areas.

- **Cases.** A grid of every case with search, filters for state and progress, and saved-view tabs. Select a row to open a case. A left panel lists the cases by line.
- **Document library.** Every document of every audit case in one list, with filters for case, type, form and legibility. A document opens in a new tab, and every link marked with an arrow does the same.
- **Rules.** All the rules in one grid with filters. A rule opens as its full record, and the reference tables it reads link to the next area. The guides to rule records and to the expression language are beside the grid.
- **Reference data.** Every reference table with its rows, filters, an as-of date and the meaning of each column. The rows are read from `reference/data` each time, never copied. In an engine result, each reference row a rule read is a link to that row. The guides to the reference pack and to the tables are beside the list.
- **Method.** The audit method in sections.
- **Help.** The icon at the top right opens one page of four sections: how the engine works, the end-to-end run, the coverage of the rules and the demonstration guide.

A case has one bar of steps: Inputs (documents and payload), Audit, Review, Matching and Answer key. The button at the top right names the next step. Press Ctrl K to jump to any case, step, page or rule. Every view has its own address, so a refresh or a copied link returns to the same view.

The Presenter tools switch in the top bar is on by default. Off, it hides the answer key, the comparison, the answer sheet buttons and Reset all runs. The menu at the top right holds large text for projectors, loading a payload file, and the resets.

**Reset.** Open the case and choose Reset this run from the menu to delete its run. Choose Reset all runs (Presenter tools on) to delete every run. Both ask first. A run is a folder under `runs/`, which git ignores, so deleting the folder does the same. A reset never changes a case.

**Loading your own payload.** Choose Load a payload file from the menu. `docs/examples/upload-payload-minimal.json` is a small audit payload for trying it: a Georgia workers' compensation policy for a sole proprietor with no workers. It validates against the payload schema and runs through the audit (the minimum premium) and matching. It has no documents, no answer key and no answer sheet. `applications/w24-cactus-corner-grocery/application.json` is a new business application that runs the matching steps only. An uploaded audit payload is checked against `schemas/premium_audit.payload.v0.4.schema.json`.

The guide to the steps and views is `docs/demonstration.md`, and the same text is in the Help page.

## Setup for the case builder and the checks

```
pip install reportlab openpyxl pillow numpy jsonschema python-docx pypdf pyyaml
pip install playwright && python -m playwright install chromium
```

The builder and the checks also use `pdftotext`, `pdftoppm` (poppler), `tesseract` and LibreOffice (`soffice`). The tests of the demonstration page use Node.js. A fixed seed makes every rebuild identical.

## Commands

| Task | Command |
| --- | --- |
| Build one case (documents, labels, payload, result) | `python tools/builder/build.py cases/<folder>` |
| Validate every case against the schemas | `python tools/run_checks.py .` |
| Trace every payload value to its source | `python tools/provenance_check.py cases/<folder> --detail` |
| Quality check of one case | `python tools/quality_check.py cases/<folder>` |
| Confirm every cited value in its document | `python tools/payload_document_check.py cases/<folder>` |
| Check across cases: party master, numbers, people, audit ids | `python tools/cross_case_check.py cases/c*` |
| Build every MDM request, MDM response and party intelligence result | `python tools/matching_request.py --suite` |
| Run the audit engine on one case | `python tools/run_engine.py cases/<folder> [--decisions cases/<folder>/hitl.json]` |
| Run the engine on every case and print the table | `python tools/engine_batch.py --hitl --table` |
| Compare an engine result with the answer key | `python tools/compare_to_key.py cases/<folder>` (or `--all`) |
| Run the whole pipeline on every input and compare each step | `python tools/run_pipeline.py [--reuse-audit] --table` |
| Write a case guide | `python tools/case_readme.py cases/<folder>` |

`CLAUDE.md` has the full table and the working rules, including what to rerun after each kind of change.

## Tests

```
python -m pytest tests            # the whole suite
python -m pytest tests/demo       # the demonstration server and page, about two minutes
python -m pytest tests/engine     # the engine, its guard and the key comparison
```

The engine reads one payload and the reference pack and nothing else of a case. `tests/engine/test_guard.py` fails if it opens the key, the labels or the case specification. `tests/demo` checks that no endpoint returns the answer key before the presenter reveals it.

## Layout

```
cases/
  manifest.json                 all cases and their status
  <case>/
    README.md                   the guide to the case: scenario, parties, timeline, files, data quality, expected results, provenance
    narrative.md                the insured's year and the expected findings
    spec.json                   the case specification read by the case builder
    documents/                  records exactly as an auditor receives them
    systems/                    carrier system extracts: policy, billing, underwriting, claims, audit workflow, prior audit
    reference/case.json         the case's carrier, states, policy effective date and tolerance
    labels/                     page labels (documents.json), the defect register (defects.json), check results
    truth/                      the insured's true payroll, people and subcontractors
    expected/                   payload.json, result.json, mdm_request.json, mdm_response.json, party_intelligence.json
    engine/                     the engine's own result for the payload, kept to show it equals the key
applications/                   new business applications for the party matching tests, W24 among them
reference/                      the reference pack (metadata, tables, rule records, loader) and parties.json, the party master
schemas/                        payload, result, MDM request and response, party intelligence result, review decisions and rule record
site/                           the method's knowledge tables and the script that builds the method data
docs/                           the engine architecture, the end-to-end run, the demonstration guide, premium-audit-documentation.html (the whole documentation and the case catalog as one file), the release 2 specification (not shown in the demonstration), and examples/ (a payload to upload)
tests/                          the tests: demo, engine, hitl, rules and contract
skills/                         instructions for AI agents: case-document-construction and case-data-quality
baseline/                       the expected results of release 1, kept to compare changes
tools/
  builder/                      the case builder
  engine/                       the audit engine, the matching service and party intelligence
  demo/                         the demonstration server (app.py) and its page (static/)
                                the renderers, checks and the party matching tools are the scripts beside them
requirements-demo.txt           what the demonstration server needs
Containerfile                   the demonstration in a container image
dist/ runs/ .demo_cache/        built method data, runs and page images. Made on demand, not in version control
```

`documents/` is the only folder a pipeline under evaluation should read, together with `systems/`, the case's `reference/case.json` and the shared reference pack. The `labels/`, `truth/` and `expected/` folders hold the answers.

## Label coordinates

PDF field boxes are in points from the top-left of the page: left, top, right, bottom. Spreadsheet fields carry the sheet and cell. CSV fields carry the row number. Pages of scanned files keep the coordinates of the page before scanning, so a box may be off by a few points where the scan is skewed.

## Rebuilding a case

```
python reference/loader.py reference
python tools/builder/build.py cases/c02-restaurant-group
python tools/coverage_report.py .
python tools/run_checks.py .
python tools/cross_case_check.py cases/c01-summit-roofing cases/c02-restaurant-group
python tools/matching_request.py cases/c03-restaurant-pennsylvania/expected/payload.json full
python tools/matching_request.py --suite
```

A change to the builder can change every case. After one, rebuild the cases it touches and compare each `expected/result.json` with the committed version: premiums, outcomes and findings must not move unless the change means them to. Then run the engine on every case and compare it with the key (`python tools/engine_batch.py --hitl`, then `python tools/compare_to_key.py --all`).

## Rules every case follows

- Every document reads as an insured or carrier would produce it. No document names the case, carries a watermark, or uses placeholder names.
- Social Security and employer identification numbers fall in ranges that are never issued, so they cannot belong to anyone.
- Every document and system record is printed from the case's true facts, so figures agree wherever they would agree in practice, and differ only where the case says they should.
- Rates and rules come from the shared reference pack, which follows the structure of the licensed rating data. Each value is a public fact, a modelled value or a deliberately edited public fact, as its row records.
- Every company and person printed in a document is in `reference/parties.json`. Names are invented, and a real company's name is replaced.
- Every expected payload and result validates against the schemas.

## License

Apache License 2.0, see [LICENSE](LICENSE). You may use, change and redistribute this work, including in commercial products, if you keep the copyright notice and the [NOTICE](NOTICE) file with it. To cite it, use [CITATION.cff](CITATION.cff).

The license covers the work in this repository. It does not give rights in anyone else's material. Some reference tables are modelled on secondary sources, and each row says whether its value is a public fact, a modelled value or an edited public fact.
