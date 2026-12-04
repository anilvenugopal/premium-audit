// The viewer's pure functions: the address parameters, the place of a box on a page and on a photo, the sheet grid with its marked cells, and the text view.
import * as V from '../../tools/demo/static/js/viewer.js';
const fail = []; const expect = (c, m) => { if (!c) fail.push(m); };
const p = V.parseParams('?case=w1&doc=D002&page=2&box=10,20,110,40&sheet=Payroll%20Register&cells=G6,G16&raw=2,520.00&label=Amount');
expect(p.case === 'w1' && p.doc === 'D002' && p.page === 2 && p.sheet === 'Payroll Register', 'the parameters are read');
expect(JSON.stringify(p.box) === '[10,20,110,40]' && JSON.stringify(p.cells) === '["G6","G16"]' && p.raw === '2,520.00', 'the box, the cells and the printed text are read');
expect(V.parseParams('?case=w1&doc=D001').box === null && V.parseParams('?case=w1&doc=D001&box=1,2').box === null, 'a missing or short box is none');
expect(Math.abs(V.pxPerPoint(1) - 96 / 72) < 1e-9, 'a point is a 72nd of an inch and a pixel a 96th');
const k = V.pxPerPoint(1.5);
expect(V.overlay([72, 144, 144, 180], k) === `left:${(72 * k).toFixed(1)}px;top:${(144 * k).toFixed(1)}px;width:${(72 * k).toFixed(1)}px;height:${(36 * k).toFixed(1)}px`, 'a box on a page is scaled by the zoom');
expect(V.overlay([100, 200, 300, 260], 0.5, 'pixels') === 'left:50.0px;top:100.0px;width:100.0px;height:30.0px', 'a box on a photo is scaled to the size it is shown at');
const g = { columns: ['A', 'B'], rows: [{ n: 1, cells: [{ t: 'x<y', num: false, hl: false }, { t: '1', num: true, hl: false }] }, { gap: 3 }, { n: 6, cells: [{ t: 'a', num: false, hl: false }, { t: '2,520.00', num: true, hl: true }] }] };
const h = V.gridHtml(g);
expect(h.includes('x&lt;y') && h.includes('3 rows not shown') && (h.match(/class="num hl"/g) || []).length === 1, 'the grid escapes text, marks the gap and marks the cited cell');
expect(V.textHtml({ headers: { Subject: 'Hello' }, paragraphs: ['a', 'b'], attachments: ['w9.pdf'] }).includes('Attached') && V.textHtml({ paragraphs: ['<b>'] }).includes('&lt;b&gt;'), 'the text view lists attachments and escapes text');
console.log(JSON.stringify({ fail })); process.exit(fail.length ? 1 : 0);
