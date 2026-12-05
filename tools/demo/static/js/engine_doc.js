// The page "How the audit engine works": text, figures drawn as SVG, step lists and a live view of one rule record and its reference table.
// The page reads the project's own rule records and tables through the API, so the example it shows is the one the engine uses.
import * as R from './render.js';
import { api } from './api.js';
import { DEFS, fig, node, frame, edge, text, diamond, uml, seq, steps } from './engine_draw.js';
const esc = R.esc;
export const TITLE = 'How the audit engine works';

// ---------------------------------------------------------------- the parts of the solution schematic, opened by a click
const PARTS = {
  profile: { name: 'Rule set profile', tag: ['cfg', 'Configuration'], where: 'cases/<case>/profile.json, read by tools/run_engine.py',
    what: 'Four on or off switches. Each turns on one optional rule that a carrier may or may not want: principal_business (PRINCIPAL-BUSINESS decides the basic class with the largest payroll), refund_deadline (RETURN-PREMIUM-TIMING sets the deadline to return unearned premium), correction_timing (CLASSIFICATION-CORRECTION-TIMING sets the date a reclassification takes effect) and classification_wording (CLASSIFICATION-WORDING reads the wording of a class). With a switch off, the rule is not called and leaves no trace entry. A case with no profile file has all four off.',
    reads: 'Nothing. The runner reads the file and the evaluation passes the switches on.', writes: 'The result header records the profile that was used.' },
  decisions: { name: 'Auditor decisions', tag: ['in', 'Input'], where: 'cases/<case>/hitl.json, passed with --decisions',
    what: 'The answers of a person (human in the loop, HiTL) to the review items the engine raised. Each decision names one item and is assign_period (these dates apply to an undated record), resolve_conflict (this statement holds) or confirm (the item stands as it is). The file is hitl.json for a case with an answer sheet. In the demonstration, decisions taken in the Review tab are saved in the run folder. A decision gives the engine a fact it did not have and never changes a rule or a table.',
    reads: 'Nothing. The runner reads the decisions and applies them to the facts in memory on the second run.', writes: 'The result lists each decision as an override.' },
  payload: { name: 'Payload', tag: ['in', 'Input'], where: 'cases/<case>/expected/payload.json, format schemas/premium_audit.payload.v0.4.schema.json',
    what: 'The facts of one audit. Every value has a status (stated, missing or inferred), the text as printed, a source and the period it is valid for.',
    reads: 'Nothing.', writes: 'The payload is read once and never changed on disk.' },
  records: { name: 'Rule records', tag: ['cfg', 'Configuration'], where: 'reference/rules/*.yaml',
    what: 'One YAML record per rule. It holds the stage, the line of business, the states and bureau, the authority layer, the sequence and dependencies and the dated versions. It also lists the facts the rule reads, the tables it may read, what it writes and the name of the function that holds the calculation.',
    reads: 'Read by the Catalogue inside the rule runner.', writes: 'Nothing. A change to a record is a change to configuration.' },
  tables: { name: 'Reference tables', tag: ['cfg', 'Configuration'], where: 'reference/data/*.csv, each with a .md description',
    what: 'Rates, loss costs, limits, class codes, deadlines and rule values by state and date. A row carries effective_from and effective_to, a source and a flag that says whether the value is confirmed.',
    reads: 'Read through the ParamReader, which refuses any table the rule record does not list.', writes: 'Nothing.' },
  guard: { name: 'Guard', tag: ['code', 'Code'], where: 'tools/engine/guard.py, tested by tests/engine/test_guard.py',
    what: 'An audit hook that stops the run if the code tries to open any file of a case other than the payload: the documents, labels, specification, truth files or answer key.',
    reads: 'Every file open during the run.', writes: 'A GuardError that stops the run.' },
  runner: { name: 'Runner', tag: ['code', 'Code'], where: 'tools/engine/run.py (run_case) and tools/run_engine.py',
    what: 'Reads the payload, applies the auditor decisions to the facts in memory, creates the evaluation, runs the date check and calls result(). It then adds the payload fingerprint, the rule set fingerprint, the citations and the resolved trace inputs. With decisions it runs twice: first to list the review items, then again with each decision applied.',
    reads: 'The payload, the profile and the decisions.', writes: 'The audit result.' },
  reader: { name: 'Payload reader', tag: ['code', 'Code'], where: 'tools/engine/reader.py (class Payload)',
    what: 'Loads the JSON once. It exposes the policy period, the audit period, the states, the carrier, the named insureds and the entities. The helper functions val, dec and day take a value out of its envelope.',
    reads: 'The payload file.', writes: 'Small records the evaluation and the rules read.' },
  datecheck: { name: 'Date check', tag: ['code', 'Code'], where: 'tools/builder/dates.py (date_check) and the rule DATE-CHECK',
    what: 'Gives every fact a period. It finds facts outside the policy period, facts with no period and statements that conflict, and raises a review item for each. It reads the payload alone.',
    reads: 'The payload and its timelines.', writes: 'The date check block and review items.' },
  evaluation: { name: 'Payload evaluation', tag: ['code', 'Code'], where: 'tools/engine/evaluation.py, classification.py, contractors.py and gl.py',
    what: 'Builds from the payload the facts the rules need. These are audited pay by state and class after overtime, tips and officer limits, pay held for an entity not yet on the policy, billing, federal forms, contractors, leased labor, vehicles and work in other states. It classifies each worker and then calls the rule runner stage by stage.',
    reads: 'The payload through the reader, the profile and the decisions.', writes: 'The exposure and the facts handed to each stage.' },
  rulerunner: { name: 'Rule runner', tag: ['code', 'Code'], where: 'tools/builder/rules.py (Catalogue, Engine, ParamReader)',
    what: 'Loads and checks every rule record. For each rule of a stage it orders by dependency, sequence and id and picks the version by state, date and applies_when. It checks the required inputs, hands the function only the tables its record lists and writes a trace entry.',
    reads: 'The rule records, the reference tables and the facts of the run.', writes: 'The trace, and through the functions, the findings and steps.' },
  functions: { name: 'Rule functions', tag: ['code', 'Code'], where: 'tools/builder/rules*.py and evaluate.py, bound to a record with @rule("ID")',
    what: 'The calculations. A function reads its inputs and its table rows and writes findings, exposure adjustments, premium steps, flags, review items or requests for records. Every record has one function and every function has one record. The catalogue refuses to load when the pairing breaks.',
    reads: 'Its inputs and the table rows its record lists.', writes: 'Entries in the run context (ctx).' },
  chain: { name: 'Premium chain', tag: ['code', 'Code'], where: 'tools/builder/evaluate.py (CHAIN and premium)',
    what: 'The ordered list of premium step rules for workers compensation or general liability. Each step is a rule with its own record and table rows. A policy longer than one year and 16 days is rated in 12-month units, each unit with the rates of its first day.',
    reads: 'The audited exposure and the rules of the chain.', writes: 'The premium steps and the final premium.' },
  assembly: { name: 'Result assembly', tag: ['code', 'Code'], where: 'tools/builder/evaluate.py (assemble)',
    what: 'Gathers what the rules wrote into the result: outcome, findings, checks, exposure by state and class, premium steps, review items, records requests, derived figures and the trace. The findings become the reconciliation from the estimated premium to the final premium.',
    reads: 'The run context.', writes: 'The result object.' },
  result: { name: 'Audit result', tag: ['out', 'Output'], where: 'format schemas/premium_audit.result.v0.3.schema.json',
    what: 'The outcome, the findings, the premium steps, the checks, the review items, the records requests and a trace of every rule that ran: its version, the facts it read, the table rows it read and what it wrote.',
    reads: '', writes: '' },
  mdmreq: { name: 'MDM request', tag: ['code', 'Step after the audit'], where: 'tools/matching_request.py',
    what: 'Built from the payload alone. It holds identity only: the names, addresses, identifiers and roles of the parties on the audit.', reads: 'The payload.', writes: 'The request.' },
  mdmsvc: { name: 'MDM service', tag: ['code', 'Step after the audit'], where: 'tools/engine/mdm_service.py (respond)',
    what: 'Matches each party in the request to the party master and, of each group of related parties in the master, reads only the members. It does not read the pattern, action or reason the master stores with a group.', reads: 'The request and the party master.', writes: 'The response.' },
  mdmresp: { name: 'MDM response', tag: ['code', 'Step after the audit'], where: 'schemas/mdm.response.v0.3',
    what: 'For each party, a resolution status (resolved, partial or not_resolved), how it matched (fein, name_and_address or name), a confidence, and the groups of related parties found.', reads: '', writes: '' },
  pi: { name: 'Party intelligence', tag: ['code', 'Step after the audit'], where: 'tools/engine/party_intelligence.py (decide)',
    what: 'Reads the MDM request, the MDM response, the audit result and the flags raised before, and opens no file. It decides the patterns (successor evasion, undeclared affiliation, holding company, project entity, officer network, family enterprise) and the actions.', reads: 'The four inputs above.', writes: 'Flags and actions. It never changes the premium.' },
  flags: { name: 'Flags and actions', tag: ['out', 'Output'], where: 'schemas/party_intelligence.result.v0.1',
    what: 'The patterns found, the action for each and the reason. Neither the matching service nor party intelligence changes the premium the audit set.', reads: '', writes: '' },
};

// ---------------------------------------------------------------- figure 1: the context of the engine
function fig1() {
  let s = '';
  s += node(null, 20, 40, 200, 56, 'in', 'Payload', ['facts of one audit']);
  s += node(null, 20, 112, 200, 56, 'cfg', 'Reference pack', ['rule records and tables']);
  s += node(null, 20, 184, 200, 56, 'cfg', 'Rule set profile', ['optional rules on or off']);
  s += node(null, 20, 256, 200, 56, 'in', 'Auditor decisions', ['answers to review items']);
  s += node(null, 360, 120, 220, 96, 'code', 'Audit engine', ['reads the payload and the', 'reference pack, makes no', 'model calls']);
  s += node(null, 720, 100, 220, 76, 'out', 'Audit result', ['outcome, findings, premium steps,', 'checks, review items, trace']);
  s += node(null, 720, 230, 220, 76, 'ext', 'Matching and party intelligence', ['who is who, patterns, actions']);
  s += node(null, 360, 300, 220, 56, 'bad', 'Answer key', ['the expected result of a case']);
  s += edge([[220, 68], [320, 68], [320, 150], [360, 150]], 'facts, each with status, source, period', { at: [320, 60], anchor: 'start' });
  s += edge([[220, 140], [360, 164]], 'rules and tables, by date', { at: [290, 178], anchor: 'middle' });
  s += edge([[220, 212], [300, 212], [300, 186], [360, 186]], 'rule switches', { at: [262, 207] });
  s += edge([[220, 284], [330, 284], [330, 198], [360, 198]], 'answers', { at: [275, 279] });
  s += edge([[580, 148], [720, 138]], 'result', { at: [650, 133] });
  s += edge([[830, 176], [830, 230]], 'outcome, findings', { at: [838, 207], anchor: 'start' });
  s += edge([[470, 300], [470, 216]], 'no read', { dash: true, at: [478, 262], anchor: 'start', head: 'edO' });
  s += edge([[580, 330], [830, 330], [830, 306]], 'compared afterwards, in tests only', { dash: true, at: [700, 324] });
  return fig(1, 'Context of the audit engine and what crosses its boundary', s, 980, 380, ['in', 'cfg', 'code', 'out', 'ext', 'bad']);
}

// ---------------------------------------------------------------- figure 2: the solution schematic
function fig2() {
  let s = '';
  s += frame(250, 36, 530, 430, 'Audit engine: tools/engine and tools/builder');
  // inputs
  s += node('profile', 20, 50, 190, 44, 'cfg', 'Rule set profile', ['profile.json, optional rules']);
  s += node('decisions', 20, 118, 190, 44, 'in', 'Auditor decisions', ['hitl.json, HiTL answers']);
  s += node('payload', 20, 205, 190, 64, 'in', 'Payload', ['payload.json', 'facts, status, source, period']);
  s += node('records', 20, 296, 190, 44, 'cfg', 'Rule records', ['reference/rules, YAML']);
  s += node('tables', 20, 350, 190, 44, 'cfg', 'Reference tables', ['reference/data, CSV']);
  // engine
  s += node('guard', 262, 66, 506, 34, 'code', 'Guard', ['']);
  s += node('runner', 262, 116, 506, 52, 'code', 'Runner', ['apply decisions, create the evaluation, fingerprints, citations']);
  s += node('reader', 262, 196, 150, 62, 'code', 'Payload reader', ['Payload class']);
  s += node('datecheck', 424, 196, 150, 62, 'code', 'Date check', ['periods, conflicts']);
  s += node('evaluation', 586, 196, 182, 62, 'code', 'Payload evaluation', ['exposure, classification,', 'contractors']);
  s += node('rulerunner', 262, 292, 260, 92, 'code', 'Rule runner', ['Catalogue: order, version by date', 'Engine: inputs, run, trace', 'ParamReader: listed tables only']);
  s += node('functions', 602, 292, 166, 92, 'code', 'Rule functions', ['one per rule record', 'bound with @rule("ID")']);
  s += node('chain', 262, 408, 240, 46, 'code', 'Premium chain', ['steps, charges, rating units']);
  s += node('assembly', 520, 408, 248, 46, 'code', 'Result assembly', ['findings, steps, trace']);
  // output
  s += node('result', 800, 380, 180, 90, 'out', 'Audit result', ['outcome, findings,', 'premium steps, checks,', 'review items, trace']);
  // edges of the engine
  s += edge([[210, 72], [236, 72], [236, 134], [262, 134]], '', { head: 'edA' });
  s += edge([[210, 140], [262, 144]], '', {});
  s += edge([[210, 237], [262, 227]], 'facts', { at: [236, 222] });
  s += edge([[210, 318], [262, 318]], 'records', { at: [236, 312] });
  s += edge([[210, 372], [262, 372]], 'rows', { at: [236, 366] });
  s += edge([[337, 168], [337, 196]], '', {});
  s += edge([[499, 168], [499, 196]], '', {});
  s += edge([[677, 168], [677, 196]], '', {});
  s += edge([[677, 258], [512, 292]], 'facts per stage', { at: [650, 276], anchor: 'middle' });
  s += edge([[499, 258], [440, 292]], '', {});
  s += edge([[522, 322], [602, 322]], '', {});
  s += edge([[602, 356], [522, 356]], '', { dash: true });
  s += edge([[407, 384], [407, 408]], 'chain rules', { at: [415, 400], anchor: 'start' });
  s += edge([[502, 431], [520, 431]], '', {});
  s += edge([[768, 431], [800, 431]], '', {});
  s += text(562, 316, 'inputs, rows', 'ed-s', 'middle');
  s += text(562, 350, 'findings', 'ed-s', 'middle');
  // downstream
  s += frame(16, 500, 968, 118, 'After the audit. Neither step changes the premium.');
  s += node('mdmreq', 30, 532, 150, 62, 'ext', 'MDM request', ['identity only']);
  s += node('mdmsvc', 232, 532, 172, 62, 'ext', 'MDM service', ['reads the party master']);
  s += node('mdmresp', 456, 532, 150, 62, 'ext', 'MDM response', ['who is who']);
  s += node('pi', 658, 532, 172, 62, 'ext', 'Party intelligence', ['patterns and actions']);
  s += node('flags', 872, 532, 100, 62, 'out', 'Flags', ['and actions']);
  s += edge([[20, 237], [6, 237], [6, 563], [30, 563]], 'parties', { at: [12, 440], anchor: 'start' });
  s += edge([[180, 563], [232, 563]], 'request', { at: [206, 557] });
  s += edge([[404, 563], [456, 563]], 'answer', { at: [430, 557] });
  s += edge([[606, 563], [658, 563]], 'groups', { at: [632, 557] });
  s += edge([[830, 563], [872, 563]], 'flags', { at: [851, 557] });
  s += edge([[890, 470], [890, 506], [744, 506], [744, 532]], 'outcome, findings', { at: [818, 500] });
  const sel = `<div class="ed-detail" id="ed-detail"><h4>Selected part of the schematic</h4><p class="ed-hint">Each box opens here with where it lives, what it does, what it reads and what it writes. Boxes shaded as configuration hold no calculation. The calculations are in the code boxes.</p></div>`;
  return fig(2, 'Solution schematic of the audit engine, its configuration and the steps after it', s, 1000, 640, ['in', 'cfg', 'code', 'out', 'ext'], sel, 'ed-schematic');
}

// ---------------------------------------------------------------- figure 3: the sequence of one run
const RUN = {
  parts: [{ name: 'Runner', sub: 'run.py' }, { name: 'Payload', sub: 'reader.py', kind: 'in' }, { name: 'Evaluation', sub: 'PayloadEvaluation' }, { name: 'Date check', sub: 'dates.py' },
    { name: 'Rule runner', sub: 'class Engine' }, { name: 'Catalogue', sub: 'rule records', kind: 'cfg' }, { name: 'Reference tables', sub: 'via ParamReader', kind: 'cfg' }, { name: 'Rule function', sub: 'rules*.py' }],
  msgs: [
    { from: 0, to: 1, text: 'read payload.json once', d: 'The runner opens the payload file of the case, for example <code>cases/c02-restaurant-group/expected/payload.json</code>, and builds a <code>Payload</code> object from it. This is the only case file the engine opens. The guard stops the run if the code tries to open any other.' },
    { from: 0, to: 0, text: 'apply decisions (second run)', d: 'The first run has no auditor decisions and this step does nothing. When a person has answered review items, the engine runs a second time and this step applies each answer to the copy of the payload held in memory: a period is put on the facts of an undated record, or a conflict is marked as settled. The file on disk is not touched. The section on review items shows what an answer looks like.' },
    { from: 0, to: 2, text: 'create(payload, profile)', d: 'The runner reads the case\'s <code>profile.json</code> if there is one. The profile holds four on or off switches for optional rules. The runner picks <code>GLPayloadEvaluation</code> for a general liability payload and <code>PayloadEvaluation</code> otherwise. The evaluation loads the catalogue and creates the rule runner.' },
    { from: 2, to: 5, text: 'load and check records', d: 'The catalogue reads every record in <code>reference/rules</code>, validates it against the record schema and checks that every record has a function and every function has a record. A mismatch stops the run before any rule executes.' },
    { from: 0, to: 3, text: 'date_check(facts, timelines)', d: 'Every fact in the payload carries the period it is valid for. The date check compares those periods with the audit period. It reports facts outside the audit period and raises review items for facts with no period and for statements that conflict, such as two documents that give different addresses for one company. It reads the payload alone.' },
    { from: 0, to: 2, text: 'result(date_check)', d: 'The runner asks the evaluation for the result. Everything below happens inside this call.' },
    { from: 2, to: 2, text: 'exposure()', d: 'Exposure is the amount the premium is charged on, here audited payroll by state and class. The evaluation builds it from each worker\'s pay components. It applies the overtime premium, tip credit and officer limits, holds pay of an entity not yet on the policy, and adds contractors, leased labor, vehicles and other states.' },
    { from: 2, to: 4, text: 'run_stage(kind, ctx)', d: 'A stage is a group of rules of one kind. The evaluation runs the stages in a fixed order: date check, check, classification, exposure adjustment, finding, then the premium chain, the other premium steps, outcome and collectability. For each stage it asks the rule runner to run the rules of that kind.' },
    { from: 4, to: 5, text: 'order(kind), select(rule)', d: 'The catalogue orders the rules of the stage: a rule runs after the rules in its <code>depends_on</code> list, then by <code>sequence</code> number, then by id. For each rule it picks the version whose dates contain the selection date, usually the policy effective date. The rule\'s states must include the policy state, and the version\'s <code>applies_when</code> condition, if it has one, must be true.' },
    { from: 5, to: 4, text: 'version, or none', ret: true, d: 'A rule with no version in force is skipped and leaves no trace entry. A rule with a version carries on.' },
    { from: 4, to: 7, text: 'function(ctx, inputs, params)', d: 'The rule runner checks each required input. If the evaluation gave no value, the input\'s <code>when_missing</code> setting decides: skip the rule, hold it, or let it run with a default. Otherwise the runner calls the function named by the record and hands it the inputs and a <code>ParamReader</code>, an object that knows which tables the record lists.' },
    { from: 7, to: 6, text: 'lookup(table, state, date)', d: 'The function reads rates, limits and class codes from the tables. The reader returns the rows in force on the date. A read of a table that the record does not list raises <code>RuleError</code> and stops the run.' },
    { from: 6, to: 7, text: 'rows', ret: true, d: 'The rows come back, and the reader remembers which rows were read, for the trace.' },
    { from: 7, to: 4, text: 'writes to ctx, returns facts', ret: true, d: 'The function appends findings, exposure adjustments, premium steps, flags, review items or records requests to the run context. It returns the figures its explanation needs.' },
    { from: 4, to: 4, text: 'append trace entry', d: 'The rule runner records one trace entry: the rule, the version, the selection date and which date it was, the input paths, the table rows read, the outputs and a one line explanation built from the record\'s template.' },
    { from: 2, to: 2, text: 'premium chain per rating unit', d: 'After the findings, the evaluation runs the premium chain: manual premium, experience modification, charges, standard premium, discount, expense constant, terrorism and minimum. A long policy runs the whole chain once for each 12-month unit.' },
    { from: 2, to: 2, text: 'assemble(ctx)', d: 'The evaluation gathers what the rules wrote into the result: the outcome code, findings, checks, exposure by state and class, premium steps, review items, records requests, derived figures and the trace.' },
    { from: 2, to: 0, text: 'result', ret: true, d: 'The result returns to the runner.' },
    { from: 0, to: 0, text: 'fingerprints, citations', d: 'The runner adds the payload fingerprint (a hash of the payload file), the rule set fingerprint (a hash of the rule records), a citation for each fact the result cites, with its source, and the input values behind each trace entry. It records <code>model_calls: 0</code> and returns the result.' },
  ],
  frames: [{ a: 8, b: 15, from: 2, to: 7, tag: 'loop: each stage, each rule of the stage' }],
};
function fig3() {
  const d = seq(RUN);
  return fig(3, 'Sequence of one engine run on a payload with no review items', d.svg, d.w, d.h, ['in', 'cfg', 'code'], steps(RUN.msgs, 'run'), 'ed-seq');
}

// ---------------------------------------------------------------- figure 4: what the rule runner does with one rule
function fig4() {
  let s = '';
  s += node(null, 20, 20, 250, 40, 'code', 'Engine.run(rule_id, ctx, inputs)', ['']);
  s += diamond(20, 90, 250, 80, 'A version in force?', ['state, date, applies_when']);
  s += node(null, 330, 105, 250, 50, 'code', 'Rule does not run', ['no trace entry']);
  s += diamond(20, 210, 250, 80, 'A required input missing?', ['by when_missing']);
  s += node(null, 330, 196, 250, 44, 'code', 'skip', ['noted in missing, no trace entry']);
  s += node(null, 330, 248, 250, 52, 'bad', 'hold or request_records', ['trace entry marked held,', 'the function does not run']);
  s += node(null, 20, 330, 250, 50, 'code', 'Make a ParamReader', ['only the tables the record lists']);
  s += node(null, 20, 410, 250, 50, 'code', 'Call the rule function', ['function(ctx, inputs, params)']);
  s += diamond(330, 400, 250, 70, 'Reads an unlisted table?', ['']);
  s += node(null, 640, 400, 260, 70, 'bad', 'RuleError', ['the record does not declare the table,', 'so the run stops']);
  s += node(null, 330, 500, 250, 50, 'code', 'Function writes to ctx', ['findings, adjustments, steps, flags,', 'review items, records requests']);
  s += node(null, 20, 500, 250, 50, 'out', 'Trace entry', ['version, basis date, input paths,', 'table rows read, outputs, explanation']);
  s += edge([[145, 60], [145, 90]], '');
  s += edge([[270, 130], [330, 130]], 'no', { at: [300, 124] });
  s += edge([[145, 170], [145, 210]], 'yes', { at: [153, 192], anchor: 'start' });
  s += edge([[270, 250], [300, 250], [300, 218], [330, 218]], 'skip', { at: [312, 244], anchor: 'start' });
  s += edge([[270, 250], [300, 250], [300, 274], [330, 274]], '', {});
  s += text(284, 266, 'hold', 'ed-lbl', 'middle');
  s += edge([[145, 290], [145, 330]], 'none', { at: [153, 312], anchor: 'start' });
  s += edge([[145, 380], [145, 410]], '');
  s += edge([[270, 435], [330, 435]], 'rows read', { at: [300, 429] });
  s += edge([[580, 435], [640, 435]], 'yes', { at: [610, 429] });
  s += edge([[455, 470], [455, 500]], 'no', { at: [463, 488], anchor: 'start' });
  s += edge([[330, 525], [270, 525]], 'outputs', { at: [300, 519] });
  return fig(4, 'How the rule runner handles one rule', s, 920, 570, ['code', 'out', 'bad']);
}

// ---------------------------------------------------------------- figure 5: a rule cannot conclude, an auditor decides
const REVIEW = {
  parts: [{ name: 'Rule function', sub: 'rules*.py' }, { name: 'Rule runner', sub: 'class Engine' }, { name: 'Evaluation', sub: 'PayloadEvaluation' }, { name: 'Runner', sub: 'run_case' }, { name: 'Auditor', sub: 'a person (HiTL)', kind: 'in' }],
  msgs: [
    { from: 0, to: 1, text: 'review item, no value chosen', d: 'A rule function meets a case it cannot decide. For example, PRINCIPAL-BUSINESS finds a class code that is not in the state class table, so it cannot tell which class has the largest payroll. It writes a review item into the run context and returns with no value. The item has an id (for example RV-PRINCIPAL-BUSINESS-NY-9999), a text that says what to decide and who_confirms, the role that should answer.' },
    { from: 1, to: 2, text: 'items stay in the context', ret: true, d: 'The rule runner records the rule in the trace and returns control to the evaluation. The review item stays in the run context for the later stages to read.' },
    { from: 2, to: 3, text: 'result with open items', ret: true, d: 'The outcome rules read the open review items. The result lists each item with its id, text and who_confirms, and gives an outcome code that sends the audit to a person. In case c02 the outcome code is complete_auditor_review and the open item is RV-E2.' },
    { from: 3, to: 4, text: 'review items with ids', d: 'The items go to a person in the role who_confirms names. In the demonstration, the presenter acts as the auditor in the Review tab of the step bar, which lists each item with its text, the decisions allowed for it and the facts to decide it from.' },
    { from: 4, to: 3, text: 'decisions', ret: true, d: 'Each decision is a small record with the item id, the decision, who decided and when, and a reason. The decision is assign_period (the undated record covers these dates), resolve_conflict (this statement holds) or confirm (the item stands as it is). A case with an answer sheet has the same records in <code>hitl.json</code>, and the presenter can have the sheet play the auditor. The runner checks the records against <code>schemas/hitl.decisions.v0.1.schema.json</code>.' },
    { from: 3, to: 4, text: 'unknown item id: stop', ret: true, d: 'If a decision names an item the engine did not raise, the runner stops with an error that lists the valid item ids. It does not skip the decision.' },
    { from: 3, to: 3, text: 'apply decisions in memory', d: 'The runner changes the copy of the payload that is in memory. An assigned period goes on every fact read from the undated record. A settled conflict stops counting as a conflict. A confirm changes nothing. The payload file on disk, the rule records and the reference tables stay as they are.' },
    { from: 3, to: 2, text: 'run again with decisions', d: 'The whole run repeats on the changed facts. The rules are the same and the tables are the same, so the new result differs only where the new facts reach.' },
    { from: 2, to: 3, text: 'result with overrides', ret: true, d: 'The new result lists each decision as an override, with the original output and the new output. An item that was answered is no longer open. An item with no decision stays open and the outcome stays with the auditor.' },
  ],
  frames: [{ a: 6, b: 6, from: 3, to: 4, anchor: 'start', tag: 'alt' }],
};
function fig5() {
  const d = seq(REVIEW);
  return fig(5, 'Sequence when a rule cannot conclude and an auditor decides', d.svg, d.w, d.h, ['in', 'code'], steps(REVIEW.msgs, 'review'), 'ed-seq');
}

// ---------------------------------------------------------------- figure 6: the classes of the payload route
function fig6() {
  const gl = uml(300, 14, 330, 'GLPayloadEvaluation', [], ['(adds general liability bases)'], 'code', 'gl.py');
  const pe = uml(300, 108, 330, 'PayloadEvaluation', ['pl: Payload', 'profile: Profile', 'decisions: list'], ['exposure()', 'add_worker(w, off, aud, held, work)', 'held_findings()', 'overrides()', 'federal_forms()'], 'code', 'evaluation.py');
  const cm = uml(260, 302, 190, 'ClassificationMixin', [], ['classify_worker(w, ...)', 'run_stage(kind, ctx)', 'result(date_check)'], 'code', 'classification.py');
  const ct = uml(466, 302, 184, 'ContractorMixin', [], ['add_contractor_exposure()', 'split_states(w, parts, work)', 'governing_class(state, aud)'], 'code', 'contractors.py');
  const ev = uml(300, 440, 330, 'Evaluation', ['pack: reference pack', 'engine: Engine', 'estimates, mod'], ['run_stage(kind, ctx)', 'exposure()', 'premium(exp, steps)', 'premium_of(exp, steps)', 'result(date_check)', 'assemble(ctx)'], 'code', 'builder/evaluate.py');
  const pl = uml(20, 108, 230, 'Payload', ['path', 'p: dict (the payload)', 'line, eff, exp, start, end', 'states_3a, state', 'carrier, named_ids, entities'], [], 'in', 'reader.py');
  const pf = uml(20, 270, 230, 'Profile', ['name', 'correction_timing', 'refund_deadline', 'principal_business', 'classification_wording'], ['as_dict()'], 'cfg', 'evaluation.py');
  const cx = uml(20, 452, 230, 'Ctx', ['ev', 'aud, held, work', 'acc: findings, flags, review_items,', '     steps, requests, checks,', '     adjustments', 'vars'], ['rr(text)'], 'code', 'builder/evaluate.py');
  const en = uml(700, 108, 270, 'Engine', ['cat: Catalogue', 'pack', 'dates, facts', 'trace: list'], ['run(rule_id, ctx, **given)', 'quiet()'], 'code', 'rules.py (the rule runner)');
  const ca = uml(700, 282, 270, 'Catalogue', ['records: dict of rule records', 'errors'], ['bound()', 'order(kind)', 'select(rule_id, state, dates, facts)', 'ruleset(), content_hash()'], 'cfg', 'rules.py, loads reference/rules');
  const pr = uml(700, 462, 270, 'ParamReader', ['pack, on (the date)', 'declared: tables of the record', 'log: rows read'], ['lookup(table, **keys)', 'one(table, **keys)', 'value(table, column, **keys)'], 'cfg', 'rules.py');
  let s = gl.svg + pe.svg + cm.svg + ct.svg + ev.svg + pl.svg + pf.svg + cx.svg + en.svg + ca.svg + pr.svg;
  const inh = (x1, y1, x2, y2, pts = []) => edge([[x1, y1], ...pts, [x2, y2]], '', { head: 'edI' });
  s += inh(gl.cx, gl.b, pe.cx, pe.y);                                 // GLPayloadEvaluation extends PayloadEvaluation
  s += inh(pe.x + 60, pe.b, cm.cx, cm.y, [[pe.x + 60, 284], [cm.cx, 284]]);
  s += inh(pe.r - 60, pe.b, ct.cx, ct.y, [[pe.r - 60, 284], [ct.cx, 284]]);
  s += inh(pe.cx, pe.b, ev.cx, ev.y, [[pe.cx, 284], [pe.cx - 4, 284], [pe.cx - 4, ev.y]]);
  s += edge([[pe.x, 160], [pl.r, 160]], 'reads facts', { at: [275, 154], head: 'edO', dash: true });
  s += edge([[pe.x, 300], [pf.r + 0, 300]], 'uses', { at: [275, 294], head: 'edO', dash: true });
  s += edge([[ev.x, 470], [cx.r, 470]], 'creates one per run', { at: [275, 464], head: 'edO', dash: true });
  s += edge([[ev.r, 500], [676, 500], [676, 150], [en.x, 150]], 'owns', { at: [680, 400], anchor: 'middle', head: 'edA', start: 'edC' });
  s += edge([[en.cx, en.b], [ca.cx, ca.y]], 'cat', { at: [en.cx + 6, 262], anchor: 'start', head: 'edA', start: 'edC' });
  s += edge([[en.r, 175], [988, 175], [988, 520], [pr.r, 520]], '', { head: 'edO', dash: true });
  s += text(984, 446, 'creates one per rule run', 'ed-lbl', 'end');
  const note = `<p class="ed-hint">The class diagram follows UML. A hollow triangle is inheritance, a filled diamond is ownership, an open arrow on a dashed line is use. Workers compensation payloads use PayloadEvaluation. A general liability payload uses GLPayloadEvaluation, which also inherits from GLEvaluation (a subclass of Evaluation in builder/evaluate.py).</p>`;
  return fig(6, 'Classes of the payload route and of the rule runner', s, 1000, 650, ['in', 'cfg', 'code'], note);
}

// ---------------------------------------------------------------- figure 7: the premium chain
function fig7() {
  let s = frame(10, 8, 980, 262, 'Rating unit: each 12-month unit of a long policy runs the whole chain with the rates of its first day');
  const X = i => 30 + i * 194, W = 164;
  const row1 = [['PS-MANUAL', 'exposure times rate', 'code'], ['PS-EXPERIENCE-MOD', 'experience modification', 'code'], ['Charges and credits', 'seven rules, see below', 'cfg'], ['PS-STANDARD', 'standard premium', 'code']];
  row1.forEach((b, i) => { s += node(null, X(i), 40, W, 52, b[2], b[0], [b[1]]); if (i) s += edge([[X(i) - 30, 66], [X(i), 66]], ''); });
  const row2 = [['PS-DISCOUNT', 'premium discount', 'code'], ['PS-EXPENSE-CONSTANT', 'expense constant', 'code'], ['PS-TERRORISM', 'terrorism charge', 'code'], ['PS-MINIMUM', 'minimum premium', 'code'], ['Final premium', 'for the unit', 'out']];
  row2.forEach((b, i) => { s += node(null, X(i), 140, W, 52, b[2], b[0], [b[1]]); if (i) s += edge([[X(i) - 30, 166], [X(i), 166]], ''); });
  s += edge([[X(3) + W / 2, 92], [X(3) + W / 2, 116], [X(0) + W / 2, 116], [X(0) + W / 2, 140]], 'standard premium to discount', { at: [500, 110] });
  s += text(30, 232, 'Charges and credits, in sequence order: CONSTRUCTION-WAGE-CREDIT, PREMIUM-CREDIT-VERIFICATION, ASSIGNED-RISK, VOLUNTARY-COMPENSATION,', 'ed-s');
  s += text(30, 247, 'SCHEDULE-RATING-AT-AUDIT, INCREASED-LIMITS-CHARGE, WAIVER-OF-SUBROGATION-CHARGE. A rule with no version in force or no input adds no step.', 'ed-s');
  s += text(500, 292, 'The units add up to the premium of the policy.', 'ed-s', 'middle');
  return fig(7, 'Premium chain for workers compensation and the rating unit loop', s, 1000, 302, ['code', 'cfg', 'out']);
}

// ---------------------------------------------------------------- figure 8: the review item states
function fig8() {
  let s = '';
  s += `<circle class="ed-dot" cx="24" cy="70" r="7"/>`;
  s += node(null, 60, 40, 130, 60, 'bad', 'Raised', ['a rule or the', 'date check writes it']);
  s += node(null, 240, 40, 130, 60, 'bad', 'Open', ['listed in the result,', 'outcome on hold']);
  s += node(null, 420, 40, 140, 60, 'in', 'Decided', ['auditor names the', 'item and a decision']);
  s += node(null, 610, 40, 140, 60, 'code', 'Applied', ['facts changed', 'in memory']);
  s += node(null, 800, 40, 140, 60, 'out', 'Answered', ['override recorded,', 'item closed']);
  s += `<circle class="ed-dot" cx="968" cy="70" r="9"/><circle cx="968" cy="70" r="5" fill="var(--surface-panel)"/>`;
  s += edge([[31, 70], [60, 70]], '');
  s += edge([[190, 70], [240, 70]], 'listed', { at: [215, 64] });
  s += edge([[370, 70], [420, 70]], 'decision', { at: [395, 64] });
  s += edge([[560, 70], [610, 70]], 'apply', { at: [585, 64] });
  s += edge([[750, 70], [800, 70]], 'run again', { at: [775, 64] });
  s += edge([[940, 70], [959, 70]], '');
  s += edge([[305, 40], [305, 12], [345, 12], [345, 40]], 'no decision', { at: [325, 8], head: 'edA' });
  s += text(490, 126, 'assign_period: the record covers these dates. resolve_conflict: this statement holds.', 'ed-s', 'middle');
  s += text(490, 141, 'confirm: the item stands as it is, with no change to the result.', 'ed-s', 'middle');
  return fig(8, 'States of one review item', s, 1000, 156, ['bad', 'in', 'code', 'out']);
}

// ---------------------------------------------------------------- figure 9: the key route and the engine route
function fig9() {
  let s = '';
  s += node(null, 20, 30, 210, 54, 'bad', 'Case plan and truth', ['read by the answer key only']);
  s += node(null, 20, 230, 210, 54, 'in', 'Payload', ['read by the engine']);
  s += node(null, 300, 30, 220, 54, 'code', 'Key front end', ['Evaluation, reads the plan']);
  s += node(null, 300, 230, 220, 54, 'code', 'Engine front end', ['PayloadEvaluation, reads the payload']);
  s += node(null, 600, 100, 250, 114, 'cfg', 'Shared', ['rule records and rule functions,', 'premium chain, result assembly,', 'reference tables']);
  s += node(null, 600, 20, 250, 44, 'out', 'Key result', ['expected/result.json']);
  s += node(null, 600, 250, 250, 44, 'out', 'Engine result', ['written by the runner']);
  s += node(null, 872, 120, 120, 74, 'code', 'Compare', ['compare_to_key.py']);
  s += edge([[230, 57], [300, 57]], 'plan facts', { at: [265, 51] });
  s += edge([[230, 257], [300, 257]], 'payload facts', { at: [265, 251] });
  s += edge([[520, 57], [600, 130]], 'facts', { at: [545, 84], anchor: 'middle' });
  s += edge([[520, 257], [600, 184]], 'facts', { at: [545, 232], anchor: 'middle' });
  s += edge([[725, 100], [725, 64]], 'key route', { at: [733, 86], anchor: 'start' });
  s += edge([[725, 214], [725, 250]], 'engine route', { at: [733, 236], anchor: 'start' });
  s += edge([[850, 42], [932, 42], [932, 120]], '', {});
  s += edge([[850, 272], [932, 272], [932, 194]], '', {});
  s += text(992, 214, 'differences', 'ed-s', 'end');
  s += text(992, 228, 'with a note', 'ed-s', 'end');
  return fig(9, 'The two routes to one result and their comparison', s, 1000, 320, ['in', 'cfg', 'code', 'out', 'bad']);
}

// ---------------------------------------------------------------- figure 10: matching and party intelligence
const MATCH = {
  parts: [{ name: 'Payload', sub: 'parties', kind: 'in' }, { name: 'Request builder', sub: 'matching_request.py', kind: 'ext' }, { name: 'MDM service', sub: 'mdm_service.py', kind: 'ext' }, { name: 'Party master', sub: 'parties.json', kind: 'cfg' },
    { name: 'Party intelligence', sub: 'party_intelligence.py', kind: 'ext' }, { name: 'Audit result', sub: 'from the audit', kind: 'out' }],
  msgs: [
    { from: 1, to: 0, text: 'read the parties', d: 'The builder reads the parties of the payload: names, addresses, identifiers and officers. It reads nothing else, so the request holds identity only.' },
    { from: 1, to: 2, text: 'MDM request', d: 'The request goes to the matching service.' },
    { from: 2, to: 3, text: 'match, read members of groups', d: 'The service matches each party to a party in the master by identifier, then by name and address, then by name. Where a party belongs to a group of related parties, it reads the members of the group. It does not read the pattern, action or reason stored with the group.' },
    { from: 3, to: 2, text: 'matches, members', ret: true, d: 'A party with no match comes back as <code>not_resolved</code> and has no master identifier, so party intelligence has nothing to link it to. A match by name alone is <code>partial</code>.' },
    { from: 2, to: 4, text: 'MDM response', d: 'The response lists each party with its resolution status, how it matched and a confidence, plus the related parties found and the pairs known to be different.' },
    { from: 5, to: 4, text: 'outcome, findings, prior flags', d: 'Party intelligence also receives the audit result and the flags raised on earlier audits. It opens no file.' },
    { from: 4, to: 4, text: 'decide()', d: 'The function decide(request, response, audit, flags) decides the patterns, such as successor evasion, undeclared affiliation, holding company, project entity, officer network or family enterprise, and the action for each.' },
    { from: 4, to: 5, text: 'flags and actions', ret: true, d: 'The flags go out beside the audit result. They do not change the premium, because the audit set it before either step ran.' },
  ],
};
function fig10() {
  const d = seq(MATCH);
  return fig(10, 'Sequence of the matching service and party intelligence', d.svg, d.w, d.h, ['in', 'cfg', 'ext', 'out'], steps(MATCH.msgs, 'match'), 'ed-seq');
}

// ---------------------------------------------------------------- the page
const HEAD = [
  ['overview', 'Overview of the audit engine'],
  ['terms', 'Terms used on this page'],
  ['context', 'Context of the audit engine'],
  ['schematic', 'Solution schematic of the audit engine'],
  ['follow', 'Worked example of the New York weekly pay cap'],
  ['live', 'Rule record, reference table and version selection by date'],
  ['run', 'Sequence of one engine run'],
  ['one-rule', 'How the rule runner handles one rule'],
  ['review-items', 'Review items and auditor decisions'],
  ['review', 'Sequence when a rule cannot conclude and an auditor decides'],
  ['classes', 'Classes of the payload route'],
  ['chain', 'Premium chain and rating units'],
  ['where', 'Where each behaviour is configured'],
  ['routes', 'Key route and engine route compared'],
  ['after', 'Sequence of matching and party intelligence after the audit'],
  ['limits', 'Limits of the engine'],
];
const h2 = id => `<h2 id="${id}">${esc(HEAD.find(h => h[0] === id)[1])}</h2>`;

function body() {
  return `<div class="ed">${DEFS}
<nav class="ed-toc" aria-label="On this page">${HEAD.map(h => `<a data-scroll="${h[0]}">${esc(h[1])}</a>`).join('')}</nav>
${h2('overview')}
<p>The audit engine reads the facts of one workers compensation or general liability audit and works out the audit result: what the premium should have been, why it differs from the estimate, and what still needs a person. It reads two things. The payload is a file that holds the facts of the audit. The reference pack holds the rules and the numbers, as <span data-count="rules">100</span> rule records and <span data-count="tables">42</span> reference tables. The engine makes no model calls and keeps no state between runs.</p>
<p>A rule record is a YAML file that says when one rule applies, which facts and tables it may read and what it writes. A reference table is a CSV file of rates, limits and class codes, and each row carries the dates it applies to. A rule function is a Python function that does the calculation for one rule and is named in its record. The rates, limits and class codes are in the tables, and the states and dates a rule applies to are in its record. The engine loads the records, orders them, chooses a version by date, hands each function only the table rows its record lists and collects what the functions write.</p>
<p>When the engine cannot decide something, it does not guess. It writes a review item, which is a question for a person, and the audit goes to an auditor. The auditor's answers are fed back in and the engine runs a second time. This arrangement, where software does the work and a person settles what it cannot, is called human in the loop, shortened to HiTL in this project. The section on review items shows what a question and an answer look like.</p>
<p>Several terms on this page are specific to this project, such as profile, stage, applies_when and when_missing. The next section defines each one with an example. After that, the context diagram and the solution schematic show the parts and what crosses between them. A worked example then follows one rule from the payload to the premium. The sequence diagrams show what happens in time, including the path where a rule cannot conclude. The last sections list where each kind of behaviour is set and what the engine does not cover.</p>

${h2('terms')}
<p>Each term below is used on this page in the sense given here. The example column names a real file or value in the project.</p>
<table><thead><tr><th>Term</th><th>Meaning</th><th>Example</th></tr></thead><tbody>
<tr><td>Payload</td><td>One JSON file that holds every fact of one audit: the policy, the workers and their pay, the records received, the billing. It is the only case file the engine reads.</td><td><code>cases/c02-restaurant-group/expected/payload.json</code></td></tr>
<tr><td>Value envelope</td><td>The way each fact is stored in the payload: a status, the text as printed, the value, a confidence, the source it was read from and the period it is valid for.</td><td>The name of worker 101, read from document D016, sheet Payroll Register, cell C6, valid on 2025-01-03</td></tr>
<tr><td>Status</td><td>Whether the fact was stated in a record, missing (looked for and not found) or inferred (worked out from other values).</td><td><code>"status": "stated"</code></td></tr>
<tr><td>Reference pack</td><td>All the rule records and all the reference tables.</td><td><code>reference/rules</code> and <code>reference/data</code></td></tr>
<tr><td>Rule record</td><td>A YAML file that describes one rule: what it is for, the states and dates it applies to, the facts it reads, the tables it may read and the function that does the calculation.</td><td><code>reference/rules/NY-PAYROLL-LIMITATION.yaml</code></td></tr>
<tr><td>Rule function</td><td>The Python function that does the calculation of one rule. A record names its function, and the function is tied to the record with the marker <code>@rule("ID")</code>.</td><td><code>ny_payroll_limitation</code> in <code>tools/builder/rules_payroll.py</code></td></tr>
<tr><td>Reference table</td><td>A CSV file of numbers or codes with the dates each row applies to, so one table holds several years of values.</td><td><code>reference/data/ny_payroll_limitation.csv</code>: the weekly pay cap for New York, one row for each period</td></tr>
<tr><td>Stage</td><td>A group of rules of one kind that run together. The stages run in a fixed order: date check, check, classification, exposure adjustment, finding, premium step, outcome and collectability.</td><td>The exposure adjustment stage holds the rules that add to or take out of payroll</td></tr>
<tr><td>Version of a rule</td><td>A dated edition of a rule. A record lists its versions, each with an <code>effective_from</code> date (inclusive) and an <code>effective_to</code> date (exclusive, empty while in force).</td><td>NY-PAYROLL-LIMITATION has version 1.0, in force from 2024-01-01</td></tr>
<tr><td>Selection date, or effective_basis</td><td>The date of the audit that decides which version of a rule is used. The usual choice is policy_effective_date, the day the policy began.</td><td>A policy effective 2025-09-01 gets the version in force on that day</td></tr>
<tr><td>applies_when</td><td>An optional extra condition on a version. It is a short expression over facts the engine has worked out about this audit, such as the state, the line, the rating plan, noncompliant, has_stop_gap and blocked. If the condition is false the rule does not run. The expression language is in <code>reference/rules/EXPRESSIONS.md</code>.</td><td>PS-STOP-GAP has <code>applies_when: has_stop_gap</code>, so the stop gap charge is calculated only for a policy that has stop gap exposure</td></tr>
<tr><td>Input and when_missing</td><td>An input is a fact a rule reads, given as a path in the payload. <code>when_missing</code> says what the rule runner does if the evaluation gives the rule no value for a required input. With skip, the rule does not run and is only noted. With hold or request_records, the rule does not run and the trace shows it as held. With use_default, the function runs and applies its own default.</td><td>The New York limitation skips when there is no weekly pay. CHK-COMPLETENESS holds when the list of received records is absent</td></tr>
<tr><td>depends_on and sequence</td><td>How rules of one stage are ordered. A rule runs after the rules it depends on. Among rules that are ready, the lower sequence number runs first, then the id in alphabetical order.</td><td>NY-PAYROLL-LIMITATION has sequence 60 and depends on nothing</td></tr>
<tr><td>Rule set profile</td><td>A small file with four on or off switches. Each switch turns on one optional rule that a carrier may or may not want. A case with no profile file has all four off. The result records which profile was used.</td><td><code>profile.json</code> with <code>"principal_business": true</code> turns on the PRINCIPAL-BUSINESS rule</td></tr>
<tr><td>Exposure</td><td>The amount the premium is charged on. For workers compensation it is payroll by state and class code.</td><td>Payroll of 620,000 in class 9082 in Tennessee</td></tr>
<tr><td>Finding</td><td>A reason the audited premium differs from the estimate. Each kind has an id.</td><td>F3 wrong classification, F5 uninsured subcontractor, F8-OT overtime premium excluded</td></tr>
<tr><td>Check</td><td>One of ten fixed checks the engine records for every audit: setup, scope, completeness, reconciliation, workers, exposure measures, location, classification, premium and outcome. Each ends as passed or as raised findings.</td><td><code>{"check_id": "setup", "result": "passed"}</code></td></tr>
<tr><td>Rule id prefix</td><td>The start of a rule id tells its kind. PS- is a premium step, for example PS-MANUAL (manual premium). CHK- is a check, for example CHK-SETUP. OUT- is an outcome rule, for example OUT-DECISION. Findings have ids that start with F, such as F3. Review item ids start with RV-. Other rules have a plain name, such as NY-PAYROLL-LIMITATION.</td><td>PS-MANUAL, PS-EXPERIENCE-MOD, PS-STANDARD, PS-MINIMUM</td></tr>
<tr><td>Premium step</td><td>One line of the calculation from manual premium to final premium. Rules of this kind have ids that start with PS-.</td><td>manual_premium, then experience_mod</td></tr>
<tr><td>Outcome</td><td>A code that says what happens to the audit next.</td><td><code>complete_auditor_review</code></td></tr>
<tr><td>Review item</td><td>A question the engine writes when it cannot conclude. It has an id, a text that says what to decide and the role that confirms it.</td><td>RV-E2: Confirm whether Copper Kettle Catering LLC should be added as a named insured, and from what date</td></tr>
<tr><td>Auditor decision</td><td>A person's answer to one review item, in a small file. It gives the engine a fact it did not have. It never changes a rule or a table.</td><td><code>cases/c02-restaurant-group/hitl.json</code></td></tr>
<tr><td>Override</td><td>The entry in the result that records an auditor decision, with the original output and the new output.</td><td>A confirmed item shows as confirmed, with no change to the result</td></tr>
<tr><td>Trace</td><td>The list in the result of every rule that ran, with the version chosen, the facts read, the table rows read and what it wrote.</td><td><code>{"rule_id": "CHK-COMPLETENESS", "version": "1.0", ...}</code></td></tr>
<tr><td>Run context, or ctx</td><td>The working area one run shares. Rule functions write findings, adjustments, premium steps, flags and review items into it, and the result is assembled from it.</td><td>The object of class <code>Ctx</code></td></tr>
<tr><td>Answer key</td><td>The expected result of a case, written when the case was built. The engine never reads it. A test compares it with the engine result afterwards.</td><td><code>cases/c02-restaurant-group/expected/result.json</code></td></tr>
</tbody></table>

${h2('context')}
<p>Figure 1 shows what crosses the boundary of the engine. The engine takes in the payload, the reference pack, the profile and the auditor decisions, and it writes the audit result. The answer key is outside the boundary. The engine does not read it, and a test compares it with the engine result after a run.</p>
${fig1()}
<table><thead><tr><th>Item</th><th>What it is</th><th>Where it comes from</th><th>Where it lives</th></tr></thead><tbody>
<tr><td>Payload</td><td>The facts of one audit. Each value has a status, the text as printed, a source and the period it is valid for.</td><td>Built from the records an auditor receives, which are documents and carrier system extracts. Each value points back to its document box or system record.</td><td><code>cases/&lt;case&gt;/expected/payload.json</code>, format <code>schemas/premium_audit.payload.v0.4.schema.json</code></td></tr>
<tr><td>Reference pack</td><td>The rule records and the reference tables, by state and date.</td><td>Written and maintained by the people who own the rules. Each record names its owner and cites its authority, such as a bureau rule or a carrier filing.</td><td><code>reference/rules</code> and <code>reference/data</code></td></tr>
<tr><td>Rule set profile</td><td>Four on or off switches for optional rules: correction_timing, refund_deadline, principal_business and classification_wording.</td><td>Set by the carrier for a case. A case with no file has all four off.</td><td><code>cases/&lt;case&gt;/profile.json</code></td></tr>
<tr><td>Auditor decisions</td><td>Answers to review items. Each names an item and says assign_period, resolve_conflict or confirm.</td><td>A person in the role the item names. In the demonstration, the presenter acts as the auditor in the Review tab, or the case's answer sheet plays the auditor.</td><td><code>cases/&lt;case&gt;/hitl.json</code> for an answer sheet, or the run folder for decisions taken in the page</td></tr>
<tr><td>Audit result</td><td>The outcome, the findings, the checks, the exposure by state and class, the premium steps, the review items, the records requests and the trace.</td><td>Written by the engine.</td><td>Format <code>schemas/premium_audit.result.v0.3.schema.json</code></td></tr>
</tbody></table>

${h2('schematic')}
<p>Figure 2 is the whole solution on one page. Inputs are on the left, the engine is in the middle, the result is on the right and the two steps that follow the audit are along the bottom. The colours separate what you configure from what is code. Select any box to read what it does, where its files are, what it reads and what it writes.</p>
${fig2()}
<p>Read the schematic from left to right. The runner reads the payload through the payload reader and applies any auditor decisions. The payload evaluation turns the payload into exposure and into the facts each stage needs. The rule records and the reference tables go into the rule runner, which calls one rule function for each rule. The functions write into the run context. The premium chain and the result assembly turn that context into the result. The guard watches every file the run opens.</p>
<p>The rule runner is the class <code>Engine</code> in <code>tools/builder/rules.py</code>. This page uses the name rule runner for it in prose and in the sequence diagrams.</p>

${h2('follow')}
<p>This example follows one rule, the New York weekly pay cap, from the payload to the premium. The rule says that in eligible construction classes, an employee's pay counts toward payroll only up to a weekly limit. The dollar figures in step 6 are an illustration. The cap, the dates and the names are the ones in the project's files.</p>
<ol>
<li>The payload holds each worker's pay components, with the class code, the project type of the job site and the dates the pay covers.</li>
<li>The payload evaluation turns those pay components into one amount for each employee and week, with the class code and project type. This is the input named <code>weekly_pay</code> in the rule record. The record gives its path in the payload as <code>workers[*].weekly_pay[*].amount</code>, and sets <code>when_missing: skip</code>, so a policy with no weekly pay data does not run this rule.</li>
<li>The rule runner opens the record NY-PAYROLL-LIMITATION. The jurisdiction lists New York only, so the rule is skipped for any other state. It has one version, in force from 2024-01-01 with no end date, and the selection date is the policy effective date. A New York policy effective 2025-09-01 gets version 1.0.</li>
<li>The runner calls <code>ny_payroll_limitation</code> and gives it a reader for two tables, the two the record lists: <code>ny_payroll_limitation</code> and <code>class_codes</code>.</li>
<li>The function asks the first table for the New York row in force on 2025-09-01. That is the row from 2025-07-01 to 2026-06-30, with a weekly cap of 1,833.63. Policies effective from 2026-07-01 get a different row, 1,922.25, with no change to the function.</li>
<li>For each weekly amount, the function skips one and two family residential work and skips classes that are not in the Contracting industry group in <code>class_codes</code>. If a week's pay is 2,000.00 in an eligible class, it writes an exposure adjustment of minus 166.37, which is 2,000.00 less 1,833.63. If a class is not in the New York class table at all, it cannot tell whether the cap applies, so it writes a review item and does not guess.</li>
<li>The runner writes a trace entry that names the rule, the version, the selection date, the two tables and the rows read, and the amount excluded.</li>
<li>The adjustment lowers the audited payroll for that class. The premium chain then multiplies the audited payroll by the rate and carries on to the final premium. The finding for the pay component adjustment appears in the result with the premium change it caused.</li>
</ol>

${h2('live')}
<p>The record and the rows in that example are data you can read and change without touching code. The viewer below loads a real record and its tables from this application. Choose any of the rules. When you enter a policy effective date, the viewer highlights the version and the table row the engine would pick for that date.</p>
<div class="ed-live" id="ed-live"><p class="edl-small">Loading the rule.</p></div>
<p>In the viewer, the record holds the dated versions, the states, the facts the rule reads and the tables it may read. The table holds the numbers, each row with the dates it applies to. The function, named in the record, holds the method. For the New York limitation that is how pay is capped for each week, which classes are eligible and what goes to review when a class is not in the table. Adding a table row with a new <code>effective_from</code> changes the premium of policies from that date and changes no code.</p>

${h2('run')}
<p>Figure 3 follows one engine run on a payload with no review items. Select a step in the list or on the diagram to highlight it. The step list holds the detail that does not fit on the arrows.</p>
${fig3()}

${h2('one-rule')}
<p>The loop in step 8 to step 15 of Figure 3 runs once for each rule. Figure 4 shows what the rule runner decides for one rule, including the ways a rule produces no output. Three terms from the glossary matter here. A version is in force when its dates contain the selection date and its applies_when condition, if it has one, is true. A required input is missing when the evaluation gives the rule no value for it. The record's when_missing setting for that input then decides between skip, hold and use_default.</p>
${fig4()}
<p>A rule that is skipped for a missing input and a rule that holds both leave the function uncalled. The difference is that a held rule appears in the trace, marked held, and a skipped rule is only noted. A record uses hold for an input without which the result would be wrong, and skip for an input that only matters when it is present.</p>

${h2('review-items')}
<p>A review item is a question the engine writes when it cannot conclude. Its parts are an id, a text that says what to decide, a field that points to the fact in question and who_confirms, the role that should answer. One real item is RV-E2 in case c02: Confirm whether Copper Kettle Catering LLC should be added as a named insured, and from what date. Its who_confirms is underwriting. Figure 8 shows the life of an item.</p>
${fig8()}
<p>Items come from three places, and the id shows which. An id that starts RV-DATE- means that a document or record has no date, so the engine cannot tell which policy period its figures belong to. An id that starts RV-CONFLICT- means that two records give different values for the same fact, such as two addresses for one company. Any other id, such as RV-E2 or RV-PRINCIPAL-BUSINESS-tie, comes from a rule that needs a person to confirm something.</p>
<p>An auditor decision is the answer to one item. A person in the named role makes it. In the demonstration, the presenter acts as the auditor in the Review tab of the step bar. For a case that has an answer sheet, the presenter can instead have the sheet play the auditor. The answer sheet is the file <code>hitl.json</code> in the case folder. On the command line the same file goes in with the option <code>--decisions</code>. A decision is a small record, checked against <code>schemas/hitl.decisions.v0.1.schema.json</code>. This is the decision for RV-E2:</p>
<pre>{
  "item_id": "RV-E2",
  "decision": "confirm",
  "decided_by": "Underwriting manager",
  "decided_on": "2026-12-01",
  "reason": "Underwriting will review adding Copper Kettle Catering LLC as a named insured ..."
}</pre>
<table><thead><tr><th>Decision</th><th>Used for</th><th>What the engine does with it</th></tr></thead><tbody>
<tr><td>assign_period</td><td>An item whose id starts RV-DATE-. It carries a period with a from date and a to date.</td><td>Puts that period on every fact read from the undated record. The date check then counts those facts.</td></tr>
<tr><td>resolve_conflict</td><td>An item whose id starts RV-CONFLICT-. It names which statement holds.</td><td>Treats the conflict as settled, in favour of the statement named.</td></tr>
<tr><td>confirm</td><td>Any item. The person acknowledges it as it stands.</td><td>Changes nothing. The result records that the item was confirmed.</td></tr>
</tbody></table>
<p>The engine does not stop and wait for the person. It runs once and writes the items. The decisions go into a second run. In that second run, the runner applies each decision to the copy of the payload held in the engine's memory. The file <code>payload.json</code> on disk is never changed. The result then lists each decision as an override, with the original output and the new output, and an item that was answered is no longer open. A decision changes the facts the date check reads. It never changes a rule record or a reference table, so the same rules and the same tables produce the new result.</p>

${h2('review')}
<p>Figure 5 shows the path when a rule function meets a case it cannot decide, and how the auditor's answer lets the engine produce a final result. The step list uses the terms defined above.</p>
${fig5()}

${h2('classes')}
<p>The sequences call the classes in Figure 6. <code>Evaluation</code> is the base class and holds the premium chain and the result assembly. <code>PayloadEvaluation</code> adds the classification and contractor mixins and reads its facts from the <code>Payload</code>. A mixin is a class that adds a group of methods to another class. The answer key route uses <code>Evaluation</code> too, which is why the two routes share the rules.</p>
${fig6()}
<table><thead><tr><th>Class</th><th>File</th><th>Job</th></tr></thead><tbody>
<tr><td>Payload</td><td><code>tools/engine/reader.py</code></td><td>Reads the payload once and exposes the period, states, carrier and entities.</td></tr>
<tr><td>PayloadEvaluation</td><td><code>tools/engine/evaluation.py</code></td><td>Builds exposure from the payload and runs the stages.</td></tr>
<tr><td>ClassificationMixin</td><td><code>tools/engine/classification.py</code></td><td>Sets the audited class of each worker.</td></tr>
<tr><td>ContractorMixin</td><td><code>tools/engine/contractors.py</code></td><td>Adds exposure from subcontractors, leased labor, vehicles and other states.</td></tr>
<tr><td>Evaluation</td><td><code>tools/builder/evaluate.py</code></td><td>Holds the stage order, the premium chain and the result assembly, shared with the key route.</td></tr>
<tr><td>Engine, Catalogue, ParamReader</td><td><code>tools/builder/rules.py</code></td><td>The rule runner: loads records, selects versions, limits table reads and writes the trace.</td></tr>
<tr><td>Ctx</td><td><code>tools/builder/evaluate.py</code></td><td>The run context the functions write into.</td></tr>
</tbody></table>

${h2('chain')}
<p>The premium comes from an ordered chain of rules, shown in Figure 7. The order of the chain is a list in <code>evaluate.py</code>. The ids start with PS-, short for premium step. Each step is still a rule with its own record, version dates and table rows, so its rates and its applicability are configuration.</p>
${fig7()}
<p>A policy longer than one year and 16 days is rated in 12-month units. Each unit runs the whole chain with the rates of its first day, and the unit premiums add up to the premium of the policy.</p>

${h2('where')}
<p>The table lists what to change for each kind of behaviour. Only the method of a calculation, the stage order and the premium chain order are code. Everything else is a record, a table row or a profile switch.</p>
<table><thead><tr><th>To change</th><th>Edit</th><th>Kind</th></tr></thead><tbody>
<tr><td>A rate, loss cost, limit, deadline or class code</td><td>A row in <code>reference/data/*.csv</code>, with its <code>effective_from</code> and <code>effective_to</code></td><td>Configuration</td></tr>
<tr><td>The states and dates a rule applies to</td><td>The record's <code>jurisdiction</code> and its dated <code>versions</code></td><td>Configuration</td></tr>
<tr><td>An extra condition for a rule to run</td><td>The version's <code>applies_when</code> expression</td><td>Configuration</td></tr>
<tr><td>The facts and tables a rule reads</td><td>The record's <code>inputs</code> and <code>parameters</code>. A read of a table outside the list stops the run</td><td>Configuration</td></tr>
<tr><td>What a rule does when a fact is missing</td><td>The input's <code>when_missing</code>: skip, hold, request_records or use_default</td><td>Configuration</td></tr>
<tr><td>The order of rules within a stage</td><td>The record's <code>depends_on</code> and <code>sequence</code></td><td>Configuration</td></tr>
<tr><td>Which optional rules run for a case</td><td>The case's <code>profile.json</code>, four on or off switches</td><td>Configuration</td></tr>
<tr><td>The method of a calculation</td><td>The rule function in <code>tools/builder/rules*.py</code>, and a new record version</td><td>Code</td></tr>
<tr><td>The order of the stages and of the premium chain</td><td>The lists in <code>tools/builder/evaluate.py</code></td><td>Code</td></tr>
<tr><td>A new rule</td><td>A record, a function bound with <code>@rule("ID")</code>, and any table rows. The catalogue refuses to load when a record has no function or a function has no record</td><td>Both</td></tr>
</tbody></table>
<p>Each record also carries its authority: the layer (statute, bureau rule, carrier filing or carrier guideline), the source cited and the owner. Where two rules apply to the same facts, the higher layer outranks the lower.</p>

${h2('routes')}
<p>The answer key is the expected result of a case, written when the case was built, from the case plan. The case plan is the file that lists the facts the case was built from. The answer key is a test fixture. It is never an input to the engine and never part of a result. The engine computes its own result from the payload, and a test then compares the two. Figure 9 shows the shared parts. The rule functions, the rule records, the premium chain and the result assembly are the same code, so a difference between the routes comes from the front end: the facts the payload carries, or a rule choice.</p>
${fig9()}
<p>The comparison covers the premium, the findings, the checks, the review items, the records requests and which rules ran and how often. It lists each difference with a written note. A note says that the payload lacks a fact the key had (input gap), that the two routes follow different rules by design (design choice), or that the key does not recompute something after a decision (key limitation). The notes are in <code>tools/engine/accepted/</code>.</p>

${h2('after')}
<p>The audit sets the premium. Matching and party intelligence follow it, and neither changes the premium. MDM stands for master data management, the step that decides which parties in different records are the same real company or person. Figure 10 shows the order. The request is built from the payload alone, the matching service answers who is who, and party intelligence decides the patterns and the actions.</p>
${fig10()}

${h2('limits')}
<p>The audit result always comes from the engine, which reads the payload and the reference pack and nothing else. The answer key is a separate file, written when a case was built, that a test uses to check the engine. It plays no part in producing a result. The answer key was built from the full case plan, which holds some facts that never reached the payload. For that reason the key can apply a rule or a check that the engine cannot, because the engine lacks a fact the rule needs. Each row below is such a gap, a place where the engine takes a different route, or the status of the rules and tables themselves. Case names use the W numbers of the case library.</p>
<table class="wide"><thead><tr><th>Limit</th><th>What it means</th><th>What the engine does today</th><th>What would have to be built</th></tr></thead><tbody>
<tr><td>Dual wage check (W4)</td><td>Some states split a class into two by the employee's regular hourly wage. In California, electrical wiring is class 5140 for a regular hourly wage of 36.00 or more and class 5190 below that. A worker in the wrong class of the pair is a classification error.</td><td>No rule checks it. Only the case builder checks it, in <code>check_dual_wage</code>, and it stops the build of a case that has a worker on the wrong side. The audit engine never tests a worker's class against the wage.</td><td>A rule record and function that read each worker's regular hourly wage and class from the payload, and the dual wage columns of the <code>class_codes</code> table. The rule would raise the wrong classification finding, or request records where the wage cannot be verified from the records received.</td></tr>
<tr><td>Subcontractor class of work, MULTIPLE-BASIC-CLASSES (W1)</td><td>A second basic class stands only when the operation is separate and distinct, not incidental to the first and kept in separate payroll records. An insured subcontractor is classed by the subcontractor's own work.</td><td>The answer key for W1 applies the rule to three insured subcontractors and it moves nothing. The engine cannot apply it, because the payload does not say what class each subcontractor's work is in. The engine's own result has the same premium and findings as the key.</td><td>A field in the payload for the class of each insured subcontractor's work, filled when the payload is built, and a call in the evaluation that passes those operations to the rule.</td></tr>
<tr><td>Class wording, CLASSIFICATION-WORDING (W10)</td><td>A class description uses words such as includes, No, NOC (not otherwise classified) and to be separately rated. The rule reads those words against the activity the employer says it performs, and decides whether the activity is in the class, not in the class or rated separately.</td><td>The answer key for W10 applies the rule to the activity the employer describes for class 3632, grinding. The engine cannot apply it, because the payload does not hold that activity. The engine's own result has the same class and premium as the key.</td><td>A field in the payload for the activity the employer describes for each class, and a call in the evaluation that passes it to the rule.</td></tr>
<tr><td>Overtime printed inside regular hours (W4)</td><td>A payroll register can show a check with 90 regular hours and no overtime hours, when the hours include overtime. The premium part of overtime is excluded from payroll, so the audit needs the overtime by employee.</td><td>The payload keeps hours as totals over a run of checks, so the engine cannot see that a single check exceeds the regular hours. The answer key requests a register that shows overtime by employee. The engine does not raise that request.</td><td>Hours for each check in the payload, and a rule that compares each check's regular hours with the state threshold and requests the records when one exceeds it.</td></tr>
<tr><td>Class from duties (W18)</td><td>When a worker's clerical class does not hold because the worker spends time at client sites, someone must decide which class applies to the work.</td><td>The payload holds the position description, such as travel to client sites and repair of hardware. No rule maps duties to a class. The engine finds that the clerical exception fails, finds no governing class and writes a review item. The key holds a class written with the case. The premium is the same, but the outcome is an auditor review where the key completes.</td><td>A reference table that maps duties or operations to classes, and a rule that reads it. The auditor decision for this item would then become a fallback.</td></tr>
<tr><td>Payroll with no check dates (W13)</td><td>An acquired company's payroll arrives as quarterly summaries that print no check dates, and its endorsement took effect in the middle of a quarter.</td><td>The engine splits that quarter at the endorsement date in proportion to days. The key splits it by the check dates of its own payroll record. The final premium differs by 6.82 (15,715.44 against 15,708.62).</td><td>Nothing, if a split by days is the accepted method. If the carrier requires check dates, the rule would request the dated payroll records first.</td></tr>
<tr><td>Draft status of the rules and tables</td><td>All 100 rule records have the status draft. Where a record rests on a licensed manual, it cites the rule number and the reading has not been checked against the licensed text. Each table row carries a <code>verified</code> flag: public_fact, needs_licensed_confirmation or design_decision. At this release 2,633 rows need licensed confirmation, 720 are design decisions and 415 are public facts.</td><td>The engine runs on the drafts and the result shows the reference pack version. Nothing marks a result as resting on unconfirmed values.</td><td>Review of each record and of the table rows by someone with the licensed manuals, a change of status once confirmed, and a rule in the result assembly that lists the unconfirmed rows a result used.</td></tr>
</tbody></table>
</div>`;
}

// ---------------------------------------------------------------- behaviour: opening a part, stepping a sequence, the live rule viewer
function detail(id) {
  const p = PARTS[id]; if (!p) return '';
  const row = (k, v) => v ? `<dt>${k}</dt><dd>${esc(v)}</dd>` : '';
  return `<h4>${esc(p.name)}<span class="tag ${p.tag[0]}">${esc(p.tag[1])}</span></h4><p>${esc(p.what)}</p><dl>${row('Where', p.where)}${row('Reads', p.reads)}${row('Writes', p.writes)}</dl>`;
}

function wireParts(root) {
  const box = root.querySelector('#ed-detail'); if (!box) return;
  const open = g => { root.querySelectorAll('.ed-node.is-on').forEach(n => n.classList.remove('is-on')); g.classList.add('is-on'); box.innerHTML = detail(g.dataset.part); };
  root.querySelectorAll('.ed-schematic .ed-node').forEach(g => {
    g.addEventListener('click', () => open(g));
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(g); } });
  });
}

// a figure can be opened over the page at a larger size, and closed with the button, a click outside it or Escape
function wireBig(root) {
  let veil = null, open = null;
  const reset = () => root.querySelectorAll('[data-big]').forEach(x => { x.textContent = 'Enlarge'; });
  const close = () => { if (open) open.classList.remove('is-big'); if (veil) veil.remove(); veil = open = null; reset(); };
  root.querySelectorAll('.ed-fig [data-big]').forEach(b => b.addEventListener('click', () => {
    const f = b.closest('.ed-fig'); if (open === f) { close(); return; } close();
    veil = document.createElement('div'); veil.className = 'ed-veil'; veil.addEventListener('click', close); document.body.appendChild(veil);
    f.classList.add('is-big'); open = f; b.textContent = 'Close';
  }));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && open) close(); });
}

function wireSteps(root) {
  root.querySelectorAll('.ed-seq').forEach(f => {
    const list = f.querySelector('ol.ed-steps'); if (!list) return;
    const total = list.querySelectorAll('li').length; let cur = 0;
    const set = n => {
      cur = Math.max(0, Math.min(total, n)); f.classList.toggle('has-on', cur > 0);
      f.querySelectorAll('[data-step]').forEach(e => e.classList.toggle('is-on', Number(e.dataset.step) === cur));
      const prev = f.querySelector('[data-act="prev"]'), next = f.querySelector('[data-act="next"]');
      if (prev) prev.disabled = cur <= 1; if (next) next.disabled = cur >= total;
      const on = list.querySelector('li.is-on'); if (on && on.scrollIntoView) on.scrollIntoView({ block: 'nearest' });
    };
    f.addEventListener('click', e => {
      const b = e.target.closest('[data-act]'); if (b) { const a = b.dataset.act; set(a === 'prev' ? cur - 1 : a === 'next' ? cur + 1 : 0); return; }
      const s = e.target.closest('[data-step]'); if (s) set(Number(s.dataset.step) === cur ? 0 : Number(s.dataset.step));
    });
    set(0);
  });
}

// the live viewer: the record of one rule, its tables, and the version and row chosen for a date
const DEFAULT_RULE = 'NY-PAYROLL-LIMITATION';
const inRange = (d, from, to, inclusiveTo) => (!from || d >= String(from)) && (!to || (inclusiveTo ? d <= String(to) : d < String(to)));

async function wireLive(root) {
  const box = root.querySelector('#ed-live'); if (!box) return;
  let list = [];
  try { list = await api('GET', '/api/rules'); } catch (e) { box.innerHTML = `<p class="edl-small">The rule viewer could not load the rules: ${esc(e.message)}.</p>`; return; }
  try { const t = await api('GET', '/api/data'); const tc = root.querySelector('[data-count="tables"]'); if (tc && Array.isArray(t)) tc.textContent = t.length; } catch (e) { /* the static count stays */ }
  const rc = root.querySelector('[data-count="rules"]'); if (rc && Array.isArray(list)) rc.textContent = list.length;
  const ids = list.map(r => r.id); const start = ids.includes(DEFAULT_RULE) ? DEFAULT_RULE : ids[0];
  box.innerHTML = `<div class="edl-row"><label>Rule <select id="edl-rule">${list.map(r => `<option value="${esc(r.id)}"${r.id === start ? ' selected' : ''}>${esc(r.id)}</option>`).join('')}</select></label>
    <label>Policy effective date <input id="edl-date" type="date" value="2025-09-01"></label></div><div id="edl-out"></div>`;
  const out = box.querySelector('#edl-out'); let cache = {};
  const draw = async () => {
    const id = box.querySelector('#edl-rule').value, d = box.querySelector('#edl-date').value || '2025-09-01';
    out.innerHTML = '<p class="edl-small">Loading.</p>';
    let rec; try { rec = cache[id] ||= await api('GET', '/api/rules/' + encodeURIComponent(id)); } catch (e) { out.innerHTML = `<p class="edl-small">${esc(e.message)}</p>`; return; }
    const vers = rec.versions || [];
    const ver = vers.find(v => inRange(d, v.effective_from, v.effective_to, false));
    const states = rec.jurisdiction && rec.jurisdiction.states;
    const tables = ver ? (ver.parameters || []).map(p => p.table) : [];
    const rows = {};
    for (const t of [...new Set(tables)]) { try { rows[t] = (await api('GET', '/api/data/' + encodeURIComponent(t))); } catch (e) { rows[t] = null; } }
    const kv = (k, v) => `<tr><td>${esc(k)}</td><td>${v}</td></tr>`;
    const head = `<div class="edl-box"><h4>Record</h4><table><tbody>${kv('Rule', `<code>${esc(rec.id)}</code>`)}${kv('Title', esc(rec.title))}${kv('Stage', esc(rec.kind))}${kv('Line', esc(rec.line))}${kv('States', esc(states === 'all' ? 'all' : (states || []).join(', ')) + (rec.jurisdiction && rec.jurisdiction.bureau ? ` (${esc(rec.jurisdiction.bureau)})` : ''))}${kv('Layer', esc(rec.layer))}${kv('Sequence', esc(rec.sequence))}${kv('Depends on', esc((rec.depends_on || []).join(', ') || 'nothing'))}${kv('Function', `<code>${esc(rec.function)}</code>`)}</tbody></table><p class="edl-small">${esc(rec.explanation || '')}</p></div>`;
    const vtable = `<div class="edl-box"><h4>Versions</h4><table><thead><tr><th>Version</th><th>From</th><th>To (exclusive)</th><th>Chosen by</th><th>Operator</th></tr></thead><tbody>${vers.map(v => `<tr class="${v === ver ? 'is-hit' : 'is-miss'}"><td>${esc(v.version)}</td><td>${esc(v.effective_from)}</td><td>${esc(v.effective_to || 'in force')}</td><td>${esc(v.basis || v.effective_basis || '')}</td><td>${esc(v.operator || '')}</td></tr>`).join('')}</tbody></table></div>`;
    let verdict;
    if (!ver) verdict = `For a policy effective ${esc(d)} no version of this rule is in force, so the rule runner skips it and writes no trace entry.`;
    else verdict = `For a policy effective ${esc(d)} the rule runner picks version ${esc(ver.version)}. The ${esc(rec.id)} function then reads ${tables.length ? 'the tables below, and only these' : 'no table'}.`;
    const ins = ver ? `<div class="edl-box"><h4>Facts the version reads</h4><table><thead><tr><th>Name</th><th>Path in the payload</th><th>If missing</th></tr></thead><tbody>${(ver.inputs || []).map(i => `<tr><td>${esc(i.name || '')}</td><td><code>${esc(i.path || '')}</code></td><td>${esc(i.when_missing || 'hold')}</td></tr>`).join('') || '<tr><td colspan="3">None</td></tr>'}</tbody></table></div>` : '';
    const tabs = ver ? (ver.parameters || []).map(p => {
      const t = rows[p.table]; if (!t) return `<div class="edl-box"><h4>Table ${esc(p.table)}</h4><p class="edl-small">The table could not be loaded.</p></div>`;
      const cols = [...(p.key || []), ...(p.columns || []), 'effective_from', 'effective_to'].filter((c, i, a) => a.indexOf(c) === i && (t.columns || []).some(x => x.name === c));
      const all = t.rows || []; const dated = (t.columns || []).some(x => x.name === 'effective_from');
      const pick = r => dated ? inRange(d, r.effective_from, r.effective_to, true) : true;
      const show = all.filter(r => (p.key || []).every(k => k === 'state' && states && states !== 'all' ? (r.state === 'ALL' || states.includes(r.state)) : true)).slice(0, 14);
      return `<div class="edl-box"><h4>Table ${esc(p.table)}</h4><p class="edl-small">Key: ${esc((p.key || []).join(', ') || 'none')}. Columns taken: ${esc((p.columns || []).join(', ') || 'none')}. ${all.length} rows in all${all.length > show.length ? ', first ' + show.length + ' shown' : ''}.</p><table><thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${show.map(r => `<tr class="${pick(r) ? 'is-hit' : 'is-miss'}">${cols.map(c => `<td>${esc(r[c] ?? '')}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    }).join('') : '';
    out.innerHTML = `<div class="edl-verdict">${verdict}</div><div class="edl-cols"><div>${head}</div><div>${vtable}${ins}</div></div>${tabs || '<p class="edl-small">This version lists no tables.</p>'}`;
  };
  box.querySelector('#edl-rule').addEventListener('change', draw);
  box.querySelector('#edl-date').addEventListener('change', draw);
  await draw();
}

export function engineDoc() {
  const html = body();
  return { title: TITLE, toc: [], html, mount(root) { try { wireParts(root); wireSteps(root); wireBig(root); } catch (e) { console.error(e); } wireLive(root).catch(e => console.error(e)); } };
}
