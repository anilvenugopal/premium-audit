// The case explorer. It loads a case from the server, runs the pipeline steps on request, and draws every tab from the JSON the server returns.
import * as R from './js/render.js';
const $ = s => document.querySelector(s), esc = R.esc;
const S = { cases: [], defs: null, id: null, info: null, run: null, tab: 'payload', sub: {}, payload: null, eff: null, docs: [], out: {}, key: null, review: null, msg: '' };

async function api(method, path, body) {
  const r = await fetch(path, { method, headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) });
  const t = await r.text(); let j; try { j = JSON.parse(t); } catch (e) { j = t; }
  if (!r.ok) { const e = new Error((j && (j.error || j.detail)) || t); e.status = r.status; throw e; }
  return j;
}
const isUpload = id => id && id.startsWith('upload');

// ---------------------------------------------------------------- loading
async function loadList() {
  S.cases = await api('GET', '/api/cases'); const runs = await api('GET', '/api/runs');
  S.uploads = Object.values(runs).filter(r => r.source === 'upload');
  $('#cases').innerHTML = [...S.cases.map(c => `<button class="case-btn${c.run ? ' ran' : ''}${c.kind === 'application' ? ' app' : ''}" data-id="${c.id}" aria-pressed="${c.id === S.id}"><b>${esc(c.label)}</b><span>${esc(c.insured)}</span></button>`),
    ...S.uploads.map(u => `<button class="case-btn ran" data-id="${u.id}" aria-pressed="${u.id === S.id}"><b>${esc(u.id)}</b><span>${esc(u.insured || 'uploaded')}</span></button>`)].join('');
}
async function loadCase(id) {
  S.id = id; S.out = {}; S.key = null; S.eff = null; S.msg = '';
  if (isUpload(id)) { S.run = await api('GET', '/api/runs/' + id); S.info = { id, label: id, kind: S.run.kind, insured: S.run.insured || 'Uploaded payload', tests: 'A payload loaded from a file. It has no documents, no answer key and no answer sheet.', steps: S.run.kind === 'audit' ? ['audit', 'mdm'] : ['mdm'], sheet_size: 0, has_sheet: false }; S.docs = []; S.payload = await api('GET', `/api/runs/${id}/payload`); }
  else { S.info = await api('GET', '/api/cases/' + id); S.run = S.info.run; S.payload = await api('GET', `/api/cases/${id}/payload`); S.docs = S.info.kind === 'audit' ? await api('GET', `/api/cases/${id}/documents`) : []; }
  await loadReview(); if (S.run && S.run.revealed) await loadKey();
}
async function loadReview() { S.review = null; if (S.info && S.info.kind === 'audit' && S.run && (S.run.steps || {}).audit) { try { S.review = await api('GET', `/api/runs/${S.id}/review`); } catch (e) { S.review = null; } } }
async function loadKey() { try { S.key = await api('GET', `/api/runs/${S.id}/key`); } catch (e) { S.key = null; } }
async function refreshRun() { S.run = isUpload(S.id) ? await api('GET', '/api/runs/' + S.id) : (await api('GET', '/api/cases/' + S.id)).run; S.out = {}; S.key = null; S.eff = null; await loadReview(); if (S.run && S.run.revealed) await loadKey(); }
async function output(name) { if (!(name in S.out)) { try { S.out[name] = await api('GET', `/api/runs/${S.id}/output/${name}`); } catch (e) { S.out[name] = null; } } return S.out[name]; }

// ---------------------------------------------------------------- the context the renderers read
function context(extra) {
  const docs = Object.fromEntries(S.docs.map(d => [d.document_id, { file: d.file, type: d.type, rendering: d.rendering }]));
  const upl = isUpload(S.id);
  const loc = S.info && S.info.location || '';
  const viewer = (id, loc) => { const q = new URLSearchParams({ case: S.id, doc: id }); if (loc) { if (loc.page) q.set('page', loc.page); if (loc.box) q.set('box', loc.box.join(',')); if (loc.sheet) q.set('sheet', loc.sheet); if (loc.cells && loc.cells.length) q.set('cells', loc.cells.join(',')); if (loc.raw) q.set('raw', loc.raw); if (loc.label) q.set('label', loc.label); } return '/viewer.html?' + q; };
  return { id: S.id, key: S.id, insured: S.info.insured, city: loc, payload: S.payload, docs, docUrl: (id, loc) => !upl && docs[id] ? viewer(id, loc) : null, ...extra };
}
function useContext(extra) { R.setContext(context(extra), S.defs); }

// ---------------------------------------------------------------- the page
const steps = () => {
  const i = S.info, r = S.run || { steps: {} }, st = r.steps || {}, app = i.kind === 'application', n = i.sheet_size || 0, applied = (st.hitl || {}).applied || 0;
  const at = x => x ? new Date(x.at).toLocaleTimeString() : '';
  const out = [];
  out.push(`<div class="stp done"><span class="n">1</span><span class="t">Payload</span><span class="s">${app ? 'Application record' : 'Input to the engine'}</span></div>`);
  if (!app) out.push(`<div class="stp${st.audit ? ' done' : ''}"><span class="n">2</span><span class="t">Audit engine</span><span class="s">${st.audit ? 'Run ' + at(st.audit) : 'Reads the payload and the reference tables'}</span><div class="row"><button data-act="audit">${st.audit ? 'Run again' : 'Run the engine'}</button></div></div>`);
  if (!app) {
    const rv = S.review, items = rv ? rv.items.length : 0, decided = rv ? rv.items.filter(i => i.decision).length : 0, more = rv ? rv.items.some(i => i.sheet && !i.decision) : false;
    const text = !st.audit ? 'The auditor answers the review items' : !items ? 'Nothing for a person to decide' : decided + ' of ' + items + ' decided';
    out.push(`<div class="stp${st.hitl ? ' done' : ''}"><span class="n">3</span><span class="t">Review decisions</span><span class="s">${esc(text)}</span><div class="row"><button data-act="open-review" ${items ? '' : 'disabled'}>Review</button>${n ? `<button class="ghost" data-act="hitl-next" ${more ? '' : 'disabled'}>Apply next</button><button class="ghost" data-act="hitl-all" ${more ? '' : 'disabled'}>Apply all</button>` : ''}</div></div>`);
  }
  out.push(`<div class="stp${st.mdm ? ' done' : ''}"><span class="n">${app ? 2 : 4}</span><span class="t">Matching and party intelligence</span><span class="s">${st.mdm ? 'Run ' + at(st.mdm) + ', ' + st.mdm.flags + ' flag' + (st.mdm.flags === 1 ? '' : 's') : 'MDM request, response, patterns'}</span><div class="row"><button data-act="mdm" ${app || st.audit ? '' : 'disabled'}>${st.mdm ? 'Run again' : 'Run'}</button></div></div>`);
  if (!isUpload(S.id)) out.push(`<div class="stp${r.revealed ? ' done' : ''}"><span class="n">&nbsp;</span><span class="t">Answer key</span><span class="s">${r.revealed ? 'Revealed. The engine never read it' : 'Hidden. The engine never reads it'}</span><div class="row"><button class="ghost" data-act="${r.revealed ? 'hide' : 'reveal'}" ${S.run ? '' : 'disabled'}>${r.revealed ? 'Hide' : 'Reveal'}</button></div></div>`);
  out.push(`<div class="stp"><span class="n">&nbsp;</span><span class="t">Reset</span><span class="s">Deletes this run. The case stays</span><div class="row"><button class="ghost" data-act="reset" ${S.run ? '' : 'disabled'}>Reset this case</button></div></div>`);
  return out.join('');
};
function tabs() {
  const i = S.info, r = S.run || { steps: {}, artifacts: [] }, a = r.artifacts || [], t = [];
  if (S.docs.length) t.push(['docs', 'Documents']);
  t.push(['payload', i.kind === 'application' ? 'Application' : 'Input payload']);
  if (i.kind === 'audit') t.push(['engine', 'Engine output']);
  if (i.kind === 'audit' && S.review && S.review.items.length) t.push(['review', 'Review']);
  if (a.includes('hitl_result')) t.push(['hitl', 'After decisions']);
  if (i.kind === 'application' || a.includes('mdm_response') || (r.steps || {}).mdm) t.push(['matching', 'Matching']);
  if (r.revealed) { t.push(['key', 'Answer key', 'key']); t.push(['compare', 'Compare', 'key']); }
  return t;
}
async function draw() {
  if (!S.info) return;
  const t = tabs(); if (!t.some(x => x[0] === S.tab)) S.tab = 'payload';
  $('#main').innerHTML = `<div class="chead"><h2>${esc(S.info.label)} ${esc(S.info.insured)}${S.info.location ? ', ' + esc(S.info.location) : ''}</h2><p>${esc(S.info.tests || '')}</p></div>
    <div class="ladder">${steps()}</div><div class="msg" id="msg">${esc(S.msg)}</div>
    <div class="tabs" role="tablist">${t.map(([k, l, c]) => `<button class="tab ${c || ''}" role="tab" data-tab="${k}" aria-selected="${k === S.tab}">${esc(l)}</button>`).join('')}</div><div id="view"></div>`;
  await drawTab();
}
const subTabs = (name, options, dflt) => { const cur = S.sub[name] || dflt; return `<div class="sub-tabs">${options.map(([k, l]) => `<button data-sub="${name}:${k}" aria-pressed="${k === cur}">${esc(l)}</button>`).join('')}</div>`; };
const banner = (text, cls) => `<div class="banner ${cls || ''}">${text}</div>`;
async function drawTab() {
  const v = $('#view'); if (!v) return; const tab = S.tab; let h = '';
  try {
    if (tab === 'docs') { useContext(); h = R.renderDocuments(S.docs, S.payload, id => `/viewer.html?case=${S.id}&doc=${id}`); }
    else if (tab === 'payload') {
      const form = S.info.kind === 'audit'; const mode = S.sub.payload || (form ? 'form' : 'all');
      const decidedView = ((S.run || {}).steps || {}).hitl && S.sub.pv === 'decided';
      if (decidedView && !S.eff) S.eff = await api('GET', `/api/runs/${S.id}/payload/effective`);
      const shown = decidedView ? S.eff : S.payload;
      useContext({ payload: shown });
      h = (((S.run || {}).steps || {}).hitl ? subTabs('pv', [['received', 'As received'], ['decided', 'After the auditor\'s decisions']], 'received') : '') + (form ? subTabs('payload', [['form', 'As a form'], ['all', 'All fields']], 'form') : '') + (mode === 'form' && form ? R.renderPayload() : R.renderTree(shown));
      const cov = R.definitionCoverage(shown); h += `<p class="muted" style="margin-top:14px;font-size:12.5px">Information popups: ${cov.defined} of ${cov.paths} kinds of value have a definition, ${cov.rules_only} more show only the rules that read them${cov.none.length ? ', and ' + cov.none.length + ' have neither (' + esc(cov.none.slice(0, 4).join(', ')) + (cov.none.length > 4 ? ', and others' : '') + ')' : ''}.</p>`;
    }
    else if (tab === 'engine' || tab === 'hitl') {
      const r = await output(tab === 'engine' ? 'result' : 'hitl_result');
      if (!r) h = `<div class="empty">The engine has not run on this payload.<br><br><button class="act" data-act="audit">Run the engine</button></div>`;
      else { useContext({ result: r }); h = banner(tab === 'engine' ? 'Produced by the audit engine from the payload and the reference tables. It read no answer key.' : `Produced after ${((S.run.steps.hitl || {}).applied)} decision${((S.run.steps.hitl || {}).applied) === 1 ? '' : 's'} from the answer sheet, which plays the auditor.`) + resultView(r); }
    }
    else if (tab === 'review') { useContext(); h = R.renderReview(S.review); }
    else if (tab === 'matching') h = await matchingHtml();
    else if (tab === 'key') {
      if (!S.key) await loadKey();
      if (!S.key) h = `<div class="empty">The answer key is hidden.</div>`;
      else if (S.info.kind === 'application') h = banner('The answer key for this application: the expected matching and party intelligence files.', 'key') + jsonBlock(S.key);
      else { const hasAfter = !!S.key.after_hitl; const mode = S.sub.key || 'before'; useContext({ result: mode === 'after' && hasAfter ? S.key.after_hitl : S.key.result });
        h = banner('The answer key. It is computed from the case record, not from the payload, and no step of the pipeline reads it.', 'key') + (hasAfter ? subTabs('key', [['before', 'Before decisions'], ['after', 'After decisions']], 'before') : '') + resultView(mode === 'after' && hasAfter ? S.key.after_hitl : S.key.result); }
    }
    else if (tab === 'compare') h = await compareHtml();
  } catch (e) { h = `<div class="empty">This view could not be drawn.<br><span class="muted">${esc(e.message)}</span></div>`; }
  v.innerHTML = h; syncForms();
}
function syncForms() { document.querySelectorAll('.rv-form').forEach(f => { const d = (f.querySelector('input[type=radio][name$="-d"]:checked') || {}).value; f.querySelectorAll('.rv-extra').forEach(x => { x.hidden = x.dataset.for !== d; }); }); }
// a result as a form, or with every field in a tree. The context is already set to the result.
const HOWLINK = '<p class="howlink"><a class="link-btn" target="_blank" rel="noopener" href="/docs.html#engine-architecture">How the engine works: its parts, the order it runs the rules in, and where each fact goes</a></p>';
function resultView(r) { const mode = S.sub.rv || 'form'; return subTabs('rv', [['form', 'As a form'], ['all', 'All fields']], 'form') + (mode === 'all' ? R.renderTree(r) + HOWLINK : R.renderResult()); }
const jsonBlock = j => `<pre style="background:var(--sheet);border:1px solid var(--rule);padding:12px;overflow:auto;max-height:70vh;font-size:12px">${esc(JSON.stringify(j, null, 1))}</pre>`;
async function matchingHtml() {
  const [q, p, i] = await Promise.all(['mdm_request', 'mdm_response', 'party_intelligence'].map(output));
  if (!p) return `<div class="empty">The matching steps have not run.<br><br><button class="act" data-act="mdm">Run matching and party intelligence</button></div>`;
  if (S.run && S.run.revealed && !S.key) await loadKey();
  const key = S.run && S.run.revealed ? S.key : null, mode = S.sub.mt || 'who';
  const views = { who: () => R.renderWho(q, p, key), relations: () => R.renderRelations(q, p, key), patterns: () => R.renderPatterns(q, p, i, key),
    files: () => `<p class="muted" style="font-size:13px">The three files as the steps wrote them.</p><h3>Request</h3>${jsonBlock(q)}<h3>Response</h3>${jsonBlock(p)}<h3>Party intelligence result</h3>${jsonBlock(i)}` };
  return banner('Step 4 reads the payload, asks the matching service who is who, and then party intelligence decides what the relationships mean. Neither changes the premium.' + (key ? ' The answer key is shown beside the result.' : '')) + R.matchingSummary(q, p, i)
    + subTabs('mt', [['who', 'Who is who'], ['relations', 'Relationships'], ['patterns', `Patterns (${i.flags.length})`], ['files', 'Files']], 'who') + views[mode]();
}
async function compareHtml() {
  const stages = S.info.kind === 'application' ? ['mdm'] : ['audit', ...((S.run.artifacts || []).includes('hitl_result') ? ['hitl'] : []), ...((S.run.steps || {}).mdm ? ['mdm'] : [])];
  const cur = S.sub.compare && stages.includes(S.sub.compare) ? S.sub.compare : stages[0]; let body = '';
  try {
    const c = await api('GET', `/api/runs/${S.id}/compare/${cur}`);
    const rows = c.rows || [...c.open_differences.map(t => ({ path: t, accepted: null })), ...c.accepted_differences.map(t => ({ path: t, accepted: 'accepted', kind: null }))];
    const off = c.follows_sheet === false ? '<div class="banner">The decisions in this run are not the ones on the answer sheet. The key after the decisions assumes the sheet, so differences here are expected.</div>' : '';
    body = off + `<div class="summary"><div><b>${c.open}</b>open differences</div><div><b>${c.accepted}</b>accepted differences</div>${c.rules_ran ? `<div><b>${c.rules_ran.key} and ${c.rules_ran.engine}</b>rules ran, in the key and in the engine</div>` : ''}</div>` + (rows.length ? `<div class="tbl-wrap"><table class="cmp"><thead><tr><th>Where</th><th>Answer key</th><th>Engine</th><th>Status</th></tr></thead><tbody>${rows.map(r => `<tr class="${r.accepted ? 'acc' : 'open'}"><td class="mono">${esc(r.path)}</td><td class="mono">${esc(JSON.stringify(r.key ?? ''))}</td><td class="mono">${esc(JSON.stringify(r.engine ?? ''))}</td><td><span class="chip ${r.accepted ? 'acc' : 'open'}">${r.accepted ? 'Accepted' + (r.kind ? ': ' + esc(r.kind.replace('_', ' ')) : '') : 'Open'}</span>${r.accepted && r.accepted !== 'accepted' ? `<div style="margin-top:4px;font-size:12.5px">${esc(r.accepted)}</div>` : ''}</td></tr>`).join('')}</tbody></table></div>` : `<div class="empty">No differences. The engine's output equals the answer key's.</div>`);
  } catch (e) { body = `<div class="empty">${esc(e.message)}</div>`; }
  return banner('The engine output compared with the answer key. A difference with a written note is accepted. Anything else is open.', 'key') + subTabs('compare', stages.map(s => [s, { audit: 'Audit', hitl: 'After decisions', mdm: 'Matching' }[s]]), stages[0]) + body;
}

// ---------------------------------------------------------------- events
function formDecision(formId) {
  const f = document.getElementById(formId), v = n => (f.elements[formId + '-' + n] || {}).value, d = f.querySelector('input[name="' + formId + '-d"]:checked').value;
  const out = { item_id: f.dataset.item, decision: d, decided_by: (v('by') || '').trim(), decided_on: v('on'), reason: (v('reason') || '').trim() };
  if (d === 'assign_period') out.period = { from: v('from'), to: v('to') };
  if (d === 'resolve_conflict') out.use = (f.querySelector('input[name="' + formId + '-use"]:checked') || {}).value;
  return out;
}
async function reviewAct(name, el) {
  S.msg = '';
  try {
    const id = S.id;
    if (name === 'rv-apply') { const d = formDecision(el.dataset.form); if (!d.reason) throw new Error('Give a reason. The result records it with the decision.'); if (!d.decided_by) throw new Error('Say who decided.'); await api('POST', `/api/runs/${id}/hitl/decide`, d); }
    else if (name === 'rv-sheet-item') { const it = S.review.items.find(i => i.item_id === el.dataset.item); await api('POST', `/api/runs/${id}/hitl/decide`, it.sheet); }
    else if (name === 'rv-undo') await api('POST', `/api/runs/${id}/hitl/undo`, { item_id: el.dataset.item });
    await refreshRun(); await loadList();
  } catch (e) { S.msg = e.message; }
  await draw();
}
async function act(name) {
  S.msg = '';
  try {
    const id = S.id;
    if (name === 'audit') await api('POST', `/api/runs/${id}/audit`);
    else if (name === 'hitl-next') await api('POST', `/api/runs/${id}/hitl/sheet`, {});
    else if (name === 'hitl-all') await api('POST', `/api/runs/${id}/hitl/sheet`, { all: true });
    else if (name === 'open-review') S.tab = 'review';
    else if (name === 'mdm') { if (!S.run) await api('POST', `/api/runs/${id}/start`); await api('POST', `/api/runs/${id}/mdm`); }
    else if (name === 'reveal' || name === 'hide') await api('POST', `/api/runs/${id}/${name}`);
    else if (name === 'reset') { await api('DELETE', `/api/runs/${id}`); if (isUpload(id)) { S.id = null; S.info = null; $('#main').innerHTML = '<p class="muted">The uploaded payload is removed.</p>'; await loadList(); return; } }
    if (name === 'audit') S.tab = 'engine'; else if (name.startsWith('hitl')) S.tab = 'review';
    if (name === 'mdm') S.tab = 'matching'; if (name === 'reveal') S.tab = 'key';
    await refreshRun(); await loadList();
  } catch (e) { S.msg = e.message; }
  await draw();
}
$('#cases').addEventListener('click', async e => { const b = e.target.closest('.case-btn'); if (!b) return; S.tab = 'payload'; S.sub = {}; await loadCase(b.dataset.id); history.replaceState(null, '', '#' + b.dataset.id); await loadList(); await draw(); });
$('#main').addEventListener('click', async e => {
  const a = e.target.closest('[data-act]'); if (a) { a.disabled = true; return a.dataset.act.startsWith('rv-') ? reviewAct(a.dataset.act, a) : act(a.dataset.act); }
  const t = e.target.closest('[data-tab]'); if (t) { S.tab = t.dataset.tab; return draw(); }
  const sb = e.target.closest('[data-sub]'); if (sb) { const [k, v] = sb.dataset.sub.split(':'); S.sub[k] = v; return drawTab(); }
  const rb2 = e.target.closest('[data-rule]'); if (rb2) { e.preventDefault(); return openRule(rb2); }
  const inf = e.target.closest('.info'); if (inf) { e.preventDefault(); return showPop(inf); }
  const bx = e.target.closest('[data-r]'); if (bx) return openDrawer(R.getRegistry()[+bx.dataset.r], bx);
  const rb = e.target.closest('.row-btn'); if (rb) { const x = document.getElementById(rb.dataset.row); const open = x.hidden; x.hidden = !open; rb.setAttribute('aria-expanded', String(open)); return; }
  const fh = e.target.closest('.fh'); if (fh) { const f = document.getElementById(fh.dataset.f); f.classList.toggle('open'); fh.setAttribute('aria-expanded', String(f.classList.contains('open'))); }
});
$('#main').addEventListener('change', e => { if (e.target.closest && e.target.closest('.rv-form')) syncForms(); });
$('#main').addEventListener('toggle', e => { const d = e.target; if (d.matches && d.matches('details.tnode') && d.open && !d.dataset.done) { d.dataset.done = '1'; d.querySelector('.tkids').innerHTML = R.treeChildren(+d.dataset.node); } }, true);
function showPop(btn) {
  const pop = $('#pop'); const path = btn.dataset.info; pop.innerHTML = R.infoHtml(path, ''); pop.hidden = false;
  const r = btn.getBoundingClientRect(); pop.style.left = Math.max(8, Math.min(window.scrollX + r.left, window.scrollX + window.innerWidth - 350)) + 'px'; pop.style.top = (window.scrollY + r.bottom + 6) + 'px';
}
document.addEventListener('click', e => { if (!e.target.closest('.info') && !e.target.closest('#pop')) $('#pop').hidden = true; });
const ruleCache = {};
async function openRule(btn) {
  const id = btn.dataset.rule, res = R.currentResult();
  try {
    const rule = ruleCache[id] ||= await api('GET', '/api/rules/' + encodeURIComponent(id)); const focus = {};
    if (btn.dataset.step !== undefined && res) focus.step = res.premium.steps[+btn.dataset.step];
    if (btn.dataset.check && res) focus.check = res.checks.find(c => c.check_id === btn.dataset.check);
    if (btn.dataset.outcome) focus.outcome = true;
    const c = R.ruleDrawerContent(rule, res, focus); $('#dr-title').textContent = c.title; $('#dr-body').innerHTML = c.body;
    if (sel) sel.classList.remove('sel'); sel = null; $('#drawer').classList.add('open'); $('#drawer').setAttribute('aria-hidden', 'false'); $('#scrim').classList.add('open'); $('#dr-close').focus();
  } catch (e) {
    $('#dr-title').textContent = 'The rule could not be shown'; $('#dr-body').innerHTML = `<div class="msg">${esc(e.message)}. If the server was started before the latest update, stop it and start it again with python tools/demo/serve.py.</div>`;
    $('#drawer').classList.add('open'); $('#drawer').setAttribute('aria-hidden', 'false'); $('#scrim').classList.add('open');
  }
}
let sel = null;
function openDrawer(item, el) {
  const c = R.drawerContent(item); $('#dr-title').textContent = c.title; $('#dr-body').innerHTML = c.body;
  if (sel) sel.classList.remove('sel'); sel = el; if (el) el.classList.add('sel');
  $('#drawer').classList.add('open'); $('#drawer').setAttribute('aria-hidden', 'false'); $('#scrim').classList.add('open'); $('#dr-close').focus();
}
function closeDrawer() { $('#drawer').classList.remove('open'); $('#drawer').setAttribute('aria-hidden', 'true'); $('#scrim').classList.remove('open'); if (sel) { sel.classList.remove('sel'); sel.focus(); sel = null; } }
$('#dr-close').onclick = closeDrawer; $('#scrim').onclick = closeDrawer; document.addEventListener('keydown', e => { if (e.key === 'Escape') { closeDrawer(); $('#pop').hidden = true; } });
$('#resetall').onclick = async () => { await api('DELETE', '/api/runs'); S.id = null; S.info = null; $('#main').innerHTML = '<p class="muted">All runs are reset. Choose a case.</p>'; await loadList(); };
$('#up').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { const r = await api('POST', '/api/runs/upload', JSON.parse(await f.text())); await loadCase(r.id); await loadList(); await draw(); } catch (x) { $('#main').innerHTML = `<div class="msg">${esc(x.message)}</div>`; } e.target.value = ''; };

(async () => {
  S.defs = await api('GET', '/api/definitions'); await loadList();
  const h = (location.hash || '').slice(1) || 'w1'; if (S.cases.some(c => c.id === h)) { await loadCase(h); await loadList(); await draw(); } else $('#main').innerHTML = '<p class="muted">Choose a case.</p>';
})();
