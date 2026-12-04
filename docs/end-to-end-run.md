# End-to-end run on the 24 inputs

This page records a run of the whole pipeline on the 23 audits (W1 to W23) and the new business application (W24), from each payload to the party intelligence result. No expected answer is read by any step. Each step writes its result in the `engine` folder of the item, and the result is then compared with the file that the answer key makes.

To repeat the run, use `python tools/run_pipeline.py --table`. It runs the audit engine on each case first. With `--reuse-audit` it reuses the audit results already written and runs only the matching steps. The comparison with the key is part of `python tools/run_checks.py .` and of the tests.

## What each step reads

| Step | Reads | Writes |
| --- | --- | --- |
| Audit | The payload and the reference pack. Nothing else in the case folder, which a guard enforces | `engine/result.json` |
| MDM request | The payload and the matches the carrier already holds from earlier items | `engine/mdm_request.json` |
| MDM response | The request and the party master. Of each group of related parties in the master it reads the members only | `engine/mdm_response.json` |
| Party intelligence | The request, the response, the audit result of the first step and the flags raised before. It opens no file, which a guard enforces | `engine/party_intelligence.json` |

The audit sets the premium. The matching steps never change it.

The party master also stores, with each group of related parties, the pattern, the action, the reason and the history of events that the group should raise. Those are the expected answers of party intelligence. Only the answer key reads them. Party intelligence decides each pattern from the relationships and dated facts in the response, the roles in the request, the trigger of the request and the outcome of the audit. The tests show this in two ways. The response does not change when every stored pattern is overwritten. A change to one fact in the master, the ownership of W13's subsidiary, changes the pattern from holding company to officer network.

## Result on 3 December 2026

| Item | Final premium, key | Final premium, engine | Outcome from the engine | Parties in request | Found by MDM | Patterns found | Open differences | Accepted differences |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | 65,023.42 | 65,023.42 | complete_additional_premium | 8 | 1 | family_enterprise (aggregate_exposure_for_underwriting); officer_network (none) | 0 | 0 |
| W2 | 7,837.10 | 7,837.10 | complete_auditor_review | 2 | 1 | family_enterprise (aggregate_exposure_for_underwriting); holding_company (none) | 0 | 0 |
| W3 | 13,154.69 | 13,154.69 | complete_return_premium | 3 | 1 | family_enterprise (aggregate_exposure_for_underwriting) again; holding_company (none) again | 0 | 0 |
| W4 | 51,364.63 | 51,364.63 | complete_additional_premium | 1 | 0 | none | 0 | 2 |
| W5 | 36,563.65 | 36,563.65 | complete_additional_premium | 8 | 0 | undeclared_affiliation (hold_for_auditor) | 0 | 0 |
| W6 | 29,719.01 | 29,719.01 | complete_auditor_review | 4 | 0 | none | 0 | 0 |
| W7 | 2,543.88 | 2,543.88 | incomplete_records_requested | 1 | 0 | none | 0 | 2 |
| W8 | 5,649.60 | 5,649.60 | non_compliant | 1 | 1 | successor_evasion (refer_underwriting) | 0 | 0 |
| W9 | 2,569.68 | 2,569.68 | complete_no_material_change | 2 | 1 | successor_evasion (hold_for_auditor) | 0 | 0 |
| W10 | 37,349.73 | 37,349.73 | complete_auditor_review | 2 | 0 | none | 0 | 0 |
| W11 | 59,903.95 | 59,903.95 | complete_auditor_review | 1 | 0 | none | 0 | 0 |
| W12 | 35,021.48 | 35,021.48 | complete_additional_premium | 1 | 0 | none | 0 | 0 |
| W13 | 15,708.62 | 15,715.44 | complete_auditor_review | 2 | 0 | holding_company (none) | 0 | 13 |
| W14 | 8,566.28 | 8,566.28 | complete_additional_premium | 1 | 2 | family_enterprise (aggregate_exposure_for_underwriting) again; officer_network (none) again | 0 | 0 |
| W15 | 28,787.73 | 28,787.73 | complete_additional_premium | 1 | 0 | none | 0 | 0 |
| W16 | 9,325.86 | 9,325.86 | complete_return_premium | 2 | 0 | holding_company (none) | 0 | 0 |
| W17 | 9,832.51 | 9,832.51 | complete_auditor_review | 1 | 1 | none | 0 | 0 |
| W18 | 3,777.00 | 3,777.00 | complete_auditor_review | 1 | 0 | none | 0 | 6 |
| W19 | 15,228.62 | 15,228.62 | complete_no_material_change | 2 | 0 | none | 0 | 0 |
| W20 | 4,856.04 | 4,856.04 | complete_additional_premium | 1 | 0 | none | 0 | 0 |
| W21 | 21,890.97 | 21,890.97 | complete_additional_premium | 1 | 0 | none | 0 | 0 |
| W22 | 7,826.58 | 7,826.58 | complete_additional_premium | 9 | 0 | none | 0 | 0 |
| W23 | 3,060.76 | 3,060.76 | complete_auditor_review | 2 | 0 | none | 0 | 0 |
| W24 | no audit | no audit | application | 1 | 1 | successor_evasion (refer_underwriting) again | 0 | 0 |

All 24 items have no open difference. The premium, outcome, findings, checks and review items of each audit equal the key's, except for the accepted differences below. The MDM request and the MDM response equal the key's for every item. Each pattern, its parties, severity, action and chain of events equals the key's, and so does whether it was raised before.

## Differences that remain

| Item | Difference | Reason |
| --- | --- | --- |
| W4 | The key asks for a payroll register that shows overtime by employee. The engine does not. The completeness check follows | The register prints the overtime of two apprentices inside their regular hours. The payload keeps hours as totals of a run of checks, so the engine cannot see that single checks exceed a pay period |
| W7 | The key audits the full year. The engine holds exposure at the estimate and premium at the deposit | The Q3 and Q4 sales tax returns were never sent, so the payload does not hold them |
| W13 | Final premium 15,715.44 in the engine and 15,708.62 in the key | The acquired company's second quarter comes as a quarterly summary with no check dates. The engine splits it at the endorsement date by days, as decided. The key splits it by the check dates of its own record |
| W18 | The engine raises a review item for the two field technicians and the outcome becomes an auditor review. The key has a finding in class 5191 and a return premium. Party intelligence reads the engine's outcome | No rule maps the technicians' duties to class 5191 from the facts in the payload, so the engine asks an auditor, as decided |

## What is not automatic

- The payload is the input. The builder writes it from the case record, and documents are not read by any step here. A step that reads the documents and fills the payload is not built.
- The matching service is a program over a data file, the party master. It stands in for a master data service and for the registries it searches.
- A person's decisions are played by a script. The answer sheets of seven cases (`hitl.json`) play the auditor on review items. A rule plays the decision on a flag raised before: a high severity flag is confirmed and any other is noted. Neither adds a fact.
- Four cases carry a profile file (`profile.json`). It names the carrier's choice of rule where two readings are allowed: the principal business test (W2), the refund deadline (W3 and W16) and the timing of classification corrections (W18). The result header records the profile.
- The rule records for division of payroll and for the standard exception are drafts. The manual text they rest on needs licensed confirmation.
- The engine does not run the dual wage check. Two rules run in the key and not in the engine because the payload lacks the fact they need: the class of each insured subcontractor's own work (W1) and the activity an employer describes for a class (W10). Neither changes a result. The comparison lists them as accepted differences, with the engine-only classification rules of W1, W4 and W18.
