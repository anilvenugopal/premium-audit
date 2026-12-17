# Working of the engine

The audit engine turns one payload into one audit result. It reads the payload and the reference pack and nothing else of a case. This page describes its parts, the order in which it runs the rules, and what happens to a fact on its way from the payload to the result.

The demonstration shows a fuller version of this page at `#/help/engine`, with a solution schematic, sequence diagrams, a class diagram, a flow for one rule and a live view of a rule record and its reference table. This file is the plain text version for readers of the repository.

The diagram below shows the parts and what crosses between them.

```mermaid
flowchart LR
  payload[Payload] --> engine
  pack[Reference pack: rule records and tables] --> engine
  profile[Rule set profile] --> engine
  decisions[Auditor decisions] --> engine
  engine[Audit engine] --> result[Audit result]
  payload --> mdmreq[MDM request]
  mdmreq --> mdm[MDM service]
  mdm --> pi[Party intelligence]
  result --> pi
  pi --> flags[Flags and actions]
```

## Inputs and outputs of the audit engine

| | What it is |
| --- | --- |
| Input | A payload: the facts of one audit. Every value has a status (stated, missing or inferred), the text as printed, a source and the period it is valid for. Format: `schemas/premium_audit.payload.v0.4.schema.json` |
| Reference pack | The rates, limits, class tables and rule values, by state and date: 42 tables in `reference/data`, each with a description file |
| Rule set profile | A few choices a carrier makes where a rule allows two readings. Four cases have one (`profile.json`). The result header records it |
| Output | An audit result: the outcome, the findings, the premium steps, the checks, the review items, the records requests, and a trace of every rule that ran. Format: `schemas/premium_audit.result.v0.3.schema.json` |

The engine does not read the documents, the answer key, the case plan or the labels. A guard in `tools/engine/guard.py` stops the run if it tries, and a test runs the engine on a copy of a case that holds only the payload.

## Parts of the audit engine

| Part | Where | What it does |
| --- | --- | --- |
| Payload reader | `tools/engine/reader.py` | Takes the value out of a payload envelope and builds the small records the rules read: the policy, the audit, the carrier and the claims |
| Payload evaluation | `tools/engine/evaluation.py` | Builds the audited exposure by state and class from the pay components: overtime premium, tips, officers' limits, pay held for an entity not yet on the policy, the date an endorsement takes effect. It also reads billing, federal forms and the decisions of an auditor |
| Classification | `tools/engine/classification.py` | Sets the audited class of each worker from duties, hours by class, and the facts about a standard exception. It runs the classification rules and returns the finding or the review item |
| Contractors | `tools/engine/contractors.py` | Exposure from people who are not on the register: subcontractors, independent contractors, leased labor, contract vehicles, work in several states and stop gap states |
| General liability | `tools/engine/gl.py` | The general liability route: bases from payroll, sales and subcontract cost |
| Rule records | `reference/rules/*.yaml` | One record for each of the 100 rules: its explanation, its authority, the dates it applies, the facts and tables it reads, what it writes, and the function that holds its calculation |
| Rule functions | `tools/builder/rules*.py`, `tools/builder/evaluate.py` | The calculations. Each is bound to its record by `@rule("<id>")`. The answer key uses the same functions |
| Rule runner | `tools/builder/rules.py` | Loads and checks the records, runs the rules in a fixed order, chooses each rule's version by date, hands a rule only the table rows its record allows, and writes the trace |
| Date check | `tools/builder/dates.py` | Gives every fact a period, finds facts outside the policy period, facts with no period and statements that conflict, and raises a review item for each |
| Guard | `tools/engine/guard.py` | Refuses any read of a case file other than the payload |
| Runner | `tools/engine/run.py`, `tools/run_engine.py` | Applies an auditor's decisions to the facts in memory, runs the evaluation, adds citations and the payload fingerprint, and writes the result |

## Order of one engine run

1. The payload is read once. It is not changed.
2. If an auditor's decisions are given, a period assigned to a record with no date is put on every fact of that record, and a conflict the auditor settled is no longer a conflict. This happens in memory.
3. The evaluation works through each worker's pay components, applies the state's overtime and component rules, the officers' limits and the tip credit, classifies the pay, and adds contractors, leased labor, vehicles and other states. Pay that belongs to an entity not on the policy is held apart.
4. The rule runner runs the stages below in order. Within a stage it follows each rule's dependencies, then its sequence number, then its id.
5. Findings become the reconciliation from the premium at the estimates to the final premium. Every cited fact is attached with its source. The trace lists each rule that ran, with the version chosen, the facts it read, the table rows it read and what it wrote.

| Stage | Rules | What the stage decides |
| --- | --- | --- |
| Date check | 1 | Which facts count for this policy period, and which need an auditor |
| Check | 16 | Ten checks in a fixed order (setup, scope, completeness, reconciliation, workers, exposure measures, location, classification, premium, outcome), and the flags from other checks |
| Classification | 18 | The class of each worker or operation |
| Exposure adjustment | 12 | What a pay component or a contract adds to or takes out of payroll |
| Finding | 19 | The findings F1 to F12 and their variants |
| Premium step | 25 | The steps from manual premium to final premium, and the charges outside the class premium |
| Outcome | 7 | The outcome code, the records to request, the hold for review, the non-compliant outcome and the first unit statistical report |
| Collectability | 2 | Whether the audit and notice deadlines were met, and when a return premium is due |

## Rule records, functions and table rows

A rule is a record, a function and some table rows. The record says what the rule is and where it comes from. The function holds the calculation. The tables hold every number. Changing a rate changes a table row. Changing a method changes a function and the record's version.

- A rule can have several versions. The runner picks the version whose dates contain the selection date, usually the policy effective date.
- A rule may read only the tables its record lists, and only the rows for its state and date. The runner refuses any other read.
- Where a rule cannot conclude, it writes a review item. It does not choose a value.
- Each record cites its source. The records written for this release are drafts: the primer is cited with a hash of its text, and the licensed manual text is cited by rule number and still needs confirmation.

## Configuration and code in the audit engine

| Kind | Examples | Where |
| --- | --- | --- |
| Configuration the carrier owns | Rates, loss costs, class codes, overtime and officer limits, deadlines | Reference tables, dated |
| Choices between two readings | Principal business test, refund deadline, timing of classification corrections | Rule set profile |
| Method | How overtime premium is removed, how a standard exception fails, how pay is divided by hours | Rule functions, one per rule |
| Order and control | The stage order, the version choice, table access, the trace | Rule runner |

## Review of an audit by a person

Where the engine cannot conclude, it writes a review item and sends the audit to an auditor. There are four decisions an auditor can take: assign a period to a record with no date, say which of two conflicting statements holds, confirm an item as it stands, or decline to confirm it. A confirmed item closes. A declined item stays open, the review decision in the result becomes rejected, and the reason is kept. The premium does not change in either case. The decision is recorded as an override in the result. A decision changes the facts the date check reads. It never changes a rule or a table.

## Key route and engine route compared

The answer key computes the same result from the case plan, and the engine computes it from the payload. They share the rule functions, the rule records, the premium chain and the result assembly, so a difference between them comes from the front end: the facts the payload carries, or a rule choice. The comparison covers the premium, the findings, the checks, the review items, the records requests and which rules ran and how often. It lists each difference with a written note and the kind of note: the payload lacks a fact the key had (input gap), the two routes follow different rules by design (design choice), or the key does not recompute something after a decision (key limitation). Notes exist for W1, W4, W7, W10, W13, W17 and W18.

## Matching and party intelligence after the audit

The audit sets the premium. Matching and party intelligence follow it, and neither changes the premium. The matching service answers who is who from the payload's parties. Party intelligence reads that answer, the audit result and the flags raised before, and decides the patterns and the actions. See the end-to-end run page for the steps and the result on each input.

## Limits of the audit engine

- The engine does not run the dual wage check.
- The answer key for W1 and W10 applies the rules MULTIPLE-BASIC-CLASSES and CLASSIFICATION-WORDING, and the engine cannot, because the payload lacks the fact each rule needs. The first needs the class of each insured subcontractor's own work and the second needs the activity an employer describes for a class. The engine result is still produced from the payload alone, and neither rule changes a premium or a finding in those cases. The page in the demonstration lists these and the other gaps with what would have to be built.
- A request for records that depends on how a document is laid out, such as overtime printed inside regular hours, cannot be raised from totals in the payload.
