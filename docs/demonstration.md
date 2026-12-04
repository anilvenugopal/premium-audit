# The demonstration

The demonstration runs each of the 24 inputs through the pipeline from its payload and shows every step. The answer key stays hidden until the presenter reveals it, and no step ever reads it.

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

## The 24 inputs

Cases W1 to W23 are audits. W24 is a new business application: it has no audit, so it runs the two matching steps only. A payload file can also be loaded from the header. It is checked against the payload schema and runs as an audit or an application with no documents, no key and no answer sheet. The party master cannot be loaded. The matching service always reads the library's master.

## The steps

| Step | What it does | What it writes |
| --- | --- | --- |
| Payload | The input. Every value has a status, the text as printed, a source and a period | A copy of the payload in the run folder |
| Audit engine | Reads the payload and the reference tables and nothing else. It runs in its own process under a guard | The audit result |
| Review decisions | A person answers the review items. The answer sheet can play the person | The audit result after the decisions |
| Matching and party intelligence | The MDM request is built from the payload, the matching service answers who is who, and party intelligence decides patterns and actions | Three files. The premium never changes |
| Answer key | Revealed on request. The engine never read it | Nothing |

## The tabs

| Tab | What it shows |
| --- | --- |
| Documents | The documents received for the case. A document opens in the viewer, which draws a box around each value read from it |
| Input payload | The payload as a form or with every field. Each field has an information button with its definition and the rules that read it. Each value shows where it came from. After decisions, a value an auditor decided shows a hollow sparkle |
| Engine output | The audit result as a form or with every field. Each rule that ran, each premium step, each check and each finding has a button that opens the rule record and what the rule did here |
| Review | Each review item with the decisions it allows, the answer sheet's suggestion, and the effect of the decisions taken so far |
| After decisions | The audit result after the decisions |
| Matching | Who is who, relationships, patterns and the three files. With the key revealed, each item says whether the key has it |
| Answer key | The key, as a form or with every field. It is computed from the case record, not from the payload |
| Compare | The engine's output against the key: open differences, accepted differences with their written reason, and the count of rules that ran on each side |

## Running a session

1. Choose a case and look at its documents and payload.
2. Run the engine and read the output. Open the information buttons to show where a figure comes from.
3. For a case with review items, open Review. Decide an item by hand or use the answer sheet, one decision at a time. Take a decision back to show its effect.
4. Run matching and party intelligence.
5. Reveal the key and open Compare.
6. Reset the case to run it again. A reset deletes the run folder. The case itself never changes.

## What the demonstration guarantees

- A run is a folder under `runs/`, which git ignores. It holds a copy of the payload and what each step wrote.
- No endpoint returns the answer key, or a comparison with it, until the key is revealed for that run.
- The engine, the matching service and party intelligence read only their inputs. `tests/engine/test_guard.py`, `tests/engine/test_matching_engine.py` and `tests/demo/` check this.
- The reviewer's decision on a flag in party intelligence is played by a rule: a high severity flag is confirmed and any other is noted.

## Other pages

The documentation page at `/docs.html` shows the engine architecture, the end-to-end run, the rule records, the reference tables and the specification, drawn from the files themselves. The method page at `/method` explains the audit method.
