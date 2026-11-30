# Reference pack

Rates, rules and values the premium audit evaluation reads, for every state, class and rule the case suite uses. Tables, column names, code values and effective date ranges follow the published structure of the licensed rating data. Figures are approximations set near published levels. A carrier's licensed data loads into the same tables without code changes.

## Metadata

`metadata/dataset.json` lists the tables, provenance values, effective date bases and the lookup rule. Each file in `metadata/tables/` describes one table: file, grain, key, effective dating, and every column with its type, code list and unit. `metadata/code_lists/` holds every closed list. `loader.py` reads only the metadata to load, type and validate the tables, and answers effective-dated lookups.

- `python reference/loader.py reference` validates the pack.
- `python tools/coverage_report.py .` checks every lookup each case in `cases/requirements.json` will make, and writes `reference/COVERAGE.md`.
- `python tools/build_reference_pack.py reference` rebuilds the pack. The build is deterministic.

## Tables

| Table | Holds |
| --- | --- |
| jurisdictions | Every state and DC: rating organization, market type, pricing type, filing cycle date, build phase |
| class_codes | Classifications by state: phraseology, premium basis, industry group, hazard group, standard exception status, federal designation |
| loss_costs | Bureau loss costs, pure premiums or rates, with precision, footnote flags and experience rating values |
| state_misc_values | Terrorism and catastrophe advisory loss costs, longshore percentage and factor, payroll caps, employer assessment factor |
| deductible_ler | Loss elimination ratios by deductible and hazard group |
| officer_limits | Officer, partner and sole proprietor payroll, weekly or annual as each state publishes |
| payroll_rules | Overtime, tips, service charges and salary deferrals by state |
| subcontractor_minimums | Rule 2-H minimum shares by type of work |
| carrier_rating_values | Loss cost multiplier or rate deviation, rounding, expense constant, minimum premium, stop gap rate, general liability multiplier |
| premium_discount | Type A and Type B tables by carrier and state |
| premium_algorithm | Rating steps with statistical codes |
| statistical_codes | Premium item codes |
| noncompliance | Audit noncompliance charge |
| audit_requirements | State audit timing and method requirements |
| retro_tax_multipliers | Retrospective rating tax multipliers |
| code_crosswalk | Class code correspondence between bureaus |
| gl_classes | General liability classes, premium basis, unit, products rating |
| gl_basis_definitions | What each general liability premium basis includes and excludes |
| gl_loss_costs | General liability premises and operations, and products and completed operations loss costs |
| gl_carrier_rules | Carrier general liability audit rules |

## Conventions from the published sources

- **Pricing type.** Most states publish advisory loss costs. California, Michigan and Minnesota publish pure premiums. New Jersey, Wisconsin, Massachusetts and Florida publish rates. A carrier rate is the bureau value times the carrier's loss cost multiplier, or the bureau rate times one plus the carrier's deviation in a rate state.
- **Precision.** NCCI files loss costs, rates and expected loss rates to three decimals for filings effective on and after 1 January 2026, and two before. Pennsylvania, New Jersey and Wisconsin moved to three decimals with their 2026 editions.
- **Filing cycles.** Each state's editions run from its cycle date. Examples: Georgia, Alabama, Mississippi and Tennessee on 1 March; Louisiana on 1 May; Texas on 1 July; Virginia and North Carolina on 1 April; California on 1 September; New York and Wisconsin on 1 October. Tennessee also took a mid-year change on 1 October 2026. Massachusetts's July 2024 rates remain in force.
- **Class codes.** Codes are four-character text with leading zeros kept. Pennsylvania displays its three-digit codes with a leading zero, for example 0953, and its temporary staffing codes are the direct employment code plus 2000.
- **Experience rating values.** NCCI states carry an expected loss rate and discount ratio. Pennsylvania and Delaware carry expected loss factors A-1 to A-3.
- **Footnote flags.** F (longshore included), M (admiralty or FELA), N (ratable and non-ratable pair), P (per capita), and an asterisk for a code-specific note. A class shown with a dash is marked not published.
- **Carrier values.** In loss cost states the expense constant, minimum premium and premium discount are carrier-filed values.
- **General liability.** Classes are five-digit ISO codes with one premium basis each. Gross sales exclude sales and excise taxes, credits for returned merchandise, finance charges, freight charges, and royalties that are not product sales. Intercompany sales are excluded by carrier rule.

## Provenance, dates and confirmation

| Column | Values |
| --- | --- |
| provenance | public_fact: from a named public source. approximation: a figure set near published levels |
| effective_date_basis | actual: the date stated in the source. filing_cycle: the state's cycle date. coverage_start: the rule predates the pack, which covers editions from 1 January 2024 |
| confirm | true where a code, wording, hazard group, rule or unit still needs checking against the licensed source. `COVERAGE.md` lists every such row |

## Carriers

Four carriers write the case suite: Peachstate Mutual Insurance Company (Georgia, Tennessee, Alabama, Mississippi, Florida, Virginia), Prairie Shield Casualty Company (Illinois, Missouri, Wisconsin, Michigan, Minnesota, Indiana, Oklahoma, Texas, Louisiana), Allegheny Atlantic Insurance Company (Pennsylvania, New Jersey, New York, Massachusetts, North Carolina) and Pacific Crest Indemnity Company (California, Oregon, Arizona, and stop gap in Washington).

## Loading licensed data

An adapter reads the licensed files into the same tables and marks the rows with provenance `licensed`, added to `code_lists/provenance.json`. Cases and rules need no change.
