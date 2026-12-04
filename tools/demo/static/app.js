// The first screen of the demonstration: it drives every step of the server and shows each output as it is. The case explorer replaces it.
const $ = s => document.querySelector(s);
let cases = [], cur = null, tab = 'payload', info = null, uploads = [];
async function api(method, path, body) {
  const r = await fetch(path, { method, headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) });
  const t = await r.text(); let j; try { j = JSON.parse(t); } catch (e) { j = t; }
  if (!r.ok) throw new Error((j && j.error) || (j && j.detail) || t);
  return j;
}
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
async function loadList() {
  cases = await api('GET', '/api/cases'); const runs = await api('GET', '/api/runs');
  uploads = Object.values(runs).filter(r => r.source === 'upload');
  $('#list').innerHTML = [...cases.map(c => `<button data-id="${c.id}" class="${c.run ? 'ran' : ''} ${cur === c.id ? 'on' : ''}">${c.label}${c.kind === 'application' ? ' application' : ''} ${esc(c.insured)}<small>${esc(c.location)} ${c.line || ''}</small></button>`),
    ...uploads.map(u => `<button data-id="${u.id}" class="ran ${cur === u.id ? 'on' : ''}">${u.id} ${esc(u.insured || '')}<small>uploaded payload</small></button>`)].join('');
  document.querySelectorAll('nav button').forEach(b => b.onclick = () => select(b.dataset.id));
}
async function select(id) { cur = id; tab = 'payload'; await loadList(); await show(); }
async function show(msg) {
  if (!cur) return; const up = cur.startsWith('upload');
  const c = up ? await api('GET', '/api/runs/' + cur) : await api('GET', '/api/cases/' + cur); const run = up ? c : c.run; const st = run ? run.steps : {};
  const app = c.kind === 'application', sheet = !up && c.has_sheet, revealed = run && run.revealed, art = run ? run.artifacts : [];
  const b = (id, label, en) => `<button id="${id}" ${en ? '' : 'disabled'}>${label}</button>`;
  $('#pane').innerHTML = `<h2>${up ? esc(cur) : esc(c.label)} ${esc(c.insured || '')}</h2><p>${esc(c.tests || '')}</p>
  <div class="steps">${app ? '' : b('audit', 'Run the audit engine', true)}${sheet ? b('hitl', 'Apply the answer sheet', !!st.audit) : (!app && st.audit ? b('hitl', 'Decide review items', false) : '')}
  ${b('mdm', 'Run MDM and party intelligence', app || !!st.audit)}${up ? '' : b('reveal', revealed ? 'Hide the answer key' : 'Reveal the answer key', !!run)}${b('reset', 'Reset this case', !!run)}</div>
  <p class="msg" id="msg">${esc(msg || '')}</p>
  <div class="tabs">${['payload', 'result', 'hitl_result', 'mdm_response', 'party_intelligence', 'key', 'compare audit', 'compare hitl', 'compare mdm'].filter(t => !t.startsWith('key') && !t.startsWith('compare') || revealed).map(t => `<button data-t="${t}" class="${tab === t ? 'on' : ''}">${t.replace('_', ' ')}</button>`).join('')}</div><div id="out"></div>`;
  const act = (id, fn) => { const el = $('#' + id); if (el) el.onclick = async () => { el.disabled = true; try { await fn(); await loadList(); await show(); } catch (e) { await show(e.message); } }; };
  act('audit', () => api('POST', `/api/runs/${cur}/audit`)); act('hitl', () => api('POST', `/api/runs/${cur}/hitl`)); act('mdm', async () => { if (!run) await api('POST', `/api/runs/${cur}/start`); await api('POST', `/api/runs/${cur}/mdm`); });
  act('reveal', () => api('POST', `/api/runs/${cur}/${revealed ? 'hide' : 'reveal'}`)); act('reset', async () => { await api('DELETE', `/api/runs/${cur}`); if (up) cur = null; });
  document.querySelectorAll('.tabs button').forEach(t => t.onclick = () => { tab = t.dataset.t; show(); });
  await out(run, art);
}
async function out(run, art) {
  const el = $('#out'); if (!el) return;
  try {
    if (tab === 'payload') { const j = await api('GET', cur.startsWith('upload') ? `/api/runs/${cur}/payload` : `/api/cases/${cur}/payload`); return el.innerHTML = `<pre>${esc(JSON.stringify(j, null, 1).slice(0, 200000))}</pre>`; }
    if (tab.startsWith('compare')) {
      const j = await api('GET', `/api/runs/${cur}/compare/${tab.split(' ')[1]}`);
      const rows = j.rows || [...(j.open_differences || []).map(t => ({ path: t, accepted: null })), ...(j.accepted_differences || []).map(t => ({ path: t, accepted: 'accepted' }))];
      return el.innerHTML = `<p>${j.open} open, ${j.accepted} accepted</p><table>${rows.map(r => `<tr class="${r.accepted ? 'acc' : 'open'}"><td>${esc(r.path)}</td><td>${esc(JSON.stringify(r.key ?? ''))}</td><td>${esc(JSON.stringify(r.engine ?? ''))}</td><td>${esc(r.accepted || '')}${r.kind ? ' [' + r.kind + ']' : ''}</td></tr>`).join('')}</table>`;
    }
    const j = tab === 'key' ? await api('GET', `/api/runs/${cur}/key`) : await api('GET', `/api/runs/${cur}/output/${tab}`);
    el.innerHTML = `<pre>${esc(JSON.stringify(j, null, 1).slice(0, 200000))}</pre>`;
  } catch (e) { el.innerHTML = `<p>${esc(e.message)}</p>`; }
}
$('#resetall').onclick = async () => { await api('DELETE', '/api/runs'); cur = null; $('#pane').innerHTML = '<p>All runs are reset.</p>'; loadList(); };
$('#up').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { const r = await api('POST', '/api/runs/upload', JSON.parse(await f.text())); await select(r.id); } catch (x) { $('#pane').innerHTML = `<p class="msg">${esc(x.message)}</p>`; } e.target.value = ''; };
loadList();
