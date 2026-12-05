// Small drawing helpers for the engine architecture page: boxes, edges, sequence diagrams and class boxes as inline SVG.
// The shapes take their colours from classes in css/engine_doc.css, which read css/tokens.css, so the figures follow the light and dark themes.
import * as R from './render.js';
const esc = R.esc;

export const DEFS = `<svg class="ed-defs" width="0" height="0" aria-hidden="true"><defs>
<marker id="edA" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" class="ed-ah"/></marker>
<marker id="edO" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M1,1L9,5L1,9" class="ed-ao"/></marker>
<marker id="edI" viewBox="0 0 12 12" refX="11" refY="6" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto-start-reverse"><path d="M1,1L11,6L1,11z" class="ed-ih"/></marker>
<marker id="edC" viewBox="0 0 14 10" refX="1" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="10" orient="auto-start-reverse"><path d="M1,5L7,1L13,5L7,9z" class="ed-ah"/></marker>
</defs></svg>`;

export const LEGEND = {
  kinds: { in: 'Input data', cfg: 'Configuration', code: 'Code', out: 'Output', ext: 'Step after the audit', bad: 'Failure or stop' },
  html(keys) { return `<div class="ed-legend">${keys.map(k => `<span><i class="k-${k}"></i>${esc(this.kinds[k])}</span>`).join('')}</div>`; },
};

export const fig = (num, title, svgBody, w, h, legendKeys = [], extra = '', cls = '') =>
  `<figure class="ed-fig ${cls}"><figcaption><span>Figure ${num}. ${esc(title)}</span><span class="grow"></span><button class="ed-big" data-big type="button">Enlarge</button></figcaption><div class="ed-scroll"><svg class="ed-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(title)}">${svgBody}</svg></div>${legendKeys.length ? LEGEND.html(legendKeys) : ''}${extra}</figure>`;

// text lines centred or left aligned
const lines = (x, y, ls, anchor, cls, step) => ls.map((l, i) => `<text class="${cls}" x="${x}" y="${y + i * step}" text-anchor="${anchor}">${esc(l)}</text>`).join('');

// a labelled box. part: the id the detail panel opens, kind: in, cfg, code, out, ext or bad
export function node(part, x, y, w, h, kind, title, sub = [], o = {}) {
  const attrs = part ? ` data-part="${part}" tabindex="0" role="button" aria-label="${esc(title)}"` : '';
  return `<g class="${part ? 'ed-node ' : ''}k-${kind}"${attrs}><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${o.rx ?? 6}"/>${lines(x + w / 2, y + 17, [title], 'middle', 'ed-t', 0)}${lines(x + w / 2, y + 31, sub, 'middle', 'ed-s', 12.5)}</g>`;
}

// a dashed frame with a tag at its top left corner
export const frame = (x, y, w, h, tag) => `<g><rect class="ed-frame" x="${x}" y="${y}" width="${w}" height="${h}" rx="8"/><text class="ed-ftag" x="${x + 10}" y="${y + 15}">${esc(tag)}</text></g>`;

// a line through points with an arrowhead at the end. label sits at o.at = [x, y]
export function edge(pts, label, o = {}) {
  const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ',' + p[1]).join('');
  const m = o.head === 'none' ? '' : ` marker-end="url(#${o.head || 'edA'})"`, s = o.start ? ` marker-start="url(#${o.start})"` : '';
  const at = o.at || [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2 - 5];
  return `<g><path class="ed-edge${o.dash ? ' dash' : ''}" d="${d}"${m}${s}/>${label ? `<text class="ed-lbl" x="${at[0]}" y="${at[1]}" text-anchor="${o.anchor || 'middle'}">${esc(label)}</text>` : ''}</g>`;
}

export const text = (x, y, s, cls = 'ed-s', anchor = 'start') => `<text class="${cls}" x="${x}" y="${y}" text-anchor="${anchor}">${esc(s)}</text>`;

// a decision diamond
export function diamond(x, y, w, h, title, sub = []) {
  const cx = x + w / 2, cy = y + h / 2;
  return `<g class="k-code"><polygon points="${cx},${y} ${x + w},${cy} ${cx},${y + h} ${x},${cy}"/>${lines(cx, cy - (sub.length ? 2 : -4), [title], 'middle', 'ed-t', 0)}${lines(cx, cy + 11, sub, 'middle', 'ed-s', 12)}</g>`;
}

// a class box in the UML style: name, attributes, operations. Returns {svg, x, y, w, h}
export function uml(x, y, w, name, attrs, ops, kind = 'code', note = '') {
  const lh = 14.5, h1 = note ? 36 : 24, h2 = Math.max(attrs.length, 1) * lh + 8, h3 = Math.max(ops.length, 1) * lh + 8, h = h1 + h2 + h3;
  const ml = (ls, y0) => ls.map((l, i) => `<text class="ed-m" x="${x + 8}" y="${y0 + 12 + i * lh}">${esc(l)}</text>`).join('');
  const svg = `<g class="uml k-${kind}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4"/><rect class="hd" x="${x}" y="${y}" width="${w}" height="${h1}" rx="4"/>`
    + `<text class="ed-t" x="${x + w / 2}" y="${y + 16}" text-anchor="middle">${esc(name)}</text>${note ? `<text class="ed-s" x="${x + w / 2}" y="${y + 29}" text-anchor="middle">${esc(note)}</text>` : ''}`
    + `<line x1="${x}" y1="${y + h1}" x2="${x + w}" y2="${y + h1}"/>${ml(attrs, y + h1)}<line x1="${x}" y1="${y + h1 + h2}" x2="${x + w}" y2="${y + h1 + h2}"/>${ml(ops, y + h1 + h2)}</g>`;
  return { svg, x, y, w, h, cx: x + w / 2, cy: y + h / 2, r: x + w, b: y + h };
}

// a sequence diagram. parts: [{name, sub}], msgs: [{from, to, text, ret, d}], frames: [{a, b, from, to, tag}] with a and b as message numbers from 1.
// Each message is a group with data-step so the page can highlight it.
export function seq({ parts, msgs, frames = [], w = 1000, top = 66, gap = 31 }) {
  const n = parts.length, cw = w / n, X = i => cw * i + cw / 2, Y = i => top + i * gap + 14, h = top + msgs.length * gap + 30;
  let s = '';
  parts.forEach((p, i) => {
    s += `<line class="ed-life" x1="${X(i)}" y1="54" x2="${X(i)}" y2="${h - 8}"/>`;
    s += `<g class="k-${p.kind || 'code'}"><rect x="${X(i) - cw / 2 + 6}" y="6" width="${cw - 12}" height="46" rx="6"/><text class="ed-t" x="${X(i)}" y="23" text-anchor="middle"${p.name.length > 13 ? ' style="font-size:11.5px"' : ''}>${esc(p.name)}</text>${lines(X(i), 37, p.sub ? [p.sub] : [], 'middle', 'ed-s', 0)}</g>`;
  });
  frames.forEach(f => {
    const x1 = X(f.from) - cw / 2 + 10, x2 = X(f.to) + cw / 2 - 10, y1 = Y(f.a - 1) - 17, y2 = Y(f.b - 1) + 12;
    s += `<g><rect class="ed-frame" x="${x1}" y="${y1}" width="${x2 - x1}" height="${y2 - y1}" rx="4"/><text class="ed-ftag" x="${f.anchor === 'start' ? x1 + 6 : x2 - 6}" y="${y1 + 12}" text-anchor="${f.anchor === 'start' ? 'start' : 'end'}">${esc(f.tag)}</text></g>`;
  });
  msgs.forEach((m, i) => {
    const y = Y(i), a = X(m.from), b = X(m.to), lab = `${i + 1}. ${m.text}`;
    if (m.from === m.to) {
      s += `<g class="ed-msg" data-step="${i + 1}"><path class="ed-edge" d="M${a},${y - 6}h30v12h-30" marker-end="url(#edA)"/><text class="ed-lbl" x="${a + 36}" y="${y + 3}">${esc(lab)}</text></g>`;
    } else {
      s += `<g class="ed-msg" data-step="${i + 1}"><path class="ed-edge${m.ret ? ' dash' : ''}" d="M${a},${y}L${b},${y}" marker-end="url(#${m.ret ? 'edO' : 'edA'})"/><text class="ed-lbl" x="${(a + b) / 2}" y="${y - 5}" text-anchor="middle">${esc(lab)}</text><rect x="${Math.min(a, b)}" y="${y - 13}" width="${Math.abs(b - a)}" height="20" fill="transparent"/></g>`;
    }
  });
  return { svg: s, w, h };
}

// the numbered list that goes with a sequence diagram
export const steps = (msgs, id) => `<div class="ed-ctl" data-seq="${id}"><button data-act="prev">Previous step</button><button data-act="next">Next step</button><button data-act="clear">Show all steps</button></div><ol class="ed-steps" data-seq="${id}">${msgs.map((m, i) => `<li data-step="${i + 1}"><span class="n">${i + 1}</span><span class="d">${m.d}</span></li>`).join('')}</ol>`;
