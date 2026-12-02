# Rule sets

A rule set is a numbered release of the whole catalogue: every rule record and decision table in `reference/rules/` and every table in `reference/data/`, as of one commit. Each release is recorded here with its content hash, its date and its approver. Every result names the rule set that produced it, so an audit rerun later can name an older rule set and get the same result.

The content hash is the SHA-256 of every record, decision table and reference table, each with its path. This file, the explanations in `EXPRESSIONS.md` and `CUSTOM.md`, and the primer extract are not part of it. A result built from a catalogue whose hash is not listed here carries the id `RS-UNPUBLISHED`.

| Rule set | Content hash | Date | Approver | Status |
| --- | --- | --- | --- | --- |
| RS-R2-0001 | sha256:40f466a5b56d462b746a83452361248938ece9e371940a4100f6b2a3ba42c30b | 2026-12-01 | none yet | draft |
| RS-R2-0002 | sha256:90df233343411d8c82eba080b9f06eb22fc6deae42dfd8e84e4871cfdc0da3f8 | 2026-12-01 | none yet | draft |
| RS-R2-0003 | sha256:4770d7bbc41f5560824603b3945cf017fa4be3b0249c8a4dac1d961bd6d5b2b3 | 2026-12-01 | none yet | draft |
| RS-R2-0004 | sha256:cea0b48151403b3876f3edf04825fa9b1ff4bfbe82e2875620fb2a796e7828be | 2026-12-02 | none yet | draft |
| RS-R2-0005 | sha256:d80ec48ab3e05a08b797762d0af194e8e0d823a5c331cd5ddbf599805385471e | 2026-12-02 | none yet | draft |

RS-R2-0002 adds the reference tables of release 2 work package 4 and changes the noncompliance table. Every record in these releases has the status `draft`: its authority is cited, and the licensed manuals it rests on are not yet confirmed. A rule set moves to published when its records are approved by their owners.

RS-R2-0003 changes no rate and no result. It rewrites every rule record in canonical form with a comment above each field and a function field,. The content hash changed because the record files changed.

RS-R2-0004 changes the reference tables only. It loads the Pennsylvania wage credit bands, the employers liability increased limits for three limit combinations, the North Carolina waiver of subrogation charge, the Texas telecommuter rule from 1 July 2026, and test values marked design_decision for the Florida waiver, the Louisiana and Oregon limits, and the New Jersey and New York credit bands. It changes the North Carolina noncompliance charge from a multiple of payroll to a multiple of premium. No case reads these rows yet, so no result changes.

RS-R2-0005 adds the seven payroll rules of work package 5, batch A (payroll component treatment, overtime exclusion, expense allowance, officer edge cases, non-payroll basis, New York payroll limitation and code 8871 for telecommuters). It also loads the state payroll exceptions of research item A10 and the dates before which Texas and Wisconsin do not use code 8871. No case gives these rules their facts yet, so no result changes.
