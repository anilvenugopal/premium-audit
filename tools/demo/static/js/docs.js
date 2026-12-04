// The documentation pages: Markdown files of the project, the rule records and the reference tables, shown from the files themselves so nothing is written twice.
import { render } from './md.js';
import * as R from './render.js';
const $ = s => document.querySelector(s), esc = R.esc;
const api = async p => { const r = await fetch(p); if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.statusText); return r.json(); };
let pages = [], rules = [], tables = [];
function nav(cur) {
  const link = (h, t, c) => `<a href="#${h}" class="${c === h ? 'on' : ''}">${esc(t)}</a>`;
  const byKind = {}; rules.forEach(r => (byKind[r.kind] ||= []).push(r));
  $('#nav').innerHTML = `<h3>Pages</h3>${pages.map(p => link(p.slug, p.title, cur)).join('')}<h3>The method</h3><a href="/method" target="_blank" rel="noopener">Method page</a><a href="/examples" target="_blank" rel="noopener">Examples viewer</a><h3>Rules (${rules.length})</h3>${Object.entries(byKind).map(([k, rs]) => `<details ${cur.startsWith('rule-') && rs.some(r => 'rule-' + r.id === cur) ? 'open' : ''}><summary>${esc(R.human(k))} (${rs.length})</summary>${rs.map(r => link('rule-' + r.id, r.id, cur)).join('')}</details>`).join('')}<h3>Reference tables (${tables.length})</h3><details ${cur.startsWith('table-') ? 'open' : ''}><summary>All tables</summary>${tables.map(t => link('table-' + t, t, cur)).join('')}</details>`;
}
async function show() {
  const h = decodeURIComponent((location.hash || '#engine-architecture').slice(1)); nav(h); const el = $('#page');
  try {
    if (h.startsWith('rule-')) {
      const rule = await api('/api/rules/' + encodeURIComponent(h.slice(5))); const c = R.ruleDrawerContent(rule, null);
      el.innerHTML = `<div class="rulepage"><h1>${esc(c.title)}</h1>${c.body}<h3>History</h3>${rule.history.map(x => `<p>${esc(x.date)}. ${esc(x.change)}. <span class="muted">${esc(x.reason || '')}</span></p>`).join('')}</div>`;
    } else {
      const p = await api('/api/pages/' + encodeURIComponent(h)); const r = render(p.markdown);
      el.innerHTML = `<article class="mdbody">${r.html}</article>`; document.title = p.title;
    }
    window.scrollTo(0, 0);
  } catch (e) { el.innerHTML = `<div class="empty">${esc(e.message)}</div>`; }
}
(async () => {
  try {
    R.setContext({ docs: {}, docUrl: () => null }, await api('/api/definitions'));
    [pages, rules, tables] = await Promise.all([api('/api/pages'), api('/api/rules'), api('/api/tables')]); await show();
  } catch (e) { $('#page').innerHTML = `<div class="empty">The documentation could not be loaded: ${esc(e.message)}. If the server was started before the latest update, stop it and start it again with python tools/demo/serve.py.</div>`; }
})();
window.addEventListener('hashchange', show);
