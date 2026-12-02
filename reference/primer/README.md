# Primer folder

This folder holds the authority text the rule records cite and the explanation of how the rules work.

| File | What it is |
| --- | --- |
| premium-audit-primer-extract.md | The sections of the premium audit primer that the rule records cite, copied word for word under their original section numbers. tools/primer.py hashes each section, and a record's authority entry holds that hash, so a change to the text shows up as a failed check |
| how-the-audit-bench-works.md | The explanation of the rule records, functions, reference tables and checks, with the case W1 followed from a printed cell to a finding |

Do not edit the extract to change a rule. To change what a rule rests on, replace the section with the new text from the primer, then update the hash in each record that cites it. python tools/rule_catalogue_check.py lists any record whose hash no longer matches.
