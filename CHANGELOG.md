

### 2026-12-04, demonstration: a rules browser and a reference data browser

Cases rebuilt: none. Result changes: none.

- **Rules.** A rail area with a grid of every rule record (`reference/rules`): search, filters for kind, line, layer, status and where it applies (a filter shows only when a column has more than one value), and a page for each rule. `GET /api/rules` now also returns owner, order, the states and bureau it applies to, whether it is a carrier option, the number of versions and the tables it reads.
- **Reference data.** A rail area with every reference table: a list, and for each table its rows, a search box, filters on the columns that have few values, an as-of date that keeps the rows in force that day, the meaning of each column, and the table's description page. `GET /api/data` and `GET /api/data/{name}` read `reference/data/*.csv` and the schemas beside them on each request. Nothing is copied or stored, and a change to a file shows on the next load. Both areas are visible with Presenter tools off, because neither holds the answer key.
- **From a result to a row.** In an engine result, the reference rows a rule read are links that open the table filtered to those rows. The links to tables and rules inside the rule drawer, which pointed at the old documentation page, now point at the new areas. Old links to a rule or table in Documentation redirect.
- **Documentation.** It now holds the pages only, with links to the two new areas.

### 2026-12-04, case W34: a Georgia landscaper on an 18 month policy

Cases rebuilt: W34 (new). Result changes: none to the other cases. W34: final premium 15,109.80 (10,271.60 and 4,838.20 for the two units), deposit 12,345.94, additional premium 2,763.86, outcome complete with additional premium.

Dogwood Lawn & Landscape, Inc. (Tucker, classes 0042 and 8810) has a policy from 1 March 2025 to 1 September 2026, longer than one year and 16 days. The rule `LONG-TERM-POLICY-UNITS` splits it into units of 12 months and says each is rated as its own policy at the rates of its first day. Georgia's rates change every 1 March, so the two units use two editions.

Changes this needed:
- **Reference pack.** Georgia class 0042 and its rates for both editions.
- **Payload.** `policy.long_term` (already in schema 0.4) is filled from the policy system, and the pay entries are cut where a unit begins.
- **The premium chain.** For a policy with units, the premium of an exposure is the sum of the premiums of its units. Each unit takes its share of the exposure (the estimate by the days of each unit, and the audited exposure of a class by the pay of the checks in each unit), runs the whole chain with the table dates, the experience modification, the discount, the expense constant and the minimum of its own first day, and the premiums add up. A finding's premium change uses the same shares, so the findings still explain the premium. The audit's rule trace shows the chain once for each unit.
- **Result.** `policy_units` (new, schema 0.3) lists the units, and each premium step carries an optional `unit` number.

### 2026-12-04, demonstration: Documentation holds documentation only

Cases rebuilt: none. Result changes: none.

- **Broken links.** The pages "Rule records" and "The expression language of a rule" had slugs that began with `rule-`, so the page treated them as the record of a rule with that name and showed nothing. The guides now have their own slugs and an area, and `GET /api/pages` returns the area of each page (`docs`, `rules` or `data`). A test checks that no page slug looks like a rule or a table.
- **Guides sit with what they describe.** The two rule guides are tabs beside the rules grid (`#/rules?view=records` and `#/rules?view=expressions`). The reference pack guide is a tab beside the list of tables (`#/data?view=pack`). Links between guides, and from them to tables, go to those places.
- **Duplicates removed.** The guide "The reference tables" listed the tables, their rows and the rules that read them. The list of tables now has that last column, "Read by rules", and the guide is gone. The Rules and Reference data lists no longer appear again as trees in Documentation.
- **Specification.** The release 2 specification is no longer served by the demonstration. The file stays in `docs/`.
- **Documentation.** It now lists four pages: the demonstration guide, how the engine works, the end-to-end run and the coverage of the rules.
