"""Answer-key rules for general liability exposure and coverage parts (release 2, work package 5, batch E).

The conventions are those of rules_payroll.py. The exposure rules write ctx.acc['gl_sales'], ctx.acc['gl_exposure'] and ctx.acc['gl_payroll']. The coverage rule writes
ctx.acc['charges'], premium steps in the form of the result. A rule never guesses: an item or class the tables do not hold goes to an auditor. No rate or amount is typed here.
"""
import re
from decimal import Decimal as D
from money import m
from rules import rule
from rules_payroll import _row, _review, _d
from rules_charges import _charge


@rule('GL-GROSS-SALES')
def gl_gross_sales(ctx, inputs, params):
    """Builds gross sales line by line from the ledger with the Rule 24 table. A line the table includes is added and a line it deducts is subtracted. Intercompany sales are included unless an endorsement removes them.
    Goods moved to the insured's own store count at wholesale value. A rental receipt is deducted from the products and completed operations base only."""
    s = inputs['sales']; added = deducted = pco_deducted = D(0); corrected = 0
    for e in s['ledger']:
        item = e['item']; row = _row(params, 'gl_sales_items', 'ALL', item=item) or next((r for r in params.lookup('gl_sales_items', state='ALL') if r['item'].startswith(item)), None)      # a ledger prints the start of a long item, which names it
        if not row: _review(ctx, 'GL-GROSS-SALES', item[:40].replace(' ', '-'), f'The ledger item "{item}" is not in the Rule 24 table, so its treatment cannot be set'); continue
        amt = _d(e['wholesale_value']) if e.get('wholesale_value') is not None else _d(e['amount'])
        if item.startswith('Intercompany') and s.get('intercompany_endorsement'): continue          # an endorsement removes the line, and nothing is deducted for it
        include = row['include']
        if e.get('include') is not None and bool(e['include']) != include: corrected += 1
        if include: added += amt
        elif row['base'] == 'products_completed_operations': pco_deducted += amt
        else: deducted += amt
    prem = m(added - deducted); ctx.acc['gl_sales'] = {'premises_operations_base': prem, 'products_completed_operations_base': m(added - deducted - pco_deducted)}
    return {'gross_sales': prem, 'products_base': m(added - deducted - pco_deducted), 'lines_corrected': corrected}


@rule('GL-AREA-ADMISSIONS-TOTAL-COST')
def gl_area_admissions_total_cost(ctx, inputs, params):
    """Finds the exposure of a class whose basis is area, admissions or total cost. Area counts every space, and excludes the part of a floor used for building maintenance or mechanical equipment only where that use is at least the
    table percentage of the floor. Admissions count every person admitted, paid or complimentary, except the insured's own employees. Total cost counts labor, materials and equipment whoever furnishes them, except finished equipment
    installed by a subcontractor that does no other work on it. The exposure is divided by the unit of the class, usually 1,000."""
    x = inputs['exposure']; st = x.get('state', 'ALL'); cls = _row(params, 'gl_classes', 'ALL', class_code=x['class_code'])
    if not cls: _review(ctx, 'GL-AREA-ADMISSIONS-TOTAL-COST', x['class_code'], f"General liability class {x['class_code']} is not in the class table"); return {}
    basis = cls['premium_basis']
    if basis == 'area':
        pct = _d(params.one('rule_parameters', rule_id='area_mechanical_exclusion_percent')['value']); total = D(0)
        for sp in x['spaces']:
            a, mech = _d(sp['area']), _d(sp.get('mechanical_area', 0)); total += a - (mech if a > 0 and mech * 100 >= a * pct else D(0))
    elif basis == 'admissions': total = _d(x['admissions']['total']) - _d(x['admissions'].get('employees', 0))
    elif basis == 'total_cost': total = sum((_d(c['amount']) for c in x['costs'] if not c.get('finished_equipment_by_sole_subcontractor')), D(0))
    else: _review(ctx, 'GL-AREA-ADMISSIONS-TOTAL-COST', f"{x['class_code']}-{basis}", f"The premium basis {basis.replace('_', ' ')} of class {x['class_code']} is not an area, admissions or total cost basis"); return {}
    unit = D(re.search(r'per ([\d,]+)', cls['basis_unit']).group(1).replace(',', ''))
    ctx.acc.setdefault('gl_exposure', []).append({'class_code': x['class_code'], 'basis': basis, 'exposure': m(total), 'units': total / unit})
    return {'basis': basis, 'exposure': m(total), 'units': (total / unit).quantize(D('0.001'))}


@rule('GL-PAYROLL-DEFINITION')
def gl_payroll_definition(ctx, inputs, params):
    """Counts general liability payroll: overtime premium is excluded in every state, and an executive officer, partner or sole proprietor counts at a flat amount for the weeks served.
    The carrier minimum premium applies separately to the premises and operations premium and to the products and completed operations premium."""
    weeks_year = _d(params.one('rule_parameters', rule_id='weeks_per_year')['value']); counted = D(0)
    for p in inputs['payroll']:
        if p['kind'] == 'employee': amt = _d(p['gross']) - _d(p.get('overtime_premium', 0))
        else: amt = _d(params.one('rule_parameters', rule_id=f"gl_flat_amount_{p['kind']}")['value']) * _d(p.get('weeks_served', weeks_year)) / weeks_year
        counted += m(amt)
    ctx.acc.setdefault('gl_payroll', []).append({'payroll': m(counted)}); topped = D(0)
    for sl in (inputs.get('sublines') or []):
        rows = params.lookup('carrier_rating_values', carrier=ctx.ev.carrier, state=sl['state'], item='gl_minimum_premium')
        if not rows: _review(ctx, 'GL-PAYROLL-DEFINITION', f"{sl['state']}-{sl['subline']}", f"{ctx.ev.carrier} has no general liability minimum premium for {sl['state']}"); continue
        short = m(rows[0]['value'] - _d(sl['premium']))
        if short > 0: topped += short; _charge(ctx, 'GL-PAYROLL-DEFINITION', 'minimum_premium', sl['state'], short, _d(sl['premium']), None, sl.get('class_code'), f"Minimum premium of the {sl['subline'].replace('_', ' ')} subline")
    return {'payroll': m(counted), 'minimum_added': m(topped)}


@rule('GL-COVERAGE-PARTS')
def gl_coverage_parts(ctx, inputs, params):
    """Prices the coverage parts that are not a class premium. Products and completed operations are charged only for a class whose products rating is separate, at the products loss cost and the carrier multiplier.
    Owners and contractors protective, additional insured, liquor liability and a per project aggregate use the table method. An if-any part is charged only when there is exposure."""
    total = D(0)
    for part in inputs['parts']:
        cov, st = part['coverage'], part['state']
        if cov == 'products_completed_operations':
            cls = _row(params, 'gl_classes', 'ALL', class_code=part['class_code'])
            if not cls: _review(ctx, 'GL-COVERAGE-PARTS', part['class_code'], f"General liability class {part['class_code']} is not in the class table"); continue
            if cls['products_rating'] == 'included': continue
            lc = params.lookup('gl_loss_costs', state=st, class_code=part['class_code']); lcm = params.lookup('carrier_rating_values', carrier=ctx.ev.carrier, state=st, item='gl_loss_cost_multiplier')
            if not lc or not lc[0]['products_completed_operations'] or not lcm: _review(ctx, 'GL-COVERAGE-PARTS', f"{st}-{part['class_code']}-products", f"The products and completed operations loss cost or the carrier multiplier for class {part['class_code']} in {st} is not loaded"); continue
            amt = m(_d(part['exposure']) / 1000 * lc[0]['products_completed_operations'] * lcm[0]['value']); total += amt
            _charge(ctx, 'GL-COVERAGE-PARTS', 'gl_class_premium', st, amt, _d(part['exposure']), lc[0]['products_completed_operations'], part['class_code'], 'Products and completed operations'); continue
        row = _row(params, 'gl_coverage_charges', st, coverage=cov)
        if not row: _review(ctx, 'GL-COVERAGE-PARTS', f'{st}-{cov}', f"The charge for {cov.replace('_', ' ')} in {st} is not in the reference tables"); continue
        n = _d(part.get('count', 1))
        if row['method'] == 'percent_of_premises_premium': amt = m(_d(part['premises_premium']) * row['value'] / 100)
        elif row['method'] == 'if_any_flat': amt = m(row['value']) if _d(part.get('exposure', 0)) > 0 else D(0)
        else: amt = m(row['value'] * n)
        if amt: total += amt; _charge(ctx, 'GL-COVERAGE-PARTS', 'gl_factors', st, amt, None, row['value'], None, cov.replace('_', ' ').capitalize())
    return {'charge': m(total)}
