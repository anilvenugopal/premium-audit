"""Checks that the reference pack holds every value each case will look up on its policy effective date, and lists rows still to confirm."""
import json, os, sys, datetime as dt, collections
root = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, f'{root}/reference'); from loader import ReferencePack
pack = ReferencePack(f'{root}/reference'); req = json.load(open(f'{root}/cases/requirements.json'))['cases']
problems = pack.validate(); lines, fails = [], 0
def check(label, fn):
    global fails
    try: v = fn(); return f'| {label} | yes | {v} |'
    except Exception as e: fails += 1; return f'| {label} | **no** | {str(e)[:90]} |'
for c in req:
    d, car = c['policy_effective_date'], c['carrier']
    lines.append(f"\n### {c['case']} {c['folder']}\n\n{c['line']}, policy effective {d}, {car}\n\n| Lookup | Present | Value |\n| --- | --- | --- |")
    for s, codes in c['states'].items():
        j = pack.one('jurisdictions', d, state=s)
        lines.append(f"| {s} jurisdiction | yes | {j['bureau']}, {j['pricing_type']}, cycle {j['loss_cost_cycle']} |")
        if c['line'] == 'WC':
            for cl in codes:
                lines.append(check(f'{s} {cl} class', lambda: pack.one('class_codes', d, state=s, class_code=cl)['phraseology']))
                lines.append(check(f'{s} {cl} carrier rate', lambda: pack.carrier_rate(car, s, cl, d)))
            lines.append(check(f'{s} expense constant', lambda: pack.carrier_value(car, s, 'expense_constant', d)))
            lines.append(check(f'{s} premium discount type A', lambda: f"{len(pack.lookup('premium_discount', d, carrier=car, state=s, table_type='type_a'))} bands"))
            lines.append(check(f'{s} premium algorithm', lambda: f"{len(pack.lookup('premium_algorithm', d, state=s))} steps"))
            lines.append(check(f'{s} officer limits', lambda: f"{len(pack.lookup('officer_limits', d, state=s))} rows"))
            lines.append(check(f'{s} overtime rule', lambda: pack.one('payroll_rules', d, state=s, rule_id='overtime_premium_excluded')['value']))
            lines.append(check(f'{s} noncompliance charge', lambda: (lambda r: f"{r['method']} {r['factor'] or ''}".strip())((pack.lookup('noncompliance', d, state=s) or pack.lookup('noncompliance', d, state='ALL'))[0])))
            if j['market'] == 'ncci': lines.append(check(f'{s} terrorism advisory loss cost', lambda: pack.state_value(s, 'terrorism_advisory_loss_cost', d)))
        else:
            for cl in codes:
                lines.append(check(f'{s} {cl} GL class', lambda: pack.one('gl_classes', d, class_code=cl)['premium_basis']))
                lines.append(check(f'{s} {cl} GL loss cost', lambda: pack.one('gl_loss_costs', d, state=s, class_code=cl)['premises_operations']))
            lines.append(check(f'{s} GL multiplier', lambda: pack.carrier_value(car, s, 'gl_loss_cost_multiplier', d)))
            lines.append(check('GL carrier rules', lambda: f"{len(pack.lookup('gl_carrier_rules', d, carrier=car))} rules"))
    if c['line'] == 'WC': lines.append(check('Rule 2-H minimums', lambda: f"{len(pack.lookup('subcontractor_minimums', d, state='ALL'))} types"))
    for s in c.get('stop_gap', []): lines.append(check(f'{s} stop gap rate', lambda: pack.carrier_value(car, s, 'stop_gap_rate', d)))
    if c.get('retro'):
        for s in c['states']: lines.append(check(f'{s} retro tax multiplier', lambda: pack.one('retro_tax_multipliers', d, state=s)['tax_multiplier']))
conf = collections.defaultdict(collections.Counter); counts = collections.defaultdict(collections.Counter)
for t, rows in pack.rows.items():
    for r in rows:
        counts[t][r['verified']] += 1
        if r['verified'] == 'needs_licensed_confirmation': conf[t][r['source']] += 1
vt = ['| Table | Rows | public_fact | needs_licensed_confirmation | design_decision |', '| --- | --- | --- | --- | --- |'] + [
    f"| {t} | {sum(c.values())} | {c['public_fact']} | {c['needs_licensed_confirmation']} | {c['design_decision']} |" for t, c in sorted(counts.items())]
NEW = ['overtime_rules', 'expense_allowance', 'el_increased_limits', 'waiver_of_subrogation', 'ny_payroll_limitation', 'construction_wage_credit', 'premium_credits', 'audit_clock', 'audit_type_rules', 'telecommuter_rules', 'gl_sales_items',
       'classification_rules', 'classification_correction', 'cancellation_rules', 'uslh_percentages', 'expense_constant_rules', 'statistical_reporting', 'gl_class_versions']
EXT = ['payroll_rules', 'state_misc_values', 'officer_limits', 'noncompliance']
def states_of(t):
    ss = sorted({r['state'] for r in pack.rows[t] if r.get('state')}); return 'no rows yet' if not pack.rows[t] else ', '.join(ss) if len(ss) <= 14 else f'{len(ss)} states'
newt = ['| Table | Rows | States |', '| --- | --- | --- |'] + [f"| {t} | {len(pack.rows[t])} | {states_of(t)} |" for t in NEW + EXT]
out = [f"# Reference pack coverage\n\nPack {pack.meta['name']} {pack.meta['version']}: {sum(len(r) for r in pack.rows.values())} rows in {len(pack.tables)} tables. Validation problems: {len(problems)}. Lookups with no row: {fails}.\n",
       "## Rows by how they are verified\n\nEvery row carries `verified`. public_fact: a public bureau page, filing or statute states the value. needs_licensed_confirmation: not yet confirmed against a licensed source, which includes figures set near published levels. design_decision: a value the project sets itself.\n"] + vt + [
       "\n## Release 2 tables and the states they cover\n\nThe first group is new in release 2. The second group is extended. A table with no rows yet has its structure in place and waits for values that the specification does not state.\n"] + newt + [
       "\n## Lookups by case"] + lines + ["\n## Rows still to confirm, by table and source\n\nThe structure of these rows is in place. Each source line gives the number of rows that rest on it. A value, code, wording, rule or unit needs checking against the licensed source."]
for t, items in sorted(conf.items()):
    out.append(f"\n### {t} ({sum(items.values())} rows)\n"); out += [f'- {x}: {n}' for x, n in sorted(items.items())]
manifest = json.load(open(f'{root}/cases/manifest.json'))['cases']; kinds, rules, per_case = collections.Counter(), collections.Counter(), []
for c in manifest:
    if c['status'] != 'built': continue
    dq = json.load(open(f"{root}/cases/{c['folder']}/expected/result.json")).get('data_quality', [])
    for d in dq: kinds[d['kind']] += 1; rules[d['rule']] += 1
    per_case.append(f"| {c['case']} | {len(dq)} | {', '.join(sorted({d['kind'] for d in dq}))} |")
out += ['\n## Defect coverage across built cases\n', '| Case | Issues | Kinds |', '| --- | --- | --- |'] + per_case
out += ['\n| Kind | Issues |', '| --- | --- |'] + [f'| {k} | {kinds.get(k, 0)} |' for k in ('missing', 'conflicting', 'duplicated', 'quality', 'corrected')]
out += ['\n| Rule | Issues |', '| --- | --- |'] + [f'| {r} | {rules.get(r, 0)} |' for r in range(1, 19)]
SYSTEM_RULES = (10, 11, 14, 15)
out += ['', 'Rules 10, 11, 14 and 15 govern the system\'s own handling (citations, masking of identifiers, model proposals, schema versions). Every case tests them, and no planted defect is needed.',
        '', 'Document rules with no issue yet: ' + (', '.join(str(r) for r in range(1, 19) if r not in SYSTEM_RULES and not rules.get(r)) or 'none')]
open(f'{root}/reference/COVERAGE.md', 'w').write('\n'.join(out) + '\n')
print(f'validation problems {len(problems)}, missing lookups {fails}, rows to confirm {sum(len(set(v)) for v in conf.values())}')
sys.exit(1 if (problems or fails) else 0)
