// Drives the page script (static/app.js) against a live server with a small stand-in for the page, and checks what each route, step and action draws. No browser is involved, so layout is not checked.
// Usage: node ui_check.mjs <server url>
const base = process.argv[2];
const els = {}, handlers = { document: {}, window: {} };
class El {
  constructor(id) { this.id = id; this._html = ''; this.dataset = {}; this.hidden = false; this.style = {}; this.attrs = {}; this.disabled = false; this.value = ''; this.textContent = ''; this.classList = { add() {}, remove() {}, toggle() {}, contains: () => false }; }
  set innerHTML(v) { this._html = String(v); } get innerHTML() { return this._html; }
  addEventListener(t, f) { (handlers[this.id] ||= {})[t] = f; }
  setAttribute(k, v) { this.attrs[k] = v; } getAttribute(k) { return this.attrs[k]; }
  querySelector() { return new El('child'); } querySelectorAll() { return []; } focus() {} click() {} getBoundingClientRect() { return { left: 10, bottom: 10, right: 40 }; }
}
const get = sel => els[sel] ||= new El(sel);
let hash = '';
globalThis.document = { documentElement: { dataset: {} }, body: { classList: { toggle() {} } }, title: '', querySelector: get, querySelectorAll: () => [], getElementById: id => get('#' + id), addEventListener: (t, f) => (handlers.document[t] ||= []).push(f) };
globalThis.window = { addEventListener: (t, f) => (handlers.window[t] ||= []).push(f) };
globalThis.innerWidth = 1280;
globalThis.location = { get hash() { return hash; }, set hash(v) { hash = v; setTimeout(() => (handlers.window.hashchange || []).forEach(f => f()), 0); } };
globalThis.history = { replaceState(a, b, h) { hash = h; } };
const realFetch = globalThis.fetch, fetched = [];
globalThis.fetch = (p, o) => { fetched.push(p); return realFetch(base + p, o); };
// an event target that answers closest() for the one kind of element it stands for
const T = (sel, data = {}) => { const el = { dataset: data, id: data.id, value: data.value, disabled: false, classList: { add() {}, remove() {} }, focus() {}, setAttribute() {}, getBoundingClientRect: () => ({ left: 10, bottom: 10, right: 40 }), matches: () => false }; el.closest = s => s === sel ? el : null; return el; };
const fire = async (type, target) => { for (const f of handlers.document[type] || []) await f({ target, preventDefault() {}, key: '' }); await settle(); };
const click = (sel, data) => fire('click', T(sel, data)), act = (name, extra = {}) => click('[data-act]', { act: name, ...extra });
const settle = async () => { for (let i = 0; i < 50; i++) await new Promise(r => setTimeout(r, 25)); };
const goto = async h => { location.hash = h; await settle(); };
const failures = []; const expect = (c, m) => { if (!c) failures.push(m); };
const view = () => get('#view').innerHTML, main = () => get('#main').innerHTML, status = () => get('#status').innerHTML, overlay = () => get('#overlay').innerHTML;

await realFetch(base + '/api/runs', { method: 'DELETE' });
await import('../../tools/demo/static/app.js'); await settle();

// the case grid
expect(get('#panel').hidden === true, 'the case grid has no left panel');
expect(get('#gtable').innerHTML.split('data-act="open"').length > 24 && get('#gtable').innerHTML.includes('Summit Roofing'), 'the grid lists the cases of the library');
expect(get('#gtabs').innerHTML.includes('Workers’ compensation') && get('#gtabs').innerHTML.includes('Not started'), 'the grid has its saved-view tabs');
await fire('input', { id: 'gq', value: 'roofing', closest: () => null }); expect(get('#gtable').innerHTML.includes('Summit Roofing') && !get('#gtable').innerHTML.includes('Copper Kettle'), 'searching filters the grid');
await fire('input', { id: 'gq', value: '', closest: () => null }); await act('sort', { v: 'insured' }); expect(get('#gtable').innerHTML.indexOf('Bright Circuit') < get('#gtable').innerHTML.indexOf('Summit Roofing'), 'a column heading sorts the grid');

// a case: header, step bar, panel and the views of the first step
await goto('#/cases/w1');
expect(main().includes('Summit Roofing') && main().includes('Run the engine') && main().includes('Hidden until reveal'), 'the case opens with the engine offered next and the key hidden');
expect(get('#panel').hidden === false && get('#plist').innerHTML.includes('W1') && get('#plist').innerHTML.includes('Workers’ compensation'), 'the case panel lists the cases by line');
expect(view().includes('Documents received (41)'), 'W1 lists 41 documents');
await goto('#/cases/w1/inputs/payload'); expect(view().includes('Named insured') && view().includes('class="info"'), 'the payload form shows fields with information buttons');
await click('[data-sub]', { sub: 'payload:all' }); expect(view().includes('class="tnode"'), 'the all-fields tree draws');
await click('.info', { info: 'workers[W1].pay_components[0].amount' }); expect(!get('#pop').hidden && get('#pop').innerHTML.includes('The amount'), 'an information popup gives the definition');
await click('[data-sub]', { sub: 'payload:form' }); await click('[data-r]', { r: '3' });
expect(get('#dr-body').innerHTML.includes('Where it came from') || get('#dr-body').innerHTML.includes('Status'), 'a value opens its origin');
const RR = await import('../../tools/demo/static/js/render.js');
const idx = RR.getRegistry().findIndex(x => x.env && x.env.source && x.env.source.document_id && x.env.source.cell); expect(idx >= 0, 'W1 has a value read from a sheet');
await click('[data-r]', { r: String(idx) }); expect(get('#dr-body').innerHTML.includes('#/cases/w1/doc/D') && get('#dr-body').innerHTML.includes('cells='), 'the origin links to the viewer at the cell');

// the audit, and the answer key staying hidden
await goto('#/cases/w4'); await act('audit');
expect(location.hash === '#/cases/w4/audit' && view().includes('Final premium') && view().includes('Produced by the audit engine'), 'the engine output draws after the run');
expect(view().includes('data-rule="DATE-CHECK"') && view().includes('data-rule="PS-MANUAL"') && view().includes('data-rule="CHK-SETUP"') && view().includes('#/help/engine'), 'the engine output has information buttons for rules and the link to how the engine works');
expect(view().includes('href="#/data/loss_costs?state='), 'the rules that ran link to the reference rows they read');
await click('[data-rule]', { rule: 'PS-MANUAL', step: '0' }); expect(get('#dr-body').innerHTML.includes('What the rule does') && get('#dr-body').innerHTML.includes('In this result'), 'a premium step opens its rule');
await click('[data-sub]', { sub: 'rv:all' }); expect(view().includes('class="tnode"'), 'the engine output as every field');
await click('[data-sub]', { sub: 'rv:form' });
await goto('#/cases/w4/key/key'); expect(view().includes('The answer key is hidden') && !fetched.some(p => /\/(key|compare)(\/|$)/.test(p)), 'before the reveal the key view is empty and nothing asked the server for the key');
await act('reveal'); expect(overlay().includes('Reveal the answer key'), 'the reveal asks for confirmation'); await act('confirm');
expect(view().includes('The answer key.') && status().includes('Answer key revealed'), 'the reveal shows the key and the status bar says so');
await goto('#/cases/w4/key/compare'); expect(view().includes('0</b>open differences') && view().includes('accepted'), 'the comparison has no open difference and some accepted ones');
expect(view().includes('input gap'), 'the kind of each accepted difference is shown');
await click('[data-sub]', { sub: 'key:after' });

// review decisions from the answer sheet
await goto('#/cases/w2'); await act('audit'); await act('hitl-next');
expect(location.hash === '#/cases/w2/review/items' && view().includes('What the decisions did') && view().includes('Decided') && view().includes('review/after'), 'the answer sheet applies and the review panel shows the effect');
await act('rv-undo', { item: 'RV-E2' }); expect(view().includes('Apply this decision') && view().includes('is-off'), 'taking the decision back leaves the item open with its form');
await act('hitl-next'); await act('reset'); expect(overlay().includes('Reset this run'), 'a reset asks for confirmation'); await act('confirm'); expect(main().includes('Run the engine'), 'a reset removes the run');

await goto('#/cases/w17'); await act('audit'); await act('hitl-all');
await goto('#/cases/w17/inputs/payload'); await click('[data-sub]', { sub: 'pv:decided' }); await click('[data-sub]', { sub: 'payload:form' });
expect(view().includes('box ai decided'), 'after the decisions a value an auditor decided shows a hollow sparkle');
await act('reset'); await act('confirm');

// an application runs the matching steps only
await goto('#/cases/w24'); expect(main().includes('Application'), 'W24 loads as an application');
await act('mdm'); expect(location.hash === '#/cases/w24/matching' && view().includes('parties sent'), 'the application runs the matching steps');
await goto('#/cases/w24/matching/patterns'); expect(view().includes('Successor of an insured') && view().includes('Recommended action'), 'the patterns are drawn with the action');
await goto('#/cases/w24/matching/relations'); expect(view().includes('Relationships stated in the documents'), 'the relationships are drawn');
await act('reveal'); await act('confirm'); await goto('#/cases/w24/matching/patterns'); expect(view().includes('Same as the key'), 'with the key revealed each pattern says whether the key has it');
await act('reset'); await act('confirm');

// documents open in a new tab, with the arrow, and the library lists them all
await goto('#/cases/w1/inputs/documents'); expect(view().includes('target="_blank"') && view().includes('class="i ext"') && view().includes('Opens in a new tab'), 'a document link opens a new tab and carries the arrow');
await goto('#/library'); expect(get('#panel').hidden === true && get('#rail').innerHTML.includes('Document library') && main().includes('Document library'), 'the document library is its own area with no left panel');
expect(get('#ltable').innerHTML.includes('href="#/cases/w1/doc/D001"') && get('#ltable').innerHTML.includes('target="_blank"') && get('#ltable').innerHTML.includes('class="i ext"'), 'each library row opens its document in a new tab with the arrow');
expect(get('#lfoot').innerHTML.includes('of ') && get('#lfoot').innerHTML.includes('more'), 'the library shows the first rows and offers more');
await fire('input', { id: 'lq', value: 'payroll register', closest: () => null }); expect(get('#ltable').innerHTML.includes('Payroll Register') && !get('#ltable').innerHTML.includes('audit records.pdf'), 'searching filters the library');
await fire('input', { id: 'lq', value: '', closest: () => null }); await fire('change', { dataset: { lsel: 'case' }, value: 'w2', closest: () => null });
expect(get('#ltable').innerHTML.includes('>W2<') && !get('#ltable').innerHTML.includes('>W1<'), 'the case filter keeps one case');
await act('lclear'); expect(get('#ltable').innerHTML.includes('>W1<'), 'clearing the filters brings every case back');

// rules and reference data, read from their files
await goto('#/rules'); expect(get('#panel').hidden === true && get('#rail').innerHTML.includes('Reference data') && get('#rail').innerHTML.includes('aria-label="Rules"'), 'the rules and the reference data are rail areas');
expect(get('#rtable').innerHTML.split('data-act="orule"').length > 100 && get('#rtable').innerHTML.includes('PS-MANUAL') && get('#rtable').innerHTML.includes('href="#/data/loss_costs"'), 'the rules grid lists every rule with the tables it reads');
expect(get('#rtool').innerHTML.includes('data-rsel="kind"') && !get('#rtool').innerHTML.includes('data-rsel="status"'), 'a filter appears only for a column with more than one value');
await fire('input', { id: 'rlq', value: 'manual premium', closest: () => null }); expect(get('#rtable').innerHTML.includes('PS-MANUAL') && !get('#rtable').innerHTML.includes('AUDIT-CLOCK'), 'searching filters the rules');
await act('rclear'); await goto('#/rules/PS-MANUAL'); expect(main().includes('Manual premium') && main().includes('href="#/data/loss_costs"') && !main().includes('In this result'), 'a rule page links to the tables it reads and has no result to speak of');
await goto('#/data'); expect(get('#xtable').innerHTML.split('data-act="otable"').length > 42 && get('#xtable').innerHTML.includes('loss_costs') && get('#panel').hidden === true, 'the reference data index lists every table');
await goto('#/data/loss_costs?state=GA&class_code=5551&effective_from=2025-03-01');
expect(get('#dfoot').innerHTML.includes('1 to 1 of 1 rows') && get('#dtable').innerHTML.includes('11.50') && get('#plist').innerHTML.includes('loss_costs'), 'a link from a result opens the table at the row it read');
await act('dclear'); const rows = (get('#dfoot').innerHTML.match(/of (\d+) rows/) || [])[1]; expect(rows && +rows > 100, 'clearing the filters shows every row of the table');      // the count grows with each case that adds rates
await fire('change', { id: 'dasof', value: '2025-06-01', dataset: {}, closest: () => null }); expect(!get('#dfoot').innerHTML.includes(`of ${rows} rows`) && get('#dfoot').innerHTML.includes(`(the table has ${rows})`), 'the as-of date keeps the rows in force on that day');
await act('dtab', { v: 'cols' }); expect(get('#dview').innerHTML.includes('Meaning') && get('#dview').innerHTML.includes('per 100 of payroll'), 'the columns are described');
await act('dtab', { v: 'about' }); expect(get('#dview').innerHTML.includes('What one row means'), 'the table description is read from its page');
// the guides sit with what they describe, and Documentation keeps the documentation
await goto('#/rules?view=records'); expect(get('#panel').hidden === true && main().includes('class="mdbody md"') && main().includes('aria-current="true">Rule records') && main().includes('explains how to read a record'), 'the guide to rule records opens in the rules area');
await goto('#/rules?view=expressions'); expect(main().includes('applies_when') && get('#top').innerHTML.includes('The expression language'), 'the expression language guide opens in the rules area');
await goto('#/data?view=pack'); expect(main().includes('Rates, rules and values') && main().includes('aria-current="true">The reference pack'), 'the reference pack guide opens in the reference data area');
await goto('#/data'); expect(get('#xtable').innerHTML.includes('Read by rules') && get('#xtable').innerHTML.includes('href="#/rules/AUDIT-TYPE-CHECK"') && !get('#top').innerHTML.includes('reference tables'), 'the list of tables says which rules read each one');
await goto('#/help'); expect(['Working of the engine', 'End-to-end run on every case', 'Coverage of the rules in the manual', 'Running this demonstration'].every(t => get('#plist').innerHTML.includes(t)) && !/Rule records|expression language|reference pack|reference tables|specification/i.test(get('#plist').innerHTML), 'Help lists its four sections and no guide of the rules or the data');

// the other areas, the jump palette, the presenter switch and old links
await goto('#/method/overview'); expect(main().includes('class="mpage"') && main().includes('Estimate first') && get('#plist').innerHTML.includes('Party networks'), 'the method page draws inside the shell');
await goto('#/help'); expect(main().includes('id="helpdoc"') && main().includes('id="engine"') && main().includes('id="end-to-end"') && main().includes('id="coverage"') && main().includes('id="running"') && main().includes('Working of the engine') && get('#top').innerHTML.includes('href="#/help"') && !get('#rail').innerHTML.includes('Documentation'), 'Help is one page of four sections, opened from the top bar and not from the rail');
await goto('#/docs/engine-architecture'); expect(location.hash === '#/help/engine' && get('#plist').innerHTML.includes('aria-current="true"'), 'the old documentation address leads to the help page');
await act('palette'); expect(overlay().includes('Jump to') && get('#plist').innerHTML.includes('W1'), 'the jump palette opens with the cases');
await fire('keydown', Object.assign(T('x'), { key: 'Escape' }));
await goto('#/cases/w4'); await act('presenter'); expect(get('#top').innerHTML.includes('aria-checked="false"') && !main().includes('Answer key'), 'with the presenter switch off the step bar has no answer key');
await goto('#/method/networks'); expect(location.hash === '#/method/overview' || !main().includes('Party networks</h1>'), 'the party networks stay out of reach with the switch off');
await act('presenter');
await goto('#w1'); expect(location.hash === '#/cases/w1' && main().includes('Summit Roofing'), 'an old link such as #w1 still opens the case');
console.log(JSON.stringify({ failures })); process.exit(failures.length ? 1 : 0);
