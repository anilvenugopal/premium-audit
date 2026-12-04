"""Answer-key rules for which class an operation or employee belongs in (release 2, work package 5, batch B).

The conventions are those of rules_payroll.py. A rule reads the inputs its record declares and the rows of the tables its record declares, writes
ctx.acc['adjustments'] to move payroll between classes (a negative amount leaves a class and a positive amount joins one), and writes a review item
where it cannot conclude. A rule never guesses. No rate, limit or window is typed here.
"""
import re, calendar, datetime as dt
from decimal import Decimal as D
from money import m
from rules import rule
from rules_payroll import _row, _adjust, _review, _d


# What each rule reads from a duty. The payload engine routes a worker's duties by these sets, so a duty is classified by the rule that names it.
EXCLUSION_OPERATIONS = {'aviation': 'aviation', 'alterations': 'alteration', 'stevedoring': 'stevedoring', 'sawmill': 'sawmill', 'day_care': 'day care'}   # GENERAL-EXCLUSIONS: operation and the word in the class wording
INCLUSION_OPERATIONS = {'employee_cafeteria', 'own_container', 'own_clinic', 'own_maintenance', 'own_printing'}                                    # GENERAL-INCLUSION-EXCLUSION: kept in the basic class
NEW_CONSTRUCTION = 'new_construction'                                                                                                              # GENERAL-INCLUSION-EXCLUSION: classified separately
STANDARD_ROLES = {'automobile_salesperson': '8748', 'draftsman': '8810'}                                                                           # STANDARD-EXCEPTION-8748-DRAFTING: role and class
MISCELLANEOUS_ACTIVITY = 'miscellaneous_employee'                                                                                                  # GOVERNING-CLASS-ASSIGNMENT: takes the governing class


def _class(params, state, code):
    """The class table row for the state and class, or None."""
    rows = params.lookup('class_codes', state=state, class_code=code)
    return rows[0] if rows else None


def _is_exception(row): return str(row['standard_exception']).lower() == 'true'


def _loss_cost(params, state, code):
    """The loss cost of a class, used only to tell which of two classes is rated higher."""
    rows = params.lookup('loss_costs', state=state, class_code=code)
    return D(str(rows[0]['value'])) if rows else None


def _move(ctx, rule_id, state, src, dst, amount, reason):
    amount = m(_d(amount))
    if src == dst or not amount: return
    _adjust(ctx, rule_id, state, src, -amount, reason); _adjust(ctx, rule_id, state, dst, amount, reason)


def _highest_rated(params, state, codes):
    """The class with the highest loss cost, or None when one of them has no loss cost loaded or two share the highest."""
    rated = [(_loss_cost(params, state, c), c) for c in codes]
    if not rated or any(r is None for r, _ in rated): return None
    top = max(r for r, _ in rated); best = [c for r, c in rated if r == top]
    return best[0] if len(best) == 1 else None


def _review_once(ctx, rule_id, key, text):
    """A review item, once: two employees of one location with no governing class raise one item."""
    if not any(i['item_id'] == f'RV-{rule_id}-{key}' for i in ctx.acc['review_items']): _review(ctx, rule_id, key, text)


def _governing_class(ctx, params, st, name, classes):
    """The governing class of a location: the class with the largest payroll that is not a standard exception. Returns the class, or None after writing the review item that says why there is none.
    GOVERNING-CLASS-ASSIGNMENT and STANDARD-EXCEPTION-FIELD-DUTIES both read it, and the review items carry the name of GOVERNING-CLASS-ASSIGNMENT."""
    cands = []
    for c in classes:
        row = _class(params, st, c['class_code'])
        if not row: _review_once(ctx, 'GOVERNING-CLASS-ASSIGNMENT', f"{st}-{c['class_code']}", f"Class {c['class_code']} is not in the {st} class table, so the governing class of {name} cannot be found"); return None
        if not _is_exception(row): cands.append((_d(c['payroll']), c['class_code']))
    if not cands: _review_once(ctx, 'GOVERNING-CLASS-ASSIGNMENT', f'{name}-none', f'{name} has no class that is not a standard exception, so it has no governing class'); return None
    top = max(p for p, _ in cands); best = sorted(c for p, c in cands if p == top)
    if len(best) > 1: _review_once(ctx, 'GOVERNING-CLASS-ASSIGNMENT', f'{name}-tie', f"Classes {' and '.join(best)} have the same payroll at {name}, so the governing class needs a decision"); return None
    return best[0]


@rule('GOVERNING-CLASS-ASSIGNMENT')
def governing_class_assignment(ctx, inputs, params):
    """Miscellaneous employees and working officers take the governing class of their location: the class with the largest payroll that is not a standard exception."""
    moved = D(0)
    for loc in inputs['locations']:
        st, name = loc['state'], loc.get('location', 'location')
        rule_row = _row(params, 'classification_rules', st, rule_id='miscellaneous_employees_take_governing_class')
        if not rule_row or rule_row['value'] != 'true': continue
        best = _governing_class(ctx, params, st, name, loc['classes'])
        if best is None: continue
        for x in loc.get('miscellaneous', []):
            moved += _d(x['amount']); _move(ctx, 'GOVERNING-CLASS-ASSIGNMENT', st, x['reported_class'], best, x['amount'], f'Miscellaneous employees take the governing class of {name}')
    return {'moved': m(moved)}


def _split(amount, shares):
    """Divides an amount by shares, in the order of the codes. The last share takes the rounding remainder."""
    out, left, keys = {}, amount, list(shares)
    for k in keys[:-1]: out[k] = m(amount * shares[k]); left -= out[k]
    out[keys[-1]] = left
    return out


@rule('DIVISION-OF-PAYROLL')
def division_of_payroll(ctx, inputs, params):
    """Divides the pay of an employee reported in two or more classes. With time records, each class takes the share of the pay that its hours are of the total hours. Without records, the highest rated class takes all of the pay."""
    moved = D(0)
    for e in inputs['employees']:
        st, eid = e['state'], e['employee_id']
        reported = {c: _d(v) for c, v in sorted(e['reported_pay'].items())}; pay = sum(reported.values(), D(0))
        if len(reported) < 2 or not pay: continue
        if e.get('time_records'):
            hours = {c: _d(e['hours'].get(c, 0)) for c in reported}; total = sum(hours.values(), D(0))
            if total <= 0: _review(ctx, 'DIVISION-OF-PAYROLL', f'{st}-{eid}-hours', f'The time records of {eid} show no hours in the classes the employee is reported in, so the pay cannot be divided'); continue
            new = _split(pay, {c: (h / total).quantize(D('0.000001')) for c, h in hours.items() if h}); why = 'Pay divided by the hours worked in each class'
        else:
            top = _highest_rated(params, st, sorted(reported))
            if top is None: _review(ctx, 'DIVISION-OF-PAYROLL', f'{st}-{eid}-rate', f"The highest rated class among {', '.join(sorted(reported))} in {st} cannot be found from the loss costs"); continue
            new = {top: pay}; why = 'No records divide the hours, so all pay goes to the highest rated class'
        for c in sorted(set(reported) | set(new)):
            amt = new.get(c, D(0)) - reported.get(c, D(0))
            if amt: _adjust(ctx, 'DIVISION-OF-PAYROLL', st, c, amt, why)
        moved += pay
    return {'moved': m(moved)}


@rule('STANDARD-EXCEPTION-FIELD-DUTIES')
def standard_exception_field_duties(ctx, inputs, params):
    """A standard exception class, such as clerical, holds only for an employee with no field duties and a separate work area. Where it does not hold and no time records divide the hours, the employee takes the governing class of the location."""
    moved = D(0)
    for e in inputs['employees']:
        st, eid = e['state'], e['employee_id']
        row = _class(params, st, e['class_code'])
        if not row: _review(ctx, 'STANDARD-EXCEPTION-FIELD-DUTIES', f"{st}-{e['class_code']}", f"Class {e['class_code']} is not in the {st} class table"); continue
        if not _is_exception(row): continue
        if e.get('field_duties') is not True and e.get('separate_work_area') is not False: continue
        if e.get('time_records'): continue      # the hours in each class divide the pay (DIVISION-OF-PAYROLL, INTERCHANGE-OF-LABOR)
        name = e.get('location', 'location')
        best = _governing_class(ctx, params, st, name, e['location_classes'])
        if best is None: continue
        moved += _d(e['pay']); _move(ctx, 'STANDARD-EXCEPTION-FIELD-DUTIES', st, e['class_code'], best, e['pay'], f'The standard exception does not hold, so the employee takes the governing class of {name}')
    return {'moved': m(moved)}


@rule('INTERCHANGE-OF-LABOR')
def interchange_of_labor(ctx, inputs, params):
    """Splits one employee's pay across classes by hours, only where the state allows interchange for that business and the insured keeps time records. Otherwise the pay goes to the highest rated class worked."""
    moved = D(0)
    for e in inputs['employees']:
        st, pay, hours = e['state'], _d(e['pay']), {k: _d(v) for k, v in e['hours'].items()}
        scope = _row(params, 'classification_rules', st, rule_id='interchange_of_labor_scope')
        if not scope: _review(ctx, 'INTERCHANGE-OF-LABOR', f"{st}-{e['employee_id']}", f'The interchange of labor rule for {st} is not loaded'); continue
        allowed = scope['value'] == 'all_business' or (scope['value'] == 'construction_erection_stevedoring' and e.get('business') in ('construction', 'erection', 'stevedoring'))
        if allowed and e.get('time_records') and sum(hours.values()) > 0:
            total, left = sum(hours.values()), pay
            codes = sorted(hours)
            for i, c in enumerate(codes):
                part = left if i == len(codes) - 1 else m(pay * hours[c] / total); left -= part
                _move(ctx, 'INTERCHANGE-OF-LABOR', st, e['reported_class'], c, part, 'Pay split by hours worked in each class')
        else:
            top = _highest_rated(params, st, sorted(hours))
            if top is None: _review(ctx, 'INTERCHANGE-OF-LABOR', f"{st}-{e['employee_id']}-rate", f"The highest rated class among {', '.join(sorted(hours))} in {st} cannot be found from the loss costs"); continue
            _move(ctx, 'INTERCHANGE-OF-LABOR', st, e['reported_class'], top, pay, 'No interchange of labor, so all pay goes to the highest rated class')
        moved += pay
    return {'moved': m(moved)}


@rule('STANDARD-EXCEPTION-8748-DRAFTING')
def standard_exception_8748_drafting(ctx, inputs, params):
    """Classifies automobile salespersons in 8748 and draftsmen in 8810, when the records support it."""
    TARGET = STANDARD_ROLES; moved = D(0)
    for e in inputs['employees']:
        target = TARGET.get(e['role'])
        if not target: continue
        st = e['state']
        if not e.get('records_support'): _review(ctx, 'STANDARD-EXCEPTION-8748-DRAFTING', f"{st}-{e['role']}", f"The records do not support {e['role'].replace('_', ' ')} work for {e.get('employee_id', 'the employee')}, so class {target} cannot be assigned"); continue
        if not _class(params, st, target): _review(ctx, 'STANDARD-EXCEPTION-8748-DRAFTING', f'{st}-{target}', f'Class {target} is not in the {st} class table'); continue
        moved += _d(e['amount']); _move(ctx, 'STANDARD-EXCEPTION-8748-DRAFTING', st, e['current_class'], target, e['amount'], f"{e['role'].replace('_', ' ')} work is class {target}")
    return {'moved': m(moved)}


@rule('GENERAL-INCLUSION-EXCLUSION')
def general_inclusion_exclusion(ctx, inputs, params):
    """Keeps an employee cafeteria, own containers, an own clinic, own maintenance and own printing in the basic class. New construction by the insured's own staff is classified separately."""
    KEEP = INCLUSION_OPERATIONS; moved = D(0)
    for o in inputs['operations']:
        st = o['state']
        if o['operation'] in KEEP: target = o['basic_class']; why = 'A general inclusion stays in the basic class'
        elif o['operation'] == NEW_CONSTRUCTION:
            target = o.get('construction_class'); why = 'New construction by own staff is classified separately'
            if not target: _review(ctx, 'GENERAL-INCLUSION-EXCLUSION', f'{st}-new_construction', f'New construction in {st} needs the class of the construction work'); continue
        else: continue
        if not _class(params, st, target): _review(ctx, 'GENERAL-INCLUSION-EXCLUSION', f'{st}-{target}', f'Class {target} is not in the {st} class table'); continue
        moved += _d(o['amount']); _move(ctx, 'GENERAL-INCLUSION-EXCLUSION', st, o['current_class'], target, o['amount'], why)
    return {'moved': m(moved)}


@rule('GENERAL-EXCLUSIONS')
def general_exclusions(ctx, inputs, params):
    """Classifies aviation, alterations, stevedoring, sawmills and employer-operated day care separately, unless the wording of the basic class includes them."""
    WORD = EXCLUSION_OPERATIONS; moved = D(0)
    for o in inputs['operations']:
        word = WORD.get(o['operation'])
        if not word: continue
        st = o['state']; basic = _class(params, st, o['basic_class'])
        if not basic: _review(ctx, 'GENERAL-EXCLUSIONS', f"{st}-{o['basic_class']}", f"Class {o['basic_class']} is not in the {st} class table, so its wording cannot be read"); continue
        target = o['basic_class'] if word in basic['phraseology'].lower() else o.get('separate_class')
        if not target: _review(ctx, 'GENERAL-EXCLUSIONS', f"{st}-{o['operation']}", f"{o['operation'].replace('_', ' ').capitalize()} in {st} is not in the wording of class {o['basic_class']} and has no separate class"); continue
        moved += _d(o['amount']); _move(ctx, 'GENERAL-EXCLUSIONS', st, o['current_class'], target, o['amount'], 'Included in the basic class wording' if target == o['basic_class'] else 'A general exclusion is classified separately')
    return {'moved': m(moved)}


@rule('PRINCIPAL-BUSINESS')
def principal_business(ctx, inputs, params):
    """The principal business is the basic class with the largest payroll across all operations. A standard exception never counts."""
    pay = {}
    for c in inputs['classes']:
        row = _class(params, c['state'], c['class_code'])
        if not row: _review(ctx, 'PRINCIPAL-BUSINESS', f"{c['state']}-{c['class_code']}", f"Class {c['class_code']} is not in the {c['state']} class table"); return {}
        if not _is_exception(row): pay[c['class_code']] = pay.get(c['class_code'], D(0)) + _d(c['payroll'])
    if not pay: return {}
    top = max(pay.values()); best = sorted(k for k, v in pay.items() if v == top)
    if len(best) > 1: _review(ctx, 'PRINCIPAL-BUSINESS', 'tie', f"Classes {' and '.join(best)} have the same payroll, so the principal business needs a decision"); return {}
    return {'principal_class': best[0], 'payroll': m(top)}


@rule('CLASSIFICATION-WORDING')
def classification_wording(ctx, inputs, params):
    """Reads the wording of a class for one activity: all employees, includes or &, No or Not, NOC, to be separately rated, stories in height, local manager.
    The answer is in_class, not_in_class or separate. Where the wording does not settle it, an auditor decides."""
    NUM = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten'.split())}; verdicts = 0
    for a in inputs['assignments']:
        st, code, act = a['state'], a['class_code'], a['activity'].lower(); row = _class(params, st, code)
        if not row: _review(ctx, 'CLASSIFICATION-WORDING', f'{st}-{code}', f'Class {code} is not in the {st} class table'); continue
        ph = row['phraseology'].lower(); v = None; why = ''
        mo = re.search(r'(not )?over (\w+) stories in height', ph)
        if 'to be separately rated' in ph and act in ph.split('to be separately rated')[0]: v, why = 'separate', 'The wording says it is to be separately rated'
        elif mo and a.get('stories') is not None:
            limit = NUM.get(mo[2]); over = a['stories'] > limit if limit is not None else None
            if over is not None: v = 'in_class' if (over != bool(mo[1])) else 'not_in_class'; why = f"The wording sets the height at {'not over' if mo[1] else 'over'} {mo[2]} stories"
        elif re.search(r'\b(no|not) ' + re.escape(act), ph): v, why = 'not_in_class', 'The wording excludes it with No or Not'
        elif re.search(r'(includes|&|and)[^—]*' + re.escape(act), ph): v, why = 'in_class', 'The wording includes it'
        elif 'all employees' in ph: v, why = ('not_in_class', 'A standard exception is not covered by all employees') if a.get('standard_exception') else ('in_class', 'The wording covers all employees')
        elif 'local manager' in ph and a.get('local_manager') is not None: v, why = ('in_class' if a['local_manager'] else 'not_in_class'), 'The wording covers a manager at the location'
        elif re.search(r'\bnoc\b', ph): v, why = ('not_in_class', 'A more specific class exists, so NOC does not apply') if a.get('more_specific_class') else ('in_class', 'NOC applies, because no more specific class exists')
        if v is None: _review(ctx, 'CLASSIFICATION-WORDING', f'{st}-{code}-{act}', f"The wording of class {code} does not settle whether {act} belongs in it: {row['phraseology']}"); continue
        verdicts += 1; ctx.acc.setdefault('wording', []).append({'state': st, 'class_code': code, 'activity': a['activity'], 'verdict': v, 'reason': why})
    return {'decided': verdicts}


@rule('UNCLASSIFIED-BUSINESS')
def unclassified_business(ctx, inputs, params):
    """For a business no class describes, uses the class that most closely describes it, and records the wording of that class."""
    st = inputs['business']['state']; cands = sorted(inputs['business']['candidates'], key=lambda c: -_d(c['score']))
    if not cands: _review(ctx, 'UNCLASSIFIED-BUSINESS', 'none', 'No class was offered for the business'); return {}
    if len(cands) > 1 and _d(cands[0]['score']) == _d(cands[1]['score']): _review(ctx, 'UNCLASSIFIED-BUSINESS', 'tie', f"Classes {cands[0]['class_code']} and {cands[1]['class_code']} describe the business equally well"); return {}
    row = _class(params, st, cands[0]['class_code'])
    if not row: _review(ctx, 'UNCLASSIFIED-BUSINESS', f"{st}-{cands[0]['class_code']}", f"Class {cands[0]['class_code']} is not in the {st} class table"); return {}
    return {'class_code': cands[0]['class_code'], 'wording': row['phraseology']}


@rule('MULTIPLE-BASIC-CLASSES')
def multiple_basic_classes(ctx, inputs, params):
    """A second basic class stands only when all three conditions hold: a separate and distinct operation, not incidental to the first, with separate payroll records.
    Otherwise the operation takes the principal class. A construction operation without separate records takes the highest rated class at the job. An insured subcontractor is classed by its own work."""
    moved = D(0)
    for o in inputs['operations']:
        st = o['state']; need = _row(params, 'classification_rules', st, rule_id='second_basic_class_conditions')
        if not need: _review(ctx, 'MULTIPLE-BASIC-CLASSES', f"{st}-{o['class_code']}", 'The conditions for a second basic class are not loaded'); continue
        if o.get('insured_subcontractor'): continue
        held = sum(bool(o.get(k)) for k in ('separate_and_distinct', 'not_incidental', 'separate_payroll_records'))
        if held >= int(_d(need['value'])): continue
        if o.get('construction') and not o.get('separate_payroll_records'):
            target = _highest_rated(params, st, o['job_classes']); why = 'A construction operation without separate records takes the highest rated class at the job'
        else: target, why = o['principal_class'], 'A second basic class needs all three conditions, so the operation takes the principal class'
        if target is None: _review(ctx, 'MULTIPLE-BASIC-CLASSES', f"{st}-{o['class_code']}-rate", f"The highest rated class at the job among {', '.join(o['job_classes'])} cannot be found from the loss costs"); continue
        moved += _d(o['amount']); _move(ctx, 'MULTIPLE-BASIC-CLASSES', st, o['class_code'], target, o['amount'], why)
    return {'moved': m(moved)}


@rule('FARM-OPERATIONS')
def farm_operations(ctx, inputs, params):
    """Divides farm payroll between operations by the insured's records, and by acreage where there are no records. Migrant and seasonal workers are priced as the carrier's filing sets, which is not loaded, so they go to review."""
    f = inputs['farm']; st = f['state']; total = _d(f['payroll']); moved = D(0)
    if f.get('migrant_seasonal'): _review(ctx, 'FARM-OPERATIONS', f'{st}-migrant', f'Migrant and seasonal workers in {st} are priced as the carrier filing sets. The filing is not loaded')
    for op in f['operations']:
        if not _class(params, st, op['class_code']): _review(ctx, 'FARM-OPERATIONS', f"{st}-{op['class_code']}", f"Class {op['class_code']} is not in the {st} class table"); return {}
    if f.get('records'): share = {op['class_code']: _d(f['records'][op['operation']]) for op in f['operations']}; why = 'By the insured records'
    else:
        acres = sum(_d(op['acres']) for op in f['operations'])
        share = {op['class_code']: m(total * _d(op['acres']) / acres) for op in f['operations']}; why = 'By acreage, because there are no records'
        share[f['operations'][-1]['class_code']] = total - sum(list(share.values())[:-1], D(0))
    for code, amt in share.items(): _move(ctx, 'FARM-OPERATIONS', st, f['reported_class'], code, amt, why); moved += amt
    return {'divided': m(moved)}


@rule('MERCANTILE-CLASSIFICATION')
def mercantile_classification(ctx, inputs, params):
    """Classes a store by the merchandise that gives more than 50 percent of receipts, and as wholesale or retail by the larger share of receipts. Where no merchandise gives more than half, the store takes the class for stores not otherwise classified."""
    r = inputs['mercantile']; st = r['state']; items = r['receipts']; total = sum(_d(i['amount']) for i in items)
    by = {}
    for i in items: by[i['merchandise_type']] = by.get(i['merchandise_type'], D(0)) + _d(i['amount'])
    top = [k for k, v in by.items() if v * 2 > total]
    wholesale = sum(_d(i['amount']) for i in items if i.get('wholesale')) * 2 > total
    channel = 'wholesale' if wholesale else 'retail'
    if not top:
        # No merchandise gives more than half of receipts, so the store takes the class for stores not otherwise classified, wholesale or retail.
        noc = [c for c in params.lookup('class_codes', state=st) if re.search(r'\bnoc\b', c['phraseology'].lower()) and channel in c['phraseology'].lower() and c['phraseology'].lower().startswith('store')]
        if len(noc) != 1: _review(ctx, 'MERCANTILE-CLASSIFICATION', f'{st}-no-majority', f'No merchandise gives more than 50 percent of receipts, and {st} has {len(noc)} classes for {channel} stores not otherwise classified, so the class needs a decision'); return {}
        return {'merchandise': 'none over half of receipts', 'channel': channel, 'class_code': noc[0]['class_code']}
    matches = [c for c in params.lookup('class_codes', state=st) if top[0].lower() in c['phraseology'].lower() and channel in c['phraseology'].lower()]
    if len(matches) != 1: _review(ctx, 'MERCANTILE-CLASSIFICATION', f'{st}-{top[0]}-{channel}', f'{top[0]} {channel} in {st} matches {len(matches)} classes, so the class needs a decision'); return {'merchandise': top[0], 'channel': channel}
    return {'merchandise': top[0], 'channel': channel, 'class_code': matches[0]['class_code']}


def _add_months(d, n):
    y, mo = divmod(d.month - 1 + n, 12); y += d.year; day = min(d.day, calendar.monthrange(y, mo + 1)[1]); return dt.date(y, mo + 1, day)


def _correction_window(st, start, end, found):
    """The window of the correction table the discovery date falls in. California counts its first three months, and every other state counts 120 days."""
    since, before = (found - start).days, (end - found).days
    if st == 'CA':
        if found <= _add_months(start, 3): return 'first_three_months'
    elif since <= 120: return 'first_120_days'
    return 'after_120_days_until_last_90_days' if before > 90 else 'last_90_days'


@rule('CLASSIFICATION-CORRECTION-TIMING')
def classification_correction_timing(ctx, inputs, params):
    """Sets the date a reclassification takes effect. A correction that lowers premium applies from inception. One that raises premium applies from inception in the first
    120 days and where the insured misrepresented its operations or the risk is construction, oil and gas field, employee leasing or labor contracting. From day 121 until the
    last 90 days it applies from discovery. In the last 90 days it applies only to the renewal. A reallocation between classes already on the policy is not a correction."""
    EXC = {'misrepresentation by the insured': lambda c: bool(c.get('misrepresentation')),
           'construction, oil and gas field, employee leasing or labor contracting risk': lambda c: c.get('risk_type') in ('construction', 'oil_gas_field', 'employee_leasing', 'labor_contracting')}
    out = 0
    for c in inputs['corrections']:
        st, start, end, found = c['state'], dt.date.fromisoformat(str(c['policy_start'])), dt.date.fromisoformat(str(c['policy_end'])), dt.date.fromisoformat(str(c['discovered_on']))
        if c.get('reallocation'): applies, window, why = start.isoformat(), 'any_time', 'A reallocation between classes already on the policy is not a correction'
        else:
            rows = params.lookup('classification_correction', state=st, direction=c['direction']) + (params.lookup('classification_correction', state='ALL', direction=c['direction']) if st != 'ALL' else [])
            window = _correction_window(st, start, end, found) if c['direction'] == 'raises_premium' else 'any_time'
            exc = next((r for r in rows if r['condition'] and EXC.get(r['condition'], lambda _c: False)(c)), None)
            win = next((r for r in rows if r['window'] == window and not r['condition'] and r['state'] == st), None) or next((r for r in rows if r['window'] == window and not r['condition']), None)
            hit = exc or win
            if not hit: _review(ctx, 'CLASSIFICATION-CORRECTION-TIMING', f"{st}-{c['finding_id']}", f"No timing row applies to the {c['direction'].replace('_', ' ')} correction {c['finding_id']} in {st}"); continue
            applies = {'inception': start.isoformat(), 'discovery': found.isoformat(), 'renewal': 'renewal', 'endorsement_date': str(c.get('endorsement_date') or found)}[hit['applies_from']]
            window, why = hit['window'], hit['note']
        ctx.acc.setdefault('corrections', []).append({'finding_id': c['finding_id'], 'direction': c['direction'], 'discovered_on': found.isoformat(), 'applies_from': applies, 'window': window, 'reason': why}); out += 1
    return {'decided': out}


@rule('APPEAL-AND-REAUDIT-WINDOWS')
def appeal_and_reaudit_windows(ctx, inputs, params):
    """Rejects a classification request made more than the state's months after the term ends, and refuses to complete or revise an audit after the state's look-back limit."""
    for r in inputs['requests']:
        st, end = r['state'], dt.date.fromisoformat(str(r['policy_end'])); on = dt.date.fromisoformat(str(r['request_date']))
        if r['kind'] == 'classification_request':
            row = _row(params, 'classification_rules', st, rule_id='classification_request_months_after_term')
            if not row: _review(ctx, 'APPEAL-AND-REAUDIT-WINDOWS', f"{st}-request", f'The classification request window for {st} is not loaded'); continue
            limit = _add_months(end, int(_d(row['value']))); ok = on <= limit; why = f"A request is accepted until {limit}"
        else:
            clock = params.lookup('audit_clock', state=st)
            years = int(clock[0]['lookback_years']) if clock and clock[0]['lookback_years'] else int(_d(_row(params, 'classification_rules', st, rule_id='reaudit_lookback_years')['value']))
            limit = _add_months(end, 12 * years); ok = on <= limit or bool(r.get('exception')); why = f"An audit is completed or revised until {limit}" + (', or with an exception' if r.get('exception') else '')
        ctx.acc.setdefault('windows', []).append({'state': st, 'kind': r['kind'], 'request_date': on.isoformat(), 'limit': limit.isoformat(), 'allowed': ok, 'reason': why})
    return {'refused': sum(1 for w in ctx.acc.get('windows', []) if not w['allowed'])}


@rule('DISEASE-LOADING')
def disease_loading(ctx, inputs, params):
    """Adds the specific, supplemental and supplementary disease loadings of a class to its rate, for each 100 of payroll."""
    total = D(0)
    for c in inputs['classes']:
        rows = params.lookup('disease_loadings', state=c['state'], class_code=c['class_code']) or params.lookup('disease_loadings', state='ALL', class_code=c['class_code'])
        for r in rows:
            amt = m(_d(c['payroll']) / 100 * r['loading']); total += amt
            ctx.acc.setdefault('loadings', []).append({'state': c['state'], 'class_code': c['class_code'], 'kind': r['kind'], 'loading': r['loading'], 'amount': amt})
    return {'loadings': m(total)}
