// The case explorer's renderers. Each one turns JSON into an HTML string and touches no page. The tree shows every value of a payload.
// The functions here are tested in node against every payload and result of the library.
// the mark on a link that opens in a new tab
export const EXT = '<svg class="i ext" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6M15 3h6v6M10 14L21 3"/></svg>';
const SPARK = '<svg class="spark" viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0.8l1.55 4.4 4.45 1.6-4.45 1.6L8 12.8 6.45 8.4 2 6.8l4.45-1.6z"/><path fill="currentColor" d="M13.2 10.4l.6 1.7 1.7.6-1.7.6-.6 1.7-.6-1.7-1.7-.6 1.7-.6z"/></svg>';
const SPARK_HOLLOW = '<svg class="spark hollow" viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round" d="M8 0.8l1.55 4.4 4.45 1.6-4.45 1.6L8 12.8 6.45 8.4 2 6.8l4.45-1.6z"/><path fill="none" stroke="currentColor" stroke-width="1" stroke-linejoin="round" d="M13.2 10.4l.6 1.7 1.7.6-1.7.6-.6 1.7-.6-1.7-1.7-.6 1.7-.6z"/></svg>';
const SYS = '<svg class="sysi" viewBox="0 0 14 14" aria-hidden="true"><ellipse cx="7" cy="3.2" rx="5" ry="2" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M2 3.2v7.6c0 1.1 2.2 2 5 2s5-.9 5-2V3.2M2 7c0 1.1 2.2 2 5 2s5-.9 5-2" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>';
const CHEV = '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
const FINDINGS = {F1:'Exposure differs from estimate',F2:'Unreconciled payroll or sales',F3:'Wrong classification',F4:'Unsupported split or exception class',F5:'Uninsured subcontractor',F6:'Independent contractor',F7:'Officer or owner error',F8:'Pay component error',F9:'Leased or temporary labor',F10:'Unlisted state or federal exposure',F11:'Unlisted entity',F12:'General liability basis error'};
const OUTCOMES = {complete_additional_premium:'Additional premium',complete_return_premium:'Return premium',complete_no_material_change:'No material change',complete_auditor_review:'Auditor review needed',incomplete_records_requested:'Records requested',non_compliant:'Non-compliant',complete_zero_exposure:'No exposure, minimum premium'};
const FLAGS = {coverage_gap:'Coverage gap',refer_underwriting:'Refer to underwriting',refer_fraud:'Refer for fraud review'};
const SOURCE_CLASS = {document:'Document',policy_system:'Policy system',billing_system:'Billing system',underwriting_system:'Underwriting system',claims_system:'Claims system',audit_workflow:'Audit workflow log',reference_data:'Reference data',external:'External',derived:'Derived by the system'};
const DOC_TYPES = {"wc_information_page":"Information page","gl_declarations":"GL declarations","endorsement":"Endorsement","cancellation_notice":"Cancellation notice","audit_request":"Audit request","premium_estimate":"Premium estimate","prior_audit_report":"Prior audit report","audit_activity_log":"Audit activity log","voluntary_audit_form":"Insured payroll report","payroll_register":"Payroll record","time_and_overtime_record":"Time record","tip_report":"Tip report","irs_941":"Form 941","irs_941x":"Form 941-X","irs_940":"Form 940","irs_w2":"Form W-2","irs_w3":"Form W-3","irs_1096":"Form 1096","irs_1099_nec":"Form 1099-NEC","irs_1099_misc":"Form 1099-MISC","irs_w9":"Form W-9","state_ui_wage_report":"State wage report","state_fund_report":"State fund report","tax_return_business":"Business tax return","sales_record":"Sales record","financial_statement":"Financial statement","general_ledger":"General ledger","job_cost_report":"Job cost report","bank_statement":"Bank statement","subcontract_agreement":"Subcontract","staffing_invoice":"Staffing invoice or agreement","service_agreement":"Service agreement","independent_contractor_agreement":"Contractor agreement","apprentice_agreement":"Apprentice agreement","lease_agreement":"Lease","subcontractor_invoice":"Subcontractor invoice","supplier_invoice":"Supplier invoice","settlement_statement":"Settlement statement","certificate_of_insurance":"Certificate of insurance","coverage_exemption":"Exemption","officer_record":"Officer record","business_registration":"State registration","license_record":"Contractor licence","business_license":"Business licence","carrier_registration":"Carrier registration","job_description":"Job description","jobsite_records":"Job or location list","travel_records":"Mileage log","fuel_tax_return":"Fuel tax return","certified_payroll":"Certified payroll","first_report_of_injury":"Report of injury","correspondence":"Correspondence","return_receipt":"Return receipt","portal_entry":"Portal entry","blank_page":"Blank page","other":"Other"};

export const fmtMoney = v => (v<0?'-':'') + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
export const human = k => { const s = String(k).replace(/_/g,' '); return s.charAt(0).toUpperCase() + s.slice(1); };
export const docTypeLabel = t => DOC_TYPES[t] || human(t);
// a link to the rows a rule read: the table, filtered by the row's key
export const dataHref = p => '#/data/' + encodeURIComponent(p.table) + (p.key && !Array.isArray(p.key) && Object.keys(p.key).length ? '?' + new URLSearchParams(p.key) : '');
export const isEnv = o => o && typeof o === 'object' && !Array.isArray(o) && 'status' in o && 'value' in o;
let current = null, registry = [], DEFS = {payload: {}, result: {}, rules_reading: {}, rule_titles: {}};

function showValue(env){
  const v = env.value;
  if (v === null || v === undefined) return '';
  if (typeof v === 'number') return Number.isInteger(v) && Math.abs(v) < 10000 && !String(env.raw||'').includes('.') ? String(v) : fmtMoney(v);
  if (typeof v === 'boolean') return v ? 'Yes' : 'No';
  return String(v);
}
// a value may be a plain label or an envelope with status, raw, value, confidence and source
export const val = x => (x && typeof x === 'object' && 'value' in x) ? x.value : x;
const cellv = (x, label, path) => (x && typeof x === 'object' && 'status' in x) ? box(x, label, path) : esc(x == null ? '\u2014' : String(x));

function box(env, label, path){
  const id = registry.push({env, label, path}) - 1;
  if (!env || env.status !== 'stated'){
    const st = env ? env.status.replace(/_/g,' ') : 'not supplied';
    return `<button class="box empty" data-r="${id}" aria-label="${esc(label)}: ${esc(st)}">${esc(st)}</button>`;
  }
  const dec = decided(env), ai = (env.source && env.source.source_class === 'document') || dec;
  const mark = dec ? SPARK_HOLLOW : ai ? SPARK : (env.source && env.source.source_class !== 'derived' ? SYS : '');
  return `<button class="box${ai?' ai':''}${dec?' decided':''}" data-r="${id}" aria-label="${esc(label)}${dec?', extracted from a document and decided by an auditor':ai?', extracted from a document':''}"><span class="v">${esc(showValue(env))}</span><span class="mark">${mark}</span></button>`;
}
function fld(label, env, path){ return `<div class="fld"><label>${esc(label)}${infoButton(path)}</label>${box(env,label,path)}</div>`; }
function part(n, title, inner, note){ return `<section class="part"><div class="part-h"><span class="n">Part ${n}</span><span>${esc(title)}</span></div>${note?`<p class="part-note">${esc(note)}</p>`:''}${inner}</section>`; }
function table(cols, rows){ return `<div class="tbl-wrap"><table><thead><tr>${cols.map(c=>`<th class="${c.num?'num':''}">${esc(c.t)}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`; }
function fieldName(path){ const parts = path.replace(/\[[^\]]*\]/g,'').split('.'); const last = parts[parts.length-1]; const parent = parts.length>1 ? parts[parts.length-2] : ''; return human(last) + (parent && !['policy','records','billing'].includes(parent) ? ', ' + human(parent).toLowerCase() : ''); }
function docName(id){ const d = current.docs[id]; return d ? d.file : id; }

export function renderPayload(){
  const c = current, p = c.payload, pol = p.policy;
  registry = [];
  const h = p.header;
  let n = 0, html = '';
  html += `<div class="legend"><span>${SPARK} Extracted from a document. Select to see the source</span><span>${SPARK_HOLLOW} Decided by an auditor after extraction</span><span>${SYS} From an internal system</span><span><span class="box empty" style="width:auto;min-height:0;padding:1px 8px;cursor:default">not stated</span> Looked for and not found</span></div>`;
  html += `<div class="sheet"><div class="form-head"><div><h2>${esc(c.insured)}</h2><div class="meta">${esc(c.city)}. ${h.line==='GL'?'General liability':"Workers' compensation"}, ${esc(h.audit_type)} audit, ${esc(h.stage)} stage</div></div><div class="form-id">${esc(h.audit_id)}<br>Policy ${esc(h.policy_number)}<br>Format ${esc(h.format_version)}</div></div>`;
  // Part 1 policy
  let g = '<div class="grid">';
  pol.named_insureds.forEach((ni,i)=>{ g += fld(`Named insured ${i+1}`, ni.name, `policy.named_insureds[${i}].name`) + fld('Employer number', ni.fein, `policy.named_insureds[${i}].fein`); });
  g += fld('Effective date', pol.period.effective_date, 'policy.period.effective_date') + fld('Expiration date', pol.period.expiration_date, 'policy.period.expiration_date');
  g += fld('Cancelled', pol.cancellation.is_cancelled, 'policy.cancellation.is_cancelled');
  if (pol.cancellation.date) g += fld('Cancellation date', pol.cancellation.date, 'policy.cancellation.date');
  g += fld('Rating plan', pol.rating_plan, 'policy.rating_plan');
  pol.states_3a.forEach((s,i)=> g += fld(`Item 3A state ${i+1}`, s, `policy.states_3a[${i}]`));
  g += fld('Item 3C', pol.states_3c.rule, 'policy.states_3c.rule');
  (pol.stop_gap_states||[]).forEach((s,i)=> g += fld('Stop gap state', s, `policy.stop_gap_states[${i}]`));
  (pol.rating_factors||[]).forEach((r,i)=>{ if (r.experience_mod) g += fld(`Experience modification, ${r.state.value}`, r.experience_mod, `policy.rating_factors[${i}].experience_mod`); });
  g += fld('Deposit premium', p.billing.deposit_premium, 'billing.deposit_premium') + '</div>';
  const est = pol.estimated_exposure.map((e,i)=>`<tr><td>${box(e.state,'State',`policy.estimated_exposure[${i}].state`)}</td><td>${box(e.class_code,'Class',`policy.estimated_exposure[${i}].class_code`)}</td><td>${box(e.basis,'Basis',`policy.estimated_exposure[${i}].basis`)}</td><td>${box(e.amount,'Estimated exposure',`policy.estimated_exposure[${i}].amount`)}</td><td>${box(e.rate,'Rate',`policy.estimated_exposure[${i}].rate`)}</td></tr>`);
  g += `<div class="lbl" style="margin-top:14px">Estimated exposure</div>` + table([{t:'State'},{t:'Class'},{t:'Basis'},{t:'Estimate'},{t:'Rate'}], est);
  if (pol.endorsements && pol.endorsements.length){
    g += `<div class="lbl" style="margin-top:14px">Endorsements</div>` + table([{t:'Form'},{t:'Effective'},{t:'Detail'}], pol.endorsements.map((e,i)=>`<tr><td>${box(e.form_number,'Form',`policy.endorsements[${i}].form_number`)}</td><td>${box(e.effective_date,'Effective',`policy.endorsements[${i}].effective_date`)}</td><td>${box(e.detail,'Detail',`policy.endorsements[${i}].detail`)}</td></tr>`));
  }
  if (p.billing.interim_adjustments && p.billing.interim_adjustments.length){
    g += `<div class="lbl" style="margin-top:14px">Interim billing</div>` + table([{t:'From'},{t:'To'},{t:'Billed'}], p.billing.interim_adjustments.map((a,i)=>`<tr><td>${box(a.period_start,'From',`billing.interim_adjustments[${i}].period_start`)}</td><td>${box(a.period_end,'To',`billing.interim_adjustments[${i}].period_end`)}</td><td>${box(a.amount,'Billed',`billing.interim_adjustments[${i}].amount`)}</td></tr>`));
  }
  html += part(++n, 'Policy and billing', g, 'From the policy and billing systems');
  // Part 2 records
  const rec = p.records;
  let r = '<div class="grid">' + fld('Operations described in the records', rec.operations_description, 'records.operations_description');
  rec.entities_in_records.forEach((e,i)=>{ r += fld(`Employer found in records, ${e.entity_id}`, e.name, `records.entities_in_records[${i}].name`) + fld('Employer number', e.fein, `records.entities_in_records[${i}].fein`); });
  r += '</div>';
  r += `<div class="lbl" style="margin-top:14px">Records received</div>` + table([{t:'Document'},{t:'Record type'},{t:'Legibility'},{t:'From'},{t:'To'},{t:'Relation'}], rec.received.map((d,i)=>{
      const rel = (d.relations||[]).map(x=>`<span class="tag rel">${esc(human(x.relation))} ${esc(x.document_id)}</span>`).join(' ');
      return `<tr><td><span style="font-family:var(--mono);font-size:12.5px">${esc(d.document_id)}</span> ${esc(docName(d.document_id))}</td><td>${esc(DOC_TYPES[d.record_type]||human(d.record_type))}</td><td>${box(d.legibility,'Legibility',`records.received[${i}].legibility`)}</td><td>${cellv(d.period_start,'Record from',`records.received[${i}].period_start`)}</td><td>${cellv(d.period_end,'Record to',`records.received[${i}].period_end`)}</td><td>${rel||'<span class="muted">None</span>'}</td></tr>`; }));
  html += part(++n, 'Records received', r);
  // Part 3 sources
  if (p.sources.payroll.length){
    const sp = p.sources.payroll.map((s,i)=>`<tr><td>${esc(human(s.source_type))}</td><td>${esc(s.entity_id)}</td><td>${esc(s.period || (s.period_start?s.period_start.value+' to '+s.period_end.value:''))}${s.state?' '+esc(s.state.value):''}</td><td style="min-width:150px">${box(s.amount,'Amount',`sources.payroll[${i}].amount`)}</td></tr>`);
    html += part(++n, 'Payroll by independent source', table([{t:'Source'},{t:'Entity'},{t:'Period'},{t:'Amount'}], sp), 'Each figure as printed on its source. The result reconciles them');
  }
  if (p.gl){
    let gl = table([{t:'State'},{t:'Class'},{t:'Basis'},{t:'Reported amount'}], p.gl.basis_amounts.map((b,i)=>`<tr><td>${box(b.state,'State',`gl.basis_amounts[${i}].state`)}</td><td>${box(b.class_code,'Class',`gl.basis_amounts[${i}].class_code`)}</td><td>${box(b.basis,'Basis',`gl.basis_amounts[${i}].basis`)}</td><td>${box(b.amount,'Reported amount',`gl.basis_amounts[${i}].amount`)}</td></tr>`));
    if (p.gl.subcontract_cost.length) gl += table([{t:'Subcontractor'},{t:'Cost in period'},{t:'General liability in force'}], p.gl.subcontract_cost.map((s,i)=>`<tr><td>${esc(s.sub_id)} ${esc((p.subcontractors.find(x=>x.sub_id===s.sub_id)||{}).legal_name?.value||'')}</td><td>${box(s.amount,'Cost',`gl.subcontract_cost[${i}].amount`)}</td><td>${box(s.insured_for_gl,'General liability in force',`gl.subcontract_cost[${i}].insured_for_gl`)}</td></tr>`));
    html += part(++n, 'General liability bases', gl);
  }
  // Part workers
  if (p.workers.length){
    const rows = p.workers.map((w,i)=>{
      const tot = {}; w.pay_components.forEach(c=>{ const k=val(c.component); tot[k]=(tot[k]||0)+(c.amount.value||0); });
      const gross = Object.values(tot).reduce((a,b)=>a+b,0);
      const cls = w.class_assignments.map(c=>val(c.class_code)).filter(Boolean).join(', ');
      const comps = w.pay_components.map((c,j)=>`<tr><td>${esc(c.period)}</td><td>${cellv(c.component,'Component',`workers[${w.worker_id}].pay_components[${j}].component`)}</td><td>${cellv(c.class_code,'Class',`workers[${w.worker_id}].pay_components[${j}].class_code`)}</td><td>${cellv(c.period_start,'From',`workers[${w.worker_id}].pay_components[${j}].period_start`)}</td><td>${cellv(c.period_end,'To',`workers[${w.worker_id}].pay_components[${j}].period_end`)}</td><td>${box(c.amount,'Amount',`workers[${w.worker_id}].pay_components[${j}].amount`)}</td></tr>`).join('');
      const extra = ['exception_support','division_support'].filter(k=>w[k]).map(k=>`<div class="lbl" style="margin-top:10px">${human(k)}</div><div class="grid">${Object.entries(w[k]).map(([kk,vv])=>fld(human(kk), vv, `workers[${w.worker_id}].${k}.${kk}`)).join('')}</div>`).join('');
      return `<tr><td><button class="row-btn" aria-expanded="false" data-row="w${i}" aria-label="Show pay components">${CHEV}</button></td><td style="min-width:170px">${box(w.name,'Name',`workers[${w.worker_id}].name`)}</td><td>${box(w.worker_type,'Worker type',`workers[${w.worker_id}].worker_type`)}</td><td>${box(w.title,'Title',`workers[${w.worker_id}].title`)}</td><td><span style="font-family:var(--mono)">${esc(cls)}</span></td><td class="num" style="font-family:var(--mono)">${fmtMoney(gross)}</td></tr>
      <tr class="detail" id="w${i}" hidden><td colspan="6">${extra}<div class="tbl-wrap"><table><thead><tr><th>Quarter</th><th>Component</th><th>Class</th><th>From</th><th>To</th><th>Amount</th></tr></thead><tbody>${comps}</tbody></table></div></td></tr>`;
    });
    html += part(++n, `Workers (${p.workers.length})`, table([{t:''},{t:'Name'},{t:'Type'},{t:'Title'},{t:'Class on record'},{t:'Pay in records',num:true}], rows), 'Open a worker to see each pay component and its source');
  }
  if (p.officers.length){
    html += part(++n, 'Officers', table([{t:'Worker'},{t:'Title'},{t:'Entity type'},{t:'State'},{t:'Election'}], p.officers.map((o,i)=>`<tr><td>${esc(o.worker_id)}</td><td>${box(o.title,'Title',`officers[${i}].title`)}</td><td>${box(o.entity_type,'Entity type',`officers[${i}].entity_type`)}</td><td>${box(o.state,'State',`officers[${i}].state`)}</td><td>${box(o.election,'Election',`officers[${i}].election`)}</td></tr>`)));
  }
  if (p.subcontractors.length){
    const s = p.subcontractors.map((sc,i)=>{
      const cov = sc.coverage.length ? table([{t:'Coverage'},{t:'Insured named on certificate'},{t:'From'},{t:'To'}], sc.coverage.map((c,j)=>`<tr><td>${box(c.coverage_type,'Coverage',`subcontractors[${sc.sub_id}].coverage[${j}].coverage_type`)}</td><td>${box(c.insured_name_on_certificate,'Insured on certificate',`subcontractors[${sc.sub_id}].coverage[${j}].insured_name_on_certificate`)}</td><td>${box(c.effective_date,'From',`subcontractors[${sc.sub_id}].coverage[${j}].effective_date`)}</td><td>${box(c.expiration_date,'To',`subcontractors[${sc.sub_id}].coverage[${j}].expiration_date`)}</td></tr>`)) : '<p class="muted" style="margin:6px 0 0">No certificate among the records received</p>';
      const pay = table([{t:'Paid'},{t:'Amount'},{t:'Work from'},{t:'Memo'}], sc.payments.map((pm,j)=>`<tr><td>${box(pm.payment_date,'Paid',`subcontractors[${sc.sub_id}].payments[${j}].payment_date`)}</td><td>${box(pm.amount,'Amount',`subcontractors[${sc.sub_id}].payments[${j}].amount`)}</td><td>${box(pm.work_start,'Work from',`subcontractors[${sc.sub_id}].payments[${j}].work_start`)}</td><td>${box(pm.invoice_ref,'Memo',`subcontractors[${sc.sub_id}].payments[${j}].invoice_ref`)}</td></tr>`));
      return `<div class="sub-card"><h4>${esc(sc.sub_id)}. ${esc(sc.legal_name.value||'')}</h4><div class="grid">${fld('Legal name',sc.legal_name,`subcontractors[${sc.sub_id}].legal_name`)}${fld('Subcontract type',sc.subcontract_type,`subcontractors[${sc.sub_id}].subcontract_type`)}</div>${cov}${pay}</div>`;
    }).join('');
    html += part(++n, 'Subcontractors', s);
  }
  if (p.payees_1099.length){
    html += part(++n, 'Payees on Form 1099', table([{t:'Name'},{t:'Paid'},{t:'Own coverage'},{t:'Written contract'},{t:'Own business'},{t:'Works like an employee'}], p.payees_1099.map((x,i)=>`<tr><td style="min-width:160px">${box(x.name,'Name',`payees_1099[${x.payee_id}].name`)}</td><td>${box(x.amount,'Paid',`payees_1099[${x.payee_id}].amount`)}</td><td>${box(x.own_coverage,'Own coverage',`payees_1099[${x.payee_id}].own_coverage`)}</td><td>${box(x.written_contract,'Written contract',`payees_1099[${x.payee_id}].written_contract`)}</td><td>${box(x.own_business_registration,'Own business',`payees_1099[${x.payee_id}].own_business_registration`)}</td><td>${box(x.works_like_employee,'Works like an employee',`payees_1099[${x.payee_id}].works_like_employee`)}</td></tr>`)));
  }
  if (p.claims.length){
    html += part(++n, 'Claims', table([{t:'Claim'},{t:'Date of loss'},{t:'Claimant'},{t:'Occupation'},{t:'State'}], p.claims.map((cl,i)=>`<tr><td style="font-family:var(--mono)">${esc(cl.claim_id)}</td><td>${box(cl.date_of_loss,'Date of loss',`claims[${i}].date_of_loss`)}</td><td>${box(cl.claimant_name,'Claimant',`claims[${i}].claimant_name`)}</td><td>${box(cl.occupation,'Occupation',`claims[${i}].occupation`)}</td><td>${box(cl.accident_state,'State',`claims[${i}].accident_state`)}</td></tr>`)), 'From the claims system');
  }
  const shown = new Set(['header','policy','billing','records','sources','gl','workers','officers','subcontractors','payees_1099','claims']);
  const more = Object.entries(p).filter(([k, v]) => !shown.has(k) && (Array.isArray(v) ? v.length : v && typeof v === 'object' ? Object.keys(v).length : false));
  if (more.length) html += `<p class="muted" style="margin:18px 0 0;font-size:13px">Sections that the form does not lay out are in the All fields view: ${more.map(([k, v]) => esc(k) + (Array.isArray(v) ? ' (' + v.length + ')' : '')).join(', ')}.</p>`;
  html += '</div>';
  return html;
}

// The walk from the premium on the estimate to the premium on the records, one bar for each step of the engine's reconciliation. The steps are read from the result and the bars are drawn on one scale. A step that is a finding opens that finding when it is clicked.
const signed = v => (v >= 0 ? '+' : '-') + fmtMoney(Math.abs(v));
function walkScale(totals){
  const hi0 = Math.max(...totals), lo0 = Math.min(...totals);
  const span = Math.max(hi0 - lo0, Math.abs(hi0) * 0.02, 1), mag = Math.pow(10, Math.floor(Math.log10(span)));
  const lo = Math.max(0, Math.floor((lo0 - span * 0.35) / mag) * mag), hi = hi0 + span * 0.05;
  return { lo, hi, at: v => (v - lo) / (hi - lo) * 100 };
}
function walkTarget(r, s){
  let i = r.findings.findIndex(x => x.instance_id === s.ref);
  if (i < 0){ const all = r.findings.map((x, k) => [x, k]).filter(([x]) => x.finding_id === s.ref); if (all.length === 1) i = all[0][1]; }
  return i;
}
export function premiumWalk(r){
  const rc = r.premium && r.premium.reconciliation; if (!rc || !rc.steps || !rc.steps.length) return '';
  const start = rc.estimated_premium, end = rc.final_premium;
  const sc = walkScale([start, ...rc.steps.map(s => s.running_total)]);
  const track = (a, b, cls) => `<span class="wf-track" aria-hidden="true"><span class="wf-bar ${cls}" style="left:${sc.at(Math.min(a, b)).toFixed(2)}%;width:${Math.max(Math.abs(sc.at(b) - sc.at(a)), 0.7).toFixed(2)}%"></span></span>`;
  const rows = [`<li><div class="wf-row tot"><span class="wf-lab"><b>Premium on the estimate</b><span>The estimated exposure, priced with this audit's rates</span></span>${track(sc.lo, start, 'is')}<span class="wf-num"><b>${fmtMoney(start)}</b></span></div></li>`];
  let prev = start;
  for (const s of rc.steps){
    const isF = s.kind === 'finding', fid = isF ? String(s.ref).split('-')[0] : '', k = isF ? walkTarget(r, s) : -1, x = k >= 0 ? r.findings[k] : null;
    const name = isF ? (FINDINGS[fid] || human(s.ref)) : human(s.ref);
    const where = x ? [x.class_code ? 'class ' + x.class_code : '', x.state || ''].filter(Boolean).join(', ') : '';
    // Two descriptions begin with "Carrier rule:", which names the audience. The page drops that lead.
    const why = String(s.description || '').replace(/^Carrier rule:\s*/, ''), why1 = why.charAt(0).toUpperCase() + why.slice(1);
    const lab = `<span class="wf-lab"><b>${isF ? `<i class="fid">${esc(String(s.ref))}</i> ` : ''}${esc(name)}${where ? ` <small>${esc(where)}</small>` : ''}</b><span>${esc(why1)}</span></span>`;
    const body = `${lab}${track(prev, s.running_total, s.amount >= 0 ? 'up' : 'dn')}<span class="wf-num ${s.amount >= 0 ? 'up' : 'dn'}"><b>${signed(s.amount)}</b><span>${fmtMoney(s.running_total)}</span></span>`;
    rows.push(k >= 0 ? `<li><button type="button" class="wf-row go" data-go="f${k}" title="Open this finding">${body}</button></li>` : `<li><div class="wf-row">${body}</div></li>`);
    prev = s.running_total;
  }
  rows.push(`<li><div class="wf-row tot"><span class="wf-lab"><b>Premium on the records</b><span>After every step above</span></span>${track(sc.lo, end, 'au')}<span class="wf-num"><b>${fmtMoney(end)}</b></span></div></li>`);
  const dep = r.premium.deposit, redo = Math.abs(start - dep) > 0.005;
  const note = (sc.lo > 0 ? `The scale starts at ${sc.lo.toLocaleString('en-US')}, so the steps can be seen. ` : '') + (redo ? `The policy records show a deposit of ${fmtMoney(dep)}. The audit prices the estimate again and gets ${fmtMoney(start)}, so the bars start from that figure. The amount due above is the final premium less the deposit and the interim billing.` : '');
  return `<div class="panel wf-panel"><h3>How the premium moved</h3><p class="wf-intro">Each step is one finding or charge, applied in turn through the premium steps. Each bar starts where the one above it ended. A red bar adds premium and a green bar takes premium off. Select a finding to open it.</p>
    <div class="bar-key"><span><i style="border:1.5px solid var(--ink-3)"></i>Premium on the estimate</span><span><i style="background:var(--up)"></i>Adds premium</span><span><i style="background:var(--down)"></i>Takes premium off</span><span><i style="background:var(--ink)"></i>Premium on the records</span></div>
    <ol class="wf">${rows.join('')}</ol>${note ? `<p class="wf-note">${esc(note)}</p>` : ''}</div>`;
}

export function renderResult(){
  const c = current, r = c.result, pr = r.premium;
  registry = [];
  const adj = pr.adjustment, code = r.outcome.code;
  // The headline amount follows the outcome. A difference within tolerance is not billed, and records still due hold premium at the deposit.
  const neutral = code === 'complete_no_material_change' || code === 'incomplete_records_requested';
  const dir = neutral ? '' : (adj > 0.005 ? 'up' : (adj < -0.005 ? 'down' : ''));
  const adjLabel = code === 'complete_no_material_change' ? 'Difference within tolerance, not billed' : code === 'incomplete_records_requested' ? 'Premium held at the deposit until records arrive' : code === 'non_compliant' ? 'Noncompliance charge due' : (adj > 0.005 ? 'Additional premium due' : adj < -0.005 ? 'Return premium' : 'Adjustment');
  let html = `<section class="verdict"><div><div class="oc">${esc(OUTCOMES[r.outcome.code]||r.outcome.code)}${ruleBtn('OUT-DECISION', 'data-outcome="1"')}</div><div class="rc">${esc(r.outcome.reason_code)}</div>
    ${r.flags.length?`<div class="flags">${r.flags.map(f=>`<span class="flag" title="${esc(f.reason)}">${esc(FLAGS[f.flag]||f.flag)}</span>`).join('')}</div>`:''}</div>
    <div><div class="adj-l">${adjLabel}</div><div class="adj ${dir}">${fmtMoney(Math.abs(adj))}</div>
    <div class="money"><div><b>${fmtMoney(pr.final_premium)}</b><span>Final premium</span></div><div><b>${fmtMoney(pr.standard_premium)}</b><span>Standard premium</span></div><div><b>${fmtMoney(pr.deposit)}</b><span>Deposit</span></div><div><b>${fmtMoney(pr.interim_billed)}</b><span>Interim billing</span></div></div></div></section>`;
  if (r.lifecycle && r.lifecycle.revised_from_run_id){
    html += `<div class="life"><span>This revision replaces run <b style="font-family:var(--mono)">${esc(r.lifecycle.revised_from_run_id)}</b>. Dispute ${esc(r.lifecycle.dispute_status)}. ${esc(r.lifecycle.close_reason||'')}</span></div>`;
  } else if (c.key === 'w19-first'){
    html += `<div class="life"><span>The insured disputed this audit. The revision replaces it.</span></div>`;
  }
  if (r.outcome.review_items.length){
    html += `<div class="panel" style="margin-top:18px"><h3>For review</h3>${r.outcome.review_items.map(i=>`<p style="margin:6px 0">${esc(i.text)} <span class="tag">${esc(human(i.who_confirms))}</span>${ruleBtn(ruleOfItem(i.item_id))}</p>`).join('')}</div>`;
  }
  html += premiumWalk(r);
  // findings
  let f = r.findings.length ? r.findings.map((x,i)=>{
    const d = x.direction, ex = x.exposure_change, pc = x.premium_change;
    const cites = x.cited_facts.map(cf=>{ const id = registry.push({env:{status:'stated',raw:cf.raw,value:cf.value,source:cf.source,confidence:null}, label: fieldName(cf.field), path: cf.field}) - 1; const ai = cf.source.source_class==='document';
      return `<button class="cite${ai?' ai':''}" data-r="${id}">${ai?SPARK:SYS}<span class="p">${esc(cf.field)}</span><span class="rv">${esc(cf.raw ?? cf.value)}</span></button>`; }).join('');
    const checks = (x.checks_before_raising||[]).map(k=>`<div class="chk"><i class="${esc(k.result)}">${esc(human(k.result))}</i><span>${esc(k.check)}${k.note?'. '+esc(k.note):''}</span></div>`).join('');
    const wwc = r.what_would_change.filter(w=>w.target===x.instance_id).map(w=>`<p style="margin:8px 0 0;font-size:13px"><b>Would change it:</b> ${esc(w.change)}. ${esc(w.effect)}</p>`).join('');
    return `<div class="finding" id="f${i}"><button class="fh" data-f="f${i}" aria-expanded="false"><span class="fid">${esc(x.finding_id)}</span><span><span class="fname">${esc(FINDINGS[x.finding_id]||'')}</span> <span class="st ${esc(x.status)}">${esc(x.status)}</span><br><span class="fsub">${esc(x.instance_id)}${x.class_code?', class '+esc(x.class_code):''}${x.state?', '+esc(x.state):''}</span></span>
      <span class="fnum ${pc!=null?esc(d):''}"><b class="${pc==null?(x.status==='indeterminate'?'held':'within'):''}">${pc!=null?(pc>=0?'+':'-')+fmtMoney(Math.abs(pc)):(x.status==='indeterminate'?'Held for review':'In class totals')}</b><span class="fsub">${ex>=0?'+':'-'}${fmtMoney(Math.abs(ex))} exposure</span></span></button>
      <div class="fbody">${findingRules(x, r)}${cites?`<div class="lbl">Cited facts</div>${cites}`:''}${checks?`<div class="lbl" style="margin-top:10px">Checks before raising</div>${checks}`:''}${wwc}</div></div>`;
  }).join('') : '<p class="muted">No findings. The audit ends before findings are raised.</p>';
  // exposure bars
  const ex = r.exposure_by_state_class, mx = Math.max(1, ...ex.map(e=>Math.max(e.estimated,e.audited)));
  const bars = ex.map(e=>`<div class="b"><div class="k">${esc(e.state)} ${esc(e.class_code)}<small>${esc(human(e.basis))}</small></div><div class="track"><span class="e" style="width:${(e.estimated/mx*100).toFixed(1)}%"></span><span class="a" style="width:${(e.audited/mx*100).toFixed(1)}%"></span></div><div class="vals">${fmtMoney(e.estimated)}<br><b>${fmtMoney(e.audited)}</b></div></div>`).join('');
  const nStates = new Set(pr.steps.map(s=>s.state)).size;
  const steps = pr.steps.map((s,si)=>`<li><span>${esc(human(s.step))}${s.class_code?' '+esc(s.class_code):''}${s.state&&nStates>1?' <span class="muted">'+esc(s.state)+'</span>':''}${s.factor!=null?' <span class="muted">x '+s.factor+'</span>':''}</span><b>${fmtMoney(s.output)}</b>${ruleBtn(STEP_RULES[s.step], 'data-step="'+si+'"')}</li>`).join('');
  const checks = r.checks.map(k=>`<div class="ck ${esc(k.result)}"><b>${k.order}. ${esc(human(k.check_id))}</b><span>${esc(human(k.result))}</span>${ruleBtn('CHK-' + String(k.check_id).toUpperCase().replace(/_/g,'-'), 'data-check="'+esc(k.check_id)+'"')}</div>`).join('');
  const dq = r.data_quality.length ? `<div class="tbl-wrap"><table class="dq"><thead><tr><th>Rule</th><th>Kind</th><th>Issue</th><th>Resolution</th></tr></thead><tbody>${r.data_quality.map(d=>`<tr><td style="font-family:var(--mono)">${d.rule}</td><td class="kind">${esc(human(d.kind))}</td><td>${esc(d.description)}<br><span class="muted" style="font-size:12px">${d.documents.map(x=>esc(docName(x))).join(', ')}</span></td><td>${esc(human(d.resolution))}${d.affects_premium?'<br><span class="tag">affects premium</span>':''}</td></tr>`).join('')}</tbody></table></div>` : '<p class="muted">No data quality issues in the records.</p>';
  const reqs = r.records_requests.length ? r.records_requests.map(q=>`<p style="margin:6px 0;font-size:13.5px"><b>${esc(DOC_TYPES[q.record_type]||human(q.record_type))}.</b> ${esc(q.reason)}</p>`).join('') : '';
  html += `<div class="cols"><div><div class="panel"><h3>Findings</h3>${f}</div><div class="panel"><h3>Data quality</h3>${dq}</div></div>
    <div><div class="panel"><h3>Exposure by state and class</h3><div class="bar-key"><span><i style="border:1.5px solid var(--ink-3)"></i>Estimated</span><span><i style="background:var(--ink)"></i>Audited</span></div><div class="bars">${bars}</div></div>
    <div class="panel"><h3>Premium steps</h3><ol class="steps">${steps}</ol></div>
    <div class="panel"><h3>Checks in order</h3><div class="checks">${checks}</div></div>
    ${reqs?`<div class="panel"><h3>Records requested</h3>${reqs}</div>`:''}</div></div>`;
  html += renderRun(r);
  html += `<p class="howlink"><a class="link-btn" href="#/help/engine">How the engine works: its parts, the order it runs the rules in, and where each fact goes</a></p>`;
  return html;
}


export function setContext(c, defs){ current = c; if (defs) DEFS = defs; }
export function getRegistry(){ return registry; }
// a value an auditor decided: its period was assigned by a decision, or the whole value is the auditor's
export const decided = env => !!env && env.status === 'stated' && ((env.valid && env.valid.basis === 'auditor_decision') || /auditor/i.test((env.source && env.source.formula) || ''));
export const normPath = p => String(p).replace(/\[[^\]]*\]/g, '[]');

// ---------------------------------------------------------------- definitions: what a field is, and the rules that read it
export function lookup(path){
  const p = normPath(path); const d = DEFS.payload[p] || DEFS.result[p] || null;
  const rules = Object.entries(DEFS.rules_reading).filter(([r]) => p === r || p.startsWith(r + '.') || p.startsWith(r + '[')).flatMap(([, ids]) => ids);
  return { def: d, rules: [...new Set(rules)].sort(), path: p };
}
export function infoButton(path){
  const l = lookup(path); if (!l.def && !l.rules.length) return '';
  return `<button class="info" data-info="${esc(path)}" aria-label="About this field" title="About this field">i</button>`;
}
export function infoHtml(path, label){
  const l = lookup(path), d = l.def || {}; let h = `<div class="ih">${esc(d.label || label || human(l.path.split('.').pop().replace(/\[\]/g, '')))}</div>`;
  if (d.definition) h += `<p>${esc(d.definition)}</p>`;
  if (d.why) h += `<p><b>Why it matters.</b> ${esc(d.why)}</p>`;
  if (d.stated) h += `<p><b>When stated.</b> ${esc(d.stated)}</p>`;
  if (d.not_stated) h += `<p><b>When not stated.</b> ${esc(d.not_stated)}</p>`;
  if (d.guidance) h += `<p class="muted">${esc(d.guidance)}</p>`;
  if (d.role || d.needed) h += `<p class="muted">${[d.role, d.needed].filter(Boolean).map(esc).join('. ')}</p>`;
  if (l.rules.length) h += `<p><b>Read by.</b> ${l.rules.map(r => `<span class="tag rel" title="${esc(DEFS.rule_titles[r] || '')}">${esc(r)}</span>`).join(' ')}</p>`;
  h += `<p class="path">${esc(l.path)}${d.source ? ' &middot; from the ' + esc(d.source) : ''}</p>`;
  return h;
}
export function definitionCoverage(payload){
  const seen = new Set(); (function w(o, p){ if (isEnv(o)) { seen.add(normPath(p)); return; } if (Array.isArray(o)) o.forEach((v, i) => w(v, p + '[' + i + ']')); else if (o && typeof o === 'object') Object.entries(o).forEach(([k, v]) => w(v, p ? p + '.' + k : k)); })(payload, '');
  const all = [...seen]; const d = all.filter(p => lookup(p).def), r = all.filter(p => !lookup(p).def && lookup(p).rules.length);
  return { paths: all.length, defined: d.length, rules_only: r.length, none: all.filter(p => !lookup(p).def && !lookup(p).rules.length) };
}

// ---------------------------------------------------------------- the origin of a value
export function locFor(s, docId, label){
  const parts = (s.parts && s.parts.length) ? s.parts.filter(x => x.document_id === docId) : (s.document_id === docId ? [s] : []); const first = parts[0] || s;
  const cells = parts.filter(x => x.cell).map(x => x.cell);
  return { page: first.page, box: first.box, sheet: (parts.find(x => x.sheet) || {}).sheet, cells, raw: first.raw, label };
}
const docUrl = (id, s) => current && current.docUrl ? current.docUrl(id, s) : null;
function partRows(s){
  if (!s.parts || !s.parts.length) return '';
  const rows = s.parts.slice(0, 40).map(x => { const where = [x.sheet && 'sheet ' + x.sheet, x.cell && 'cell ' + x.cell, x.page && 'page ' + x.page, x.field && x.field, x.record_id && x.record_id].filter(Boolean).join(', ');
    const u = x.document_id && docUrl(x.document_id) ? docUrl(x.document_id, locFor({ document_id: x.document_id, ...x }, x.document_id, 'Part')) : null;
    return `<tr><td>${u ? `<a href="${esc(u)}" target="_blank" rel="noopener" title="Opens in a new tab">${esc(x.document_id)}${EXT}</a>` : esc(x.document_id || x.system_file || '')}</td><td>${esc(where)}</td><td class="mono">${esc(x.raw ?? '')}</td></tr>`; }).join('');
  return `<div class="dr-row"><span class="lbl">Parts (${s.parts.length})</span><div class="tbl-wrap"><table class="parts"><thead><tr><th>Source</th><th>Where</th><th>As printed</th></tr></thead><tbody>${rows}</tbody></table></div>${s.parts.length > 40 ? `<p class="muted">First 40 of ${s.parts.length}.</p>` : ''}</div>`;
}
export function drawerContent(item){
  const {env, label, path} = item, s = env && env.source, ai = s && s.source_class === 'document';
  const dec = decided(env);
  let b = `<div class="dr-kind${ai || dec ? ' ai' : ''}">${dec ? SPARK_HOLLOW + ' Extracted from a document, then decided by an auditor' : ai ? SPARK + ' Extracted from a document' : (s ? 'From ' + esc((SOURCE_CLASS[s.source_class] || s.source_class).toLowerCase()) : 'No value')}</div>`;
  if (!env || env.status !== 'stated'){
    b += `<div class="dr-row"><span class="lbl">Status</span><div class="raw">${esc(env ? env.status : 'not supplied')}</div></div><p class="muted" style="font-size:13.5px">The value was looked for and not stated in the records. The evaluation treats it as indeterminate.</p>`;
  } else {
    b += `<div class="dr-row"><span class="lbl">As printed in the source</span><div class="raw${ai ? ' ai' : ''}">${esc(env.raw ?? '(not recorded)')}</div></div>`;
    b += `<div class="dr-row"><span class="lbl">Normalized value</span><div class="raw">${esc(typeof env.value === 'object' ? JSON.stringify(env.value) : String(env.value))}</div></div>`;
    if (env.confidence != null) b += `<div class="dr-row"><span class="lbl">Extraction confidence ${Math.round(env.confidence * 100)} percent</span><div class="meter"><i style="width:${env.confidence * 100}%"></i></div></div>`;
    if (env.valid) b += `<div class="dr-row"><span class="lbl">Period the value is valid for</span><div class="raw">${esc(env.valid.kind === 'period' ? env.valid.from + ' to ' + env.valid.to : env.valid.kind === 'as_of' ? 'as of ' + env.valid.date : env.valid.kind)}<br><span class="muted">basis: ${esc(human(env.valid.basis || ''))}${env.valid.note ? '. ' + esc(env.valid.note) : ''}</span></div></div>`;
    if (s){
      const d = s.document_id && current ? current.docs[s.document_id] : null;
      let rows = `<dt>Source</dt><dd>${esc(SOURCE_CLASS[s.source_class] || s.source_class)}</dd>`;
      if (s.document_id) rows += `<dt>Document</dt><dd>${esc(s.document_id)}</dd>`;
      if (d) rows += `<dt>File</dt><dd>${esc(d.file)}</dd><dt>Type</dt><dd>${esc(DOC_TYPES[d.type] || human(d.type))}${d.rendering !== 'native' ? ', ' + esc(d.rendering.replace('_', ' ')) : ''}</dd>`;
      if (s.page) rows += `<dt>Page</dt><dd>${s.page}</dd>`;
      if (s.box) rows += `<dt>Box</dt><dd>${s.box.map(v => Math.round(v * 10) / 10).join(', ')}</dd>`;
      if (s.sheet) rows += `<dt>Sheet</dt><dd>${esc(s.sheet)}</dd>`;
      if (s.cell) rows += `<dt>Cell</dt><dd>${esc(s.cell)}</dd>`;
      if (s.field) rows += `<dt>Field</dt><dd>${esc(s.field)}</dd>`;
      if (s.system_file) rows += `<dt>Extract</dt><dd>${esc(s.system_file)}</dd>`;
      if (s.record_id) rows += `<dt>Record</dt><dd>${esc(s.record_id)}</dd>`;
      if (s.formula) rows += `<dt>Formula</dt><dd>${esc(s.formula)}</dd>`;
      if (s.note) rows += `<dt>Note</dt><dd>${esc(s.note)}</dd>`;
      b += `<div class="dr-row src"><span class="lbl">Where it came from</span><dl>${rows}</dl></div>`;
      if (s.box) b += `<p class="muted" style="font-size:12.5px;margin:-4px 0 14px">Box gives left, top, right and bottom in points from the top left of the page.</p>`;
      b += partRows(s);
      const ids = [...new Set([s.document_id, ...(s.parts || []).map(x => x.document_id)].filter(Boolean))];
      const links = ids.map(i => docUrl(i) ? `<a class="link-btn" target="_blank" rel="noopener" href="${esc(docUrl(i, locFor(s, i, label)))}" title="Opens in a new tab">Open ${esc(i)} at this value${EXT}</a>` : '').join(' ');
      b += links ? `<div class="dr-row">${links}</div>` : (ids.length ? `<p class="muted" style="font-size:12.5px">The documents of this payload are not loaded in the demonstration, so the source cannot be opened.</p>` : '');
    }
  }
  b += `<div class="dr-row"><span class="lbl">About this field</span><div class="about">${infoHtml(path, label)}</div></div>`;
  b += `<div class="dr-row"><span class="lbl">Payload path</span><div class="path">${esc(path)}</div></div>`;
  return { title: label, body: b };
}

// ---------------------------------------------------------------- every value of the payload, as a tree
let treeNodes = [];
const isPlain = v => v === null || typeof v !== 'object';
export function renderTree(p){
  registry = []; treeNodes = [];
  const legend = `<div class="legend"><span>${SPARK} Extracted from a document. Select to see the source</span><span>${SPARK_HOLLOW} Decided by an auditor after extraction</span><span>${SYS} From an internal system</span><span><b class="tag">i</b> What the field is, and the rules that read it</span></div>`;
  return legend + `<div class="tree">` + Object.entries(p).map(([k, v]) => treeEntry(k, v, k, 0)).join('') + `</div>`;
}
function count(v){ return Array.isArray(v) ? v.length + ' items' : (v && typeof v === 'object' ? Object.keys(v).length + ' fields' : ''); }
function treeEntry(key, v, path, depth){
  if (isEnv(v)) return `<div class="trow"><span class="tk">${esc(key)}${infoButton(path)}</span>${box(v, human(key), path)}</div>`;
  if (isPlain(v)) return `<div class="trow"><span class="tk">${esc(key)}${infoButton(path)}</span><span class="tv">${esc(v === null ? '—' : String(v))}</span></div>`;
  const id = treeNodes.push({ v, path, depth }) - 1; const empty = Array.isArray(v) ? !v.length : !Object.keys(v).length;
  if (empty) return `<div class="trow"><span class="tk">${esc(key)}</span><span class="tv muted">empty</span></div>`;
  return `<details class="tnode" data-node="${id}"${depth === 0 && !Array.isArray(v) ? '' : ''}><summary><span class="tk">${esc(key)}${infoButton(path)}</span> <span class="muted">${count(v)}</span></summary><div class="tkids" id="tk${id}"></div></details>`;
}
export function treeChildren(id){
  const { v, path, depth } = treeNodes[id];
  const entries = Array.isArray(v) ? v.map((x, i) => [titleOf(x, i), x, `${path}[${i}]`]) : Object.entries(v).map(([k, x]) => [k, x, `${path}.${k}`]);
  return entries.map(([k, x, p]) => treeEntry(k, x, p, depth + 1)).join('');
}
function titleOf(x, i){
  if (x && typeof x === 'object') for (const k of ['worker_id', 'sub_id', 'payee_id', 'entity_id', 'claim_id', 'document_id', 'instance_id', 'check_id', 'rule_id', 'item_id', 'step', 'flag', 'record_type', 'subject', 'component', 'period']) if (typeof x[k] === 'string') return `${i}. ${x[k]}`;
  return String(i);
}

// ---------------------------------------------------------------- the documents of a case, with the values each one supports
export function documentValueCounts(payload){
  const n = {};
  (function w(o){ if (Array.isArray(o)) o.forEach(w); else if (o && typeof o === 'object') {
    if (isEnv(o)) { const s = o.source || {}; const ids = new Set([s.document_id, ...(s.parts || []).map(x => x.document_id)].filter(Boolean)); ids.forEach(i => n[i] = (n[i] || 0) + 1); }
    else Object.values(o).forEach(w); } })(payload);
  return n;
}
export function renderDocuments(list, payload, urlFor){
  const n = documentValueCounts(payload); const rec = Object.fromEntries(((payload.records || {}).received || []).map(r => [r.document_id, r]));
  const rows = list.map(d => `<tr><td class="mono">${esc(d.document_id)}</td><td>${esc(d.file)}${d.container !== d.file ? `<br><span class="muted">in ${esc(d.container)}</span>` : ''}</td><td>${esc(DOC_TYPES[d.type] || human(d.type))}</td><td>${esc(d.rendering.replace('_', ' '))}</td><td class="num">${d.pages}</td><td class="num">${n[d.document_id] || 0}</td><td>${rec[d.document_id] && rec[d.document_id].legibility ? esc(val(rec[d.document_id].legibility) || '') : ''}</td><td>${urlFor ? `<a class="link-btn" target="_blank" rel="noopener" href="${esc(urlFor(d.document_id))}" title="Opens in a new tab">Open${EXT}</a>` : ''}</td></tr>`).join('');
  return `<div class="panel"><h3>Documents received (${list.length})</h3><p class="muted">The audit records an auditor receives. Each payload value cites the document it was read from. The last count column is how many payload values cite each one.</p><div class="tbl-wrap"><table><thead><tr><th>Id</th><th>File</th><th>Type</th><th>Form</th><th class="num">Pages</th><th class="num">Values citing it</th><th>Legibility</th><th></th></tr></thead><tbody>${rows}</tbody></table></div></div>`;
}

// ---------------------------------------------------------------- what the engine ran: the rules in order, the decisions applied, the profile
export function renderRun(r){
  let h = '';
  if ((r.overrides || []).length) h += `<div class="panel" style="margin-top:18px"><h3>Decisions applied</h3>${r.overrides.map(o => `<p style="margin:6px 0;font-size:13.5px"><b>${esc(o.item_id)}</b> ${esc(human(o.decision))}. ${esc(o.new_output || '')} <span class="muted">${esc(o.decided_by || '')}${o.decided_on ? ', ' + esc(o.decided_on) : ''}</span><br><span class="muted">${esc(o.reason || '')}</span></p>`).join('')}</div>`;
  const prof = r.header && r.header.profile; if (prof && Object.values(prof).some(v => v)) h += `<div class="panel" style="margin-top:18px"><h3>Rule set profile</h3><p class="muted" style="font-size:13px">Where two readings of a rule are allowed, the reading chosen for this book is recorded here.</p><div class="grid">${Object.entries(prof).map(([k, v]) => `<div class="fld"><label>${esc(human(k))}</label><span class="tv">${esc(v ?? 'default')}</span></div>`).join('')}</div></div>`;
  if ((r.trace || []).length) h += `<div class="panel" style="margin-top:18px"><h3>Rules that ran (${r.trace.length})</h3><p class="muted" style="font-size:13px">In the order the engine ran them. Each line is the sentence the rule wrote, with the version chosen and the reference rows it read.</p><ol class="trace">${r.trace.map(t => `<li><span class="mono rid">${esc(t.rule_id)}</span> <span class="muted">v${esc(t.version)}</span>${ruleBtn(t.rule_id)}<div>${esc(t.explanation || '')}</div>${(t.parameters || []).length ? `<div class="muted" style="font-size:12px">Read ${(t.parameters).map(p => `<a href="${esc(dataHref(p))}">${esc(p.table)}</a>` + (p.key ? ' ' + esc(Object.values(p.key).join(' ')) : '')).slice(0, 4).join('; ')}${t.parameters.length > 4 ? ' and ' + (t.parameters.length - 4) + ' more' : ''}</div>` : ''}</li>`).join('')}</ol></div>`;
  return h;
}

// ---------------------------------------------------------------- the rules behind a result
export const STEP_RULES = { manual_premium: 'PS-MANUAL', experience_mod: 'PS-EXPERIENCE-MOD', standard_premium: 'PS-STANDARD', premium_discount: 'PS-DISCOUNT', expense_constant: 'PS-EXPENSE-CONSTANT', terrorism: 'PS-TERRORISM', minimum_premium: 'PS-MINIMUM',
  gl_class_premium: 'PS-GL-CLASS', increased_limits: 'INCREASED-LIMITS-CHARGE', gl_factors: 'GL-COVERAGE-PARTS', assessment: 'ASSIGNED-RISK', stop_gap: 'PS-STOP-GAP', waiver_of_subrogation: 'WAIVER-OF-SUBROGATION-CHARGE', noncompliance: 'PS-NONCOMPLIANCE' };
export function ruleBtn(id, attrs = ''){
  if (!id || !DEFS.rule_titles || !DEFS.rule_titles[id]) return '';
  return `<button class="info rule" data-rule="${esc(id)}" ${attrs} aria-label="About rule ${esc(id)}" title="${esc(DEFS.rule_titles[id])}">i</button>`;
}
function ruleOfItem(itemId){
  const ids = Object.keys(DEFS.rule_titles || {}).filter(id => String(itemId).startsWith('RV-' + id + '-')); return ids.sort((a, b) => b.length - a.length)[0] || '';
}
function findingRules(x, r){
  const ids = [...new Set((r.trace || []).map(t => t.rule_id).filter(id => id === x.finding_id || id.startsWith(x.finding_id + '-')))];
  if (!ids.length) return '';
  return `<div class="lbl">Rules that raised it</div><p style="margin:4px 0 10px">${ids.map(id => `<span class="mono">${esc(id)}</span>${ruleBtn(id, 'data-finding="' + esc(x.instance_id) + '"')} `).join(' ')}</p>`;
}
export function currentResult(){ return current && current.result; }
const row = (k, v) => v === undefined || v === null || v === '' ? '' : `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`;
const obj = o => Object.entries(o || {}).map(([k, v]) => `${human(k)}: ${typeof v === 'object' ? JSON.stringify(v) : v}`).join('; ');
// the explanation of one rule: what the record says, and what the rule did in this result
export function ruleDrawerContent(rule, result, focus = {}){
  const v = rule.versions[rule.versions.length - 1], entries = (result && result.trace || []).filter(t => t.rule_id === rule.id);
  let b = `<div class="chips"><span class="tag">${esc(human(rule.kind))}</span> <span class="tag">${esc(rule.line === 'both' ? 'WC and GL' : rule.line)}</span> <span class="tag">${esc(human(rule.layer))}</span> <span class="tag${rule.status === 'draft' ? ' warn' : ''}">${esc(human(rule.status))}</span></div>`;
  b += `<div class="dr-row"><span class="lbl">What the rule does</span><p style="margin:4px 0;font-size:13.5px">${esc(rule.explanation)}</p></div>`;
  if (rule.status === 'draft') b += `<p class="muted" style="font-size:12.5px">Draft: the authority is written down and the licensed manual text has not been confirmed.</p>`;
  // in this result
  let run = '';
  if (focus.step) run += `<p style="margin:4px 0;font-size:13.5px"><b>${esc(human(focus.step.step))}.</b> ${fmtMoney(focus.step.input)}${focus.step.factor != null ? ' x ' + focus.step.factor : ''} gives ${fmtMoney(focus.step.output)}${focus.step.state ? ' (' + esc(focus.step.state) + ')' : ''}</p>`;
  if (focus.check) run += `<p style="margin:4px 0;font-size:13.5px"><b>${esc(human(focus.check.check_id))}: ${esc(human(focus.check.result))}.</b></p>${(focus.check.fields_read || []).length ? `<p class="muted" style="font-size:12.5px;margin:0">Facts it read: ${focus.check.fields_read.map(f => esc(f.field) + (f.status !== 'stated' ? ' (' + esc(f.status) + ')' : '') + (f.decisive ? ' (decisive)' : '')).join(', ')}</p>` : ''}`;
  if (focus.outcome && result) run += `<p style="margin:4px 0;font-size:13.5px"><b>${esc(OUTCOMES[result.outcome.code] || result.outcome.code)}.</b> Reason code ${esc(result.outcome.reason_code)}</p>`;
  if (entries.length) run += entries.slice(0, 6).map(t => `<div class="runentry"><div class="muted" style="font-size:12.5px">Version ${esc(t.version)} chosen by the ${esc(human((t.selected_by || {}).basis || ''))} ${esc((t.selected_by || {}).date || '')}</div>
      <p style="margin:4px 0;font-size:13.5px">${esc(t.explanation || '')}</p>
      ${(t.inputs || []).length ? `<div class="lbl">Facts it read</div><ul class="plain">${t.inputs.map(i => `<li><span class="mono">${esc(i.path)}</span>, ${i.values} value${i.values === 1 ? '' : 's'}${i.from ? ', ' + esc(i.from) + (i.to && i.to !== i.from ? ' to ' + esc(i.to) : '') : ''}${(i.documents || []).length ? ', from ' + i.documents.slice(0, 6).map(esc).join(', ') + (i.documents.length > 6 ? ' and ' + (i.documents.length - 6) + ' more' : '') : ''}</li>`).join('')}</ul>` : ''}
      ${(t.parameters || []).length ? `<div class="lbl">Reference rows it read</div><ul class="plain">${t.parameters.slice(0, 10).map(p => `<li><a class="mono" href="${esc(dataHref(p))}">${esc(p.table)}</a> ${esc(Object.values(p.key || {}).join(' '))}${p.value !== undefined ? ' = ' + esc(typeof p.value === 'object' ? JSON.stringify(p.value) : p.value) : ''}${p.effective_from ? ' <span class="muted">from ' + esc(p.effective_from) + '</span>' : ''}</li>`).join('')}${t.parameters.length > 10 ? `<li class="muted">and ${t.parameters.length - 10} more</li>` : ''}</ul>` : ''}
      ${t.output && Object.keys(t.output).length ? `<div class="lbl">What it wrote</div><p class="mono" style="font-size:12.5px;margin:2px 0">${esc(obj(t.output))}</p>` : ''}</div>`).join('');
  if (!focus.page) b += `<div class="dr-row"><span class="lbl">In this result</span>${run || '<p class="muted" style="font-size:13px;margin:4px 0">The rule did not run, or wrote nothing, in this result.</p>'}</div>`;
  b += `<div class="dr-row"><span class="lbl">Where it comes from</span>${v.authority.map(a => `<p style="margin:4px 0;font-size:13px"><b>${esc(a.source)}.</b> ${esc(a.citation)}<br><span class="muted">${esc(a.edition)}. ${a.licence === 'licensed_reference_only' ? 'Licensed text, not reproduced here.' : 'Public.'}</span></p>`).join('')}</div>`;
  b += `<div class="dr-row"><span class="lbl">What it reads</span>${v.inputs.length ? `<ul class="plain">${v.inputs.map(i => `<li><span class="mono">${esc(i.path)}</span>${i.required ? '' : ' <span class="muted">(optional)</span>'}</li>`).join('')}</ul>` : '<p class="muted" style="margin:4px 0;font-size:13px">No payload fact. It reads the results of earlier rules.</p>'}${v.parameters.length ? `<div class="lbl" style="margin-top:6px">Reference tables</div><p style="margin:4px 0">${v.parameters.map(p => `<a class="tag rel" href="#/data/${esc(p.table)}">${esc(p.table)}</a>`).join(' ')}</p>` : ''}</div>`;
  b += `<div class="dr-row"><span class="lbl">The rule record</span><dl class="rec">${row('Applies', rule.jurisdiction.states === 'all' ? 'All states (' + rule.jurisdiction.bureau + ')' : [].concat(rule.jurisdiction.states).join(', ') + ' (' + rule.jurisdiction.bureau + ')')}${row('Version', v.version + ' from ' + v.effective_from + (v.effective_to ? ' to ' + v.effective_to : ''))}${row('Function', rule.function)}${row('Depends on', (rule.depends_on || []).join(', '))}${row('Overrides', (rule.overrides || []).join(', '))}${row('Unit tests', v.tests.length)}${row('Owner', rule.owner)}</dl>${focus.page ? '' : `<a class="link-btn" href="#/rules/${esc(rule.id)}">Open the whole record</a>`}</div>`;
  return { title: `${rule.id}. ${rule.title}`, body: b };
}

// ---------------------------------------------------------------- the review panel
const DECIDERS = { underwriting: 'Underwriting manager', auditor: 'Premium auditor', special_investigations: 'Special investigations analyst' };
export const deciderFor = who => DECIDERS[who] || human(who || 'auditor');
const holder = v => v && (v.holder ? v.holder + (v.title ? ', ' + v.title : '') : Object.values(v).join(', '));
export function describeDecision(d, item){
  if (!d) return '';
  if (d.decision === 'assign_period') return `The record covers ${d.period.from} to ${d.period.to}`;
  if (d.decision === 'resolve_conflict') { const s = item && item.context && item.context[d.use]; return `The ${d.use} statement holds` + (s ? ': ' + holder(s.value) + (s.as_of ? ', as of ' + s.as_of : '') : ''); }
  if (d.decision === 'decline') return 'Not confirmed. The item stays open';
  return 'Confirmed as it stands, with no change to the result';
}
const DECISION_LABELS = { assign_period: 'Assign a period to the record', resolve_conflict: 'Say which statement is right', confirm: 'Confirm. The engine\'s treatment stands and the result does not change', decline: 'Do not confirm. Keep the item open and record why' };
function itemForm(it, k, rv){
  const c = it.context || {}, id = 'rvf-' + k; const first = it.allowed[0];
  const radios = it.allowed.map((a, i) => `<label class="rv-opt"><input type="radio" name="${id}-d" value="${a}" ${i === 0 ? 'checked' : ''}> ${esc(DECISION_LABELS[a])}</label>`).join('');
  const date = it.kind === 'date' ? `<div class="rv-extra" data-for="assign_period"><div class="muted" style="font-size:12.5px">The record is ${esc(c.record_type ? human(c.record_type).toLowerCase() : 'a record')}, document ${esc(c.document_id)}. The policy runs ${esc(c.policy_period.from)} to ${esc(c.policy_period.to)}.</div>
    <label>From <input type="date" name="${id}-from" value="${esc(c.policy_period.from)}"></label> <label>To <input type="date" name="${id}-to" value="${esc(c.policy_period.to)}"></label></div>` : '';
  const stmt = w => { const s = c[w]; return s ? `<label class="rv-stmt"><input type="radio" name="${id}-use" value="${w}" ${w === 'later' ? 'checked' : ''}> <b>The ${w} statement.</b> ${esc(holder(s.value))}${s.as_of ? ', as of ' + esc(s.as_of) : ''}${s.document_id ? ' <span class="muted">(document ' + esc(s.document_id) + ')</span>' : ''}</label>` : ''; };
  const conflict = it.kind === 'conflict' && c.earlier ? `<div class="rv-extra" data-for="resolve_conflict"><div class="muted" style="font-size:12.5px">${esc(c.reason || '')}</div>${stmt('earlier')}${stmt('later')}</div>` : '';
  return `<form class="rv-form" id="${id}" data-item="${esc(it.item_id)}" data-first="${first}">
    <div class="rv-opts">${radios}</div>${date}${conflict}
    <div class="rv-who"><label>Decided by <input type="text" name="${id}-by" value="${esc(deciderFor(it.who_confirms))}"></label> <label>On <input type="date" name="${id}-on" value="${esc(rv.default_date)}"></label></div>
    <label class="rv-reason">Reason <textarea name="${id}-reason" rows="2" placeholder="Why you decided this"></textarea></label>
    <div class="rv-go"><button type="button" class="btn primary sm" data-act="rv-apply" data-form="${id}">Apply this decision</button>${it.sheet ? `<button type="button" class="btn sm" data-act="rv-sheet-item" data-item="${esc(it.item_id)}">Use the answer sheet's decision</button>` : ''}</div></form>`;
}
export function renderReview(rv){
  if (!rv.items.length) return `<div class="empty">The engine reached a conclusion on every point. There is nothing for you to decide.</div>`;
  const n = rv.items.length, done = rv.items.filter(i => i.decision && i.decision.decision !== 'decline').length, e = rv.effect;
  const money = x => '$' + fmtMoney(x), changed = (a, b) => a === b ? 'unchanged' : 'changed';
  const effect = e ? `<div class="panel rv-effect"><h3>What the decisions did</h3><div class="summary">
    <div><b>${esc(OUTCOMES[e.outcome_after] || e.outcome_after)}</b>outcome${e.outcome_before === e.outcome_after ? ', unchanged' : ', was ' + esc(OUTCOMES[e.outcome_before] || e.outcome_before)}</div>
    <div><b>${money(e.premium_after)}</b>final premium${e.premium_before === e.premium_after ? ', unchanged' : ', was ' + money(e.premium_before)}</div>
    <div><b>${e.findings_after}</b>findings${e.findings_before === e.findings_after ? ', unchanged' : ', were ' + e.findings_before}</div>
    <div><b>${e.records_requests_after}</b>records requests${e.records_requests_before === e.records_requests_after ? ', unchanged' : ', were ' + e.records_requests_before}</div>
    <div><b>${e.items_left.length}</b>items still open</div></div>
    <p class="muted" style="font-size:12.5px;margin:0">The full result after the decisions is in the After decisions view of the Review step. A decision can change the premium only by giving the engine a fact it was missing, such as the period of an undated record.</p></div>` : '';
  const cards = rv.items.map((it, k) => {
    const d = it.decision, declined = !!d && d.decision === 'decline';
    return `<div class="panel rv-item ${d && !declined ? 'decided' : 'open'}"><div class="rv-head"><span class="chip ${d && !declined ? 'ok' : 'open'}">${declined ? 'Not confirmed' : d ? 'Decided' : 'Open'}</span><span class="tag">${esc(human(it.who_confirms))}</span>${ruleBtn(ruleOfItem(it.item_id))}<span class="mono muted rv-id">${esc(it.item_id)}</span></div>
      <p class="rv-text">${esc(it.text)}</p>${it.field ? `<div class="muted" style="font-size:12.5px">About ${esc(it.field)}</div>` : ''}
      ${d ? `<div class="rv-done"><b>${esc(describeDecision(d, it))}.</b> <span class="muted">${esc(d.decided_by)}, ${esc(d.decided_on)}.</span><div>${esc(d.reason)}</div><button class="btn sm" data-act="rv-undo" data-item="${esc(it.item_id)}">Take this decision back</button></div>`
        : (it.sheet ? `<div class="rv-sheet muted">The answer sheet, which plays the auditor, says: ${esc(describeDecision(it.sheet, it))}.</div>` : '') + itemForm(it, k, rv)}</div>`;
  }).join('');
  return `<div class="summary rv-top"><div><b>${n}</b>review item${n === 1 ? '' : 's'}</div><div><b>${done}</b>decided</div><div><b>${n - done}</b>open</div></div>${effect}${cards}`;
}

// ---------------------------------------------------------------- the matching panel
const PATTERNS = { successor_evasion: 'Successor of an insured', undeclared_affiliation: 'Undeclared affiliate', holding_company: 'Holding company', officer_network: 'Officer in a network of insureds', family_enterprise: 'Family enterprise' };
const ACTIONS = { hold_for_auditor: 'Hold the audit for the auditor', refer_underwriting: 'Refer to underwriting', aggregate_exposure_for_underwriting: 'Aggregate the exposure for underwriting', none: 'No action' };
const LINKS = { subcontract: 'Subcontract', paid_on_1099: 'Paid on a 1099', named_on_certificate_for: 'Named on a certificate for', owns: 'Owns', leased_labor: 'Leases labor to' };
const patternName = t => PATTERNS[t] || human(t), actionName = a => ACTIONS[a] || human(a);
const STATUS = { resolved: 'ok', partial: 'open', unresolved: 'open', not_resolved: 'open' };
const SOURCE_NAMES = { secretary_of_state: 'the Secretary of State', carrier_book: 'the policy book', fmcsa: 'FMCSA', osha: 'OSHA', sec_edgar: 'SEC EDGAR', bls: 'BLS' };
const registryName = s => { const m = /^([A-Z]{2})_SOS$/.exec(s || ''); return m ? m[1] + ' Secretary of State' : (SOURCE_NAMES[s] || human(s || '')); };
// One line of evidence, in words. The matching service sends structured evidence and this says what each kind means.
export function evidenceText(e){
  if (e.officer) return `${e.officer}${e.matched_to ? ' (a form of the name ' + e.matched_to + ')' : ''} is an officer of ${e.entity}, per ${registryName(e.source)}`;
  if (e.fact === 'Same street address') return `Same street address, ${e.address || e.street}, per ${registryName(e.source)}`;
  if (e.shared_words) return `${e.fact}: ${e.shared_words.join(' ')}. The names are ${(e.names || []).join(' and ')}`;
  if (e.owner) return `${e.owner} owns ${e.owned}, per ${e.source === 'public_registry' ? 'the public registry' : 'the audit records'}`;
  return Object.values(e).map(v => Array.isArray(v) ? v.join(' and ') : v).join(', ');
}
function nameIndex(req, resp){
  const m = {};
  for (const p of req.parties) m[p.party_id] = (p.names[0] || {}).name || p.party_id;
  for (const pp of resp.per_party) { if (!m[pp.mdm_party_id]) m[pp.mdm_party_id] = m[pp.party_id]; for (const o of pp.officers || []) if (o.mdm_party_id && !m[o.mdm_party_id]) m[o.mdm_party_id] = o.name; }
  for (const f of resp.found_parties || []) if (!m[f.mdm_party_id]) m[f.mdm_party_id] = f.name;
  return id => m[id] || id;
}
const nameWithId = (nm, id) => `${esc(nm(id))} <span class="mono muted">${esc(id)}</span>`;
const sameMark = (same, label) => same === null ? '' : `<span class="chip ${same ? 'ok' : 'open'}">${same ? 'Same as the key' : esc(label || 'Differs from the key')}</span>`;

export function matchingSummary(req, resp, intel){
  const st = {}; resp.per_party.forEach(p => st[p.resolution_status] = (st[p.resolution_status] || 0) + 1); const eff = intel.audit_effect;
  return `<div class="summary"><div><b>${req.parties.length}</b>parties sent</div><div><b>${st.resolved || 0}</b>resolved${st.partial ? ', ' + st.partial + ' partial' : ''}${st.unresolved ? ', ' + st.unresolved + ' unresolved' : ''}</div>
    <div><b>${resp.relationships.length}</b>relationships found</div><div><b>${intel.flags.length}</b>pattern${intel.flags.length === 1 ? '' : 's'} flagged</div>
    <div><b>${eff.hold_for_auditor ? 'Hold' : eff.refer_underwriting ? 'Refer' : 'None'}</b>effect on the audit${eff.premium_changed ? '' : ', premium unchanged'}</div></div>`;
}

export function renderWho(req, resp, key){
  const nm = nameIndex(req, resp), kp = key && Object.fromEntries(key.mdm_response.per_party.map(p => [p.party_id, p]));
  const rows = req.parties.map(p => {
    const r = resp.per_party.find(x => x.party_id === p.party_id) || {}, k = kp && kp[p.party_id];
    const addr = (p.addresses || []).map(a => esc([a.street, a.city, a.state, a.zip].filter(Boolean).join(', '))).join('<br>');
    const names = p.names.map(n => `${esc(n.name)} <span class="muted">${esc(n.type)}</span>`).join('<br>');
    const off = (r.officers || []).map(o => `${esc(o.name)} <span class="mono muted">${esc(o.mdm_party_id || 'new')}</span>${(o.changes_since_known || []).length ? ' <span class="muted">changed: ' + esc(o.changes_since_known.join(', ')) + '</span>' : ''}`).join('<br>');
    return `<tr><td class="mono">${esc(p.party_id)}</td><td>${names}${p.fein ? '<div class="mono muted">FEIN ' + esc(p.fein) + '</div>' : ''}<div class="muted" style="font-size:12px">${esc(p.roles.map(human).join(', '))}</div></td><td>${addr}</td>
      <td><span class="mono">${esc(r.mdm_party_id || '')}</span><div><span class="chip ${STATUS[r.resolution_status] || 'open'}">${esc(human(r.resolution_status || 'not answered'))}</span></div><div class="muted" style="font-size:12px">by ${esc(r.matched_by || '')}, ${r.confidence != null ? Math.round(r.confidence * 100) + '%' : ''}${r.reused ? ', matched before' : ''}</div></td>
      <td>${off}</td>${key ? `<td class="mono">${esc((k || {}).mdm_party_id || 'none')}<div>${sameMark(!!k && k.mdm_party_id === r.mdm_party_id && k.resolution_status === r.resolution_status, 'Differs from the key')}</div></td>` : ''}</tr>`;
  }).join('');
  const others = (resp.found_parties || []).map(f => `<li>${nameWithId(nm, f.mdm_party_id)} <span class="muted">${esc(human(f.kind))}, from ${esc(SOURCE_NAMES[f.source] || human(f.source))}${f.carrier_book ? (f.carrier_book.insured ? ', insured on the book' : ', on the book') : ''}</span></li>`).join('');
  return `<p class="muted" style="font-size:13px">Each party in the request and the master record the matching service answered with. The request holds identity only. It carries no premium and no finding.</p>
    <div class="tbl-wrap"><table class="cmp"><thead><tr><th>Party</th><th>Names sent</th><th>Address sent</th><th>Answer of the matching service</th><th>Officers matched</th>${key ? '<th>Answer key</th>' : ''}</tr></thead><tbody>${rows}</tbody></table></div>
    ${others ? `<h3>Other parties the service found</h3><ul class="plain">${others}</ul>` : ''}`;
}

export function renderRelations(req, resp, key){
  const nm = nameIndex(req, resp);
  const links = (req.links || []).map(l => `<tr><td>${nameWithId(nm, l.from)}</td><td>${esc(LINKS[l.type] || human(l.type))}</td><td>${nameWithId(nm, l.to)}</td><td>${l.declared ? 'Declared' : 'Not declared'}</td><td class="mono">${esc(l.evidence)}</td></tr>`).join('');
  const kr = key && key.mdm_response.relationships, ident = r => [r.party_a, r.party_b, r.signal].join('|');
  const found = resp.relationships.map(r => `<tr><td>${nameWithId(nm, r.party_a)}</td><td>${esc(human(r.signal))}${r.confidence != null ? ' <span class="muted">' + Math.round(r.confidence * 100) + '%</span>' : ''}</td><td>${nameWithId(nm, r.party_b)}</td><td>${r.declared ? 'Declared' : 'Not declared'}</td>
    <td>${(r.evidence || []).map(e => esc(evidenceText(e))).join('<br>')}${kr ? '<div>' + sameMark(kr.some(x => ident(x) === ident(r)), 'Not in the key') + '</div>' : ''}</td></tr>`).join('');
  const keyOnly = kr ? kr.filter(x => !resp.relationships.some(r => ident(r) === ident(x))) : [];
  const dis = (resp.distinctions || []).map(d => `<li>${nameWithId(nm, d.party_a)} and ${nameWithId(nm, d.party_b)}. <span class="muted">${esc(d.reason)}</span></li>`).join('');
  return `<h3>Relationships stated in the documents (${(req.links || []).length})</h3><p class="muted" style="font-size:13px">Built from the payload. Each line points to the value it came from.</p>
    ${links ? `<div class="tbl-wrap"><table class="cmp"><thead><tr><th>From</th><th>Relationship</th><th>To</th><th>Stated</th><th>Where in the payload</th></tr></thead><tbody>${links}</tbody></table></div>` : '<div class="empty">The payload states no relationship between parties.</div>'}
    <h3>Relationships the matching service found (${resp.relationships.length})</h3><p class="muted" style="font-size:13px">From the party master: officers who lead two entities, ownership, shared addresses. Declared means the payload states the same link.</p>
    ${found ? `<div class="tbl-wrap"><table class="cmp"><thead><tr><th>Party</th><th>Signal</th><th>Party</th><th>Stated</th><th>Evidence</th></tr></thead><tbody>${found}</tbody></table></div>` : '<div class="empty">The service found no relationship the payload does not already state.</div>'}
    ${keyOnly.length ? `<p class="chip open">The key has ${keyOnly.length} relationship${keyOnly.length === 1 ? '' : 's'} the engine did not find</p>` : ''}
    ${dis ? `<h3>Parties kept apart (${(resp.distinctions || []).length})</h3><ul class="plain">${dis}</ul>` : ''}`;
}

export function renderPatterns(req, resp, intel, key){
  const nm = nameIndex(req, resp), ident = f => f.type + '|' + [...f.parties].sort().join(','), kf = key && Object.fromEntries(key.party_intelligence.flags.map(f => [ident(f), f]));
  const cards = intel.flags.map(f => {
    const chain = (f.successor_chain || []).map(c => `<li>${esc(nm(c.party))}: ${esc(human(c.event).toLowerCase())} on ${esc(c.date)}</li>`).join('');
    const basis = (f.based_on || []).map(i => resp.relationships[i]).filter(Boolean).map(r => `<li>${esc(nm(r.party_a))} and ${esc(nm(r.party_b))}: ${esc(human(r.signal).toLowerCase())}${(r.evidence || []).length ? ' <span class="muted">(' + esc(r.evidence.map(evidenceText).join('. ')) + ')</span>' : ''}</li>`).join('');
    const k = kf && kf[ident(f)], keyMark = kf ? sameMark(!!k && k.type === f.type && k.recommended_action === f.recommended_action && k.severity === f.severity, k ? 'Differs from the key' : 'Not in the key') : '';
    return `<div class="panel rv-item ${f.severity === 'high' ? 'open' : 'decided'}"><div class="rv-head"><span class="chip ${f.severity === 'high' ? 'open' : 'ok'}">${esc(human(f.severity))}</span><b>${esc(patternName(f.type))}</b>${f.previously_reported ? `<span class="tag">Reported before, ${esc(f.prior_decision || '')}</span>` : ''}${keyMark}<span class="mono muted rv-id">${esc(f.flag_id)}</span></div>
      <p class="rv-text">${esc(f.why)}.</p><div style="font-size:13.5px"><b>Recommended action.</b> ${esc(actionName(f.recommended_action))}</div>
      <div class="muted" style="font-size:12.5px;margin-top:4px">Parties: ${f.parties.map(id => esc(nm(id))).join(', ')}</div>
      ${chain ? `<div class="lbl">Sequence of events</div><ul class="plain">${chain}</ul>` : ''}${basis ? `<div class="lbl">Based on</div><ul class="plain">${basis}</ul>` : ''}</div>`;
  }).join('');
  const keyOnly = kf ? key.party_intelligence.flags.filter(f => !intel.flags.some(x => ident(x) === ident(f))) : [];
  const eff = intel.audit_effect;
  return `<p class="muted" style="font-size:13px">Party intelligence reads the matching answer, the audit result and the flags raised in earlier audits. It decides the pattern and the action. It never changes the premium.</p>
    ${cards || '<div class="empty">No pattern was found among these parties.</div>'}${keyOnly.length ? `<p class="chip open">The key has ${keyOnly.length} flag${keyOnly.length === 1 ? '' : 's'} the engine did not raise</p>` : ''}
    <div class="panel" style="margin-top:14px"><h3>Effect on the audit</h3><div class="summary"><div><b>${eff.hold_for_auditor ? 'Yes' : 'No'}</b>hold for the auditor</div><div><b>${eff.refer_underwriting ? 'Yes' : 'No'}</b>refer to underwriting</div><div><b>${eff.premium_changed ? 'Yes' : 'No'}</b>premium changed</div></div>
    <div class="muted" style="font-size:12.5px">Audit result read: ${esc(human(intel.inputs.audit_result ? intel.inputs.audit_result.outcome : 'none'))}${(intel.inputs.prior_flags || []).length ? '. Flags raised before: ' + intel.inputs.prior_flags.length : '. No flag was raised before'}.</div></div>`;
}
