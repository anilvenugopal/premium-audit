# Premium audit cases

Audit case files for evaluating document classification, extraction, linking and premium audit evaluation. Each case holds what an auditor receives (the insured's records and the carrier's system extracts), the rule data the evaluation reads, page-level labels, and the expected payload and result.

The design is described in the Premium audit primer, the data requirements workbook, and the payload and result schemas.

## Run the demonstration

The demonstration runs each of the 24 inputs through the audit engine, the matching service and party intelligence from the payload, and compares the output with the answer key when you reveal it. It needs podman or docker, or Python 3.13 with poppler.

```
tools/demo/start.sh
```

The first run builds a container image, which takes a few minutes. Open http://127.0.0.1:8080 when it says it is ready. Stopping it deletes every run. `NO_CONTAINER=1 tools/demo/start.sh` runs it with the local Python instead, and `REBUILD=1` rebuilds the image after a change. The guide to the steps and the tabs is `docs/demonstration.md`, and the same pages are in the demonstration under View documentation.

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
applications/                   new business applications for the party matching tests, W24 among them
reference/                      the reference pack (metadata, tables, loader) and parties.json, the party master
schemas/                        payload 0.4, result 0.3, MDM request and response 0.3, party intelligence result 0.1, review decisions 0.1, rule record 0.1
site/                           sources of the method page and the examples viewer, and their build script
docs/                           the engine architecture, the end-to-end run, the demonstration guide and the specification
dist/                           the built pages (made by site/build.py, not kept in version control)
skills/                         instructions for AI agents: case-document-construction and case-data-quality
tools/                          the case builder (tools/builder), renderers, checks, and the party matching tools
```

`documents/` is the only folder a pipeline under evaluation should read, together with `systems/`, the case's `reference/case.json` and the shared reference pack. The `labels/`, `truth/` and `expected/` folders hold the answers.

## Label coordinates

PDF field boxes are in points from the top-left of the page: left, top, right, bottom. Spreadsheet fields carry the sheet and cell. CSV fields carry the row number. Pages of scanned files keep the coordinates of the page before scanning, so a box may be off by a few points where the scan is skewed.

## Rebuilding a case

```
pip install reportlab openpyxl pillow numpy jsonschema
python reference/loader.py reference
python tools/builder/build.py cases/c02-restaurant-group
python tools/coverage_report.py .
python tools/run_checks.py .
python tools/cross_case_check.py cases/c01-summit-roofing cases/c02-restaurant-group
python tools/matching_request.py cases/c03-restaurant-pennsylvania/expected/payload.json full
python tools/matching_request.py --suite
```


The build needs `pdftoppm` (poppler) for scanning effects and `tesseract` for the readability check. A fixed seed makes every rebuild identical.

## Rules every case follows

- Every document reads as an insured or carrier would produce it. No document names the case, carries a watermark, or uses placeholder names.
- Social Security and employer identification numbers fall in ranges that are never issued, so they cannot belong to anyone.
- Every document and system record is printed from the case's true facts, so figures agree wherever they would agree in practice, and differ only where the case says they should.
- Rates and rules come from the shared reference pack, which follows the structure of the licensed rating data. Each value is a public fact, a modelled value or a deliberately edited public fact, as its row records.
- Every expected payload and result validates against the schemas.

## Pushing to GitHub

```
cd premium-audit-cases
git init && git add . && git commit -m "Premium audit cases"
gh repo create anilvenugopal/premium-audit-cases --private --source=. --push
```
