// The documentation area: Markdown files of the project, read from the files themselves so nothing is written twice. Rules and reference tables have their own areas.
import { render } from './md.js';
import * as R from './render.js';
import { api } from './api.js';
const esc = R.esc;
export const D = { pages: [], loaded: false };
let loading = null;
export function load() {
  if (D.loaded) return Promise.resolve(D);
  return loading ||= api('GET', '/api/pages').then(p => { D.pages = p; D.loaded = true; return D; }).finally(() => { loading = null; });
}
export const DEFAULT = 'engine-architecture';
export const titleOf = slug => slug.startsWith('rule-') ? slug.slice(5) : slug.startsWith('table-') ? slug.slice(6) : (D.pages.find(p => p.slug === slug) || { title: slug }).title;

// the left panel: the pages, and where the rules and the tables went
export function panelHtml(cur, q = '') {
  q = q.toLowerCase(); const pages = D.pages.filter(p => !q || p.title.toLowerCase().includes(q));
  return `<div class="grp"><span>Pages</span></div>${pages.map(p => `<a class="pitem ${p.slug === cur ? 'is-active' : ''}" href="#/docs/${p.slug}"><span class="nm">${esc(p.title)}</span></a>`).join('') || '<p class="lp__note">No page matches.</p>'}
    <div class="grp"><span>Also</span></div><a class="pitem" href="#/rules"><span class="nm">Rules</span></a><a class="pitem" href="#/data"><span class="nm">Reference data</span></a>`;
}

// one page: {title, html, toc}. A rule or a reference table description is read from its own file.
export async function page(slug, defs) {
  await load();
  if (slug.startsWith('rule-')) {
    R.setContext({ docs: {}, docUrl: () => null }, defs);
    const rule = await api('GET', '/api/rules/' + encodeURIComponent(slug.slice(5))); const c = R.ruleDrawerContent(rule, null, { page: true });
    return { title: c.title, toc: [], html: `<div class="rulepage">${c.body}<h3>History</h3>${rule.history.map(x => `<p>${esc(x.date)}. ${esc(x.change)}. <span class="muted">${esc(x.reason || '')}</span></p>`).join('')}</div>` };
  }
  const p = await api('GET', '/api/pages/' + encodeURIComponent(slug)); const r = render(p.markdown);
  // the page's own first heading is the page title, so the shell does not repeat it
  return { title: p.title, toc: r.toc, html: r.html.replace(/^<h1[^>]*>.*?<\/h1>\s*/, '') };
}
