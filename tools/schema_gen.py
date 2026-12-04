import json
STATES = "^[A-Z]{2}$"
def ref(n): return {"$ref": f"#/$defs/{n}"}
def arr(x, desc=None):
    d={"type":"array","items":x}
    if desc: d["description"]=desc
    return d
def obj(props, required=(), desc=None, extra=False):
    d={"type":"object","properties":props,"additionalProperties":extra}
    if required: d["required"]=list(required)
    if desc: d["description"]=desc
    return d
def env(n, enum=None, desc=None):
    if enum:
        d={"allOf":[ref(n),{"properties":{"value":{"enum":enum+[None]}}}]}
    else:
        d=ref(n)
    if desc:
        d={"allOf":[d], "description":desc} if "$ref" in d else {**d,"description":desc}
    return d

AD="address_env"
S="string_env"; N="number_env"; M="money_env"; D="date_env"; B="bool_env"; ST="state_env"
ID={"type":"string","minLength":1}
DATE={"type":"string","format":"date"}
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'builder'))
from doctypes import DOC_TYPES
RT = {"enum": list(DOC_TYPES), "description": "A record type from the closed list, the workbook's Document Types sheet"}
OTHER_NAMES=lambda: arr(obj({"use":{"enum":["trade","as_printed"],"description":"trade for a trade name or DBA, as_printed for a name printed differently from the legal name"},"name":env(S)},required=["use","name"]),"Names other than the legal name, each cited where printed")
ADDRS=lambda: arr(obj({"use":{"enum":["street","mailing","location"],"description":"street for a business address, mailing for a PO box or mail-only address, location for a place of business other than the main one."},"address":env(AD)},required=["use","address"]),"Addresses found, each with its source.")
FEIN=lambda: env(S,desc="Full employer identification number of a company, written NN-NNNNNNN.")
SSN4=lambda: env(S,desc="Last four digits of an individual's Social Security number. The full number is never stored.")

source_ref = obj({
  "source_class":{"enum":["document","policy_system","billing_system","underwriting_system","claims_system","audit_workflow","reference_data","external","derived"]},
  "document_id":{"type":"string"},
  "page":{"type":"integer","minimum":1},
  "box":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4,"description":"Bounding box: left, top, right, bottom. In points from the top left of a PDF page, or in pixels of an image file."},
  "sheet":{"type":"string"},
  "cell":{"type":"string","description":"Cell or range, for example B14 or B2:B40."},
  "system_file":{"type":"string","description":"Extract file, for example systems/policy.json."},
  "record_id":{"type":"string"},
  "note":{"type":"string"},
  "line":{"type":"integer","minimum":1,"description":"Line number in an email file, counting from 1."},
  "paragraph":{"type":"integer","minimum":1,"description":"Paragraph number in a Word document, counting from 1."},
  "attachment":{"type":"string","description":"File name of the attachment, when the document is attached to an email."},
  "parts":{"type":"array","description":"Every printed value a sum or a derived value uses, each with its location and its text as printed.","items":{"type":"object","properties":{
     "document_id":{"type":"string"},"page":{"type":"integer","minimum":1},"box":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"sheet":{"type":"string"},"cell":{"type":"string"},"line":{"type":"integer","minimum":1},"paragraph":{"type":"integer","minimum":1},"attachment":{"type":"string"},"raw":{"type":"string"}},
     "required":["document_id","raw"],"additionalProperties":False}},
  "formula":{"type":"string","description":"How a derived value is computed from its parts."}
}, required=["source_class"], desc="Where a value came from. A value read once cites its location. A sum lists its parts. A derived value gives its formula and parts.")

BASES = ["printed","document_period","document_date","message_date","received_date","inferred","system_record","auditor_decision"]
validity = {
  "type":["object","null"],
  "description":"When the fact is true, and how that was found. Null when no date applies: a fact with no value, or a derived fact whose derivation has no date to take from its parts.",
  "properties":{
    "kind":{"enum":["period","as_of","unknown"],"description":"period for a fact that holds over a span, as_of for a snapshot, unknown when no date can be found"},
    "from":{"type":"string","format":"date"},"to":{"type":"string","format":"date"},"as_of":{"type":"string","format":"date"},
    "basis":{"enum":BASES,"description":"printed: the date is printed with the fact. document_period: the period printed on the document. document_date: the document's own date, as an as-of date. message_date: the sent date of the email or letter carrying the fact. received_date: only the date received is known, so the period is unknown. inferred: derived from other facts, with a note. system_record: the date fields of the carrier system record. auditor_decision: an auditor decided the period of a record that carries no date"},
    "source":{"type":"object","description":"Where the date is printed. Required when basis is printed.","properties":{"document_id":{"type":"string"},"page":{"type":"integer","minimum":1},"box":{"type":"array","items":{"type":"number"},"minItems":4,"maxItems":4},"sheet":{"type":"string"},"cell":{"type":"string"},"line":{"type":"integer","minimum":1},"paragraph":{"type":"integer","minimum":1},"attachment":{"type":"string"},"raw":{"type":"string"}},"required":["document_id","raw"],"additionalProperties":False},
    "note":{"type":"string","description":"How an inferred date was derived"}
  },
  "required":["kind","basis"],"additionalProperties":False,
  "allOf":[{"if":{"properties":{"kind":{"const":"period"}},"required":["kind"]},"then":{"required":["from","to"]}},
           {"if":{"properties":{"kind":{"const":"as_of"}},"required":["kind"]},"then":{"required":["as_of"]}},
           {"if":{"properties":{"basis":{"const":"printed"}},"required":["basis"]},"then":{"required":["source"]}}]
}

def base_env(value_schema, desc):
    return {
      "type":"object","description":desc,
      "required":["status"],
      "properties":{
        "status":{"enum":["stated","not_stated","not_extractable","not_returned"]},
        "raw":{"type":["string","null"],"description":"The value exactly as it appears in the source, before normalization."},
        "value":value_schema,
        "confidence":{"type":["number","null"],"minimum":0,"maximum":1,"description":"Extractor confidence from 0 to 1. Null for system and reference values. A derived value carries the lowest confidence among its parts, and is null when it has no parts."},
        "source":{"oneOf":[ref("source_ref"),{"type":"null"}]},
        "valid":ref("validity")
      },
      "additionalProperties":False,
      "if":{"properties":{"status":{"const":"stated"}}},
      "then":{"required":["value","source"],"properties":{"value":{"not":{"type":"null"}},"source":{"type":"object"}}},
      "else":{"properties":{"value":{"type":"null"}}}
    }

defs = {
 "source_ref": source_ref,
 "validity": validity,
 "string_env": base_env({"type":["string","null"]},"A text value with its status and source."),
 "number_env": base_env({"type":["number","null"]},"A numeric value. Read into a decimal type, never binary floating point."),
 "money_env": base_env({"type":["number","null"]},"An amount in US dollars, at most two decimal places. Read into a decimal type, never binary floating point."),
 "date_env": base_env({"type":["string","null"],"format":"date"},"A date as YYYY-MM-DD."),
 "bool_env": base_env({"type":["boolean","null"]},"A true or false value."),
 "address_env": base_env({"type":["object","null"],"properties":{"street":{"type":"string","minLength":1},"city":{"type":"string","minLength":1},"state":{"type":"string","pattern":STATES},"zip":{"type":"string","pattern":"^\\d{5}(-\\d{4})?$"}},"required":["street","city","state","zip"],"additionalProperties":False},"A postal address in street, city, state and ZIP. The raw text keeps the address as printed."),
 "state_env": base_env({"type":["string","null"],"pattern":STATES},"A two-letter state code."),
 "quarter": {"type":"string","pattern":"^[0-9]{4}-Q[1-4]$"},
 "class_ref": obj({"state":env(ST),"class_code":env(S)},required=["state","class_code"],desc="A class code always travels with its state."),
}

header = obj({
 "audit_id":ID,"engagement_id":{"type":"string"},"policy_number":ID,
 "line":{"enum":["WC","GL"]},"audit_type":{"enum":["field","telephone","mail"]},
 "stage":{"enum":["interim","final","revised"]},
 "format_version":{"enum":["0.3","0.4"]},"profile":{"const":"premium_audit"}
},required=["audit_id","policy_number","line","audit_type","stage","format_version","profile"],desc="Payload header. Plain values, not envelopes.")

exposure_item = obj({"state":env(ST),"class_code":env(S),"basis":env(S,["payroll","gross_sales","total_cost","area","units","admissions","each","total_operating_expenditures","per_capita"]),"amount":env(N),"rate":env(N),"effective_from":env(D)},required=["state","class_code","basis","amount"])

EVIDENCE = arr(ref("source_ref"), "The records that show the fact, each as a source")
PAY_COMPONENTS_R2 = ["equity_vesting","prevailing_wage_trust","military_pay","third_party_sick_pay","perquisite","store_certificate","group_insurance","idle_time","retroactive_wage","deferred_compensation","guaranteed_wage","shift_differential","per_diem",
                     "piecework","tool_allowance","annuity","employee_discount","supper_money","uniform_allowance","employer_plan_contribution","automatic_gratuities"]
policy_r2 = {
 "stop_gap_estimates":arr(obj({"state":env(ST),"amount":env(N)},required=["state","amount"]),"Estimated payroll in a stop gap state, which the deposit premium includes"),
 "employers_liability_limits":obj({"each_accident":env(M),"policy_limit":env(M),"each_employee":env(M)},desc="Employers liability limits printed on the information page"),
 "audit_period":obj({"from":env(D),"to":env(D)},required=["from","to"],desc="The audit period, when it differs from the policy period"),
 "premium_credits":arr(obj({"type":env(S,["safety_committee","drug_free_workplace","safety_program"]),"state":env(ST),"certified_from":env(D),"certified_to":env(D),"evidence":EVIDENCE},required=["type"]),"Credits that need proof at audit"),
 "long_term":obj({"months":env(N),"fixed_rate":env(B)},desc="A policy longer than one year and 16 days"),
 "cancellation_detail":None,
 "voluntary_compensation":arr(obj({"group":env(S),"state_law":env(S),"class_code":env(S),"payroll":env(M)},required=["group"]),"Voluntary compensation endorsement, by designated group"),
 "deductible":obj({"amount":env(M),"percent":env(N),"evidence":EVIDENCE},desc="A deductible, as an amount or a percent"),
 "schedule_rating":obj({"percent":env(N),"evidence":EVIDENCE},desc="Schedule rating set at inception, a credit or a debit"),
 "assigned_risk":obj({"is_assigned_risk":env(B),"plan_name":env(S)},desc="Whether the policy is in the assigned risk plan, and the plan"),
 "wage_credit_program":env(S,["CCPAP","PCCPAP","CPAP"],desc="The construction classification premium credit program the policy takes part in, as the rating worksheet names it"),
 "carrier":env(S,desc="The insurer that wrote the policy, as the policy system holds it. The engine reads its rates and constants by carrier"),
}
del policy_r2["cancellation_detail"]

policy = obj({
 "named_insureds":arr(obj({"entity_id":ID,"name":env(S),"other_names":OTHER_NAMES(),"fein":FEIN(),"addresses":ADDRS()},required=["entity_id","name"])),
 "period":obj({"effective_date":env(D),"expiration_date":env(D)},required=["effective_date","expiration_date"]),
 "cancellation":obj({"is_cancelled":env(B),"date":env(D),"initiated_by":env(S,["insured","carrier"]),"reason":env(S),"pro_rata_endorsement":env(B)},required=["is_cancelled"]),
 "endorsements":arr(obj({"endorsement_id":ID,"form_number":env(S),"effective_date":env(D),"change_type":env(S,["named_insured","class","state","rate","rating_plan","other","waiver_of_subrogation","wrap_up_exclusion","noncompliance_charge"]),"detail":env(S),"waiver_type":env(S,["blanket","specific"]),"classes":arr(env(S)),"class_from":env(S,desc="The class an endorsement that changes a class replaces"),"class_to":env(S,desc="The class that takes its place"),"count":env(N,desc="The number of items the endorsement names, for example the additional insureds")},required=["endorsement_id","effective_date","change_type"])),
 "states_3a":arr(env(ST)),
 "states_3c":obj({"rule":env(S,["all_except_3a_and_monopolistic","listed","none"]),"states":arr(env(ST))},required=["rule"]),
 "stop_gap_states":arr(env(ST)),
 "federal_endorsements":arr(env(S,["uslh","maritime","fela"])),
 "rating_plan":env(S,["guaranteed_cost","retrospective","large_deductible","dividend"]),
 "estimated_exposure":arr(exposure_item),
 "rating_factors":arr(obj({"state":env(ST),"experience_mod":env(N),"schedule_rating":env(N),"el_increased_limits_factor":env(N),
     "per_capita_charges":arr(obj({"class_code":env(S),"count":env(N),"charge":env(M)},required=["class_code"])),
     "premium_discount_ref":env(S),"expense_constant":env(M),"minimum_premium":env(M),
     "assessments":arr(obj({"name":env(S),"rate":env(N),"amount":env(M)},required=["name"]))},required=["state"])),
 "locations":arr(obj({"location_id":ID,"state":env(ST),"city":env(S)},required=["location_id","state"])),
 **policy_r2
},required=["named_insureds","period","cancellation","endorsements","rating_plan","estimated_exposure","rating_factors"])

billing = obj({"deposit_premium":env(M),"interim_adjustments":arr(obj({"period_start":env(D),"period_end":env(D),"amount":env(M),"reported_payroll":arr(obj({"class_code":env(S),"amount":env(M)},required=["class_code","amount"]),"The payroll the insured reported on the monthly report for the month, by class, for a policy billed on monthly reports")},required=["period_start","period_end","amount"]))},required=["deposit_premium","interim_adjustments"])

workflow = obj({
 "notice":obj({"sent_at":env(D),"method":env(S,["certified_mail","courier","electronic"])},desc="The notice of additional premium"),
 "completed_on":env(D,desc="The day this audit was completed, as the audit workflow system holds it"),
 "dispute_date":env(D,desc="The day the insured disputed the first audit, on a revised audit"),
 "records_requested":arr(obj({"record_type":RT,"period_start":env(D),"period_end":env(D),"requested_date":env(D)},required=["record_type"])),
 "attempts":arr(obj({"attempt_date":env(D),"method":env(S,["mail","email","phone","portal","visit"]),"recipient":env(S),"request_type":env(S,["initial","follow_up","final_notice"])},required=["attempt_date","method"]))
},required=["records_requested","attempts"])

records = obj({
 "received":arr(obj({"document_id":ID,"record_type":RT,"period_start":env(D),"period_end":env(D),"legibility":env(S,["clear","partial","illegible"]),"received_date":env(D),"document_date":env(D),"as_of_date":env(D),"date_basis":{"enum":BASES,"description":"How the document_date, period and as_of_date were found"},
   "relations":arr(obj({"relation":{"enum":["corrects","duplicates","replaces","part_of"],"description":"How this record relates to the other: corrects (an amended or corrected record), duplicates (the same record received again), replaces (a newer version of the same record), part_of (a page or attachment of the other)"},
     "document_id":ID,"source":ref("source_ref")},required=["relation","document_id"]),"Links from this record to other records received")},required=["document_id","record_type"])),
 "other_parties":arr(obj({"party_ref":ID,"role":{"enum":["payee_1099","landlord","guarantor","parent_company","subcontractor_officer","registered_agent","program_sponsor","other"]},"related_to":{"type":"string","description":"The entity, subcontractor or other party this party is tied to in the records."},"name":env(S),"title":env(S),"fein":FEIN(),"ssn_last4":SSN4(),"addresses":ADDRS()},required=["party_ref","role","name"]),"Other companies and people the records name: 1099 recipients outside the subcontractor and contractor sections, landlords, guarantors, subcontractor officers and registered agents. The matching request draws on them."),
 "entities_in_records":arr(obj({"entity_id":ID,"name":env(S),"other_names":OTHER_NAMES(),"fein":FEIN(),"addresses":ADDRS(),"first_period":{"$ref":"#/$defs/quarter"},"acquired_on":env(D,desc="The day the insured acquired the entity, from the purchase agreement")},required=["entity_id","name"])),
 "operations_description":env(S),
 "locations_in_records":arr(obj({"location_id":ID,"state":env(ST),"city":env(S)},required=["location_id","state"])),
 "next_term_plans":env(S)
},required=["received","entities_in_records","operations_description"])

src_amount = lambda kinds: obj({"source_type":{"enum":kinds},"entity_id":{"type":"string"},"state":env(ST),"period":{"$ref":"#/$defs/quarter"},"period_start":env(D),"period_end":env(D),"amount":env(M)},required=["source_type","amount"])
sources = obj({
 "payroll":arr(src_amount(["form_941","form_940","form_943","state_ui","w3","payroll_register","general_ledger","tax_return","voluntary_form"])),
 "sales":arr(src_amount(["tax_return","sales_tax_return","general_ledger","sales_journal","voluntary_form"]))
},required=["payroll","sales"])

pay_comp = obj({"hours":env(N,desc="The hours the record prints for the entry: regular hours on a regular entry, overtime hours on an overtime straight pay entry. Given for a worker in one class"),"in_payroll_records":env(B,desc="False when the payroll register does not show this pay and another record does"),"detail":env(S,["company_auto","incentive_vacation","education","relocation","overnight_documented","overnight_undocumented","time_worked","accrued_vacation","release_payment"],desc="The sub-type that decides the treatment of a perquisite, a per diem or severance"),"period":{"$ref":"#/$defs/quarter"},"period_start":DATE,"period_end":DATE,"component":{"enum":["regular","overtime_straight","overtime_premium","bonus","commission","holiday_vacation_sick","tips","service_charge","salary_deferral","employer_contribution","allowance","expense_reimbursement","severance","board_lodging","other"]+PAY_COMPONENTS_R2},"state":{"type":"string","pattern":STATES},"class_code":{"type":["string","null"],"description":"The class, or null where the payroll falls in no rated class, as office payroll does in general liability."},"amount":env(M,desc="The amount. A sum of printed values lists each printed value among its source parts. A computed amount, such as the overtime premium, is derived and gives its formula.")},required=["period","period_start","period_end","component","state","class_code","amount"],desc="Pay of one kind for one worker over part of a quarter. Period, dates, kind of pay, state and class describe the entry. The dates are the first and last check dates of the rows it adds. Only the amount is read from the records.")
worker = obj({
 "worker_id":ID,"name":env(S),"ssn_last4":env(S),"entity_id":{"type":"string"},"title":env(S),"hire_date":env(D),"termination_date":env(D),
 "worker_type":env(S,["employee","officer","partner","member","sole_proprietor","casual","migrant_seasonal"]),
 "pay_components":arr(pay_comp),
 "overtime":arr(obj({"period":{"$ref":"#/$defs/quarter"},"period_start":DATE,"period_end":DATE,"overtime_total":env(M),"premium_portion":env(M),"shown_separately":env(B),"double_time_hours":env(N),"double_time_pay":env(M),"record_basis":env(S,["extra_pay_separate","combined_total"]),"rate_increase":env(B)},required=["period","period_start","period_end","overtime_total","premium_portion","shown_separately"])),
 "expense_allowances":arr(obj({"period":{"$ref":"#/$defs/quarter"},"amount":env(M),"records_support":env(B)},required=["amount","records_support"])),
 "weekly_pay":arr(obj({"week_ending":env(D),"class_code":env(S),"amount":env(M),"hours":env(N),"jobsite_id":{"type":"string","description":"The job site the week was worked at, where the records name it"}},required=["week_ending","amount"]),"Weekly pay, for the New York payroll cap"),
 "class_assignments":arr(obj({"state":{"type":"string","pattern":STATES},"class_code":{"type":["string","null"]},"period_start":DATE,"period_end":DATE,"share":env(N),"hours":env(N),"miles":env(N),"source":ref("source_ref")},required=["state","class_code","source"],desc="The class the insured assigns to the worker, with the source of that assignment.")),
 "exception_support":obj({"class_code":env(S),"separated_work_area":env(B),"field_duties":env(B)}),
 "division_support":obj({"records_by_class":env(B)}),
 "federal_indicators":arr(env(S,["dock","vessel","pier","railroad"])),
 "location_id":env(S,desc="The location the worker's department works at, from the carrier's location list"),
 "duties":arr(obj({"description":env(S,desc="What the position description says the worker does"),"activity":env(S),"role":env(S),"basic_class":env(S),"separate_class":env(S),"construction_class":env(S),"period_start":DATE,"period_end":DATE},required=["description"]),"The work a position description or job log records for the worker, and its kind, for the rules that read duties"),
 "work_locations":arr(obj({"kind":env(S,["land","piers_and_vessels"]),"hours":env(N),"period_start":DATE,"period_end":DATE},required=["kind","hours"]),"Hours a time record shows at each kind of work location, for the rules on work over water and on vessels")
},required=["worker_id","name","worker_type","pay_components","class_assignments"])

officer = {**obj({"worker_id":ID,"name":env(S),"addresses":ADDRS(),"entity_id":{"type":"string","description":"The entity the officer serves. Officers on the payroll serve the entity of their worker record."},"title":env(S),"ownership_pct":env(N),"entity_type":env(S,["corporation","llc","partnership","sole_proprietorship"]),"state":env(ST),"election":env(S,["included","excluded","none"]),"election_effective":env(D),"election_expires":env(D,desc="The day the exemption certificate of an officer who elected not to be covered expires"),"valid":ref("validity"),"weeks_served":env(N),"unpaid":env(B),"other_corporations":arr({"type":"string"},"Other corporations that pay the same officer, as entity ids")},required=["election"]),"anyOf":[{"required":["worker_id"]},{"required":["name"]}],"description":"An officer or owner. Officers on the payroll carry worker_id. Owners and officers who draw no payroll carry name, usually from the underwriting submission."}
cov = obj({"coverage_type":env(S,["workers_comp","general_liability"]),"insurer":env(S),"policy_number":env(S),"effective_date":env(D),"expiration_date":env(D),"insured_name_on_certificate":env(S),"insured_address_on_certificate":env(AD,desc="The insured's address as printed on the certificate. It belongs to the company the certificate names, which may differ from the subcontractor.")},required=["coverage_type","effective_date","expiration_date"])
sub = obj({"sub_id":ID,"legal_name":env(S),"fein":FEIN(),"ssn_last4":SSN4(),"addresses":ADDRS(),
 "payments":arr(obj({"payment_date":env(D),"amount":env(M),"invoice_ref":env(S),"job_id":{"type":"string"},"work_start":env(D),"work_end":env(D)},required=["amount"])),
 "subcontract_type":env(S,["labor_only","labor_and_materials","equipment_with_operator","piecework"]),
 "labor_amount":env(M),"coverage":arr(cov),
 "exemption":obj({"state":env(ST),"exemption_type":env(S),"effective_date":env(D),"expiration_date":env(D)})
},required=["sub_id","legal_name","payments","subcontract_type","coverage"])
payee = obj({"payee_id":ID,"name":env(S),"fein":FEIN(),"ssn_last4":SSN4(),"addresses":ADDRS(),"amount":env(M),"own_business_registration":env(B),"own_coverage":env(B),"written_contract":env(B),"works_like_employee":env(B),"state_split":arr(obj({"state":env(ST),"miles":env(N),"share":env(N),"period":{"$ref":"#/$defs/quarter"}},required=["state","share"]),"The share of the payee's work in each state, from a mileage record"),"payments":arr(obj({"payment_date":env(D),"amount":env(M)},required=["payment_date","amount"]),"The payments to the payee in the vendor ledger, by date")},required=["payee_id","name","amount"])
leased_invoice = obj({"invoice_ref":env(S),"period_start":env(D),"period_end":env(D),"amount":env(M),"hours":env(N),"bill_rate":env(M),"wages":env(M),"firm_covers_workers":env(B)},required=["amount"])
leased = obj({"policy_model":env(S,["master","multiple_coordinated","multiple_peo"]),"firm_id":ID,"firm_name":env(S),"fein":FEIN(),"firm_addresses":ADDRS(),"alternate_employer_endorsement":env(B),"pay_rate":env(M,desc="The hourly pay the agreement says the firm pays the assigned workers"),"bill_rate":env(M,desc="The hourly rate the agreement says the client pays the firm"),"invoices":arr(leased_invoice,"Each invoice from the firm, with its period, amount and whether the firm covered its workers for that period")},required=["firm_id","firm_name","invoices"])
gl = obj({"sales_ledger":arr(obj({"item":env(S,desc="An item of gross sales, as the Rule 24 list of the reference pack names it"),"amount":env(M),"include":env(B),"month":{"type":"string","pattern":"^[0-9]{4}-[0-9]{2}$"},"class_code":env(S,desc="The class the line belongs to, where a policy has ledgers for more than one class"),"wholesale_value":env(M,desc="The wholesale value, for goods moved to the insured's own store"),"evidence":EVIDENCE},required=["item","amount","include"]),"Gross sales built item by item"),
 "area":env(N,desc="Area, in square feet"),
 "spaces":arr(obj({"class_code":env(S),"area":env(N,desc="Area of the space, in square feet"),"mechanical_area":env(N,desc="The part of the space used only for building maintenance or mechanical equipment, in square feet")},required=["class_code","area"]),"The spaces of an area-rated class"),"admissions":env(N,desc="Admissions, in persons"),
 "subline_exposures":arr(obj({"subline":env(S,["premises_operations","products_completed_operations"]),"class_code":env(S),"basis":env(S,["payroll","gross_sales","total_cost","area","units","admissions","each","total_operating_expenditures","per_capita"]),"amount":env(N)},required=["subline","class_code","basis","amount"]),"Exposure by subline, for minimum premiums"),
 "basis_amounts":arr(obj({"state":env(ST),"class_code":env(S),"basis":env(S,["payroll","gross_sales","total_cost","area","units","admissions","each","total_operating_expenditures"]),"amount":env(N),"exclusions_applied":arr({"type":"string"})},required=["state","class_code","basis","amount"])),
 "subcontract_cost":arr(obj({"sub_id":ID,"amount":env(M),"insured_for_gl":env(B),"work_performed":env(S,desc="The work the ledger memo describes for the payments, in the ledger's words")},required=["sub_id","amount"]))},required=["basis_amounts","subcontract_cost"])
claim = obj({"claim_id":ID,"date_of_loss":env(D),"claimant_name":env(S),"claimant_last4":env(S),"employer_entity_id":{"type":"string"},"occupation":env(S),"accident_state":env(ST)},required=["claim_id","date_of_loss"])
prior = obj({"period_start":env(D),"period_end":env(D),"exposure":arr(exposure_item),"findings":arr({"type":"string","pattern":"^F([1-9]|1[0-2])$"})})

stmt = obj({"value":{},"valid":ref("validity"),"source":ref("source_ref")},required=["value","valid"],desc="One dated statement about the subject")
timeline = obj({"subject":{"type":"string","description":"The entity or person the timeline describes"},
  "attribute":{"enum":["title","address","ownership_pct","legal_name","class_code"]},
  "statements":arr(stmt),
  "intervals":arr(obj({"value":{},"from":{"type":"string","format":"date"},"to":{"type":["string","null"],"format":"date"},"statements":{"type":"array","items":{"type":"integer","minimum":0},"description":"Positions in statements of the statements that support the interval"}},required=["value","from","to"]),"Derived. Each value with the dates it held, by decision D5: until the next dated statement about the subject, and no longer than the maximum months, unless a later statement confirms it"),
  "conflicts":arr(obj({"statements":{"type":"array","items":{"type":"integer","minimum":0}},"reason":{"type":"string"}},required=["statements","reason"]),"Statements that give different values for the same date")},
  required=["subject","attribute","statements","intervals","conflicts"])

payload = {
 "$schema":"https://json-schema.org/draft/2020-12/schema",
 "$id":"premium_audit.payload.v0.4",
 "title":"Premium audit payload, version 0.4",
 "description":"Input to the premium audit evaluation. One payload per line of business. Every fact is an envelope holding its status, the raw text as seen in the source, the normalized value, a confidence and a source reference. Identifiers that link records are plain strings. Companies carry their full employer identification number. Individuals carry only the last four digits of a Social Security number.",
 "type":"object","additionalProperties":False,
 "required":["header","policy","billing","audit_workflow","records","sources","workers","officers","subcontractors","payees_1099","leased_labor","casual_labor","jobsites","claims"],
 "properties":{
  "header":header,"policy":policy,"billing":billing,"audit_workflow":workflow,"records":records,"sources":sources,
  "workers":arr(worker),"officers":arr(officer),"subcontractors":arr(sub),"payees_1099":arr(payee),"leased_labor":arr(leased),
  "casual_labor":arr(obj({"period":{"$ref":"#/$defs/quarter"},"amount":env(M)},required=["amount"])),
  "gl":gl,
  "jobsites":arr(obj({"jobsite_id":ID,"name":env(S),"address":env(AD),"state":env(ST),"start_date":env(D),"end_date":env(D),"wrap_up":obj({"program":env(S,["ocip","ccip"]),"enrolled_from":env(D),"enrolled_to":env(D),"certificate":EVIDENCE},desc="An owner or contractor controlled wrap-up program the project is enrolled in"),"project_type":env(S,["commercial","one_two_family_residential","public_works"])},required=["jobsite_id","state"]),"Job sites the records name, with addresses and dates."),
  "underwriting":obj({"operations_description":env(S)}),
  "operations":obj({"mercantile_receipts":arr(obj({"merchandise_type":env(S),"wholesale":env(B),"amount":env(M)},required=["amount"]),"Receipts by type of merchandise, for the mercantile classification"),
                    "farm_acreage":arr(obj({"operation":env(S),"acres":env(N)},required=["operation","acres"]),"Acres by farm operation"),
                    "class_candidates":arr(obj({"class_code":env(S),"score":env(N)},required=["class_code","score"]),"Classes offered for a business no class describes, each with how closely its wording describes the business")},desc="Facts about operations that decide a classification"),
  "exposure_units":arr(obj({"state":env(ST),"class_code":env(S),"unit":env(S,["vehicle","passenger_seat","per_capita","volunteer","athlete_week"]),"count":env(N),"evidence":EVIDENCE},required=["unit","count"]),"Exposure in units other than payroll"),
  "contract_vehicles":arr(obj({"vendor":env(S),"state":env(ST),"class_code":env(S),"coverage_shown":env(B,desc="Whether the records show the owner has workers compensation for the drivers"),"contract_price":env(M),"fuel_maintenance":env(M),"coverage_evidence":EVIDENCE},required=["contract_price"]),"Vehicles under contract"),
  "claims":arr(claim),"prior_audit":prior,"timelines":arr(timeline,"Dated statements about facts that change over time, and the intervals and conflicts derived from them")
 },
 "if":{"properties":{"header":{"properties":{"line":{"const":"GL"}}}}},"then":{"required":["gl"]},
 "$defs":defs
}

# ---------- result ----------
FID={"type":"string","pattern":"^F([1-9]|1[0-2])$"}
num={"type":"number"}
cite=obj({"field":{"type":"string","description":"Payload path of the value."},"raw":{"type":["string","null"]},"value":{},"source":ref("source_ref")},required=["field","source"])
rule_ref=obj({"source":{"type":"string","description":"Manual or rule set, for example NCCI Basic Manual."},"rule":{"type":"string"},"state":{"type":"string","pattern":STATES},"edition_effective_date":{"type":"string","format":"date"}},required=["source","rule"])
field_read=obj({"field":{"type":"string"},"status":{"enum":["stated","not_stated","not_extractable","not_returned","derived"]},"decisive":{"type":"boolean"}},required=["field","status"])
rdefs={"source_ref":source_ref,"citation":cite,"rule_ref":rule_ref,"field_read":field_read}
dper = obj({"from":{"type":"string","format":"date"},"to":{"type":"string","format":"date"}},required=["from","to"])
date_check = obj({
  "audit_period":dper,
  "counts":obj({"used":{"type":"integer","minimum":0},"out_of_period":{"type":"integer","minimum":0},"split":{"type":"integer","minimum":0},"unknown_period":{"type":"integer","minimum":0},"conflicts":{"type":"integer","minimum":0}},required=["used","out_of_period","split","unknown_period","conflicts"],desc="Facts by treatment"),
  "out_of_period":arr(obj({"document_id":ID,"record_type":RT,"count":{"type":"integer","minimum":1},"period":dper,"paths":arr({"type":"string"}),"reason":{"type":"string"},"issue_id":{"type":"string","description":"The data quality issue raised for the record"}},required=["document_id","record_type","count","period","reason"]),"Facts valid wholly outside the audit period. Set aside"),
  "split":arr(obj({"document_id":ID,"record_type":RT,"inside":{"type":"integer","minimum":0},"outside":{"type":"integer","minimum":0},"period":dper,"treatment":{"enum":["by_check_date","prorated"]},"issue_id":{"type":"string","description":"The data quality issue the case already records for this record"}},required=["document_id","record_type","inside","outside","period","treatment"]),"Facts of one record, some inside the audit period and some outside. Used for the part inside"),
  "unknown_period":arr(obj({"document_id":ID,"record_type":RT,"count":{"type":"integer","minimum":1},"paths":arr({"type":"string"}),"action":{"enum":["records_request","auditor_decision"]},"issue_id":{"type":"string","description":"The data quality issue for the record"}},required=["document_id","record_type","count","action"]),"Facts with no known period. Not used to set premium"),
  "conflicts":arr(obj({"subject":{"type":"string"},"attribute":{"type":"string"},"statements":arr(obj({"value":{},"as_of":{"type":"string","format":"date"},"document_id":{"type":"string"}},required=["value","as_of"])),"interval_used":{"type":"string"},"held_findings":arr({"type":"string"},"Finding instances that rest on the fact and are held for an auditor")},required=["subject","attribute","statements","interval_used"]),"Statements that disagree about the same date. The earlier timeline interval holds")
},required=["audit_period","counts","out_of_period","split","unknown_period","conflicts"],
  desc="The check made before any rule runs: which facts fall inside the audit period, which are set aside and which have no known period")

trace_entry = obj({"rule_id":{"type":"string","pattern":"^[A-Z0-9-]+$"},"version":{"type":"string"},
  "inputs":arr(obj({"path":{"type":"string"},"values":{"type":"integer","minimum":0,"description":"How many stated values the payload holds at the path"},"from":{"type":"string","format":"date"},"to":{"type":"string","format":"date"},"documents":arr({"type":"string"},"The records the values come from")},required=["path"]),"Each input path, with how many values it holds, the dates they cover and the records they come from. Filled from the payload by the engine"),
  "parameters":arr(obj({"table":{"type":"string"},"key":{"type":"object","additionalProperties":{"type":"string"}}},required=["table","key"]),"Each reference row the rule read"),
  "selected_by":obj({"date":{"type":"string","format":"date"},"basis":{"type":"string"}},required=["date","basis"],desc="The date used to select the version, and what it is"),
  "output":{"type":"object","description":"What the rule wrote: counts of what it added to the result, and the figures it reports"},
  "explanation":{"type":"string","description":"The rule's explanation template filled from the output"},"held":{"type":"boolean","description":"True when the rule did not run because a required input was missing"}},
  required=["rule_id","version","inputs","parameters","selected_by","output","explanation"],desc="One run of one rule, written by the engine from what it saw the rule read and write")
override = obj({"rule_id":{"type":"string"},"item_id":{"type":"string","description":"The review item the decision answers"},"original_output":{},"new_output":{},"auditor":{"type":"string"},"decided_on":{"type":"string","format":"date"},"reason":{"type":"string"}},
  required=["rule_id","original_output","new_output","auditor","reason"],desc="An auditor's override of one rule's output for this audit. It never changes a record or a parameter table")

result = {
 "$schema":"https://json-schema.org/draft/2020-12/schema",
 "$id":"premium_audit.result.v0.3",
 "title":"Premium audit result, version 0.3",
 "description":"Output of the premium audit evaluation, with the provenance and trust indicators needed to trace every figure.",
 "type":"object","additionalProperties":False,
 "required":["header","outcome","flags","checks","findings","exposure_by_state_class","premium","derived","data_quality","records_requests","what_would_change","ledger","model_contributions","review"],
 "properties":{
  "header":obj({"audit_id":ID,"engagement_id":{"type":"string"},"policy_number":ID,"line":{"enum":["WC","GL"]},"format_version":{"enum":["0.2","0.3"]},
    "run":obj({"run_id":ID,"completed_at":{"type":"string","format":"date-time"},"payload_fingerprint":{"type":"string"},"ruleset_fingerprint":{"type":"string"},
      "engine_version":{"type":"string"},"extractor_version":{"type":"string"},"classifier_version":{"type":"string"},
      "model_calls":{"type":"integer","minimum":0,"description":"Number of model calls in this run. Zero means fully deterministic."}},
      required=["run_id","completed_at","payload_fingerprint","ruleset_fingerprint","engine_version","model_calls"])},
    required=["audit_id","policy_number","line","format_version","run"]),
  "outcome":obj({"code":{"enum":["complete_no_material_change","complete_additional_premium","complete_return_premium","complete_auditor_review","incomplete_records_requested","non_compliant","complete_zero_exposure"]},
    "reason_code":{"type":"string"},
    "review_items":arr(obj({"item_id":ID,"text":{"type":"string"},"field":{"type":"string"},"finding_instance":{"type":"string"},"who_confirms":{"enum":["auditor","insured","agent","underwriting","special_investigations"]}},required=["item_id","text","who_confirms"]))},
    required=["code","review_items"]),
  "flags":arr(obj({"flag":{"enum":["refer_underwriting","coverage_gap","refer_fraud"]},"reason":{"type":"string"},"finding_instances":arr({"type":"string"})},required=["flag","reason"])),
  "checks":arr(obj({"check_id":{"enum":["setup","scope","completeness","reconciliation","workers","exposure_measures","location","classification","premium","outcome"]},
    "order":{"type":"integer","minimum":1,"maximum":10},"result":{"enum":["passed","raised_findings","indeterminate","stopped","not_applicable"]},
    "fields_read":arr(ref("field_read")),"basis":ref("rule_ref"),"note":{"type":"string"}},required=["check_id","order","result","fields_read"])),
  "findings":arr(obj({"instance_id":ID,"finding_id":FID,"status":{"enum":["confirmed","indeterminate","excluded"]},"direction":{"enum":["up","down","none"]},
    "state":{"type":"string","pattern":STATES},"class_code":{"type":"string"},"exposure_change":num,"premium_change":num,
    "rule":ref("rule_ref"),"cited_facts":arr(ref("citation")),
    "checks_before_raising":arr(obj({"check":{"type":"string"},"result":{"enum":["passed","failed","indeterminate"]},"note":{"type":"string"}},required=["check","result"])),
    "missing_signals":arr(obj({"field":{"type":"string"},"who_supplies":{"enum":["insured","agent","carrier","auditor"]}},required=["field"]))},
    required=["instance_id","finding_id","status","direction","rule","cited_facts","checks_before_raising","missing_signals"])),
  "exposure_by_state_class":arr(obj({"state":{"type":"string","pattern":STATES},"class_code":{"type":"string"},"basis":{"type":"string"},"estimated":num,"audited":num,"difference":num,
    "computed_from":arr({"type":"string"},"Payload paths of the rows summed."),"citations":arr(ref("citation"))},required=["state","class_code","basis","audited","computed_from"])),
  "premium":obj({"currency":{"const":"USD"},
    "steps":arr(obj({"order":{"type":"integer","minimum":1},"step":{"enum":["manual_premium","flat_charges","employers_liability","experience_mod","schedule_rating","standard_premium","premium_discount","expense_constant","terrorism","catastrophe","fixed_charges","minimum_premium","assessment","stop_gap","gl_class_premium","gl_factors","ny_payroll_limitation","territory_differential","construction_wage_credit","premium_credit","increased_limits","waiver_of_subrogation","ny_security_fund"]},
      "class_code":{"type":"string","description":"Class the step prices, where the step is by class"},"state":{"type":"string"},"unit":{"type":"integer","minimum":1,"description":"The 12 month unit of a long policy the step belongs to"},"input":num,"factor":num,"output":num,"rule":ref("rule_ref")},required=["order","step","output"])),
    "standard_premium":num,"final_premium":num,"deposit":num,"interim_billed":num,"adjustment":num,
    "reconciliation":obj({"estimated_premium":num,
      "steps":arr(obj({"order":{"type":"integer","minimum":1},"kind":{"enum":["finding","rating","charge","rounding","other"]},
        "ref":{"type":"string","description":"The finding instance, premium step or charge the movement comes from"},"description":{"type":"string"},
        "amount":num,"running_total":num},required=["order","kind","amount","running_total"])),
      "final_premium":num,"residual":num},
      required=["estimated_premium","steps","final_premium","residual"],
      desc="From the premium at estimated exposure to the final premium: each finding's premium change taken in sequence, then rating effects and charges. The residual is zero when the movements explain the whole difference")},
    required=["currency","steps","final_premium","deposit","interim_billed","adjustment","reconciliation"]),
  "derived":obj({
    "rule_editions":arr(obj({"state":{"type":"string","pattern":STATES},"bureau":{"type":"string"},"edition_effective_date":{"type":"string","format":"date"}},required=["state","bureau","edition_effective_date"])),
    "period_coverage":arr(obj({"record_type":RT,"quarter":{"$ref":"#/$defs/quarter"},"covered":{"type":"boolean"}},required=["record_type","quarter","covered"])),
    "reconciliation":arr(obj({"source_a":{"type":"string"},"source_b":{"type":"string"},"entity_id":{"type":"string"},"period":{"type":"string"},"amount_a":num,"amount_b":num,"difference":num,"explained":{"type":"boolean"},"explanation":{"type":"string"}},required=["source_a","source_b","period","amount_a","amount_b","difference","explained"])),
    "payroll_by_state":arr(obj({"state":{"type":"string","pattern":STATES},"amount":num,"computed_from":arr({"type":"string"})},required=["state","amount","computed_from"])),
    "governing_class":arr(obj({"state":{"type":"string","pattern":STATES},"class_code":{"type":"string"}},required=["state","class_code"])),
    "claims_match":arr(obj({"claim_id":{"type":"string"},"matched_worker_id":{"type":["string","null"]},"matched":{"type":"boolean"}},required=["claim_id","matched"]))
  },required=["rule_editions","period_coverage","reconciliation"]),
  "data_quality":arr(obj({"issue_id":ID,"rule":{"type":"integer","minimum":1,"maximum":18,"description":"Data quality rule number in Section 11 of the premium audit primer"},
    "kind":{"enum":["missing","conflicting","duplicated","quality","corrected"]},"documents":arr({"type":"string"}),"fields":arr({"type":"string"}),"description":{"type":"string"},
    "resolution":{"enum":["requested_record","used_independent_source","counted_once","used_correction","corrected_value","sent_for_review","no_effect"]},
    "resolved_value":{},"affects_premium":{"type":"boolean"}},required=["issue_id","rule","kind","documents","description","resolution","affects_premium"]),"Data quality issues found in the records, and how each was resolved"),
 "records_requests":arr(obj({"record_type":RT,"period_start":{"type":"string","format":"date"},"period_end":{"type":"string","format":"date"},"reason":{"type":"string"},"settles":arr({"type":"string"})},required=["record_type","reason"])),
  "what_would_change":arr(obj({"target":{"type":"string","description":"A finding instance id, or outcome."},"field":{"type":"string"},"current_status":{"type":"string"},"change":{"type":"string"},"effect":{"type":"string"}},required=["target","field","change","effect"])),
  "ledger":obj({"by_check":arr(obj({"check_id":{"type":"string"},"fields":arr(ref("field_read"))},required=["check_id","fields"])),
    "by_finding":arr(obj({"instance_id":{"type":"string"},"fields":arr(ref("field_read"))},required=["instance_id","fields"]))},required=["by_check","by_finding"]),
  "model_contributions":arr(obj({"contribution_id":ID,"kind":{"enum":["class_proposal","passage_flag","document_type","summary","materiality_proposal"]},"target":{"type":"string"},"proposal":{"type":"string"},
    "model_id":{"type":"string"},"accepted":{"type":["boolean","null"]},"decided_by":{"type":["string","null"]},"decided_at":{"type":["string","null"],"format":"date-time"}},required=["contribution_id","kind","target","proposal","model_id","accepted"])),
  "review":obj({"required":{"type":"boolean"},"reviewer":{"type":["string","null"]},"decision":{"enum":["pending","accepted","amended","rejected","not_required"]},"decided_at":{"type":["string","null"],"format":"date-time"},"reason":{"type":["string","null"]}},required=["required","decision"]),
  "next_term_estimate":arr(obj({"state":{"type":"string","pattern":STATES},"class_code":{"type":"string"},"basis":{"type":"string"},"amount":num},required=["state","class_code","basis","amount"])),
  "date_check":date_check,
  "collectability":obj({"state":{"type":"string","pattern":STATES},"audit_deadline":{"type":["string","null"],"format":"date"},"completed_on_time":{"type":["boolean","null"]},"notice_deadline":{"type":["string","null"],"format":"date"},"notice_given":{"type":["boolean","null"]},"lookback_limit":{"type":["string","null"],"format":"date"},
     "collectable":{"enum":["yes","refund_only","no"]},"reason":{"type":"string"}},required=["state","collectable","reason"],desc="Whether the state's audit clock lets the additional premium be collected"),
  "policy_units":arr(obj({"from":{"type":"string","format":"date"},"to":{"type":"string","format":"date"},"rates_as_of":{"type":"string","format":"date"}},required=["from","to","rates_as_of"]),"The 12 month units a policy longer than one year is rated in, each priced as its own policy"),
  "cancellation":obj({"state":{"type":"string","pattern":STATES},"reason":{"type":"string"},"method":{"enum":["pro_rata","short_rate"]},"short_rate_table":{"type":["string","null"]},"expense_constant_minimum":{"type":["number","null"]},"fee_percent_maximum":{"type":["number","null"]}},required=["state","reason","method"],desc="How the return premium of a cancellation is figured, by who cancelled and the policy endorsements"),
  "noncompliance":obj({"state":{"type":"string","pattern":STATES},"method":{"enum":["multiple_of_premium","multiple_of_payroll","audit_cost"]},"factor":num,"amount":num,"conditions_met":{"type":"boolean"},"applied":{"type":"boolean"},"reason":{"type":"string"}},required=["state","method","conditions_met"],desc="The state's audit noncompliance charge"),
  "audit_type_check":obj({"required":{"enum":["physical","mail_or_physical","waivable"]},"performed":{"enum":["field","telephone","mail"]},"compliant":{"type":"boolean"},"reason":{"type":"string"}},required=["required","performed","compliant"],desc="The audit type performed against the type the state requires"),
  "statistical_report":obj({"report_level":{"type":"string"},"valuation_date":{"type":"string","format":"date"},"due_date":{"type":"string","format":"date"},
     "exposure_records":arr(obj({"state":{"type":"string","pattern":STATES},"class_code":{"type":"string"},"exposure":num,"rate":num,"premium":num,"statistical_code":{"type":"string"}},required=["state","class_code","exposure"])),"no_exposure":{"type":"boolean"},"correction_type":{"type":"string"}},desc="The first unit statistical report the audit produces"),
  "classification_corrections":arr(obj({"finding_id":FID,"instance_id":{"type":"string"},"direction":{"enum":["up","down"]},"discovered_on":{"type":"string","format":"date"},"applies_from":{"type":"string","format":"date"},"window":{"type":"string"},"reason":{"type":"string"}},required=["finding_id","direction","discovered_on","applies_from"]),"When each reclassification takes effect"),
  "trace":arr(trace_entry,"Every rule run, in the order it ran"),
  "ruleset":obj({"id":{"type":"string"},"content_hash":{"type":"string"}},required=["id","content_hash"],desc="The rule set that produced the result: its id and the content hash of every record and table"),
  "overrides":arr(override,"Auditor overrides of rule outputs, with the reason for each"),
  "lifecycle":obj({"billed_date":{"type":["string","null"],"format":"date"},"dispute_status":{"enum":["none","open","resolved"]},"revised_from_run_id":{"type":["string","null"]},"close_reason":{"type":["string","null"]}})
 },
 "$defs":{**rdefs,"quarter":defs["quarter"]}
}
SCHEMAS = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'schemas')
json.dump(payload,open(_os.path.join(SCHEMAS, 'premium_audit.payload.v0.4.schema.json'),'w'),indent=2)
json.dump(result,open(_os.path.join(SCHEMAS, 'premium_audit.result.v0.3.schema.json'),'w'),indent=2)
print("ok")
