// The documentation area: Markdown files of the project, the rule records and the reference tables, read from the files themselves so nothing is written twice.
import { render } from './md.js';
import * as R from './render.js';
import { api } from './api.js';
import { ico } from './ui.js';
const esc = R.esc;
export const D = { pages: [], rules: [], tables: [], loaded: false };
let loading = null;
export function load() {
  if (D.loaded) return Promise.resolve(D);
  return loading ||= Promise.all([api('GET', '/api/pages'), api('GET', '/api/rules'), api('GET', '/api/tables')]).then(([p, r, t]) => { D.pages = p; D.rules = r; D.tables = t; D.loaded = true; return D; }).finally(() => { loading = null; });
}
export const DEFAULT = 'engine-architecture';
export const titleOf = slug => slug.startsWith('rule-') ? slug.slice(5) : slug.startsWith('table-') ? slug.slice(6) : (D.pages.find(p => p.slug === slug) || { title: slug }).title;

// the left panel: pages, rules by kind, tables. q filters by text.
export function panelHtml(cur, q = '') {
  q = q.toLowerCase(); const hit = t => !q || t.toLowerCase().includes(q);
  const link = (h, t, mono) => `<a class="pitem ${h === cur ? 'is-active' : ''}" href="#/docs/${h}"><span class="nm ${mono ? 'mono' : ''}">${esc(t)}</span></a>`;
  const pages = D.pages.filter(p => hit(p.title));
  const byKind = {}; D.rules.filter(r => hit(r.id) || hit(r.kind)).forEach(r => (byKind[r.kind] ||= []).push(r));
  const tables = D.tables.filter(hit);
  return `<div class="grp"><span>Pages</span></div>${pages.map(p => link(p.slug, p.title)).join('') || '<p class="lp__note">No page matches.</p>'}
    <div class="grp"><span>Rules</span><span>${D.rules.length}</span></div>${Object.entries(byKind).map(([k, rs]) => `<details class="ptree" ${q || (cur.startsWith('rule-') && rs.some(r => 'rule-' + r.id === cur)) ? 'open' : ''}><summary>${ico('right')}<span style="flex:1">${esc(R.human(k))}</span><span class="faint">${rs.length}</span></summary><div class="kids">${rs.map(r => link('rule-' + r.id, r.id, true)).join('')}</div></details>`).join('')}
    <div class="grp"><span>Reference tables</span><span>${D.tables.length}</span></div><details class="ptree" ${q || cur.startsWith('table-') ? 'open' : ''}><summary>${ico('right')}<span style="flex:1">All tables</span></summary><div class="kids">${tables.map(t => link('table-' + t, t, true)).join('')}</div></details>`;
}

// one page: {title, html, toc}
export async function page(slug, defs) {
  await load();
  if (slug.startsWith('rule-')) {
    R.setContext({ docs: {}, docUrl: () => null }, defs);
    const rule = await api('GET', '/api/rules/' + encodeURIComponent(slug.slice(5))); const c = R.ruleDrawerContent(rule, null);
    return { title: c.title, toc: [], html: `<div class="rulepage">${c.body}<h3>History</h3>${rule.history.map(x => `<p>${esc(x.date)}. ${esc(x.change)}. <span class="muted">${esc(x.reason || '')}</span></p>`).join('')}</div>` };
  }
  const p = await api('GET', '/api/pages/' + encodeURIComponent(slug)); const r = render(p.markdown);
  // the page's own first heading is the page title, so the shell does not repeat it
  return { title: p.title, toc: r.toc, html: r.html.replace(/^<h1[^>]*>.*?<\/h1>\s*/, '') };
}
