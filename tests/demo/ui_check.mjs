// Drives the explorer's script (static/app.js) against a live server with a small stand-in for the page, and checks what each step draws. No browser is involved, so layout is not checked.
// Usage: node ui_check.mjs <server url>
const base = process.argv[2];
const els = {};
class El {
  constructor(id) { this.id = id; this._html = ''; this.dataset = {}; this.hidden = false; this.style = {}; this.handlers = {}; this.cls = new Set(); this.attrs = {}; this.disabled = false; this.value = ''; this.textContent = ''; this.files = []; this.classList = { add: c => this.cls.add(c), remove: c => this.cls.delete(c), toggle: c => this.cls.has(c) ? this.cls.delete(c) : this.cls.add(c), contains: c => this.cls.has(c) }; }
  set innerHTML(v) { this._html = String(v); } get innerHTML() { return this._html; }
  addEventListener(t, f) { (this.handlers[t] ||= []).push(f); }
  setAttribute(k, v) { this.attrs[k] = v; } getAttribute(k) { return this.attrs[k]; }
  querySelector() { return new El('child'); } focus() {} getBoundingClientRect() { return { left: 10, bottom: 10 }; }
}
const get = sel => els[sel] ||= new El(sel);
globalThis.document = { querySelector: get, querySelectorAll: () => [], getElementById: id => get('#' + id), addEventListener: (t, f) => (get('doc').handlers[t] ||= []).push(f) };
globalThis.window = { scrollX: 0, scrollY: 0, innerWidth: 1200 }; globalThis.location = { hash: '' }; globalThis.history = { replaceState() {} };
const realFetch = globalThis.fetch; globalThis.fetch = (p, o) => realFetch(base + p, o);
// an event target that answers closest() for the one kind of element it stands for
const target = (kind, data = {}) => ({ closest(sel) { const map = { '[data-act]': 'act', '[data-tab]': 'tab', '[data-sub]': 'sub', '.case-btn': 'id', '.info': 'info', '[data-r]': 'r', '.row-btn': 'row', '.fh': 'f', '[data-rule]': 'rule' }; return map[sel] === kind ? { dataset: data, disabled: false, setAttribute() {}, getBoundingClientRect: () => ({ left: 10, bottom: 10 }), classList: { add() {}, remove() {}, toggle() {}, contains: () => false }, focus() {} } : null; }, matches: () => false });
const click = async (sel, t) => { for (const f of get(sel).handlers.click || []) await f({ target: t, preventDefault() {} }); await settle(); };
const settle = async () => { for (let i = 0; i < 40; i++) await new Promise(r => setTimeout(r, 25)); };
const failures = []; const expect = (c, m) => { if (!c) failures.push(m); };
const view = () => get('#view').innerHTML, main = () => get('#main').innerHTML;

await realFetch(base + '/api/runs', { method: 'DELETE' });
await import('../../tools/demo/static/app.js'); await settle();
expect(main().includes('Summit Roofing') && main().includes('Run the engine'), 'the first case loads with the engine step offered');
expect(get('#cases').innerHTML.split('case-btn').length > 24, 'the case list holds the 24 inputs');

await click('#main', target('tab', { tab: 'docs' })); expect(view().includes('Documents received (41)'), 'W1 lists 41 documents');
await click('#main', target('tab', { tab: 'payload' })); expect(view().includes('Named insured') && view().includes('class="info"'), 'the payload form shows fields with information buttons');
await click('#main', target('sub', { sub: 'payload:all' })); expect(view().includes('class="tnode"'), 'the all-fields tree draws');
await click('#main', target('info', { info: 'workers[W1].pay_components[0].amount' }));
expect(!get('#pop').hidden && get('#pop').innerHTML.includes('The amount'), 'an information popup gives the definition');
await click('#main', target('sub', { sub: 'payload:form' })); await click('#main', target('r', { r: '3' }));
expect(get('#dr-body').innerHTML.includes('Where it came from') || get('#dr-body').innerHTML.includes('Status'), 'a value opens its origin');

// a value read from a document links to the viewer at the cell it came from
const RR = await import('../../tools/demo/static/js/render.js'); await click('#main', target('sub', { sub: 'payload:form' }));
const idx = RR.getRegistry().findIndex(x => x.env && x.env.source && x.env.source.document_id && x.env.source.cell);
expect(idx >= 0, 'W1 has a value read from a sheet'); await click('#main', target('r', { r: String(idx) }));
expect(get('#dr-body').innerHTML.includes('/viewer.html?case=w1&amp;doc=D') && get('#dr-body').innerHTML.includes('cells='), 'the origin links to the viewer at the cell');

await click('#cases', target('id', { id: 'w4' })); expect(main().includes('Bright Circuit') || main().includes('W4'), 'W4 loads');
await click('#main', target('act', { act: 'audit' })); expect(view().includes('Final premium') && view().includes('Produced by the audit engine'), 'the engine output draws after the run');
expect(!main().includes('Answer key</button>'), 'the answer key tab is not offered before the reveal');
expect(view().includes('data-rule="DATE-CHECK"') && view().includes('data-rule="PS-MANUAL"') && view().includes('data-rule="CHK-SETUP"') && view().includes('/docs.html#engine-architecture'), 'the engine output has an information button on its rules, steps and checks and a link to how the engine works');
await click('#main', target('rule', { rule: 'PS-MANUAL', step: '0' })); expect(get('#dr-body').innerHTML.includes('What the rule does') && get('#dr-body').innerHTML.includes('In this result') && get('#dr-body').innerHTML.includes('Manual premium'), 'a rule opens its record with what it did in this result');
await click('#main', target('sub', { sub: 'rv:all' })); expect(view().includes('class="tnode"') && view().includes('/docs.html#engine-architecture'), 'the engine output as every field, with the link');
await click('#main', target('sub', { sub: 'rv:form' }));
await click('#main', target('act', { act: 'reveal' })); expect(main().includes('Compare') && view().includes('The answer key'), 'the reveal shows the key');
await click('#main', target('tab', { tab: 'key' })); await click('#main', target('sub', { sub: 'rv:all' })); expect(view().includes('class="tnode"'), 'the answer key as every field');
await click('#main', target('tab', { tab: 'compare' })); expect(view().includes('0</b>open differences') && view().includes('accepted'), 'the comparison has no open difference and two accepted ones');
expect(view().includes('input gap'), 'the kind of each accepted difference is shown');

await click('#cases', target('id', { id: 'w2' })); await click('#main', target('act', { act: 'audit' }));
await click('#main', target('act', { act: 'hitl-next' })); expect(main().includes('After decisions') && view().includes('What the decisions did') && view().includes('Decided'), 'the answer sheet applies and the review panel shows the decision and its effect');
await click('#main', target('act', { act: 'rv-undo', item: 'RV-E2' })); expect(!main().includes('After decisions</button>') && view().includes('Apply this decision'), 'taking the decision back leaves the item open with its form');
await click('#main', target('act', { act: 'hitl-next' }));
await click('#main', target('act', { act: 'reset' })); expect(!main().includes('After decisions</button>'), 'a reset removes the run');

await click('#cases', target('id', { id: 'w17' })); await click('#main', target('act', { act: 'audit' })); await click('#main', target('act', { act: 'hitl-all' }));
await click('#main', target('tab', { tab: 'payload' })); expect(!view().includes('spark hollow') || view().includes('Decided by an auditor after extraction'), 'the payload as received draws');
await click('#main', target('sub', { sub: 'pv:decided' })); await click('#main', target('sub', { sub: 'payload:form' }));
expect(view().includes('box ai decided'), 'after the decisions a value an auditor decided shows a hollow sparkle');
await click('#main', target('act', { act: 'reset' }));

await click('#cases', target('id', { id: 'w24' })); expect(main().includes('Application'), 'W24 loads as an application');
await click('#main', target('act', { act: 'mdm' })); expect(view().includes('Who is who') || main().includes('Who is who'), 'the application runs the matching steps');
await click('#main', target('sub', { sub: 'mt:patterns' })); expect(view().includes('Successor of an insured') && view().includes('Recommended action'), 'the patterns are drawn with the action');
await click('#main', target('sub', { sub: 'mt:relations' })); expect(view().includes('Relationships stated in the documents'), 'the relationships are drawn');
await click('#main', target('act', { act: 'reveal' })); await click('#main', target('tab', { tab: 'matching' })); await click('#main', target('sub', { sub: 'mt:patterns' })); expect(view().includes('Same as the key'), 'with the key revealed each pattern says whether the key has it');
await click('#main', target('act', { act: 'reset' }));
console.log(JSON.stringify({ failures })); process.exit(failures.length ? 1 : 0);
