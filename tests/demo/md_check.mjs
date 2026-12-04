// The Markdown reader on a small sample and on the real documents: every table in a document becomes a table, no document puts markup in the page, and a link to another document stays inside the viewer.
import fs from 'node:fs'; import path from 'node:path';
import * as M from '../../tools/demo/static/js/md.js';
const root = path.resolve(process.argv[2]); const fail = []; const expect = (c, m) => { if (!c) fail.push(m); };
const s = M.render('# T\n\nA **bold** and `code <b>` and [a link](https://x.org) and [local](../reference/data/loss_costs.md).\n\n| a | b |\n| --- | --- |\n| 1 | 2 |\n\n- one\n- two\n\n1. first\n2. second\n\n```\n<x> raw\n```\n').html;
expect(s.includes('<h1 id="t">T</h1>') && s.includes('<b>bold</b>') && s.includes('<code>code &lt;b&gt;</code>'), 'headings, bold text and code');
expect(s.includes('<table>') && s.includes('<td>2</td>') && s.includes('<ul><li>one</li><li>two</li></ul>') && s.includes('<ol><li>first</li>'), 'a table and the lists');
expect(s.includes('href="https://x.org"') && s.includes('href="#/data/loss_costs"') && s.includes('&lt;x&gt; raw'), 'links and the code block');
expect(!M.render('<script>alert(1)</script>').html.includes('<script>') && !M.render('[x](javascript:alert(1))').html.includes('href'), 'a document cannot put markup or a script link in the page');
const g = M.render('[r](rules/README.md) [e](../reference/rules/EXPRESSIONS.md) [p](reference/README.md) [c](../reference/data/class_codes.md)').html;
expect(g.includes('href="#/rules?view=records"') && g.includes('href="#/rules?view=expressions"') && g.includes('href="#/data?view=pack"') && g.includes('href="#/data/class_codes"'), 'links to the guides and tables go to their areas');
for (const f of ['docs/engine-architecture.md', 'docs/end-to-end-run.md', 'reference/rules/README.md', 'reference/data/loss_costs.md']) {
  const md = fs.readFileSync(path.join(root, f), 'utf8'); const out = M.render(md).html;
  const tables = (md.match(/^\|[ -:|]+\|\s*$/gm) || []).length;
  expect((out.match(/<table>/g) || []).length === tables, f + ': every table is drawn (' + tables + ')');
  expect(!/\n\|/.test(out.replace(/<pre>[\s\S]*?<\/pre>/g, '')), f + ': no table row is left as text');
}
console.log(JSON.stringify({ fail })); process.exit(fail.length ? 1 : 0);
