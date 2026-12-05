

### 2026-12-05, demonstration: the page "How the audit engine works" is rebuilt

Cases rebuilt: none. Result changes: none.

- The page is now drawn from script (`js/engine_doc.js`, `js/engine_draw.js`, `css/engine_doc.css`) with inline figures that follow the light and dark themes. Each figure can be enlarged.
- It holds ten figures: the context of the engine, the solution schematic (each box opens to show where it lives, what it reads and writes), a sequence of one run, a flow for one rule, a sequence for a rule that cannot conclude, the states of a review item, a class diagram, the premium chain, the key route against the engine route, and the matching steps.
- A live view loads a real rule record, its versions and its reference tables from the API, and shows the version and table row the engine would pick for a policy effective on a date the reader enters.
- A table lists where each behaviour is configured and which parts are code.
- `docs/engine-architecture.md` stays as the plain text version for readers of the repository, with a diagram and sentence-case headings that name their subject.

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
