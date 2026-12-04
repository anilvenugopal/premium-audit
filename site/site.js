const DATA = __DATA__;
const NET = __NET__;
const K = __KNOW__;

// ---------------------------------------------------------------- shared vocabulary
const SPARK = '<svg class="spark" viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0.8l1.55 4.4 4.45 1.6-4.45 1.6L8 12.8 6.45 8.4 2 6.8l4.45-1.6z"/><path fill="currentColor" d="M13.2 10.4l.6 1.7 1.7.6-1.7.6-.6 1.7-.6-1.7-1.7-.6 1.7-.6z"/></svg>';
const SYS = '<svg class="sysi" viewBox="0 0 14 14" aria-hidden="true"><ellipse cx="7" cy="3.2" rx="5" ry="2" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M2 3.2v7.6c0 1.1 2.2 2 5 2s5-.9 5-2V3.2M2 7c0 1.1 2.2 2 5 2s5-.9 5-2" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>';
const CHEV = '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
const FINDINGS = {
 F1:{name:'Exposure differs from estimate',how:'Audited exposure by state and class compared with estimated exposure.',checks:'Period cut correctly, mid-term endorsements applied.',dir:'Up or down',check:'premium'},
 F2:{name:'Unreconciled payroll or sales',how:'Totals from independent sources differ beyond tolerance.',checks:'Timing differences explained (quarters against policy dates, accruals), entities matched by employer number, tips and exempt pay accounted for.',dir:'Usually up',check:'reconciliation'},
 F3:{name:'Wrong classification',how:'Duties, operations or job descriptions point to a different class than the one charged.',checks:'Class scope wording read in full, the state’s code system used, prior audit decisions considered.',dir:'Up or down',check:'classification'},
 F4:{name:'Unsupported split or exception class',how:'Payroll split between classes without records by class, or clerical and sales classes used for workers who do not qualify.',checks:'Time or job records searched for before the split is rejected.',dir:'Usually up',check:'classification'},
 F5:{name:'Uninsured subcontractor',how:'Payments in the period to a subcontractor without valid coverage for the dates of the work.',checks:'Certificate dates against invoice and job dates, exemption certificates, labor and materials split on invoices, the state’s version of Rule 2-H.',dir:'Up',check:'workers'},
 F6:{name:'Independent contractor',how:'Individuals paid on 1099 who show no separate business, no coverage, and work like employees.',checks:'State law on employment status, contract terms, own business registration.',dir:'Up',check:'workers'},
 F7:{name:'Officer or owner error',how:'Officer pay included or excluded against elections, or outside the state minimum and maximum.',checks:'Election forms on file, state table for the policy year, partial-year officers.',dir:'Up or down',check:'workers'},
 F8:{name:'Pay component error',how:'Overtime, tips, service charges, allowances, deferrals or severance treated against the rule for the state.',checks:'Overtime premium shown separately by employee, records support expense exclusions.',dir:'Up or down',check:'exposure_measures'},
 F9:{name:'Leased or temporary labor',how:'Staffing payments with no proof that the staffing firm’s policy covered the workers.',checks:'Staffing firm’s certificate and any alternate employer endorsement.',dir:'Up',check:'workers'},
 F10:{name:'Unlisted state or federal exposure',how:'Payroll or job sites in states not on Item 3A or 3C, or work suggesting federal acts.',checks:'Wage report state compared with work state, short assignments, incidental travel.',dir:'Up, plus a coverage flag',check:'location'},
 F11:{name:'Unlisted entity',how:'An employer number, trade name or line of business in the records that the policy does not describe.',checks:'Common ownership, payroll company filings, name changes.',dir:'Coverage flag, premium per rules',check:'scope'},
 F12:{name:'General liability basis error',how:'Wrong basis for a class, sales or subcontracted cost left out, total cost classes not charged.',checks:'Class footnotes read, exclusions such as sales tax and intercompany sales applied.',dir:'Up or down',check:'exposure_measures'}};
const CHECKS = {
 setup:'Line, states, bureau, manual edition, policy period and rating plan must be present. A missing setup item stops the evaluation as a data error.',
 scope:'Every employer entity in the records is matched to a named insured. Unmatched entities raise F11 and a coverage flag, and their payroll is held out pending review.',
 completeness:'Every required record is present for every part of the period. Missing mandatory records give the outcome records requested. When the required attempts are exhausted, the outcome is non-compliant.',
 reconciliation:'Independent totals are compared. Explained differences are recorded. Unexplained differences above tolerance raise F2 and send the case to auditor review.',
 workers:'Officers, subcontractors, independent contractors and leased labor are resolved. F5, F6, F7 and F9 are raised here.',
 exposure_measures:'Pay components are included, excluded or limited by the state’s rules. F8 and F12 are raised here.',
 location:'Payroll and job sites are allocated to states and checked against the policy. F10 is raised here.',
 classification:'Governing class, exception classes and splits are confirmed or changed. F3 and F4 are raised here.',
 premium:'The policy’s rating steps run on audited exposure, giving final premium and the adjustment. F1 is measured here.',
 outcome:'The system returns one outcome, any flags, the findings with citations, and the judgments an auditor must confirm.'};
const OUTCOMES = {
 complete_additional_premium:['Additional premium','The audit is complete and the amount still due, after the deposit and any interim billing, exceeds the carrier tolerance.'],
 complete_return_premium:['Return premium','The audit is complete and the insured overpaid by more than the carrier tolerance. The difference is refunded.'],
 complete_no_material_change:['No material change','The audit is complete and the difference is within the carrier tolerance, so nothing is billed or refunded.'],
 complete_auditor_review:['Auditor review needed','A finding is held for a decision an auditor must make, or a flag is raised. The adjustment shown is provisional.'],
 incomplete_records_requested:['Records requested','Records the audit depends on are missing. No finding is raised and premium stays at the deposit until they arrive.'],
 non_compliant:['Non-compliant','The insured sent no records after the required attempts. The noncompliance charge applies in place of an audit.'],
 complete_zero_exposure:['No exposure, minimum premium','The audit is complete and every class has no exposure, so the minimum premium applies and the policy gets a no-exposure statistical report.']};
const FLAGS = {coverage_gap:['Coverage gap','Exposure the policy may not cover, such as an unnamed entity, an unlisted state or federal work without an endorsement.'],
 refer_underwriting:['Refer to underwriting','The account has exposure underwriting did not contemplate.'],
 refer_fraud:['Refer for fraud review','The records show indicators that call for the special investigations unit.']};
const DQ = {1:['Declare every required field as stated, not stated, not extractable or not returned','An omitted field is indeterminate','A premium change built on a guess'],
 2:['Record the period of every source value and cut every figure to the policy period','Tax filings follow calendar quarters and years. Policy periods can start on any date','Payroll counted outside the policy dates'],
 3:['Apply the rule edition in force at the policy effective date','Manuals change every year','New rules applied to old policies'],
 4:['Store every class code with its state. Map codes across states only through a crosswalk table','Bureaus use different code systems','A California code read as an NCCI code'],
 5:['Match entities by employer identification number first, name second','Trade names and spellings vary','Payroll attached to the wrong entity'],
 6:['Detect subtotal and total rows in spreadsheets and count detail once','Registers repeat totals by department and period','Payroll counted twice'],
 7:['Apply an exclusion when the records the rule requires are present','Overtime and expense exclusions depend on separate records','Unearned return premium'],
 8:['Check every certificate against the payee’s legal name and the dates of the work','Certificates lapse, and names differ','Uninsured work treated as insured'],
 9:['Store amounts as decimals without symbols or separators, dates as YYYY-MM-DD, states as two-letter codes, quarters as YYYY-Qn','Calculations parse these values','Silent misreads'],
 10:['Cite the document and page and box, or sheet and cell, for every stated value','Audits are disputed and reviewed','An adjustment nobody can defend'],
 11:['Mask personal identifiers at extraction. Keep field values out of logs','Payroll records hold sensitive personal data','Privacy exposure'],
 12:['Treat the prior audit as context. Take evidence for the current period from current records','Each period stands on its own records','Last year’s facts carried forward'],
 13:['Corroborate the insured’s self-audit figures with independent records','The form is the insured’s own statement','Understatement accepted at face value'],
 14:['A model may propose a class. Amounts come from rules, and final classes from an auditor’s decision','Amounts must follow rules and citations','An adjustment that cannot be explained'],
 15:['Do not rename fields or change paths without a new format version','Unrecognized fields are dropped','A populated field the evaluation ignores'],
 16:['Count a fact once when the same record arrives more than once','Insureds resend records, and bundles overlap','Payroll or payments counted twice'],
 17:['Use a correcting record in place of the record it corrects, and keep both as evidence','Amended filings, corrected wage statements and reissued certificates replace earlier ones','A superseded figure used in premium'],
 18:['Check that totals agree with their detail and that printed periods and identifiers match the content','Hand-prepared and re-keyed records carry errors','A mistyped total or mislabeled period taken as fact']};
const SOURCE_CLASS = {document:'Document',policy_system:'Policy system',billing_system:'Billing system',underwriting_system:'Underwriting system',claims_system:'Claims system',audit_workflow:'Audit workflow log',reference_data:'Reference data',external:'External',derived:'Derived by the system'};
const DOC_TYPES = {"wc_information_page":"Information page","gl_declarations":"GL declarations","endorsement":"Endorsement","cancellation_notice":"Cancellation notice","audit_request":"Audit request","premium_estimate":"Premium estimate","prior_audit_report":"Prior audit report","audit_activity_log":"Audit activity log","voluntary_audit_form":"Insured payroll report","payroll_register":"Payroll record","time_and_overtime_record":"Time record","tip_report":"Tip report","irs_941":"Form 941","irs_941x":"Form 941-X","irs_940":"Form 940","irs_w2":"Form W-2","irs_w3":"Form W-3","irs_1096":"Form 1096","irs_1099_nec":"Form 1099-NEC","irs_1099_misc":"Form 1099-MISC","irs_w9":"Form W-9","state_ui_wage_report":"State wage report","state_fund_report":"State fund report","tax_return_business":"Business tax return","sales_record":"Sales record","financial_statement":"Financial statement","general_ledger":"General ledger","job_cost_report":"Job cost report","bank_statement":"Bank statement","subcontract_agreement":"Subcontract","staffing_invoice":"Staffing invoice or agreement","service_agreement":"Service agreement","independent_contractor_agreement":"Contractor agreement","apprentice_agreement":"Apprentice agreement","lease_agreement":"Lease","subcontractor_invoice":"Subcontractor invoice","supplier_invoice":"Supplier invoice","settlement_statement":"Settlement statement","certificate_of_insurance":"Certificate of insurance","coverage_exemption":"Exemption","officer_record":"Officer record","business_registration":"State registration","license_record":"Contractor licence","business_license":"Business licence","carrier_registration":"Carrier registration","job_description":"Job description","jobsite_records":"Job or location list","travel_records":"Mileage log","fuel_tax_return":"Fuel tax return","certified_payroll":"Certified payroll","first_report_of_injury":"Report of injury","correspondence":"Correspondence","return_receipt":"Return receipt","portal_entry":"Portal entry","blank_page":"Blank page","other":"Other"};
const RESOLUTION = {requested_record:'The record is requested from the insured',used_independent_source:'An independent source is used in its place',counted_once:'The fact is counted once',used_correction:'The correcting record is used, and the original kept as evidence',corrected_value:'The value is corrected from its detail',sent_for_review:'Sent to the auditor for a decision',no_effect:'Recorded as context, with no effect on premium'};

const fmtMoney = v => (v<0?'-':'') + Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const human = k => { const s = String(k).replace(/_/g,' '); return s.charAt(0).toUpperCase() + s.slice(1); };
const typo = s => String(s ?? '').replace(/(\w)'(\w)/g,'$1’$2');

// ---------------------------------------------------------------- field definitions
const FIELD_INDEX = K.fields.map(f => ({f, p: f.path.split(' ')[0].replace(/^result\./,'')})).sort((a,b)=>b.p.length-a.p.length);
function fieldFor(path){
  const norm = path.replace(/^result\./,'').replace(/\[[^\]]*\]/g,'[]');
  for (const {f,p} of FIELD_INDEX){ if (norm === p || norm.startsWith(p + '.') || norm.startsWith(p.replace(/\[\]$/,'') + '[]') || norm === p.replace(/\[\]$/,'')) return f; }
  return null;
}
function defHtml(f){
  if (!f) return '';
  const chip = (t)=>t?`<span class="tag">${esc(t)}</span>`:'';
  let h = `<div class="def"><div class="meta-row">${chip(f.id)}${chip(f.role)}${chip(f.needed)}</div><p>${esc(typo(f.definition))}</p>`;
  if (f.why) h += `<h4>Why it matters</h4><p>${esc(typo(f.why))}</p>`;
  if (f.stated) h += `<h4>When stated</h4><p>${esc(typo(f.stated))}</p>`;
  if (f.not_stated) h += `<h4>When not stated</h4><p>${esc(typo(f.not_stated))}</p>`;
  if (f.primary) h += `<h4>Where it comes from</h4><p>${esc(typo(f.primary))}${f.alternate?'. Also: '+esc(typo(f.alternate)):''}</p>`;
  if (f.allowed) h += `<h4>Format</h4><p style="font-family:var(--mono);font-size:13px">${esc(f.allowed)}</p>`;
  if (f.findings) h += `<h4>Findings it feeds</h4><p>${esc(f.findings)}</p>`;
  if (f.guidance) h += `<h4>Guidance</h4><p>${esc(typo(f.guidance))}</p>`;
  return h + '</div>';
}
function infoBtn(kind, key, label){ return `<button class="info" data-info="${kind}" data-key="${esc(key)}" aria-label="About ${esc(label)}">i</button>`; }

// ---------------------------------------------------------------- drawer
let selectedBox = null;
function openPanel(title, html, el){
  document.getElementById('dr-title').textContent = title;
  document.getElementById('dr-body').innerHTML = html;
  if (selectedBox) selectedBox.classList.remove('sel');
  selectedBox = el || null; if (selectedBox && selectedBox.classList.contains('box')) selectedBox.classList.add('sel');
  const d = document.getElementById('drawer'); d.classList.add('open'); d.setAttribute('aria-hidden','false');
  document.getElementById('scrim').classList.add('open'); document.getElementById('dr-close').focus();
}
function closeDrawer(){
  const d = document.getElementById('drawer'); d.classList.remove('open'); d.setAttribute('aria-hidden','true');
  document.getElementById('scrim').classList.remove('open');
  if (selectedBox){ selectedBox.classList.remove('sel'); selectedBox.focus(); selectedBox = null; }
}
function valuePanel(item, el){
  const {env, label, path} = item, s = env && env.source, ai = s && s.source_class === 'document';
  let b = `<div class="dr-kind${ai?' ai':''}">${ai?SPARK+' Extracted from a document':(s?SYS+' From '+esc((SOURCE_CLASS[s.source_class]||s.source_class).toLowerCase()):'No value')}</div>`;
  if (!env || env.status !== 'stated'){
    b += `<div class="dr-row"><span class="lbl">Status</span><div class="raw">${esc(env?env.status.replace(/_/g,' '):'not supplied')}</div></div><p class="muted" style="font-size:13.5px">The value was looked for and not found in the records. The evaluation treats it as indeterminate.</p>`;
  } else {
    b += `<div class="dr-row"><span class="lbl">As printed in the source</span><div class="raw${ai?' ai':''}">${esc(env.raw ?? '(not recorded)')}</div></div>`;
    b += `<div class="dr-row"><span class="lbl">Normalized value</span><div class="raw">${esc(typeof env.value==='object'?JSON.stringify(env.value):String(env.value))}</div></div>`;
    if (env.confidence != null) b += `<div class="dr-row"><span class="lbl">Extraction confidence ${Math.round(env.confidence*100)} percent</span><div class="meter"><i style="width:${env.confidence*100}%"></i></div></div>`;
    if (s){
      const d = s.document_id ? current.docs[s.document_id] : null;
      let rows = `<dt>Source</dt><dd>${esc(SOURCE_CLASS[s.source_class]||s.source_class)}</dd>`;
      if (s.document_id) rows += `<dt>Document</dt><dd>${esc(s.document_id)}</dd>`;
      if (d) rows += `<dt>File</dt><dd>${esc(d.file)}</dd><dt>Type</dt><dd>${esc(DOC_TYPES[d.type]||human(d.type))}${d.rendering!=='native'?', '+esc(d.rendering.replace('_',' ')):''}</dd>`;
      if (s.page) rows += `<dt>Page</dt><dd>${s.page}</dd>`;
      if (s.box) rows += `<dt>Box</dt><dd>${s.box.map(v=>Math.round(v*10)/10).join(', ')}</dd>`;
      if (s.sheet) rows += `<dt>Sheet</dt><dd>${esc(s.sheet)}</dd>`;
      if (s.cell) rows += `<dt>Cell</dt><dd>${esc(s.cell)}</dd>`;
      if (s.system_file) rows += `<dt>Extract</dt><dd>${esc(s.system_file)}</dd>`;
      if (s.record_id) rows += `<dt>Record</dt><dd>${esc(s.record_id)}</dd>`;
      if (s.note) rows += `<dt>Note</dt><dd>${esc(s.note)}</dd>`;
      b += `<div class="dr-row src"><span class="lbl">Where it came from</span><dl>${rows}</dl></div>`;
      if (s.box) b += `<p class="muted" style="font-size:12.5px;margin:-4px 0 14px">The box gives left, top, right and bottom, in points from the top left of the page.</p>`;
    }
  }
  b += `<div class="dr-row"><span class="lbl">Payload path</span><div class="path">${esc(path)}</div></div>`;
  const f = fieldFor(path);
  if (f) b += `<div style="border-top:1px solid var(--rule);margin-top:16px;padding-top:6px"><span class="lbl">What this field is</span>${defHtml(f)}</div>`;
  openPanel(label, b, el);
}

// ---------------------------------------------------------------- sections
const NAV = [
 ['overview','Overview'],['process','The audit process'],['rules','Rules and jurisdictions'],['premium','How premium is built'],['sources','Data sources'],
 ['reference','Reference data'],['format','Payload and result'],['findings','Findings, checks and data quality'],['engine','The audit engine'],['architecture','Architecture and interfaces'],['mdm','Master data management (MDM)'],['parties','Party intelligence'],['cases','The example cases'],['examples','Examples'],['networks','Party networks']];

function sOverview(){
  return `<div class="doc"><h2>Premium audit</h2>
  <p class="lede">A premium audit is the review, after a policy ends, that replaces the insured’s estimated exposure with the actual exposure and recalculates the premium. The insured then pays an additional premium or receives a return premium. This page describes how an AI-assisted audit reads the insured’s records, applies the rules, and explains every figure it produces.</p>
  <h3>Estimate first, audit after</h3>
  <p>Workers’ compensation and general liability premiums are a rate multiplied by a measure of the size of the business, the exposure. Nobody knows the year’s exposure when the policy starts, so the insured gives an estimate and the carrier charges a deposit on it. After the policy ends, the audit measures the actual exposure and sets the final premium.</p>
  <div class="fig">${svgLifecycle()}</div>
  <p class="cap">The estimate sets the deposit at the start. The audit after the policy ends sets the final premium, and the difference is billed or refunded.</p>
  <h3>An illustration</h3>
  <p>The rates below are illustrative. They are not filed rates for any state.</p>
  <div class="tbl-wrap"><table><thead><tr><th>Item</th><th>Estimate</th><th>Audit finding</th><th class="num">Rate per 100</th><th class="num">At estimate</th><th class="num">At audit</th></tr></thead><tbody>
   <tr><td>Plumbing payroll</td><td>500,000</td><td>650,000</td><td class="num">5.00</td><td class="num">25,000</td><td class="num">32,500</td></tr>
   <tr><td>Clerical payroll</td><td>100,000</td><td>60,000</td><td class="num">0.20</td><td class="num">200</td><td class="num">120</td></tr>
   <tr><td>Uninsured labor-only subcontractor, 120,000 paid</td><td>Not reported</td><td>108,000 charged as plumbing payroll, 90 percent of the price</td><td class="num">5.00</td><td class="num">0</td><td class="num">5,400</td></tr>
   <tr><td><b>Total before modifiers and charges</b></td><td></td><td></td><td></td><td class="num"><b>25,200</b></td><td class="num"><b>38,020</b></td></tr></tbody></table></div>
  <p>Payroll grew, part of the office payroll had been estimated too high, and a subcontractor had no coverage of its own. The audit produces an additional premium of 12,820 before experience modification, discounts and state charges.</p>
  <h3>Why estimates and audits differ</h3>
  <p>Some differences are honest. Businesses grow or shrink, hire for new work, or start operations in another state. Others come from misreading the rules, such as paying a supervisor who works on job sites entirely through the clerical class. Some is deliberate: understated payroll, cash pay, or employees treated as independent contractors. Understated exposure means the carrier carried risk it was not paid for. Overstated exposure means the insured paid for risk that did not exist. The audit corrects errors in both directions.</p>
  <h3>Kinds of audit</h3>
  <div class="tbl-wrap"><table><thead><tr><th>Audit type</th><th>How it works</th><th>Where it is used</th></tr></thead><tbody>
   <tr><td>Field</td><td>An auditor visits the insured, or meets online, and examines the books and records</td><td>Larger or more complex accounts</td></tr>
   <tr><td>Telephone or virtual</td><td>The auditor interviews the insured and reviews records sent electronically</td><td>Mid-size accounts</td></tr>
   <tr><td>Mail or voluntary</td><td>The insured completes a self-audit form and sends supporting records</td><td>Small accounts</td></tr>
   <tr><td>Waived or estimated</td><td>No audit is performed, or the carrier estimates from available information</td><td>Very small accounts, or when the insured does not respond</td></tr></tbody></table></div>
  <h3>What the system does, and what people decide</h3>
  <p>The system reads every record received, classifies each document, extracts the facts with their sources, links them into one case, and runs the audit rules. It returns one outcome, the findings with citations, the premium with every rating step shown, and the judgments an auditor must confirm. Amounts come from rules. A model may propose a class or point to a passage, and a person decides. Every value can be traced to the page or cell it came from.</p>
  <div class="tbl-wrap"><table><thead><tr><th>Term</th><th>Meaning</th></tr></thead><tbody>
   <tr><td>Exposure</td><td>The quantity the rate is applied to: payroll, gross sales, cost of subcontracted work, floor area, units or admissions</td></tr>
   <tr><td>Premium basis</td><td>The kind of exposure a class uses. Workers’ compensation uses payroll per 100. General liability uses the basis set for each class</td></tr>
   <tr><td>Class code</td><td>A code that describes a type of business or work and carries its own rate</td></tr>
   <tr><td>Deposit premium</td><td>The premium charged at the start on estimated exposure</td></tr>
   <tr><td>Final premium</td><td>The premium recalculated on audited exposure</td></tr>
   <tr><td>Additional or return premium</td><td>The difference between final premium and what was already billed</td></tr></tbody></table></div></div>`;
}

function svgLifecycle(){
  const st = [['Estimate','The insured estimates','the year’s exposure'],['Deposit','The carrier bills','premium on the estimate'],['Policy year','The business','operates'],['Audit','Records show the','actual exposure'],['Adjustment','Final premium,','billed or refunded']];
  const w = 172, gap = 24; let s = `<svg viewBox="0 0 ${st.length*(w+gap)-gap+4} 104" role="img" aria-label="Premium audit lifecycle"><defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" class="sv-head"/></marker></defs>`;
  st.forEach(([t,d1,d2],i)=>{ const x = 2+i*(w+gap), dark = i===3;
    s += `<rect x="${x}" y="10" width="${w}" height="84" rx="5" class="${dark?'sv-ink':'sv-tint'}"/><text x="${x+14}" y="38" class="${dark?'sv-w':'sv-t'}">${t}</text><text x="${x+14}" y="60" class="${dark?'sv-ws':'sv-s'}">${d1}</text><text x="${x+14}" y="77" class="${dark?'sv-ws':'sv-s'}">${d2}</text>`;
    if (i<st.length-1) s += `<path d="M${x+w+2} 52H${x+w+gap-3}" class="sv-line" marker-end="url(#ah)"/>`; });
  return s + '</svg>';
}

function sProcess(){
  const stages = [['Selection','The carrier decides whether to audit and assigns field, telephone, mail or waived, from premium size, class, prior results and state requirements','Audit department, sometimes an outside firm'],
   ['Request','The insured receives a letter listing the records required and a deadline. Mail audits include a self-audit form','Carrier or audit firm'],
   ['Collection','The insured sends records by portal, email, post or during a visit. The carrier follows up on missing items','Insured, often with its accountant or agent'],
   ['Review','Completeness is checked, sources are reconciled, classes assigned, inclusions, exclusions and limits applied, and exposure allocated by state','Auditor, supported by the system'],
   ['Report','Exposure by state and class is recorded with findings and the records relied on','Auditor'],
   ['Quality review','A supervisor reviews a sample of reports, or every report above a threshold','Audit supervisor'],
   ['Billing','Premium is recalculated, and a final audit endorsement and invoice or refund issued','Policy and billing systems'],
   ['Dispute','The insured or agent challenges the result. The carrier reviews and may revise. Unresolved disputes can go to the state’s appeal process','Insured, carrier, regulator or bureau'],
   ['Reporting','Audited exposure is reported to the rating bureau, and findings go to underwriting for renewal','Carrier']];
  const Q = [['Scope and setup',[[1,'Who is covered?'],[2,'Which period?'],[3,'Which rules apply?']]],['Evidence',[[4,'Are the records complete for the whole period?'],[5,'Do independent sources agree?']]],
   ['Exposure',[[6,'Who counts as a worker for premium?'],[7,'What counts as exposure?'],[8,'Where was the work done?'],[9,'Which class?']]],['Result',[[10,'What is the final premium, and how does it differ from the estimate?'],[11,'What happens next?']]]];
  const QT = [['Who is covered?','Declarations, named insured endorsement, tax filings by employer number','Payroll from an entity not on the policy is charged, or an entity’s payroll is missed'],
   ['Which period?','Declarations, cancellation notice, endorsements','Exposure counted outside the policy dates, or the wrong rates after a mid-term change'],
   ['Which rules apply?','Information page Item 3, rating worksheet','The wrong manual is applied to every later step'],
   ['Are the records complete for the whole period?','Request letter against records received, by quarter and record type','Exposure understated by missing months'],
   ['Do independent sources agree?','Payroll register, Form 941, state wage reports, W-2 and W-3, ledger, tax return','Understated payroll or sales goes unnoticed'],
   ['Who counts as a worker for premium?','Payroll register, 1099s, subcontractor invoices, certificates, officer list, staffing invoices','Uninsured subcontractors, independent contractors and officers wrongly charged or missed'],
   ['What counts as exposure?','Pay by type, overtime records, tip reports, expense records, sales journals, job cost','Overtime, tips, allowances or sales included or excluded against the rules'],
   ['Where was the work done?','State wage reports, job lists, location schedules, travel records','Exposure under the wrong state’s rates, or unlisted states and federal exposure missed'],
   ['Which class?','Job descriptions, payroll by job, operations description, licences, prior audit','Payroll charged at the wrong rate'],
   ['What is the final premium?','Rating worksheet, policy factors, audited exposure','A wrong bill or refund, or wrong data sent to the bureau'],
   ['What happens next?','Outcome, findings, flags','Coverage gaps and repeated understatement continue into the next term']];
  return `<div class="doc"><h2>The audit process</h2><p class="lede">A final audit runs from the carrier’s decision to audit through to billing, any dispute, and reporting to the rating bureau. Most states require the workers’ compensation audit to be completed within a set time after the policy expires or is cancelled.</p>
  <div class="tbl-wrap"><table><thead><tr><th>Stage</th><th>What happens</th><th>Who acts</th></tr></thead><tbody>${stages.map(r=>`<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div>
  <h3>The eleven audit questions</h3><p>A complete audit answers eleven questions, each with documented evidence. The system finds those answers in the records, computes what follows from them, and says plainly which answers are missing.</p>
  <div class="fig"><div class="q-grid">${Q.map(([h,qs])=>`<div class="q-col"><h4>${h}</h4>${qs.map(([n,t])=>`<div class="q"><b>Question ${n}</b>${t}</div>`).join('')}</div>`).join('')}</div></div>
  <p class="cap">The questions group into four stages. An error in an early stage carries into every later answer.</p>
  <div class="tbl-wrap"><table><thead><tr><th>#</th><th>Question</th><th>What proves it</th><th>Effect of a wrong answer</th></tr></thead><tbody>${QT.map((r,i)=>`<tr><td>${i+1}</td><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div></div>`;
}

const TILE = {AK:[1,1],ME:[1,12],VT:[2,11],NH:[2,12],WA:[3,2],ID:[3,3],MT:[3,4],ND:[3,5],MN:[3,6],IL:[3,7],WI:[3,8],MI:[3,9],NY:[3,10],RI:[3,11],MA:[3,12],OR:[4,2],NV:[4,3],WY:[4,4],SD:[4,5],IA:[4,6],IN:[4,7],OH:[4,8],PA:[4,9],NJ:[4,10],CT:[4,11],CA:[5,2],UT:[5,3],CO:[5,4],NE:[5,5],MO:[5,6],KY:[5,7],WV:[5,8],VA:[5,9],MD:[5,10],DE:[5,11],AZ:[6,3],NM:[6,4],KS:[6,5],AR:[6,6],TN:[6,7],NC:[6,8],SC:[6,9],DC:[6,10],OK:[7,5],LA:[7,6],MS:[7,7],AL:[7,8],GA:[7,9],HI:[8,1],TX:[8,5],FL:[8,10]};
const PRICING = {loss_cost:'Advisory loss costs. Carriers apply their own multiplier',pure_premium:'Pure premiums. Carriers apply their own multiplier',rate:'Administered rates. Carriers may deviate',none:'State fund only'};
function sRules(){
  const tiles = K.jurisdictions.map(j=>{ const [r,c] = TILE[j.state]||[1,1]; return `<button class="tile ${j.market}" style="grid-row:${r};grid-column:${c}" data-state="${j.state}" aria-label="${esc(j.name)}">${j.state}</button>`; }).join('');
  return `<div class="doc"><h2>Rules and jurisdictions</h2><p class="lede">The rules that decide an audit come from a rating manual chosen by line of business and state, in the edition in force when the policy took effect. Rules are stored by line, state and effective date, and each policy takes the edition that matches it.</p>
  <h3>Who sets workers’ compensation rules</h3><p>States supported by the National Council on Compensation Insurance (NCCI) hold about 45 percent of the market. Eleven states with their own rating bureaus hold about half. In four states a state fund writes all workers’ compensation, and private carriers do not.</p>
  <div class="fig"><div class="tiles">${tiles}</div><div class="key"><span><i style="background:var(--box)"></i>NCCI</span><span><i style="background:var(--ink)"></i>Independent bureau</span><span><i style="background:var(--hold-wash);outline:1px dashed var(--hold);outline-offset:-2px"></i>State fund only</span></div><div class="state-card" id="state-card"><span class="muted">Select a state to see its bureau, what the bureau publishes and its filing cycle.</span></div></div>
  <p class="cap">Each group needs its own rule set. One NCCI rule core, with a table of exceptions for each state, covers every NCCI state.</p>
  <p>Pennsylvania and Delaware use a classification system that differs from NCCI’s. California, New Jersey and New York also run their own systems. Every class code is stored with its state, and codes are compared across states only through a crosswalk table.</p>
  <h3>Where state rules differ</h3>
  <div class="tbl-wrap"><table><thead><tr><th>Rule</th><th>General NCCI treatment</th><th>Known state differences</th></tr></thead><tbody>
   <tr><td>Overtime</td><td>The extra pay for overtime is excluded when records show it separately by employee</td><td>Pennsylvania, Delaware and Nevada do not allow the exclusion</td></tr>
   <tr><td>Tips</td><td>Tips received by employees are excluded</td><td>Delaware and Pennsylvania include tips up to the federal minimum wage</td></tr>
   <tr><td>Service charges</td><td>Included as payroll for policies effective on or after 1 January 2024</td><td>Oregon applies its own law to tips</td></tr>
   <tr><td>Officer limits</td><td>Minimum and maximum payroll for officers, set by state</td><td>Amounts differ in every state, and some states publish annual figures</td></tr>
   <tr><td>Uninsured subcontractors</td><td>Charged on payroll, or on a minimum share of the price when payroll is not available (Rule 2-H): 90 percent for labor only, 50 percent for labor and materials, a third for equipment with operator</td><td>Florida filed its own changes to Rule 2-H</td></tr>
   <tr><td>Audit noncompliance charge</td><td>Up to two times the estimated annual premium, after at least two attempts to obtain records</td><td>Montana and Nevada use one times</td></tr></tbody></table></div>
  <h3>Stop gap in state fund states</h3><p>Private policies for employers with work in a state fund state carry an employers liability endorsement for that state, known as stop gap. The audit measures payroll for work in the scheduled state and applies the carrier’s own stop gap rate. That payroll takes no workers’ compensation premium, because the state fund charges for it.</p>
  <h3>Federal programs</h3><p>Some work falls under federal compensation acts: the Longshore and Harbor Workers’ Compensation Act for work on or near navigable waters, the Jones Act for seamen, and the Federal Employers’ Liability Act for railroad workers. A policy covers these only through an endorsement. The system flags payroll that suggests federal exposure, and an auditor decides how it is classified.</p>
  <h3>General liability</h3><p>Most carriers rate commercial general liability on the ISO Commercial Lines Manual, as filed or with their own deviations. Each class carries one premium basis, and the class decides what the auditor measures. Uninsured subcontractor treatment and payroll definitions are carrier rules, held as configuration for each carrier.</p>
  <div class="tbl-wrap"><table><thead><tr><th>Premium basis</th><th>What is measured</th><th>Typical classes</th></tr></thead><tbody>
   <tr><td>Gross sales</td><td>Total charged for goods, products, operations and rentals, per 1,000, less sales tax, returns and other exclusions</td><td>Manufacturing, retail, restaurants</td></tr>
   <tr><td>Payroll</td><td>Total wages, per 1,000, with the class’s own inclusion rules</td><td>Contractors and service businesses</td></tr>
   <tr><td>Total cost</td><td>Total cost of all work let or sublet, including labor, materials and equipment, per 1,000</td><td>General contractors who subcontract work</td></tr>
   <tr><td>Area, units, admissions</td><td>Floor area per 1,000 square feet, counted items, or people admitted</td><td>Premises, apartments, venues</td></tr></tbody></table></div></div>`;
}

function sPremium(){
  return `<div class="doc"><h2>How premium is built</h2><p class="lede">The audit replaces estimated exposure with audited exposure and runs the policy’s rating steps again. Workers’ compensation follows the steps below in order.</p>
  <ol class="flow">
   <li><b>Manual premium</b>For each state and class, audited payroll divided by 100 times the class rate</li>
   <li><b>Per capita and flat charges</b>For classes not rated on payroll</li>
   <li><b>Employers liability increased limits</b>Where the policy carries them</li>
   <li><b>Experience modification</b>A factor comparing the employer’s loss history with the average for its classes and size</li>
   <li><b>Schedule rating</b>Credits or debits where the state and carrier allow them. The result is standard premium</li>
   <li><b>Premium discount</b>A reduction for size, taken band by band. It does not apply under a retrospective rating plan</li>
   <li><b>Expense constant, terrorism and catastrophe charges, assessments</b>Flat and per-payroll charges</li>
   <li><b>Minimum premium</b>The higher of the computed premium and the policy minimum</li>
   <li><b>Adjustment</b>Final premium less the deposit and any interim billing. A positive figure is billed, a negative one refunded</li></ol>
  <p class="cap">Money is rounded to the cent at the end of each step. Amounts are carried as decimals throughout.</p>
  <h3>General liability</h3><p>Each class’s exposure is divided by 1,000, or used as a count, and multiplied by the carrier rate: the premises and operations loss cost plus the products and completed operations loss cost, times the carrier’s multiplier. The carrier’s minimum premium applies.</p>
  <h3>Loss-sensitive plans</h3><p>Larger accounts may be rated under a retrospective plan. The audit produces the audited standard premium, and the plan computes the final cost from losses after the rating period.</p>
  <h3>Cancelled policies and noncompliance</h3><p>A cancelled policy is audited for the period it was in force. When the insured sends no records after the required attempts, and the policy carries the audit noncompliance charge endorsement, the charge applies in place of an audit. An audit later replaces it if the insured supplies the records.</p>
  <p>Each example’s result shows every step with its figures. Select a step there to see the calculation and the reference figures behind it.</p></div>`;
}

function sSources(){
  const DT = [['Information page and declarations','Named insureds, period, states, classes, estimated exposure, rates'],['Endorsements','Form number, effective date, change'],['Self-audit form','Totals by class, officers, subcontractors, signature'],
   ['Payroll register','Employee, period, pay type, hours, gross, job, work state'],['Form 941','Employer number, quarter, wages and tips, taxable wages'],['State wage report','State, quarter, total wages, wages per employee'],
   ['Forms W-2 and W-3','Wages for the year, employer number'],['Form 1099-NEC','Payer, recipient, nonemployee compensation'],['Business tax return','Gross receipts, officer compensation, wages, contract labor'],
   ['General ledger','Account, period, amount'],['Sales journal or sales tax return','Period, gross sales, sales tax'],['Job cost report','Job, location, labor, materials, subcontract cost'],
   ['Subcontract agreement','Parties, scope, price, labor and materials split'],['Subcontractor invoice','Subcontractor, date, amount, work dates'],['Certificate of insurance','Insured named, coverage types, dates'],
   ['State exemption certificate','Holder, state, exemption type, dates'],['Officer record','Name, title, ownership, election'],['Time and overtime records','Regular and overtime hours and pay'],
   ['Tip report','Period, tips reported'],['Job description','Title, duties, work location'],['Staffing invoice or agreement','Firm, period, hours or amount'],['Letters and emails','Statements by the insured or agent']];
  const P = [['Receive','Each file is fingerprinted. Duplicates are kept once'],['Read text','Scans, faxes and photos are read into text with page positions. Low-quality pages go to review'],['Read spreadsheets','Values and formulas kept apart. Hidden rows and sheets flagged'],
   ['Split','Bundles are split into logical documents by form headers, page footers and period changes'],['Classify','Each document gets a type and confidence. Rules first, a model as fallback, review below a threshold'],
   ['Extract','Fields with value, status, confidence and citation, by a schema for each document type'],['Normalize','Dates, amounts, states and quarters in one format'],
   ['Link','Entities by employer number first and name second. People by name and masked identifier'],['Evaluate','Deterministic rules give findings, outcome, flags and premium'],['Review','An auditor accepts, corrects or rejects. Every correction is kept']];
  return `<div class="doc"><h2>Data sources</h2><p class="lede">The evaluation reads one combined record, the payload, built from three classes of source. Every value in it records where it came from.</p>
  <div class="fig">${svgSources()}</div><p class="cap">Documents give what the insured actually paid and did. Carrier systems give what the policy says. Reference data gives the rules and rates in force.</p>
  <h3>Documents from the insured</h3><div class="tbl-wrap"><table><thead><tr><th>Document</th><th>Facts it gives</th></tr></thead><tbody>${DT.map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</tbody></table></div>
  <h3>Carrier systems</h3><div class="tbl-wrap"><table><thead><tr><th>System</th><th>Facts it gives</th></tr></thead><tbody>
   <tr><td>Policy</td><td>Named insureds, period, cancellation, states, classes, estimates, rates, rating factors, endorsements</td></tr><tr><td>Billing</td><td>Deposit, installments, interim and monthly report billing</td></tr>
   <tr><td>Underwriting</td><td>Submission answers and the operations described when the policy was written</td></tr><tr><td>Claims</td><td>Claimant, employer entity, occupation, date and state, with no medical detail</td></tr>
   <tr><td>Audit workflow</td><td>Records requested, contact attempts and replies</td></tr><tr><td>Prior audit</td><td>Last period’s exposure and findings, as context</td></tr></tbody></table></div>
  <h3>From documents to facts</h3><div class="fig">${svgPipeline(P)}</div>
  <div class="tbl-wrap"><table><thead><tr><th>Stage</th><th>What it does</th></tr></thead><tbody>${P.map(r=>`<tr><td><b>${r[0]}</b></td><td>${r[1]}</td></tr>`).join('')}</tbody></table></div>
  <p>Personal identifiers are masked at extraction. Only the last four digits of a Social Security or employer number are kept, and field values stay out of logs.</p></div>`;
}
function svgSources(){
  const L = [['Documents','Records from the insured',true],['Carrier systems','Policy, billing, claims, workflow',false],['Reference data','Rules and rates by date',false]];
  let s = `<svg viewBox="0 0 760 230" role="img" aria-label="Sources of audit data"><defs><marker id="ah2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" class="sv-head"/></marker></defs>`;
  L.forEach(([t,d,ai],i)=>{ const y = 10+i*74; s += `<rect x="2" y="${y}" width="210" height="60" rx="5" class="${ai?'sv-ai':'sv-tint'}"/><text x="16" y="${y+26}" class="sv-t">${t}</text><text x="16" y="${y+45}" class="sv-s">${d}</text><path d="M214 ${y+30}C260 ${y+30} 260 115 296 115" class="sv-line" marker-end="url(#ah2)"/>`; });
  s += `<rect x="300" y="80" width="140" height="70" rx="5" class="sv-ink"/><text x="316" y="104" class="sv-w">Payload</text><text x="316" y="124" class="sv-ws">One record, every</text><text x="316" y="140" class="sv-ws">value sourced</text>`;
  s += `<path d="M442 115H486" class="sv-line" marker-end="url(#ah2)"/><rect x="490" y="80" width="120" height="70" rx="5" class="sv-tint"/><text x="504" y="110" class="sv-t">Evaluation</text><text x="504" y="130" class="sv-s">Ten checks, rules</text>`;
  s += `<path d="M612 115H648" class="sv-line" marker-end="url(#ah2)"/><rect x="652" y="80" width="104" height="70" rx="5" class="sv-tint"/><text x="666" y="110" class="sv-t">Result</text><text x="666" y="130" class="sv-s">Explained</text>`;
  return s + '</svg>';
}
function svgPipeline(P){
  const w = 136, h = 50, gx = 14, per = 5; let s = `<svg viewBox="0 0 ${per*(w+gx)} 150" role="img" aria-label="Document pipeline"><defs><marker id="ah3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" class="sv-head"/></marker></defs>`;
  P.forEach(([t],i)=>{ const row = Math.floor(i/per), col = i%per, x = col*(w+gx)+2, y = 10+row*80, dark = t==='Evaluate', ai = t==='Extract';
    s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5" class="${dark?'sv-ink':ai?'sv-ai':'sv-tint'}"/><text x="${x+12}" y="${y+21}" class="sv-s" style="${dark?'fill:var(--sheet)':''}">${i+1}</text><text x="${x+12}" y="${y+39}" class="${dark?'sv-w':'sv-t'}">${t}</text>`;
    if (col<per-1 && i<P.length-1) s += `<path d="M${x+w+1} ${y+h/2}H${x+w+gx-3}" class="sv-line" marker-end="url(#ah3)"/>`;
    else if (i<P.length-1) s += `<path d="M${x+w/2} ${y+h+2}V${y+h+12}H${w/2+2}V${y+78}" class="sv-line" marker-end="url(#ah3)"/>`; });
  return s + '</svg>';
}

function sReference(){
  const opts = K.jurisdictions.map(j=>`<option value="${j.state}">${esc(j.name)}</option>`).join('');
  return `<div class="doc"><h2>Reference data</h2><p class="lede">The rules and rates the evaluation reads are held as reference tables, each described by metadata: its key, its columns, their types and allowed values, and whether rows are dated. Licensed rating data loads into the same tables without changes to the evaluation.</p>
  <h3>Lookup by date</h3><p>A row applies to a policy when its effective date is on or before the policy effective date, and its expiration date is blank or on or after it. Each state’s tables follow its filing cycle, so a policy written in March in Georgia takes the edition that began on 1 March.</p>
  <h3>Figures in this page</h3><p>The reference figures behind the examples are approximations set near published levels, used to demonstrate the method. Formats, codes, field names and effective date ranges follow the published structure. Every row records its provenance, and rows still to be confirmed against the licensed manuals are marked.</p>
  <div class="tbl-wrap"><table><thead><tr><th>Mark</th><th>Meaning</th></tr></thead><tbody>
   <tr><td><span class="prov public_fact">Public fact</span></td><td>Taken from a public filing, order, notice, plan or manual page</td></tr>
   <tr><td><span class="prov approximation">Approximation</span></td><td>A figure set near published levels</td></tr>
   <tr><td><span class="prov confirm">To confirm</span></td><td>A code, wording or rule still to be checked against the licensed manual</td></tr></tbody></table></div>
  <h3>The tables</h3><div class="tbl-wrap"><table><thead><tr><th>Table</th><th>Holds</th><th>Dated</th></tr></thead><tbody>${K.ref_tables.map(t=>`<tr><td style="font-family:var(--mono);font-size:13px">${esc(t.table)}</td><td>${esc(typo(t.description))}</td><td>${t.dated?'Yes':'No'}</td></tr>`).join('')}</tbody></table></div>
  <h3>State lookup</h3><p>Every state and DC, with its rating organization, what it publishes, and its usual filing cycle.</p>
  <div class="fig"><label class="lbl" for="state-sel">State</label><select id="state-sel" style="display:block;margin-top:4px;font:inherit;padding:7px;border:1px solid var(--rule);border-radius:4px;background:var(--sheet);color:var(--ink)">${opts}</select><div class="state-card" id="state-card2"></div></div></div>`;
}
function stateCard(code){
  const j = K.jurisdictions.find(x=>x.state===code); if (!j) return '';
  const cyc = j.loss_cost_cycle ? new Date('2025-'+j.loss_cost_cycle+'T00:00:00').toLocaleDateString('en-US',{month:'long',day:'numeric'}) : 'None';
  const cases = DATA.filter(d=>d.payload && JSON.stringify([d.payload.policy.states_3a, d.payload.policy.stop_gap_states||[]]).includes('"'+code+'"')).map(d=>d.label);
  return `<b>${esc(j.name)}</b><dl><dt>Rating organization</dt><dd>${esc(j.bureau==='STATE_FUND'?'State fund':j.bureau)}</dd><dt>Market</dt><dd>${esc(human(j.market))}</dd><dt>Publishes</dt><dd>${esc(PRICING[j.pricing_type]||j.pricing_type)}</dd><dt>Filing cycle</dt><dd>${esc(cyc)}</dd>${cases.length?`<dt>Examples</dt><dd>${esc(cases.join(', '))}</dd>`:''}</dl>`;
}

function sFormat(){
  return `<div class="doc"><h2>Payload and result</h2><p class="lede">The evaluation reads one payload for each line of business and returns one result. Both carry a format version, and a payload that fails validation is rejected with the failing path.</p>
  <h3>How every value is recorded</h3><p>Every fact in the payload is an envelope with five parts. It keeps what the source said beside what the system took it to mean, so any figure can be traced to the page or cell it came from.</p>
  <div class="tbl-wrap"><table><thead><tr><th>Part</th><th>Content</th></tr></thead><tbody>
   <tr><td>status</td><td>stated, not stated, not extractable, or not returned</td></tr><tr><td>raw</td><td>The value exactly as it appears in the source</td></tr>
   <tr><td>value</td><td>The normalized value: a number, date, true or false, text or code</td></tr><tr><td>confidence</td><td>The extractor’s confidence from 0 to 1. Empty for system and reference values</td></tr>
   <tr><td>source</td><td>The source class, and the document, page and box, the sheet and cell, or the system extract and record</td></tr></tbody></table></div>
  <p>A stated value must carry a value and a source. Every other status carries no value, which the evaluation treats as indeterminate and answers with a records request.</p>
  <h3>The payload</h3><div class="tbl-wrap"><table><thead><tr><th>Section</th><th>Holds</th></tr></thead><tbody>
   <tr><td>header</td><td>Audit and engagement identifiers, policy number, line, audit type, stage, format version</td></tr>
   <tr><td>policy</td><td>Named insureds, period, cancellation, endorsements, states, stop gap and federal endorsements, rating plan, estimates, rating factors, locations</td></tr>
   <tr><td>billing</td><td>Deposit premium and interim billing</td></tr><tr><td>audit_workflow</td><td>Records requested and contact attempts</td></tr>
   <tr><td>records</td><td>Records received and the relations between them, employers found, operations described</td></tr><tr><td>sources</td><td>Payroll and sales totals by independent source and period</td></tr>
   <tr><td>workers, officers</td><td>Each worker with pay components, overtime, class assignments and exception evidence. Officers with elections</td></tr>
   <tr><td>subcontractors, payees_1099, leased_labor, casual_labor</td><td>Payments, coverage and evidence for everyone paid outside payroll</td></tr>
   <tr><td>gl</td><td>General liability basis amounts and subcontracted cost</td></tr><tr><td>jobsites, underwriting, claims, prior_audit</td><td>Locations, submission answers, claims and last period’s audit</td></tr></tbody></table></div>
  <h3>The result</h3><div class="tbl-wrap"><table><thead><tr><th>Group</th><th>Content</th></tr></thead><tbody>
   <tr><td>Results</td><td>Outcome, flags, findings, exposure by state and class, premium with every rating step, records requested, next term estimate</td></tr>
   <tr><td>Provenance</td><td>Run identity and versions, rule editions used for each state</td></tr>
   <tr><td>Traceability</td><td>Cited facts for every finding, the rows each total was computed from, the rule behind each rating step, reconciliations, payroll by state, claims matched</td></tr>
   <tr><td>Trust and review</td><td>The ten checks with the fields each read, the checks before each finding, the fact that would change it, data quality issues, model contributions, human review and lifecycle</td></tr></tbody></table></div>
  <h3>Numbers</h3><ol class="flow">
   <li>Every number is read into a decimal type. Binary floating point is never used for money</li>
   <li>Raw text is normalized: symbols and separators removed, parentheses and trailing minus signs read as negative. A ledger that prints payments as credits gives a positive payment amount</li>
   <li>Money carries at most two decimal places. Rates and factors keep the precision published</li>
   <li>Totals are computed from detail rows. Subtotal rows in a source are compared, never added in</li>
   <li>Partial quarters are cut by pay date from detail records</li>
   <li>The carrier tolerance is applied to the absolute difference</li></ol></div>`;
}

function sFindings(){
  return `<div class="doc"><h2>Findings, checks and data quality</h2><p class="lede">A finding is a difference between what the policy assumed and what the records show, with the amount it changes and the evidence for it. Findings come from ten checks run in a fixed order, and data quality rules govern how the records are read.</p>
  <h3>Findings</h3><div class="tbl-wrap"><table><thead><tr><th>#</th><th>Finding</th><th>How it is detected</th><th>Checks before raising it</th><th>Direction</th></tr></thead><tbody>${Object.entries(FINDINGS).map(([k,f])=>`<tr><td style="font-family:var(--mono)">${k}</td><td><b>${f.name}</b></td><td>${f.how}</td><td>${f.checks}</td><td>${f.dir}</td></tr>`).join('')}</tbody></table></div>
  <h3>The order of checks</h3><p>Each check reads named fields, and a check can stop or route the case before later checks run.</p>
  <ol class="flow">${Object.entries(CHECKS).map(([k,t])=>{ const ex = {setup:'Stops on a missing setup item',completeness:'Exits with records requested, or non-compliant',reconciliation:'Routes to auditor review on an unexplained difference',scope:'Holds unmatched entities for review'}[k]; return `<li><b>${human(k)}</b>${t}${ex?`<span class="ex">${ex}</span>`:''}</li>`; }).join('')}</ol>
  <h3>Outcomes</h3><div class="tbl-wrap"><table><thead><tr><th>Outcome</th><th>Meaning</th></tr></thead><tbody>${Object.values(OUTCOMES).map(o=>`<tr><td><b>${o[0]}</b></td><td>${o[1]}</td></tr>`).join('')}</tbody></table></div>
  <h3>Data quality rules</h3><div class="tbl-wrap"><table><thead><tr><th>#</th><th>Rule</th><th>Why</th><th>Failure it prevents</th></tr></thead><tbody>${Object.entries(DQ).map(([n,r])=>`<tr><td>${n}</td><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div></div>`;
}

function sCases(){
  const app = DATA.filter(d=>!d.payload).map(d=>`<tr><td><b>${esc(d.label)}</b></td><td>${esc(d.insured)}</td><td>${esc(d.mdm_request.states.join(', '))}</td><td>Workers’ compensation, new business application</td><td>None, no audit</td><td>${esc(d.intel.audit_effect.refer_underwriting?'Referred to underwriting':'No action')}</td><td class="num"></td><td><a href="#example-${d.key}-party" data-goto="${d.key}" data-view="party">Open</a></td></tr>`).join('');
  const rows = DATA.filter(d=>d.payload).map(d=>{ const r = d.result, p = d.payload; const fids = [...new Set(r.findings.map(f=>f.finding_id))].sort((a,b)=>+a.slice(1)-+b.slice(1)).join(', ') || 'None';
    const st = p.policy.states_3a.map(s=>s.value).join(', ') + ((p.policy.stop_gap_states||[]).length?' (stop gap '+p.policy.stop_gap_states.map(s=>s.value).join(', ')+')':'');
    return `<tr><td><b>${esc(d.label)}</b></td><td>${esc(d.insured)}</td><td>${esc(st)}</td><td>${p.header.line==='GL'?'General liability':'Workers’ compensation'}, ${esc(p.header.audit_type)}</td><td>${esc(fids)}</td><td>${esc(OUTCOMES[r.outcome.code][0])}</td><td class="num">${fmtMoney(r.premium.adjustment)}</td><td><button class="go" data-goto="${d.key}" data-view="payload">Payload</button><button class="go" data-goto="${d.key}" data-view="result">Result</button></td></tr>`; }).join('');
  return `<div class="doc" style="max-width:1100px"><h2>The example cases</h2><p class="lede">Twenty-four cases show the method end to end: 23 audits and one new business application. Each is built from one known set of true facts, with documents, carrier extracts and reference data derived from them, and deliberate defects planted in the records. The expected payload and result are known before any test runs.</p>
  <div class="tbl-wrap"><table class="case-table"><thead><tr><th>Case</th><th>Insured</th><th>States</th><th>Line and audit</th><th>Findings</th><th>Outcome</th><th class="num">Adjustment</th><th></th></tr></thead><tbody>${rows}${app}</tbody></table></div>
  <p class="cap">The adjustment is the amount still due after the deposit and any interim billing. A negative figure is a return. W19 appears twice: the first audit, and the revision that replaced it after the insured supplied a certificate.</p>
  <h3>What each case tests</h3><div class="tbl-wrap"><table><thead><tr><th>Case</th><th>What it tests</th></tr></thead><tbody>
   ${DATA.filter(d=>!d.key.endsWith('-first')).map(d=>`<tr><td><a href="#example-${d.key}-${d.payload?'result':'party'}" data-goto="${d.key}" data-view="${d.payload?'result':'party'}">${esc(d.label.replace(' revision',''))}</a></td><td>${esc(d.tests||'')}</td></tr>`).join('')}</tbody></table></div></div>`;
}

// ---------------------------------------------------------------- examples
let current = null, registry = [], exState = {key: DATA[0].key, view: 'result'};
function showValue(env){
  const v = env.value; if (v === null || v === undefined) return '';
  if (typeof v === 'number') return Number.isInteger(v) && Math.abs(v) < 10000 && !String(env.raw||'').includes('.') ? String(v) : fmtMoney(v);
  if (typeof v === 'boolean') return v ? 'Yes' : 'No';
  return String(v);
}
// a value may be a plain label or an envelope with status, raw, value, confidence and source
const val = x => (x && typeof x === 'object' && 'value' in x) ? x.value : x;
const cellv = (x, label, path) => (x && typeof x === 'object' && 'status' in x) ? box(x, label, path) : esc(x == null ? '\u2014' : String(x));

function box(env, label, path){
  const id = registry.push({env, label, path}) - 1;
  if (!env || env.status !== 'stated') return `<button class="box empty" data-r="${id}" aria-label="${esc(label)}: ${esc(env?env.status.replace(/_/g,' '):'not supplied')}">${esc(env?env.status.replace(/_/g,' '):'not supplied')}</button>`;
  const ai = env.source && env.source.source_class === 'document';
  const mark = ai ? SPARK : (env.source && env.source.source_class !== 'derived' ? SYS : '');
  return `<button class="box${ai?' ai':''}" data-r="${id}" aria-label="${esc(label)}${ai?', extracted from a document':''}"><span class="v">${esc(showValue(env))}</span><span class="mark">${mark}</span></button>`;
}
function fld(label, env, path){ return `<div class="fld"><label>${esc(label)}${infoBtn('field', path, label)}</label>${box(env,label,path)}</div>`; }
function part(n, title, inner, note, path){ return `<section class="part"><div class="part-h"><span class="n">Part ${n}</span><span>${esc(title)}</span></div>${note?`<p class="part-note">${esc(note)}</p>`:''}${inner}</section>`; }
function lbl(text, path){ return `<div class="lbl" style="margin-top:14px;display:flex;align-items:center">${esc(text)}${path?infoBtn('field', path, text):''}</div>`; }
function th(cols){ return `<thead><tr>${cols.map(c=>`<th class="${c.num?'num':''}">${esc(c.t)}${c.p?infoBtn('field', c.p, c.t):''}</th>`).join('')}</tr></thead>`; }
function table(cols, rows){ return `<div class="tbl-wrap"><table>${th(cols)}<tbody>${rows.join('')}</tbody></table></div>`; }
function docName(id){ const d = current.docs[id]; return d ? d.file : id + ', not received'; }

function renderPayload(){
  const c = current, p = c.payload, pol = p.policy, h = p.header; registry = []; let n = 0, html = '';
  html += `<div class="legend"><span>${SPARK} Extracted from a document</span><span>${SYS} From a carrier system</span><span><span class="box empty" style="width:auto;min-height:0;padding:1px 8px;cursor:default">not stated</span> Looked for and not found</span><span><span class="info" style="cursor:default">i</span> What the field is</span></div>`;
  html += `<div class="sheet"><div class="form-head"><div><h2>${esc(c.insured)}</h2><div class="meta">${esc(c.city)}. ${h.line==='GL'?'General liability':'Workers’ compensation'}, ${esc(h.audit_type)} audit, ${esc(h.stage)} stage</div></div><div class="form-id">${esc(h.audit_id)}<br>Policy ${esc(h.policy_number)}<br>Format ${esc(h.format_version)}</div></div>`;
  let g = '<div class="grid">';
  pol.named_insureds.forEach((ni,i)=>{ g += fld(`Named insured ${i+1}`, ni.name, `policy.named_insureds[${i}].name`) + fld('Employer number', ni.fein, `policy.named_insureds[${i}].fein`); });
  g += fld('Effective date', pol.period.effective_date, 'policy.period.effective_date') + fld('Expiration date', pol.period.expiration_date, 'policy.period.expiration_date');
  g += fld('Cancelled', pol.cancellation.is_cancelled, 'policy.cancellation.is_cancelled');
  if (pol.cancellation.date) g += fld('Cancellation date', pol.cancellation.date, 'policy.cancellation.date');
  g += fld('Rating plan', pol.rating_plan, 'policy.rating_plan');
  pol.states_3a.forEach((s,i)=> g += fld(`Item 3A state ${i+1}`, s, `policy.states_3a[${i}]`));
  g += fld('Item 3C', pol.states_3c.rule, 'policy.states_3c');
  (pol.stop_gap_states||[]).forEach((s,i)=> g += fld('Stop gap state', s, `policy.stop_gap_states[${i}]`));
  (pol.rating_factors||[]).forEach((r,i)=>{ if (r.experience_mod) g += fld(`Experience modification, ${r.state.value}`, r.experience_mod, `policy.rating_factors[${i}].experience_mod`); });
  g += fld('Deposit premium', p.billing.deposit_premium, 'billing.deposit_premium') + '</div>';
  g += lbl('Estimated exposure','policy.estimated_exposure[0]') + table([{t:'State'},{t:'Class'},{t:'Basis'},{t:'Estimate'},{t:'Rate'}], pol.estimated_exposure.map((e,i)=>`<tr><td>${box(e.state,'State',`policy.estimated_exposure[${i}].state`)}</td><td>${box(e.class_code,'Class',`policy.estimated_exposure[${i}].class_code`)}</td><td>${box(e.basis,'Basis',`policy.estimated_exposure[${i}].basis`)}</td><td>${box(e.amount,'Estimated exposure',`policy.estimated_exposure[${i}].amount`)}</td><td>${box(e.rate,'Rate',`policy.estimated_exposure[${i}].rate`)}</td></tr>`));
  if (pol.endorsements && pol.endorsements.length) g += lbl('Endorsements','policy.endorsements[0]') + table([{t:'Form'},{t:'Effective'},{t:'Detail'}], pol.endorsements.map((e,i)=>`<tr><td>${box(e.form_number,'Form',`policy.endorsements[${i}].form_number`)}</td><td>${box(e.effective_date,'Effective',`policy.endorsements[${i}].effective_date`)}</td><td>${box(e.detail,'Detail',`policy.endorsements[${i}].detail`)}</td></tr>`));
  if (p.billing.interim_adjustments && p.billing.interim_adjustments.length) g += lbl('Interim billing','billing.interim_adjustments[0]') + table([{t:'From'},{t:'To'},{t:'Billed'}], p.billing.interim_adjustments.map((a,i)=>`<tr><td>${box(a.period_start,'From',`billing.interim_adjustments[${i}].period_start`)}</td><td>${box(a.period_end,'To',`billing.interim_adjustments[${i}].period_end`)}</td><td>${box(a.amount,'Billed',`billing.interim_adjustments[${i}].amount`)}</td></tr>`));
  html += part(++n, 'Policy and billing', g, 'From the policy and billing systems');
  const rec = p.records;
  let r = '<div class="grid">' + fld('Operations described in the records', rec.operations_description, 'records.operations_description');
  rec.entities_in_records.forEach((e,i)=>{ r += fld(`Employer found in records, ${e.entity_id}`, e.name, `records.entities_in_records[${i}].name`) + fld('Employer number', e.fein, `records.entities_in_records[${i}].fein`); });
  r += '</div>' + lbl('Records received','records.received[0]') + table([{t:'Document'},{t:'Record type'},{t:'Legibility'},{t:'Relation',p:'records.received[0].relations[0]'}], rec.received.map((d,i)=>{
      const rel = (d.relations||[]).map(x=>`<span class="tag rel">${esc(human(x.relation))} ${esc(x.document_id)}</span>`).join(' ');
      return `<tr><td><span style="font-family:var(--mono);font-size:12.5px">${esc(d.document_id)}</span> ${esc(docName(d.document_id))}</td><td>${esc(DOC_TYPES[d.record_type]||human(d.record_type))}</td><td>${box(d.legibility,'Legibility',`records.received[${i}].legibility`)}</td><td>${rel||'<span class="muted">None</span>'}</td></tr>`; }));
  html += part(++n, 'Records received', r);
  if (p.sources.payroll.length) html += part(++n, 'Payroll by independent source', table([{t:'Source'},{t:'Entity'},{t:'Period'},{t:'Amount',p:'sources.payroll[0]'}], p.sources.payroll.map((s,i)=>`<tr><td>${esc(human(s.source_type))}</td><td>${esc(s.entity_id)}</td><td>${esc(s.period || (s.period_start?s.period_start.value+' to '+s.period_end.value:''))}${s.state?' '+esc(s.state.value):''}</td><td style="min-width:150px">${box(s.amount,'Amount',`sources.payroll[${i}].amount`)}</td></tr>`)), 'Each figure as printed on its source. The result reconciles them');
  if (p.gl){
    let gl = table([{t:'State'},{t:'Class'},{t:'Basis'},{t:'Reported amount',p:'gl.basis_amounts[0]'}], p.gl.basis_amounts.map((b,i)=>`<tr><td>${box(b.state,'State',`gl.basis_amounts[${i}].state`)}</td><td>${box(b.class_code,'Class',`gl.basis_amounts[${i}].class_code`)}</td><td>${box(b.basis,'Basis',`gl.basis_amounts[${i}].basis`)}</td><td>${box(b.amount,'Reported amount',`gl.basis_amounts[${i}].amount`)}</td></tr>`));
    if (p.gl.subcontract_cost.length) gl += table([{t:'Subcontractor'},{t:'Cost in period',p:'gl.subcontract_cost[0]'},{t:'General liability in force'}], p.gl.subcontract_cost.map((s,i)=>`<tr><td>${esc(s.sub_id)} ${esc((p.subcontractors.find(x=>x.sub_id===s.sub_id)||{}).legal_name?.value||'')}</td><td>${box(s.amount,'Cost',`gl.subcontract_cost[${i}].amount`)}</td><td>${box(s.insured_for_gl,'General liability in force',`gl.subcontract_cost[${i}].insured_for_gl`)}</td></tr>`));
    html += part(++n, 'General liability bases', gl);
  }
  if (p.workers.length){
    const rows = p.workers.map((w,i)=>{
      const tot = {}; w.pay_components.forEach(c=>{ const k=val(c.component); tot[k]=(tot[k]||0)+(c.amount.value||0); });
      const gross = Object.values(tot).reduce((a,b)=>a+b,0); const cls = w.class_assignments.map(c=>val(c.class_code)).filter(Boolean).join(', ');
      const comps = w.pay_components.map((c,j)=>`<tr><td>${esc(c.period)}</td><td>${cellv(c.component,'Component',`workers[${w.worker_id}].pay_components[${j}].component`)}</td><td>${cellv(c.class_code,'Class',`workers[${w.worker_id}].pay_components[${j}].class_code`)}</td><td>${cellv(c.period_start,'From',`workers[${w.worker_id}].pay_components[${j}].period_start`)}</td><td>${cellv(c.period_end,'To',`workers[${w.worker_id}].pay_components[${j}].period_end`)}</td><td>${box(c.amount,'Amount',`workers[${w.worker_id}].pay_components[${j}].amount`)}</td></tr>`).join('');
      const extra = ['exception_support','division_support'].filter(k=>w[k]).map(k=>`${lbl(human(k), `workers[${w.worker_id}].${k}`)}<div class="grid">${Object.entries(w[k]).map(([kk,vv])=>fld(human(kk), vv, `workers[${w.worker_id}].${k}.${kk}`)).join('')}</div>`).join('');
      return `<tr><td><button class="row-btn" aria-expanded="false" data-row="w${i}" aria-label="Show pay components">${CHEV}</button></td><td style="min-width:170px">${box(w.name,'Name',`workers[${w.worker_id}].name`)}</td><td>${box(w.worker_type,'Worker type',`workers[${w.worker_id}].worker_type`)}</td><td>${box(w.title,'Title',`workers[${w.worker_id}].title`)}</td><td><span style="font-family:var(--mono)">${esc(cls)}</span></td><td class="num" style="font-family:var(--mono)">${fmtMoney(gross)}</td></tr>
      <tr class="detail" id="w${i}" hidden><td colspan="6">${extra}<div class="tbl-wrap"><table>${th([{t:'Quarter'},{t:'Component',p:'workers[0].pay_components[0]'},{t:'Class'},{t:'From'},{t:'To'},{t:'Amount'}])}<tbody>${comps}</tbody></table></div></td></tr>`;
    });
    html += part(++n, `Workers (${p.workers.length})`, table([{t:''},{t:'Name',p:'workers[0]'},{t:'Type',p:'workers[0].worker_type'},{t:'Title'},{t:'Class on record',p:'workers[0].class_assignments[0]'},{t:'Pay in records',num:true}], rows), 'Open a worker to see each pay component and its source');
  }
  if (p.officers.length) html += part(++n, 'Officers', table([{t:'Worker',p:'officers[0]'},{t:'Title'},{t:'Entity type'},{t:'State'},{t:'Election'}], p.officers.map((o,i)=>`<tr><td>${esc(o.worker_id)}</td><td>${box(o.title,'Title',`officers[${i}].title`)}</td><td>${box(o.entity_type,'Entity type',`officers[${i}].entity_type`)}</td><td>${box(o.state,'State',`officers[${i}].state`)}</td><td>${box(o.election,'Election',`officers[${i}].election`)}</td></tr>`)));
  if (p.subcontractors.length){
    const s = p.subcontractors.map(sc=>{
      const cov = sc.coverage.length ? lbl('Coverage on the certificate',`subcontractors[${sc.sub_id}].coverage[0]`) + table([{t:'Coverage'},{t:'Insured named on certificate'},{t:'From'},{t:'To'}], sc.coverage.map((c,j)=>`<tr><td>${box(c.coverage_type,'Coverage',`subcontractors[${sc.sub_id}].coverage[${j}].coverage_type`)}</td><td>${box(c.insured_name_on_certificate,'Insured on certificate',`subcontractors[${sc.sub_id}].coverage[${j}].insured_name_on_certificate`)}</td><td>${box(c.effective_date,'From',`subcontractors[${sc.sub_id}].coverage[${j}].effective_date`)}</td><td>${box(c.expiration_date,'To',`subcontractors[${sc.sub_id}].coverage[${j}].expiration_date`)}</td></tr>`)) : '<p class="muted" style="margin:6px 0 0">No certificate among the records received</p>';
      const pay = lbl('Payments',`subcontractors[${sc.sub_id}].payments[0]`) + table([{t:'Paid'},{t:'Amount'},{t:'Work from'},{t:'Memo'}], sc.payments.map((pm,j)=>`<tr><td>${box(pm.payment_date,'Paid',`subcontractors[${sc.sub_id}].payments[${j}].payment_date`)}</td><td>${box(pm.amount,'Amount',`subcontractors[${sc.sub_id}].payments[${j}].amount`)}</td><td>${box(pm.work_start,'Work from',`subcontractors[${sc.sub_id}].payments[${j}].work_start`)}</td><td>${box(pm.invoice_ref,'Memo',`subcontractors[${sc.sub_id}].payments[${j}].invoice_ref`)}</td></tr>`));
      return `<div class="sub-card"><h4>${esc(sc.sub_id)}. ${esc(sc.legal_name.value||'')}</h4><div class="grid">${fld('Legal name',sc.legal_name,`subcontractors[${sc.sub_id}].legal_name`)}${fld('Subcontract type',sc.subcontract_type,`subcontractors[${sc.sub_id}].subcontract_type`)}</div>${cov}${pay}</div>`;
    }).join('');
    html += part(++n, 'Subcontractors', s);
  }
  if (p.payees_1099.length) html += part(++n, 'Payees on Form 1099', table([{t:'Name',p:'payees_1099[0]'},{t:'Paid'},{t:'Own coverage'},{t:'Written contract'},{t:'Own business'},{t:'Works like an employee'}], p.payees_1099.map(x=>`<tr><td style="min-width:160px">${box(x.name,'Name',`payees_1099[${x.payee_id}].name`)}</td><td>${box(x.amount,'Paid',`payees_1099[${x.payee_id}].amount`)}</td><td>${box(x.own_coverage,'Own coverage',`payees_1099[${x.payee_id}].own_coverage`)}</td><td>${box(x.written_contract,'Written contract',`payees_1099[${x.payee_id}].written_contract`)}</td><td>${box(x.own_business_registration,'Own business',`payees_1099[${x.payee_id}].own_business_registration`)}</td><td>${box(x.works_like_employee,'Works like an employee',`payees_1099[${x.payee_id}].works_like_employee`)}</td></tr>`)));
  if (p.claims.length) html += part(++n, 'Claims', table([{t:'Claim',p:'claims[0]'},{t:'Date of loss'},{t:'Claimant'},{t:'Occupation'},{t:'State'}], p.claims.map((cl,i)=>`<tr><td style="font-family:var(--mono)">${esc(cl.claim_id)}</td><td>${box(cl.date_of_loss,'Date of loss',`claims[${i}].date_of_loss`)}</td><td>${box(cl.claimant_name,'Claimant',`claims[${i}].claimant_name`)}</td><td>${box(cl.occupation,'Occupation',`claims[${i}].occupation`)}</td><td>${box(cl.accident_state,'State',`claims[${i}].accident_state`)}</td></tr>`)), 'From the claims system');
  return html + '</div>';
}

function fieldName(path){ const parts = path.replace(/\[[^\]]*\]/g,'').split('.'); const last = parts[parts.length-1]; const parent = parts.length>1 ? parts[parts.length-2] : ''; return human(last) + (parent && !['policy','records','billing'].includes(parent) ? ', ' + human(parent).toLowerCase() : ''); }

function renderResult(){
  const c = current, r = c.result, pr = r.premium, X = K.explain[c.key]; registry = [];
  const adj = pr.adjustment, code = r.outcome.code;
  const neutral = code === 'complete_no_material_change' || code === 'incomplete_records_requested';
  const dir = neutral ? '' : (adj > 0.005 ? 'up' : (adj < -0.005 ? 'down' : ''));
  const adjLabel = code === 'complete_no_material_change' ? 'Difference within tolerance, not billed' : code === 'incomplete_records_requested' ? 'Premium held at the deposit until records arrive' : code === 'non_compliant' ? 'Noncompliance charge due' : (adj > 0.005 ? 'Additional premium due' : adj < -0.005 ? 'Return premium' : 'Adjustment');
  let html = `<section class="verdict"><div><div class="oc">${esc(OUTCOMES[code][0])}${infoBtn('outcome', code, 'the outcome')}</div><div class="rc">${esc(r.outcome.reason_code)}</div>
    ${r.flags.length?`<div class="flags">${r.flags.map((f,i)=>`<button class="flag" data-info="flag" data-key="${i}" title="${esc(f.reason)}">${esc(FLAGS[f.flag][0])}</button>`).join('')}</div>`:''}</div>
    <div><div class="adj-l">${adjLabel}</div><div class="adj ${dir}">${fmtMoney(Math.abs(adj))}</div>
    <div class="money"><div><b>${fmtMoney(pr.final_premium)}</b><span>Final premium</span></div><div><b>${fmtMoney(pr.standard_premium)}</b><span>Standard premium</span></div><div><b>${fmtMoney(pr.deposit)}</b><span>Deposit</span></div><div><b>${fmtMoney(pr.interim_billed)}</b><span>Interim billing</span></div></div></div></section>`;
  if (r.lifecycle && r.lifecycle.revised_from_run_id) html += `<div class="life"><span>This revision replaces run <b style="font-family:var(--mono)">${esc(r.lifecycle.revised_from_run_id)}</b>. Dispute ${esc(r.lifecycle.dispute_status)}. ${esc(r.lifecycle.close_reason||'')}</span><button class="link-btn" data-goto="w19-first" data-view="result">Open the first audit</button></div>`;
  else if (c.key === 'w19-first') html += `<div class="life"><span>The insured disputed this audit. The revision replaces it.</span><button class="link-btn" data-goto="w19-revised" data-view="result">Open the revision</button></div>`;
  if (r.outcome.review_items.length) html += `<div class="panel" style="margin-top:18px"><h3>For review</h3>${r.outcome.review_items.map(i=>`<p style="margin:6px 0">${esc(i.text)} <span class="tag">${esc(human(i.who_confirms))}</span></p>`).join('')}</div>`;
  const f = r.findings.length ? r.findings.map((x,i)=>{
    const d = x.direction, ex = x.exposure_change, pc = x.premium_change, F = FINDINGS[x.finding_id];
    const cites = x.cited_facts.map(cf=>{ const id = registry.push({env:{status:'stated',raw:cf.raw,value:cf.value,source:cf.source,confidence:null}, label: fieldName(cf.field), path: cf.field}) - 1; const ai = cf.source.source_class==='document';
      return `<button class="cite${ai?' ai':''}" data-r="${id}">${ai?SPARK:SYS}<span class="p">${esc(cf.field)}</span><span class="rv">${esc(cf.raw ?? cf.value)}</span></button>`; }).join('');
    const checks = (x.checks_before_raising||[]).map(k=>`<div class="chk"><i class="${esc(k.result)}">${esc(human(k.result))}</i><span>${esc(k.check)}${k.note?'. '+esc(k.note):''}</span></div>`).join('');
    const wwc = r.what_would_change.filter(w=>w.target===x.instance_id || (x.instance_id.startsWith(w.target+'-'))).map(w=>`<p style="margin:8px 0 0;font-size:13px"><b>Would change it:</b> ${esc(w.change)}. ${esc(w.effect)}</p>`).join('');
    const rule = x.rule ? `<p style="margin:8px 0 0;font-size:12.5px" class="muted">Rule: ${esc(x.rule.rule)}, edition from ${esc(x.rule.edition_effective_date)}</p>` : '';
    return `<div class="finding" id="f${i}"><button class="fh" data-f="f${i}" aria-expanded="false"><span class="fid">${esc(x.finding_id)}</span><span><span class="fname">${esc(F.name)}</span> <span class="st ${esc(x.status)}">${esc(x.status)}</span><br><span class="fsub">${esc(x.instance_id)}${x.class_code?', class '+esc(x.class_code):''}${x.state?', '+esc(x.state):''}</span></span>
      <span class="fnum ${pc!=null?esc(d):''}"><b class="${pc==null?(x.status==='indeterminate'?'held':'within'):''}">${pc!=null?(pc>=0?'+':'-')+fmtMoney(Math.abs(pc)):(x.status==='indeterminate'?'Held for review':'In class totals')}</b><span class="fsub">${ex>=0?'+':'-'}${fmtMoney(Math.abs(ex))} exposure</span></span></button>
      <div class="fbody"><div class="def" style="background:var(--paper);border-radius:4px;padding:8px 10px;margin-bottom:8px"><p style="margin:0"><b>${esc(F.name)}.</b> ${esc(F.how)} Direction: ${esc(F.dir.toLowerCase())}. Raised by the ${esc(human(F.check).toLowerCase())} check.</p></div>
      ${cites?`<div class="lbl">Cited facts</div>${cites}`:''}${checks?`<div class="lbl" style="margin-top:10px">Checks before raising</div>${checks}`:''}${wwc}${rule}</div></div>`;
  }).join('') : '<p class="muted">No findings. The audit ends before findings are raised.</p>';
  const ex = r.exposure_by_state_class, mx = Math.max(1, ...ex.map(e=>Math.max(e.estimated,e.audited)));
  const bars = ex.map((e,i)=>`<div class="b clickable" data-info="exposure" data-key="${i}" role="button" tabindex="0"><div class="k">${esc(e.state)} ${esc(e.class_code)}<small>${esc(human(e.basis))}</small></div><div class="track"><span class="e" style="width:${(e.estimated/mx*100).toFixed(1)}%"></span><span class="a" style="width:${(e.audited/mx*100).toFixed(1)}%"></span></div><div class="vals">${fmtMoney(e.estimated)}<br><b>${fmtMoney(e.audited)}</b></div></div>`).join('');
  const nStates = new Set(pr.steps.map(s=>s.state)).size;
  const steps = pr.steps.map(s=>`<li class="clickable" data-info="step" data-key="${s.order}" role="button" tabindex="0"><span>${esc(human(s.step))}${s.class_code?' '+esc(s.class_code):''}${s.state&&nStates>1?' <span class="muted">'+esc(s.state)+'</span>':''}${s.factor!=null?' <span class="muted">x '+s.factor+'</span>':''}</span><b>${fmtMoney(s.output)}</b></li>`).join('');
  const checks = r.checks.map((k,i)=>`<div class="ck ${esc(k.result)} clickable" data-info="check" data-key="${i}" role="button" tabindex="0"><b>${k.order}. ${esc(human(k.check_id))}</b><span>${esc(human(k.result))}</span></div>`).join('');
  const dq = r.data_quality.length ? `<div class="tbl-wrap"><table class="dq"><thead><tr><th>Rule</th><th>Kind</th><th>Issue</th><th>Resolution</th></tr></thead><tbody>${r.data_quality.map((d,i)=>`<tr class="clickable" data-info="dq" data-key="${i}"><td style="font-family:var(--mono)">${d.rule}</td><td class="kind">${esc(human(d.kind))}</td><td>${esc(d.description)}<br><span class="muted" style="font-size:12px">${d.documents.map(x=>esc(docName(x))).join(', ')}</span></td><td>${esc(human(d.resolution))}${d.affects_premium?'<br><span class="tag">affects premium</span>':''}</td></tr>`).join('')}</tbody></table></div>` : '<p class="muted">No data quality issues in the records.</p>';
  const reqs = r.records_requests.length ? r.records_requests.map(q=>`<p style="margin:6px 0;font-size:13.5px"><b>${esc(DOC_TYPES[q.record_type]||human(q.record_type))}.</b> ${esc(q.reason)}</p>`).join('') : '';
  html += `<div class="cols"><div><div class="panel"><h3>Findings</h3>${f}</div><div class="panel"><h3>Data quality</h3><p class="muted" style="font-size:12.5px;margin:-4px 0 6px">Select an issue for the rule behind it.</p>${dq}</div></div>
    <div><div class="panel"><h3>Exposure by state and class</h3><div class="bar-key"><span><i style="border:1.5px solid var(--ink-3)"></i>Estimated</span><span><i style="background:var(--ink)"></i>Audited</span></div><div class="bars">${bars}</div></div>
    <div class="panel"><h3>Premium steps</h3><p class="muted" style="font-size:12.5px;margin:-4px 0 6px">Select a step for its calculation and the reference figures behind it.</p><ol class="steps">${steps}</ol></div>
    <div class="panel"><h3>Checks in order</h3><div class="checks">${checks}</div></div>
    ${reqs?`<div class="panel"><h3>Records requested</h3>${reqs}</div>`:''}</div></div>`;
  return html;
}

function provBadges(ref){ return `<span class="prov ${esc(ref.provenance)}">${ref.provenance==='public_fact'?'Public fact':'Approximation'}</span>${ref.confirm?'<span class="prov confirm">To confirm</span>':''}`; }
function infoPanel(kind, key, el){
  const r = current ? current.result : null, X = current ? K.explain[current.key] : null;
  if (kind === 'field'){ const f = fieldFor(key); openPanel(f?f.label:'Field', f?defHtml(f)+`<div class="dr-row" style="margin-top:12px"><span class="lbl">Payload path</span><div class="path">${esc(f.path)}</div></div>`:'<p>No definition for this field.</p>', el); return; }
  if (kind === 'outcome'){
    const due = r.premium.adjustment, tol = X.tolerance;
    let b = `<div class="def"><p>${esc(OUTCOMES[key][1])}</p><h4>In this case</h4><p>Final premium ${fmtMoney(r.premium.final_premium)}, less the deposit ${fmtMoney(r.premium.deposit)} and interim billing ${fmtMoney(r.premium.interim_billed)}, leaves ${fmtMoney(due)}. The carrier tolerance is ${fmtMoney(+tol)}.</p>`;
    if (r.flags.length || r.findings.some(f=>f.status==='indeterminate')) b += `<p>${r.flags.length?'A flag is raised':'A finding is held for review'}, so the case goes to an auditor whatever the amount.</p>`;
    b += `<h4>Reason code</h4><p style="font-family:var(--mono);font-size:13px">${esc(r.outcome.reason_code)}</p></div>`;
    openPanel(OUTCOMES[key][0], b, el); return; }
  if (kind === 'flag'){ const fl = r.flags[+key]; openPanel(FLAGS[fl.flag][0], `<div class="def"><p>${esc(FLAGS[fl.flag][1])}</p><h4>In this case</h4><p>${esc(fl.reason)}</p><h4>Findings behind it</h4><p>${esc(fl.finding_instances.join(', '))}</p></div>`, el); return; }
  if (kind === 'check'){ const k = r.checks[+key]; const owned = Object.entries(FINDINGS).filter(([id,f])=>f.check===k.check_id).map(([id])=>id); const raised = r.findings.filter(f=>owned.includes(f.finding_id)).map(f=>f.instance_id);
    openPanel(`${k.order}. ${human(k.check_id)}`, `<div class="def"><p>${esc(CHECKS[k.check_id])}</p><h4>Result</h4><p>${esc(human(k.result))}</p>${raised.length?`<h4>Findings raised</h4><p>${esc(raised.join(', '))}</p>`:''}<h4>Fields read</h4><p style="font-family:var(--mono);font-size:12.5px">${k.fields_read.map(f=>esc(f.field)).join('<br>')||'None'}</p></div>`, el); return; }
  if (kind === 'dq'){ const d = r.data_quality[+key], rule = DQ[d.rule];
    openPanel(`Data quality rule ${d.rule}`, `<div class="def"><p><b>${esc(rule[0])}.</b></p><h4>Why</h4><p>${esc(rule[1])}</p><h4>Failure it prevents</h4><p>${esc(rule[2])}</p><h4>In this case</h4><p>${esc(d.description)}</p><h4>Documents</h4><p>${d.documents.map(x=>esc(x)+' '+esc(docName(x))).join('<br>')}</p><h4>Resolution</h4><p>${esc(RESOLUTION[d.resolution]||human(d.resolution))}${d.resolved_value?'. Correct value '+esc(d.resolved_value):''}.</p><h4>Affects premium</h4><p>${d.affects_premium?'Yes, if handled wrongly':'No'}</p></div>`, el); return; }
  if (kind === 'exposure'){ const e = r.exposure_by_state_class[+key];
    openPanel(`${e.state} ${e.class_code}`, `<div class="def"><p>Audited ${esc(human(e.basis).toLowerCase())} of ${fmtMoney(e.audited)} against an estimate of ${fmtMoney(e.estimated)}, a difference of ${fmtMoney(e.difference)}.</p><h4>Computed from</h4><p>${e.computed_from.map(esc).join('<br>')}</p><h4>Estimate</h4><p>From the policy’s estimated exposure, revised by any endorsement.</p></div>`, el); return; }
  if (kind === 'step'){ const s = r.premium.steps.find(x=>String(x.order)===String(key)), e = X.steps[String(key)];
    let b = `<div class="def"><p>${esc(typo(e?e.text:''))}</p>`;
    if (e && e.lines.length) b += `<h4>Calculation</h4><table class="calc"><tbody>${e.lines.map(l=>`<tr><td>${esc(l.label)}<span class="n">${l.note?esc(l.note):''}</span><span class="f">${esc(l.formula)}</span></td><td class="r">${esc(l.result)}</td></tr>`).join('')}<tr><td><b>Step output</b></td><td class="r"><b>${fmtMoney(s.output)}</b></td></tr></tbody></table>`;
    const seen = new Set(), refs = e ? e.refs.filter(x=>{ const k = x.table+JSON.stringify(x.key); if (seen.has(k)) return false; seen.add(k); return true; }) : [];
    if (refs.length){ b += `<h4>Reference figures</h4>` + refs.map(ref=>`<div class="refrow">${esc(ref.what)}: <b>${esc(ref.value)}</b>${provBadges(ref)}<br><span class="muted" style="font-size:12px">Table ${esc(ref.table)}${ref.effective?', effective '+esc(ref.effective):''}${ref.expiration?' to '+esc(ref.expiration):''}${ref.basis?', dated by '+esc(human(ref.basis).toLowerCase()):''}</span></div>`).join(''); }
    if (s.rule) b += `<p class="muted" style="font-size:12.5px;margin-top:12px">Edition from ${esc(s.rule.edition_effective_date)}, ${esc(s.rule.state)}.</p>`;
    openPanel(human(s.step) + (s.class_code?' '+s.class_code:''), b + '</div>', el); return; }
}

function renderEngine(){
  const e = current.engine, k = e.key, g = e.engine, money = v => v==null?'':fmtMoney(v);
  const ids = [...new Set([...k.findings.map(f=>f.id), ...g.findings.map(f=>f.id)])];
  const row = id => { const a = k.findings.find(f=>f.id===id), b = g.findings.find(f=>f.id===id); const same = a && b && a.status===b.status && a.exposure===b.exposure && a.premium===b.premium;
    return `<tr class="${same?'':'diff'}"><td style="font-family:var(--mono)">${esc(id)}</td><td>${a?esc(human(a.status)):'Not raised'}</td><td class="num">${a?money(a.exposure):''}</td><td class="num">${a?money(a.premium):''}</td><td>${b?esc(human(b.status)):'Not raised'}</td><td class="num">${b?money(b.exposure):''}</td><td class="num">${b?money(b.premium):''}</td></tr>`; };
  const diffs = e.differences.length ? `<h3>Differences</h3><div class="tbl-wrap"><table><thead><tr><th>Where</th><th>Expected result</th><th>Engine result</th><th>Reason</th></tr></thead><tbody>${e.differences.map(d=>`<tr><td style="font-family:var(--mono);font-size:12px">${esc(d.path)}</td><td>${esc(JSON.stringify(d.key))}</td><td>${esc(JSON.stringify(d.engine))}</td><td>${d.reason?esc(d.reason):'Open'}</td></tr>`).join('')}</tbody></table></div>` : '<p>The engine result matches the expected result on premium, outcome, findings, checks and review items.</p>';
  const after = e.after_decisions ? `<h3>After the auditor's decisions</h3><p>The engine was run again with the answer sheet. Open review items: ${e.after_decisions.open_items}. Overrides recorded: ${e.after_decisions.overrides}. Review: ${esc(human(e.after_decisions.review))}. Final premium ${fmtMoney(e.after_decisions.premium)}, outcome ${esc(human(e.after_decisions.outcome))}.</p>` : '';
  return `<div class="doc" style="max-width:1100px"><h2>Engine result</h2><p class="lede">The engine read this case's payload and the reference data, and nothing else. Its result is shown beside the expected result, which is computed from the true facts of the case. Rule set profile: ${esc(e.profile?e.profile.name:'standard')}.</p>
   <div class="tbl-wrap"><table><thead><tr><th></th><th>Expected result</th><th>Engine result</th></tr></thead><tbody>
   <tr><td>Final premium</td><td class="num">${fmtMoney(k.premium)}</td><td class="num">${fmtMoney(g.premium)}</td></tr>
   <tr><td>Outcome</td><td>${esc(OUTCOMES[k.outcome]?OUTCOMES[k.outcome][0]:k.outcome)}</td><td>${esc(OUTCOMES[g.outcome]?OUTCOMES[g.outcome][0]:g.outcome)}</td></tr>
   <tr><td>Review items</td><td>${esc(k.review_items.join(', ')||'None')}</td><td>${esc(g.review_items.join(', ')||'None')}</td></tr></tbody></table></div>
   <h3>Findings</h3><div class="tbl-wrap"><table><thead><tr><th>Finding</th><th colspan="3">Expected result: status, exposure, premium</th><th colspan="3">Engine result: status, exposure, premium</th></tr></thead><tbody>${ids.map(row).join('')||'<tr><td colspan="7">No findings</td></tr>'}</tbody></table></div>
   ${diffs}${after}</div>`;
}

function renderExamples(){
  current = DATA.find(d=>d.key===exState.key) || DATA[0];
  const cases = DATA.map(d=>`<button class="case-btn" data-key="${d.key}" aria-pressed="${d.key===current.key}"><b>${esc(d.label)}</b><span>${esc(d.insured)}</span></button>`).join('');
  return `<div class="ex-head"><h2>Examples</h2></div><nav class="ex-cases" aria-label="Cases">${cases}</nav>
   <div class="ex-views" role="tablist">${current.payload?`<button class="view-btn" role="tab" data-exview="payload" aria-selected="${exState.view==='payload'}">Payload as a form</button><button class="view-btn" role="tab" data-exview="result" aria-selected="${exState.view==='result'}">Audit result</button>${current.engine?`<button class="view-btn" role="tab" data-exview="engine" aria-selected="${exState.view==='engine'}">Engine result</button>`:''}`:''}<button class="view-btn" role="tab" data-exview="party" aria-selected="${exState.view==='party' || !current.payload}">Party intelligence</button></div>
   ${(exState.view==='party' || !current.payload)?renderParty():(exState.view==='payload'?renderPayload():(exState.view==='engine' && current.engine?renderEngine():renderResult()))}`;
}


// ---------------------------------------------------------------- party intelligence
const FLAG_NAMES = {holding_company:'Holding company', family_enterprise:'Family enterprise', project_entity:'Project entity', successor_evasion:'Successor evasion',
  undeclared_affiliation:'Undeclared affiliation', officer_network:'Officer network', gc_sub_arbitrage:'Contractor and subcontractor arbitrage'};
const ACTION_NAMES = {none:'Note only', aggregate_exposure_for_underwriting:'Aggregate exposure for underwriting', hold_for_auditor:'Hold for an auditor', refer_underwriting:'Refer to underwriting'};
const SIGNAL_NAMES = {officer_overlap:'Officer overlap', nickname_match:'Nickname match', address_continuity:'Address continuity', name_similarity:'Name similarity'};
const LINK_NAMES = {subcontract:'Subcontract', co_insured:'Co-insured', leased_from:'Leased labor from', paid_on_1099:'Paid on 1099', named_on_certificate_for:'Named on certificate for',
  landlord_of:'Landlord of', guarantor_for:'Guarantor for', parent_of:'Parent of', agent_for:'Agent for', gc_principal:'General contractor', related_to:'Related to'};
const human2 = s => String(s||'').replace(/_/g,' ').replace(/^./, c=>c.toUpperCase());

function netSvg(nodes, edges, w, h){
  // a circle layout: the first node at the centre, the rest around it
  const cx = w/2, cy = h/2, r = Math.min(w, h)/2 - 46, pos = {};
  if (nodes.length <= 6){
    // small networks in layers: people above, companies below, each row spread evenly
    const rows = [nodes.filter(n=>n.person), nodes.filter(n=>!n.person)].filter(x=>x.length);
    // the company row curves down in the middle, so a line between its ends passes clear of the nodes between
    rows.forEach((row, ri) => row.forEach((n, i) => { const base = rows.length===1 ? cy-20 : (ri===0 ? h*0.22 : h*0.58); const sag = ri===rows.length-1 && row.length>2 ? 60*Math.sin(Math.PI*(i+1)/(row.length+1)) : 0; pos[n.id] = [w*(i+1)/(row.length+1), base+sag]; }));
  } else nodes.forEach((n, i) => { if (i === 0){ pos[n.id] = [cx, cy]; return; } const a = (2*Math.PI*(i-1))/Math.max(1, nodes.length-1) - Math.PI/2; pos[n.id] = [cx + r*Math.cos(a), cy + r*Math.sin(a)]; });
  const style = {declared:'stroke:var(--ink-3);stroke-width:1.3', officer:'stroke:var(--ink-3);stroke-width:1;stroke-dasharray:2 3', found:'stroke:var(--hold);stroke-width:2;stroke-dasharray:6 4', distinct:'stroke:var(--ink-3);stroke-width:1;stroke-dasharray:1 4;opacity:.7'};
  // one line per pair and kind, its labels joined
  const merged = {}; edges.filter(e=>pos[e.a]&&pos[e.b]).forEach(e => { const k = [e.a, e.b].sort().join('|')+'|'+e.kind; if (merged[k]){ if (e.label && !merged[k].label.includes(e.label)) merged[k].label += (merged[k].label?' · ':'')+e.label; } else merged[k] = {...e, label: e.label||''}; });
  const lines = Object.values(merged).map(e => { const [x1,y1]=pos[e.a], [x2,y2]=pos[e.b]; const mx=(x1+x2)/2, my=(y1+y2)/2;
    return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="${style[e.kind]}"/>` + (e.label?`<text x="${mx}" y="${my-4}" text-anchor="middle" style="font:500 10.5px var(--sans);fill:var(--ink-3);paint-order:stroke;stroke:var(--sheet);stroke-width:4px">${esc(e.label)}</text>`:'') + (e.kind==='distinct'?`<text x="${mx}" y="${my+4}" text-anchor="middle" style="font:700 12px var(--sans);fill:var(--ink-3)">×</text>`:''); }).join('');
  const dots = nodes.map(n => { const [x,y]=pos[n.id]; const fill = n.found ? 'var(--hold-wash)' : (n.person ? 'var(--sheet)' : 'var(--ai-wash)'); const stroke = n.found ? 'var(--hold)' : 'var(--ai)';
    const shape = n.person ? `<circle cx="${x}" cy="${y}" r="7" style="fill:${fill};stroke:${stroke};stroke-width:1.4"/>` : `<rect x="${x-9}" y="${y-7}" width="18" height="14" rx="3" style="fill:${fill};stroke:${stroke};stroke-width:1.4"/>`;
    const words = n.label.length > 26 ? [n.label.slice(0, n.label.lastIndexOf(' ', 26) > 0 ? n.label.lastIndexOf(' ', 26) : 26), n.label.slice((n.label.lastIndexOf(' ', 26) > 0 ? n.label.lastIndexOf(' ', 26) : 26)).trim()] : [n.label];
    return shape + words.map((t,k)=>`<text x="${x}" y="${y+22+k*12}" text-anchor="middle" style="font:${n.person?400:600} 11px var(--sans);fill:var(--ink)">${esc(t)}</text>`).join(''); }).join('');
  return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Party network" style="width:100%;max-width:${w}px;display:block;margin:0 auto">${lines}${dots}</svg>`;
}
const NET_KEY = `<p class="cap">Squares are companies and circles are people. A solid line is a link the audit records declare, a dotted line an officer, a dashed amber line a relationship MDM found that the records did not declare, and a crossed line two parties MDM judged to be different.</p>`;

function caseGraph(req, mdm, intel){
  const nodes = [], edges = [], seen = {};
  const add = (id, label, person, found) => { if (!seen[id]){ seen[id] = 1; nodes.push({id, label, person, found}); } };
  req.parties.forEach(p => add(p.party_id, p.names[0].name, p.kind==='person', false));
  req.parties.forEach(p => (p.officers||[]).forEach(o => { const id = 'O:'+o.name.toLowerCase(); add(id, o.name, true, false); edges.push({a:id, b:p.party_id, kind:'officer'}); }));
  (mdm.found_parties||[]).forEach(f => add(f.mdm_party_id, f.name, f.kind==='person', true));
  req.links.forEach(l => edges.push({a:l.from, b:l.to, kind:'declared', label:LINK_NAMES[l.type]||human2(l.type)}));
  (mdm.relationships||[]).filter(c=>!c.declared).forEach(c => {
    // an officer overlap is drawn from the officer to the company the records did not tie him to
    const off = c.signal==='officer_overlap' && (c.evidence||[])[0] && c.evidence[0].officer ? 'O:'+c.evidence[0].officer.toLowerCase() : null;
    if (off && seen[off]){ const tied = edges.filter(e=>e.kind==='officer' && e.a===off).map(e=>e.b); const other = [c.party_a, c.party_b].find(x=>!tied.includes(x)) || c.party_b; edges.push({a:off, b:other, kind:'found', label:'Officer overlap, not declared'}); }
    else edges.push({a:c.party_a, b:c.party_b, kind:'found', label:SIGNAL_NAMES[c.signal]}); });
  (mdm.distinctions||[]).forEach(d => edges.push({a:d.party_a, b:d.party_b, kind:'distinct'}));
  ((intel||{}).flags||[]).forEach(f => (f.successor_chain||[]).forEach(e => { if (!seen[e.party]) add(e.party, e.party, false, true); }));
  return {nodes, edges};
}

function renderParty(){
  const d = current, req = d.mdm_request, mdm = d.mdm_response, intel = d.intel;
  if (!req || !mdm) return `<div class="doc"><p>This case has no MDM request.</p></div>`;
  const g = caseGraph(req, mdm, intel);
  const h = Math.max(320, Math.min(560, 200 + g.nodes.length * 26));
  const perBy = {}; mdm.per_party.forEach(p => perBy[p.party_id] = p);
  const partyRows = req.parties.map(p => { const r = perBy[p.party_id] || {};
    const known = p.known_match ? (r.reused ? 'Reused' : `Resolved again: ${esc((r.changes_since_known||[]).join(', ')||'changed')}`) : 'First match';
    return `<tr><td>${esc(p.party_id)}</td><td><b>${esc(p.names[0].name)}</b>${p.names.slice(1).map(n=>`<br><span style="color:var(--ink-3)">${esc(human2(n.type))}: ${esc(n.name)}</span>`).join('')}</td><td>${esc(p.roles.map(human2).join(', '))}</td>
      <td>${esc(p.fein || (p.ssn_last4 ? 'last four '+p.ssn_last4 : ''))}</td><td>${esc((p.officers||[]).map(o=>o.name+(o.title?', '+o.title:'')).join('; '))}</td><td>${esc(r.mdm_party_id||'')}</td><td>${esc(human2(r.resolution_status))}</td><td>${known}</td></tr>`; });
  const rel = (mdm.relationships||[]).map((c,i) => `<tr><td>${i}</td><td>${esc(c.party_a)} and ${esc(c.party_b)}</td><td>${esc(SIGNAL_NAMES[c.signal]||c.signal)}</td><td>${c.declared?'Declared in the records':'<b>Not declared</b>'}</td><td>${esc((c.evidence||[]).map(e=>Object.values(e).flat().join(', ')).join('; '))}</td></tr>`);
  const found = (mdm.found_parties||[]).map(f => `<tr><td>${esc(f.mdm_party_id)}</td><td>${esc(f.name)}</td><td>${esc(human2(f.source))}</td><td>${esc(f.status||f.formed||'')}</td></tr>`);
  const dist = (mdm.distinctions||[]).map(x => `<tr><td>${esc(x.party_a)} and ${esc(x.party_b)}</td><td>${esc(x.reason)}</td></tr>`);
  const flags = (intel.flags||[]).map(f => `<tr><td><b>${esc(FLAG_NAMES[f.type]||human2(f.type))}</b>${f.previously_reported?'<br><span style="color:var(--ink-3)">Reported before, '+esc(f.prior_decision)+'</span>':''}</td><td>${esc(human2(f.severity))}</td><td>${esc(ACTION_NAMES[f.recommended_action]||f.recommended_action)}</td><td>${esc((f.based_on||[]).join(', ')||'Membership only')}</td><td>${esc(f.why||'')}${(f.successor_chain||[]).length?'<br><span style="color:var(--ink-3)">'+f.successor_chain.map(e=>esc(e.date+' '+human2(e.event)+' '+e.party)).join(' → ')+'</span>':''}</td></tr>`);
  const prior = ((intel.inputs||{}).prior_flags||[]).map(f => `<tr><td>${esc(FLAG_NAMES[f.type]||f.type)}</td><td>${esc(f.raised_in)}</td><td>${esc(f.raised_on||'')}</td><td>${esc(human2(f.decision))}</td></tr>`);
  const eff = intel.audit_effect;
  const effect = eff.hold_for_auditor ? 'holds the audit for an auditor' : (eff.refer_underwriting ? 'refers the account to underwriting' : 'records a note only, or nothing');
  const j = (t, o) => `<details><summary>${t}</summary><pre style="white-space:pre-wrap;font:12px var(--mono)">${esc(JSON.stringify(o, null, 1))}</pre></details>`;
  return `<div class="doc">
   <p class="lede">${esc(d.label)} sent ${req.parties.length} ${req.parties.length===1?'party':'parties'} and ${req.links.length} declared ${req.links.length===1?'link':'links'} to MDM. MDM resolved who is who. Party intelligence then read MDM's answer and ${effect}. The premium does not change.</p>
   <div class="fig">${netSvg(g.nodes, g.edges, 720, h)}</div>${NET_KEY}
   <section class="part"><div class="part-h"><span class="n">Step 2</span> MDM: who is who</div>
   <h3>Parties sent and how each was resolved</h3>${table([{t:'Id'},{t:'Name'},{t:'Roles'},{t:'Number'},{t:'Officers'},{t:'Master id'},{t:'Resolution'},{t:'Known match'}], partyRows)}
   ${rel.length?`<h3>Relationships MDM found</h3>${table([{t:'#'},{t:'Parties'},{t:'Signal'},{t:'In the records'},{t:'Evidence'}], rel)}`:'<p>No relationships beyond those the records declare.</p>'}
   ${found.length?`<h3>Parties found beyond the request</h3>${table([{t:'Master id'},{t:'Name'},{t:'Source'},{t:'Status'}], found)}`:''}
   ${dist.length?`<h3>Judged to be different parties</h3>${table([{t:'Parties'},{t:'Reason'}], dist)}`:''}
   ${j('MDM request', req)}${j('MDM response', mdm)}</section>
   <section class="part"><div class="part-h"><span class="n">Step 3</span> Party intelligence: does it matter</div>
   ${prior.length?`<h3>Flags raised before, with the auditor's decisions</h3>${table([{t:'Flag'},{t:'Raised in'},{t:'On'},{t:'Decision'}], prior)}`:''}
   <h3>Patterns and actions</h3>${flags.length?table([{t:'Pattern'},{t:'Severity'},{t:'Action'},{t:'Rests on relationship #'},{t:'Why'}], flags):'<p>None. Nothing MDM returned matters for this audit.</p>'}
   ${j('Party intelligence result', intel)}</section></div>`;
}

function svgArchitecture(){
  const B = (x,y,w,h,t,s1,s2,cls) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5" class="${cls||'sv-tint'}"/><text x="${x+12}" y="${y+24}" class="${cls==='sv-ink'?'sv-w':'sv-t'}">${t}</text>`+(s1?`<text x="${x+12}" y="${y+43}" class="${cls==='sv-ink'?'sv-ws':'sv-s'}">${s1}</text>`:'')+(s2?`<text x="${x+12}" y="${y+59}" class="${cls==='sv-ink'?'sv-ws':'sv-s'}">${s2}</text>`:'');
  const A = (d, lbl, lx, ly) => `<path d="${d}" class="sv-line" marker-end="url(#ah2)"/>`+(lbl?`<text x="${lx}" y="${ly}" class="sv-s" style="font-size:10.5px">${lbl}</text>`:'');
  return `<svg viewBox="0 0 980 560" role="img" aria-label="Architecture"><defs><marker id="ah2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" class="sv-head"/></marker></defs>
   <text x="10" y="18" class="sv-s" style="font-weight:600">INPUTS</text><text x="250" y="18" class="sv-s" style="font-weight:600">STEP 1: THE AUDIT</text><text x="740" y="18" class="sv-s" style="font-weight:600">OUTPUT</text>
   ${B(10,30,200,70,"Insured's records",'Payroll, tax filings, ledgers,','certificates, agreements')}
   ${B(10,112,200,70,'Carrier systems','Policy, billing, claims,','underwriting, prior audit')}
   ${B(10,194,200,70,'Reference data','Classes, rates, rules,','limits by state and date')}
   ${B(250,30,200,70,'Document pipeline','Read, classify, extract','every value with its source','sv-ai')}
   ${B(250,140,200,70,'Payload','Facts with provenance','one per audit')}
   ${B(490,140,200,70,'Audit engine','10 checks, 12 findings,','premium steps','sv-ai')}
   ${B(740,140,220,70,'Audit result','Outcome, findings, premium,','reconciliation','sv-ink')}
   ${A('M210 65H246')}${A('M350 100V136')}${A('M210 147H246')}${A('M450 175H486')}${A('M210 229Q600 260 590 214')}${A('M690 175H736')}
   <line x1="10" y1="290" x2="970" y2="290" style="stroke:var(--rule);stroke-dasharray:4 4"/>
   <text x="250" y="312" class="sv-s" style="font-weight:600">STEP 2: MDM, WHO IS WHO</text><text x="560" y="312" class="sv-s" style="font-weight:600">STEP 3: PARTY INTELLIGENCE</text>
   ${B(250,326,200,70,'MDM','Resolves parties to master','records, finds relationships','sv-ai')}
   ${B(10,326,200,70,'Public registries','Secretaries of State, FMCSA,','OSHA, SEC EDGAR, BLS')}
   ${B(10,410,200,70,"Carrier's book",'Every insured and party','matched before')}
   ${B(560,326,200,70,'Party intelligence','Patterns, severity, actions','from audit rules','sv-ai')}
   ${B(800,326,160,70,'Intelligence result','Shown beside the','audit result','sv-ink')}
   ${B(560,440,200,70,'Decisions store','Known matches and the','auditor\u2019s decisions on flags')}
   ${A('M350 210V322','MDM request: parties, links, known matches',358,266)}${A('M210 361H246')}${A('M210 445Q232 420 246 390')}
   ${A('M450 361H556','MDM response',462,352)}${A('M850 210Q850 280 742 322','audit result',805,266)}${A('M760 361H796')}
   ${A('M800 396Q780 470 764 470','auditor decides',770,450)}${A('M560 475Q350 520 330 400','known matches',380,522)}${A('M660 440V400','prior flags',668,425)}
  </svg>`;
}

function svgInterfaces(){
  const lanes = [['Audit engine',90],['MDM',270],['Party intelligence',450],['Decisions store',630],['Workbench and auditor',810]];
  let s = `<svg viewBox="0 0 900 560" role="img" aria-label="Interfaces in sequence"><defs><marker id="ah3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" class="sv-head"/></marker></defs>`;
  lanes.forEach(([t,x]) => { s += `<rect x="${x-82}" y="8" width="164" height="38" rx="5" class="sv-ai"/><text x="${x}" y="32" text-anchor="middle" class="sv-t">${t}</text><line x1="${x}" y1="46" x2="${x}" y2="550" style="stroke:var(--rule);stroke-dasharray:3 4"/>`; });
  const msg = (y, a, b, n, t, sub) => { const xa = lanes[a][1], xb = lanes[b][1]; const mid = (xa+xb)/2;
    return `<path d="M${xa} ${y}H${xb + (xb>xa?-4:4)}" class="sv-line" marker-end="url(#ah3)"/><text x="${mid}" y="${y-8}" text-anchor="middle" class="sv-t" style="font-size:12px">${n}. ${t}</text>`+(sub?`<text x="${mid}" y="${y+16}" text-anchor="middle" class="sv-s" style="font-size:10.5px">${sub}</text>`:''); };
  s += `<rect x="20" y="66" width="140" height="40" rx="4" class="sv-tint"/><text x="90" y="91" text-anchor="middle" class="sv-s">Audit completes</text>`;
  s += msg(140, 0, 4, 1, 'Audit result', 'result 0.3, shown to the auditor at once');
  s += msg(200, 3, 0, 2, 'Known matches', 'master ids and the attributes at each match');
  s += msg(260, 0, 1, 3, 'MDM request', 'mdm.request 0.3');
  s += msg(320, 1, 2, 4, 'MDM response', 'mdm.response 0.3');
  s += msg(380, 0, 2, 5, 'Audit result', 'outcome and findings');
  s += msg(430, 3, 2, 6, 'Prior flags', 'with the auditor\u2019s decisions');
  s += msg(490, 2, 4, 7, 'Party intelligence result', 'party_intelligence.result 0.1, a separate panel');
  s += msg(540, 4, 3, 8, 'Auditor decisions', 'on matches and flags, kept for the next request');
  return s + '</svg>';
}

function sEngine(){
  return `<div class="doc"><h2>The audit engine</h2>
  <p class="lede">The audit engine turns one payload into one audit result. It reads the payload and the reference data and nothing else. It does not read the insured’s documents: the facts in the payload carry the page and box or the sheet and cell they came from, and the engine passes those citations through to the result.</p>
  <h3>What goes in and what comes out</h3>
  ${table([{t:'Part'},{t:'Content'}], ['<tr><td>Payload</td><td>The facts of one audit, each with its status, the text as printed, its source and the period it is valid for</td></tr>',
   '<tr><td>Reference data</td><td>Rates, limits, class tables and rule values by state and date. The carrier owns them and a change is a change to a table row</td></tr>',
   '<tr><td>Rule set profile</td><td>A few choices a carrier makes where a rule allows two readings. The result header records the choices</td></tr>',
   '<tr><td>Result</td><td>The outcome, the findings, every premium step, the ten checks, the review items, the records to request, and a trace of each rule that ran</td></tr>'])}
  <h3>The order of a run</h3><ol class="flow">
   <li><b>Read the payload</b>The payload is read once and never changed</li>
   <li><b>Apply an auditor’s decisions</b>A period an auditor assigned to an undated record goes on every fact of that record, and a conflict an auditor settled is no longer a conflict. This happens in memory</li>
   <li><b>Build the exposure</b>Each worker’s pay components are included, excluded or limited by the state’s rules. Contractors, leased labor and work in other states are added. Pay that belongs to an entity not on the policy is held apart</li>
   <li><b>Run the rules by stage</b>Date check, ten checks, classification, exposure adjustment, findings, premium steps, outcome and collectability. Within a stage each rule follows its dependencies</li>
   <li><b>Assemble the result</b>The findings become the step from the premium at the estimates to the final premium. Every cited fact is attached with its source</li></ol>
  <h3>What a rule is</h3>
  <p>A rule is a record, a function and some table rows. The record says what the rule does, where it comes from, the dates it applies, and the facts and tables it reads. The function holds the calculation. The tables hold every number. A rule can have several versions, and the engine picks the one whose dates contain the policy effective date. A rule may read only the tables its record lists, and only the rows for its state and date.</p>
  <p>Where a rule cannot reach a conclusion, it writes a review item. It does not choose a value.</p>
  <h3>Review by a person</h3>
  <p>An auditor can take three decisions: assign a period to a record that has no date, say which of two conflicting statements holds, or confirm an item as it stands. Each decision is recorded in the result with who decided, when and why. A decision gives the engine a fact it lacked. It never changes a rule or a table.</p>
  <h3>The result for each example</h3>
  <p>Each example case has an engine result view that sets the engine’s premium, outcome and findings beside the expected result. Where the two differ, the view lists the difference with the reason.</p>
  <h3>What the engine does not do</h3>
  <ul><li>It does not run the dual wage check.</li><li>It cannot test the class of an insured subcontractor’s own work, or the activity an employer describes for a class, because the payload does not carry those facts.</li><li>It cannot raise a request for records that depends on how a document is laid out, such as overtime printed inside regular hours.</li></ul>
  </div>`;
}

function sArchitecture(){
  return `<div class="doc"><h2>Architecture and interfaces</h2>
  <p class="lede">The audit runs in three steps, each with its own contract. The audit itself reads the records and sets the premium. MDM then establishes who is who among the parties the records name. Party intelligence then decides whether anything MDM found matters for the audit. The second and third steps never change the premium.</p>
  <h3>The architecture</h3><div class="fig">${svgArchitecture()}</div>
  <p class="cap">Blue boxes do the work, dark boxes are what the auditor and underwriter see. The audit result is complete before MDM is called, and neither later step changes it. The decisions store feeds the next request, so a party matched once is not matched again from scratch.</p>
  <h3>The interfaces in sequence</h3><div class="fig">${svgInterfaces()}</div>
  <h3>The contracts</h3>
  ${table([{t:'Interface'},{t:'From'},{t:'To'},{t:'Schema'},{t:'Holds'}], [
   '<tr><td>Payload</td><td>Document pipeline and carrier systems</td><td>Audit engine</td><td>payload 0.4</td><td>Every fact the audit needs, each with its source</td></tr>',
   '<tr><td>Audit result</td><td>Audit engine</td><td>Workbench, party intelligence</td><td>result 0.3</td><td>Outcome, findings with citations, premium steps and reconciliation</td></tr>',
   '<tr><td>MDM request</td><td>Built from the payload alone</td><td>MDM</td><td>mdm.request 0.3</td><td>Parties, officers, declared links, known matches. Identity only</td></tr>',
   '<tr><td>MDM response</td><td>MDM</td><td>Party intelligence</td><td>mdm.response 0.3</td><td>Resolutions, reuse and changes, parties found, relationships with evidence, distinctions</td></tr>',
   '<tr><td>Party intelligence result</td><td>Party intelligence</td><td>Workbench, underwriting</td><td>party_intelligence.result 0.1</td><td>Patterns, severity, recommended action, successor chain, effect on the audit</td></tr>',
   '<tr><td>Review decisions</td><td>Auditor, through the workbench</td><td>Audit engine</td><td>hitl.decisions 0.1</td><td>A period for an undated record, which of two statements holds, or a confirmation, each with who decided, when and why</td></tr>',
   '<tr><td>Decisions</td><td>Auditor, through the workbench</td><td>Decisions store</td><td>Held by the carrier</td><td>Confirmed or rejected matches, flags confirmed, noted or dismissed</td></tr>'])}
  <h3>Who owns what</h3>
  ${table([{t:'Step'},{t:'Owner'},{t:'Why'}], ['<tr><td>1. The audit</td><td>The audit platform</td><td>It applies the carrier\u2019s rules to the insured\u2019s records</td></tr>','<tr><td>2. MDM</td><td>The MDM service</td><td>Identity and relationships are reference data, shared across every line and every audit</td></tr>','<tr><td>3. Party intelligence</td><td>The audit platform</td><td>Whether a relationship matters is an audit and underwriting judgement, made by rules the carrier controls</td></tr>'])}
  </div>`;
}

function sMdm(){
  const ex = DATA.find(d=>d.key==='w14') || DATA[0];
  const kes = ex.mdm_request.parties[0];
  return `<div class="doc"><h2>Master data management (MDM)</h2>
  <p class="lede">MDM answers one question: who is who. It resolves each company and person the records name to a master record, keeps that record over time, and reports how parties relate in public registries and the carrier\u2019s own book. It makes no judgement about the audit. That is party intelligence\u2019s job.</p>
  <h3>Why one request per audit</h3>
  <p>Relationships matter only between parties. An officer who appears at both the insured and a named subcontractor is visible only because the request carries both companies and the subcontract between them. A request about one party at a time could look parties up, but could not see a connection inside the same audit.</p>
  <h3>The MDM request</h3>
  ${table([{t:'Part'},{t:'Content'}], ['<tr><td>Header</td><td>Request and case ids, the trigger (audit, new business or renewal), line, policy period, states</td></tr>','<tr><td>Parties</td><td>Every company and person the records name: names as printed, employer number or the last four digits of a person\u2019s number, addresses and roles, with officers listed inside their company. Every value cites where the audit read it</td></tr>','<tr><td>Links</td><td>Subcontracts, co-insureds, staffing firms, 1099 payments, landlords and guarantors, each declared by the records</td></tr>','<tr><td>Known match</td><td>For a party matched before: the master id, when and how it was matched, the attributes at that time, and the auditor\u2019s decision on the match</td></tr>'])}
  <h3>Matching once, not every time</h3>
  <p>A carrier sees the same companies and people audit after audit. A party matched before arrives with its known match, so MDM checks only whether its name, number or address has changed. If nothing changed, it reuses the match. If something did, it resolves the party again and says what changed.</p>
  <p>In ${esc(ex.label)}, Daniel Kessler arrives known from W1, where he led another insured at another address. His address now differs, so MDM resolves him again:</p>
  <pre style="white-space:pre-wrap;font:12px var(--mono);background:var(--paper);padding:12px;border-radius:4px">${esc(JSON.stringify((kes.officers||[])[0]||{}, null, 1))}</pre>
  <h3>The MDM response</h3>
  ${table([{t:'Layer'},{t:'Content'}], ['<tr><td>Each party</td><td>Resolved, partly resolved, not resolved or ambiguous, with the master id, confidence, whether the known match was reused, and what changed</td></tr>','<tr><td>Parties found</td><td>Companies and people the request did not hold, such as an owner absent from the officer records</td></tr>','<tr><td>Relationships</td><td>Pairs of parties with their signal and evidence, marked new when the records did not declare them</td></tr>','<tr><td>Distinctions</td><td>Pairs judged to be different parties despite similar names or a shared street</td></tr>'])}
  <h3>How MDM finds a relationship</h3>
  ${table([{t:'Signal'},{t:'What it detects'}], ['<tr><td>Officer overlap</td><td>The same officer at more than one company</td></tr>','<tr><td>Nickname match</td><td>Name variants of one person, such as Bob and Robert</td></tr>','<tr><td>Address continuity</td><td>The same address across a company closing and another forming</td></tr>','<tr><td>Name similarity</td><td>Business names that follow successor patterns: a street name kept, a small rebrand</td></tr>'])}
  <h3>Sources</h3><p>Secretaries of State in every state, the federal motor carrier registry, OSHA establishment records, SEC EDGAR, BLS injury and wage data, and the carrier\u2019s own book of insureds.</p>
  <h3>Delivery</h3><p>The audit completes first. MDM answers afterwards, so the audit never waits on it. MDM may cache resolved parties by employer number, but a known match in the request takes precedence.</p>
  <p>Every example case shows its MDM request and response under Party intelligence, step 2.</p></div>`;
}

function sParties(){
  return `<div class="doc"><h2>Party intelligence</h2>
  <p class="lede">An audit reads one insured\u2019s records. Some premium it should recover sits outside them: payroll moved into a related company, a cancelled business reopened under a new name, a subcontractor quietly owned by the insured\u2019s president. MDM finds the relationships. Party intelligence decides whether they matter, by rules the carrier controls.</p>
  <h3>Three kinds of difference</h3>
  ${table([{t:'Kind'},{t:'Example'},{t:'Who finds it'}], ['<tr><td>Honest difference</td><td>The business grew, shrank or changed what it does</td><td>The audit</td></tr>','<tr><td>Rule error</td><td>A wrong class, overtime not separated, an officer wrongly included</td><td>The audit</td></tr>','<tr><td>Deliberate understatement</td><td>Cash pay, workers on 1099, uninsured subcontractors, payroll hidden in related companies</td><td>The audit, and for related companies MDM and party intelligence together</td></tr>'])}
  <h3>What party intelligence reads</h3>
  ${table([{t:'Input'},{t:'Why'}], ['<tr><td>The MDM response</td><td>The parties, the relationships with their evidence, and the distinctions</td></tr>','<tr><td>The audit result</td><td>The outcome and findings, so a pattern is read against what the audit already found</td></tr>','<tr><td>Flags raised before, with the auditor\u2019s decisions</td><td>A pattern already confirmed is reported again as known, and one the auditor dismissed is not raised again unless its evidence changes</td></tr>'])}
  <h3>Patterns, and what each asks of the carrier</h3>
  <p>Most relationships are legitimate. The value is in telling them apart, not in flagging every match.</p>
  ${table([{t:'Pattern'},{t:'Reading'},{t:'Severity'},{t:'Action'}], ['<tr><td>Holding company</td><td>Legitimate</td><td>Info</td><td>Note only</td></tr>','<tr><td>Family enterprise</td><td>Legitimate</td><td>Info</td><td>Aggregate exposure for underwriting</td></tr>','<tr><td>Project entity</td><td>Legitimate, a developer\u2019s company for one project</td><td>Info</td><td>Note only</td></tr>','<tr><td>Officer network</td><td>Usually legitimate</td><td>Info</td><td>Note only</td></tr>','<tr><td>Undeclared affiliation</td><td>A related company the records did not declare, such as a subsidiary paid as a subcontractor</td><td>High</td><td>Hold for an auditor</td></tr>','<tr><td>Successor evasion</td><td>A new company formed to escape an unpaid audit or a poor record</td><td>High</td><td>Hold for an auditor, or refer to underwriting for a new application</td></tr>','<tr><td>Contractor and subcontractor arbitrage</td><td>Work routed through subcontractors to avoid premium</td><td>High</td><td>Hold for an auditor</td></tr>'])}
  <h3>The audit result stays its own</h3>
  <p>The party intelligence result sits beside the audit result as a separate record. It never changes the premium, the findings or the outcome, which rest on their own citations. Each pattern names the relationships in MDM\u2019s response it rests on, so the reasoning can be checked.</p>
  <h3>In the example cases</h3>
  ${table([{t:'Case'},{t:'Pattern'},{t:'Action'}], DATA.filter(d=>d.intel && d.intel.flags.length && !d.key.endsWith('-first')).map(d=>`<tr><td><a href="#example-${d.key}-party" data-goto="${d.key}" data-view="party">${esc(d.label.replace(' revision',''))}</a> ${esc(d.insured)}</td><td>${esc(d.intel.flags.map(f=>FLAG_NAMES[f.type]+(f.previously_reported?' (reported before)':'')).join(', '))}</td><td>${esc([...new Set(d.intel.flags.map(f=>ACTION_NAMES[f.recommended_action]))].join(', '))}</td></tr>`))}
  </div>`;
}

function sNetworks(){
  const cards = NET.clusters.map(c => {
    const nodes = c.members.map(m => ({id:m.id, label:m.name, person:m.person, found:m.registry_only}));
    // officers drawn dotted, or dashed when only the registry shows them; other connections found by the service dashed
    const edges = c.edges.map(e => ({a:e.from, b:e.to, kind: (e.type==='officer_of'||e.type==='owner_of') ? (e.visible==='public_registry' ? 'found' : 'officer') : (e.visible==='audit_records' ? 'declared' : 'found'), label:e.label}));
    const pairs = new Set();
    (c.chain||[]).forEach((e,i,arr)=>{ const k = [i ? arr[i-1].party : '', e.party].sort().join('|'); if (i && arr[i-1].party!==e.party && !pairs.has(k)){ pairs.add(k); edges.push({a:arr[i-1].party, b:e.party, kind:'found', label:'Successor'}); } });
    return `<div class="sheet" style="margin:14px 0"><h3 style="margin-top:0">${esc(FLAG_NAMES[c.flag]||c.flag)} <span style="font-weight:400;color:var(--ink-3)">${esc(c.cases.join(', '))}</span></h3>
      <div class="fig">${netSvg(nodes, edges, 640, 300)}</div><p>${esc(c.why)}</p><p class="cap">Action: ${esc(ACTION_NAMES[c.action]||c.action)}.${(c.chain||[]).length?' Chain: '+c.chain.map(e=>esc(e.date+' '+human2(e.event)+', '+e.name)).join(' → '):''}</p></div>`; }).join('');
  const neg = NET.distinctions.map(x => `<tr><td>${esc(x.a)}</td><td>${esc(x.b)}</td><td>${esc(x.cases.join(', '))}</td><td>${esc(x.reason)}</td></tr>`);
  const shared = NET.shared_people.map(p => `<tr><td>${esc(p.name)}</td><td>${esc(p.roles.join('; '))}</td><td>${esc(p.cases.join(', '))}</td></tr>`);
  return `<div class="doc"><h2>Party networks</h2>
  <p class="lede">The example cases share people and companies, as a real book does. These networks are what MDM should find across them, and the patterns party intelligence should recognise. Each is drawn from the parties’ own records and from public registries.</p>${NET_KEY}
  ${cards}
  <h3>People who appear in more than one case</h3>${table([{t:'Person'},{t:'Roles'},{t:'Cases'}], shared)}
  <h3>Pairs MDM must keep apart</h3><p>Similar names, a shared street or a landlord are not relationships. MDM should judge each of these pairs to be different parties.</p>
  ${table([{t:'Party'},{t:'Party'},{t:'Cases'},{t:'Why they differ'}], neg)}</div>`;
}

// ---------------------------------------------------------------- routing and events
const SECTIONS = {overview:sOverview, process:sProcess, rules:sRules, premium:sPremium, sources:sSources, reference:sReference, format:sFormat, findings:sFindings, engine:sEngine, architecture:sArchitecture, mdm:sMdm, parties:sParties, cases:sCases, examples:renderExamples, networks:sNetworks};
let section = 'overview';
function render(){
  document.querySelectorAll('.nav a').forEach(a=>{ if (a.dataset.s===section) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current'); });
  document.getElementById('msel').value = section;
  document.getElementById('main').innerHTML = SECTIONS[section]();
  if (section === 'reference'){ const sel = document.getElementById('state-sel'); sel.value = 'GA'; document.getElementById('state-card2').innerHTML = stateCard('GA'); }
}
function hashName(){ return section === 'examples' ? `example-${exState.key}-${exState.view}` : section; }
function readHash(){
  const h = (location.hash||'').slice(1);
  const m = h.match(/^example-(.+)-(payload|result|party)$/);
  if (m && DATA.some(d=>d.key===m[1])){ section = 'examples'; exState = {key:m[1], view:m[2]}; return; }
  if (SECTIONS[h]) section = h;
}
function go(s, push){ section = s; const h = '#'+hashName(); if (location.hash !== h) history.replaceState(null,'',h); render(); window.scrollTo({top:0}); }

document.getElementById('nav').innerHTML = NAV.map(([k,t],i)=>`${k==='cases'?'<div class="grp">Examples</div>':''}<a href="#${k}" data-s="${k}"><span class="no">${k==='cases'||k==='examples'||k==='networks'?'':i+1}</span><span>${t}</span></a>`).join('');
document.getElementById('msel').innerHTML = NAV.map(([k,t])=>`<option value="${k}">${t}</option>`).join('');
document.getElementById('nav').addEventListener('click', e=>{ const a = e.target.closest('a[data-s]'); if (a){ e.preventDefault(); go(a.dataset.s); } });
document.getElementById('msel').addEventListener('change', e=>go(e.target.value));
document.getElementById('main').addEventListener('change', e=>{ if (e.target.id==='state-sel') document.getElementById('state-card2').innerHTML = stateCard(e.target.value); });
document.getElementById('main').addEventListener('click', e=>{
  const t = e.target;
  const info = t.closest('[data-info]'); if (info && !t.closest('[data-r]')){ e.stopPropagation(); infoPanel(info.dataset.info, info.dataset.key, info); return; }
  const bx = t.closest('[data-r]'); if (bx){ valuePanel(registry[+bx.dataset.r], bx); return; }
  const tile = t.closest('.tile'); if (tile){ document.querySelectorAll('.tile').forEach(x=>x.classList.remove('sel')); tile.classList.add('sel'); document.getElementById('state-card').innerHTML = stateCard(tile.dataset.state); return; }
  const g = t.closest('[data-goto]'); if (g){ exState = {key:g.dataset.goto, view:g.dataset.view||'result'}; go('examples'); return; }
  const cb = t.closest('.case-btn'); if (cb){ exState.key = cb.dataset.key; go('examples'); return; }
  const vb = t.closest('[data-exview]'); if (vb){ exState.view = vb.dataset.exview; go('examples'); return; }
  const rb = t.closest('.row-btn'); if (rb){ const tr = document.getElementById(rb.dataset.row); const open = tr.hidden; tr.hidden = !open; rb.setAttribute('aria-expanded', String(open)); return; }
  const fh = t.closest('.fh'); if (fh){ const f = document.getElementById(fh.dataset.f); f.classList.toggle('open'); fh.setAttribute('aria-expanded', String(f.classList.contains('open'))); return; }
});
document.getElementById('main').addEventListener('keydown', e=>{ if ((e.key==='Enter'||e.key===' ') && e.target.matches('[role="button"][data-info]')){ e.preventDefault(); infoPanel(e.target.dataset.info, e.target.dataset.key, e.target); } });
document.getElementById('dr-close').addEventListener('click', closeDrawer);
document.getElementById('scrim').addEventListener('click', closeDrawer);
document.addEventListener('keydown', e=>{ if (e.key==='Escape') closeDrawer(); });
window.addEventListener('hashchange', ()=>{ readHash(); render(); });
readHash(); render();
