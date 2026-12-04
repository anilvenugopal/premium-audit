// Draws every section of the method page and every example view with a small stand-in for the page, and fails on a script error or a broken value. No browser is involved, so layout is not checked.
// Usage: node site_check.mjs <dist/premium-audit.html>
import fs from 'node:fs'; import vm from 'node:vm';
const h = fs.readFileSync(process.argv[2], 'utf8'); const src = h.match(/<script>([\s\S]*)<\/script>/)[1];
const el = () => ({ innerHTML: '', value: '', dataset: {}, classList: { add() {}, remove() {}, toggle() {}, contains: () => false }, setAttribute() {}, removeAttribute() {}, addEventListener() {}, querySelector: () => null, querySelectorAll: () => [], focus() {}, style: {} });
const els = {}; const ctx = { document: { getElementById: id => els[id] ||= el(), querySelectorAll: () => [], querySelector: () => el(), addEventListener() {}, body: el() }, window: { addEventListener() {}, scrollTo() {} }, location: { hash: '' }, history: { replaceState() {} }, console };
vm.createContext(ctx);
vm.runInContext(src + `
;globalThis.__out = (() => { const r = {}; for (const k of Object.keys(SECTIONS)) { if (k === 'examples') continue; const h = SECTIONS[k](); r[k] = [h.length, /undefined|NaN|\\[object/.test(h)]; }
 for (const d of DATA) { exState = {key: d.key, view: d.payload ? 'payload' : 'party'}; for (const v of (d.payload ? ['payload','result','party'].concat(d.engine ? ['engine'] : []) : ['party'])) { exState.view = v; const h = renderExamples(); r['ex-' + d.key + '-' + v] = [h.length, /undefined|NaN|\\[object/.test(h)]; } }
 return r; })();`, ctx);
const out = ctx.__out; const bad = Object.entries(out).filter(([k, v]) => v[0] < 200 || v[1]);
console.log(Object.keys(out).length, 'views drawn; problems:', JSON.stringify(bad)); process.exit(bad.length ? 1 : 0);
