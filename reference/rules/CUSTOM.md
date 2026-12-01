# Custom rules

These rules use the operator `custom`: a bound function in `tools/builder/evaluate.py` holds the calculation, because no operator in the specification expresses it. Release 3 moves each rule it can onto the engine's operators and leaves the rest here with the reason. This file is written from the records and lists every rule whose version names `custom`.

| Rule | Kind | Reason |
| --- | --- | --- |
| CHK-COMPLETENESS | check | A check only declares the fields it reads. Its result comes from the findings that name it, so no operator describes it. |
| CHK-OUTCOME | check | A check only declares the fields it reads. Its result comes from the findings that name it, so no operator describes it. |
| CHK-SETUP | check | A check only declares the fields it reads. Its result comes from the findings that name it, so no operator describes it. |
| F-DECLARED | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| F10-FED | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| F10-STATE | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| F11 | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| F2-REFERRAL | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| F7-EXCL | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| F9 | finding | A finding reads several structures the answer key builds from the case, and writes a finding with its checks, flags and review items. No operator expresses that in one step. |
| OUT-CHECK-RESULTS | outcome | The rule rewrites several parts of the result at once. |
| OUT-INCOMPLETE | outcome | The rule rewrites several parts of the result at once. |
| OUT-NONCOMPLIANT | outcome | The rule rewrites several parts of the result at once. |
| PS-GL-HOLD | premium_step | The step reads a table by band, state or carrier in a way the generic operators do not yet cover, or records a value for later steps. |
| PS-RECONCILIATION | premium_step | The step reads a table by band, state or carrier in a way the generic operators do not yet cover, or records a value for later steps. |
| PS-STANDARD | premium_step | The step reads a table by band, state or carrier in a way the generic operators do not yet cover, or records a value for later steps. |
