"""Answer-key rules for the audit process: the audit period, deadlines, notices, audit type, reports and the structure of the policy (release 2, work package 5, batch D).

The conventions are those of rules_payroll.py. These rules write their conclusions to named entries of ctx.acc, in the form of the result 0.3 fields they feed
(audit_period, collectability, noncompliance, audit_type_check, statistical_report, cancellation), and to ctx.acc['dq'] for data quality issues. A rule never guesses:
where a table has no row or a fact is missing, an auditor decides. No number or window is typed here.
"""
import re, datetime as dt
from decimal import Decimal as D
from money import m
from rules import rule
from rules_payroll import _row, _adjust, _review, _d
from rules_class import _add_months


def _date(v): return dt.date.fromisoformat(str(v))
def _param(params, table, **keys): return params.one(table, **keys)['value']


def _business_days(start, n):
    d, left = start, n
    while left:
        d += dt.timedelta(days=1)
        if d.weekday() < 5: left -= 1
    return d


@rule('AUDIT-PERIOD')
def audit_period(ctx, inputs, params):
    """Uses the audit period when it starts and ends within the tolerance of the policy period. Otherwise uses the policy period and raises a data quality issue."""
    p = inputs['period']; tol = int(_d(_param(params, 'date_rules', rule_id='audit_period_tolerance_days')))
    ps, pe, af, at = _date(p['policy_start']), _date(p['policy_end']), _date(p['audit_from']), _date(p['audit_to'])
    near = abs((af - ps).days) <= tol and abs((at - pe).days) <= tol
    use = (af, at) if near else (ps, pe)
    ctx.acc['audit_period'] = {'from': use[0].isoformat(), 'to': use[1].isoformat()}
    if not near:
        ctx.acc.setdefault('dq', []).append({'issue_id': 'DQ-AUDIT-PERIOD', 'rule': 2, 'kind': 'conflicting', 'documents': list(p.get('documents', [])), 'fields': ['policy.audit_period'],
            'description': f'The audit period {af} to {at} is more than {tol} days from the policy period {ps} to {pe}, so the policy period is used', 'resolution': 'corrected_value', 'affects_premium': True})
    return {'from': use[0].isoformat(), 'to': use[1].isoformat(), 'used': 'audit' if near else 'policy'}


@rule('ZERO-EXPOSURE')
def zero_exposure(ctx, inputs, params):
    """When every class has no exposure, the outcome is complete_zero_exposure, the minimum premium applies and the reason is recorded."""
    cl = inputs['classes']
    if not cl or any(_d(c['exposure']) != 0 for c in cl): return {}
    st = cl[0]['state']
    if not params.lookup('premium_algorithm', state=st, step_id='minimum_premium'): _review(ctx, 'ZERO-EXPOSURE', st, f'The rating algorithm of {st} has no minimum premium step'); return {}
    ctx.acc['outcome_override'] = {'code': 'complete_zero_exposure', 'reason': 'Every class has no exposure, so the minimum premium applies'}
    ctx.vars['code'] = 'complete_zero_exposure'      # the outcome of the audit, in place of the one the decision table gave
    return {'outcome': 'complete_zero_exposure', 'minimum_premium_applies': True}


@rule('ADD-CLASS-OR-STATE-AT-AUDIT')
def add_class_or_state_at_audit(ctx, inputs, params):
    """Allows a new class when the operations support it, and a new state when it is in Item 3C. Otherwise the finding is held for an auditor."""
    allowed = held = 0
    for a in inputs['additions']:
        ok = bool(a.get('operations_support')) if a['kind'] == 'class' else bool(a.get('in_item_3c'))
        label = a.get('class_code') if a['kind'] == 'class' else a['state']
        if ok: allowed += 1; ctx.acc.setdefault('additions', []).append({'kind': a['kind'], 'state': a['state'], 'class_code': a.get('class_code')})
        else:
            held += 1; ctx.acc.setdefault('held_additions', []).append({'kind': a['kind'], 'state': a['state'], 'class_code': a.get('class_code')})
            _review(ctx, 'ADD-CLASS-OR-STATE-AT-AUDIT', f"{a['kind']}-{a['state']}-{label}", f"The {a['kind']} {label} was found at audit and is " + ('not supported by the operations' if a['kind'] == 'class' else 'not in Item 3C') + ', so the finding is held')
    return {'allowed': allowed, 'held': held}


@rule('VERIFICATION-940-943')
def verification_940_943(ctx, inputs, params):
    """Reconciles the audited annual payroll to Form 940, and farm payroll to Form 943. A difference above the larger of the floor and the percentage goes to an auditor."""
    floor, pct = _d(_param(params, 'rule_parameters', rule_id='federal_form_difference_floor')), _d(_param(params, 'rule_parameters', rule_id='federal_form_difference_percent')); over = 0
    for v in inputs['verifications']:
        diff = _d(v['audited_payroll']) - _d(v['form_total']); tol = max(floor, _d(v['form_total']) * pct / 100); ok = abs(diff) <= tol; over += 0 if ok else 1
        ctx.acc.setdefault('reconciliations', []).append({'form': v['form'], 'difference': m(diff), 'tolerance': m(tol), 'within': ok})
        if not ok: _review(ctx, 'VERIFICATION-940-943', f"{v['form']}-{v.get('year', 'year')}", f"Audited payroll differs from Form {v['form']} by {m(diff)}, more than the tolerance of {m(tol)}")
    return {'over_tolerance': over}


@rule('LONG-TERM-POLICY-UNITS')
def long_term_policy_units(ctx, inputs, params):
    """Splits a policy longer than the threshold into 12-month units, each rated as its own policy. A three-year fixed-rate policy keeps its inception rates. An NCCI policy from the cut-off date has no anniversary rating date."""
    p = inputs['policy']; start, end = _date(p['start']), _date(p['end']); days = (end - start).days
    threshold = int(_d(_param(params, 'date_rules', rule_id='long_term_policy_threshold_days'))); cut = _date(_param(params, 'date_rules', rule_id='no_anniversary_rating_date_from'))
    if days <= threshold: return {'units': 1}
    units, s = [], start
    while s < end:
        e = min(_add_months(s, 12), end); units.append({'from': s.isoformat(), 'to': e.isoformat(), 'rates_as_of': start.isoformat() if p.get('fixed_rate') else s.isoformat()}); s = e
    ctx.acc['policy_units'] = units
    return {'units': len(units), 'anniversary_rating_date': None if start >= cut else start.isoformat(), 'inception_rates': bool(p.get('fixed_rate'))}


@rule('NONCOMPLIANCE-BY-STATE')
def noncompliance_by_state(ctx, inputs, params):
    """Prices the audit noncompliance charge by the state method of the table: a multiple of estimated premium, a multiple of estimated payroll, or the cost of the audit.
    The charge applies only when the endorsement was attached at inception and the carrier asked for the records the number of times the table requires."""
    n = inputs['noncompliance']; st = n['state']; row = _row(params, 'noncompliance', st)
    if not row: _review(ctx, 'NONCOMPLIANCE-BY-STATE', st, f'No noncompliance rule is loaded for {st}'); return {}
    met = bool(n.get('endorsement_at_inception')) and int(n.get('attempts', 0)) >= int(row['attempts_required'] or 0)
    base = {'multiple_of_premium': n.get('estimated_premium'), 'multiple_of_payroll': n.get('estimated_payroll'), 'audit_cost': n.get('audit_cost')}[row['method']]
    if base is None: _review(ctx, 'NONCOMPLIANCE-BY-STATE', f"{st}-{row['method']}", f"The {row['method'].replace('_', ' ')} basis of the charge in {st} was not given"); return {}
    amt = m(_d(base) * (row['factor'] if row['factor'] else 1)) if met else D(0)
    ctx.acc['noncompliance'] = {'state': st, 'method': row['method'], 'factor': row['factor'], 'amount': amt, 'conditions_met': met}
    return {'amount': amt, 'method': row['method'], 'conditions_met': met}


@rule('AUDIT-CLOCK')
def audit_clock(ctx, inputs, params):
    """Sets the audit and notice deadlines from the state table and says whether the additional premium is collectable. A late audit or a late notice makes it refund only. An audit after the look-back limit is not collectable."""
    c = inputs['clock']; st = c['state']; rows = params.lookup('audit_clock', state=st)
    row = next((r for r in rows if c.get('assigned_risk') and r['condition'] == 'assigned_risk'), None) or next((r for r in rows if not r['condition']), None)
    out = {'state': st, 'audit_deadline': None, 'completed_on_time': None, 'notice_deadline': None, 'notice_given': None, 'lookback_limit': None, 'collectable': 'yes', 'reason': 'No deadline of the state applies'}
    if row:
        end, done = _date(c['policy_end']), _date(c['audit_completed_on']); why = []
        if row['audit_deadline_days']:
            due = end + dt.timedelta(days=int(row['audit_deadline_days'])); out.update(audit_deadline=due.isoformat(), completed_on_time=done <= due)
            if done > due: out['collectable'] = 'refund_only'; why.append(f'The audit was completed after {due}')
        if row['notice_deadline_days']:
            due = done + dt.timedelta(days=int(row['notice_deadline_days'])); given = _date(c['notice_given_on']) if c.get('notice_given_on') else None
            out.update(notice_deadline=due.isoformat(), notice_given=bool(given and given <= due))
            if not out['notice_given']: out['collectable'] = 'refund_only'; why.append(f'The notice of additional premium was not given by {due}')
        if row['lookback_years']:
            lim = _add_months(end, 12 * int(row['lookback_years'])); out['lookback_limit'] = lim.isoformat()
            if done > lim: out['collectable'] = 'no'; why.append(f'The audit was completed after the look-back limit of {lim}')
        out['reason'] = '; '.join(why) or 'The audit and notice were on time'
    ctx.acc['collectability'] = out
    return {'collectable': out['collectable']}


@rule('AUDIT-TYPE-CHECK')
def audit_type_check(ctx, inputs, params):
    """Compares the audit type performed with the type the state requires: physical at or above the premium threshold or for the class the state names, waivable at or below the waiver threshold, mail or physical otherwise."""
    a = inputs['audit']; st = a['state']; row = _row(params, 'audit_type_rules', st)
    if not row: _review(ctx, 'AUDIT-TYPE-CHECK', st, f'No audit type rule is loaded for {st}'); return {}
    prem = _d(a['estimated_premium']); flags = set(a.get('class_flags', [])); cr = (row['class_rule'] or '').lower()
    class_hit = ('new construction' in cr and 'new_construction' in flags) or ('roofing' in cr and 'roofing' in flags)
    if row['physical_threshold'] is not None and (prem >= row['physical_threshold'] or class_hit): required, why = 'physical', 'Premium at or above the state threshold or a class the state names'
    elif row['waiver_threshold'] is not None and prem <= row['waiver_threshold']: required, why = 'waivable', 'Premium at or below the waiver threshold'
    else: required, why = 'mail_or_physical', 'Below the physical audit threshold'
    performed = a['performed']; ok = performed == 'physical' or required != 'physical'
    ctx.acc['audit_type_check'] = {'required': required, 'performed': performed, 'compliant': ok, 'reason': why}
    return {'required': required, 'compliant': ok}


@rule('RETURN-PREMIUM-TIMING')
def return_premium_timing(ctx, inputs, params):
    """Sets the deadline to return unearned premium from the state table, in business days after the audit is completed."""
    r = inputs['refund']; st = r['state']; rows = [x for x in params.lookup('audit_clock', state=st) if x['refund_deadline_business_days']]
    if not rows: _review(ctx, 'RETURN-PREMIUM-TIMING', st, f'No deadline to return premium is loaded for {st}'); return {}
    due = _business_days(_date(r['audit_completed_on']), int(rows[0]['refund_deadline_business_days']))
    return {'refund_deadline': due.isoformat(), 'business_days': int(rows[0]['refund_deadline_business_days'])}


@rule('CANCELLATION-METHOD')
def cancellation_method(ctx, inputs, params):
    """Chooses pro rata or short rate by the reason for the cancellation and the endorsements, and gives the state short-rate table, expense constant minimum and fee limit. A short-rate table is named but not loaded, so a short-rate cancellation goes to an auditor."""
    c = inputs['cancellation']; st = c['state']
    reason = ('carrier_cancels' if c['cancelled_by'] == 'carrier' else 'pro_rata_cancellation_endorsement' if c.get('pro_rata_endorsement') else
              {'retires_from_business': 'insured_retires_from_business', 'assigned_risk_replaced': 'assigned_risk_replaced_in_voluntary_market'}.get(c.get('reason'), 'insured_cancels_otherwise'))
    rows = [r for r in params.lookup('cancellation_rules', state=st) if r['reason'] == reason] or [r for r in params.lookup('cancellation_rules', state='ALL') if r['reason'] == reason]
    if not rows: _review(ctx, 'CANCELLATION-METHOD', f'{st}-{reason}', f'No cancellation rule is loaded for {reason.replace("_", " ")} in {st}'); return {}
    r = rows[0]
    ctx.acc['cancellation'] = {'state': st, 'reason': reason, 'method': r['method'], 'short_rate_table': r['short_rate_table'], 'expense_constant_minimum': r['expense_constant_minimum'], 'fee_percent_maximum': r['fee_percent_maximum']}
    if r['method'] == 'short_rate': _review(ctx, 'CANCELLATION-METHOD', f"{st}-short-rate", f"The short-rate table {r['short_rate_table']} is not loaded, so the return premium of the cancellation cannot be priced")
    return {'method': r['method'], 'reason': reason}


@rule('STATISTICAL-REPORT')
def statistical_report(ctx, inputs, params):
    """Produces the first unit statistical report from the audited result: the exposure records by state and class, the valuation and due dates, and a no-exposure report where there is no exposure.
    A three-year fixed-rate policy is first reported later. The dates count months from the month the policy takes effect."""
    s = inputs['report']; st = s['state']; level = 'no_exposure' if s.get('no_exposure') else 'fixed_rate_first' if s.get('fixed_rate') else 'first'
    rows = [r for r in params.lookup('statistical_reporting', state=st) + params.lookup('statistical_reporting', state='ALL') if r['report'] == level]
    if not rows: _review(ctx, 'STATISTICAL-REPORT', f'{st}-{level}', f'No statistical report timing is loaded for {level} in {st}'); return {}
    start = _date(s['policy_start']).replace(day=1); r = rows[0]
    recs = [{'state': c['state'], 'class_code': c['class_code'], 'exposure': float(c['exposure']), **({'rate': float(c['rate'])} if c.get('rate') is not None else {}), **({'premium': float(c['premium'])} if c.get('premium') is not None else {}),
             **({'statistical_code': c['statistical_code']} if c.get('statistical_code') else {})} for c in s.get('classes', [])]
    if level == 'no_exposure':
        special = [x for x in params.lookup('statistical_reporting', state=st) if x['report'] == 'no_exposure_class_code']
        code = re.search(r'Class code (\d+)', special[0]['note'] or '') if special else None
        recs = [{'state': st, 'class_code': code[1], 'exposure': 0.0}] if code else []
    ctx.acc['statistical_report'] = {'report_level': level, 'valuation_date': _add_months(start, r['valuation_months']).isoformat(), 'due_date': _add_months(start, r['due_months']).isoformat(), 'exposure_records': recs, 'no_exposure': level == 'no_exposure',
                                     **({'correction_type': s['correction_type']} if s.get('correction_type') else {})}
    return {'level': level, 'records': len(recs)}


@rule('WRAP-UP-CARVE-OUT')
def wrap_up_carve_out(ctx, inputs, params):
    """Removes the payroll and subcontract cost of an enrolled project, only where the certificate covers the period and the insured has the project payroll records. Otherwise they stay in."""
    removed = D(0)
    for j in inputs['jobsites']:
        w = j.get('wrap_up')
        if not w: continue
        ps, pe = _date(j['period_start']), _date(j['period_end'])
        covered = bool(w.get('certificate')) and _date(w['enrolled_from']) <= ps and _date(w['enrolled_to']) >= pe
        if covered and j.get('project_payroll_records'):
            for kind, amt in (('payroll', j.get('payroll')), ('subcontract_cost', j.get('subcontract_cost'))):
                if amt is not None and _d(amt): removed += _d(amt); _adjust(ctx, 'WRAP-UP-CARVE-OUT', j['state'], j.get('class_code'), -m(_d(amt)), f"Enrolled in the {w['program'].upper()} of {j.get('name', 'the project')}: {kind.replace('_', ' ')} removed")
        else: ctx.acc.setdefault('wrap_up_included', []).append({'jobsite_id': j.get('jobsite_id'), 'reason': 'No certificate for the period' if not covered else 'No project payroll records'})
    return {'removed': m(removed)}


@rule('VEHICLES-UNDER-CONTRACT')
def vehicles_under_contract(ctx, inputs, params):
    """Counts the contract price plus fuel and maintenance, divided by the divisor, as drivers' payroll when the owner shows no coverage and payroll cannot be obtained."""
    div = _d(_param(params, 'rule_parameters', rule_id='vehicle_contract_payroll_divisor')); added = D(0)
    for v in inputs['vehicles']:
        if v.get('coverage_evidence') or v.get('payroll_available'): continue
        amt = m((_d(v['contract_price']) + _d(v.get('fuel_maintenance', 0))) / div); added += amt
        _adjust(ctx, 'VEHICLES-UNDER-CONTRACT', v['state'], v.get('class_code'), amt, f"Drivers' payroll of {v.get('vendor', 'a contract vehicle')} with no coverage shown")
    return {'added': m(added)}


@rule('PEO-POLICY-MODEL')
def peo_policy_model(ctx, inputs, params):
    """Audits at the client level when the PEO and its clients hold multiple coordinated policies, or multiple PEO policies. A master policy is audited at the PEO level, and the specification does not say how its payroll is allocated to clients, so it goes to an auditor."""
    levels = {}
    for f in inputs['firms']:
        model = f['policy_model']
        if model in ('multiple_coordinated', 'multiple_peo'): levels[f['firm_id']] = 'client'
        else: levels[f['firm_id']] = 'peo'; _review(ctx, 'PEO-POLICY-MODEL', f"{f['firm_id']}-master", f"{f.get('firm_name', 'The firm')} holds a master policy. The audit is at the PEO level, and the allocation of its payroll to clients needs a decision")
    ctx.acc['audit_levels'] = [{'firm_id': k, 'level': v} for k, v in levels.items()]
    return {'client_level': sum(1 for v in levels.values() if v == 'client'), 'peo_level': sum(1 for v in levels.values() if v == 'peo')}
