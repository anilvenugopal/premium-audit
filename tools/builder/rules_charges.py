"""Answer-key rules for charges, credits and the rules of independent bureaus (release 2, work package 5, batch C).

The conventions are those of rules_payroll.py. A rule writes ctx.acc['charges'], a list of premium steps in the form of the result: {step, state, class_code, input, factor, output as amount}.
A credit is negative and a charge is positive. Work package 6 places each step in the premium chain. A rule never guesses: where a table has no row, an auditor decides.
"""
import datetime as dt
from decimal import Decimal as D
from common import m
from rules import rule
from rules_payroll import _row, _review, _d


def _charge(ctx, rule_id, step, state, amount, base=None, factor=None, class_code=None, reason=''):
    ctx.acc.setdefault('charges', []).append({'rule': rule_id, 'step': step, 'state': state, 'class_code': class_code, 'input': base, 'factor': factor, 'amount': amount, 'reason': reason})


def _date(v): return dt.date.fromisoformat(str(v))


@rule('CONSTRUCTION-WAGE-CREDIT')
def construction_wage_credit(ctx, inputs, params):
    """Finds the average hourly wage of a construction class (payroll, less overtime premium where the program excludes it, divided by hours) and gives the credit of its band. A wage under the qualifying wage gets no credit."""
    total = D(0)
    for c in inputs['classes']:
        st, prog, code = c['state'], c['program'], c['class_code']
        rows = params.lookup('construction_wage_credit', state=st, program=prog, class_code='ALL')
        qual = [r for r in rows if r['min_hourly_wage'] is not None]; bands = [r for r in rows if r['wage_band_from'] is not None]
        if not qual or not bands: _review(ctx, 'CONSTRUCTION-WAGE-CREDIT', f'{st}-{prog}', f'The {prog} wage credit table for {st} is not loaded for this policy date'); continue
        hours = _d(c['hours'])
        if hours <= 0: _review(ctx, 'CONSTRUCTION-WAGE-CREDIT', f'{st}-{code}-hours', f'Class {code} has no hours worked, so its average hourly wage cannot be found'); continue
        pay = _d(c['payroll']) - (D(0) if qual[0]['overtime_in_wage'] else _d(c.get('overtime_premium', 0))); avg = pay / hours
        eligible = [b for b in bands if b['wage_band_from'] <= avg]
        pct = D(0) if avg < qual[0]['min_hourly_wage'] or not eligible else max(eligible, key=lambda b: b['wage_band_from'])['credit_percent']
        amt = -m(_d(c['manual_premium']) * pct / 100); total += amt
        if amt: _charge(ctx, 'CONSTRUCTION-WAGE-CREDIT', 'construction_wage_credit', st, amt, _d(c['manual_premium']), pct, code, f'Average hourly wage {m(avg)}')
    return {'credit': m(total)}


@rule('PREMIUM-CREDIT-VERIFICATION')
def premium_credit_verification(ctx, inputs, params):
    """Allows a credit that needs proof only when its certificate covers the audited period. Otherwise the credit is reversed. A credit that is capped by the table is reversed above the cap."""
    total = D(0)
    for c in inputs['credits']:
        st, typ = c['state'], c['type']; row = _row(params, 'premium_credits', st, type=typ)
        if not row: _review(ctx, 'PREMIUM-CREDIT-VERIFICATION', f'{st}-{typ}', f'The {typ.replace("_", " ")} credit for {st} is not in the reference tables'); continue
        claimed = _d(c['percent']); limit = row['percent'] if row['qualifier'] == 'fixed' else min(claimed, row['percent'])
        covered = bool(c.get('certified_from') and c.get('certified_to') and _date(c['certified_from']) <= _date(c['period_start']) and _date(c['certified_to']) >= _date(c['period_end']))
        allowed = limit if covered else D(0); back = claimed - allowed
        if back > 0:
            amt = m(_d(c['manual_premium']) * back / 100); total += amt
            _charge(ctx, 'PREMIUM-CREDIT-VERIFICATION', 'premium_credit', st, amt, _d(c['manual_premium']), back, None, 'The certificate does not cover the audited period' if not covered else 'The credit is above the table limit')
    return {'reversed': m(total)}


@rule('INCREASED-LIMITS-CHARGE')
def increased_limits_charge(ctx, inputs, params):
    """Charges the percentage of the total manual premium that the table gives for limits above the standard, and not less than the table minimum premium. The standard limits carry no charge."""
    lim = inputs['limits']; st = lim['state']; key = '/'.join(str(int(_d(lim[k]))) for k in ('each_accident', 'policy_limit', 'each_employee'))
    row = _row(params, 'el_increased_limits', st, limits=key)
    if not row: _review(ctx, 'INCREASED-LIMITS-CHARGE', f'{st}-{key}', f'The increased limits charge for {key} in {st} is not in the reference tables'); return {}
    amt = m(_d(lim['manual_premium']) * row['factor'])
    if row['factor'] and row['minimum_premium'] is not None: amt = max(amt, m(row['minimum_premium']))
    if amt: _charge(ctx, 'INCREASED-LIMITS-CHARGE', 'increased_limits', st, amt, _d(lim['manual_premium']), row['factor'], None, f'Limits {key}')
    return {'charge': amt, 'limits': key}


@rule('WAIVER-OF-SUBROGATION-CHARGE')
def waiver_of_subrogation_charge(ctx, inputs, params):
    """Charges the filed percent of the premium for each waiver, and not less than the filed minimum. A blanket waiver is charged once on the total manual premium and a specific waiver on the premium of its work."""
    total = D(0); carrier = ctx.ev.carrier
    for w in inputs['waivers']:
        rows = params.lookup('waiver_of_subrogation', carrier=carrier, state=w['state'], type=w['type'])
        if not rows: _review(ctx, 'WAIVER-OF-SUBROGATION-CHARGE', f"{w['state']}-{w['type']}", f"The {w['type']} waiver of subrogation charge of {carrier} in {w['state']} is not in the reference tables"); continue
        r = rows[0]; amt = max(m(_d(w['premium']) * r['percent'] / 100), m(r['minimum']) if r['minimum'] is not None else D(0)); total += amt
        _charge(ctx, 'WAIVER-OF-SUBROGATION-CHARGE', 'waiver_of_subrogation', w['state'], amt, _d(w['premium']), r['percent'], None, f"A {w['type']} waiver")
    return {'charge': m(total)}


@rule('USLH-LOADING')
def uslh_loading(ctx, inputs, params):
    """Raises the premium of a non-F class by the state percentage (or factor), on the federal share of payroll only. The expense constant is never raised."""
    total = D(0)
    for c in inputs['classes']:
        st = c['state']; cls = params.lookup('class_codes', state=st, class_code=c['class_code'])
        if cls and cls[0]['federal_flag'] == 'F': continue
        rows = [r for r in params.lookup('uslh_percentages', state=st) if r['plan'] == c['plan']]
        if not rows: _review(ctx, 'USLH-LOADING', f"{st}-{c['plan']}", f"The USL&H loading of the {c['plan'].replace('_', ' ')} plan in {st} is not in the reference tables"); continue
        r = rows[0]; share = _d(c['federal_share']); rate = r['percent'] / 100 if r['percent'] is not None else r['factor'] - 1
        amt = m(_d(c['manual_premium']) * share * rate); total += amt
        _charge(ctx, 'USLH-LOADING', 'manual_premium', st, amt, _d(c['manual_premium']), rate, c['class_code'], 'USL&H loading on the federal share of payroll')
    return {'loading': m(total)}


@rule('EXPENSE-CONSTANT-POLICY')
def expense_constant_policy(ctx, inputs, params):
    """A policy carries one expense constant: the highest of the states on the policy at inception, and the state with the largest standard premium decides a tie. A state added or deleted
    later changes nothing. A short-term policy carries the full constant, except for a binder replacement or aligned policy dates, which carry it for the days of the term."""
    pol = inputs['policy']; carrier = ctx.ev.carrier; found = []
    for s in pol['states']:
        rows = params.lookup('carrier_rating_values', carrier=carrier, state=s['state'], item='expense_constant')
        if not rows: _review(ctx, 'EXPENSE-CONSTANT-POLICY', s['state'], f"{carrier} has no expense constant for {s['state']} in the reference tables"); return {}
        found.append((rows[0]['value'], _d(s['standard_premium']), s['state']))
    if not found: return {}
    top = max(v for v, _, _ in found); state = max((p, st) for v, p, st in found if v == top)[1]
    exc = [x.strip() for x in str(_row(params, 'expense_constant_rules', 'ALL', rule_id='short_term_exceptions')['value']).split(';')]
    days = int(pol.get('term_days', 365)); amt = top
    if days < 365 and pol.get('short_term_reason') in [e.replace(' ', '_') for e in exc]: amt = m(top * days / 365)
    return {'expense_constant': m(amt), 'state': state}


@rule('SCHEDULE-RATING-AT-AUDIT')
def schedule_rating_at_audit(ctx, inputs, params):
    """Keeps the schedule credit or debit set at inception and applies it to the audited premium, unless the carrier filing says it may change at audit."""
    s = inputs['schedule']; st = s['state']
    if not params.lookup('premium_algorithm', state=st, step_id='schedule_rating'): _review(ctx, 'SCHEDULE-RATING-AT-AUDIT', st, f'The rating algorithm of {st} has no schedule rating step'); return {}
    pct = _d(s['audit_percent']) if s.get('filing_allows_change') and s.get('audit_percent') is not None else _d(s['inception_percent'])
    amt = m(_d(s['premium']) * pct / 100)
    if amt: _charge(ctx, 'SCHEDULE-RATING-AT-AUDIT', 'schedule_rating', st, amt, _d(s['premium']), pct, None, 'The schedule set at inception' if pct == _d(s['inception_percent']) else 'The schedule changed at audit, as the filing allows')
    return {'schedule': amt, 'percent': pct}


@rule('DEDUCTIBLE-POLICY')
def deductible_policy(ctx, inputs, params):
    """Applies the loss elimination ratio of the deductible and the hazard group to the audited premium as a credit. An amount that is not in the table goes to an auditor, because the table is not interpolated."""
    d = inputs['deductible']; st = d['state']
    rows = [r for r in params.lookup('deductible_ler', state=st, hazard_group=d['hazard_group']) if r['deductible_amount'] == _d(d['amount'])]
    if not rows: _review(ctx, 'DEDUCTIBLE-POLICY', f"{st}-{d['amount']}", f"The loss elimination ratio of a {d['amount']} deductible for hazard group {d['hazard_group']} in {st} is not in the reference tables"); return {}
    amt = -m(_d(d['premium']) * rows[0]['loss_elimination_ratio'] / 100)
    _charge(ctx, 'DEDUCTIBLE-POLICY', 'deductible_credit', st, amt, _d(d['premium']), rows[0]['loss_elimination_ratio'], None, f"Deductible {d['amount']}, hazard group {d['hazard_group']}")
    return {'credit': amt}


@rule('VOLUNTARY-COMPENSATION')
def voluntary_compensation(ctx, inputs, params):
    """Prices a designated group of workers outside the statute at the loss cost of the named state, under that state's manual rules, for each 100 of payroll. The carrier multiplier is applied by the premium chain."""
    total = D(0)
    for g in inputs['groups']:
        law = g['state_law']; rows = params.lookup('loss_costs', state=law, class_code=g['class_code'])
        if not rows: _review(ctx, 'VOLUNTARY-COMPENSATION', f"{law}-{g['class_code']}", f"There is no loss cost for class {g['class_code']} in {law}, the state named for the {g['group']} group"); continue
        amt = m(_d(g['payroll']) / 100 * D(str(rows[0]['value']))); total += amt
        _charge(ctx, 'VOLUNTARY-COMPENSATION', 'manual_premium', law, amt, _d(g['payroll']), D(str(rows[0]['value'])), g['class_code'], f"Voluntary compensation, {g['group']}")
    return {'premium': m(total)}


@rule('ASSIGNED-RISK')
def assigned_risk(ctx, inputs, params):
    """Applies the assigned risk audit deadline of the state, and the adjustment program surcharge factor the policy carries. Loss-sensitive rating is not loaded, so it goes to an auditor."""
    a = inputs['assigned']; st = a['state']; out = {}
    clock = [r for r in params.lookup('audit_clock', state=st) if r['condition'] == 'assigned_risk']
    if clock and clock[0]['audit_deadline_days']:
        due = _date(a['policy_end']) + dt.timedelta(days=int(clock[0]['audit_deadline_days'])); done = _date(a['audit_completed_on'])
        out.update(deadline=due.isoformat(), on_time=done <= due)
    else: _review(ctx, 'ASSIGNED-RISK', f'{st}-clock', f'The assigned risk audit deadline for {st} is not in the reference tables')
    if a.get('surcharge_factor') is not None and a.get('premium') is not None:
        amt = m(_d(a['premium']) * (_d(a['surcharge_factor']) - 1))
        if amt: _charge(ctx, 'ASSIGNED-RISK', 'assessment', st, amt, _d(a['premium']), _d(a['surcharge_factor']), None, 'Assigned risk adjustment program surcharge')
    if a.get('loss_sensitive'): _review(ctx, 'ASSIGNED-RISK', f'{st}-loss-sensitive', 'Loss-sensitive rating of an assigned risk policy is not loaded in the reference tables')
    return out


@rule('BUREAU-OVERRIDES')
def bureau_overrides(ctx, inputs, params):
    """Tells which state's rules apply. A state of the national rating council uses its own rules. A state with an independent bureau uses the state it is a variant of, where the table says so (Delaware follows Pennsylvania). Any other independent bureau goes to an auditor."""
    mapping = {}
    for st in inputs['states']:
        j = params.lookup('jurisdictions', state=st)
        if not j: _review(ctx, 'BUREAU-OVERRIDES', st, f'{st} is not in the jurisdiction table'); continue
        if j[0]['bureau'] == 'NCCI': mapping[st] = st; continue
        v = _row(params, 'classification_rules', st, rule_id='bureau_variant_of')
        if v: mapping[st] = v['value']
        else: _review(ctx, 'BUREAU-OVERRIDES', f"{st}-{j[0]['bureau']}", f"{st} uses the independent bureau {j[0]['bureau']}, and its differences from the national rules are not loaded")
    for st, fam in mapping.items(): ctx.acc.setdefault('bureaus', []).append({'state': st, 'rules_of': fam})
    return {'overridden': sum(1 for st, fam in mapping.items() if st != fam)}
