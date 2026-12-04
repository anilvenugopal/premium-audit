

### 2026-12-04, demonstration: a rules browser and a reference data browser

Cases rebuilt: none. Result changes: none.

- **Rules.** A rail area with a grid of every rule record (`reference/rules`): search, filters for kind, line, layer, status and where it applies (a filter shows only when a column has more than one value), and a page for each rule. `GET /api/rules` now also returns owner, order, the states and bureau it applies to, whether it is a carrier option, the number of versions and the tables it reads.
- **Reference data.** A rail area with every reference table: a list, and for each table its rows, a search box, filters on the columns that have few values, an as-of date that keeps the rows in force that day, the meaning of each column, and the table's description page. `GET /api/data` and `GET /api/data/{name}` read `reference/data/*.csv` and the schemas beside them on each request. Nothing is copied or stored, and a change to a file shows on the next load. Both areas are visible with Presenter tools off, because neither holds the answer key.
- **From a result to a row.** In an engine result, the reference rows a rule read are links that open the table filtered to those rows. The links to tables and rules inside the rule drawer, which pointed at the old documentation page, now point at the new areas. Old links to a rule or table in Documentation redirect.
- **Documentation.** It now holds the pages only, with links to the two new areas.
