// The help page, and the page of one rule record.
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
// The help page is one page of four sections. Each section is a Markdown file of the project, read from the file itself so nothing is written twice,
// except the first, which is drawn from script (js/engine_doc.js) because it holds figures. The guides of the rules and of the reference data have their own areas.
export const SECTIONS = [
  { id: 'engine', slug: 'engine-architecture', title: 'Working of the engine' },
  { id: 'end-to-end', slug: 'end-to-end-run', title: 'End-to-end run on every case' },
  { id: 'coverage', slug: 'coverage-matrix', title: 'Coverage of the rules in the manual' },
  { id: 'running', slug: 'demonstration', title: 'Running this demonstration' },
];
export const DEFAULT = 'engine';
export const isSection = id => SECTIONS.some(s => s.id === id);
export const sectionOfSlug = slug => (SECTIONS.find(s => s.slug === slug) || SECTIONS[0]).id;

// a heading of a document becomes one level lower inside the page, and its id gets the section as a prefix so two documents cannot clash
const demote = (html, id) => html.replace(/<h([1-5]) id="([^"]*)"/g, (_, n, hid) => `<h${+n + 1} id="${id}-${hid}"`);

// {sections: [{id, title, toc, html, mount?}]}. toc is the list of sub-headings the left panel shows for the section.
export async function help() {
  const secs = await Promise.all(SECTIONS.map(async s => {
    let toc, html, mount, cls;
    if (s.id === 'engine') { const e = engineDoc(); toc = e.toc.map(t => ({ id: `${s.id}-${t.id}`, text: t.text })); html = e.html; mount = e.mount; cls = 'hsec-ed'; }
    else {
      const p = await api('GET', '/api/pages/' + encodeURIComponent(s.slug)), r = render(p.markdown);
      toc = r.toc.filter(t => t.n === 2).map(t => ({ id: `${s.id}-${t.id}`, text: t.text })); html = r.html.replace(/^<h1[^>]*>.*?<\/h1>\s*/, ''); cls = 'hsec-md';
    }
    return { ...s, toc, mount, html: `<section class="hsec ${cls}" id="${s.id}"><h2 class="hsec__title">${esc(s.title)}</h2>${demote(html, s.id)}</section>` };
  }));
  return { title: 'Help', sections: secs };
}

// a Markdown page: {title, html, toc}. The page's own first heading is the page title, so the shell does not repeat it. Used by the guides of the rules and of the reference data.
export async function page(slug) {
  const p = await api('GET', '/api/pages/' + encodeURIComponent(slug)); const r = render(p.markdown);
  return { title: p.title, toc: r.toc, html: r.html.replace(/^<h1[^>]*>.*?<\/h1>\s*/, '') };
}
export const titleOf = slug => (D.pages.find(p => p.slug === slug) || { title: slug }).title;

// the page of one rule record
export async function rulePage(id, defs) {
  R.setContext({ docs: {}, docUrl: () => null }, defs);
  const rule = await api('GET', '/api/rules/' + encodeURIComponent(id)); const c = R.ruleDrawerContent(rule, null, { page: true });
  return { title: c.title, toc: [], html: `<div class="rulepage">${c.body}<h3>History</h3>${rule.history.map(x => `<p>${esc(x.date)}. ${esc(x.change)}. <span class="muted">${esc(x.reason || '')}</span></p>`).join('')}</div>` };
}
