# Expression language of rule records

Conditions in `applies_when`, decision tables and formulas use one small language. `tools/builder/expr.py` parses and evaluates it. The parser refuses anything outside this list, so a record can never run arbitrary code.

| Part | Allowed |
| --- | --- |
| Values | Payload paths and parameter columns, written as names joined by dots. Literals of type decimal (`2.5`), integer (`3`), date (`2025-01-01`), string (`'text'`) and boolean (`true`, `false`) |
| Operators | `+ - * /`, the comparisons `< <= > >= == !=`, `and`, `or`, `not`, `in` |
| Lists | `[1, 2, 3]` or `['GA', 'TN']`, with commas between items, for use with `in` |
| Functions | `min`, `max`, `sum`, `round`, `days_between`, `weeks_between`, `prorate`, `lookup` |
| Arithmetic | Decimal, never binary floating point |
| Not allowed | Loops, assignment, user functions, file or network access, and any function not in the list above |

## Functions

| Function | Meaning |
| --- | --- |
| `min(a, b, ...)`, `max(a, b, ...)` | The smallest or largest value |
| `sum(a, b, ...)` or `sum(list)` | The total |
| `round(x, places)` | Rounds half up to the number of decimal places |
| `days_between(a, b)` | Days from date a to date b |
| `weeks_between(a, b)` | Days from a to b divided by 7 |
| `prorate(value, part, whole)` | `value * part / whole` |
| `lookup(table, key)` | A value from a reference table, where the caller gives the engine a lookup |

## Where it is used

| Use | File |
| --- | --- |
| `applies_when` of a rule version | `reference/rules/<rule_id>.yaml`. The engine evaluates it against the facts of the run, such as `noncompliant` or `has_stop_gap` |
| Decision tables | `reference/rules/tables/<name>.csv`. Each row has a `condition` and a `formula` in this language. The engine takes the first row, in `row_id` order, whose dates contain the selection date and whose condition is true, then evaluates its formula. The last row must have the condition `true` |

## Decision table format

Columns: `row_id`, `state`, `effective_from`, `effective_to`, `condition`, `formula`, `source`, `verified`. Old rows are ended, never edited or deleted. A value that depends on a state or a date belongs in a dated row, not in the condition.

## Tests

`tests/rules/test_expressions.py` shows what the language accepts and what it refuses.
