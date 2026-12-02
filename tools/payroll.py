"""Builds a year of payroll from people, schedules and pay rules. Every document is printed from these rows."""
import datetime as dt
from common import m, D

SS_RATE, MED_RATE = D('0.062'), D('0.0145')
SS_BASE = {2024: D('168600'), 2025: D('176100'), 2026: D('184500')}  # Social Security wage base by year

def biweekly(first, last):
    d = first
    while d <= last:
        yield d; d += dt.timedelta(days=14)

def quarter(d): return f"{d.year}-Q{(d.month - 1) // 3 + 1}"

def build(people, pay_dates, rng, season=None, extras=None):
    """people: dicts with id, name, ssn, dept, kind ('hourly'|'salary'), rate, hire, term, k401 (fraction), fed (fraction), state_rate.
    season(date) -> overtime hours expected per period for field staff. extras: list of (pay_date, emp_id, kind, amount, memo, component, detail).
    kind is bonus, retro, void, or component. A component row carries a pay component other than a bonus (a company car, relocation pay, severance), shown in the Bonus/Other
    column and counted in gross pay. Its row names the component and its detail."""
    rows, ytd_ss = [], {}
    for pdate in pay_dates:
        for p in people:
            if p.get('hire') and pdate < p['hire']: continue
            if p.get('term') and pdate > p['term'] + dt.timedelta(days=p.get('final_pay_days', 13)): continue
            if p['kind'] == 'hourly':
                reg_h = D(80) if not p.get('part_time') else D(rng.choice([40, 44, 48]))
                if p.get('field') and rng.random() < 0.18: reg_h -= D(rng.choice([8, 16]))  # weather days
                ot_h = D(season(pdate)) if (season and p.get('field')) else D(0)
                if ot_h: ot_h = max(D(0), ot_h + D(rng.choice([-4, -2, 0, 0, 2, 4])))
                reg = m(reg_h * D(str(p['rate']))); ot = m(ot_h * D(str(p['rate'])) * D('1.5'))
            else:
                reg_h, ot_h, reg, ot = D(80), D(0), m(D(str(p['rate'])) / 26), D('0.00')
            rows.append(_row(pdate, p, reg_h, ot_h, reg, ot, D('0.00'), ''))
        for e in (extras or []):
            if e[0] == pdate:
                p = next(x for x in people if x['id'] == e[1])
                bonus = m(e[3]) if e[2] in ('bonus', 'retro', 'component') else D('0.00')
                r = _row(pdate, p, D(0), D(0), D('0.00'), D('0.00'), bonus, e[4])
                if e[2] == 'void':
                    src = next(x for x in reversed(rows) if x['emp_id'] == p['id'] and x['pay_date'] < pdate and x['memo'] == '')
                    r = {k: (-v if isinstance(v, D) else v) for k, v in src.items()}; r.update(pay_date=pdate, memo=e[4], check_type='void')
                    rows.append(r)
                    r2 = dict(src); r2.update(pay_date=pdate, memo='Reissue of voided check', check_type='manual')
                    rows.append(r2); continue
                r['check_type'] = 'retro' if e[2] == 'retro' else 'bonus'
                if e[2] == 'component': r['component'], r['detail'] = e[5], e[6] or ''
                rows.append(r)
    ytd = {}
    for r in sorted(rows, key=lambda r: r['pay_date']):
        r['quarter'] = quarter(r['pay_date'])
        k = (r['emp_id'], r['pay_date'].year); base = SS_BASE[r['pay_date'].year]; prior = ytd.get(k, D(0))
        sw = r['gross'] + r.get('tips', D(0))
        r['ss_wages'] = max(D(0), min(sw, base - prior)) if sw >= 0 else sw
        r['ss_wh'] = m(r['ss_wages'] * SS_RATE); ytd[k] = prior + sw
        r['net'] = r['gross'] - r['k401'] - r['fed_wh'] - r['ss_wh'] - r['med_wh'] - r['state_wh']
    return rows

def _row(pdate, p, reg_h, ot_h, reg, ot, bonus, memo, rng=None):
    hours = reg_h + ot_h
    # Tips reported by the employee are wages for tax purposes but are not paid through payroll.
    tips = m(hours * D(str(p.get('tips_per_hour', 0)))) if hours else D('0.00')
    # Service charges and automatic gratuities distributed to staff are paid through payroll as wages.
    svc = m(hours * D(str(p.get('service_charge_per_hour', 0)))) if hours else D('0.00')
    gross = reg + ot + bonus + svc
    k401 = m(gross * D(str(p.get('k401', 0))))
    fed = m((gross + tips - k401) * D(str(p.get('fed', 0.09))))
    ss, med = m((gross + tips) * SS_RATE), m((gross + tips) * MED_RATE)
    st = m((gross - k401) * D(str(p.get('state_rate', 0.0519))))
    return {'pay_date': pdate, 'emp_id': p['id'], 'name': p['name'], 'ssn': p['ssn'], 'dept': p['dept'], 'reg_hours': reg_h, 'ot_hours': ot_h,
            'reg_pay': reg, 'ot_pay': ot, 'bonus': bonus, 'gross': gross, 'k401': k401, 'fed_wh': fed, 'ss_wh': ss, 'med_wh': med,
            'state_wh': st, 'tips': tips, 'service_charge': svc, 'net': gross - k401 - fed - ss - med - st, 'memo': memo, 'check_type': 'regular'}

def by_quarter(rows, fn=lambda r: True):
    out = {}
    for r in rows:
        if fn(r):
            q = out.setdefault(r['quarter'], {k: D('0') for k in ('gross', 'ss_wages', 'k401', 'fed_wh', 'ss_wh', 'med_wh', 'state_wh', 'ot_pay', 'reg_pay', 'bonus', 'tips', 'service_charge')})
            for k in q: q[k] += r[k]
    return out
