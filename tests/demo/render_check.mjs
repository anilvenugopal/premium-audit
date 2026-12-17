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
    const html = R.renderPayload(); const cov = R.definitionCoverage(p); for (const n of cov.none) (out.undefined_kinds ||= []).includes(n) || out.undefined_kinds.push(n);
    out.payload_html += html.length;
    R.setContext({ id: f.id, insured: ni.name.value, docs, docUrl: () => null }, defs);
    const tree = R.renderTree(p); const walk = (depth) => { let n = 0; for (let i = 0; ; i++) { try { const h = R.treeChildren(i); n++; out.tree_nodes++; } catch (e) { if (i > 100000) break; if (/undefined/.test(e.message)) break; throw e; } } return n; };
    walk(0);
    const reg = R.getRegistry(); for (const item of reg.slice(0, 400)) R.drawerContent(item);
    R.renderDocuments(labels.map(l => ({ document_id: l.document_id, file: l.attachment || l.file, container: l.file, rendering: 'native', type: l.pages[0].doc_type, pages: l.pages.length })), p, null);
    for (const rp of ['expected/result.json', 'engine/result.json']) {
      const r = JSON.parse(fs.readFileSync(path.join(f.dir, rp)));
      R.setContext({ id: f.id, insured: ni.name.value, docs, docUrl: () => null, payload: p, result: r, key: f.id }, defs);
      const html = R.renderResult(); out.result_html += html.length;
      // the premium walk: one row for each reconciliation step between the two totals, and the steps add up to the change
      const rc = r.premium.reconciliation, rowsN = (html.match(/class="wf-row/g) || []).length;
      if (rowsN !== (rc.steps.length ? rc.steps.length + 2 : 0)) throw new Error('the premium walk has ' + rowsN + ' rows for ' + rc.steps.length + ' steps');
      if (Math.abs(rc.estimated_premium + rc.steps.reduce((a, x) => a + x.amount, 0) - rc.final_premium) > 0.02) throw new Error('the reconciliation steps do not add up');
      const walk = rowsN ? html.slice(html.indexOf('wf-panel'), html.indexOf('class="cols"')) : ''; if (/undefined|NaN|\[object/.test(walk)) throw new Error('the premium walk shows a broken value');
      out.walk_rows = (out.walk_rows || 0) + rowsN; out.rule_buttons += (html.match(/data-rule=/g) || []).length;
      for (const id of new Set(r.trace.map(t => t.rule_id))) { if (!rules[id]) throw new Error('no rule record for ' + id); R.ruleDrawerContent(rules[id], r, {}); out.rule_panels++; }
      R.renderTree(r); for (let i = 0; i < 40; i++) R.treeChildren(i);
    }
    // the matching panel, with and without the key, and the review panel for the items of the result
    const rd = n => JSON.parse(fs.readFileSync(path.join(f.dir, n + '.json'))); const q = rd('engine/mdm_request'), rs = rd('engine/mdm_response'), pi = rd('engine/party_intelligence');
    const key = { mdm_request: rd('expected/mdm_request'), mdm_response: rd('expected/mdm_response'), party_intelligence: rd('expected/party_intelligence') };
    for (const k of [null, key]) { R.matchingSummary(q, rs, pi); const h = R.renderWho(q, rs, k) + R.renderRelations(q, rs, k) + R.renderPatterns(q, rs, pi, k); if (/undefined|NaN|\[object/.test(h)) throw new Error('the matching panel shows a broken value'); out.matching_views = (out.matching_views || 0) + 1; }
    const res0 = rd('engine/result'); const rv = { items: res0.outcome.review_items.map(i => ({ ...i, kind: i.item_id.startsWith('RV-DATE-') ? 'date' : i.item_id.startsWith('RV-CONFLICT-') ? 'conflict' : 'confirm', allowed: ['confirm', 'decline'], context: { policy_period: { from: '2025-01-01', to: '2026-01-01' }, document_id: 'D001', earlier: { value: { holder: 'A' }, as_of: '2025-01-01' }, later: { value: { holder: 'B' }, as_of: '2025-02-01' } }, sheet: null, decision: null })), applied: 0, has_sheet: false, effect: null, default_date: '2026-12-04' };
    rv.items.forEach(i => { if (i.kind === 'date') i.allowed = ['assign_period', 'confirm', 'decline']; if (i.kind === 'conflict') i.allowed = ['resolve_conflict', 'confirm', 'decline']; });
    const rh = R.renderReview(rv); if (/undefined|NaN|\[object/.test(rh)) throw new Error('the review panel shows a broken value'); out.review_items = (out.review_items || 0) + rv.items.length;
    out.cases++;
  } catch (e) { out.errors.push(f.id + ': ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
}
console.log(JSON.stringify(out));
process.exit(out.errors.length ? 1 : 0);
