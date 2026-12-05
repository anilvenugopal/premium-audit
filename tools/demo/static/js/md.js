// A small Markdown reader for the documents of the project: headings, paragraphs, lists, tables, code blocks, bold text, code, and links. Text is escaped first, so a document cannot put markup in a page.
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
// a link in a document to another document of the project is turned into a link inside the viewer
export function linkTarget(href) {
  if (/^https?:\/\//.test(href) || href.startsWith('#')) return href;
  if (/(?:^|\/)rules\/README\.md$/.test(href)) return '#/rules?view=records';
  if (/(?:^|\/)EXPRESSIONS\.md$/.test(href)) return '#/rules?view=expressions';
  if (/(?:^|\/)reference\/README\.md$/.test(href)) return '#/data?view=pack';
  let m = href.match(/(?:^|\/)reference\/data\/([a-z0-9_]+)\.md$/) || href.match(/^([a-z0-9_]+)\.md$/); if (m && /data\//.test(href) || (m && href.indexOf('/') < 0 && false)) return '#/data/' + m[1];
  m = href.match(/engine-architecture\.md$/); if (m) return '#/help/engine';
  m = href.match(/end-to-end-run\.md$/); if (m) return '#/help/end-to-end';
  m = href.match(/premium-audit-coverage-matrix\.md$/); if (m) return '#/help/coverage';
  m = href.match(/(?:^|\/)demonstration\.md$/); if (m) return '#/help/running';
  return null;
}
export function inline(t) {
  let s = esc(t);
  s = s.replace(/`([^`]+)`/g, (_, c) => `<code>${c}</code>`);
  s = s.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, text, href) => { const u = linkTarget(href.replace(/&amp;/g, '&')); return u ? `<a href="${esc(u)}"${u.startsWith('http') ? ' target="_blank" rel="noopener"' : ''}>${text}</a>` : text; });
  return s;
}
const cells = line => line.replace(/^\s*\|/, '').replace(/\|\s*$/, '').split('|').map(c => c.trim());
export function render(md) {
  const lines = md.replace(/\r/g, '').split('\n'); const out = []; let i = 0, toc = [];
  while (i < lines.length) {
    const l = lines[i];
    if (/^```/.test(l)) { const code = []; i++; while (i < lines.length && !/^```/.test(lines[i])) code.push(lines[i++]); i++; out.push(`<pre><code>${esc(code.join('\n'))}</code></pre>`); continue; }
    let m = l.match(/^(#{1,4})\s+(.*)$/);
    if (m) { const n = m[1].length, id = m[2].toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); if (n >= 2 && n <= 3) toc.push({ n, id, text: m[2] }); out.push(`<h${n} id="${id}">${inline(m[2])}</h${n}>`); i++; continue; }
    if (/^\s*\|/.test(l) && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}/.test(lines[i + 1])) {
      const head = cells(l); i += 2; const rows = []; while (i < lines.length && /^\s*\|/.test(lines[i])) rows.push(cells(lines[i++]));
      out.push(`<div class="tbl-wrap"><table><thead><tr>${head.map(h => `<th>${inline(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${inline(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`); continue;
    }
    if (/^\s*([-*]|\d+\.)\s+/.test(l)) {
      const ordered = /^\s*\d+\./.test(l); const items = [];
      while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) { let t = lines[i].replace(/^\s*([-*]|\d+\.)\s+/, ''); i++; while (i < lines.length && /^\s{2,}\S/.test(lines[i]) && !/^\s*([-*]|\d+\.)\s+/.test(lines[i])) t += ' ' + lines[i++].trim(); items.push(t); }
      out.push(`<${ordered ? 'ol' : 'ul'}>${items.map(t => `<li>${inline(t)}</li>`).join('')}</${ordered ? 'ol' : 'ul'}>`); continue;
    }
    if (!l.trim()) { i++; continue; }
    const para = [l]; i++; while (i < lines.length && lines[i].trim() && !/^(#{1,4}\s|```|\s*\||\s*([-*]|\d+\.)\s+)/.test(lines[i])) para.push(lines[i++]);
    out.push(`<p>${inline(para.join(' '))}</p>`);
  }
  return { html: out.join('\n'), toc };
}
