### 2026-12-17, repository: license changed to Apache 2.0

Cases rebuilt: none. Result changes: none.

- `LICENSE` now holds the Apache License, Version 2.0, in place of the GNU Affero General Public License version 3. Copies already distributed stay under the license they were distributed with.
- `NOTICE` holds the attribution that the license requires a redistribution to keep.
- `CITATION.cff` gives the citation for the work.
- The README license section names the new license and the limit of what it covers.

### 2026-12-05, repository: license

Cases rebuilt: none. Result changes: none.

- `LICENSE` holds the GNU Affero General Public License version 3, the same text and copyright line as the agent-harness repository. The README names it.

### 2026-12-05, docs: the project documentation as one HTML file

Cases rebuilt: none. Result changes: none.

- `docs/premium-audit-documentation.html` holds the audit method, the working of the engine with its ten figures, the end-to-end run, the coverage of the rules, the demonstration guide and a catalog of the 35 audit cases and the application. It is one file with its styles and figures inside, and opens in any browser.
- The file is a snapshot of the demonstration's pages and of each case guide and expected files on 5 December 2026. It does not update when they change.
- The links in the file point to sections of the file. The interactive parts of the demonstration, such as the live rule view and the step controls, are left out.



### 2026-12-05, demonstration: Help is one page, opened from the top bar

Cases rebuilt: none. Result changes: none.

- The Documentation item is gone from the rail. A help icon at the top right of every page opens `#/help`.
- Help is one page of four sections: Working of the engine, End-to-end run on every case, Coverage of the rules in the manual and Running this demonstration. The left panel lists the sections. The section in view opens to show its headings, and scrolling keeps the panel, the crumbs and the address in step.
- The old addresses `#/docs` and `#/docs/<page>` lead to the matching section. Links between documents lead to the sections too.
- The first section is the engine page drawn from script. The other three are the Markdown files, read from the files, with their headings lowered one level and their ids prefixed by the section.
- The files `docs/engine-architecture.md` and `docs/demonstration.md` are retitled to match the section names. The guides of the rules and of the reference data keep their own areas.
- `tests/demo/ui_check.mjs` checks the four sections, the top bar icon, the missing rail item and the old address.

### 2026-12-05, demonstration: the page "How the audit engine works" is rebuilt

Cases rebuilt: none. Result changes: none.

- The page is drawn from script (`js/engine_doc.js`, `js/engine_draw.js`, `css/engine_doc.css`) with inline figures that follow the light and dark themes. Each figure can be enlarged.
- A table of terms defines every project term at first use, with a real example: payload, value envelope, rule record, stage, version, selection date, applies_when, when_missing, depends_on, sequence, rule set profile, finding, check, rule id prefixes (PS-, CHK-, OUT-, F, RV-), review item, auditor decision, override, trace and answer key.
- The rule set profile is described as four on or off switches for optional rules, each named with its rule. It was described before as choices between two readings, which was wrong.
- A section on review items and auditor decisions says what an item is, where the three kinds come from (RV-DATE-, RV-CONFLICT- and rule items), who answers (a person in the role the item names, through the Review tab or the case's `hitl.json`), what a decision record holds, what each of the three decisions does, and that decisions are applied in memory on a second run.
- A worked example follows the New York weekly pay cap from the payload to the premium. A live view loads any rule record, its versions and its tables from the API and highlights the version and row chosen for a date.
- Ten figures: context, solution schematic (each box opens to a detail panel), a sequence of one run, a flow for one rule, a sequence for a rule that cannot conclude, the states of a review item, a class diagram, the premium chain, the key route against the engine route, and the matching steps.
- "Limits of the engine" is a table of seven limits, each with what it means, what the engine does today and what would have to be built. It states that the answer key plays no part in producing a result.
- `docs/engine-architecture.md` stays as the plain text version, with a diagram, sentence-case headings that name their subject and no bold lead-ins.

### 2026-12-04, demonstration: Documentation holds documentation only

Cases rebuilt: none. Result changes: none.

- **Broken links.** The pages "Rule records" and "The expression language of a rule" had slugs that began with `rule-`, so the page treated them as the record of a rule with that name and showed nothing. The guides now have their own slugs and an area, and `GET /api/pages` returns the area of each page (`docs`, `rules` or `data`). A test checks that no page slug looks like a rule or a table.
- **Guides sit with what they describe.** The two rule guides are tabs beside the rules grid (`#/rules?view=records` and `#/rules?view=expressions`). The reference pack guide is a tab beside the list of tables (`#/data?view=pack`). Links between guides, and from them to tables, go to those places.
- **Duplicates removed.** The guide "The reference tables" listed the tables, their rows and the rules that read them. The list of tables now has that last column, "Read by rules", and the guide is gone. The Rules and Reference data lists no longer appear again as trees in Documentation.
- **Specification.** The release 2 specification is no longer served by the demonstration. The file stays in `docs/`.
- **Documentation.** It now lists four pages: the demonstration guide, how the engine works, the end-to-end run and the coverage of the rules.
- **Definitions.** The field guide has an entry for `jobsites[].project_type`, so every kind of value in the payloads still has a definition.

### 2026-12-04, work package 7 complete: cases W25 to W36

The twelve new cases are built: W25, W26, W27, W28, W29, W30, W31, W32, W33, W34, W35 and W36. The suite has 34 audits and one application. Each case passes the quality, provenance and document checks, the engine equals the key on each, and the pipeline's matching files equal the key's. The project documents give the new counts.
