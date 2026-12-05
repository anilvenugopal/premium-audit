// The documentation area: Markdown files of the project, read from the files themselves so nothing is written twice. Rules and reference tables have their own areas.
import { render } from './md.js';
import * as R from './render.js';
import { api } from './api.js';
import { engineDoc } from './engine_doc.js';
const esc = R.esc;
export const D = { pages: [], loaded: false };
let loading = null;
export function load() {
  if (D.loaded) return Promise.resolve(D);
  return loading ||= api('GET', '/api/pages').then(p => { D.pages = p; D.loaded = true; return D; }).finally(() => { loading = null; });
}
export const DEFAULT = 'engine-architecture';
export const titleOf = slug => (D.pages.find(p => p.slug === slug) || { title: slug }).title;

// the left panel: the documentation pages. The guides of the rules and of the reference data are shown in their own areas.
export function panelHtml(cur, q = '') {
  q = q.toLowerCase(); const pages = D.pages.filter(p => p.area === 'docs' && (!q || p.title.toLowerCase().includes(q)));
  return `<div class="grp"><span>Pages</span><span>${pages.length}</span></div>${pages.map(p => `<a class="pitem ${p.slug === cur ? 'is-active' : ''}" href="#/docs/${p.slug}"><span class="nm">${esc(p.title)}</span></a>`).join('') || '<p class="lp__note">No page matches.</p>'}`;
}

// a Markdown page: {title, html, toc}. The page's own first heading is the page title, so the shell does not repeat it.
export async function page(slug) {
  if (slug === 'engine-architecture') return engineDoc();   // this page is drawn from script, with figures, and is not read from Markdown
  const p = await api('GET', '/api/pages/' + encodeURIComponent(slug)); const r = render(p.markdown);
  return { title: p.title, toc: r.toc, html: r.html.replace(/^<h1[^>]*>.*?<\/h1>\s*/, '') };
}

// the page of one rule record
export async function rulePage(id, defs) {
  R.setContext({ docs: {}, docUrl: () => null }, defs);
  const rule = await api('GET', '/api/rules/' + encodeURIComponent(id)); const c = R.ruleDrawerContent(rule, null, { page: true });
  return { title: c.title, toc: [], html: `<div class="rulepage">${c.body}<h3>History</h3>${rule.history.map(x => `<p>${esc(x.date)}. ${esc(x.change)}. <span class="muted">${esc(x.reason || '')}</span></p>`).join('')}</div>` };
}
