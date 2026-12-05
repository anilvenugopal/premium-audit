# Running this demonstration

The demonstration runs each of the 35 inputs through the pipeline from its payload and shows every step. The answer key stays hidden until the presenter reveals it, and no step ever reads it.

## Starting it

One command starts it in a container, and builds the image the first time:

```
tools/demo/start.sh
```

The script uses podman or docker. With neither it makes a virtual environment in `.venv`, installs `requirements-demo.txt` into it, runs `prepare.py` and starts the server. The image holds the library, the engine and the built method page. Runs are written under `/data` inside the container, so stopping the container deletes them. Set `PORT` to use another port on this computer, `REBUILD=1` to rebuild the image after a change, or `NO_CONTAINER=1` to use the local Python in a virtual environment.

To start it without the script:

```
python tools/demo/prepare.py      once after a clone, and after a change to a rule, the builder or a payload
python tools/demo/serve.py        then open http://127.0.0.1:8080
```

`prepare.py` writes the key's result after each answer sheet's decisions for the seven cases that have a sheet, checks that the stored results exist, and builds the method page into `dist/`. The server must be stopped and started again after the code changes.

## The 35 inputs

Cases W1 to W23 and W25 to W36 are audits. W24 is a new business application: it has no audit, so it runs the two matching steps only. A payload file can also be loaded from the menu at the top right of the page. It is checked against the payload schema and runs as an audit or an application with no documents, no key and no answer sheet. The party master cannot be loaded. The matching service always reads the library's master.

## The steps

| Step | What it does | What it writes |
| --- | --- | --- |
| Payload | The input. Every value has a status, the text as printed, a source and a period | A copy of the payload in the run folder |
| Audit engine | Reads the payload and the reference tables and nothing else. It runs in its own process under a guard | The audit result |
| Review decisions | A person answers the review items. The answer sheet can play the person | The audit result after the decisions |
| Matching and party intelligence | The MDM request is built from the payload, the matching service answers who is who, and party intelligence decides patterns and actions | Three files. The premium never changes |
| Answer key | Revealed on request. The engine never read it | Nothing |

## Finding your way

The page is a shell of four regions. The rail on the left chooses an area: Cases, Document library, Rules, Reference data or Method. The left panel lists what is in the area. The top bar shows where you are and holds the jump box, the help icon and the menu. The help icon at the top right opens the help page. The status bar at the bottom shows the run of the open case and whether the answer key is hidden or revealed.

- **Case list.** Cases opens a grid of every case with search, filters for state and progress, saved-view tabs and sortable columns. Each row shows how far the case has run and, once the engine has run, its outcome and final premium. Select a row to open the case.
- **Document library.** Every document of every audit case in one list, with search and filters for case, type, form and legibility. Each row says how many payload values cite the document. A link marked with an arrow opens in a new browser tab. Every link to a document does the same, wherever it appears.
- **Rules.** All the rules in one grid, with search and filters for kind, line, layer and where they apply. A filter appears only when a column has more than one value. A rule opens as its full record: what it does, what it reads and writes, where it comes from, its versions and its history. The tables a rule reads link to the Reference data area. Two guides sit beside the grid: Rule records, which explains how to read a record, and the expression language of a rule.
- **Reference data.** Every reference table, with its rows. Choose a table to filter its rows, set an as-of date to see the rows in force on that day, read what each column means, or read the table's description page. The list says which rules read each table, and a guide to the reference pack sits beside it. The rows are read from the CSV files in `reference/data` each time, so a change to a file shows on the next load. The source and verified columns of a table are shown as they are. In an engine result, the reference rows each rule read are links that open the table at those rows.
- **Left panel in a case.** It lists every case by line, with a search box. A coloured dot shows how far each case has run. The button at its top collapses it to the case ids.
- **Step bar.** Each case has one bar of steps: Inputs, Audit, Review, Matching and Answer key. Each step shows whether it is ready, running, done, waiting on you, or locked. The button at the top right of the case always names the next step.
- **Views of a step.** A step with more than one view shows them as a group of buttons under the step bar. Options that change how a view is drawn, such as "As a form" or "All fields", sit at the right of the same row, beside the step's own action.
- **Jump box.** Press Ctrl K anywhere to jump to a case, a step of the open case, a method section, a section of the help page or a rule.
- **Presenter tools.** The switch in the top bar is on by default. Switched off, it hides the answer key step, the comparison, the answer sheet buttons and Reset all runs. The method section on party networks is hidden too. Use it when business users work in the page alone.
- **Menu.** The menu at the top right holds large text for projectors, loading a payload file, resetting the open run and resetting all runs. Both resets ask for confirmation.
- **Links.** Every view has its own address, such as `#/cases/w2/review/items`, so the back button, a refresh and a copied link all return to the same view.

## The views of a case

| Step and view | What it shows |
| --- | --- |
| Inputs, Documents | The documents received for the case. A document opens in the viewer inside the page, which draws a box around each value read from it |
| Inputs, Payload | The payload as a form or with every field. Each field has an information button with its definition and the rules that read it. Each value shows where it came from. After decisions, a value an auditor decided shows a hollow sparkle |
| Audit, Engine output | The audit result as a form or with every field. Each rule that ran, each premium step, each check and each finding has a button that opens the rule record and what the rule did here |
| Review, Review items | Each review item with the decisions it allows, the answer sheet's suggestion, and the effect of the decisions taken so far |
| Review, After decisions | The audit result after the decisions |
| Matching | Who is who, relationships, patterns and the three files. With the key revealed, each item says whether the key has it |
| Answer key, Answer key | The key, as a form or with every field. It is computed from the case record, not from the payload |
| Answer key, Compare | The engine's output against the key: open differences, accepted differences with their written reason, and the count of rules that ran on each side |

## Running a session

1. Choose a case in the case list and look at its documents and payload.
2. Run the engine and read the output. Open the information buttons to show where a figure comes from.
3. For a case with review items, open the Review step. Decide an item by hand or use the answer sheet, one decision at a time. Take a decision back to show its effect.
4. Run matching and party intelligence.
5. Reveal the key and open Compare in the Answer key step.
6. Reset the case to run it again. A reset deletes the run folder. The case itself never changes.

## What the demonstration guarantees

- A run is a folder under `runs/`, which git ignores. It holds a copy of the payload and what each step wrote.
- No endpoint returns the answer key, or a comparison with it, until the key is revealed for that run.
- The engine, the matching service and party intelligence read only their inputs. `tests/engine/test_guard.py`, `tests/engine/test_matching_engine.py` and `tests/demo/` check this.
- The reviewer's decision on a flag in party intelligence is played by a rule: a high severity flag is confirmed and any other is noted.

## Method and help

If the viewer reports a missing package, the Python that runs the server lacks one of the requirements. Run `pip install -r requirements-demo.txt` in that Python and restart the server. PDF pages are drawn with `pdftoppm`, from the poppler-utils package, which must be installed too.

Method, in the rail, explains the audit method in its own sections. The help page, opened with the help icon at the top right, is one page of four sections: how the audit engine works, the end-to-end run on every case, the coverage of the rules in the manual and this guide. The left panel lists the sections and the headings of the one in view. The guides to the rules and to the reference data are in their own areas. The older addresses `/method`, `/docs.html`, `/viewer.html` and `#/docs/<page>` still work and lead to the same screens.
