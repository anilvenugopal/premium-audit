// Renders every payload and result of the library with the explorer's renderers and fails on any error. Run by tests/demo/test_render.py.
import fs from 'node:fs'; import path from 'node:path';
import * as R from '../../tools/demo/static/js/render.js';
const root = path.resolve(process.argv[2]); const defs = JSON.parse(fs.readFileSync(process.argv[3])); const rules = JSON.parse(fs.readFileSync(process.argv[4]));
const out = { cases: 0, payload_html: 0, result_html: 0, tree_nodes: 0, rule_panels: 0, rule_buttons: 0, errors: [] };
const files = [];
for (const c of fs.readdirSync(path.join(root, 'cases')).filter(x => /^c\d\d/.test(x))) files.push({ id: 'w' + parseInt(c.slice(1, 3)), dir: path.join(root, 'cases', c) });
for (const f of files) {
  try {
    const p = JSON.parse(fs.readFileSync(path.join(f.dir, 'expected', 'payload.json')));
    const labels = JSON.parse(fs.readFileSync(path.join(f.dir, 'labels', 'documents.json'))).labels;
    const docs = Object.fromEntries(labels.map(l => [l.document_id, { file: l.attachment || l.file, type: l.pages[0].doc_type, rendering: l.attachment ? 'attachment' : (l.rendering || 'native') }]));
    const ni = p.policy.named_insureds[0];
    R.setContext({ id: f.id, insured: ni.name.value, city: '', payload: p, docs, key: f.id, docUrl: (id, s) => '/x/' + id + (s && s.page ? '#page=' + s.page : '') }, defs);
    const html = R.renderPayload();
    out.payload_html += html.length;
    R.setContext({ id: f.id, insured: ni.name.value, docs, docUrl: () => null }, defs);
    const tree = R.renderTree(p); const walk = (depth) => { let n = 0; for (let i = 0; ; i++) { try { const h = R.treeChildren(i); n++; out.tree_nodes++; } catch (e) { if (i > 100000) break; if (/undefined/.test(e.message)) break; throw e; } } return n; };
    walk(0);
    const reg = R.getRegistry(); for (const item of reg.slice(0, 400)) R.drawerContent(item);
    R.renderDocuments(labels.map(l => ({ document_id: l.document_id, file: l.attachment || l.file, container: l.file, rendering: 'native', type: l.pages[0].doc_type, pages: l.pages.length })), p, null);
    for (const rp of ['expected/result.json', 'engine/result.json']) {
      const r = JSON.parse(fs.readFileSync(path.join(f.dir, rp)));
      R.setContext({ id: f.id, insured: ni.name.value, docs, docUrl: () => null, payload: p, result: r, key: f.id }, defs);
      const html = R.renderResult(); out.result_html += html.length; out.rule_buttons += (html.match(/data-rule=/g) || []).length;
      for (const id of new Set(r.trace.map(t => t.rule_id))) { if (!rules[id]) throw new Error('no rule record for ' + id); R.ruleDrawerContent(rules[id], r, {}); out.rule_panels++; }
      R.renderTree(r); for (let i = 0; i < 40; i++) R.treeChildren(i);
    }
    out.cases++;
  } catch (e) { out.errors.push(f.id + ': ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
}
console.log(JSON.stringify(out));
process.exit(out.errors.length ? 1 : 0);
