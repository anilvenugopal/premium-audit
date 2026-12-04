"""Builds the reference pack. Tables, columns, code values and effective date ranges follow the published structure.
Figures are approximations. Items not yet confirmed carry confirm=true and are listed by the coverage report."""
import json, csv, os, sys, shutil, datetime as dt, zlib
H = lambda t: zlib.crc32(t.encode())
from decimal import Decimal as D, ROUND_HALF_UP
P = sys.argv[1]
shutil.rmtree(os.path.join(P, 'metadata'), ignore_errors=True); shutil.rmtree(os.path.join(P, 'data'), ignore_errors=True)
for sub in ('metadata/code_lists', 'data/schemas'): os.makedirs(os.path.join(P, sub), exist_ok=True)
J = lambda p, o: json.dump(o, open(os.path.join(P, p), 'w'), indent=2)
def col(n, t, desc, req=True, cl=None, unit=None):
    if unit == 'fraction': unit = 'percent'
    c = {'name': n, 'type': t, 'required': req, 'description': desc}
    if cl: c['code_list'] = cl
    if unit: c['unit'] = unit
    if unit and unit.startswith('USD'): c['currency'] = 'USD'; c['decimals'] = 2
    return c
EFF = [col('effective_from', 'date', 'First policy effective date the row applies to'), col('effective_to', 'date', 'Last policy effective date the row applies to. Blank means in force', False),
       col('effective_date_basis', 'enum', 'How the effective date was set', cl='effective_date_basis')]
PROV = [col('source', 'string', 'Where the value comes from, or the basis of an approximation'),
        col('verified', 'enum', 'public_fact: a public bureau page, filing or statute states the value. needs_licensed_confirmation: not yet confirmed against a licensed source. design_decision: a value the project sets itself', cl='verified')]
COVERAGE_START = '2024-01-01'
# What a table does not yet hold, so a reader of its companion file knows where it stops
KNOWN_GAPS = {
 'el_increased_limits': 'Loaded: the national Table 1 of NCCI Item B-1425 for three limit combinations in 28 states, from the 2011 filing. Not loaded: other combinations of limits, the 2011 table for the states that keep an exception (Alabama, Florida, Illinois, Nebraska, Oklahoma, Tennessee, West Virginia), and any later revision. Louisiana and Oregon have a state exception that was not found, so their rows are test values (design_decision) that copy the national table. W15 and W21 use them.',
 'waiver_of_subrogation': 'Loaded: the uniform North Carolina charge (Circular C-06-13). The Florida rows for W12 are test values (design_decision) that copy it, because the Florida charge was not found. The circulars of Louisiana, New York and Tennessee were not read.',
 'audit_clock': 'Loaded: New York, New Hampshire, Georgia assigned risk, Louisiana and the California deadline to return premium. The Pennsylvania and North Carolina deadlines to return premium were not found, so those two rows are test values (design_decision) that cases W3 and W16 use. Other states hold no deadline to return premium, so a case in one of them goes to review.',
 'carrier_rating_values': 'Every carrier expense constant is 160 US dollars per policy, a design decision, except California (0). The Oklahoma constant of Prairie Shield is 175, a test value for case W15, so the highest constant across states differs from the primary state. Replace them with the carrier filings.',
 'classification_correction': 'A possible reading of NCCI Basic Manual Rule 1-F, not a confirmed one. It is not confirmed that the rule governs a class error found at a final audit, as opposed to a correction made during the term. Only case W18 applies it. Other cases that raise premium by reclassifying workers at audit are rated from the start of the policy.',
 'gl_class_versions': 'No rows yet. The dates on which each state adopts the ISO classification revision are not stated.',
 'construction_wage_credit': 'Loaded: the Pennsylvania credit bands for policies from 1 October 2026 (PCRB Filing 347, as filed, approval not read) and the qualifying wages of Pennsylvania and New Jersey. The New Jersey 2026 bands (W29) and the New York bands (W27) are test values (design_decision), because the NJCRIB table and the NYCIRB wage and credit table by class code were not found. The Pennsylvania bands for 2025, the Delaware DCCPAP table and the NCCI CCPAP states are not loaded.',
 'expense_allowance': 'Texas, Mississippi, Massachusetts and Michigan are marked open, because the state treatment is not yet confirmed.',
 'state_misc_values': 'The domestic per capita amounts are not loaded, because the specification does not state them.',
 'payroll_rules': 'The state exceptions of research item A10 are loaded from the report of 29 November 2026, which rests on a secondary source. A value of conditional means the state treats the pay by a condition the rule cannot test alone, and it goes to an auditor. The minimum values of meals and lodging in Montana, Nevada, New Jersey and Wisconsin, and the holiday and vacation exceptions of Kansas and South Dakota, are not stated in the report.',
 'gl_sales_items': 'Loaded from research item D1 of the report of 29 November 2026, which rests on secondary sources (Cal Audits and Patriot guides). The ISO manual itself is not read. An item the table does not list goes to an auditor.',
 'gl_coverage_charges': 'Test values only (design_decision). The charges for owners and contractors protective, liquor liability, additional insured and per project aggregate were not found in a source. Replace them with the carrier filings.',
 'classification_rules': 'The states where interchange of labor applies to all business are not loaded, so every state carries the test value construction_erection_stevedoring. The conditions of Rule 1-D-3 are held as a count of three, and the exceptions to the three-year re-audit limit are not loaded.',
 'disease_loadings': 'Two test rows only, so the rule can be tested. The bureau disease loadings by state and class were not found.',
 'cancellation_rules': 'The short-rate tables themselves are not loaded. The rows only name them.',
 'telecommuter_rules': 'None known. The all-states row says more than half of the time, and the Texas order says at least 50 percent of the time. The Texas rows follow the order.',
 'noncompliance': 'South Carolina is loaded as a multiple of payroll, from the release 2 specification. It was not confirmed in a source and the answer key cannot price it. North Carolina is confirmed as a multiple of premium (Circular C-16-29).',
}
CL_DOC = {
 'state': 'Two-letter codes of the 50 states and the District of Columbia.', 'state_or_all': 'A state code, or ALL for a row that applies in every state.', 'state_or_ncci': 'A state code, or NCCI for the national code.',
 'bureau': 'The rating organization whose manual applies: NCCI, a state fund, or an independent bureau.', 'market': 'How workers compensation is sold in a state: through NCCI, through an independent bureau, or only by a state fund.',
 'pricing_type': 'What the bureau publishes for a class: a loss cost, a pure premium or a rate.', 'industry_group': 'The industry group of a workers compensation class.', 'hazard_group': 'The hazard group, A to G, of a class.',
 'premium_basis': 'What the premium of a workers compensation class is measured on.', 'federal_flag': 'F for a class that includes federal exposure, M for admiralty or railroad exposure.', 'dual_wage_side': 'For a class that exists in a high wage and a low wage form, which side a row is.',
 'footnote_flag_set': 'The flags printed after a class code on a loss cost page.', 'state_misc_item': 'The kinds of state value held in state_misc_values.', 'expense_method': 'How a per diem is treated: a daily cap, substantiated expense only, a reasonableness review, or open.',
 'owner_type': 'The kind of owner whose payroll an officer limit applies to.', 'payroll_rule': 'The payroll rules held in payroll_rules: overtime, tips, service charges, deferrals, and whether each pay component counts.',
 'subcontract_type': 'The kind of subcontract, which sets the Rule 2-H minimum share.', 'carrier': 'The carriers that write the case suite.', 'carrier_item': 'The values a carrier files for a state.',
 'discount_table': 'The premium discount table: type_a for stock carriers, type_b for non-stock.', 'algorithm_step': 'The steps of the rating algorithm, in the names the result uses.', 'audit_requirement': 'The audit requirements held in audit_requirements.',
 'noncompliance_method': 'How the audit noncompliance charge is set: a multiple of premium, a multiple of payroll, or the cost of the audit.', 'match_type': 'Whether two class codes correspond exactly or only in part.',
 'gl_basis': 'The premium bases of general liability classes.', 'products_rating': 'Whether products and completed operations are rated within the class or separately.', 'treatment': 'Whether an item is included in or excluded from a premium basis.',
 'gl_rule': 'The carrier rules for general liability audits.', 'verified': 'How far a row has been confirmed: public_fact, needs_licensed_confirmation or design_decision.', 'effective_date_basis': 'How the effective date of a row was set.',
}
# Columns that hold a percentage are stored as percentages, never as fractions.
PERCENT = {('premium_discount', 'discount'), ('subcontractor_minimums', 'minimum_share'), ('deductible_ler', 'loss_elimination_ratio')}
PERCENT_ITEMS = {('carrier_rating_values', 'rate_deviation'), ('state_misc_values', 'uslh_coverage_percentage')}
# How a table is searched: by exact key, or by band
LOOKUP = {'premium_discount': {'kind': 'band', 'bounds': 'The band starts after band_from and ends at band_to, inclusive'}}
SA = col('state', 'string', 'State, or ALL where the row applies everywhere', cl='state_or_all')
PAY_TREATMENT = [  # component, included, rule reference, condition
 ('equity_vesting', 'true', 'NCCI Item B-1448', 'Equity compensation at vesting, for policies effective from 1 January 2024'), ('commission', 'true', 'Basic Manual Rule 2-B-1-b', None), ('holiday_vacation_sick', 'true', 'Basic Manual Rule 2-B-1-e', None),
 ('piecework', 'true', 'Basic Manual Rule 2-B-1-g', 'Piecework, profit sharing and incentives'), ('tool_allowance', 'true', 'Basic Manual Rule 2-B-1-h', 'Hand tool allowances'), ('store_certificate', 'true', 'Basic Manual Rule 2-B-1-i to l', 'Housing, lodging, meals and store certificates, at value'),
 ('annuity', 'true', 'Basic Manual Rule 2-B-1-o', None), ('idle_time', 'true', 'Basic Manual Rule 2-F-1', 'Included in the normal class'), ('retroactive_wage', 'true', 'Basic Manual Rule 2-B-1-a', None), ('deferred_compensation', 'true', 'Basic Manual Rule 2-B-1-m', 'Salary reductions to retirement or cafeteria plans'),
 ('guaranteed_wage', 'true', 'Basic Manual Rule 2-C-1', 'A guaranteed wage is not overtime'), ('shift_differential', 'true', 'Basic Manual Rule 2-C-1', 'A shift differential is not overtime'),
 ('prevailing_wage_trust', 'false', 'Basic Manual Rule 2-B-2-c', 'Prevailing wage trust payments'), ('military_pay', 'false', 'Basic Manual Rule 2-B-2-f', 'Active military duty pay'), ('third_party_sick_pay', 'false', 'Basic Manual Rule 2-B-2-k', 'Third-party disability benefits'),
 ('perquisite', 'false', 'Basic Manual Rule 2-B-2-l', 'Company car, flights, incentive vacations, education and relocation. The detail decides'), ('group_insurance', 'false', 'Basic Manual Rule 2-B-2-b', 'Group insurance and pension payments'),
 ('employee_discount', 'false', 'Basic Manual Rule 2-B-2-g', None), ('supper_money', 'false', 'Basic Manual Rule 2-B-2-i', None), ('uniform_allowance', 'false', 'Basic Manual Rule 2-B-2-j', None), ('employer_plan_contribution', 'false', 'Basic Manual Rule 2-B-2-m', 'Employer contributions to benefit plans'),
 ('automatic_gratuities', 'true', 'NCCI Item B-1449', 'Automatic gratuities, for policies effective from 1 January 2024'),
 ('severance', 'false', 'Basic Manual Rule 2-B-2, as described in the release 2 specification', 'Severance pay. Pay for time worked and accrued vacation is payroll'),
 ('bonus', 'true', 'Basic Manual Rule 2-B-1', 'Bonuses'), ('profit_sharing', 'true', 'Basic Manual Rule 2-B-1-g', 'Profit sharing')]
PAY_RULES = [f'{c}_included' for c, *_ in PAY_TREATMENT]
S = col('state', 'string', 'Two-letter state code', cl='state')
CARRIER = col('carrier', 'string', 'Carrier name', cl='carrier')
T = {
 'jurisdictions': ('Every state and DC: rating organization, market type, pricing type, cycle date', 'one row per state', ['state'], False,
   [S, col('name', 'string', 'State name'), col('bureau', 'enum', 'Rating organization', cl='bureau'), col('market', 'enum', 'Market type', cl='market'),
    col('pricing_type', 'enum', 'What the bureau publishes', cl='pricing_type'), col('loss_cost_cycle', 'string', 'Usual effective date of the annual filing, MM-DD', False), col('build_phase', 'string', 'Build phase', False)], 'None'),
 'class_codes': ('Workers compensation classifications in use in a state', 'one row per state, class code and effective period', ['state', 'class_code', 'effective_date'], True,
   [S, col('class_code', 'string', 'Four-character class code as displayed, leading zeros kept'), col('phraseology', 'string', 'Classification phraseology'), col('premium_basis', 'enum', 'Premium basis', cl='premium_basis'),
    col('industry_group', 'enum', 'Industry group', cl='industry_group'), col('hazard_group', 'enum', 'Hazard group', False, cl='hazard_group'), col('standard_exception', 'boolean', 'Standard exception classification'),
    col('federal_flag', 'string', 'F or M where the class carries that designation', False, cl='federal_flag'),
    col('dual_wage_side', 'enum', 'For a dual wage class: high or low', False, cl='dual_wage_side'), col('dual_wage_companion', 'string', 'The other class of the dual wage pair', False),
    col('dual_wage_threshold', 'decimal', 'Regular hourly wage that divides the pair. High side: equals or exceeds it', False, unit='USD per hour')], 'Bureau classification manuals; NCCI Basic Manual Appendix E'),
 'loss_costs': ('Bureau loss costs, pure premiums or rates per 100 of payroll, or per capita where flagged P', 'one row per state, class code and effective period', ['state', 'class_code', 'effective_date'], True,
   [S, col('class_code', 'string', 'Class code'), col('value_type', 'enum', 'loss_cost, pure_premium or rate', cl='pricing_type'), col('published', 'boolean', 'False where the page shows a dash'),
    col('value', 'decimal', 'Published value at the precision the bureau files', False, unit='per 100 of payroll, or per capita'), col('decimal_places', 'integer', 'Precision of the published value'),
    col('footnote_flags', 'string', 'Flags printed after the code', False, cl='footnote_flag_set'), col('expected_loss_rate', 'decimal', 'Expected loss rate (NCCI states)', False), col('d_ratio', 'decimal', 'Discount ratio (NCCI states)', False),
    col('elf_a1', 'decimal', 'Expected loss factor A-1 (Pennsylvania and Delaware)', False), col('elf_a2', 'decimal', 'Expected loss factor A-2', False), col('elf_a3', 'decimal', 'Expected loss factor A-3', False)], 'Bureau loss cost, pure premium or rate pages'),
 'state_misc_values': ('State advisory miscellaneous values', 'one row per state, item and effective period', ['state', 'item', 'effective_date'], True,
   [SA, col('item', 'enum', 'Value', cl='state_misc_item'), col('value', 'decimal', 'Value'), col('unit', 'string', 'Unit')], 'Bureau miscellaneous values pages; state notices'),
 'deductible_ler': ('Advisory loss elimination ratios for per-claim deductibles', 'one row per state, deductible, hazard group and effective period', ['state', 'deductible_amount', 'hazard_group', 'effective_date'], True,
   [S, col('deductible_amount', 'decimal', 'Per-claim deductible', unit='USD'), col('hazard_group', 'enum', 'Hazard group', cl='hazard_group'), col('loss_elimination_ratio', 'decimal', 'Share of losses eliminated', unit='fraction')], 'Bureau miscellaneous values pages'),
 'officer_limits': ('Payroll limits for officers, partners and sole proprietors, in the unit the state publishes', 'one row per state, owner type and effective period', ['state', 'owner_type', 'effective_date'], True,
   [S, col('owner_type', 'enum', 'Owner type', cl='owner_type'), col('weekly_minimum', 'decimal', 'Weekly minimum', False, unit='USD'), col('weekly_maximum', 'decimal', 'Weekly maximum', False, unit='USD'),
    col('annual_minimum', 'decimal', 'Annual minimum where the state publishes annual limits', False, unit='USD'), col('annual_maximum', 'decimal', 'Annual maximum', False, unit='USD'), col('annual_payroll', 'decimal', 'Fixed annual payroll assigned', False, unit='USD')], 'Bureau miscellaneous values pages'),
 'payroll_rules': ('State rules on what counts as payroll', 'one row per state, rule and effective period', ['state', 'rule_id', 'effective_date'], True,
   [SA, col('rule_id', 'enum', 'Rule', cl='payroll_rule'), col('value', 'string', 'Rule value'), col('condition', 'string', 'Condition', False), col('rule_ref', 'string', 'Manual rule or filing item', False)], 'Bureau manual payroll rules'),
 'subcontractor_minimums': ('Minimum share of a subcontract price charged when uninsured subcontractor payroll is not available', 'one row per state, type and effective period', ['state', 'subcontract_type', 'effective_date'], True,
   [col('state', 'string', 'State, or ALL', cl='state_or_all'), col('subcontract_type', 'enum', 'Type of work', cl='subcontract_type'), col('minimum_share', 'decimal', 'Minimum share', unit='fraction'), col('rule_ref', 'string', 'Manual rule', False)], 'NCCI Basic Manual Rule 2-H'),
 'carrier_rating_values': ('Values a carrier files for a state', 'one row per carrier, state, item and effective period', ['carrier', 'state', 'item', 'effective_date'], True,
   [CARRIER, S, col('item', 'enum', 'Value', cl='carrier_item'), col('value', 'decimal', 'Value'), col('unit', 'string', 'Unit')], 'Carrier rate filings'),
 'premium_discount': ('Premium discount by band of standard premium', 'one row per carrier, state, table type, band and effective period', ['carrier', 'state', 'table_type', 'band_from', 'effective_date'], True,
   [CARRIER, S, col('table_type', 'enum', 'type_a (stock, code 0063) or type_b (non-stock, code 0064)', cl='discount_table'), col('band_from', 'decimal', 'Start of the band of standard premium. The band begins just after this amount', unit='USD'), col('band_to', 'decimal', 'End of the band of standard premium, inclusive. Blank for the top band', False, unit='USD'), col('discount', 'decimal', 'The share of the standard premium inside this band that is discounted', unit='fraction')], 'Carrier rate filings'),
 'premium_algorithm': ('Rating steps in order with their statistical codes', 'one row per state, step and effective period', ['state', 'step_order', 'effective_date'], True,
   [S, col('step_order', 'integer', 'Order'), col('step_id', 'enum', 'Step', cl='algorithm_step'), col('statistical_code', 'string', 'Statistical code', False), col('basis', 'string', 'What the step applies to')], 'Bureau premium algorithms; statistical plans'),
 'statistical_codes': ('Statistical codes for premium items', 'one row per code and scope', ['code', 'scope'], False,
   [col('code', 'string', 'Four-digit code'), col('description', 'string', 'What the code reports'), col('scope', 'string', 'ALL, or the state or bureau')], 'NCCI and bureau statistical plans'),
 'noncompliance': ('Audit noncompliance charge by state', 'one row per state and effective period', ['state', 'effective_date'], True,
   [SA, col('method', 'enum', 'How the charge is set: a multiple of estimated premium, a multiple of estimated payroll, or the cost of the audit', cl='noncompliance_method'), col('factor', 'decimal', 'The multiple. Blank where the charge is the cost of the audit', False, unit='times'),
    col('conditions', 'string', 'What must hold before the charge applies', False), col('attempts_required', 'integer', 'Attempts to obtain records before the charge', False), col('statistical_code', 'string', 'Statistical code of the charge', False)], 'NCCI Item B-1429 and state adoptions'),
 'audit_requirements': ('State requirements on audit timing and method', 'one row per state, requirement and effective period', ['state', 'requirement', 'effective_date'], True,
   [S, col('requirement', 'enum', 'Requirement', cl='audit_requirement'), col('value', 'decimal', 'Value'), col('unit', 'string', 'Unit')], 'State statutes, regulations and bureau rules'),
 'retro_tax_multipliers': ('Tax multipliers for retrospective rating', 'one row per state and effective period', ['state', 'effective_date'], True,
   [S, col('tax_multiplier', 'decimal', 'Tax multiplier', unit='factor')], 'Retrospective rating plan manual state pages'),
 'code_crosswalk': ('Class code correspondence between bureaus', 'one row per pair', ['from_state', 'from_code', 'to_state', 'to_code'], False,
   [col('from_state', 'string', 'From state, or NCCI for the national code', cl='state_or_ncci'), col('from_code', 'string', 'From code'), col('to_state', 'string', 'To state', cl='state_or_ncci'), col('to_code', 'string', 'To code'),
    col('match_type', 'enum', 'exact or partial', cl='match_type')], 'Bureau cross-reference tables'),
 'gl_classes': ('General liability classifications', 'one row per class code', ['class_code'], False,
   [col('class_code', 'string', 'Five-digit class code'), col('description', 'string', 'Classification description'), col('premium_basis', 'enum', 'Premium basis', cl='gl_basis'),
    col('basis_unit', 'string', 'Unit the rate applies to'), col('products_rating', 'enum', 'How products and completed operations are rated', cl='products_rating')], 'ISO Commercial Lines Manual classification table'),
 'gl_basis_definitions': ('What each general liability premium basis includes and excludes', 'one row per basis and item', ['premium_basis', 'item'], False,
   [col('premium_basis', 'enum', 'Premium basis', cl='gl_basis'), col('item', 'string', 'Item'), col('treatment', 'enum', 'include or exclude', cl='treatment')], 'ISO Commercial Lines Manual premium base definitions'),
 'gl_loss_costs': ('General liability loss costs per unit of exposure', 'one row per state, class and effective period', ['state', 'class_code', 'effective_date'], True,
   [S, col('class_code', 'string', 'Class code'), col('premises_operations', 'decimal', 'Premises and operations loss cost', False), col('products_completed_operations', 'decimal', 'Products and completed operations loss cost', False)], 'ISO loss costs'),
 'overtime_rules': ('Overtime exclusion rules: how much of overtime pay is excluded, and where it is not', 'one row per state, rule and effective period', ['state', 'rule_id', 'effective_date'], True,
   [SA, col('rule_id', 'string', 'The rule'), col('value', 'string', 'The value'), col('condition', 'string', 'Condition', False)], 'NCCI Basic Manual Rule 2-C'),
 'expense_allowance': ('Treatment of a per diem paid in addition to wages for documented overnight travel without receipts', 'one row per state and effective period', ['state', 'effective_date'], True,
   [SA, col('method', 'enum', 'daily_cap, substantiated_only, reasonable, or open where the state treatment is not yet confirmed', cl='expense_method'), col('per_day_undocumented', 'decimal', 'The most that may be excluded for a day without receipts', False, unit='USD per day'), col('note', 'string', 'Note', False)], 'NCCI Item B-1433 and B-1448, and bureau manuals'),
 'el_increased_limits': ('Additional premium for employers liability limits above the standard of 100,000, 500,000 and 100,000', 'one row per state, limits and effective period', ['state', 'limits', 'effective_date'], True,
   [SA, col('limits', 'string', 'Each accident, policy limit and each employee, for example 500000/500000/500000'),
    col('factor', 'decimal', 'The additional premium as a share of the total manual premium. NCCI prints it as a percentage, so 0.8 percent is stored as 0.008', unit='factor'),
    col('minimum_premium', 'decimal', 'The least additional premium where the manual sets one, in USD. Blank where the carrier files it or the manual sets none', False, unit='USD')], 'NCCI Basic Manual Appendix C, Table 1, and state exceptions'),
 'waiver_of_subrogation': ('Charge for a waiver of subrogation, as the carrier files it', 'one row per carrier, state, type and effective period', ['carrier', 'state', 'type', 'effective_date'], True,
   [CARRIER, SA, col('type', 'string', 'blanket or specific'), col('percent', 'decimal', 'Charge as a percent of premium. The rule names which premium, for example total manual premium', unit='percent'), col('minimum', 'decimal', 'Minimum charge. For a blanket waiver it is per policy and for a specific waiver it is per waiver', False, unit='USD')], 'Carrier rate filings, and uniform bureau filings such as North Carolina Circular C-06-13'),
 'ny_payroll_limitation': ('New York weekly limit on payroll per employee in eligible construction classes', 'one row per state and effective period', ['state', 'effective_date'], True,
   [SA, col('weekly_cap', 'decimal', 'The most weekly pay counted for one employee', unit='USD per week'), col('territory_differential', 'decimal', 'Territory differential', unit='percent')], 'NYCIRB rate circulars and Manual Rule V'),
 'construction_wage_credit': ('Construction classification premium adjustment programs: the qualifying wage and the credit by wage band', 'one row per state, program, class, band and effective period', ['state', 'program', 'class_code', 'wage_band_from', 'effective_date'], True,
   [SA, col('program', 'string', 'The program, for example CPAP, CCPAP or PCCPAP'), col('class_code', 'string', 'Class code, or ALL for every eligible class'), col('min_hourly_wage', 'decimal', 'The qualifying average hourly wage', False, unit='USD per hour'),
    col('wage_band_from', 'decimal', 'Start of a wage band', False, unit='USD per hour'), col('wage_band_to', 'decimal', 'End of a wage band', False, unit='USD per hour'), col('credit_percent', 'decimal', 'Credit for the band', False, unit='percent'),
    col('overtime_in_wage', 'boolean', 'Whether overtime premium pay counts in the average hourly wage')], 'Bureau program rules'),
 'premium_credits': ('Credits that need proof at audit', 'one row per state, credit type and effective period', ['state', 'type', 'effective_date'], True,
   [SA, col('type', 'string', 'The credit'), col('percent', 'decimal', 'The credit', unit='percent'), col('qualifier', 'string', 'fixed, or up_to where the credit is a maximum')], 'State programs'),
 'audit_clock': ('State audit timing, notice and look-back limits', 'one row per state, condition and effective period', ['state', 'condition', 'effective_date'], True,
   [SA, col('condition', 'string', 'When the row applies, such as assigned_risk. Blank for every policy', False), col('audit_deadline_days', 'integer', 'Days after expiration or cancellation to complete the audit', False), col('notice_deadline_days', 'integer', 'Days after expiration or cancellation to give notice of additional premium', False),
    col('notice_methods', 'string', 'Accepted methods of notice', False), col('lookback_years', 'integer', 'Years after the policy ends within which an audit or re-audit may be made', False), col('refund_deadline_business_days', 'integer', 'Business days to return unearned premium', False), col('note', 'string', 'Note', False)], 'State statutes and regulations'),
 'audit_type_rules': ('State thresholds for the type of audit', 'one row per state and effective period', ['state', 'effective_date'], True,
   [SA, col('physical_threshold', 'decimal', 'Final premium from which a physical audit is required', False, unit='USD'), col('class_rule', 'string', 'Classes or businesses that need a physical audit whatever the premium', False), col('waiver_threshold', 'decimal', 'Premium below which the audit may be waived', False, unit='USD')], 'State regulations and bureau rules'),
 'telecommuter_rules': ('Class code 8871 for clerical telecommuters', 'one row per state, rule and effective period', ['state', 'rule_id', 'effective_date'], True,
   [SA, col('rule_id', 'string', 'The rule'), col('value', 'string', 'The value')], 'NCCI Item B-1451 and bureau circulars'),
 'gl_sales_items': ('Items of general liability gross sales, included or deducted', 'one row per item and effective period', ['item', 'effective_date'], True,
   [SA, col('item', 'string', 'The item'), col('include', 'boolean', 'True when the item is part of gross sales, false when it is deducted'), col('base', 'string', 'all, or products_completed_operations where the item is deducted from that premium base only')], 'ISO Commercial Lines Manual Rule 24, through secondary sources'),
 'gl_coverage_charges': ('Charges for general liability coverage parts that are not a class premium', 'one row per state, coverage part and effective period', ['state', 'coverage', 'effective_date'], True,
   [SA, col('coverage', 'string', 'The coverage part: owners_contractors_protective, liquor_liability, additional_insured, per_project_aggregate or if_any_flat'), col('method', 'string', 'flat_per_item, flat_per_project, percent_of_premises_premium or if_any_flat'),
    col('value', 'decimal', 'The amount in USD, or the percent for percent_of_premises_premium', unit='USD or percent')], 'Carrier general liability filings'),
 'disease_loadings': ('Disease loadings added to the rate of a class', 'one row per state, class, kind and effective period', ['state', 'class_code', 'kind', 'effective_date'], True,
   [SA, col('class_code', 'string', 'Class code'), col('kind', 'string', 'specific, supplemental or supplementary'), col('loading', 'decimal', 'The amount added to the class rate, in USD for each 100 of payroll', unit='USD per 100 of payroll')], 'NCCI Basic Manual Rule 3-A-7 and bureau disease loading tables'),
 'classification_rules': ('Rules of classification that vary by state', 'one row per state, rule and effective period', ['state', 'rule_id', 'effective_date'], True,
   [SA, col('rule_id', 'string', 'The rule'), col('value', 'string', 'The value')], 'Basic Manual Rule 1'),
 'classification_correction': ('When a reclassification takes effect', 'one row per state, direction, window and condition', ['state', 'direction', 'window', 'condition', 'effective_date'], True,
   [SA, col('direction', 'string', 'lowers_premium or raises_premium'), col('window', 'string', 'The part of the policy term in which the correction is found'), col('condition', 'string', 'An exception, such as misrepresentation by the insured. Blank for the general rule', False),
    col('applies_from', 'string', 'inception, discovery, endorsement_date or renewal'), col('from_day', 'integer', 'First day of the window, counted from inception', False), col('to_days_before_expiration', 'integer', 'Last day of the window, counted back from expiration', False), col('note', 'string', 'Note', False)], 'NCCI Basic Manual Rule 1-F and bureau rules'),
 'cancellation_rules': ('Pro rata or short rate earning of premium at cancellation', 'one row per state, reason and effective period', ['state', 'reason', 'effective_date'], True,
   [SA, col('reason', 'string', 'Who cancelled and why'), col('method', 'string', 'pro_rata or short_rate'), col('short_rate_table', 'string', 'The short-rate table, where the method is short rate', False), col('expense_constant_minimum', 'decimal', 'The least expense constant earned on a pro rata cancellation', False, unit='USD'),
    col('fee_percent_maximum', 'decimal', 'The most a fee may be, as a percent of unearned premium', False, unit='percent')], 'NCCI Basic Manual Rule 3-A-3 and state orders'),
 'uslh_percentages': ('USL&H loading percentages and factors', 'one row per state, plan and effective period', ['state', 'plan', 'effective_date'], True,
   [SA, col('plan', 'string', 'The plan the percentage applies to'), col('percent', 'decimal', 'The percentage of the non-F class rate', False, unit='percent'), col('factor', 'decimal', 'A factor, where the state files one', False, unit='factor')], 'State loss cost and assigned risk filings'),
 'expense_constant_rules': ('How the expense constant applies across states and on short policies', 'one row per rule and effective period', ['rule_id', 'effective_date'], True,
   [SA, col('rule_id', 'string', 'The rule'), col('value', 'string', 'The value')], 'NCCI Basic Manual Rule 3-A-10'),
 'statistical_reporting': ('Unit statistical report timing', 'one row per report and effective period', ['state', 'report', 'effective_date'], True,
   [SA, col('report', 'string', 'The report'), col('valuation_months', 'integer', 'Months from the policy effective month to valuation, or between valuations'), col('due_months', 'integer', 'Months from the policy effective month to the due date, or from valuation'),
    col('basis', 'string', 'from_policy_effective_month or after_previous_valuation'), col('note', 'string', 'Note', False)], 'NCCI Statistical Plan and bureau statistical plans'),
 'gl_class_versions': ('The ISO general liability classification revision, by state adoption', 'one row per class, revision and state', ['state', 'class_code', 'iso_revision', 'effective_date'], True,
   [SA, col('class_code', 'string', 'Class code'), col('iso_revision', 'string', 'The revision'), col('adopted_from', 'date', 'The date the state adopts the revision')], 'ISO classification revision filings'),
 'date_rules': ('Parameters of the date model: how long a dated statement holds and when two statements count as being for the same date', 'one row per rule and effective period', ['rule_id', 'effective_date'], True,
   [col('state', 'string', 'State, or ALL', cl='state_or_all'), col('rule_id', 'string', 'The date rule'), col('value', 'string', 'The value of the rule: a whole number, or a date written YYYY-MM-DD where the unit is date'), col('unit', 'string', 'Unit of the value: days, months or date')], 'Release 2 specification'),
 'rule_parameters': ('Values the answer key rules use that are not state or carrier values: floors, thresholds, divisors and rounding places', 'one row per rule parameter and effective period', ['rule_id', 'effective_date'], True,
   [col('state', 'string', 'State, or ALL', cl='state_or_all'), col('rule_id', 'string', 'The parameter'), col('value', 'decimal', 'The value'), col('unit', 'string', 'Unit of the value')], 'None'),
 'gl_carrier_rules': ('Carrier rules for general liability audits', 'one row per carrier and rule', ['carrier', 'rule_id'], False,
   [CARRIER, col('rule_id', 'enum', 'Rule', cl='gl_rule'), col('value', 'string', 'Rule value')], 'Carrier general liability manual'),
}
ds = {'name': 'premium-audit-reference-pack', 'version': '2026.11.2', 'as_of': '2026-11-15', 'coverage_start': '2024-01-01',
      'description': 'Reference data for premium audit evaluation. Tables, columns, codes and effective date ranges follow the published structure. Figures are approximations.',
      'verified': {'public_fact': 'A public bureau page, filing, order, notice or statute states the value, and the row names it in source', 'needs_licensed_confirmation': 'Not yet confirmed against a licensed source. Figures set near published levels are here', 'design_decision': 'A value the project sets itself'},
      'effective_date_basis': {'actual': 'The date stated in the source', 'filing_cycle': "The state's filing cycle date", 'coverage_start': 'The rule predates the pack. Dated from the start of coverage'},
      'lookup_rule': 'A row applies when effective_from <= policy effective date and effective_to is blank or >= policy effective date.',
      'tables': [f'data/schemas/{t}.json' for t in T], 'code_lists': 'metadata/code_lists'}
J('metadata/dataset.json', ds)
for t, (desc, grain, key, dated, cols, lic) in T.items():
    names = [c['name'] for c in cols]; std = ([] if 'state' in names else [col('state', 'string', 'State, or ALL where the row applies everywhere', cl='state_or_all')]) + EFF + PROV
    J(f'data/schemas/{t}.json', {'table': t, 'description': desc, 'file': f'data/{t}.csv', 'grain': grain, 'key': [('effective_from' if k == 'effective_date' else k) for k in key], 'effective_dated': dated,
        'lookup': LOOKUP.get(t, {'kind': 'exact'}), 'allow_gaps': False, 'columns': cols + std, 'licensed_equivalent': lic, **({'known_gaps': KNOWN_GAPS[t]} if t in KNOWN_GAPS else {})})

STATES = {'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'DC': 'District of Columbia', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming'}
BUREAU = {'CA': 'WCIRB-CA', 'DE': 'DCRB-DE', 'IN': 'ICRB-IN', 'MA': 'WCRIBMA-MA', 'MI': 'CAOM-MI', 'MN': 'MWCIA-MN', 'NJ': 'CRIB-NJ', 'NY': 'NYCIRB-NY', 'NC': 'NCRB-NC', 'PA': 'PCRB-PA', 'WI': 'WCRB-WI'}
MONO = ('ND', 'OH', 'WA', 'WY')
NCCI_CYCLE = {'AL': '03-01', 'AK': '01-01', 'AZ': '01-01', 'AR': '07-01', 'CO': '01-01', 'CT': '01-01', 'DC': '01-01', 'FL': '01-01', 'GA': '03-01', 'HI': '01-01', 'ID': '01-01', 'IL': '01-01', 'IN': '01-01', 'IA': '01-01', 'KS': '01-01', 'KY': '01-01',
              'LA': '05-01', 'ME': '04-01', 'MD': '01-01', 'MS': '03-01', 'MO': '01-01', 'MT': '07-01', 'NE': '02-01', 'NV': '03-01', 'NH': '01-01', 'NM': '01-01', 'NC': '04-01', 'OK': '01-01', 'OR': '01-01', 'RI': '08-01', 'SC': '04-01', 'SD': '07-01', 'TN': '03-01', 'TX': '07-01', 'UT': '02-01', 'VA': '04-01', 'VT': '04-01', 'WV': '01-01'}
OTHER_CYCLE = {'CA': ('09-01', True), 'PA': ('04-01', False), 'NJ': ('01-01', False), 'WI': ('10-01', False), 'NY': ('10-01', False), 'MA': ('07-01', False), 'MI': ('01-01', True), 'MN': ('01-01', True), 'DE': ('12-01', True)}
PRICING = {'NJ': ('rate', False), 'WI': ('rate', False), 'MA': ('rate', False), 'FL': ('rate', True), 'CA': ('pure_premium', False), 'MI': ('pure_premium', True), 'MN': ('pure_premium', True), 'DE': ('rate', True), 'IN': ('loss_cost', True), 'NC': ('loss_cost', True)}
PHASE = {'CA': '1', 'NY': '2', 'PA': '2', 'DE': '2', 'NJ': '2', 'WI': '2', 'MI': '2', 'NC': '3', 'MN': '3', 'MA': '3', 'IN': '3'}
CARRIERS = {'Peachstate Mutual Insurance Company': ('GA', 'TN', 'AL', 'MS', 'FL', 'VA'), 'Prairie Shield Casualty Company': ('IL', 'MO', 'WI', 'MI', 'MN', 'IN', 'OK', 'TX', 'LA'),
            'Allegheny Atlantic Insurance Company': ('PA', 'NJ', 'NY', 'MA', 'NC', 'NH'), 'Pacific Crest Indemnity Company': ('CA', 'OR', 'AZ', 'WA')}
CL = {'state': sorted(STATES), 'state_or_all': ['ALL'] + sorted(STATES), 'state_or_ncci': ['NCCI'] + sorted(STATES), 'bureau': ['NCCI', 'STATE_FUND'] + sorted(BUREAU.values()), 'market': ['ncci', 'independent', 'monopolistic'],
 'pricing_type': ['loss_cost', 'pure_premium', 'rate', 'none'], 'industry_group': ['Manufacturing', 'Contracting', 'Office and Clerical', 'Goods and Services', 'Miscellaneous'], 'hazard_group': list('ABCDEFG'), 'premium_basis': ['payroll', 'per_capita'],
 'federal_flag': ['F', 'M'], 'dual_wage_side': ['high', 'low'], 'footnote_flag_set': ['F', 'M', 'N', 'P', '*', 'F*', 'M*', 'N*', 'P*'],
 'state_misc_item': ['terrorism_advisory_loss_cost', 'catastrophe_advisory_loss_cost', 'uslh_coverage_percentage', 'non_f_uslh_factor', 'payroll_cap_per_employee', 'employer_assessment_factor', 'payroll_per_vehicle_7370', 'payroll_per_vehicle_7370_employee_operated', 'payroll_per_vehicle_7370_leased', 'athlete_weekly_maximum', 'volunteer_ambulance_minimum'],
 'expense_method': ['daily_cap', 'substantiated_only', 'reasonable', 'open'],
 'owner_type': ['executive_officer', 'llc_member', 'partner', 'sole_proprietor'], 'payroll_rule': ['overtime_premium_excluded', 'tips_included', 'service_charges_included', 'salary_deferrals_included', 'payroll_cap_per_employee'] + PAY_RULES,
 'subcontract_type': ['labor_only', 'labor_and_materials', 'equipment_with_operator', 'piecework'], 'carrier': sorted(CARRIERS),
 'carrier_item': ['loss_cost_multiplier', 'rate_deviation', 'rate_rounding_places', 'expense_constant', 'minimum_premium_multiplier', 'minimum_premium_maximum', 'stop_gap_rate', 'gl_loss_cost_multiplier', 'gl_minimum_premium'],
 'discount_table': ['type_a', 'type_b'], 'algorithm_step': ['manual_premium', 'flat_charges', 'employers_liability', 'experience_mod', 'schedule_rating', 'standard_premium', 'premium_discount', 'expense_constant', 'terrorism', 'catastrophe', 'minimum_premium', 'assessment'],
 'audit_requirement': ['complete_within_days', 'physical_audit_premium_threshold'], 'noncompliance_method': ['multiple_of_premium', 'multiple_of_payroll', 'audit_cost'], 'match_type': ['exact', 'partial'],
 'gl_basis': ['admissions', 'area', 'each', 'gross_sales', 'payroll', 'total_cost', 'total_operating_expenditures', 'units'], 'products_rating': ['included', 'separate'], 'treatment': ['include', 'exclude'],
 'gl_rule': ['uninsured_subcontractor_treatment', 'intercompany_sales_between_named_insureds', 'minimum_premium_applies', 'clerical_payroll_rated'],
 'verified': ['public_fact', 'needs_licensed_confirmation', 'design_decision'], 'effective_date_basis': ['actual', 'filing_cycle', 'coverage_start']}
for k, v in CL.items(): J(f'metadata/code_lists/{k}.json', {'code_list': k, 'description': CL_DOC[k], 'values': v})
ROWS = {t: [] for t in T}
def add(t, **r):
    r.setdefault('confirm', 'false'); ROWS[t].append({k: ('true' if v is True else 'false' if v is False else v) for k, v in r.items()})
def cycle(s): return NCCI_CYCLE.get(s) or OTHER_CYCLE.get(s, ('01-01', True))[0]
def editions(s, years):
    md = cycle(s); out = []
    for y in years:
        e = dt.date.fromisoformat(f'{y}-{md}'); x = dt.date.fromisoformat(f'{y + 1}-{md}') - dt.timedelta(days=1)
        out.append((str(e), str(x)))
    return out
# ---- jurisdictions
for s, n in sorted(STATES.items()):
    pt, pc = PRICING.get(s, ('none', False) if s in MONO else ('loss_cost', False))
    oc = OTHER_CYCLE.get(s)
    add('jurisdictions', state=s, name=n, bureau='STATE_FUND' if s in MONO else BUREAU.get(s, 'NCCI'), market='monopolistic' if s in MONO else 'independent' if s in BUREAU else 'ncci', pricing_type=pt,
        loss_cost_cycle='' if s in MONO else cycle(s), build_phase='excluded' if s in MONO else PHASE.get(s, '1'), provenance='public_fact', confirm=bool(pc or (oc and oc[1])),
        source_ref='NCCI Anticipated Effective Dates by State; bureau circulars' if s not in MONO else 'Primer Section 2.1')
# ---- classes used by the cases, with national phraseology, by state
NAT = {  # code: (phraseology, industry group, hazard group, standard exception, base loss cost, confirm phraseology)
 '5551': ('Roofing—All Kinds & Drivers', 'Contracting', 'F', False, 11.5, False), '8810': ('Clerical Office Employees NOC', 'Office and Clerical', 'C', True, 0.10, False),
 '8871': ('Clerical Telecommuter Employees', 'Office and Clerical', 'C', True, 0.08, False), '8742': ('Salespersons, Collectors or Messengers—Outside', 'Office and Clerical', 'C', True, 0.25, False),
 '7380': ('Drivers, Chauffeurs and Their Helpers NOC—Commercial', 'Goods and Services', 'E', True, 2.8, False), '9082': ('Restaurant NOC', 'Goods and Services', 'B', False, 1.0, False),
 '9083': ('Restaurant: Fast Food', 'Goods and Services', 'B', False, 0.8, False), '7219': ('Trucking: NOC—All Employees & Drivers', 'Goods and Services', 'E', False, 3.5, True),
 '7228': ('Trucking: Local Hauling Only—All Employees & Drivers', 'Goods and Services', 'E', False, 3.0, True), '7229': ('Trucking: Long Distance Hauling—All Employees & Drivers', 'Goods and Services', 'E', False, 3.8, True),
 '8017': ('Store: Retail NOC', 'Goods and Services', 'B', False, 0.9, True), '8803': ('Auditors, Accountants or Factory Cost or Office Systems Consultants—Traveling', 'Office and Clerical', 'C', False, 0.05, True),
 '3632': ('Machine Shop NOC', 'Manufacturing', 'D', False, 1.6, False), '5403': ('Carpentry NOC', 'Contracting', 'F', False, 4.0, False),
 '99010': ('Day Care Operated by an Employer for its Employees (test class)', 'Goods and Services', 'C', False, 0.9, True),
 '7370': ('Taxicab Co.: All Other Employees & Drivers', 'Goods and Services', 'E', False, 4.5, True),
 '99030': ('Farm: Vegetable Crops (test class)', 'Miscellaneous', 'D', False, 3.0, True),
 '99031': ('Farm: Hog Production (test class)', 'Miscellaneous', 'D', False, 4.2, True),
 '99020': ('Sign Manufacturing and Installation Shop (test class)', 'Manufacturing', 'D', False, 3.2, True),
 '5645': ('Carpentry—Detached One- or Two-Family Dwellings', 'Contracting', 'F', False, 6.0, True), '5437': ('Carpentry—Installation of Cabinet Work or Interior Trim', 'Contracting', 'D', False, 3.5, True), '8292': ('Warehouse NOC', 'Goods and Services', 'D', False, 2.2, False),
 '8018': ('Store: Wholesale NOC', 'Goods and Services', 'D', False, 1.6, True), '9014': ('Janitorial Services by Contractors—No Window Cleaning Above Ground Level & Drivers', 'Goods and Services', 'C', False, 2.3, True),
 '0042': ('Landscape Gardening & Drivers', 'Miscellaneous', 'D', False, 3.0, True), '5191': ('Office Machine or Appliance Installation, Inspection, Adjustment or Repair', 'Contracting', 'D', False, 0.9, True),
 '5537': ('Heating, Ventilation, Air-Conditioning and Refrigeration Systems—Installation, Service and Repair & Drivers', 'Contracting', 'E', False, 2.0, True),
 '5190': ('Electrical Wiring—Within Buildings & Drivers', 'Contracting', 'E', False, 2.0, False), '6005': ('Jetty or Breakwater Construction—All Operations to Completion & Drivers', 'Contracting', 'G', False, 4.5, True),
}
TEST_CLASSES = {'99010', '99020', '99030', '99031'}
TEST_NOTE = {'99010': ('W9', 'a day care an employer runs for its employees'), '99020': ('W25', 'a sign manufacturing and installation shop'), '99030': ('W35', 'a vegetable farm'), '99031': ('W35', 'a hog production operation')}   # classes the project sets itself, because the bureau class could not be confirmed. Their rows are design decisions
PA = {'0899': ('Restaurant', 'Goods and Services', 'B', False, 1.3, True), '0897': ('Fast Food Restaurant', 'Goods and Services', 'B', False, 1.1, False), '0953': ('Clerical Office Employees', 'Office and Clerical', 'C', True, 0.15, False),
      '0951': ('Salespersons—Outside', 'Office and Clerical', 'C', True, 0.40, True), '0822': ('Telecommuting Clerical Employees', 'Office and Clerical', 'C', True, 0.12, False),
      '5537': ('Heating, Ventilation, Air-Conditioning and Refrigeration Systems—Installation, Service and Repair & Drivers', 'Contracting', 'E', False, 2.0, True)}
CA = {'5140': ('Electrical Wiring — within buildings — including installation or repair of electrical fixtures — including shop, yard or storage operations — employees whose regular hourly wage equals or exceeds $36.00 per hour', 'Contracting', None, False, 3.4, False),
      '5190': ('Electrical Wiring — within buildings — including installation or repair of electrical fixtures — including shop, yard or storage operations — employees whose regular hourly wage does not equal or exceed $36.00 per hour', 'Contracting', None, False, 6.9, False),
      '5195': ('Communications Cabling', 'Contracting', None, False, 2.9, True), '8810': ('Clerical Office Employees', 'Office and Clerical', None, True, 0.30, False), '8742': ('Salespersons — Outside', 'Office and Clerical', None, True, 0.60, True)}
CA_DUAL = {'5140': ('high', '5190'), '5190': ('low', '5140')}
NEED = {'GA': ['5551', '8810', '8742', '8017', '8292', '7380', '5403', '0042'], 'TN': ['9082', '9083', '8810', '7219', '7228', '7229', '99020'], 'AL': ['7219', '7228', '7229', '8810'], 'MS': ['7219', '7228', '7229', '8810'], 'AZ': ['8017', '8292', '8810'],
        'VA': ['8810', '8742', '8803', '99010'], 'IL': ['3632', '8810', '8742'], 'FL': ['5645', '5403', '8810', '5437', '7370'], 'TX': ['8018', '7380', '8810', '9014'], 'OK': ['8018', '7380', '8810'], 'LA': ['8018', '7380', '8810', '5403'], 'OR': ['5403', '8810'],
        'MO': ['8810', '7380'], 'NJ': ['6005', '5403', '8810', '5190'], 'NH': ['8018', '7380', '8810'], 'WI': ['3632', '8810', '8742'], 'MI': ['0042', '8810'], 'MN': ['8810', '8742', '5191'], 'MA': ['5537', '8810'], 'IN': ['9082', '9083', '8810'], 'NY': ['8810', '5403', '5645'], 'NC': ['8810', '99030', '99031']}
SF = {'GA': 1.0, 'TN': 0.7, 'AL': 1.1, 'MS': 1.0, 'MO': 1.0, 'AZ': 0.85, 'VA': 0.8, 'FL': 1.45, 'IL': 1.35, 'TX': 0.55, 'OK': 1.0, 'LA': 1.1, 'OR': 0.9, 'NJ': 2.2, 'WI': 1.4, 'MI': 0.9, 'MN': 1.1, 'MA': 1.3, 'IN': 0.6, 'NY': 1.6, 'NC': 0.9, 'PA': 1.0, 'CA': 1.0}
CHG26 = {'GA': -0.088, 'TN': -0.02, 'TX': -0.038, 'PA': -0.0122, 'NJ': -0.043, 'WI': -0.0197, 'NY': -0.219, 'AL': -0.045, 'LA': -0.053, 'CA': -0.03}
def three_decimals(s, eff):  # precision the bureau files for an edition
    if s in NCCI_CYCLE: return eff >= '2026-01-01'
    return s in ('PA', 'NJ', 'WI') and eff >= '2026-01-01'
def q(v, places): return str(D(str(v)).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP))
APPROX = 'Near published levels for the class and state'
for s, codes in list(NEED.items()) + [('PA', list(PA)), ('CA', list(CA))]:
    years = [2024, 2025, 2026] if s in ('WI', 'MA', 'NY') else [2025, 2026]
    eds = editions(s, years)
    if s == 'MA': eds = [('2024-07-01', '')]
    if s == 'TN': eds = [('2025-03-01', '2026-02-28'), ('2026-03-01', '2026-09-30'), ('2026-10-01', '2027-02-28')]
    table = PA if s == 'PA' else CA if s == 'CA' else NAT
    pt = PRICING.get(s, ('loss_cost', False))[0]
    for c in codes:
        ph, ig, hg, se, base, cf = table[c]
        dual = CA_DUAL.get(c) if s == 'CA' else None
        if dual:
            add('class_codes', state=s, class_code=c, phraseology=ph, premium_basis='payroll', industry_group=ig, standard_exception=se, dual_wage_side=dual[0], dual_wage_companion=dual[1], dual_wage_threshold='36.00',
                effective_date='2024-09-01', expiration_date='', effective_date_basis='actual', provenance='public_fact', confirm=False,
                source_ref='WCIRB classification search, 5140 and 5190. Threshold of 36.00 from 1 September 2024, approved by the Insurance Commissioner on 31 May 2024')
        else: add('class_codes', state=s, class_code=c, phraseology=ph, premium_basis='payroll', industry_group=ig, hazard_group=hg or '', standard_exception=se,
            federal_flag='', effective_date=eds[0][0], expiration_date='', effective_date_basis='filing_cycle', provenance='public_fact', confirm=bool(cf or not hg or s not in NCCI_CYCLE and s not in ('PA',)), design=c in TEST_CLASSES,
            source_ref=f'Test class set by the project for case {TEST_NOTE[c][0]}. The bureau class for {TEST_NOTE[c][1]} could not be confirmed. Replace it with the bureau class' if c in TEST_CLASSES else 'Code and phraseology from published filings and cross-references. Hazard group to confirm against the bureau table')
        for k, (e, x) in enumerate(eds):
            v = base * SF.get(s, 1.0) * (1 + (CHG26.get(s, -0.03) if e >= '2026-01-01' else 0)) * (1.15 if e.startswith('2024') else 1)
            if s == 'TN' and e == '2026-10-01': v *= 1.048
            pl = 3 if three_decimals(s, e) else 2
            r = dict(design=c in TEST_CLASSES, state=s, class_code=c, value_type=pt, published=True, value=q(v, pl), decimal_places=str(pl), effective_date=e, expiration_date=x, effective_date_basis='filing_cycle', provenance='approximation', source_ref=f'Test value set by the project for case {TEST_NOTE[c][0]}, with the test class. Replace it with the bureau rate' if c in TEST_CLASSES else APPROX)
            if s in NCCI_CYCLE: r.update(expected_loss_rate=q(v * 0.38, pl), d_ratio=q(0.40 + (H(c) % 9) / 100, 2))
            if s in ('PA', 'DE'): r.update(elf_a1=q(v * 0.70, pl), elf_a2=q(v * 0.84, pl), elf_a3=q(v * 0.90, pl))
            add('loss_costs', **r)
# ---- state values, officer limits, deductibles
for s in NEED:
    if s in BUREAU: continue
    for e, x in editions(s, [2025, 2026]):
        for item, v, u in [('terrorism_advisory_loss_cost', '0.005' if e < '2026' else '0.006', 'per 100 of payroll'), ('catastrophe_advisory_loss_cost', '0.01', 'per 100 of payroll'), ('uslh_coverage_percentage', '0.50', 'fraction'), ('non_f_uslh_factor', '1.50', 'factor')]:
            add('state_misc_values', state=s, item=item, value=v, unit=u, effective_date=e, expiration_date=x, effective_date_basis='filing_cycle', provenance='approximation', source_ref='Near the Georgia miscellaneous values page')
        g = 1.0 if e < '2026' else 1.03
        add('officer_limits', state=s, owner_type='executive_officer', weekly_minimum=q(1300 * g, 2), weekly_maximum=q(5300 * g, 2), effective_date=e, expiration_date=x, effective_date_basis='filing_cycle', provenance='approximation', source_ref='Near published NCCI-state levels')
        for ot in ('partner', 'sole_proprietor'): add('officer_limits', state=s, owner_type=ot, annual_payroll=q(68600 * g, 0), effective_date=e, expiration_date=x, effective_date_basis='filing_cycle', provenance='approximation', source_ref='Near published NCCI-state levels')
        import math
        for amt in (100, 200, 300, 400, 500, 1000, 1500, 2000, 2500):
            for k, h in enumerate('ABCDEFG'):
                add('deductible_ler', state=s, deductible_amount=str(amt), hazard_group=h, loss_elimination_ratio=q(0.118 * math.log(1 + amt / 260) * (1 - 0.13 * k) ** 1.6 * (1 if e < '2026' else 0.98), 3), effective_date=e, expiration_date=x, effective_date_basis='filing_cycle', provenance='approximation', source_ref='Shape of the Georgia table')
for s, mx in [('PA', '5400.00')]:
    add('officer_limits', state=s, owner_type='executive_officer', weekly_maximum=mx, effective_date='2026-04-01', expiration_date='2027-03-31', effective_date_basis='actual', provenance='public_fact', source_ref='PCRB Filing C-387, designated auditable payrolls memorandum')
    add('officer_limits', state=s, owner_type='executive_officer', weekly_maximum='5200.00', effective_date='2025-04-01', expiration_date='2026-03-31', effective_date_basis='filing_cycle', provenance='approximation', source_ref='Near the prior Pennsylvania value')
add('officer_limits', state='CA', owner_type='executive_officer', annual_minimum='66300', annual_maximum='171600', effective_date='2026-09-01', expiration_date='2027-08-31', effective_date_basis='actual', provenance='public_fact', confirm=True, source_ref='Reported 2026 California limits. Confirm against the WCIRB USRP')
add('officer_limits', state='CA', owner_type='executive_officer', annual_minimum='64000', annual_maximum='165800', effective_date='2025-09-01', expiration_date='2026-08-31', effective_date_basis='filing_cycle', provenance='approximation', source_ref='Near the 2026 California limits')
for s in ('NJ', 'WI', 'NY', 'MI', 'MN', 'MA', 'IN', 'NC'):
    add('officer_limits', state=s, owner_type='executive_officer', weekly_minimum='1250.00', weekly_maximum='5200.00', effective_date='2024-01-01', effective_date_basis='coverage_start', provenance='approximation', confirm=True, source_ref='Unit and value to confirm against the bureau table')
for s, it, v, e, x, b, p_, src in [('NV', 'payroll_cap_per_employee', '36000.00', '2024-01-01', '2026-09-30', 'coverage_start', 'public_fact', 'GRIT Insurance, Nevada payroll cap'),
                                   ('NV', 'payroll_cap_per_employee', '98433.60', '2026-10-01', '', 'actual', 'public_fact', 'Nevada Division of Industrial Relations FYI-DR-NV-2026-01'),
                                   ('PA', 'terrorism_advisory_loss_cost', '0.086', '2026-04-01', '2027-03-31', 'actual', 'approximation', 'Near the PA State Workers Insurance Fund value'),
                                   ('PA', 'catastrophe_advisory_loss_cost', '0.043', '2026-04-01', '2027-03-31', 'actual', 'approximation', 'Near the PA State Workers Insurance Fund value'),
                                   ('PA', 'employer_assessment_factor', '0.0218', '2026-04-01', '2027-03-31', 'actual', 'approximation', 'Near the PA State Workers Insurance Fund value')]:
    add('state_misc_values', state=s, item=it, value=v, unit='USD per year' if 'cap' in it else 'per 100 of payroll' if 'loss_cost' in it else 'factor', effective_date=e, expiration_date=x, effective_date_basis=b, provenance=p_, source_ref=src)
# ---- payroll rules
CS = dict(effective_date='2024-01-01', effective_date_basis='coverage_start')
for s in sorted(STATES):
    if s in MONO: continue
    if s in ('PA', 'DE', 'NV'): add('payroll_rules', **CS, state=s, rule_id='overtime_premium_excluded', value='false', rule_ref='State exception', provenance='public_fact', source_ref='ICW Group payroll reporting instructions')
    else: add('payroll_rules', **CS, state=s, rule_id='overtime_premium_excluded', value='true', condition='overtime premium shown separately by employee', rule_ref='Basic Manual payroll rule', provenance='public_fact', confirm=s in BUREAU, source_ref='NCCI payroll rule; bureau equivalents to confirm')
    add('payroll_rules', **CS, state=s, rule_id='tips_included', value='up to federal minimum wage' if s in ('PA', 'DE') else 'false', rule_ref='Basic Manual payroll rule or state exception', provenance='public_fact', confirm=s in BUREAU and s not in ('PA', 'DE'), source_ref='ICW Group payroll reporting instructions; NCCI payroll rule')
    add('payroll_rules', **CS, state=s, rule_id='salary_deferrals_included', value='true', rule_ref='Basic Manual payroll rule', provenance='public_fact', confirm=s in BUREAU, source_ref='NCCI payroll rule')
    if s in NCCI_CYCLE: add('payroll_rules', state=s, rule_id='service_charges_included', value='true', rule_ref='NCCI Item B-1448', effective_date='2024-01-01', effective_date_basis='actual', provenance='public_fact', source_ref='Texas Department of Insurance order on NCCI Item B-1448')
for t, v, src in [('labor_only', '0.90', 'Tennessee Department of Commerce and Insurance order applying Rule 2-H'), ('labor_and_materials', '0.50', 'Builders Mutual, How to prepare for an audit'), ('equipment_with_operator', '0.3333', 'Builders Mutual, How to prepare for an audit')]:
    add('subcontractor_minimums', **CS, state='ALL', subcontract_type=t, minimum_share=v, rule_ref='Basic Manual Rule 2-H', provenance='public_fact', source_ref=src)
# ---- carriers
for carrier, sts in CARRIERS.items():
    for s in sts:
        eds = [('2024-07-01', '')] if s == 'MA' else editions(s, [2024, 2025, 2026] if s in ('WI', 'NY') else [2025, 2026]) if s != 'WA' else [('2024-01-01', '')]
        for e, x in eds:
            b = dict(carrier=carrier, state=s, effective_date=e, expiration_date=x, effective_date_basis='filing_cycle' if s != 'WA' else 'coverage_start', provenance='approximation', source_ref='Case carrier filing')
            pt = PRICING.get(s, ('loss_cost', False))[0]
            items = [('stop_gap_rate', '0.120', 'per 100 of payroll')] if s == 'WA' else ([('rate_deviation', '0.000', 'fraction')] if pt == 'rate' else [('loss_cost_multiplier', q(1.40 + (H(carrier + s) % 21) / 100, 3), 'factor')]) + \
                    [('rate_rounding_places', '3' if three_decimals(s, e) else '2', 'decimal places'), ('expense_constant', '160' if s != 'CA' else '0', 'USD per policy'), ('minimum_premium_multiplier', '200', 'times the highest rate'), ('minimum_premium_maximum', '1500', 'USD')]
            if s in ('NY', 'NC', 'MO'): items += [('gl_loss_cost_multiplier', '1.450', 'factor'), ('gl_minimum_premium', '500', 'USD')]
            for it, v, u in items:
                if (carrier, s, it) == ('Prairie Shield Casualty Company', 'OK', 'expense_constant'): v, b2 = '175', dict(b, design=True, source_ref='Test value set by the project for case W15: a higher expense constant in Oklahoma')
                else: b2 = b
                add('carrier_rating_values', **b2, item=it, value=v, unit=u)
            if s == 'WA': continue
            for tt, bands in [('type_a', [('0', '10000', '0'), ('10000', '200000', '0.091'), ('200000', '1750000', '0.113'), ('1750000', '', '0.123')]), ('type_b', [('0', '5000', '0'), ('5000', '100000', '0.020'), ('100000', '500000', '0.040'), ('500000', '', '0.060')])]:
                for a, bt, dsc in bands: add('premium_discount', **b, table_type=tt, band_from=a, band_to=bt, discount=dsc)
    add('gl_carrier_rules', carrier=carrier, rule_id='uninsured_subcontractor_treatment', value='cost of uninsured work rated under the class of the work performed', provenance='approximation', source_ref='Common carrier practice. Carrier-specific')
    add('gl_carrier_rules', carrier=carrier, rule_id='intercompany_sales_between_named_insureds', value='exclude', provenance='approximation', source_ref='Carrier rule. ISO gross sales definition does not address intercompany sales')
    add('gl_carrier_rules', carrier=carrier, rule_id='minimum_premium_applies', value='true', provenance='approximation', source_ref='Carrier rule')
    add('gl_carrier_rules', carrier=carrier, rule_id='clerical_payroll_rated', value='false', provenance='approximation', source_ref='Carrier rule. Clerical office payroll is not rated under contractor classes')
# ---- premium algorithm, codes, noncompliance, audit requirements, retro, crosswalk
ALG = [('manual_premium', '', 'class exposure divided by 100 times the carrier rate'), ('experience_mod', '9898', 'manual premium'), ('schedule_rating', '9887', 'modified premium'), ('standard_premium', '', 'premium after experience and schedule rating'),
       ('premium_discount', '0063', 'standard premium, by band'), ('expense_constant', '0900', 'per policy'), ('terrorism', '9740', 'payroll divided by 100'), ('catastrophe', '9741', 'payroll divided by 100'), ('minimum_premium', '0990', 'balance up to the policy minimum premium')]
for s in sorted(set(NEED) | {'PA', 'CA'}):
    for i, (st, c, b) in enumerate(ALG):
        add('premium_algorithm', state=s, step_order=str(i + 1), step_id=st, statistical_code=c, basis=b, **CS, provenance='public_fact', confirm=s in BUREAU, source_ref='Step order and codes from statistical plans and issued policy schedules. Bureau algorithms to confirm')
for c, d_, s, r in [('0063', 'Premium discount, Type A (stock)', 'ALL', 'Texas and PCRB statistical plans'), ('0064', 'Premium discount, Type B (non-stock)', 'ALL', 'NYCIRB statistical plan'), ('0900', 'Expense constant', 'ALL', 'Texas statistical plan'),
                   ('0930', 'Waiver of subrogation', 'ALL', 'PCRB statistical plan codes'), ('9115', 'Waiver of subrogation, flat charge', 'PCRB-PA', 'PCRB statistical plan codes'), ('0931', 'Short rate premium', 'ALL', 'PCRB premium algorithm'),
                   ('0990', 'Minimum premium balance', 'ALL', 'New York Workers Compensation Board assessment code guide'), ('9740', 'Terrorism', 'ALL', 'PCRB circular 1552'), ('9741', 'Catastrophe (other than certified acts of terrorism)', 'ALL', 'PCRB circular 1552'),
                   ('9757', 'Audit noncompliance charge', 'ALL', 'PCRB statistical plan codes'), ('9898', 'Experience modification', 'ALL', 'Issued policy schedules'), ('9887', 'Schedule rating', 'ALL', 'Issued policy schedules'),
                   ('9664', 'Deductible applied to manual premium before experience modification', 'PCRB-PA', 'PCRB statistical plan codes'), ('0932', 'State assessment', 'NY', 'New York Workers Compensation Board assessment code guide')]:
    add('statistical_codes', code=c, description=d_, scope=s, provenance='public_fact', source_ref=r)
add('audit_requirements', state='MO', requirement='complete_within_days', value='120', unit='days after expiration or cancellation', **CS, provenance='public_fact', source_ref='Missouri Department of Insurance market conduct stipulation citing section 287.955 and 20 CSR 500-6.500')
add('audit_requirements', state='CA', requirement='physical_audit_premium_threshold', value='10500', unit='USD final premium', **CS, provenance='public_fact', source_ref='WCIRB, physical audit requirements')
for s, v in [('TX', '1.035'), ('OK', '1.045'), ('LA', '1.050')]:
    for e, x in editions(s, [2025, 2026]): add('retro_tax_multipliers', state=s, tax_multiplier=v, effective_date=e, expiration_date=x, effective_date_basis='filing_cycle', provenance='approximation', source_ref='Near published retrospective tax multipliers')
for f_, fc, t_, tc, mt, cf in [('NCCI', '8810', 'PA', '0953', 'exact', False), ('NCCI', '8742', 'PA', '0951', 'exact', True), ('NCCI', '9083', 'PA', '0897', 'exact', False), ('NCCI', '9082', 'PA', '0899', 'partial', True), ('NCCI', '8871', 'PA', '0822', 'exact', False),
                               ('NCCI', '8810', 'CA', '8810', 'exact', False), ('NCCI', '5190', 'CA', '5140', 'partial', False), ('NCCI', '5190', 'CA', '5190', 'partial', False), ('NCCI', '8742', 'CA', '8742', 'exact', True)]:
    add('code_crosswalk', from_state=f_, from_code=fc, to_state=t_, to_code=tc, match_type=mt, provenance='public_fact', confirm=cf, source_ref='Published cross-references')
# ---- general liability
for c, d_, b, u, pr, cf in [('91580', 'Contractors—Executive Supervisors or Executive Superintendents', 'payroll', 'per 1,000 of payroll', 'included', True),
                            ('91583', 'Contractors—Subcontracted Work—In Connection With Building Construction, Reconstruction, Repair or Erection—One or Two Family Dwellings', 'total_cost', 'per 1,000 of total cost', 'included', True),
                            ('91585', 'Contractors—Subcontracted Work—In Connection With Construction, Reconstruction, Erection or Repair of Buildings—NOC', 'total_cost', 'per 1,000 of total cost', 'included', True),
                            ('91342', 'Carpentry—NOC', 'payroll', 'per 1,000 of payroll', 'included', False), ('92338', 'Dry Wall or Wallboard Installation', 'payroll', 'per 1,000 of payroll', 'included', False),
                            ('92478', 'Electrical Work—Within Buildings', 'payroll', 'per 1,000 of payroll', 'included', False), ('98305', 'Painting—Interior—Buildings or Structures', 'payroll', 'per 1,000 of payroll', 'included', False),
                            ('10100', 'Bakeries', 'gross_sales', 'per 1,000 of gross sales', 'separate', False), ('53374', 'Food Products Mfg.—Dry', 'gross_sales', 'per 1,000 of gross sales', 'separate', False),
                            ('15224', 'Meat, Fish, Poultry or Seafood Stores', 'gross_sales', 'per 1,000 of gross sales', 'separate', False)]:
    add('gl_classes', class_code=c, description=d_, premium_basis=b, basis_unit=u, products_rating=pr, provenance='public_fact', confirm=cf, source_ref='Published class lists and cross-references. Exact ISO wording to confirm where flagged')
add('gl_classes', class_code='99001', description='Warehouse, rated by area (test class)', premium_basis='area', basis_unit='per 1,000 square feet', products_rating='included', provenance='approximation', design=True, source_ref='Test class set by the project for case W32 and the unit tests. The ISO class for an area-rated warehouse was not found. Replace it with the ISO class')
add('gl_classes', class_code='99002', description='Event venue, rated by admissions (test class)', premium_basis='admissions', basis_unit='per 1,000 admissions', products_rating='included', provenance='approximation', design=True, source_ref='Test class set by the project for the unit tests. The ISO class for an admissions-rated venue was not found. Replace it with the ISO class')
for b, it, tr in [('gross_sales', 'sales or excise taxes collected and submitted to a governmental division', 'exclude'), ('gross_sales', 'credits for repossessed, damaged or returned merchandise', 'exclude'),
                  ('gross_sales', 'finance charges for items sold on installments', 'exclude'), ('gross_sales', 'freight charges', 'exclude'), ('gross_sales', 'royalty income from patents or copyrights that is not product sales', 'exclude'),
                  ('total_cost', 'labor, materials and equipment for all work let or sublet', 'include'), ('payroll', 'remuneration as defined for the class', 'include'),
                  ('area', 'balconies, shafts, stairways, tenant and vacant space, and basements', 'include'), ('area', 'the part of a floor used for building maintenance or mechanical equipment, only where that use covers 50 percent or more of the floor', 'exclude'),
                  ('admissions', 'every person admitted to an event, whether paid or complimentary', 'include'), ('admissions', 'the insureds own employees, who are working attendees', 'exclude'),
                  ('total_cost', 'finished equipment installed by a subcontractor that does no other work on it', 'exclude')]:
    add('gl_basis_definitions', premium_basis=b, item=it, treatment=tr, provenance='public_fact', source_ref='RSUI premium base definitions; Penn National premium audit guidance; PropertyCasualty360')
for s, codes in [('NY', ['91580', '91583', '91585', '91342', '92338', '92478', '98305']), ('MO', ['10100', '15224']), ('NC', ['53374', '15224', '99001'])]:
    for e, x in [('2024-01-01', '')]:
        for c in codes:
            base = {'91580': 3.5, '91583': 1.1, '91585': 0.9, '91342': 9.5, '92338': 11.0, '92478': 3.8, '98305': 6.2, '10100': 1.2, '15224': 1.4, '53374': 0.8, '99001': 18.0}[c] * (1.6 if s == 'NY' else 1.0)
            add('gl_loss_costs', state=s, class_code=c, premises_operations=q(base, 3), products_completed_operations=q(base * (0.4 if c.startswith('9158') else 0.55 if c.startswith('9') else 0.7), 3), effective_date=e, expiration_date=x, effective_date_basis='coverage_start', provenance='approximation', source_ref='Test value set by the project for case W32, with the test class. Replace it with the carrier loss cost' if c == '99001' else 'Near published levels', design=(c == '99001'))
add('date_rules', state='ALL', rule_id='as_of_statement_max_months', value='12', unit='months', effective_date='2024-01-01', effective_date_basis='coverage_start', provenance='approximation', source_ref='Decision D5 of the release 2 specification: an as-of statement holds until the next dated statement about the same subject and no longer than this many months unless a later document confirms it')
add('date_rules', state='ALL', rule_id='statement_conflict_window_days', value='31', unit='days', effective_date='2024-01-01', effective_date_basis='coverage_start', provenance='approximation', source_ref='Release 2 specification work package 1: statements that give different values for the same date. Two statements dated within this many days of each other are treated as the same date')
add('date_rules', state='ALL', rule_id='audit_period_tolerance_days', value='30', unit='days', effective_date='2024-01-01', effective_date_basis='coverage_start', provenance='approximation', source_ref='Release 2 specification work package 5, rule audit_period: the audit period is used when it is within 30 days of the policy period')
add('date_rules', state='ALL', rule_id='long_term_policy_threshold_days', value='381', unit='days', effective_date='2024-01-01', effective_date_basis='coverage_start', provenance='approximation', source_ref='Release 2 specification work package 5, rule long_term_policy_units: a policy longer than one year and 16 days is split into 12-month units (365 plus 16 days)')
add('date_rules', state='ALL', rule_id='no_anniversary_rating_date_from', value='2017-05-01', unit='date', effective_date='2024-01-01', effective_date_basis='coverage_start', provenance='approximation', source_ref='NCCI Item B-1430, as cited in the release 2 specification: no anniversary rating date for NCCI policies from 1 May 2017')

# ---- release 2 work package 4. Every value is stated by the release 2 specification or the primer. Each carries needs_licensed_confirmation until its cited source has been opened.
def R2(table, src, actual=False, prov='approximation', design=False, **kw):
    """One release 2 row. prov='public_fact' marks a value whose cited source was opened and read. design=True marks a test value the project sets itself."""
    kw.setdefault('effective_date', '2024-01-01'); kw.setdefault('effective_date_basis', 'actual' if actual else 'coverage_start')
    add(table, provenance=prov, source_ref=src, **({'design': True} if design else {}), **kw)
for c, inc, ref, cond in PAY_TREATMENT:
    new = c in ('equity_vesting', 'automatic_gratuities')
    R2('payroll_rules', f'{ref}. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026' + ('' if not new else '. Applies to policies effective from 1 January 2024'), actual=new, state='ALL', rule_id=f'{c}_included', value=inc, condition=cond or '', rule_ref=ref, **({'effective_date': '2024-01-01'}))
# overtime
for rid, v, cond in [('time_and_a_half_divisor', '3', 'One third of the combined total at time and a half is the premium portion'), ('double_time_divisor', '2', 'One half of the combined total at double time is the premium portion'),
                     ('exclusion_requires_rate_increase', 'true', 'Overtime is pay at a higher rate. Without a rate increase there is no overtime'), ('exclusion_allowed_for_f_classes', 'false', 'No exclusion for classes with the F designation')]:
    R2('overtime_rules', 'NCCI Basic Manual Rule 2-C-2, as published by the North Carolina Rate Bureau. Premium audit primer Section 2.2', state='ALL', rule_id=rid, value=v, condition=cond)
for st in ('PA', 'DE'): R2('overtime_rules', 'Premium audit primer Section 2.2: Pennsylvania and Delaware do not allow the exclusion', state=st, rule_id='exclusion_allowed', value='false', condition='No overtime exclusion')
# expense allowance (per diem)
for st in ('ALL', 'NC', 'IN', 'NY', 'MN', 'WI'):
    R2('expense_allowance', 'NCCI Item B-1433, restated by B-1448 for policies from 1 January 2024' + (' (Exhibit 6, ICRB Circular 2023-08, MWCIA Circular 23-1832)' if st in ('IN', 'MN') else ''), actual=True, effective_date='2024-01-01', state=st, method='daily_cap', per_day_undocumented='75.00', note='NCRB: the $30 in the 2016 North Carolina manual is superseded' if st == 'NC' else '')
for st in ('PA', 'DE', 'NJ'): R2('expense_allowance', 'PCRB and DCRB Manual Section 1 Rule V F.1; New Jersey Manual 3:3-47.1', state=st, method='substantiated_only', note='No daily allowance. Only substantiated expense is excluded')
R2('expense_allowance', 'WCIRB USRP Part 3 Section V', state='CA', method='reasonable', note='Reasonable subsistence with no cap. An auditor reviews it')
for st in ('TX', 'MS', 'MA', 'MI'): R2('expense_allowance', 'Release 2 specification work package 4: open, to confirm against the licensed source', state=st, method='open', note='State treatment not yet confirmed')
# New York payroll limitation
for e, x, cap, circ in [('2024-07-01', '2025-06-30', '1757.19', 'NYCIRB R.C. 2601'), ('2025-07-01', '2026-06-30', '1833.63', 'NYCIRB R.C. 2633'), ('2026-07-01', '', '1922.25', 'NYCIRB R.C. 2659')]:
    R2('ny_payroll_limitation', f'{circ}; New York Manual Rule V(G)', actual=True, state='NY', weekly_cap=cap, territory_differential='0', effective_date=e, expiration_date=x)
# construction wage credit programs
for e, x, w, src, nj in [('2024-01-01', '2025-12-31', '34.00', 'NJCRIB CCPAP program information', True), ('2026-01-01', '2026-12-31', '38.00', 'NJCRIB CCPAP program information (changes from 1 January 2026). WorkCompCentral, 7 April 2026, reports the 2026 wage as 38 dollars, going to 40 dollars at the start of 2027. The NJCRIB circular was not read', True),
                         ('2027-01-01', '', '40.00', 'WorkCompCentral, 7 April 2026: the minimum hourly wage goes to 40 dollars from 38 dollars at the start of 2027. Unconfirmed: the NJCRIB circular was not read. Decision D7: not to be used in any case until confirmed', True)]:
    R2('construction_wage_credit', src, actual=True, state='NJ', program='CCPAP', class_code='ALL', min_hourly_wage=w, overtime_in_wage='false', effective_date=e, expiration_date=x)
for e, x, w in [('2025-10-01', '2026-09-30', '40.15'), ('2026-10-01', '2027-09-30', '38.40')]:
    R2('construction_wage_credit', 'PCRB Pennsylvania Construction Classification Premium Credit Application, which lists 40.15 for policies from 1 October 2025 and 38.40 from 1 October 2026. PCRB Filing No. 347, 13 February 2026, Exhibit B, proposes the change from 40.15 to 38.40. Approval of the filing was not read', actual=True, state='PA', program='PCCPAP', class_code='ALL', min_hourly_wage=w, overtime_in_wage='true', effective_date=e, expiration_date=x)
PCB = [('0.00', '38.39', '0'), ('38.40', '38.99', '5'), ('39.00', '39.59', '6'), ('39.60', '40.19', '7'), ('40.20', '40.84', '8'), ('40.85', '41.49', '9'), ('41.50', '42.19', '10'), ('42.20', '42.89', '11'), ('42.90', '43.59', '12'),
       ('43.60', '44.29', '13'), ('44.30', '45.04', '14'), ('45.05', '45.79', '15'), ('45.80', '46.54', '16'), ('46.55', '47.34', '17'), ('47.35', '48.14', '18'), ('48.15', '48.99', '19'), ('49.00', '49.84', '20'), ('49.85', '50.74', '21'),
       ('50.75', '51.64', '22'), ('51.65', '52.59', '23'), ('52.60', '53.54', '24'), ('53.55', '54.54', '25'), ('54.55', '55.54', '26'), ('55.55', '56.59', '27'), ('56.60', '57.64', '28'), ('57.65', '58.74', '29'), ('58.75', '', '30')]
for lo, hi, cr in PCB:
    R2('construction_wage_credit', 'PCRB Filing No. 347, 13 February 2026, Exhibit A, table of premium credits for policies effective on or after 1 October 2026. Filed as proposed. Approval of the filing was not read. Overtime premium pay counts in the average hourly wage (PCRB application)', actual=True,
       state='PA', program='PCCPAP', class_code='ALL', wage_band_from=lo, wage_band_to=hi, credit_percent=cr, overtime_in_wage='true', effective_date='2026-10-01', expiration_date='2027-09-30')
NJT = 'Test value set by the project for case W29. NJCRIB credit table was not found in a source that could be read. The wage bands start at the reported 38.00 qualifying wage and the credit rises 1 percent for each dollar, to 10 percent. Replace it with the NJCRIB table'
for i, lo in enumerate(['0.00', '38.00', '39.00', '40.00', '41.00', '42.00', '43.00', '44.00', '45.00', '46.00', '47.00']):
    hi = '37.99' if i == 0 else '' if i == 10 else f'{float(lo) + 0.99:.2f}'
    R2('construction_wage_credit', NJT, design=True, state='NJ', program='CCPAP', class_code='ALL', wage_band_from=lo, wage_band_to=hi, credit_percent=str(i), overtime_in_wage='false', effective_date='2026-01-01', expiration_date='2026-12-31')
NYT = 'Test value set by the project for case W27. NYCIRB sets the credit by class code in a wage and credit table that was not found in a source that could be read. These bands apply to every eligible class and are not real credits'
for lo, hi, cr in [('0.00', '44.99', '0'), ('45.00', '47.49', '2'), ('47.50', '49.99', '4'), ('50.00', '52.49', '6'), ('52.50', '54.99', '8'), ('55.00', '', '10')]:
    R2('construction_wage_credit', NYT, design=True, state='NY', program='CPAP', class_code='ALL', wage_band_from=lo, wage_band_to=hi, credit_percent=cr, overtime_in_wage='false', effective_date='2025-10-01')
R2('construction_wage_credit', NYT, design=True, state='NY', program='CPAP', class_code='ALL', min_hourly_wage='45.00', overtime_in_wage='false', effective_date='2025-10-01')
# premium credits
R2('premium_credits', 'Release 2 specification work package 4: Pennsylvania safety committee credit', state='PA', type='safety_committee', percent='5', qualifier='fixed')
R2('premium_credits', 'Release 2 specification work package 4: Florida drug-free workplace credit', state='FL', type='drug_free_workplace', percent='5', qualifier='fixed')
R2('premium_credits', 'Release 2 specification work package 4: Florida safety program credit, up to 2 percent', state='FL', type='safety_program', percent='2', qualifier='up_to')
# miscellaneous state values
R2('state_misc_values', 'Florida NCCI filing, as cited in the release 2 specification', actual=True, state='FL', item='payroll_per_vehicle_7370', value='101000', unit='USD per vehicle per year', effective_date='2026-01-01')
R2('state_misc_values', 'Connecticut NCCI filing, as cited in the release 2 specification. The 2025 value', actual=True, state='CT', item='payroll_per_vehicle_7370_employee_operated', value='129000', unit='USD per vehicle per year', effective_date='2025-01-01', expiration_date='2025-12-31')
R2('state_misc_values', 'Connecticut NCCI filing, as cited in the release 2 specification. The 2025 value', actual=True, state='CT', item='payroll_per_vehicle_7370_leased', value='86000', unit='USD per vehicle per year', effective_date='2025-01-01', expiration_date='2025-12-31')
R2('state_misc_values', 'Connecticut NCCI filing, as cited in the release 2 specification. The 2025 value', actual=True, state='CT', item='athlete_weekly_maximum', value='1650', unit='USD per week', effective_date='2025-01-01', expiration_date='2025-12-31')
R2('state_misc_values', 'NCCI Item B-1397', state='ALL', item='volunteer_ambulance_minimum', value='300', unit='USD per year')
# noncompliance, by state
R2('noncompliance', 'NCCI Item B-1429: up to two times the estimated annual premium, after at least two attempts to obtain records', state='ALL', method='multiple_of_premium', factor='2', conditions='Audit noncompliance charge endorsement attached at inception, and at least two attempts to obtain records', attempts_required='2', statistical_code='9757')
for st, m_, f_, src in [('MT', 'multiple_of_premium', '1', 'Premium audit primer Section 2.2'), ('NV', 'multiple_of_premium', '1', 'Premium audit primer Section 2.2'), ('MO', 'multiple_of_premium', '1', 'Release 2 specification work package 4'),
                        ('NH', 'multiple_of_premium', '3', 'Release 2 specification work package 4; RSA 412:35'), ('FL', 'multiple_of_premium', '3', 'Release 2 specification work package 4; Fla. Stat. 440.381'), ('MA', 'multiple_of_premium', '2', 'Premium audit primer Section 2.2: a uniform charge'),
                        ('SC', 'multiple_of_payroll', '3', 'Release 2 specification work package 4: up to three times estimated payroll'), ('CA', 'audit_cost', '', 'Cal. Ins. Code 11760.1: recovery of the cost of the audit')]:
    R2('noncompliance', src, state=st, method=m_, factor=f_, conditions='Up to the multiple' if f_ else 'Cost of the audit', attempts_required='2', statistical_code='9757')
R2('noncompliance', 'North Carolina Rate Bureau Circular C-16-29, 2 November 2016, Exhibit 1, NC Basic Manual Rule 3.A.12.b: the charge basis is estimated annual premium and the multiplier is up to three times. Conditions: the endorsement WC 00 04 24 is attached at inception and the carrier makes two attempts to obtain the records',
   actual=True, prov='public_fact', state='NC', method='multiple_of_premium', factor='3', conditions='Audit noncompliance charge endorsement attached at inception, and two attempts to obtain the records', attempts_required='2', statistical_code='9757', effective_date='2017-01-01')
GLC = 'Test value set by the project for the unit tests of the rule GL-COVERAGE-PARTS and case W32. The carrier filing for this coverage part was not found. Replace it with the carrier filing'
for cov, meth, val in [('owners_contractors_protective', 'flat_per_project', '600'), ('liquor_liability', 'percent_of_premises_premium', '10'), ('additional_insured', 'flat_per_item', '75'), ('per_project_aggregate', 'percent_of_premises_premium', '2'), ('if_any_flat', 'if_any_flat', '250')]:
    R2('gl_coverage_charges', GLC, design=True, state='ALL', coverage=cov, method=meth, value=val)
# audit clock
R2('audit_clock', '11 NYCRR 161.10', actual=True, state='NY', audit_deadline_days='180')
R2('audit_clock', 'RSA 412:35', actual=True, state='NH', audit_deadline_days='120')
R2('audit_clock', 'Georgia assigned risk rules, as cited in the release 2 specification', state='GA', condition='assigned_risk', audit_deadline_days='90', note='Extendable if the audit is applied for within 95 days')
R2('audit_clock', 'Act 490 of 2025, R.S. 23:1172.3', actual=True, state='LA', notice_deadline_days='90', lookback_years='3', effective_date='2025-07-01')
R2('audit_clock', 'California Insurance Code 481.5', state='CA', refund_deadline_business_days='80')
R2('audit_clock', 'Test value set by the project. The Pennsylvania deadline to return premium was not found', design=True, state='PA', refund_deadline_business_days='30', note='Test value for case W3')
R2('audit_clock', 'Test value set by the project. The North Carolina deadline to return premium was not found', design=True, state='NC', refund_deadline_business_days='45', note='Test value for case W16')
# audit type
R2('audit_type_rules', 'Fla. Admin. Code 69O-189.003', state='FL', physical_threshold='10000', class_rule='All new construction business')
R2('audit_type_rules', 'WCIRB USRP Part 3 Section VI Rule 4', state='CA', physical_threshold='10500', class_rule='C-39 roofing contractors')
R2('audit_type_rules', 'NYCIRB R.C. 2482 and 2617', state='NY', physical_threshold='10000', waiver_threshold='1500')
# telecommuters
R2('telecommuter_rules', 'NCCI Basic Manual Rule 1-B-2-a and Item B-1451. Premium audit primer Section 5', state='ALL', rule_id='more_than_half_time_clerical_at_home', value='true')
R2('telecommuter_rules', 'NCCI Basic Manual Rule 1-B-2-a', state='ALL', rule_id='not_where_basic_class_includes_clerical', value='true')
TXO = "Texas Commissioner of Insurance Order No. 2026-9844, 18 March 2026, approving NCCI Item B-1451: the changes apply to new and renewal policies effective on or after 12:01 a.m. on 1 July 2026"
R2('telecommuter_rules', TXO + '. Code 8871 is established in Texas for clerical telecommuter employees', actual=True, prov='public_fact', state='TX', rule_id='applies', value='true', effective_date='2026-07-01')
R2('telecommuter_rules', TXO + '. Finding of fact 2: the employee telecommutes at least 50 percent of the time. Before that date a remote clerical employee in Texas is rated under code 8810', actual=True, prov='public_fact', state='TX', rule_id='minimum_telecommute_share_percent', value='50', effective_date='2026-07-01')
R2('telecommuter_rules', 'NCRB Circular C-25-9 and WCRB Circular 3267, as cited in the release 2 specification', actual=True, state='WI', rule_id='applies', value='true', effective_date='2026-07-01')
# waiver of subrogation: the North Carolina charge is uniform for every carrier, so every carrier that writes North Carolina uses it
NCW = 'North Carolina Rate Bureau Circular C-06-13, 31 May 2006: uniform premium charge for endorsement WC 00 03 13, effective 1 September 2006'
R2('waiver_of_subrogation', NCW + '. A blanket waiver is 2 percent of total manual premium, at least 100 dollars a policy', actual=True, prov='public_fact', carrier='Allegheny Atlantic Insurance Company', state='NC', type='blanket', percent='2', minimum='100', effective_date='2006-09-01')
R2('waiver_of_subrogation', NCW + '. A specific waiver is 5 percent of the applicable manual premium, at least 100 dollars a waiver', actual=True, prov='public_fact', carrier='Allegheny Atlantic Insurance Company', state='NC', type='specific', percent='5', minimum='100', effective_date='2006-09-01')
FLW = 'Test value set by the project for case W12. The Florida charge was not found in a source that could be read. It is set to the uniform North Carolina charge (Circular C-06-13). Replace it with the carrier filing'
R2('waiver_of_subrogation', FLW, design=True, carrier='Peachstate Mutual Insurance Company', state='FL', type='blanket', percent='2', minimum='100')
R2('waiver_of_subrogation', FLW, design=True, carrier='Peachstate Mutual Insurance Company', state='FL', type='specific', percent='5', minimum='100')
# employers liability increased limits, Table 1 of Appendix C, as filed in NCCI Item B-1425
B1425 = 'NCCI Item B-1425, Exhibit 3, Appendix C Table 1, as published in North Carolina Rate Bureau Circular C-12-4. The table was filed in 2011 for policies from 1 January 2013. Applied to the total manual premium'
ILF = [('100000/500000/100000', '0', None), ('500000/500000/500000', '0.008', '75'), ('1000000/1000000/1000000', '0.011', '120')]
SET_A = ['AK', 'AR', 'AZ', 'CO', 'CT', 'DC', 'GA', 'HI', 'IA', 'ID', 'IN', 'KS', 'KY', 'MD', 'ME', 'MO', 'MS', 'MT', 'NC', 'NH', 'NM', 'NV', 'RI', 'SC', 'SD', 'UT', 'VA', 'VT']
for st in SET_A:
    for lim, fac, mn in ILF: R2('el_increased_limits', B1425, actual=True, state=st, limits=lim, factor=fac, minimum_premium=(mn or '') if st != 'HI' else '', effective_date='2013-01-01')
ILX = 'Test value set by the project for cases W15 and W21. NCCI sets a state exception to Table 1 for Louisiana and Oregon, and the exception table was not found. The national Table 1 value of Item B-1425 is used in its place'
for st in ('LA', 'OR'):
    for lim, fac, mn in ILF: R2('el_increased_limits', ILX, design=True, state=st, limits=lim, factor=fac, minimum_premium=mn or '')
# state exceptions to payroll, research item A10 of the report of 29 November 2026
A10 = 'Research report of 29 November 2026, item A10, from Cal Audits training material. A secondary source: the report says to confirm each against the current state pages'
for st, rid, v, cond in [('OR', 'bonus_included', 'conditional', 'Unanticipated bonuses are excluded'), ('TN', 'bonus_included', 'conditional', 'Bonuses are included only if paid in place of wages and set out in the wage contract'),
                         ('FL', 'profit_sharing_included', 'false', 'Voluntary profit sharing is excluded'), ('LA', 'profit_sharing_included', 'false', 'Voluntary profit sharing is excluded'), ('OR', 'profit_sharing_included', 'false', 'Voluntary profit sharing is excluded'),
                         ('AZ', 'store_certificate_included', 'false', 'Meals and lodging are excluded'),
                         ('CA', 'store_certificate_included', 'conditional', 'Meals and lodging are excluded unless given in place of wages or required by the class wording'),
                         ('MT', 'store_certificate_included', 'conditional', 'The state sets minimum values for meals and lodging. The values are not loaded'), ('NV', 'store_certificate_included', 'conditional', 'The state sets minimum values for meals and lodging. The values are not loaded'),
                         ('NJ', 'store_certificate_included', 'conditional', 'The state sets minimum values for meals and lodging. The values are not loaded'), ('WI', 'store_certificate_included', 'conditional', 'The state sets minimum values for meals and lodging. The values are not loaded'),
                         ('KS', 'holiday_vacation_sick_included', 'conditional', 'The state has exceptions on holiday and vacation pay. The exceptions are not loaded'), ('SD', 'holiday_vacation_sick_included', 'conditional', 'The state has exceptions on holiday and vacation pay. The exceptions are not loaded'),
                         ('KY', 'tool_allowance_included', 'conditional', 'Chain-saw allowances in logging are excluded'), ('ME', 'tool_allowance_included', 'conditional', 'Chain-saw allowances in logging are excluded')]:
    R2('payroll_rules', A10, state=st, rule_id=rid, value=v, condition=cond, rule_ref='State exception')
# Texas and Wisconsin adopt code 8871 on 1 July 2026. Before that date a clerical telecommuter stays in 8810
for st in ('TX', 'WI'): R2('telecommuter_rules', 'Code 8871 is not yet adopted in this state before 1 July 2026. A clerical telecommuter is rated under code 8810', actual=True, prov='public_fact' if st == 'TX' else 'approximation', state=st, rule_id='applies', value='false', effective_date='2024-01-01', expiration_date='2026-06-30')
# gl gross sales items: research item D1 of the report of 29 November 2026 (ISO Rule 24, through the Cal Audits guide and the Patriot audit guide, which are secondary sources)
D1 = 'Research report of 29 November 2026, item D1: ISO Rule 24 as summarised by the Cal Audits guide and the Patriot audit guide, secondary sources. To confirm against the ISO manual'
for it, inc, base in [('Total charged for goods, operations performed, product rentals, and dues or fees, by the named insured, its concessionaires and anyone trading under its name', 'true', 'all'),
                      ('Foreign exchange discounts', 'true', 'all'), ('Freight allowances to customers', 'true', 'all'), ('Total sales of consigned goods and warehouse receipts', 'true', 'all'), ('Trade or cash discounts', 'true', 'all'), ('Bad debts', 'true', 'all'),
                      ('Repossessed installment sales, the amount actually collected', 'true', 'all'), ('Shipping and handling charges', 'true', 'all'), ('Intercompany sales between named insureds', 'true', 'all'), ('Goods moved to the insureds own store, at wholesale value', 'true', 'all'),
                      ('Sales and excise taxes collected and remitted', 'false', 'all'), ('Credits for returns and repossessions, and allowances for damaged goods', 'false', 'all'), ('Finance charges shown separately', 'false', 'all'),
                      ('Freight billed separately', 'false', 'all'), ('Royalties that are not product sales', 'false', 'all'), ('Rental receipts', 'false', 'products_completed_operations')]:
    R2('gl_sales_items', D1 if it not in ('Intercompany sales between named insureds', 'Goods moved to the insureds own store, at wholesale value') else 'Release 2 specification work package 5, rule gl_gross_sales: intercompany sales are included unless an endorsement removes them, and goods moved to the insureds own store count at wholesale value', state='ALL', item=it, include=inc, base=base)
# classification
R2('classification_rules', 'NCCI Basic Manual Rule 1-E', state='ALL', rule_id='miscellaneous_employees_take_governing_class', value='true')
R2('classification_rules', 'NCCI Basic Manual Rule 1-F-5 as published by the North Carolina Rate Bureau', state='NC', rule_id='classification_request_months_after_term', value='12')
R2('classification_rules', 'NCCI Basic Manual Rule 1-F-5. Premium audit coverage matrix of 29 November 2026, row C25: applications within the term or 12 months after', state='ALL', rule_id='classification_request_months_after_term', value='12')
R2('classification_rules', 'NCCI Basic Manual Rule 1-F-5. Premium audit coverage matrix of 29 November 2026, row C25: audit or re-audit within three years after the policy ends', state='ALL', rule_id='reaudit_lookback_years', value='3')
R2('classification_rules', 'Release 2 specification work package 5: a second basic classification is allowed only when all three conditions of Rule 1-D-3 hold', state='ALL', rule_id='second_basic_class_conditions', value='3')
R2('classification_rules', 'Release 2 specification work package 5: Delaware is treated as a Pennsylvania variant', state='DE', rule_id='bureau_variant_of', value='PA')
R2('classification_rules', 'Test value set by the project for case W12. The states where interchange of labor applies to all business were not found, so every state uses the construction, erection and stevedoring scope. Replace it with the state list', design=True, state='ALL', rule_id='interchange_of_labor_scope', value='construction_erection_stevedoring')
for st_, cc_, k_, v_ in [('ALL', '5551', 'supplemental', '0.02'), ('ALL', '8292', 'specific', '0.05')]:
    R2('disease_loadings', 'Test value set by the project for the unit tests of the rule DISEASE-LOADING. The disease loadings by class were not found. Replace them with the bureau tables', design=True, state=st_, class_code=cc_, kind=k_, loading=v_)
CC = lambda **k: R2('classification_correction', 'NCCI Basic Manual Rule 1-F, as published by the North Carolina Rate Bureau. Premium audit primer Section 5', **k)
CC(state='ALL', direction='lowers_premium', window='any_time', applies_from='inception', note='A correction that lowers premium applies from inception')
CC(state='ALL', direction='raises_premium', window='first_120_days', applies_from='inception', from_day='0', to_days_before_expiration='', note='Found in the first 120 days of the term')
CC(state='ALL', direction='raises_premium', window='after_120_days_until_last_90_days', applies_from='discovery', from_day='121', to_days_before_expiration='90', note='From the date of discovery')
CC(state='ALL', direction='raises_premium', window='last_90_days', applies_from='renewal', to_days_before_expiration='90', note='Only to the renewal policy')
CC(state='ALL', direction='raises_premium', window='any_time', condition='misrepresentation by the insured', applies_from='inception', note='Exception to the limits above')
CC(state='ALL', direction='raises_premium', window='any_time', condition='construction, oil and gas field, employee leasing or labor contracting risk', applies_from='inception', note='Exception to the limits above')
R2('classification_correction', 'NCCI Item B-1438, Florida exhibit', state='FL', direction='raises_premium', window='after_120_days_until_last_90_days', applies_from='endorsement_date', from_day='121', to_days_before_expiration='90', note='The middle period runs from the date the policy is endorsed')
R2('classification_correction', 'WCIRB Bulletin 2017-11', state='CA', direction='raises_premium', window='after_120_days_until_last_90_days', applies_from='discovery', note='Prospective, unless within three months of inception or after notice of review', from_day='121', to_days_before_expiration='90')
R2('classification_correction', 'WCIRB Bulletin 2017-11', state='CA', direction='raises_premium', window='first_three_months', applies_from='inception', from_day='0', note='Within three months of inception')
# cancellation
for reason, note in [('carrier_cancels', 'Pro rata when the carrier cancels'), ('insured_retires_from_business', 'Pro rata when the insured retires from the business'), ('assigned_risk_replaced_in_voluntary_market', 'Pro rata when an assigned risk policy is replaced in the voluntary market'), ('pro_rata_cancellation_endorsement', 'Pro rata when a pro rata cancellation endorsement applies')]:
    R2('cancellation_rules', 'NCCI Basic Manual Rule 3-A revision of 1 January 2013; North Carolina Basic Manual Rule 3-A-3', state='ALL', reason=reason, method='pro_rata')
R2('cancellation_rules', 'NCCI Basic Manual Rule 3-A revision of 1 January 2013; North Carolina Basic Manual Rule 3-A-3', state='ALL', reason='insured_cancels_otherwise', method='short_rate', short_rate_table='state_short_rate_table')
R2('cancellation_rules', 'Alaska Order R95-02', state='AK', reason='insured_cancels_otherwise', method='pro_rata', fee_percent_maximum='7.5')
R2('cancellation_rules', 'California short-rate table, as cited in the release 2 specification', state='CA', reason='insured_cancels_otherwise', method='short_rate', short_rate_table='california_short_rate_table')
R2('cancellation_rules', 'North Carolina Basic Manual Rule 3-A-3', state='NC', reason='carrier_cancels', method='pro_rata', expense_constant_minimum='15.00')
# USL&H
for st, plan, pct, fac, e, src in [('NC', 'assigned_risk', '58', '', '2023-04-01', 'North Carolina assigned risk filing'), ('CT', 'voluntary', '50', '', '2026-01-01', 'Connecticut filing'), ('MI', 'facility', '63', '', '2025-01-01', 'Michigan filing'),
                                   ('AL', 'assigned_risk', '29', '', '2025-03-01', 'Alabama assigned risk filing'), ('NJ', 'voluntary', '50', '', '2025-01-01', 'New Jersey filing'), ('CO', 'voluntary', '', '1.75', '2026-01-01', 'Colorado filing')]:
    R2('uslh_percentages', src + ', as cited in the release 2 specification', actual=True, state=st, plan=plan, percent=pct, factor=fac, effective_date=e)
# expense constant
for rid, v in [('highest_state_expense_constant_applies', 'true'), ('if_any_state_counts', 'true'), ('tie_goes_to_state_with_largest_standard_premium', 'true'), ('unchanged_when_state_added_or_deleted', 'true'), ('full_on_short_term_policy', 'true'), ('short_term_exceptions', 'binder replacement; aligning policy dates')]:
    R2('expense_constant_rules', 'NCCI Basic Manual Rule 3-A-10. Premium audit primer Section 5', state='ALL', rule_id=rid, value=v)
# statistical reporting
for rep_, val, due, basis, note in [('first', '18', '20', 'from_policy_effective_month', 'The first report is valued 18 months after the policy effective month and due by month 20'),
                                    ('subsequent', '12', '2', 'after_previous_valuation', 'Later reports every 12 months, due 2 months after valuation, to the tenth'),
                                    ('fixed_rate_first', '42', '44', 'from_policy_effective_month', 'Three-year fixed-rate policies are first reported at 42 months, due at 44'),
                                    ('no_exposure', '18', '20', 'from_policy_effective_month', 'A policy with no exposure is reported with no exposure records')]:
    R2('statistical_reporting', 'NCCI Statistical Plan as published by the North Carolina Rate Bureau; PCRB, WCIRB and WCRIBMA statistical pages', state='ALL', report=rep_, valuation_months=val, due_months=due, basis=basis, note=note)
R2('statistical_reporting', 'PCRB Statistical Plan Section II', state='PA', report='no_exposure_class_code', valuation_months='18', due_months='20', basis='from_policy_effective_month', note='Class code 1111 for a policy with no exposure')
RP = [('area_mechanical_exclusion_percent', '50', 'percent', 'approximation', 'Research report of 29 November 2026, item D3: the part of a floor used for building maintenance or mechanical equipment is excluded from area only where that use covers 50 percent or more of the floor. A secondary source. To confirm against the ISO manual', 'lic'),
      ('gl_flat_amount_executive_officer', '50000.00', 'USD per year', 'approximation', 'Test value set by the project. GL payroll counts an executive officer at a flat amount, and the amount was not found. Set by the project', 'design'),
      ('gl_flat_amount_partner', '50000.00', 'USD per year', 'approximation', 'Test value set by the project. GL payroll counts a partner at a flat amount, and the amount was not found. Set by the project', 'design'),
      ('gl_flat_amount_sole_proprietor', '50000.00', 'USD per year', 'approximation', 'Test value set by the project. GL payroll counts a sole proprietor at a flat amount, and the amount was not found. Set by the project', 'design'),
      ('federal_form_difference_floor', '1000.00', 'USD', 'approximation', 'Audited payroll may differ from Form 940 or 943 by up to the larger of this amount and the percentage below before an auditor reviews it. Set by the project', 'design'),
      ('federal_form_difference_percent', '2', 'percent', 'approximation', 'See federal_form_difference_floor. Set by the project', 'design'),
      ('vehicle_contract_payroll_divisor', '3', 'divisor', 'approximation', 'Release 2 specification work package 5, rule vehicles_under_contract: one third of the contract price, with fuel and maintenance added, counts as drivers payroll. To confirm against the licensed manual', 'lic'),
      ('finding_rounding_floor', '1.00', 'USD', 'approximation', 'Exposure differences below this amount come from dividing salaries across pay dates and raise no finding. Set by the project', 'design'),
      ('federal_minimum_wage', '7.25', 'USD per hour', 'approximation', 'Fair Labor Standards Act, 29 U.S.C. 206(a)(1)(C), in force since 24 July 2009. To confirm by reading the statute text', 'fact'),
      ('overtime_premium_divisor', '3', 'divisor', 'approximation', 'The premium part of overtime paid at time and a half is one third of the overtime pay. NCCI Basic Manual Rule 2-C, as described in the premium audit primer Section 2.2. To confirm against the licensed manual', 'lic'),
      ('weeks_per_year', '52.142857', 'weeks', 'approximation', 'A year of 365 days divided by 7. Used to turn annual officer limits into limits for the weeks served. Set by the project', 'design'),
      ('monthly_report_difference_floor', '1000.00', 'USD', 'approximation', 'A monthly report differs from the register by more than the larger of this amount and the percentage below. Set by the project', 'design'),
      ('monthly_report_difference_percent', '2', 'percent', 'approximation', 'See monthly_report_difference_floor. Set by the project', 'design'),
      ('default_tolerance', '500.00', 'USD', 'approximation', 'The tolerance for no material change when the carrier gives none. The primer, Section 14 item 4, says the tolerance is a carrier setting. Set by the project', 'design'),
      ('gl_rate_rounding_places', '3', 'decimal places', 'approximation', 'The carrier general liability rate is rounded to three places. Set by the project', 'design')]
for rid, v, u, prov, src, kind in RP:
    add('rule_parameters', state='ALL', rule_id=rid, value=v, unit=u, effective_date='2024-01-01', effective_date_basis='coverage_start', provenance=prov, source_ref=src)
# ---- write
def convert(t, r):
    """A row in the release 2 parameter table standard: effective_from, effective_to, source and verified, percentages as percentages."""
    o = dict(r); lic = T[t][5]
    o['effective_from'] = o.pop('effective_date', '') or COVERAGE_START; o['effective_to'] = o.pop('expiration_date', '')
    src = o.pop('source_ref', '') or (lic if lic != 'None' else 'Reference pack build'); prov = o.pop('provenance', 'public_fact'); conf = o.pop('confirm', 'false')
    o['source'] = src
    design = o.pop('design', 'false') == 'true'
    o['verified'] = 'design_decision' if design or src in ('Case carrier filing',) or t == 'date_rules' or (t == 'rule_parameters' and src.endswith('Set by the project')) else 'public_fact' if (prov == 'public_fact' and conf == 'false') else 'needs_licensed_confirmation'
    o.setdefault('state', 'ALL'); o.setdefault('effective_date_basis', 'coverage_start')
    pct = lambda v: format((D(v) * 100).normalize(), 'f') if v not in ('', None) else v
    for (tt, c) in PERCENT:
        if tt == t and c in o: o[c] = pct(o[c])
    for (tt, item) in PERCENT_ITEMS:
        if tt == t and o.get('item') == item: o['value'] = pct(o['value']); o['unit'] = 'percent'
    return o
for t, rows in ROWS.items():
    cols = [c['name'] for c in json.load(open(os.path.join(P, 'data', 'schemas', f'{t}.json')))['columns']]
    with open(os.path.join(P, 'data', f'{t}.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow({k: convert(t, r).get(k, '') for k in cols}) for r in rows]
print({t: len(r) for t, r in ROWS.items()})
# the build removes the data and metadata folders, so the companion files are written again at once
import subprocess as _sp; _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'table_docs.py')], check=True, stdout=_sp.DEVNULL)
