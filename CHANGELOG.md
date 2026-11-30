# Change log

Each entry gives the date, the work package, the cases rebuilt, and each result change with the old and new premium. Release 2 follows `docs/premium-audit-enhancement-spec.md`. Every comparison uses `baseline/release-1/`.

## Release 2

### 2026-11-30, work package 0: baseline and branch

Cases rebuilt: none.

Result changes: none.

- Created branch `release-2` from `master` at commit 9cea6ff.
- Ran `python tools/run_checks.py .`, `python tools/cross_case_check.py cases/c*` and `python tools/matching_request.py --suite`. All three passed. The suite rebuild left every file unchanged.
- Validated all 72 MDM requests, MDM responses and party intelligence results (24 cases, with the W24 application) against `schemas/mdm.request.v0.3`, `schemas/mdm.response.v0.3` and `schemas/party_intelligence.result.v0.1`. No errors.
- Copied the 24 expected result files to `baseline/release-1/`, keeping each case's path: 23 audits, with W19 twice (`expected/result.json` and `expected/first/result.json`). Each copy is byte-identical to its source.
