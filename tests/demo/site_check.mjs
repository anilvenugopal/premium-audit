// Draws every section of the method page under node, with no page, and fails on a script error or a broken value.
// Usage: node site_check.mjs <dist/method-data.json>
// The data is the file site/build.py writes. The case facts are a small stand-in for the list the server gives at /api/cases.
import fs from 'node:fs';
import { METHOD_NAV, setMethodData, renderMethodSection, loadMethod } from '../../tools/demo/static/js/method.js';

const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const cases = [
  { id: 'w1', label: 'W1', kind: 'audit', insured: 'Summit Roofing LLC', location: 'Marietta, GA', line: 'WC', tests: 'A roofing contractor audited in the field.' },
  { id: 'w5', label: 'W5', kind: 'audit', insured: 'Hudson Ridge Builders, Inc.', location: 'White Plains, NY', line: 'GL', tests: 'A general contractor audited for general liability.' },
  { id: 'w24', label: 'W24', kind: 'application', insured: 'Cactus Corner Grocery LLC', location: 'Mesa, AZ', line: 'WC', tests: '' },
];
const failures = [];
const expect = (ok, msg) => { if (!ok) failures.push(msg); };

try { renderMethodSection('overview'); failures.push('a section drew before the data was loaded'); } catch (e) { /* expected */ }
setMethodData({ knowledge: data.knowledge, network: data.network, cases });
expect(typeof loadMethod === 'function', 'loadMethod is exported');
expect(METHOD_NAV.length === 13 && METHOD_NAV.every(([k, t]) => k && t), 'the navigation lists 13 sections');
expect(!METHOD_NAV.some(([k]) => k === 'cases' || k === 'examples'), 'the example sections are gone');
expect(METHOD_NAV[METHOD_NAV.length - 1][0] === 'networks', 'party networks is the last section');

const sizes = {};
for (const [key] of METHOD_NAV) {
  let r;
  try { r = renderMethodSection(key); } catch (e) { failures.push(`${key}: ${e.message}`); continue; }
  const h = r.html; sizes[key] = h.length;
  expect(typeof r.title === 'string' && r.title.length > 3, `${key}: has a title`);
  expect(h.length >= 200, `${key}: the html is only ${h.length} characters`);
  expect(!/undefined|NaN|\[object/.test(h), `${key}: holds undefined, NaN or [object`);
  expect(!/premium-audit-examples|#example-|data-goto|data-view/.test(h), `${key}: links to the examples viewer`);
  expect(!/<h1/.test(h), `${key}: draws its own h1`);
  const opens = (h.match(/<div[\s>]/g) || []).length, closes = (h.match(/<\/div>/g) || []).length;
  expect(opens === closes, `${key}: ${opens} div tags open and ${closes} close`);
  const ids = [...h.matchAll(/<h2 id="([^"]+)"/g)].map(m => m[1]);
  expect(new Set(ids).size === ids.length, `${key}: heading ids repeat`);
  expect(!/<h2>/.test(h), `${key}: a heading has no id`);
  for (const m of h.matchAll(/href="(#[^"]*)"/g)) expect(/^#\/(cases\/[a-z0-9-]+|method\/[a-z]+|docs\/[a-z0-9-]+|cases|docs|method)$/.test(m[1]), `${key}: link ${m[1]} is not a route`);
}
const rules = renderMethodSection('rules').html;
expect(rules.includes('id="mst-GA"') && rules.includes('data-state="GA"') && rules.includes('#/cases/w1'), 'the state map holds a card for Georgia that links to W1');
expect(renderMethodSection('reference').html.includes('Marietta') === false && renderMethodSection('reference').html.includes('#/cases/w5'), 'the reference page lists cases by state, as links');
const nets = renderMethodSection('networks').html;
expect(data.network.clusters.length > 0 && nets.includes('<svg') && nets.includes('#/cases/w'), 'party networks draws its graphs and links its cases');
const all = METHOD_NAV.map(([k]) => renderMethodSection(k).html).join('');
expect(!/Twenty-four|24 cases|24 example/i.test(all), 'no section states a count of cases');
console.log(METHOD_NAV.length, 'sections drawn:', JSON.stringify(sizes), 'problems:', JSON.stringify(failures));
process.exit(failures.length ? 1 : 0);
