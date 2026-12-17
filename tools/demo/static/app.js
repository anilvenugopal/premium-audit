// The demonstration application. A hash router chooses an area (cases, method, documentation) and the shell draws its regions: rail, top bar, left panel, main area and status bar.
// A case is loaded from the server, its steps run on request, and every view is drawn from the JSON the server returns.
import * as R from './js/render.js';
import { api, isUpload } from './js/api.js';
import { esc, ico, toast, modal, takeConfirm, closeOverlay, openMenu, openPalette, pref, setPref, applyMode, initialMode } from './js/ui.js';
import * as D from './js/docs.js';
import { mountViewer } from './js/viewer.js';
import { METHOD_NAV, loadMethod, renderMethodSection } from './js/method.js';
const $ = s => document.querySelector(s);

const S = {
  cases: [], uploads: [], runs: {}, outcomes: {}, defs: null, r: { area: 'cases' }, tok: 0,
  presenter: pref('presenter', '1') === '1', large: pref('large', '0') === '1', mode: 'light',
  panel: { q: '', line: 'all', collapsed: pref('panel', '0') === '1' }, grid: { tab: 'all', q: '', sort: ['n', 1], state: '', progress: '' },
  rules: { rows: null, q: '', kind: '', line: '', layer: '', status: '', state: '', sort: ['id', 1] },
  data: { list: null, q: '', sort: ['name', 1], pq: '', cache: {}, facets: {}, name: null, qs: null, view: 'rows', q2: '', f: {}, asof: '', shown: 200, sort2: null },
  lib: { rows: null, q: '', case: '', type: '', form: '', leg: '', sort: ['n', 1], shown: 100 },
  id: null, info: null, run: null, payload: null, eff: null, docs: [], out: {}, key: null, review: null, sub: {}, busy: null, about: false, msg: ''
};
const all = () => [...S.cases, ...S.uploads];
const byId = id => all().find(c => c.id === id);

// ---------------------------------------------------------------- loading
async function loadList() {
  const [cases, runs] = await Promise.all([api('GET', '/api/cases'), api('GET', '/api/runs')]);
  S.cases = cases.map(c => ({ ...c, n: +((c.id.match(/\d+/) || [0])[0]), state: (c.location || '').split(',').pop().trim() }));
  S.runs = runs;
  S.uploads = Object.values(runs).filter(r => r.source === 'upload').map(u => ({ id: u.id, label: u.id, kind: u.kind, insured: u.insured || 'Uploaded payload', location: '', state: '', line: '', tests: 'A payload loaded from a file. It has no documents, no answer key and no answer sheet.', documents: 0, n: 1e6, upload: true }));
  for (const id of Object.keys(S.outcomes)) if (!((runs[id] || {}).artifacts || []).includes('result')) delete S.outcomes[id];
}
async function loadCase(id) {
  S.id = id; S.out = {}; S.key = null; S.eff = null; S.sub = {}; S.busy = null; S.msg = '';
  if (isUpload(id)) {
    S.run = await api('GET', '/api/runs/' + id);
    S.info = { id, label: id, kind: S.run.kind, insured: S.run.insured || 'Uploaded payload', location: '', tests: 'A payload loaded from a file. It has no documents, no answer key and no answer sheet.', sheet_size: 0, has_sheet: false };
    S.docs = []; S.payload = await api('GET', `/api/runs/${id}/payload`);
  } else {
    S.info = await api('GET', '/api/cases/' + id); S.run = S.info.run; S.payload = await api('GET', `/api/cases/${id}/payload`);
    S.docs = S.info.kind === 'audit' ? await api('GET', `/api/cases/${id}/documents`) : [];
  }
  await loadReview(); if (S.run && S.run.revealed) await loadKey();
}
async function loadReview() { S.review = null; if (S.info && S.info.kind === 'audit' && S.run && (S.run.steps || {}).audit) { try { S.review = await api('GET', `/api/runs/${S.id}/review`); } catch (e) { S.review = null; } } }
async function loadKey() { try { S.key = await api('GET', `/api/runs/${S.id}/key`); } catch (e) { S.key = null; } }
async function refreshRun() {
  S.run = isUpload(S.id) ? await api('GET', '/api/runs/' + S.id) : (await api('GET', '/api/cases/' + S.id)).run;
  S.out = {}; S.key = null; S.eff = null; delete S.outcomes[S.id]; await loadReview(); if (S.run && S.run.revealed) await loadKey();
}
async function output(name) { if (!(name in S.out)) { try { S.out[name] = await api('GET', `/api/runs/${S.id}/output/${name}`); } catch (e) { S.out[name] = null; } } return S.out[name]; }
// the engine's own outcome for each run that has one, for the case grid. It is engine output, never the key.
async function fillOutcomes() {
  await Promise.all(Object.entries(S.runs).filter(([id, r]) => (r.artifacts || []).includes('result') && !S.outcomes[id]).map(async ([id]) => {
    try { const r = await api('GET', `/api/runs/${id}/output/result`); S.outcomes[id] = { code: r.outcome.code, premium: r.premium.final_premium, items: (r.outcome.review_items || []).length }; } catch (e) { /* no result yet */ }
  }));
}

// ---------------------------------------------------------------- routes
function parse() {
  const raw = (location.hash || '').replace(/^#\/?/, ''), qi = raw.indexOf('?'), q = qi >= 0 ? raw.slice(qi + 1) : '';
  const [a, b, c, d] = (qi >= 0 ? raw.slice(0, qi) : raw).split('/').filter(Boolean).map(decodeURIComponent);
  if (!a || (a === 'cases' && !b)) return { area: 'cases' };
  if (a === 'library') return { area: 'library' };
  if (a === 'rules') return { area: 'rules', id: b, q };
  if (a === 'data') return { area: 'data', table: b, q };
  if (a === 'method') return { area: 'method', sec: b || 'overview' };
  if (a === 'help') return { area: 'help', sec: D.isSection(b) ? b : D.DEFAULT };
  if (a === 'docs') return { area: 'help', sec: D.sectionOfSlug(b), redirect: true };   // the old address of the documentation pages
  if (a === 'cases') return b && c === 'doc' && d ? { area: 'cases', id: b, doc: d, q } : { area: 'cases', id: b, step: c, view: d };
  return { area: 'cases', id: a, legacy: true };
}
const hrefCase = (id, step, view) => '#/cases/' + [id, step, view].filter(Boolean).map(encodeURIComponent).join('/');
const go = h => { if (location.hash === h) return route(); location.hash = h; };

async function route() {
  const tok = ++S.tok, r = parse(); S.r = r; closeOverlay(); closeDrawer();
  if (r.legacy) { history.replaceState(null, '', hrefCase(r.id)); r.legacy = false; }
  if (r.redirect) { history.replaceState(null, '', '#/help/' + r.sec); r.redirect = false; }
  try {
    if (!S.cases.length) await loadList();
    if (r.area === 'cases' && r.id && (S.id !== r.id || !S.info)) { $('#main').innerHTML = '<p class="lp__note">Loading.</p>'; drawChrome(); try { await loadCase(r.id); } catch (e) { S.info = null; S.id = null; if (tok === S.tok) { drawChrome(); drawPanel(); $('#main').innerHTML = `<div class="page"><div class="empty">There is no case ${esc(r.id)}.<br><br><a class="btn primary" href="#/cases">Open the case list</a></div></div>`; } return; } }
    if (tok !== S.tok) return;
    if (r.area === 'cases' && r.id) { const st = stepsFor(), step = st.find(s => s.k === r.step) || st[0]; r.step = step.k; r.view = step.views.some(v => v[0] === r.view) ? r.view : step.views[0][0]; }
    drawChrome(); drawPanel();
    if (r.area === 'cases') { if (!r.id) await showGrid(tok); else if (r.doc) await showViewer(r, tok); else await showCase(tok); }
    else if (r.area === 'library') await showLibrary(tok);
    else if (r.area === 'rules') await (r.id ? showRule(r, tok) : showRules(r, tok));
    else if (r.area === 'data') await (r.table ? showTable(r, tok) : showDataIndex(r, tok));
    else if (r.area === 'method') await showMethod(r, tok);
    else await showHelp(r, tok);
    if (tok === S.tok) drawChrome();
  } catch (e) { if (tok === S.tok) $('#main').innerHTML = `<div class="page"><div class="empty">This page could not be drawn.<br><span class="muted">${esc(e.message)}</span></div></div>`; }
}

// ---------------------------------------------------------------- the chrome: rail, top bar, status bar
function drawChrome() {
  const r = S.r, area = r.area, c = S.info && r.id ? S.info : null;
  $('#rail').innerHTML = `<div class="brand" aria-hidden="true">PA</div>
    <a class="rail__btn ${area === 'cases' ? 'is-active' : ''}" href="#/cases" data-tip="Cases" aria-label="Cases" ${area === 'cases' ? 'aria-current="page"' : ''}>${ico('list', 'lg')}</a>
    <a class="rail__btn ${area === 'library' ? 'is-active' : ''}" href="#/library" data-tip="Document library" aria-label="Document library" ${area === 'library' ? 'aria-current="page"' : ''}>${ico('folder', 'lg')}</a>
    <a class="rail__btn ${area === 'rules' ? 'is-active' : ''}" href="#/rules" data-tip="Rules" aria-label="Rules" ${area === 'rules' ? 'aria-current="page"' : ''}>${ico('rules', 'lg')}</a>
    <a class="rail__btn ${area === 'data' ? 'is-active' : ''}" href="#/data" data-tip="Reference data" aria-label="Reference data" ${area === 'data' ? 'aria-current="page"' : ''}>${ico('table', 'lg')}</a>
    <a class="rail__btn ${area === 'method' ? 'is-active' : ''}" href="#/method" data-tip="Method" aria-label="Method" ${area === 'method' ? 'aria-current="page"' : ''}>${ico('book', 'lg')}</a>
    <div class="rail__sp"></div>
    <button class="rail__btn" data-act="theme" data-tip="${S.mode === 'dark' ? 'Light theme' : 'Dark theme'}" aria-label="Switch theme">${ico(S.mode === 'dark' ? 'sun' : 'moon', 'lg')}</button>
    <button class="rail__btn" data-act="shortcuts" data-tip="Keyboard shortcuts" aria-label="Keyboard shortcuts">${ico('kbd', 'lg')}</button>`;
  let crumbs = '<b>Cases</b>';
  if (area === 'cases' && r.id) {
    const label = c ? `${esc(c.label)} ${esc(c.insured)}` : esc(r.id);
    crumbs = r.doc ? `<a href="#/cases">Cases</a><span class="sep">/</span><a href="${hrefCase(r.id)}">${label}</a><span class="sep">/</span><a href="${hrefCase(r.id, 'inputs', 'documents')}">Documents</a><span class="sep">/</span><b>${esc(r.doc)}</b>` : `<a href="#/cases">Cases</a><span class="sep">/</span><b>${label}</b>`;
  }
  if (area === 'library') crumbs = '<b>Document library</b>';
  const gd = guideOf(area, r.q);
  if (area === 'rules') crumbs = gd ? `<a href="#/rules">Rules</a><span class="sep">/</span><b>${esc(gd[1])}</b>` : r.id ? `<a href="#/rules">Rules</a><span class="sep">/</span><b>${esc(r.id)}</b>` : '<b>Rules</b>';
  if (area === 'data') crumbs = gd && !r.table ? `<a href="#/data">Reference data</a><span class="sep">/</span><b>${esc(gd[1])}</b>` : r.table ? `<a href="#/data">Reference data</a><span class="sep">/</span><b>${esc(r.table)}</b>` : '<b>Reference data</b>';
  if (area === 'method') crumbs = `<a href="#/method">Method</a><span class="sep">/</span><b>${esc((METHOD_NAV.find(m => m[0] === r.sec) || METHOD_NAV[0])[1])}</b>`;
  if (area === 'help') crumbs = `<a href="#/help">Help</a><span class="sep">/</span><b>${esc((D.SECTIONS.find(x => x.id === r.sec) || D.SECTIONS[0]).title)}</b>`;
  $('#top').innerHTML = `<nav class="crumbs" aria-label="Breadcrumb">${crumbs}</nav>
    <button class="jump" data-act="palette" aria-label="Jump to a case, step or page">${ico('search')}<span>Jump to a case, step or page</span><kbd>Ctrl K</kbd></button>
    <div class="topbar__right"><a class="iconbtn ${area === 'help' ? 'is-active' : ''}" href="#/help" data-tip="Help" aria-label="Help" ${area === 'help' ? 'aria-current="page"' : ''}>${ico('help')}</a><button class="switch" role="switch" aria-checked="${S.presenter}" data-act="presenter"><i></i>Presenter tools</button><button class="iconbtn" data-act="menu" aria-label="More actions">${ico('sliders')}</button></div>`;
  const run = c ? S.run || { steps: {} } : null, st = (run && run.steps) || {}, open = c && S.review ? S.review.items.length - S.review.items.filter(i => i.decision).length : 0;
  const left = c ? `<span>${esc(c.label)} · ${esc(c.insured)}</span><span>${c.kind === 'audit' ? (st.audit ? 'Audit done' + (S.review && S.review.items.length ? ` · ${S.review.items.length - open} of ${S.review.items.length} decisions` : '') : 'Audit not run') : 'Application'}${st.mdm ? ' · Matching done' : ''}</span>` : area === 'rules' ? `<span>${S.rules.rows ? S.rules.rows.length : 0} rules</span>` : area === 'data' ? `<span>${S.data.list ? S.data.list.length : 0} reference tables</span>` : area === 'library' ? `<span>${S.lib.rows ? S.lib.rows.length : 0} documents in ${S.cases.filter(x => x.kind === 'audit').length} cases</span>` : `<span>${all().length} cases</span>`;
  const key = S.presenter ? `<span class="keystate ${run && run.revealed ? 'open' : ''}">${ico(run && run.revealed ? 'alert' : 'lock')}${run && run.revealed ? 'Answer key revealed' : 'Answer key hidden'}</span>` : '';
  $('#status').innerHTML = `${left}<span class="sp"></span>${key}`;
}

// ---------------------------------------------------------------- the left panel
const reached = id => { const r = S.runs[id], st = (r && r.steps) || {}; return !r ? [0, 'Not started'] : r.revealed ? [4, 'Revealed'] : st.mdm ? [3, 'Matched'] : st.hitl ? [2, 'Reviewed'] : st.audit ? [1, 'Audited'] : [0, 'Not started']; };
function drawPanel() {
  const r = S.r, p = $('#panel'); p.hidden = false; p.className = 'lpanel';
  if ((r.area === 'cases' && (!r.id || r.doc)) || r.area === 'library' || r.area === 'rules' || (r.area === 'data' && !r.table)) { p.hidden = true; return; }
  if (r.area === 'cases') {
    p.classList.toggle('collapsed', S.panel.collapsed);
    p.innerHTML = `<div class="lp__head"><span class="lp__title">Cases</span><button class="iconbtn" data-act="collapse" aria-label="${S.panel.collapsed ? 'Expand' : 'Collapse'} the case list">${ico('panel')}</button></div>
      <div class="lp__tools"><input class="input" id="pq" placeholder="Search by id, name or state" value="${esc(S.panel.q)}" aria-label="Search cases"><div class="seg" role="group" aria-label="Line">${[['all', 'All'], ['WC', 'WC'], ['GL', 'GL']].map(([k, l]) => `<button data-act="pline" data-v="${k}" aria-pressed="${S.panel.line === k}">${l}</button>`).join('')}</div></div><nav class="lp__list" id="plist" aria-label="Cases"></nav>`;
  } else if (r.area === 'data') {
    p.innerHTML = `<div class="lp__head"><span class="lp__title">Reference data</span></div><div class="lp__tools"><input class="input" id="dpq" placeholder="Search the tables" value="${esc(S.data.pq)}" aria-label="Search the tables"></div><nav class="lp__list" id="plist" aria-label="Reference tables"></nav>`;
  } else if (r.area === 'method') {
    p.innerHTML = `<div class="lp__head"><span class="lp__title">Method</span></div><nav class="lp__list" id="plist" aria-label="Method sections"></nav>`;
  } else {
    p.innerHTML = `<div class="lp__head"><span class="lp__title">Help</span></div><nav class="lp__list" id="plist" aria-label="Sections of the help page"></nav>`;
  }
  drawPlist();
}
function drawPlist() {
  const r = S.r, el = $('#plist'); if (!el) return;
  if (r.area === 'cases') {
    const q = S.panel.q.toLowerCase(), cur = r.id, step = r.step && r.step !== 'inputs' ? r.step : '';
    const match = c => (S.panel.line === 'all' || c.line === S.panel.line || c.upload) && (!q || (c.label + ' ' + c.insured + ' ' + c.state).toLowerCase().includes(q));
    const groups = [['Workers’ compensation', S.cases.filter(c => c.kind === 'audit' && c.line === 'WC')], ['General liability', S.cases.filter(c => c.kind === 'audit' && c.line === 'GL')], ['Applications', S.cases.filter(c => c.kind === 'application')], ['Uploaded payloads', S.uploads]];
    el.innerHTML = groups.map(([t, cs]) => { const f = cs.filter(match); return f.length ? `<div class="grp"><span>${t}</span><span>${f.length}</span></div>${f.map(c => `<a class="pitem ${c.id === cur ? 'is-active' : ''}" href="${hrefCase(c.id, step)}" title="${esc(c.label + ' ' + c.insured)}" ${c.id === cur ? 'aria-current="page"' : ''}><span class="id">${esc(c.label)}</span><span class="nm">${esc(c.insured)}</span><span class="dotstate s${reached(c.id)[0]}" title="${reached(c.id)[1]}"></span></a>`).join('')}` : ''; }).join('') || '<p class="lp__note">No case matches.</p>';
  } else if (r.area === 'data') {
    const q = S.data.pq.toLowerCase(); el.innerHTML = (S.data.list || []).filter(t => !q || t.name.includes(q) || t.description.toLowerCase().includes(q)).map(t => `<a class="pitem ${t.name === r.table ? 'is-active' : ''}" href="#/data/${esc(t.name)}" title="${esc(t.description)}"><span class="nm mono">${esc(t.name)}</span><span class="no">${t.rows}</span></a>`).join('') || '<p class="lp__note">No table matches.</p>';
  } else if (r.area === 'method') {
    el.innerHTML = METHOD_NAV.filter(m => m[0] !== 'networks' || S.presenter).map(([k, t], i) => `<a class="pitem ${k === r.sec ? 'is-active' : ''}" href="#/method/${k}"><span class="no">${k === 'networks' ? '' : i + 1}</span><span class="nm">${esc(t)}</span></a>`).join('');
  } else {
    const cur = S.helpCur || { sec: r.sec, h: null };
    el.innerHTML = D.SECTIONS.map((s, i) => {
      const on = s.id === cur.sec, sub = on && S.help ? (S.help.sections.find(x => x.id === s.id) || { toc: [] }).toc : [];
      return `<a class="pitem ${on ? 'is-active' : ''}" href="#/help/${s.id}" data-scroll="${s.id}" ${on ? 'aria-current="true"' : ''}><span class="no">${i + 1}</span><span class="nm">${esc(s.title)}</span></a>`
        + sub.map(t => `<a class="pitem sub ${cur.h === t.id ? 'is-active' : ''}" href="#/help/${s.id}" data-scroll="${esc(t.id)}"><span class="nm">${esc(t.text)}</span></a>`).join('');
    }).join('');
  }
}

// ---------------------------------------------------------------- the case grid
const money = n => '$' + Math.round(n).toLocaleString('en-US');
function gridRows() {
  const g = S.grid, q = g.q.toLowerCase(), rd = c => reached(c.id)[0];
  const rows = all().filter(c => (g.tab === 'all' || (g.tab === 'WC' && c.kind === 'audit' && c.line === 'WC') || (g.tab === 'GL' && c.line === 'GL') || (g.tab === 'app' && c.kind === 'application') || (g.tab === 'prog' && rd(c) > 0 && rd(c) < 4) || (g.tab === 'new' && rd(c) === 0))
    && (!q || (c.label + ' ' + c.insured + ' ' + c.state + ' ' + c.tests).toLowerCase().includes(q)) && (!g.state || c.state === g.state) && (!g.progress || reached(c.id)[1] === g.progress));
  const [k, d] = g.sort; return rows.sort((a, b) => (typeof a[k] === 'number' ? a[k] - b[k] : String(a[k]).localeCompare(String(b[k]))) * d);
}
function pips(c) {
  const r = S.runs[c.id], st = (r && r.steps) || {}, o = S.outcomes[c.id], app = c.kind === 'application', v = ['done'];
  if (!app) { v.push(st.audit ? 'done' : ''); v.push(!st.audit ? '' : (o ? o.items : 0) > ((st.hitl || {}).applied || 0) ? 'attn' : 'done'); }
  v.push(st.mdm ? 'done' : ''); if (!c.upload) v.push(r && r.revealed ? 'key' : '');
  return `<span class="pips" title="${reached(c.id)[1]}">${v.map(x => `<i class="pip ${x}"></i>`).join('')}</span>`;
}
const outcomeTone = code => /additional|owed|due/i.test(code) ? 'warning' : /return|refund/i.test(code) ? 'success' : 'neutral';
function drawGridTable() {
  const rows = gridRows(), g = S.grid;
  const th = (k, t) => `<th data-act="sort" data-v="${k}" aria-sort="${g.sort[0] === k ? (g.sort[1] > 0 ? 'ascending' : 'descending') : 'none'}">${t}${g.sort[0] === k ? (g.sort[1] > 0 ? ' &#9650;' : ' &#9660;') : ''}</th>`;
  $('#gtable').innerHTML = `<table class="cg"><thead><tr>${th('n', 'Case')}${th('insured', 'Insured')}${th('state', 'State')}${th('line', 'Line')}<th>Kind</th><th>What it tests</th>${th('documents', 'Docs')}<th>Progress</th><th>Engine outcome</th></tr></thead><tbody>
    ${rows.map(c => { const o = S.outcomes[c.id]; return `<tr data-act="open" data-v="${esc(c.id)}" tabindex="0"><td><b class="mono">${esc(c.label)}</b></td><td><b style="font-weight:600">${esc(c.insured)}</b></td><td>${esc(c.state)}</td><td>${c.line ? `<span class="badge ${c.line === 'WC' ? 'tone-info' : 'tone-accent'}">${esc(c.line)}</span>` : ''}</td><td>${c.kind === 'audit' ? 'Audit' : 'Application'}</td><td class="tests" title="${esc(c.tests)}">${esc(c.tests)}</td><td>${c.documents || '&ndash;'}</td><td>${pips(c)}</td><td>${o ? `<span class="badge tone-${outcomeTone(o.code)}">${esc(R.human(o.code))}</span> <span class="mono">${money(o.premium)}</span>` : '<span class="faint">&ndash;</span>'}</td></tr>`; }).join('')
      || `<tr><td colspan="9"><div class="empty bare"><h3>No case matches</h3><p>Change or clear the filters.</p><button class="btn" data-act="gclear">Clear filters</button></div></td></tr>`}</tbody></table>`;
  $('#gfoot').innerHTML = `<span>${rows.length ? `1 to ${rows.length} of ${rows.length}` : '0 cases'}</span><span class="faint">Select a row to open the case</span>`;
}
function drawGridControls() {
  const g = S.grid, cnt = f => all().filter(f).length, states = [...new Set(all().map(c => c.state).filter(Boolean))].sort(), rd = c => reached(c.id)[0];
  const tabs = [['all', 'All', all().length], ['WC', 'Workers’ compensation', cnt(c => c.kind === 'audit' && c.line === 'WC')], ['GL', 'General liability', cnt(c => c.line === 'GL')], ['app', 'Applications', cnt(c => c.kind === 'application')], ['prog', 'In progress', cnt(c => rd(c) > 0 && rd(c) < 4)], ['new', 'Not started', cnt(c => rd(c) === 0)]];
  $('#gtabs').innerHTML = tabs.map(([k, l, n]) => `<button class="gtab" role="tab" data-act="gtab" data-v="${k}" aria-selected="${g.tab === k}">${l}<em>${n}</em></button>`).join('');
  $('#gtool').innerHTML = `<input class="input" id="gq" placeholder="Search id, insured, state or what it tests" value="${esc(g.q)}" aria-label="Search cases">
    <select class="pill" data-sel="state" aria-label="State"><option value="">State</option>${states.map(s => `<option ${g.state === s ? 'selected' : ''}>${esc(s)}</option>`).join('')}</select>
    <select class="pill" data-sel="progress" aria-label="Progress"><option value="">Progress</option>${['Not started', 'Audited', 'Reviewed', 'Matched', 'Revealed'].map(s => `<option ${g.progress === s ? 'selected' : ''}>${s}</option>`).join('')}</select>
    ${g.q || g.state || g.progress || g.tab !== 'all' ? '<button class="btn sm" data-act="gclear">Clear filters</button>' : ''}`;
}
async function showGrid(tok) {
  await fillOutcomes(); if (tok !== S.tok) return;
  $('#main').innerHTML = `<div class="page"><h1>Cases</h1><p class="lede">${all().length} cases. Choose one to run the audit, record decisions, match parties and, when you are ready, reveal the answer key.</p>
    <div class="card"><div class="gtabs" role="tablist" id="gtabs"></div><div class="gtool" id="gtool"></div><div class="tablewrap" id="gtable"></div><div class="gridfoot" id="gfoot"></div></div></div>`;
  drawGridControls(); drawGridTable(); $('#main').scrollTop = 0;
}

// ---------------------------------------------------------------- a case: header, step bar and the view of the step
const time = x => x ? new Date(x.at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '';
function stepsFor() {
  const i = S.info, r = S.run || { steps: {} }, st = r.steps || {}, app = i.kind === 'application';
  const items = S.review ? S.review.items.length : 0, decided = S.review ? S.review.items.filter(x => x.decision).length : 0, open = items - decided, a = !!st.audit;
  const out = [{ k: 'inputs', t: app ? 'Application' : 'Inputs', views: [...(S.docs.length ? [['documents', 'Documents']] : []), ['payload', app ? 'Application' : 'Payload']], st: 'done', sub: app ? 'Application record' : S.docs.length ? `${S.docs.length} documents` : 'Payload' }];
  if (!app) {
    out.push({ k: 'audit', t: 'Audit', views: [['result', 'Engine output']], st: S.busy === 'audit' ? 'running' : a ? 'done' : 'ready', sub: S.busy === 'audit' ? 'Running' : a ? 'Run ' + time(st.audit) : 'Ready to run' });
    out.push({ k: 'review', t: 'Review', views: [['items', 'Review items'], ['after', 'After decisions']], st: !a ? 'locked' : !items ? 'done' : open > 0 ? 'attn' : 'done', sub: !a ? 'Needs the audit' : !items ? 'Nothing to decide' : `${decided} of ${items} decided` });
  }
  out.push({ k: 'matching', t: 'Matching', views: [['who', 'Who is who'], ['relations', 'Relationships'], ['patterns', 'Patterns'], ['files', 'Files']], st: S.busy === 'mdm' ? 'running' : !app && !a ? 'locked' : st.mdm ? 'done' : 'ready', sub: S.busy === 'mdm' ? 'Running' : !app && !a ? 'Needs the audit' : st.mdm ? `${st.mdm.flags} flag${st.mdm.flags === 1 ? '' : 's'}` : 'Ready to run' });
  if (S.presenter && !isUpload(S.id)) out.push({ k: 'key', t: 'Answer key', views: [['key', 'Answer key'], ['compare', 'Compare']], st: r.revealed ? 'revealed' : 'locked', sub: r.revealed ? 'Revealed' : 'Hidden until reveal' });
  return out.map((s, n) => ({ ...s, n }));
}
function nextStep() {
  const i = S.info, r = S.run || { steps: {} }, st = r.steps || {}, app = i.kind === 'application', open = S.review ? S.review.items.filter(x => !x.decision).length : 0;
  if (!app && !st.audit) return { t: 'Run the engine', act: 'audit' };
  if (!app && open > 0) return { t: 'Review decisions', go: 'review' };
  if (!st.mdm) return { t: 'Run matching', act: 'mdm' };
  if (S.presenter && !isUpload(S.id) && !r.revealed) return { t: 'Reveal the answer key', act: 'reveal' };
  return null;
}
const ph = (c, l, cur) => `<a class="${cur ? 'is-on' : ''}"`;
function frame() {
  const i = S.info, r = S.r, steps = stepsFor(), nx = nextStep(), long = (i.tests || '').length > 170;
  const stepEl = s => {
    const link = s.st !== 'locked' || s.k === 'key', sym = s.st === 'done' || s.st === 'revealed' ? ico('check') : s.st === 'locked' ? ico('lock') : s.st === 'attn' ? ico('alert') : s.st === 'running' ? '' : s.n + 1;
    return `<${link ? 'a' : 'span'} class="step ${s.st} ${s.k === r.step ? 'is-active' : ''}" ${link ? `href="${hrefCase(S.id, s.k)}"` : 'aria-disabled="true"'} ${s.k === r.step ? 'aria-current="step"' : ''}><span class="dot">${sym}</span><span><b>${esc(s.t)}</b><small>${esc(s.sub)}</small></span></${link ? 'a' : 'span'}>`;
  };
  const line = i.line ? `<span class="badge ${i.line === 'WC' ? 'tone-info' : 'tone-accent'}">${i.line === 'WC' ? 'Workers’ comp' : 'General liability'}</span>` : '';
  return `<div class="wshead"><div class="wstitle"><div class="grow"><h1>${esc(i.insured)}<span class="idchip">${esc(i.label)}</span>${line}${i.location ? `<span class="badge tone-neutral">${esc(i.location)}</span>` : ''}<span class="badge tone-neutral">${i.kind === 'audit' ? 'Audit' : 'Application'}</span></h1>
    <div class="wsabout ${S.about ? 'open' : ''}">${esc(i.tests || '')}</div>${long ? `<button class="linkbtn" data-act="about">${S.about ? 'Show less' : 'Show more'}</button>` : ''}</div>
    <div class="wsact">${nx ? `<button class="btn primary" data-act="next" ${S.busy ? 'disabled' : ''}>${esc(nx.t)} ${ico('arrow')}</button>` : '<span class="badge tone-success">All steps done</span>'}</div></div>
    <nav class="pipe" aria-label="Pipeline steps">${steps.map(stepEl).join('')}</nav></div><div class="page" id="view"></div>`;
}
async function showCase(tok) {
  $('#main').innerHTML = frame(); const keep = S.keepScroll; S.keepScroll = null;
  await drawView(tok); if ($('#main') && tok === S.tok) $('#main').scrollTop = keep || 0;
}
// a group of buttons that changes how a view is shown, not which view it is
const seg = (name, options, dflt) => { const cur = S.sub[name] || dflt; return `<div class="seg" role="group">${options.map(([k, l]) => `<button data-sub="${name}:${k}" aria-pressed="${k === cur}">${esc(l)}</button>`).join('')}</div>`; };
const alertBox = (text, tone = 'info', icon = 'info') => `<div class="alert tone-${tone}"><span>${ico(icon)}</span><span>${text}</span></div>`;
const emptyBox = (title, text, btn = '') => `<div class="empty"><h3>${esc(title)}</h3><p>${esc(text)}</p>${btn}</div>`;
const runBtn = (act, label, primary = true) => `<button class="btn ${primary ? 'primary' : ''}" data-act="${act}" ${S.busy ? 'disabled' : ''}>${act === 'reveal' ? '' : ico('play')} ${esc(label)}</button>`;
const jsonBlock = j => `<pre style="background:var(--surface-recessed);border:1px solid var(--border);border-radius:var(--r-md);padding:12px;overflow:auto;max-height:70vh;font-size:12px">${esc(JSON.stringify(j, null, 1))}</pre>`;
const HOWLINK = '<p class="howlink"><a class="link-btn" href="#/help/engine">How the engine works: its parts, the order it runs the rules in, and where each fact goes</a></p>';
function resultParts(r) { const mode = S.sub.rv || 'form'; return { opt: seg('rv', [['form', 'As a form'], ['all', 'All fields']], 'form'), body: mode === 'all' ? R.renderTree(r) + HOWLINK : R.renderResult() }; }

function context(extra) {
  const docs = Object.fromEntries(S.docs.map(d => [d.document_id, { file: d.file, type: d.type, rendering: d.rendering }]));
  const upl = isUpload(S.id), loc = S.info && S.info.location || '';
  const viewer = (id, l) => { const q = new URLSearchParams(); if (l) { if (l.page) q.set('page', l.page); if (l.box) q.set('box', l.box.join(',')); if (l.sheet) q.set('sheet', l.sheet); if (l.cells && l.cells.length) q.set('cells', l.cells.join(',')); if (l.raw) q.set('raw', l.raw); if (l.label) q.set('label', l.label); } const s = q.toString(); return `#/cases/${encodeURIComponent(S.id)}/doc/${encodeURIComponent(id)}${s ? '?' + s : ''}`; };
  return { id: S.id, key: S.id, insured: S.info.insured, city: loc, payload: S.payload, docs, docUrl: (id, l) => !upl && docs[id] ? viewer(id, l) : null, ...extra };
}
const useContext = extra => R.setContext(context(extra), S.defs);

async function drawView(tok) {
  const r = S.r, steps = stepsFor(), step = steps.find(s => s.k === r.step) || steps[0], view = r.view; let out;
  try { out = await viewOf(step.k, view); } catch (e) { out = { body: `<div class="empty">This view could not be drawn.<br><span class="muted">${esc(e.message)}</span></div>` }; }
  if (tok !== S.tok || !$('#view')) return;
  const run = S.run || { artifacts: [] };
  const nav = step.views.length > 1 ? `<div class="seg" role="group" aria-label="View">${step.views.map(([k, l]) => (step.k === 'review' && k === 'after' && !(run.artifacts || []).includes('hitl_result')) || (step.k === 'matching' && !(S.run && S.run.steps && S.run.steps.mdm) && k !== 'who' && false) ? `<span class="is-off" style="display:inline-flex;align-items:center;padding:0 12px;height:28px">${esc(l)}</span>` : `<a href="${hrefCase(S.id, step.k, k)}" ${k === view ? 'aria-current="true"' : ''}>${esc(l)}</a>`).join('')}</div>` : `<h2>${esc(step.views[0][1])}</h2>`;
  $('#view').innerHTML = `<div class="viewhead">${nav}<span class="grow"></span>${out.right || ''}</div>${S.msg ? `<div class="msg">${esc(S.msg)}</div>` : ''}${out.body}`; syncForms();
}
async function viewOf(k, v) {
  const i = S.info, run = S.run || { steps: {}, artifacts: [] }, st = run.steps || {}, art = run.artifacts || [], app = i.kind === 'application';
  if (k === 'inputs' && v === 'documents') { useContext(); return { body: R.renderDocuments(S.docs, S.payload, id => `#/cases/${encodeURIComponent(S.id)}/doc/${encodeURIComponent(id)}`) }; }
  if (k === 'inputs') {
    const form = !app, mode = S.sub.payload || (form ? 'form' : 'all'), dec = !!st.hitl, decidedView = dec && S.sub.pv === 'decided';
    if (decidedView && !S.eff) S.eff = await api('GET', `/api/runs/${S.id}/payload/effective`);
    const shown = decidedView ? S.eff : S.payload; useContext({ payload: shown });
    const cov = R.definitionCoverage(shown);
    return { right: (dec ? seg('pv', [['received', 'As received'], ['decided', 'After the auditor’s decisions']], 'received') : '') + (form ? seg('payload', [['form', 'As a form'], ['all', 'All fields']], 'form') : ''),
      body: (mode === 'form' && form ? R.renderPayload() : R.renderTree(shown)) + `<p class="muted" style="margin-top:14px;font-size:12.5px">Information popups: ${cov.defined} of ${cov.paths} kinds of value have a definition, ${cov.rules_only} more show only the rules that read them${cov.none.length ? ', and ' + cov.none.length + ' have neither (' + esc(cov.none.slice(0, 4).join(', ')) + (cov.none.length > 4 ? ', and others' : '') + ')' : ''}.</p>` };
  }
  if (k === 'audit') {
    if (S.busy === 'audit') return { body: emptyBox('Running the audit engine', 'It reads the payload and the reference tables.') };
    const r = await output('result');
    if (!r) return { body: `<div class="empty">${emptyBox('The engine has not run on this payload', 'It reads the payload and the reference tables. It does not read the answer key.', runBtn('audit', 'Run the engine')).replace('<div class="empty">', '').replace(/<\/div>$/, '')}</div>` };
    useContext({ result: r }); const p = resultParts(r);
    return { right: p.opt + `<button class="btn" data-act="audit" ${S.busy ? 'disabled' : ''}>${ico('refresh')} Run again</button>`, body: alertBox('Produced by the audit engine from the payload and the reference tables. It read no answer key.') + p.body };
  }
  if (k === 'review' && v === 'items') {
    if (!st.audit) return { body: emptyBox('Review items appear after the audit', 'Run the engine first.', `<a class="btn primary" href="${hrefCase(S.id, 'audit')}">Go to Audit</a>`) };
    if (!S.review || !S.review.items.length) return { body: emptyBox('Nothing for you to decide', 'The engine reached a conclusion on every point, so it raised no review items for this case.') };
    useContext(); const n = i.sheet_size || 0, more = S.review.items.some(x => x.sheet && !x.decision);
    return { right: S.presenter && n ? `<button class="btn sm" data-act="hitl-next" ${more ? '' : 'disabled'}>Apply next from the answer sheet</button><button class="btn sm" data-act="hitl-all" ${more ? '' : 'disabled'}>Apply all</button>` : '', body: R.renderReview(S.review) };
  }
  if (k === 'review') {
    if (!art.includes('hitl_result')) return { body: emptyBox('No decisions have been applied', 'Record a decision on a review item to see its effect on the result.', `<a class="btn" href="${hrefCase(S.id, 'review', 'items')}">Go to the review items</a>`) };
    const r = await output('hitl_result'), n = (st.hitl || {}).applied; useContext({ result: r }); const p = resultParts(r);
    return { right: p.opt, body: alertBox(`Produced after ${n} decision${n === 1 ? '' : 's'}.`) + p.body };
  }
  if (k === 'matching') return matchingView(v, app, st);
  if (k === 'key' && v === 'key') {
    if (!run.revealed) return { body: `<div class="empty">${ico('lock', 'lg')}${emptyBox('The answer key is hidden', 'It is computed from the case record. No step of the pipeline reads it. Reveal it when you are ready to compare.', runBtn('reveal', 'Reveal the answer key')).replace('<div class="empty">', '').replace(/<\/div>$/, '')}</div>` };
    if (!S.key) await loadKey();
    if (!S.key) return { body: emptyBox('The answer key is hidden', 'It could not be read.') };
    const hide = '<button class="btn" data-act="hide">Hide the key</button>';
    if (app) return { right: hide, body: alertBox('The answer key for this application: the expected matching and party intelligence files.', 'warning', 'alert') + jsonBlock(S.key) };
    const hasAfter = !!S.key.after_hitl, mode = S.sub.key || 'before', r = mode === 'after' && hasAfter ? S.key.after_hitl : S.key.result; useContext({ result: r }); const p = resultParts(r);
    return { right: (hasAfter ? seg('key', [['before', 'Before decisions'], ['after', 'After decisions']], 'before') : '') + p.opt + hide, body: alertBox('The answer key. It is computed from the case record, not from the payload, and no step of the pipeline reads it.', 'warning', 'alert') + p.body };
  }
  if (k === 'key') return compareView(run, app);
}
async function matchingView(v, app, st) {
  if (!app && !st.audit) return { body: emptyBox('Matching needs the audit', 'Run the engine first.', `<a class="btn primary" href="${hrefCase(S.id, 'audit')}">Go to Audit</a>`) };
  if (S.busy === 'mdm') return { body: emptyBox('Running matching and party intelligence', 'Asking the matching service who is who.') };
  const [q, p, pi] = await Promise.all(['mdm_request', 'mdm_response', 'party_intelligence'].map(output));
  if (!p) return { body: `<div class="empty">${emptyBox('The matching steps have not run', 'The request holds identity only. Neither matching nor party intelligence changes the premium.', runBtn('mdm', 'Run matching and party intelligence')).replace('<div class="empty">', '').replace(/<\/div>$/, '')}</div>` };
  if (S.run && S.run.revealed && !S.key) await loadKey();
  const key = S.run && S.run.revealed ? S.key : null;
  const views = { who: () => R.renderWho(q, p, key), relations: () => R.renderRelations(q, p, key), patterns: () => R.renderPatterns(q, p, pi, key),
    files: () => `<p class="muted" style="font-size:13px">The three files as the steps wrote them.</p><h3>Request</h3>${jsonBlock(q)}<h3>Response</h3>${jsonBlock(p)}<h3>Party intelligence result</h3>${jsonBlock(pi)}` };
  useContext();
  return { right: `<button class="btn" data-act="mdm" ${S.busy ? 'disabled' : ''}>${ico('refresh')} Run again</button>`, body: alertBox('Matching asks who is who. Party intelligence then decides what the relationships mean. Neither changes the premium.' + (key ? ' The answer key is shown beside the result.' : '')) + R.matchingSummary(q, p, pi) + (views[v] || views.who)() };
}
async function compareView(run, app) {
  if (!run.revealed) return { body: emptyBox('The comparison is available after the reveal', 'Reveal the answer key to compare it with the engine output.', `<a class="btn" href="${hrefCase(S.id, 'key', 'key')}">Go to the answer key</a>`) };
  const stages = app ? ['mdm'] : ['audit', ...((run.artifacts || []).includes('hitl_result') ? ['hitl'] : []), ...((run.steps || {}).mdm ? ['mdm'] : [])];
  const cur = S.sub.compare && stages.includes(S.sub.compare) ? S.sub.compare : stages[0]; let body = '';
  try {
    const c = await api('GET', `/api/runs/${S.id}/compare/${cur}`);
    const rows = c.rows || [...c.open_differences.map(t => ({ path: t, accepted: null })), ...c.accepted_differences.map(t => ({ path: t, accepted: 'accepted', kind: null }))];
    const off = c.follows_sheet === false ? alertBox('The decisions in this run are not the ones on the answer sheet. The key after the decisions assumes the sheet, so differences here are expected.', 'warning', 'alert') : '';
    body = off + `<div class="summary"><div><b>${c.open}</b>open differences</div><div><b>${c.accepted}</b>accepted differences</div>${c.rules_ran ? `<div><b>${c.rules_ran.key} and ${c.rules_ran.engine}</b>rules ran, in the key and in the engine</div>` : ''}</div>` + (rows.length ? `<div class="tbl-wrap"><table class="cmp"><thead><tr><th>Where</th><th>Answer key</th><th>Engine</th><th>Status</th></tr></thead><tbody>${rows.map(r => `<tr class="${r.accepted ? 'acc' : 'open'}"><td class="mono">${esc(r.path)}</td><td class="mono">${esc(JSON.stringify(r.key ?? ''))}</td><td class="mono">${esc(JSON.stringify(r.engine ?? ''))}</td><td><span class="chip ${r.accepted ? 'acc' : 'open'}">${r.accepted ? 'Accepted' + (r.kind ? ': ' + esc(r.kind.replace('_', ' ')) : '') : 'Open'}</span>${r.accepted && r.accepted !== 'accepted' ? `<div style="margin-top:4px;font-size:12.5px">${esc(r.accepted)}</div>` : ''}</td></tr>`).join('')}</tbody></table></div>` : `<div class="empty">No differences. The engine's output equals the answer key's.</div>`);
  } catch (e) { body = `<div class="empty">${esc(e.message)}</div>`; }
  return { right: stages.length > 1 ? seg('compare', stages.map(s => [s, { audit: 'Audit', hitl: 'After decisions', mdm: 'Matching' }[s]]), stages[0]) : '', body: alertBox('The engine output compared with the answer key. A difference with a written note is accepted. Anything else is open.', 'warning', 'alert') + body };
}
function syncForms() { document.querySelectorAll('.rv-form').forEach(f => { const d = (f.querySelector('input[type=radio][name$="-d"]:checked') || {}).value; f.querySelectorAll('.rv-extra').forEach(x => { x.hidden = x.dataset.for !== d; }); }); }

// the guides that belong to the rules and to the reference data: [view, title, page]
const GUIDES = { rules: [['records', 'Rule records', 'rules-guide'], ['expressions', 'The expression language', 'rules-expressions']], data: [['pack', 'The reference pack', 'data-pack']] };
const guideOf = (area, q) => (GUIDES[area] || []).find(g => g[0] === new URLSearchParams(q || '').get('view'));
const guideTabs = (area, cur) => `<div class="viewhead"><div class="seg" role="group" aria-label="View"><a href="#/${area}" ${!cur ? 'aria-current="true"' : ''}>${area === 'rules' ? 'All rules' : 'Tables'}</a>${GUIDES[area].map(([k, t]) => `<a href="#/${area}?view=${k}" ${cur === k ? 'aria-current="true"' : ''}>${esc(t)}</a>`).join('')}</div></div>`;
const guideBody = async slug => `<div class="card"><div class="card__body"><article class="mdbody md">${(await D.page(slug)).html}</article></div></div>`;

// ---------------------------------------------------------------- the rules: every rule record in one grid, read from reference/rules
const ensureRules = async () => { if (!S.rules.rows) S.rules.rows = await api('GET', '/api/rules'); };
const appliesTo = x => x.states === 'all' ? 'All states' : [].concat(x.states).join(', ');
function ruleRows() {
  const L = S.rules, q = L.q.toLowerCase(), [k, d] = L.sort;
  return L.rows.filter(x => (!L.kind || x.kind === L.kind) && (!L.line || x.line === L.line) && (!L.layer || x.layer === L.layer) && (!L.status || x.status === L.status) && (!L.state || x.states === 'all' || [].concat(x.states).includes(L.state))
    && (!q || (x.id + ' ' + x.title + ' ' + (x.owner || '') + ' ' + x.tables.join(' ')).toLowerCase().includes(q)))
    .sort((a, b) => (typeof a[k] === 'number' ? a[k] - b[k] : String(a[k] ?? '').localeCompare(String(b[k] ?? ''))) * d || a.id.localeCompare(b.id));
}
// a select is offered only for a column that has more than one value
function selectFor(key, label, rows, get, show, cur, attr) {
  const vals = [...new Set(rows.flatMap(get).filter(Boolean))].sort(); if (vals.length < 2) return '';
  return `<select class="pill" ${attr}="${key}" aria-label="${label}"><option value="">${label}</option>${vals.map(v => `<option value="${esc(v)}" ${cur === v ? 'selected' : ''}>${esc(show(v))}</option>`).join('')}</select>`;
}
function drawRulesControls() {
  const L = S.rules, a = L.rows, sel = (key, label, get, show = R.human) => selectFor(key, label, a, get, show, L[key], 'data-rsel');
  $('#rtool').innerHTML = `<input class="input" id="rlq" placeholder="Search id, title, owner or table" value="${esc(L.q)}" aria-label="Search rules">${sel('kind', 'Kind', x => [x.kind])}${sel('line', 'Line', x => [x.line], v => v)}${sel('layer', 'Layer', x => [x.layer])}${sel('status', 'Status', x => [x.status])}${sel('state', 'Applies to', x => [].concat(x.states === 'all' ? [] : x.states), v => v)}
    ${L.q || L.kind || L.line || L.layer || L.status || L.state ? '<button class="btn sm" data-act="rclear">Clear filters</button>' : ''}`;
}
function drawRulesTable() {
  const L = S.rules, rows = ruleRows(), [k, d] = L.sort;
  const th = (key, t) => `<th data-act="rsort" data-v="${key}" aria-sort="${k === key ? (d > 0 ? 'ascending' : 'descending') : 'none'}">${t}${k === key ? (d > 0 ? ' &#9650;' : ' &#9660;') : ''}</th>`;
  $('#rtable').innerHTML = `<table class="cg"><thead><tr>${th('id', 'Rule')}${th('title', 'What it does')}${th('kind', 'Kind')}${th('line', 'Line')}${th('layer', 'Layer')}${th('status', 'Status')}<th>Applies to</th>${th('owner', 'Owner')}${th('sequence', 'Order')}<th>Reads tables</th></tr></thead><tbody>
    ${rows.map(x => `<tr data-act="orule" data-v="${esc(x.id)}" tabindex="0"><td><a href="#/rules/${encodeURIComponent(x.id)}"><b class="mono">${esc(x.id)}</b></a></td><td>${esc(x.title)}</td><td>${esc(R.human(x.kind))}</td><td>${x.line ? `<span class="badge ${x.line === 'WC' ? 'tone-info' : 'tone-accent'}">${esc(x.line)}</span>` : ''}</td><td>${esc(R.human(x.layer))}${x.carrier_option ? ' <span class="badge tone-warning">carrier option</span>' : ''}</td><td><span class="badge tone-${/approv|active|publish|final/.test(x.status) ? 'success' : 'neutral'}">${esc(x.status)}</span></td><td>${esc(appliesTo(x))}${x.bureau ? ` <span class="faint">${esc(x.bureau)}</span>` : ''}</td><td>${esc(x.owner || '')}</td><td>${x.sequence ?? ''}</td><td class="mono wrapc">${x.tables.map(t => `<a href="#/data/${esc(t)}">${esc(t)}</a>`).join(', ') || '<span class="faint">&ndash;</span>'}</td></tr>`).join('')
      || `<tr class="plain"><td colspan="10"><div class="empty bare"><h3>No rule matches</h3><p>Change or clear the filters.</p><button class="btn" data-act="rclear">Clear filters</button></div></td></tr>`}</tbody></table>`;
  $('#rfoot').innerHTML = `<span>${rows.length ? `1 to ${rows.length} of ${rows.length}` : '0 rules'}</span><span class="faint">Select a rule to read its record</span>`;
}
async function showRules(r, tok) {
  const g = guideOf('rules', r.q); await ensureRules(); if (tok !== S.tok) return;
  let body = '<div class="card"><div class="gtool" id="rtool"></div><div class="tablewrap" id="rtable"></div><div class="gridfoot" id="rfoot"></div></div>';
  if (g) { try { body = await guideBody(g[2]); } catch (e) { body = `<div class="empty">${esc(e.message)}</div>`; } if (tok !== S.tok) return; }
  $('#main').innerHTML = `<div class="page"><h1>Rules</h1><p class="lede">${S.rules.rows.length} rules, read from the rule records in reference/rules. Each one says what it reads, what it writes, where it applies, where it comes from and how it has changed.</p>${guideTabs('rules', g && g[0])}${body}</div>`;
  if (!g) { drawRulesControls(); drawRulesTable(); }
  drawChrome(); $('#main').scrollTop = 0;
}
async function showRule(r, tok) {
  $('#main').innerHTML = '<p class="lp__note">Loading.</p>'; await ensureRules();
  try { const p = await D.rulePage(r.id, S.defs); if (tok !== S.tok) return; $('#main').innerHTML = reading(p.title, p.html, [], 'mdbody md', '<p><a class="linkbtn" href="#/rules">All rules</a></p>'); $('#main').scrollTop = 0; document.title = p.title + ' | Premium audit demonstration'; }
  catch (e) { $('#main').innerHTML = `<div class="page"><div class="empty">There is no rule ${esc(r.id)}.<br><br><a class="btn primary" href="#/rules">Open the rules</a></div></div>`; }
}

// ---------------------------------------------------------------- the reference data: every table and its rows, read from reference/data
const ensureDataList = async () => { if (!S.data.list) S.data.list = await api('GET', '/api/data'); };
function drawDataIndex() {
  const L = S.data, q = L.q.toLowerCase(), [k, d] = L.sort;
  const rows = L.list.filter(t => !q || (t.name + ' ' + t.description + ' ' + t.grain + ' ' + t.key.join(' ')).toLowerCase().includes(q)).sort((a, b) => (typeof a[k] === 'number' ? a[k] - b[k] : String(a[k]).localeCompare(String(b[k]))) * d);
  const th = (key, t) => `<th data-act="dxsort" data-v="${key}" aria-sort="${k === key ? (d > 0 ? 'ascending' : 'descending') : 'none'}">${t}${k === key ? (d > 0 ? ' &#9650;' : ' &#9660;') : ''}</th>`;
  const readBy = {}; for (const x of S.rules.rows || []) for (const t of x.tables) (readBy[t] ||= []).push(x.id);
  const rules = t => { const r = readBy[t] || []; return r.length ? r.slice(0, 3).map(id => `<a href="#/rules/${encodeURIComponent(id)}">${esc(id)}</a>`).join(', ') + (r.length > 3 ? ` <span class="faint">and ${r.length - 3} more</span>` : '') : '<span class="faint">none yet</span>'; };
  $('#xtable').innerHTML = `<table class="cg"><thead><tr>${th('name', 'Table')}${th('description', 'What it holds')}<th>One row per</th><th>Key</th>${th('rows', 'Rows')}<th>Dated</th><th>Read by rules</th></tr></thead><tbody>
    ${rows.map(t => `<tr data-act="otable" data-v="${esc(t.name)}" tabindex="0"><td><a href="#/data/${esc(t.name)}"><b class="mono">${esc(t.name)}</b></a></td><td>${esc(t.description)}</td><td class="faint">${esc(t.grain.replace(/^one row per /, ''))}</td><td class="mono wrapc">${esc(t.key.join(', '))}</td><td>${t.rows}</td><td>${t.effective_dated ? '<span class="badge tone-info">Dated</span>' : '<span class="faint">&ndash;</span>'}</td><td class="mono wrapc">${rules(t.name)}</td></tr>`).join('') || `<tr class="plain"><td colspan="7"><div class="empty bare"><h3>No table matches</h3><p>Change the search.</p></div></td></tr>`}</tbody></table>`;
  $('#xfoot').innerHTML = `<span>${rows.length} of ${L.list.length} tables, ${rows.reduce((n, t) => n + t.rows, 0).toLocaleString('en-US')} rows</span><span class="faint">Select a table to see its rows</span>`;
}
async function showDataIndex(r, tok) {
  const g = guideOf('data', r.q); await Promise.all([ensureDataList(), ensureRules()]); if (tok !== S.tok) return;
  let body = `<div class="card"><div class="gtool"><input class="input" id="dxq" placeholder="Search tables by name, content or key" value="${esc(S.data.q)}" aria-label="Search the tables"></div><div class="tablewrap" id="xtable"></div><div class="gridfoot" id="xfoot"></div></div>`;
  if (g) { try { body = await guideBody(g[2]); } catch (e) { body = `<div class="empty">${esc(e.message)}</div>`; } if (tok !== S.tok) return; }
  $('#main').innerHTML = `<div class="page"><h1>Reference data</h1><p class="lede">${S.data.list.length} tables of rates, limits, class definitions and rule values, read from reference/data. The audit engine reads these tables and nothing else besides the payload.</p>${guideTabs('data', g && g[0])}${body}</div>`;
  if (!g) drawDataIndex();
  drawChrome(); $('#main').scrollTop = 0;
}
// the rows of one table
const asOf = (r, d) => (!r.effective_from || r.effective_from <= d) && (!r.effective_to || d <= r.effective_to);
function facetsOf(t) {
  if (S.data.facets[t.name]) return S.data.facets[t.name];
  const cand = t.columns.filter(c => !['decimal', 'integer'].includes(c.type)).map(c => ({ name: c.name, n: new Set(t.rows.map(r => r[c.name]).filter(v => v !== '')).size })).filter(c => c.n >= 2 && c.n <= 60 && !/^effective_to$|^value$/.test(c.name));
  cand.sort((a, b) => (t.key.includes(b.name) - t.key.includes(a.name)) || a.n - b.n);
  return S.data.facets[t.name] = cand.slice(0, 4).map(c => c.name);
}
function dataRows() {
  const t = S.data.cache[S.data.name], L = S.data, q = L.q2.toLowerCase();
  const rows = t.rows.filter(r => Object.entries(L.f).every(([k, v]) => r[k] === v) && (!L.asof || asOf(r, L.asof)) && (!q || Object.values(r).some(v => String(v).toLowerCase().includes(q))));
  if (L.sort2) { const [k, d] = L.sort2, num = v => v !== '' && !isNaN(Number(v)); rows.sort((a, b) => (num(a[k]) && num(b[k]) ? a[k] - b[k] : String(a[k]).localeCompare(String(b[k]))) * d); }
  return rows;
}
function drawTableTools() {
  const t = S.data.cache[S.data.name], L = S.data, facets = facetsOf(t), distinct = c => [...new Set(t.rows.map(r => r[c]).filter(v => v !== ''))].sort();
  const dated = t.columns.some(c => c.name === 'effective_from');
  const chips = Object.entries(L.f).filter(([k]) => !facets.includes(k)).map(([k, v]) => `<span class="fchip">${esc(k)} = ${esc(v)}<button data-act="dfdel" data-v="${esc(k)}" aria-label="Remove the filter on ${esc(k)}">&times;</button></span>`).join('');
  $('#dtool').innerHTML = `<input class="input" id="trq" placeholder="Search the rows" value="${esc(L.q2)}" aria-label="Search the rows">
    ${facets.map(c => `<select class="pill" data-dsel="${esc(c)}" aria-label="${esc(c)}"><option value="">${esc(c)}</option>${distinct(c).map(v => `<option ${L.f[c] === v ? 'selected' : ''}>${esc(v)}</option>`).join('')}</select>`).join('')}
    ${dated ? `<label class="asof">As of <input class="input" type="date" id="dasof" value="${esc(L.asof)}" aria-label="Show the rows in force on this date"></label>` : ''}${chips}
    ${L.q2 || L.asof || Object.keys(L.f).length ? '<button class="btn sm" data-act="dclear">Clear filters</button>' : ''}`;
}
function drawTableRows() {
  const t = S.data.cache[S.data.name], L = S.data, rows = dataRows(), shown = rows.slice(0, L.shown), [sk, sd] = L.sort2 || [];
  const num = c => ['decimal', 'integer'].includes(c.type), isKey = c => t.key.includes(c.name);
  const cell = (c, v) => v === '' ? '<span class="faint">&ndash;</span>' : /^(true|false)$/.test(v) ? `<span class="badge tone-${v === 'true' ? 'success' : 'neutral'}">${v}</span>` : c.name === 'verified' ? `<span class="badge tone-${v === 'verified' ? 'success' : 'warning'}" title="${esc(c.description || '')}">${esc(v.replace(/_/g, ' '))}</span>` : esc(v);
  $('#dtable').innerHTML = `<table class="cg"><thead><tr>${t.columns.map(c => `<th data-act="dsort" data-v="${esc(c.name)}" title="${esc(c.description || '')}${c.unit ? ' (' + esc(c.unit) + ')' : ''}" aria-sort="${sk === c.name ? (sd > 0 ? 'ascending' : 'descending') : 'none'}" class="${num(c) ? 'num' : ''}">${esc(c.name)}${sk === c.name ? (sd > 0 ? ' &#9650;' : ' &#9660;') : ''}</th>`).join('')}</tr></thead><tbody>
    ${shown.map(r => `<tr class="plain">${t.columns.map(c => `<td class="${num(c) ? 'num mono' : isKey(c) ? 'mono' : ''} ${c.name === 'source' || c.name === 'notes' ? 'wrapc' : ''}">${cell(c, r[c.name] ?? '')}</td>`).join('')}</tr>`).join('') || `<tr class="plain"><td colspan="${t.columns.length}"><div class="empty bare"><h3>No row matches</h3><p>Change or clear the filters.</p><button class="btn" data-act="dclear">Clear filters</button></div></td></tr>`}</tbody></table>`;
  $('#dfoot').innerHTML = `<span>${rows.length ? `1 to ${shown.length} of ${rows.length} rows${rows.length < t.rows.length ? ` (the table has ${t.rows.length})` : ''}` : '0 rows'}</span>${rows.length > shown.length ? `<button class="btn sm" data-act="dmore">Show ${Math.min(200, rows.length - shown.length)} more</button>` : '<span class="faint">Hover a column heading for its meaning</span>'}`;
}
async function drawTableView(tok) {
  const t = S.data.cache[S.data.name], L = S.data, box = $('#dview');
  $('#dtabs').innerHTML = [['rows', 'Rows'], ['cols', 'Columns'], ['about', 'About this table']].map(([k, l]) => `<button data-act="dtab" data-v="${k}" aria-pressed="${L.view === k}">${l}</button>`).join('');
  if (L.view === 'rows') { box.innerHTML = '<div class="card"><div class="gtool" id="dtool"></div><div class="tablewrap" id="dtable"></div><div class="gridfoot" id="dfoot"></div></div>'; drawTableTools(); drawTableRows(); }
  else if (L.view === 'cols') box.innerHTML = `<div class="card"><div class="tablewrap"><table class="cg"><thead><tr><th>Column</th><th>Type</th><th>Required</th><th>Meaning</th><th>Unit</th><th>Code list</th></tr></thead><tbody>${t.columns.map(c => `<tr class="plain"><td class="mono"><b>${esc(c.name)}</b>${t.key.includes(c.name) ? ' <span class="badge tone-info">key</span>' : ''}</td><td>${esc(c.type || '')}</td><td>${c.required ? 'yes' : 'no'}</td><td class="wrapc">${esc(c.description || '')}</td><td>${esc(c.unit || '')}</td><td class="mono">${esc(c.code_list || '')}</td></tr>`).join('')}</tbody></table></div></div>`;
  else { box.innerHTML = '<p class="lp__note">Loading.</p>'; try { const p = await D.page('table-' + t.name); if (tok === S.tok) box.innerHTML = `<div class="card"><div class="card__body"><article class="mdbody md">${p.html}</article></div></div>`; } catch (e) { box.innerHTML = `<div class="empty">${esc(e.message)}</div>`; } }
}
async function showTable(r, tok) {
  await ensureDataList(); const name = r.table; let t = S.data.cache[name];
  if (!t) { try { t = S.data.cache[name] = await api('GET', '/api/data/' + encodeURIComponent(name)); } catch (e) { $('#main').innerHTML = `<div class="page"><div class="empty">There is no reference table ${esc(name)}.<br><br><a class="btn primary" href="#/data">Open the tables</a></div></div>`; return; } }
  if (tok !== S.tok) return; const L = S.data;
  if (L.name !== name || L.qs !== r.q) {                       // a new table, or a link with a different filter: take the filters from the link
    const q = new URLSearchParams(r.q); Object.assign(L, { name, qs: r.q, view: q.get('view') || 'rows', q2: '', f: {}, asof: q.get('asof') || '', shown: 200, sort2: null });
    for (const [k, v] of q) if (t.columns.some(c => c.name === k)) L.f[k] = v;
  }
  drawPanel();
  $('#main').innerHTML = `<div class="page"><h1><span class="mono">${esc(t.name)}</span> <span class="badge tone-neutral">${t.rows.length} rows</span> ${t.effective_dated ? '<span class="badge tone-info">Dated by effective_from</span>' : ''}</h1>
    <p class="lede">${esc(t.description)}.${t.grain ? ' ' + esc(t.grain.charAt(0).toUpperCase() + t.grain.slice(1)) + '.' : ''}${t.key.length ? ` Key: <span class="mono">${esc(t.key.join(', '))}</span>.` : ''}</p>
    <div class="viewhead"><div class="seg" role="group" aria-label="View" id="dtabs"></div></div><div id="dview"></div></div>`;
  await drawTableView(tok); drawChrome(); $('#main').scrollTop = 0;
}

// ---------------------------------------------------------------- the document library: every document of every case
async function ensureLib() { if (!S.lib.rows) S.lib.rows = (await api('GET', '/api/documents')).map(x => ({ ...x, n: +x.case.slice(1) })); }
function libRows() {
  const L = S.lib, q = L.q.toLowerCase(), [k, d] = L.sort;
  return L.rows.filter(x => (!L.case || x.case === L.case) && (!L.type || x.type === L.type) && (!L.form || x.rendering === L.form) && (!L.leg || (x.legibility || '') === L.leg)
    && (!q || (x.label + ' ' + x.insured + ' ' + x.document_id + ' ' + x.file + ' ' + R.docTypeLabel(x.type)).toLowerCase().includes(q)))
    .sort((a, b) => (typeof a[k] === 'number' ? a[k] - b[k] : String(a[k] ?? '').localeCompare(String(b[k] ?? ''))) * d || a.n - b.n || a.document_id.localeCompare(b.document_id));
}
function drawLibControls() {
  const L = S.lib, uniq = f => [...new Set(L.rows.map(f).filter(Boolean))].sort(), cases = [...new Map(L.rows.map(x => [x.case, x])).values()].sort((a, b) => a.n - b.n);
  const sel = (key, label, opts) => `<select class="pill" data-lsel="${key}" aria-label="${label}"><option value="">${label}</option>${opts.map(([v, t]) => `<option value="${esc(v)}" ${L[key] === v ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select>`;
  $('#ltool').innerHTML = `<input class="input" id="lq" placeholder="Search file, insured, case or type" value="${esc(L.q)}" aria-label="Search documents">
    ${sel('case', 'Case', cases.map(x => [x.case, `${x.label} ${x.insured}`]))}${sel('type', 'Type', uniq(x => x.type).map(t => [t, R.docTypeLabel(t)]).sort((a, b) => a[1].localeCompare(b[1])))}
    ${sel('form', 'Form', uniq(x => x.rendering).map(t => [t, t.replace('_', ' ')]))}${sel('leg', 'Legibility', uniq(x => x.legibility).map(t => [t, t]))}
    ${L.q || L.case || L.type || L.form || L.leg ? '<button class="btn sm" data-act="lclear">Clear filters</button>' : ''}`;
}
function drawLibTable() {
  const L = S.lib, rows = libRows(), shown = rows.slice(0, L.shown), [k, d] = L.sort;
  const th = (key, t) => `<th data-act="lsort" data-v="${key}" aria-sort="${k === key ? (d > 0 ? 'ascending' : 'descending') : 'none'}">${t}${k === key ? (d > 0 ? ' &#9650;' : ' &#9660;') : ''}</th>`;
  $('#ltable').innerHTML = `<table class="cg"><thead><tr>${th('n', 'Case')}${th('insured', 'Insured')}${th('document_id', 'Id')}${th('file', 'File')}${th('type', 'Type')}${th('rendering', 'Form')}${th('pages', 'Pages')}${th('values', 'Values')}${th('legibility', 'Legibility')}<th></th></tr></thead><tbody>
    ${shown.map(x => `<tr class="plain"><td><a href="${hrefCase(x.case, 'inputs', 'documents')}"><b class="mono">${esc(x.label)}</b></a></td><td>${esc(x.insured)}</td><td class="mono">${esc(x.document_id)}</td><td>${esc(x.file)}${x.container !== x.file ? `<br><span class="faint">in ${esc(x.container)}</span>` : ''}</td><td>${esc(R.docTypeLabel(x.type))}</td><td>${esc(x.rendering.replace('_', ' '))}</td><td>${x.pages}</td><td>${x.values}</td><td>${esc(x.legibility || '')}</td><td><a class="btn sm" target="_blank" rel="noopener" href="${hrefCase(x.case, 'doc', x.document_id)}" title="Opens in a new tab">Open${R.EXT}</a></td></tr>`).join('')
      || `<tr class="plain"><td colspan="10"><div class="empty bare"><h3>No document matches</h3><p>Change or clear the filters.</p><button class="btn" data-act="lclear">Clear filters</button></div></td></tr>`}</tbody></table>`;
  $('#lfoot').innerHTML = `<span>${rows.length ? `1 to ${shown.length} of ${rows.length}` : '0 documents'}</span>${rows.length > shown.length ? `<button class="btn sm" data-act="lmore">Show ${Math.min(100, rows.length - shown.length)} more</button>` : '<span class="faint">The values column counts the payload values that cite the document</span>'}`;
}
async function showLibrary(tok) {
  await ensureLib(); if (tok !== S.tok) return;
  const n = S.lib.rows.length;
  $('#main').innerHTML = `<div class="page"><h1>Document library</h1><p class="lede">${n} documents from ${new Set(S.lib.rows.map(x => x.case)).size} cases. A document opens in a new tab at the page it came from.</p>
    <div class="card"><div class="gtool" id="ltool"></div><div class="tablewrap" id="ltable"></div><div class="gridfoot" id="lfoot"></div></div></div>`;
  drawLibControls(); drawLibTable(); drawChrome(); $('#main').scrollTop = 0;
}

// ---------------------------------------------------------------- the document viewer, documentation and method inside the shell
async function showViewer(r, tok) {
  const q = new URLSearchParams(r.q); q.set('case', r.id); q.set('doc', r.doc);
  $('#main').innerHTML = `<div class="page"><div class="viewhead"><h2 id="vtitle">${esc(r.doc)}</h2><span class="grow"></span><a class="btn" href="${hrefCase(r.id, 'inputs', 'payload')}">Open the case</a></div><div class="vwrap"><div class="vmain" id="doc"><p class="lp__note">Loading.</p></div><aside class="vside" id="side"></aside></div></div>`;
  await mountViewer($('#doc'), $('#side'), q.toString(), info => { if (tok === S.tok && $('#vtitle')) $('#vtitle').textContent = `${info.document_id} ${info.file}`; });
}
const tocOf = html => [...html.matchAll(/<h2[^>]*id="([^"]+)"[^>]*>([\s\S]*?)<\/h2>/g)].map(m => ({ n: 2, id: m[1], text: m[2].replace(/<[^>]+>/g, '') }));
const reading = (title, html, toc, cls, before = '') => `<div class="reading"><article class="${cls}">${before}<h1>${esc(title)}</h1>${html}</article>${toc.length ? `<nav class="toc" aria-label="On this page"><h5>On this page</h5>${toc.map(t => `<a class="h${t.n}" data-scroll="${esc(t.id)}">${esc(t.text)}</a>`).join('')}</nav>` : ''}</div>`;
// The help page: four sections in one page. The left panel lists them, and the sub-headings of the one in view.
const helpDrawn = () => $('#main').innerHTML.includes('id="helpdoc"');
const scrollToSection = id => { const el = document.getElementById(id); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'start' }); };
async function showHelp(r, tok) {
  if (S.help && helpDrawn()) { S.helpCur = { sec: r.sec, h: null }; scrollToSection(r.sec); drawPlist(); drawChrome(); return; }
  $('#main').innerHTML = '<p class="lp__note">Loading.</p>';
  try {
    S.help = await D.help(); if (tok !== S.tok) return;
    S.helpCur = { sec: r.sec, h: null };
    $('#main').innerHTML = reading('Help', `<div id="helpdoc">${S.help.sections.map(s => s.html).join('')}</div>`, [], 'mdbody md help');
    S.help.sections.forEach(s => { if (s.mount) s.mount($('#main')); });
    document.title = 'Help | Premium audit demonstration'; drawPlist(); drawChrome();
    if (r.sec === D.DEFAULT) $('#main').scrollTop = 0; else scrollToSection(r.sec);
  } catch (e) { $('#main').innerHTML = `<div class="page"><div class="empty">The help page could not be loaded: ${esc(e.message)}.</div></div>`; }
}
// the section and heading in view become the current ones in the panel, the crumbs and the address
function helpFocus(id) {
  if (!S.help) return; const sec = S.help.sections.find(s => s.id === id || s.toc.some(t => t.id === id)); if (!sec) return;
  const h = sec.id === id ? null : id, was = S.helpCur || {};
  if (was.sec === sec.id && was.h === h) return;
  S.helpCur = { sec: sec.id, h }; S.r.sec = sec.id; history.replaceState(null, '', '#/help/' + sec.id); drawPlist(); if (was.sec !== sec.id) drawChrome();
}
function helpSpy() {
  if (!S.help || !helpDrawn()) return; const top = $('#main').getBoundingClientRect().top + 80; let cur = null;
  for (const s of S.help.sections) for (const id of [s.id, ...s.toc.map(t => t.id)]) { const el = document.getElementById(id); if (el && el.getBoundingClientRect().top <= top) cur = id; }
  if (cur) helpFocus(cur);
}
async function showMethod(r, tok) {
  if (r.sec === 'networks' && !S.presenter) return go('#/method/overview');
  $('#main').innerHTML = '<p class="lp__note">Loading.</p>';
  try { await loadMethod(); if (tok !== S.tok) return; const m = renderMethodSection(r.sec); $('#main').innerHTML = reading(m.title, m.html, tocOf(m.html), 'mpage'); $('#main').scrollTop = 0; document.title = m.title + ' | Premium audit demonstration'; }
  catch (e) { $('#main').innerHTML = `<div class="page"><div class="empty">The method page could not be loaded: ${esc(e.message)}.</div></div>`; }
}

// ---------------------------------------------------------------- actions
function formDecision(formId) {
  const f = document.getElementById(formId), v = n => (f.elements[formId + '-' + n] || {}).value, d = f.querySelector('input[name="' + formId + '-d"]:checked').value;
  const out = { item_id: f.dataset.item, decision: d, decided_by: (v('by') || '').trim(), decided_on: v('on'), reason: (v('reason') || '').trim() };
  if (d === 'assign_period') out.period = { from: v('from'), to: v('to') };
  if (d === 'resolve_conflict') out.use = (f.querySelector('input[name="' + formId + '-use"]:checked') || {}).value;
  return out;
}
async function afterChange(target) { await refreshRun(); await loadList(); if (target) { S.keepScroll = null; return go(target); } return showCase(++S.tok), drawChrome(), drawPlist(); }
async function reviewAct(name, el) {
  S.msg = '';
  try {
    const id = S.id, y = $('#main').scrollTop;
    if (name === 'rv-apply') { const d = formDecision(el.dataset.form); if (!d.reason) throw new Error('Give a reason. The result records it with the decision.'); if (!d.decided_by) throw new Error('Say who decided.'); await api('POST', `/api/runs/${id}/hitl/decide`, d); toast('Decision recorded.', 'success'); }
    else if (name === 'rv-sheet-item') { const it = S.review.items.find(i => i.item_id === el.dataset.item); await api('POST', `/api/runs/${id}/hitl/decide`, it.sheet); toast('Decision recorded from the answer sheet.', 'success'); }
    else if (name === 'rv-undo') { await api('POST', `/api/runs/${id}/hitl/undo`, { item_id: el.dataset.item }); toast('Decision removed.'); }
    S.keepScroll = y; await afterChange();
  } catch (e) { S.msg = e.message; toast(e.message, 'danger'); await showCase(++S.tok); }
}
async function act(name) {
  S.msg = '';
  try {
    const id = S.id; let target = '';
    if (name === 'audit') { S.busy = 'audit'; go(hrefCase(id, 'audit')); await showCase(++S.tok); await api('POST', `/api/runs/${id}/audit`); toast('The audit engine finished.', 'success'); target = hrefCase(id, 'audit'); }
    else if (name === 'hitl-next' || name === 'hitl-all') { await api('POST', `/api/runs/${id}/hitl/sheet`, name === 'hitl-all' ? { all: true } : {}); toast('Decisions from the answer sheet applied.', 'success'); target = hrefCase(id, 'review', 'items'); }
    else if (name === 'mdm') { S.busy = 'mdm'; go(hrefCase(id, 'matching')); await showCase(++S.tok); if (!S.run) await api('POST', `/api/runs/${id}/start`); await api('POST', `/api/runs/${id}/mdm`); toast('Matching and party intelligence finished.', 'success'); target = hrefCase(id, 'matching'); }
    else if (name === 'reveal') { await api('POST', `/api/runs/${id}/reveal`); toast('Answer key revealed for ' + S.info.label + '.', 'warning'); target = hrefCase(id, 'key', 'key'); }
    else if (name === 'hide') { await api('POST', `/api/runs/${id}/hide`); toast('Answer key hidden again.'); target = hrefCase(id, 'key', 'key'); }
    S.busy = null; await afterChange(target);
  } catch (e) { S.busy = null; S.msg = e.message; toast(e.message, 'danger'); await refreshRun().catch(() => 0); await showCase(++S.tok); drawChrome(); }
}
async function resetRun() {
  const id = S.id; await api('DELETE', `/api/runs/${id}`); toast('Run reset.');
  if (isUpload(id)) { S.id = null; S.info = null; await loadList(); return go('#/cases'); }
  await afterChange(hrefCase(id));
}
function nextAct() { const n = nextStep(); if (!n) return; if (n.go) return go(hrefCase(S.id, n.go)); return n.act === 'reveal' ? askReveal() : act(n.act); }
const askReveal = () => modal({ title: 'Reveal the answer key', text: 'The key shows the expected result for ' + S.info.label + '. The engine and the matching steps never read it. Reveal it when you are ready to compare.', label: 'Reveal' }, () => act('reveal'));

function paletteItems() {
  const items = [], r = S.r;
  if (r.area === 'cases' && r.id && S.info) stepsFor().forEach(s => s.views.forEach(v => items.push([`Steps in ${S.info.label}`, `${s.t}: ${v[1]}`, hrefCase(S.id, s.k, v[0]), s.st === 'locked' && s.k !== 'key' ? 'locked' : '', s.st === 'locked' && s.k !== 'key'])));
  items.push(['Areas', 'Document library', '#/library', ''], ['Areas', 'Case list', '#/cases', '']);
  items.push(['Areas', 'Rules', '#/rules', ''], ['Areas', 'Reference data', '#/data', '']);
  all().forEach(c => items.push(['Cases', `${c.label}  ${c.insured}`, hrefCase(c.id), c.state]));
  METHOD_NAV.filter(m => m[0] !== 'networks' || S.presenter).forEach(([k, t]) => items.push(['Method', t, '#/method/' + k, '']));
  D.SECTIONS.forEach(s => items.push(['Help', s.title, '#/help/' + s.id, '']));
  for (const [area, gs] of Object.entries(GUIDES)) gs.forEach(([k, t]) => items.push([area === 'rules' ? 'Rules' : 'Reference data', t + ', guide', `#/${area}?view=${k}`, 'Guide']));
  (S.rules.rows || []).forEach(x => items.push(['Rules', `${x.id}  ${x.title}`, '#/rules/' + encodeURIComponent(x.id), R.human(x.kind)]));
  (S.data.list || []).forEach(t => items.push(['Reference data', t.name, '#/data/' + t.name, `${t.rows} rows`]));
  return items;
}
function onAct(el, e) {
  const a = el.dataset.act, v = el.dataset.v;
  if (['orule', 'otable'].includes(a) && e.target && e.target.closest && e.target.closest('a[href]')) return;   // a link inside the row goes where it says
  if (a === 'scrim') { if (e.target === el) closeOverlay(); return; }
  if (a === 'cancel') return closeOverlay();
  if (a === 'confirm') { closeOverlay(); const f = takeConfirm(); return f && f(); }
  if (a === 'theme') { S.mode = S.mode === 'dark' ? 'light' : 'dark'; applyMode(S.mode); return drawChrome(); }
  if (a === 'presenter') {
    S.presenter = !S.presenter; setPref('presenter', S.presenter ? '1' : '0');
    toast(S.presenter ? 'Presenter tools on.' : 'Presenter tools off. The answer key, the comparison and Reset all runs are hidden.');
    if (!S.presenter && S.r.step === 'key') return go(hrefCase(S.id)); if (!S.presenter && S.r.area === 'method' && S.r.sec === 'networks') return go('#/method/overview'); return route();
  }
  if (a === 'palette') return Promise.all([D.load(), ensureRules(), ensureDataList()]).catch(() => 0).then(() => openPalette(paletteItems(), go));
  if (a === 'shortcuts') return modal({ title: 'Keyboard shortcuts', html: '<dl><dt><kbd>Ctrl K</kbd></dt><dd>Jump to a case, step or page</dd><dt><kbd>?</kbd></dt><dd>Show this list</dd><dt><kbd>Esc</kbd></dt><dd>Close a panel, menu or window</dd></dl>', cancel: false });
  if (a === 'menu') return openMenu(el, [{ act: 'large', icon: 'check', label: S.large ? 'Normal text size' : 'Large text for projectors' }, { act: 'upload', icon: 'upload', label: 'Load a payload file' }, { hr: true },
    ...(S.r.id && S.run ? [{ act: 'reset', icon: 'trash', label: 'Reset this run', danger: true }] : []), ...(S.presenter ? [{ act: 'resetall', icon: 'trash', label: 'Reset all runs', danger: true }] : [])]);
  if (a === 'large') { S.large = !S.large; setPref('large', S.large ? '1' : '0'); document.body.classList.toggle('large', S.large); return closeOverlay(); }
  if (a === 'upload') { closeOverlay(); return $('#up').click(); }
  if (a === 'reset') { closeOverlay(); return modal({ title: 'Reset this run', text: `This deletes the run for ${S.info.label} and everything it produced. The case stays.`, label: 'Reset this run', danger: true }, resetRun); }
  if (a === 'resetall') {
    closeOverlay(); const n = Object.keys(S.runs).length;
    return modal({ title: 'Reset all runs', text: n ? `This deletes ${n} run${n === 1 ? '' : 's'} and everything they produced. The cases stay.` : 'There are no runs to delete.', label: 'Reset all runs', danger: true }, async () => { await api('DELETE', '/api/runs'); S.id = null; S.info = null; S.outcomes = {}; await loadList(); toast('All runs reset.'); go('#/cases'); });
  }
  if (a === 'collapse') { S.panel.collapsed = !S.panel.collapsed; setPref('panel', S.panel.collapsed ? '1' : '0'); return drawPanel(); }
  if (a === 'pline') { S.panel.line = v; return drawPanel(); }
  if (a === 'gtab') { S.grid.tab = v; drawGridControls(); return drawGridTable(); }
  if (a === 'gclear') { S.grid = { ...S.grid, tab: 'all', q: '', state: '', progress: '' }; drawGridControls(); return drawGridTable(); }
  if (a === 'sort') { S.grid.sort = S.grid.sort[0] === v ? [v, -S.grid.sort[1]] : [v, 1]; return drawGridTable(); }
  if (a === 'open') return go(hrefCase(v));
  if (a === 'rsort') { S.rules.sort = S.rules.sort[0] === v ? [v, -S.rules.sort[1]] : [v, 1]; return drawRulesTable(); }
  if (a === 'rclear') { Object.assign(S.rules, { q: '', kind: '', line: '', layer: '', status: '', state: '' }); drawRulesControls(); return drawRulesTable(); }
  if (a === 'orule') return go('#/rules/' + encodeURIComponent(v));
  if (a === 'dxsort') { S.data.sort = S.data.sort[0] === v ? [v, -S.data.sort[1]] : [v, 1]; return drawDataIndex(); }
  if (a === 'otable') return go('#/data/' + encodeURIComponent(v));
  if (a === 'dtab') { S.data.view = v; return drawTableView(S.tok); }
  if (a === 'dsort') { const c = S.data.sort2; S.data.sort2 = c && c[0] === v ? [v, -c[1]] : [v, 1]; return drawTableRows(); }
  if (a === 'dmore') { S.data.shown += 200; return drawTableRows(); }
  if (a === 'dfdel') { delete S.data.f[v]; drawTableTools(); return drawTableRows(); }
  if (a === 'dclear') { Object.assign(S.data, { q2: '', f: {}, asof: '', shown: 200 }); drawTableTools(); return drawTableRows(); }
  if (a === 'lsort') { S.lib.sort = S.lib.sort[0] === v ? [v, -S.lib.sort[1]] : [v, 1]; return drawLibTable(); }
  if (a === 'lmore') { S.lib.shown += 100; return drawLibTable(); }
  if (a === 'lclear') { Object.assign(S.lib, { q: '', case: '', type: '', form: '', leg: '', shown: 100 }); drawLibControls(); return drawLibTable(); }
  if (a === 'about') { S.about = !S.about; return showCase(++S.tok); }
  if (a === 'next') return nextAct();
  if (a === 'reveal') return askReveal();
  if (a.startsWith('rv-')) { el.disabled = true; return reviewAct(a, el); }
  if (['audit', 'mdm', 'hide', 'hitl-next', 'hitl-all'].includes(a)) { el.disabled = true; return act(a); }
}
document.addEventListener('click', e => {
  const t = e.target, c = s => t && t.closest && t.closest(s); let x;
  if ((x = c('[data-act]'))) return onAct(x, e);
  if ((x = c('[data-sub]'))) { const [k, v] = x.dataset.sub.split(':'); S.sub[k] = v; if (k === 'pv') S.eff = null; return drawView(++S.tok); }
  if ((x = c('[data-rule]'))) { e.preventDefault(); return openRule(x); }
  if ((x = c('.info'))) { e.preventDefault(); return showPop(x); }
  if ((x = c('[data-r]'))) return openDrawer(R.getRegistry()[+x.dataset.r], x);
  if ((x = c('.row-btn'))) { const y = document.getElementById(x.dataset.row), open = y.hidden; y.hidden = !open; x.setAttribute('aria-expanded', String(open)); return; }
  if ((x = c('.fh'))) { const f = document.getElementById(x.dataset.f); f.classList.toggle('open'); x.setAttribute('aria-expanded', String(f.classList.contains('open'))); return; }
  if ((x = c('[data-go]'))) { const f = document.getElementById(x.dataset.go); if (f) { f.classList.add('open'); const h = f.querySelector('.fh'); if (h) h.setAttribute('aria-expanded', 'true'); f.scrollIntoView({ block: 'center' }); } return; }
  if ((x = c('[data-scroll]'))) { e.preventDefault(); const el = document.getElementById(x.dataset.scroll); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'start' }); helpFocus(x.dataset.scroll); return; }
  if (!c('.info') && !c('#pop')) $('#pop').hidden = true;
});
document.addEventListener('change', e => {
  const t = e.target; if (t.closest && t.closest('.rv-form')) syncForms();
  if (t.dataset && t.dataset.rsel) { S.rules[t.dataset.rsel] = t.value; drawRulesControls(); drawRulesTable(); }
  if (t.dataset && t.dataset.dsel) { if (t.value) S.data.f[t.dataset.dsel] = t.value; else delete S.data.f[t.dataset.dsel]; S.data.shown = 200; drawTableTools(); drawTableRows(); }
  if (t.id === 'dasof') { S.data.asof = t.value; S.data.shown = 200; drawTableTools(); drawTableRows(); }
  if (t.dataset && t.dataset.lsel) { S.lib[t.dataset.lsel] = t.value; S.lib.shown = 100; drawLibControls(); drawLibTable(); }
  if (t.dataset && t.dataset.sel) { S.grid[t.dataset.sel] = t.value; drawGridControls(); drawGridTable(); }
});
document.addEventListener('input', e => {
  const t = e.target;
  if (t.id === 'pq') { S.panel.q = t.value; drawPlist(); }
  else if (t.id === 'rlq') { S.rules.q = t.value; drawRulesTable(); }
  else if (t.id === 'dxq') { S.data.q = t.value; drawDataIndex(); }
  else if (t.id === 'trq') { S.data.q2 = t.value; S.data.shown = 200; drawTableRows(); }
  else if (t.id === 'dpq') { S.data.pq = t.value; drawPlist(); }
  else if (t.id === 'lq') { S.lib.q = t.value; S.lib.shown = 100; drawLibTable(); }
  else if (t.id === 'gq') { S.grid.q = t.value; drawGridTable(); }
});
document.addEventListener('toggle', e => { const d = e.target; if (d.matches && d.matches('details.tnode') && d.open && !d.dataset.done) { d.dataset.done = '1'; d.querySelector('.tkids').innerHTML = R.treeChildren(+d.dataset.node); } }, true);
document.addEventListener('keydown', e => {
  const typing = e.target && e.target.matches && e.target.matches('input,textarea,select');
  if ((e.ctrlKey || e.metaKey) && (e.key || '').toLowerCase() === 'k') { e.preventDefault(); onAct({ dataset: { act: 'palette' } }, e); }
  else if (e.key === 'Escape') { closeOverlay(); closeDrawer(); $('#pop').hidden = true; }
  else if (e.key === '?' && !typing) onAct({ dataset: { act: 'shortcuts' } }, e);
  else if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('tr[data-act],.switch')) { e.preventDefault(); e.target.click(); }
});
$('#up').addEventListener('change', async e => {
  const f = e.target.files[0]; if (!f) return;
  try { const r = await api('POST', '/api/runs/upload', JSON.parse(await f.text())); await loadList(); toast('Payload loaded.', 'success'); go(hrefCase(r.id)); } catch (x) { toast(x.message, 'danger'); }
  e.target.value = '';
});
window.addEventListener('hashchange', route);

// ---------------------------------------------------------------- popups and the side drawer
function showPop(btn) {
  const pop = $('#pop'); pop.innerHTML = R.infoHtml(btn.dataset.info, ''); pop.hidden = false;
  const r = btn.getBoundingClientRect(), w = typeof innerWidth === 'number' ? innerWidth : 1200;
  pop.style.left = Math.max(8, Math.min(r.left, w - 350)) + 'px'; pop.style.top = (r.bottom + 6) + 'px';
}
const ruleCache = {};
let sel = null;
const openDr = () => { $('#drawer').classList.add('open'); $('#drawer').setAttribute('aria-hidden', 'false'); $('#scrim').classList.add('open'); };
async function openRule(btn) {
  const id = btn.dataset.rule, res = R.currentResult();
  try {
    const rule = ruleCache[id] ||= await api('GET', '/api/rules/' + encodeURIComponent(id)); const focus = {};
    if (btn.dataset.step !== undefined && res) focus.step = res.premium.steps[+btn.dataset.step];
    if (btn.dataset.check && res) focus.check = res.checks.find(c => c.check_id === btn.dataset.check);
    if (btn.dataset.outcome) focus.outcome = true;
    const c = R.ruleDrawerContent(rule, res, focus); $('#dr-title').textContent = c.title; $('#dr-body').innerHTML = c.body;
    if (sel) sel.classList.remove('sel'); sel = null; openDr(); $('#dr-close').focus();
  } catch (e) { $('#dr-title').textContent = 'The rule could not be shown'; $('#dr-body').innerHTML = `<div class="msg">${esc(e.message)}. If the server was started before the latest update, stop it and start it again with python tools/demo/serve.py.</div>`; openDr(); }
}
function openDrawer(item, el) {
  const c = R.drawerContent(item); $('#dr-title').textContent = c.title; $('#dr-body').innerHTML = c.body;
  if (sel) sel.classList.remove('sel'); sel = el; if (el) el.classList.add('sel'); openDr(); $('#dr-close').focus();
}
function closeDrawer() { $('#drawer').classList.remove('open'); $('#drawer').setAttribute('aria-hidden', 'true'); $('#scrim').classList.remove('open'); if (sel) { sel.classList.remove('sel'); if (sel.focus) sel.focus(); sel = null; } }
$('#dr-close').onclick = closeDrawer; $('#scrim').onclick = closeDrawer;

// ---------------------------------------------------------------- start
(async () => {
  S.mode = initialMode(); applyMode(S.mode); document.body.classList.toggle('large', S.large);
  try { S.defs = await api('GET', '/api/definitions'); } catch (e) { S.defs = null; }
  $('#main').addEventListener('scroll', () => { if (S.r && S.r.area === 'help' && !S.spy) S.spy = requestAnimationFrame(() => { S.spy = 0; helpSpy(); }); });
  await route();
})();
