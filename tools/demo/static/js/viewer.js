// The document viewer. It opens in its own tab from the explorer and shows a document with the place a value was read from: a box on a PDF page or a photo, the cells of a sheet, or the document as text.
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export function parseParams(search) {
  const q = new URLSearchParams(search); const num = v => v === null || v === '' ? null : Number(v);
  const box = q.get('box') ? q.get('box').split(',').map(Number) : null;
  return { case: q.get('case'), doc: q.get('doc'), page: num(q.get('page')), box: box && box.length === 4 && box.every(Number.isFinite) ? box : null, sheet: q.get('sheet'), cells: q.get('cells') ? q.get('cells').split(',').filter(Boolean) : [], raw: q.get('raw'), label: q.get('label') };
}
// css pixels for a point on a page shown at a zoom: a point is 1/72 inch and a css pixel 1/96
export const pxPerPoint = zoom => zoom * 96 / 72;
export function overlay(box, scale, source) {
  // a box on a photo is in pixels of the photo, and the photo is shown scaled to the width on screen
  const k = source === 'pixels' ? scale : scale; const [l, t, r, b] = box;
  return `left:${(l * k).toFixed(1)}px;top:${(t * k).toFixed(1)}px;width:${((r - l) * k).toFixed(1)}px;height:${((b - t) * k).toFixed(1)}px`;
}
export function gridHtml(g) {
  const head = `<tr><th></th>${g.columns.map(c => `<th>${c}</th>`).join('')}</tr>`;
  const rows = g.rows.map(r => r.gap ? `<tr class="gap"><td colspan="${g.columns.length + 1}">${r.gap} row${r.gap === 1 ? '' : 's'} not shown</td></tr>` : `<tr><td class="n">${r.n}</td>${r.cells.map(c => `<td class="${c.num ? 'num ' : ''}${c.hl ? 'hl' : ''}">${esc(c.t)}</td>`).join('')}</tr>`).join('');
  return `<table class="sheetgrid"><thead>${head}</thead><tbody>${rows}</tbody></table>`;
}
export function textHtml(t) {
  const hd = Object.entries(t.headers || {}).map(([k, v]) => `<b>${esc(k)}</b> ${esc(v)}`).join('<br>');
  return `<div class="textdoc">${hd ? `<div class="hd">${hd}${(t.attachments || []).length ? '<br><b>Attached</b> ' + t.attachments.map(esc).join(', ') : ''}</div>` : ''}${esc((t.paragraphs || []).join('\n'))}</div>`;
}
const side = (p, info, where) => `<h3>${esc(info.document_id)}</h3><dl><dt>File</dt><dd>${esc(info.file)}</dd>${info.container !== info.file ? `<dt>In</dt><dd>${esc(info.container)}</dd>` : ''}<dt>Type</dt><dd>${esc(info.type.replace(/_/g, ' '))}</dd><dt>Form</dt><dd>${esc(info.rendering.replace('_', ' '))}</dd></dl>
  ${p.label ? `<h3>${esc(p.label)}</h3>` : ''}${p.raw ? `<div class="lbl">As printed in the document</div><div class="raw ai">${esc(p.raw)}</div>` : ''}<div class="lbl">Where the payload says it was read</div><dl><dd style="grid-column:1/3">${esc(where)}</dd></dl>`;

async function main() {
  const p = parseParams(location.search); const base = `/api/cases/${p.case}/documents/${p.doc}`;
  const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.statusText); return r.json(); };
  const doc = document.getElementById('doc'), sd = document.getElementById('side');
  let info; try { info = await get(base + '/info'); } catch (e) { doc.innerHTML = `<div class="empty">${esc(e.message)}</div>`; return; }
  document.title = `${info.document_id} ${info.file}`; document.getElementById('dtitle').textContent = info.file; document.getElementById('dsub').textContent = `${info.document_id}, case ${p.case.toUpperCase()}`;
  if (info.kind === 'pdf') {
    let page = Math.min(Math.max(p.page || 1, 1), info.pages), zoom = 1.25;
    const where = p.box ? `page ${p.page}, box ${p.box.map(v => Math.round(v * 10) / 10).join(', ')} (points from the top left)` : p.page ? `page ${p.page}. The citation gives the page and no box` : 'the document. The citation gives no page';
    sd.innerHTML = side(p, info, where);
    const draw = () => {
      const [w, h] = info.page_sizes[page - 1], k = pxPerPoint(zoom), dpi = Math.min(200, Math.round(96 * zoom));
      doc.innerHTML = `<div class="dctl"><button id="prev" ${page <= 1 ? 'disabled' : ''}>Previous page</button><span>Page ${page} of ${info.pages}</span><button id="next" ${page >= info.pages ? 'disabled' : ''}>Next page</button><span style="flex:1"></span><button id="zo">Smaller</button><span>${Math.round(zoom * 100)} percent</span><button id="zi">Larger</button></div>
        <div class="pagebox" style="width:${(w * k).toFixed(0)}px;height:${(h * k).toFixed(0)}px"><img alt="Page ${page}" width="${(w * k).toFixed(0)}" height="${(h * k).toFixed(0)}" src="${base}/page/${page}.png?dpi=${dpi}">${p.box && p.page === page ? `<div class="hit" id="hit" style="${overlay(p.box, k)}"></div>` : ''}</div>`;
      document.getElementById('prev').onclick = () => { page--; draw(); }; document.getElementById('next').onclick = () => { page++; draw(); };
      document.getElementById('zi').onclick = () => { zoom = Math.min(2, zoom + 0.25); draw(); }; document.getElementById('zo').onclick = () => { zoom = Math.max(0.5, zoom - 0.25); draw(); };
      const hit = document.getElementById('hit'); if (hit) hit.scrollIntoView({ block: 'center', inline: 'center' });
    };
    draw();
  } else if (info.kind === 'sheet' || info.kind === 'csv') {
    let sheet = p.sheet || info.sheets[0], all = false;
    sd.innerHTML = side(p, info, p.cells.length ? `${info.kind === 'csv' ? 'the file' : 'sheet ' + (p.sheet || info.sheets[0])}, cell${p.cells.length > 1 ? 's' : ''} ${p.cells.slice(0, 12).join(', ')}${p.cells.length > 12 ? ' and ' + (p.cells.length - 12) + ' more' : ''}` : 'the document. The citation gives no cell');
    const draw = async () => {
      const g = await get(`${base}/sheet?sheet=${encodeURIComponent(sheet)}&cells=${p.cells.join(',')}${all ? '&all=true' : ''}`);
      doc.innerHTML = `<div class="dctl">${info.sheets.length > 1 ? info.sheets.map(s => `<button data-s="${esc(s)}" ${s === g.sheet ? 'disabled' : ''}>${esc(s)}</button>`).join('') : ''}<button id="all">${all ? 'Show only the cited rows' : 'Show the whole sheet'}</button><span class="muted">${g.rows_total} rows</span></div><div style="overflow:auto">${gridHtml(g)}</div>`;
      doc.querySelectorAll('[data-s]').forEach(b => b.onclick = () => { sheet = b.dataset.s; draw(); }); document.getElementById('all').onclick = () => { all = !all; draw(); };
      const hl = doc.querySelector('td.hl'); if (hl) hl.scrollIntoView({ block: 'center', inline: 'center' });
    };
    await draw();
  } else if (info.kind === 'image') {
    sd.innerHTML = side(p, info, p.box ? `box ${p.box.map(v => Math.round(v)).join(', ')} (pixels of the photo)` : 'the photo. The citation gives no box');
    const maxW = Math.min(1000, window.innerWidth - 340), sc = Math.min(1, maxW / info.size[0]);
    doc.innerHTML = `<div class="pagebox" style="width:${(info.size[0] * sc).toFixed(0)}px"><img alt="Photo" width="${(info.size[0] * sc).toFixed(0)}" src="${base}/file">${p.box ? `<div class="hit" id="hit" style="${overlay(p.box, sc, 'pixels')}"></div>` : ''}</div>`;
    const hit = document.getElementById('hit'); if (hit) hit.scrollIntoView({ block: 'center' });
  } else {
    sd.innerHTML = side(p, info, 'the document. The citation gives no position');
    try { doc.innerHTML = textHtml(await get(base + '/text')); } catch (e) { doc.innerHTML = `<div class="empty">${esc(e.message)}<br><a class="link-btn" href="${base}/file">Download</a></div>`; }
  }
}
if (typeof document !== 'undefined' && document.getElementById && document.getElementById('doc')) main().catch(e => { document.getElementById('doc').innerHTML = `<div class="empty">${esc(e.message)}</div>`; });
