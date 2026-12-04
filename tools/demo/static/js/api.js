// The one place the page talks to the server.
export async function api(method, path, body) {
  const r = await fetch(path, { method, headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) });
  const t = await r.text(); let j; try { j = JSON.parse(t); } catch (e) { j = t; }
  if (!r.ok) { const e = new Error((j && (j.error || j.detail)) || t); e.status = r.status; throw e; }
  return j;
}
export const isUpload = id => !!id && id.startsWith('upload');
