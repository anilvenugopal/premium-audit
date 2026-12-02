"""Answer-key rules for what counts as payroll (release 2, work package 5, batch A).

Each function is bound to its rule record in reference/rules/<ID>.yaml with @rule("<ID>"). A rule reads the facts the engine gives it by name
(the inputs its record declares) and the reference rows its record declares (through params), and writes what it concludes to ctx.acc:

  ctx.acc['adjustments']   a change to payroll or exposure, by state and class: {rule, state, class_code, amount, reason}. A negative amount removes payroll.
  ctx.acc['review_items']  something a person must decide, because the rule cannot conclude. A rule never guesses.

No rate, limit or divisor is typed here. Every one is read from a table. These rules run when a case gives them their inputs, and an input that is
missing skips the rule, so a case that holds none of these facts is unchanged.
"""
from decimal import Decimal as D
from common import m
from rules import rule


def _row(params, table, state, **keys):
    """The row of a table for the state, else for ALL, else None."""
    rows = params.lookup(table, state=state, **keys)
    if rows: return rows[0]
    rows = params.lookup(table, state='ALL', **keys)
    return rows[0] if rows else None


def _adjust(ctx, rule_id, state, class_code, amount, reason):
    ctx.acc.setdefault('adjustments', []).append({'rule': rule_id, 'state': state, 'class_code': class_code, 'amount': amount, 'reason': reason})


def _review(ctx, rule_id, key, text, who='auditor', field=None):
    ctx.acc['review_items'].append({'item_id': f'RV-{rule_id}-{key}', 'text': text, 'who_confirms': who, **({'field': field} if field else {})})


def _d(v): return D(str(v))


@rule('PAYROLL-COMPONENT-TREATMENT')
def payroll_component_treatment(ctx, inputs, params):
    """Includes or excludes each pay component in payroll, by state, from the table payroll_rules. A component that the table includes and that is not in the payroll records is added. A component that the table excludes and that is in
    the payroll records is removed. Severance is payroll only when it is pay for time worked or accrued vacation."""
    kept = excluded = added = D(0); held = 0
    for c in inputs['components']:
        name, st, amt = c['component'], c['state'], _d(c['amount']); in_payroll = c.get('in_payroll', True)
        if name == 'per_diem': continue                      # priced by EXPENSE-ALLOWANCE
        if name == 'severance' and c.get('detail') in ('time_worked', 'accrued_vacation'): include = True
        elif name == 'perquisite' and not c.get('detail'):
            held += 1; _review(ctx, 'PAYROLL-COMPONENT-TREATMENT', f"{st}-perquisite", f'A perquisite of {m(amt)} in {st} has no detail, so its treatment cannot be set. The detail decides it', field='workers[].pay_components[].detail'); continue
        else:
            row = _row(params, 'payroll_rules', st, rule_id=f'{name}_included')
            if not row or row['value'] not in ('true', 'false'):
                held += 1; _review(ctx, 'PAYROLL-COMPONENT-TREATMENT', f'{st}-{name}', f"The treatment of {name.replace('_', ' ')} in {st} is not set in the reference tables ({row['value'] if row else 'no row'}). Confirm it from the state's payroll rule"); continue
            include = row['value'] == 'true'
        if include and in_payroll: kept += amt
        elif include: added += amt; _adjust(ctx, 'PAYROLL-COMPONENT-TREATMENT', st, c.get('class_code'), m(amt), f"{name.replace('_', ' ')} is payroll in {st} and is not in the payroll records")
        elif in_payroll: excluded += amt; _adjust(ctx, 'PAYROLL-COMPONENT-TREATMENT', st, c.get('class_code'), -m(amt), f"{name.replace('_', ' ')} is not payroll in {st}")
    return {'excluded': m(excluded), 'added': m(added), 'kept': m(kept), 'held': held}


@rule('OVERTIME-EXCLUSION')
def overtime_exclusion(ctx, inputs, params):
    """Removes the premium part of overtime: all of the extra pay when records show it separately, one third of a combined total at time and a half, one half of double time pay.
    Nothing is removed where the state does not allow it, where the pay had no rate increase, or where the class has the F designation."""
    removed = D(0)
    for o in inputs['overtime']:
        st, cc = o['state'], o.get('class_code')
        allowed = _row(params, 'overtime_rules', st, rule_id='exclusion_allowed')
        if allowed and allowed['value'] == 'false': continue
        need = _row(params, 'overtime_rules', st, rule_id='exclusion_requires_rate_increase')
        if need and need['value'] == 'true' and not o.get('rate_increase'): continue
        cls = params.lookup('class_codes', state=st, class_code=cc) if cc else []
        f_ok = _row(params, 'overtime_rules', st, rule_id='exclusion_allowed_for_f_classes')
        if cls and cls[0]['federal_flag'] == 'F' and f_ok and f_ok['value'] == 'false': continue
        total, dbl = _d(o.get('total', 0)), _d(o.get('double_time_pay', 0))
        if o.get('record_basis') == 'extra_pay_separate': amt = total + dbl
        else:
            amt = total / _d(_row(params, 'overtime_rules', st, rule_id='time_and_a_half_divisor')['value'])
            if dbl: amt += dbl / _d(_row(params, 'overtime_rules', st, rule_id='double_time_divisor')['value'])
        amt = m(amt)
        if amt: removed += amt; _adjust(ctx, 'OVERTIME-EXCLUSION', st, cc, -amt, 'The premium part of overtime pay')
    return {'excluded': m(removed)}


@rule('EXPENSE-ALLOWANCE')
def expense_allowance(ctx, inputs, params):
    """Documented business expenses are not payroll. For overnight travel without receipts the state's method decides: a daily cap, substantiated expense only, or a review."""
    removed = D(0)
    for e in inputs['expenses']:
        st, cc, amt = e['state'], e.get('class_code'), _d(e['amount'])
        if e.get('documented'):
            take, why = amt, 'A documented business expense'
        else:
            row = _row(params, 'expense_allowance', st)
            method = row['method'] if row else None
            if method == 'daily_cap':
                take, why = min(amt, _d(e.get('overnight_days', 0)) * row['per_day_undocumented']), f"Overnight travel without receipts, up to {row['per_day_undocumented']} a day"
            elif method == 'substantiated_only': take, why = D(0), 'Only substantiated expense is excluded in this state'
            else:
                _review(ctx, 'EXPENSE-ALLOWANCE', f"{st}-{e.get('period', 'period')}", f"A per diem of {m(amt)} in {st} has no receipts. The state treatment is {method or 'not loaded'}, so an auditor decides how much is reasonable"); continue
        take = m(take)
        if take: removed += take; _adjust(ctx, 'EXPENSE-ALLOWANCE', st, cc, -take, why)
    return {'excluded': m(removed)}


@rule('OFFICER-EDGE-CASES')
def officer_edge_cases(ctx, inputs, params):
    """Applies the officer limits to the weeks served. An unpaid officer is charged at the minimum. Pay from several corporations is added up and limited once. A partner or sole proprietor counts at the state's flat amount."""
    weeks_year = params.value('rule_parameters', rule_id='weeks_per_year'); change = D(0)
    for o in inputs['officers']:
        st, typ, cc = o['state'], o.get('owner_type', 'executive_officer'), o.get('class_code')
        row = _row(params, 'officer_limits', st, owner_type=typ)
        if not row:
            _review(ctx, 'OFFICER-EDGE-CASES', f"{st}-{o['officer_id']}", f"The officer limits for {typ.replace('_', ' ')} in {st} are not loaded"); continue
        weeks = _d(o['weeks_served']) if o.get('weeks_served') is not None else weeks_year
        reported = sum((_d(p['amount']) for p in o.get('payments', [])), D(0))
        if typ == 'executive_officer':
            if row['weekly_minimum'] is not None: lo, hi = row['weekly_minimum'] * weeks, row['weekly_maximum'] * weeks
            else: lo, hi = row['annual_minimum'] * weeks / weeks_year, row['annual_maximum'] * weeks / weeks_year
            counted = lo if (o.get('unpaid') or reported < lo) else min(reported, hi)
        else: counted = row['annual_payroll'] * weeks / weeks_year
        diff = m(counted) - m(reported)
        if diff: change += diff; _adjust(ctx, 'OFFICER-EDGE-CASES', st, cc, diff, f"Officer limits for {weeks.normalize():f} weeks served" + (', unpaid officer at the minimum' if o.get('unpaid') else ''))
    return {'change': m(change)}


@rule('NON-PAYROLL-BASIS')
def non_payroll_basis(ctx, inputs, params):
    """Turns a count of vehicles, volunteers or athlete weeks into the payroll the state sets for it. Seats and per capita have no amount loaded, so they go to review."""
    ITEM = {'vehicle': 'payroll_per_vehicle_7370', 'volunteer': 'volunteer_ambulance_minimum', 'athlete_week': 'athlete_weekly_maximum'}
    added = D(0)
    for u in inputs['units']:
        st, kind, cc = u['state'], u['unit'], u.get('class_code')
        item = ITEM.get(kind)
        if item and kind == 'vehicle' and u.get('operation') in ('employee_operated', 'leased'): item += '_' + u['operation']
        row = _row(params, 'state_misc_values', st, item=item) if item else None
        if not row:
            _review(ctx, 'NON-PAYROLL-BASIS', f'{st}-{kind}', f"The payroll for a {kind.replace('_', ' ')} basis in {st} is not loaded in the reference tables"); continue
        per = row['value']
        if kind == 'athlete_week' and u.get('weekly_pay') is not None: per = min(per, _d(u['weekly_pay']))
        amt = m(_d(u['count']) * per)
        added += amt; _adjust(ctx, 'NON-PAYROLL-BASIS', st, cc, amt, f"{u['count']} {kind.replace('_', ' ')} at {per}")
    return {'added': m(added)}


@rule('NY-PAYROLL-LIMITATION')
def ny_payroll_limitation(ctx, inputs, params):
    """Caps each employee's weekly pay at the New York limit, in eligible construction classes, after every other inclusion and exclusion. One and two family residential work is not capped."""
    cap_row = _row(params, 'ny_payroll_limitation', 'NY'); removed = D(0)
    if not cap_row: return {}
    for w in inputs['weekly_pay']:
        if w.get('project_type') == 'one_two_family_residential': continue
        cls = params.lookup('class_codes', state='NY', class_code=w['class_code'])
        if not cls:
            _review(ctx, 'NY-PAYROLL-LIMITATION', w['class_code'], f"Class {w['class_code']} is not in the New York class table, so the rule cannot tell whether the weekly limit applies"); continue
        if cls[0]['industry_group'] != 'Contracting': continue
        over = _d(w['amount']) - cap_row['weekly_cap']
        if over > 0: removed += m(over); _adjust(ctx, 'NY-PAYROLL-LIMITATION', 'NY', w['class_code'], -m(over), f"Weekly pay above {cap_row['weekly_cap']}")
    return {'excluded': m(removed), 'weekly_cap': cap_row['weekly_cap'], 'territory_differential': cap_row['territory_differential']}


@rule('TELECOMMUTER-8871')
def telecommuter_8871(ctx, inputs, params):
    """Moves a clerical telecommuter from code 8810 to code 8871, where the state has adopted 8871 for the policy date, the employee telecommutes enough of the time,
    and the basic class of the business does not include clerical."""
    moved = D(0)
    for t in inputs['telecommuters']:
        st, amt = t['state'], _d(t['amount'])
        applies = _row(params, 'telecommuter_rules', st, rule_id='applies')
        if applies and applies['value'] != 'true': continue
        if t.get('basic_class_includes_clerical'): continue
        floor = params.lookup('telecommuter_rules', state=st, rule_id='minimum_telecommute_share_percent')
        share = _d(t['telecommute_share_percent'])
        if floor: ok = share >= _d(floor[0]['value'])                  # a state order that says "at least"
        else: ok = share > 50 if _row(params, 'telecommuter_rules', st, rule_id='more_than_half_time_clerical_at_home')['value'] == 'true' else False
        if not ok: continue
        moved += amt
        _adjust(ctx, 'TELECOMMUTER-8871', st, '8810', -m(amt), f'Clerical telecommuter moved out of 8810'); _adjust(ctx, 'TELECOMMUTER-8871', st, '8871', m(amt), 'Clerical telecommuter, code 8871')
    return {'moved': m(moved)}
