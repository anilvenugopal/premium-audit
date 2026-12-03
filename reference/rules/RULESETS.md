# Rule sets

A rule set is a numbered release of the whole catalogue: every rule record and decision table in `reference/rules/` and every table in `reference/data/`, as of one commit. Each release is recorded here with its content hash, its date and its approver. Every result names the rule set that produced it, so an audit rerun later can name an older rule set and get the same result.

The content hash is the SHA-256 of every record, decision table and reference table, each with its path. This file, the explanations in `EXPRESSIONS.md` and `CUSTOM.md`, and the primer extract are not part of it. A result built from a catalogue whose hash is not listed here carries the id `RS-UNPUBLISHED`.

| Rule set | Content hash | Date | Approver | Status |
| --- | --- | --- | --- | --- |
| RS-R2-0001 | sha256:40f466a5b56d462b746a83452361248938ece9e371940a4100f6b2a3ba42c30b | 2026-12-01 | none yet | draft |
| RS-R2-0002 | sha256:90df233343411d8c82eba080b9f06eb22fc6deae42dfd8e84e4871cfdc0da3f8 | 2026-12-01 | none yet | draft |
| RS-R2-0003 | sha256:4770d7bbc41f5560824603b3945cf017fa4be3b0249c8a4dac1d961bd6d5b2b3 | 2026-12-01 | none yet | draft |
| RS-R2-0004 | sha256:cea0b48151403b3876f3edf04825fa9b1ff4bfbe82e2875620fb2a796e7828be | 2026-12-02 | none yet | draft |
| RS-R2-0005 | sha256:264d447e4c00bc2b2bdca284e7a523a1fe10d14de11841bf8160033374c73502 | 2026-12-02 | none yet | draft |
| RS-R2-0006 | sha256:d7e993a7f12c2c1c9e71de9b03dc31c44be0b107755639c79d8f342e68df8b08 | 2026-12-02 | none yet | draft |
| RS-R2-0007 | sha256:e78f5b980d2b3eac5f54e811e13b7449b81bec15b4122401167d71d72faeeb49 | 2026-12-02 | none yet | draft |
| RS-R2-0008 | sha256:3b775b28946b2de2e522d8fed957855090c310e3e1caebb1173f3dc759b1b1c3 | 2026-12-02 | none yet | draft |
| RS-R2-0009 | sha256:0711c7d38b60a0d771de2904f75970ba59a41f6249a29c2d349dadc1e03696bc | 2026-12-02 | none yet | draft |
| RS-R2-0010 | sha256:2df90d8396804534c0522ec9e8234c9672a5f68244d5a04ed0a2f4b839d02721 | 2026-12-02 | none yet | draft |
| RS-R2-0011 | sha256:75edbe2cf573dde9fc01d871ec080f084570ac568becdb4daacf087db33b6fa8 | 2026-12-02 | none yet | draft |
| RS-R2-0012 | sha256:9112c683d5d87fe5828c4b571c322a79c1dbc0680cff220fd2115f6673755439 | 2026-12-02 | none yet | draft |
| RS-R2-0013 | sha256:1d95719e6a22481b613e233494cc9dcb151d6a042e2c4cfd217e36190781f9db | 2026-12-02 | none yet | draft |
| RS-R2-0014 | sha256:c78ef354681339b0be8b0f8138f2fe983b013bf5c1bf6ff837ff2be111797543 | 2026-12-02 | none yet | draft |
| RS-R2-0015 | sha256:444b450f174aa6734af532eac39a766b162cbd12cb729c522ad947ad0d98183e | 2026-12-02 | none yet | draft |
| RS-R2-0016 | sha256:9d7b1fd05948b1b4d0e56ef4164ea424df752b9d5a0793eaa77a4c3f1f5c0604 | 2026-12-02 | none yet | draft |
| RS-R2-0017 | sha256:2f9aebaef637fc136e700259232ce5b8166263d39e4535e5c09ab01095c20fdb | 2026-12-03 | none yet | draft |
| RS-R2-0018 | sha256:f9c327b95813e2b26c3d16a7068a7d1a214dfaab1d1977e160b758197430259a | 2026-12-03 | none yet | draft |
| RS-R2-0019 | sha256:b383991cace1eee536bf4eef5f3e42267c8b975b5cd35945b16add54be37eb06 | 2026-12-03 | none yet | draft |
| RS-R2-0020 | sha256:c0da524d3aaca83142e801cd637217aaa102df1870920dc0bc776bcd2acdd44a | 2026-12-03 | none yet | draft |
| RS-R2-0021 | sha256:be4f3fd92bf3432980087b3bf4ee6f9065ab3054dec223f50e0f97ba15c4cf1f | 2026-12-03 | none yet | draft |
| RS-R2-0022 | sha256:b08c6b69aef16d4475ec21bd876550f68e657c806f3af615fbe8fa3179d63d94 | 2026-12-03 | none yet | draft |
| RS-R2-0023 | sha256:38851b4293a0f9a0c2dd426ecd4f150ebb29a85a333759b01a9d839cf5019fa8 | 2026-12-03 | none yet | draft |
| RS-R2-0024 | sha256:fb35e6099565ab94c69f82133fba85b3d677c60d73f8d65d7c091df31614c437 | 2026-12-03 | none yet | draft |
| RS-R2-0025 | sha256:a56a282ab169d6d3e1a38e463786528b5491699b88c6dadcafda6c7bbf74494d | 2026-12-03 | none yet | draft |
| RS-R2-0026 | sha256:f1d33055cde16284232904d80c6d997cf3dab48dd274188307c68ade5abd46bc | 2026-12-03 | none yet | draft |

RS-R2-0002 adds the reference tables of release 2 work package 4 and changes the noncompliance table. Every record in these releases has the status `draft`: its authority is cited, and the licensed manuals it rests on are not yet confirmed. A rule set moves to published when its records are approved by their owners.

RS-R2-0003 changes no rate and no result. It rewrites every rule record in canonical form with a comment above each field and a function field,. The content hash changed because the record files changed.

RS-R2-0004 changes the reference tables only. It loads the Pennsylvania wage credit bands, the employers liability increased limits for three limit combinations, the North Carolina waiver of subrogation charge, the Texas telecommuter rule from 1 July 2026, and test values marked design_decision for the Florida waiver, the Louisiana and Oregon limits, and the New Jersey and New York credit bands. It changes the North Carolina noncompliance charge from a multiple of payroll to a multiple of premium. No case reads these rows yet, so no result changes.

RS-R2-0005 adds the seven payroll rules of work package 5, batch A (payroll component treatment, overtime exclusion, expense allowance, officer edge cases, non-payroll basis, New York payroll limitation and code 8871 for telecommuters). It also loads the state payroll exceptions of research item A10 and the dates before which Texas and Wisconsin do not use code 8871. No case gives these rules their facts yet, so no result changes.

RS-R2-0006 adds the fourteen classification rules of work package 5, batch B, and the table disease_loadings. It adds rows to classification_rules (the re-audit look-back, the request window for all states, the count of conditions for a second basic class, and a test value for the scope of interchange of labor). No case gives these rules their facts yet, so no result changes.

RS-R2-0007 adds the eleven charge, credit and bureau rules of work package 5, batch C, and a row in classification_rules that makes Delaware a Pennsylvania variant. No case gives these rules their facts yet, so no result changes.

RS-R2-0008 adds the fourteen audit process rules of work package 5, batch D. It adds three date rules (the audit period tolerance, the long-term policy threshold and the date from which NCCI policies have no anniversary rating date), three rule parameters (the Form 940 and 943 tolerance, and the divisor for vehicles under contract), and it changes the value column of date_rules from integer to string so that it can hold a date. The answer key now runs the collectability stage. No case gives these rules their facts yet, so no result changes.

RS-R2-0009 adds the four general liability rules of work package 5, batch E. It loads the Rule 24 gross sales items and the area, admissions and total cost definitions from the report of 29 November 2026, adds a base column to gl_sales_items, adds two test classes to gl_classes (one rated by area and one by admissions), adds the table gl_coverage_charges with test values, and adds rule parameters for the area exclusion percentage and the flat amounts of general liability payroll. No case gives these rules their facts yet, so no result changes.

RS-R2-0010 changes one rule, PAYROLL-COMPONENT-TREATMENT: it now adds a pay component that the table includes and the payroll records leave out, as well as removing one the table excludes. No case changes.

RS-R2-0011 adds the finding rule F8-COMPONENT, which reports a pay component the audit removed from payroll or added to it. Case W13 is the first to use it.

RS-R2-0012 adds class 5403, carpentry NOC, to the Georgia class table and the Georgia loss costs (an approximation, to confirm against the bureau filing). Case W14 is the first to use it.

RS-R2-0013 puts the rules INCREASED-LIMITS-CHARGE and WAIVER-OF-SUBROGATION-CHARGE in the premium chain, between the experience modification and the standard premium. A policy gets a charge only when its record holds the limits or the waiver endorsement. Case W21 is the first to use it.

RS-R2-0014 adds class 5437, carpentry for cabinet work and interior trim, to the Florida class table and the Florida rates (an approximation, to confirm against the bureau filing). Case W12 is the first to use it.

RS-R2-0015 puts the rule ADD-CLASS-OR-STATE-AT-AUDIT behind the finding F10-STATE: the finding reports the states the rule held. The record of F10-STATE now depends on the rule. No result changes. Case W6 is the first to run it.

RS-R2-0016 adds a test class, 99010 (a day care an employer runs for its employees), to the Virginia class table and rates. The values are design decisions of the project, because the bureau class could not be confirmed. Case W9 is the first to use it.

RS-R2-0017 lets the rule RETURN-PREMIUM-TIMING apply to general liability audits as well as workers compensation, and adds two test rows to the audit clock table, for Pennsylvania and North Carolina, because the deadlines of those states were not found. Cases W3 and W16 are the first to run the rule.

RS-R2-0018 makes every completed workers compensation audit run the rule STATISTICAL-REPORT, so each result holds a first unit statistical report. A revised audit gives a correction report. No premium, outcome or finding changes.

RS-R2-0019 lets a case run the rule CLASSIFICATION-CORRECTION-TIMING. A reclassification that raises premium and is found in the last 90 days of the term, or after it, applies only to the renewal policy, so the audit keeps this term in the class the insured reported. Case W18 is the first to run it.

RS-R2-0020 lets a case run the rule PRINCIPAL-BUSINESS. It reads the audited payroll and the payroll held for an entity the policy does not name. Case W2 is the first to run it. No result changes except the trace.

RS-R2-0021 lets a case run the rule MULTIPLE-BASIC-CLASSES for its insured subcontractors. An insured subcontractor is classed by its own work, so the rule moves nothing. Case W1 is the first to run it. No result changes except the trace.

RS-R2-0022 makes a policy that lists several states carry the highest expense constant of its states (the rule EXPENSE-CONSTANT-POLICY, which now runs before PS-EXPENSE-CONSTANT). It adds a test expense constant of 175 for Oklahoma. Case W15 changes by 15.00. Case W6 changes only in the state shown on its expense constant step.

RS-R2-0023 lets the rule MERCANTILE-CLASSIFICATION classify a store with no majority merchandise as a store not otherwise classified. Case W14 is the first to run it. No result changes except the trace.

RS-R2-0024 puts the schedule credit set at inception in the premium chain, after the experience modification, and lets a case run the rule VEHICLES-UNDER-CONTRACT. Case W15 has a schedule credit of 5 percent and an outside hauler with no coverage shown. W15 final premium 28,429.92 to 27,386.47.

RS-R2-0025 only changes the wording of the rule CLASSIFICATION-CORRECTION-TIMING and of its table, to say that the rule is a possible reading of Rule 1-F, that it is not confirmed for a class error found at a final audit, and that only case W18 applies it. No result changes except the rule set id.

RS-R2-0026 adds class 7380, drivers, to the Missouri class table and loss costs (approximations to confirm against the bureau filing), so a driver's short job in a state that Item 3C lists can be rated. Case W15 is the first to use it. The rule for additions at audit now runs, with its trace, for a state that Item 3C lists and the payroll shows.
