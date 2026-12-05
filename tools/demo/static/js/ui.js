// Small pieces every area uses: icons, toasts, the confirmation box, the menu, the jump palette and the stored preferences.
const $ = s => document.querySelector(s);
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const P = {
  list: 'M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01', book: 'M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5v14zM4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5',
  doc: 'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M16 13H8M16 17H8M10 9H8',
  sun: 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
  moon: 'M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z', kbd: 'M4 6h16a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2zM6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10',
  sliders: 'M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0M16 4v4M10 10v4M18 16v4', search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM21 21l-4.3-4.3',
  right: 'M9 18l6-6-6-6', left: 'M15 18l-6-6 6-6', down: 'M6 9l6 6 6-6', check: 'M20 6L9 17l-5-5', lock: 'M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4',
  play: 'M6 4l14 8-14 8z', x: 'M18 6L6 18M6 6l12 12', info: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 16v-4M12 8h.01',
  ext: 'M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6M15 3h6v6M10 14L21 3', panel: 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM9 3v18',
  alert: 'M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01', arrow: 'M5 12h14M12 5l7 7-7 7',
  help: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM9.1 9.2a3 3 0 0 1 5.8 1c0 2-2.9 2.6-2.9 4.3M12 17.5h.01',
  folder: 'M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
  rules: 'M9 11l3 3L22 4M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11',
  table: 'M3 5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM3 10h18M3 15h18M9 3v18',
  refresh: 'M21 12a9 9 0 1 1-3-6.7L21 8M21 3v5h-5', upload: 'M12 16V4M7 9l5-5 5 5M4 20h16', trash: 'M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3'
};
export const ico = (n, c = '') => `<svg class="i ${c}" viewBox="0 0 24 24" aria-hidden="true"><path d="${P[n] || P.info}"/></svg>`;

// stored preferences. The page works without storage.
export const pref = (k, d) => { try { const v = localStorage.getItem('pa-' + k); return v === null ? d : v; } catch (e) { return d; } };
export const setPref = (k, v) => { try { localStorage.setItem('pa-' + k, v); } catch (e) { /* storage is optional */ } };
export function applyMode(m) { if (typeof document.documentElement === 'object') document.documentElement.dataset.mode = m; setPref('mode', m); }
export const initialMode = () => pref('mode', (typeof matchMedia === 'function' && matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light');

// toasts
let toasts = [], tid = 0;
export function toast(msg, tone = '') {
  const id = ++tid; toasts.push({ id, msg, tone }); paintToasts();
  setTimeout(() => { toasts = toasts.filter(t => t.id !== id); paintToasts(); }, tone === 'danger' ? 7000 : 3600);
}
const paintToasts = () => { const el = $('#toasts'); if (el) el.innerHTML = toasts.map(t => `<div class="toast ${t.tone}" role="status">${esc(t.msg)}</div>`).join(''); };

// overlays: one at a time
export const closeOverlay = () => { const o = $('#overlay'); if (o) o.innerHTML = ''; };
let onConfirm = null;
export function modal({ title, text, html, label = 'OK', danger = false, cancel = true }, fn) {
  onConfirm = fn || null;
  $('#overlay').innerHTML = `<div class="ovl" data-act="scrim"><div class="modal" role="dialog" aria-modal="true" aria-label="${esc(title)}"><h3>${esc(title)}</h3><div class="mb">${html || `<p>${esc(text)}</p>`}</div><footer>${cancel ? '<button class="btn" data-act="cancel">Cancel</button>' : ''}<button class="btn ${danger ? 'danger' : 'primary'}" data-act="confirm">${esc(label)}</button></footer></div></div>`;
  const b = $('[data-act="confirm"]'); if (b && b.focus) b.focus();
}
export function takeConfirm() { const f = onConfirm; onConfirm = null; return f; }

export function openMenu(anchor, items) {
  const b = anchor.getBoundingClientRect(), w = typeof innerWidth === 'number' ? innerWidth : 1200;
  $('#overlay').innerHTML = `<div class="ovl clear" data-act="scrim"><div class="menu" role="menu" style="top:${Math.round(b.bottom + 6)}px;right:${Math.max(8, Math.round(w - b.right))}px">${items.map(i => i.hr ? '<hr>' : `<button role="menuitem" class="${i.danger ? 'danger' : ''}" data-act="${i.act}">${ico(i.icon || 'check')} ${esc(i.label)}</button>`).join('')}</div></div>`;
}

// the jump palette. items: [group, label, hash, hint, disabled]
export function openPalette(items, go) {
  let sel = 0, list = items;
  const paint = () => {
    let last = '';
    $('#plist').innerHTML = list.slice(0, 50).map((it, i) => { const h = it[0] !== last ? `<li class="ph">${esc(it[0])}</li>` : ''; last = it[0]; return `${h}<li data-i="${i}" class="${i === sel ? 'sel' : ''} ${it[4] ? 'off' : ''}">${esc(it[1])}<small>${esc(it[3] || '')}</small></li>`; }).join('') || '<li class="ph">No match</li>';
  };
  $('#overlay').innerHTML = `<div class="ovl" data-act="scrim"><div class="palette" role="dialog" aria-label="Jump to"><input id="pin" placeholder="Jump to a case, step or page" autocomplete="off" aria-label="Jump to"><ul id="plist"></ul><div class="foot"><span><kbd>Up</kbd> <kbd>Down</kbd> to move</span><span><kbd>Enter</kbd> to open</span><span><kbd>Esc</kbd> to close</span></div></div></div>`;
  const inp = $('#pin'); if (inp.focus) inp.focus(); paint();
  const pick = i => { const it = list[i]; if (!it) return; if (it[4]) return toast('That step opens after the steps before it have run.'); closeOverlay(); go(it[2]); };
  inp.oninput = () => { const q = (inp.value || '').toLowerCase(); list = items.filter(i => (i[1] + ' ' + i[0]).toLowerCase().includes(q)); sel = 0; paint(); };
  inp.onkeydown = e => {
    if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, Math.min(list.length, 50) - 1); paint(); e.preventDefault(); }
    else if (e.key === 'ArrowUp') { sel = Math.max(0, sel - 1); paint(); e.preventDefault(); }
    else if (e.key === 'Enter') pick(sel);
  };
  $('#plist').onclick = e => { const li = e.target.closest && e.target.closest('li[data-i]'); if (li) pick(+li.dataset.i); };
  return { pick, items: () => list };
}
