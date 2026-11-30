"""The closed list of record types, with each type's primary classification label.

Labels, payloads and results all use these names. Old names map onto them through ALIASES,
so earlier case definitions keep working. The workbook's Document Types sheet holds the same list.
"""

# record type: (description, primary classification label)
DOC_TYPES = {
    'wc_information_page': ("Workers' compensation information page", 'Policy schedule'),
    'gl_declarations': ('General liability declarations', 'Policy schedule'),
    'endorsement': ('Policy endorsement', 'Policy document'),
    'cancellation_notice': ('Notice of cancellation from an insurer', 'Policy document'),
    'audit_request': ("The carrier's request for audit records", 'Policy document'),
    'premium_estimate': ("An agent's or carrier's premium estimate or rating worksheet", 'Policy document'),
    'prior_audit_report': ('Prior audit report', 'Policy document'),
    'audit_activity_log': ("The audit department's log of requests and contacts", 'Correspondence'),
    'voluntary_audit_form': ('Self-audit form or worksheet completed by the insured', 'Insured payroll report'),
    'payroll_register': ('Payroll register, payroll service report, check-date journal or pay rate list', 'Payroll record'),
    'time_and_overtime_record': ('Time, task or overtime record', 'Operations record'),
    'tip_report': ('Tip report: Form 8027, a tip credit report or a payroll tip report', 'Federal payroll tax form'),
    'irs_941': ('Form 941 quarterly federal payroll tax return', 'Federal payroll tax form'),
    'irs_941x': ('Form 941-X adjusted quarterly return', 'Federal payroll tax form'),
    'irs_940': ('Form 940 annual federal unemployment return', 'Federal payroll tax form'),
    'irs_w2': ('Form W-2', 'Federal payroll tax form'),
    'irs_w3': ('Form W-3', 'Federal payroll tax form'),
    'irs_1096': ('Form 1096', 'Form 1099 or W-9'),
    'irs_1099_nec': ('Form 1099-NEC', 'Form 1099 or W-9'),
    'irs_1099_misc': ('Form 1099-MISC', 'Form 1099 or W-9'),
    'irs_w9': ('Form W-9', 'Form 1099 or W-9'),
    'state_ui_wage_report': ('State unemployment wage report', 'State wage report'),
    'state_fund_report': ('Quarterly report to a state workers compensation fund: hours or payroll by risk class', 'State wage report'),
    'tax_return_business': ('Business income tax return: 1120, 1120-S, 1065 or Schedule C', 'Tax return'),
    'sales_record': ('Sales journal, register sales summary or sales tax return', 'Tax return'),
    'financial_statement': ('Financial statement', 'Accounting record'),
    'general_ledger': ('General ledger, trial balance or vendor detail', 'Accounting record'),
    'job_cost_report': ('Job cost report or job cost export', 'Accounting record'),
    'bank_statement': ('Bank statement', 'Accounting record'),
    'subcontract_agreement': ('Subcontract agreement', 'Agreement'),
    'staffing_invoice': ('Staffing firm invoice, statement or agreement', 'Invoice or statement'),
    'service_agreement': ('Service or facility use agreement', 'Agreement'),
    'independent_contractor_agreement': ('Independent contractor or contract driver agreement', 'Agreement'),
    'apprentice_agreement': ('State apprentice agreement', 'Agreement'),
    'lease_agreement': ('Lease of premises', 'Agreement'),
    'subcontractor_invoice': ('Subcontractor invoice', 'Invoice or statement'),
    'supplier_invoice': ('Supplier invoice', 'Invoice or statement'),
    'settlement_statement': ("A contract driver's settlement statement", 'Invoice or statement'),
    'certificate_of_insurance': ('Certificate of insurance', 'Certificate of insurance'),
    'coverage_exemption': ('State coverage exemption certificate', 'Public registry record'),
    'officer_record': ('Officer list, minutes, corporate filing or election form', 'Officer record'),
    'business_registration': ('State business registration or annual report', 'Public registry record'),
    'license_record': ("A state contractor's licence record", 'Public registry record'),
    'business_license': ('City or county business licence', 'Public registry record'),
    'carrier_registration': ('Federal motor carrier registration', 'Public registry record'),
    'job_description': ('Job description or organization chart', 'Operations record'),
    'jobsite_records': ('Job list, project list or dispatch summary', 'Operations record'),
    'travel_records': ('Mileage or travel log', 'Operations record'),
    'fuel_tax_return': ('Quarterly fuel tax return', 'Operations record'),
    'certified_payroll': ('Certified payroll for prevailing wage work', 'Payroll record'),
    'first_report_of_injury': ('First report of injury', 'Claim document'),
    'correspondence': ('Letter or email from the insured, an agent or another party', 'Correspondence'),
    'return_receipt': ('Certified mail return receipt', 'Correspondence'),
    'portal_entry': ('Answers typed into the audit portal', 'Correspondence'),
    'blank_page': ('A blank page in a scanned bundle', 'Cannot be classified'),
    'other': ('A record that fits no other type', 'Other'),
}

ALIASES = {'policy_information_page': 'wc_information_page', 'time_records': 'time_and_overtime_record',
           'payroll_report': 'payroll_register', 'sales_tax_return': 'sales_record'}


def canonical(name):
    """The record type for a name, old or current. An unknown name raises, so no type slips past the list."""
    t = ALIASES.get(name, name)
    if t not in DOC_TYPES:
        raise ValueError(f'record type {name!r} is not on the closed list')
    return t
