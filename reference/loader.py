"""Metadata-driven loader for the reference pack. Reads every table from its metadata, validates it, and answers effective-dated lookups."""
import csv, json, os, datetime as dt
from decimal import Decimal, InvalidOperation

class ReferencePack:
    def __init__(self, root):
        self.root = root
        self.meta = json.load(open(os.path.join(root, 'metadata', 'dataset.json')))
        self.code_lists = {f[:-5]: set(json.load(open(os.path.join(root, 'metadata', 'code_lists', f)))['values'])
                           for f in os.listdir(os.path.join(root, 'metadata', 'code_lists'))}
        self.tables, self.rows = {}, {}
        for t in self.meta['tables']:
            m = json.load(open(os.path.join(root, t))); self.tables[m['table']] = m
            self.rows[m['table']] = [self._typed(m, r) for r in csv.DictReader(open(os.path.join(root, m['file'])))]

    def _typed(self, m, r):
        out = {}
        for c in m['columns']:
            v = r.get(c['name'], '')
            if v == '': out[c['name']] = None; continue
            t = c['type']
            out[c['name']] = (Decimal(v) if t == 'decimal' else int(v) if t == 'integer' else dt.date.fromisoformat(v) if t == 'date'
                              else v.lower() == 'true' if t == 'boolean' else v)
        return out

    def validate(self):
        """Returns a list of problems: missing required values, unknown codes, bad types, duplicate keys, overlapping effective periods."""
        errors = []
        for name, m in self.tables.items():
            raw = list(csv.DictReader(open(os.path.join(self.root, m['file']))))
            header = set(raw[0].keys()) if raw else set()
            for c in m['columns']:
                if c['name'] not in header and raw: errors.append(f'{name}: column {c["name"]} missing from file')
            for i, r in enumerate(raw, start=2):
                for c in m['columns']:
                    v = r.get(c['name'], '')
                    if c['required'] and v == '': errors.append(f'{name} row {i}: {c["name"]} is required')
                    if v and c.get('code_list') and c['code_list'] not in self.code_lists: errors.append(f'{name}: code list {c["code_list"]} missing')
                    if v and c.get('code_list') and v not in self.code_lists.get(c['code_list'], set()): errors.append(f'{name} row {i}: {c["name"]} value {v} not in {c["code_list"]}')
                    if v and c['type'] == 'decimal':
                        try: Decimal(v)
                        except InvalidOperation: errors.append(f'{name} row {i}: {c["name"]} is not a decimal')
                    if v and c['type'] == 'date':
                        try: dt.date.fromisoformat(v)
                        except ValueError: errors.append(f'{name} row {i}: {c["name"]} is not a date')
            keyed = {}
            for r in self.rows[name]:
                k = tuple(r[c] for c in m['key'] if c != 'effective_date')
                keyed.setdefault(k, []).append(r)
            for k, rs in keyed.items():
                if not m['effective_dated']:
                    if len(rs) > 1: errors.append(f'{name}: duplicate key {k}')
                    continue
                rs = sorted(rs, key=lambda r: r['effective_date'])
                for a, b in zip(rs, rs[1:]):
                    if a['expiration_date'] is None or a['expiration_date'] >= b['effective_date']: errors.append(f'{name}: overlapping periods for {k}')
        return errors

    def lookup(self, table, as_of, **keys):
        """Rows of a table that match the keys and are in force on the given policy effective date."""
        as_of = as_of if isinstance(as_of, dt.date) else dt.date.fromisoformat(as_of)
        m = self.tables[table]; out = []
        for r in self.rows[table]:
            if any(r.get(k) != v for k, v in keys.items()): continue
            if m['effective_dated'] and not (r['effective_date'] <= as_of and (r['expiration_date'] is None or as_of <= r['expiration_date'])): continue
            out.append(r)
        return out

    def one(self, table, as_of, **keys):
        rs = self.lookup(table, as_of, **keys)
        if len(rs) != 1: raise LookupError(f'{table} {keys} on {as_of}: {len(rs)} rows')
        return rs[0]

    def date_rule(self, rule_id, on):
        """The value of a date rule on a date. Rows carry effective_from and effective_to, the release 2 convention."""
        on = on if isinstance(on, dt.date) else dt.date.fromisoformat(on)
        rows = [r for r in self.rows['date_rules'] if r['rule_id'] == rule_id and r['effective_from'] <= on and (r['effective_to'] is None or on <= r['effective_to'])]
        if len(rows) != 1: raise LookupError(f'date_rules {rule_id} on {on}: {len(rows)} rows')
        return rows[0]['value']

    def carrier_rate(self, carrier, state, class_code, as_of):
        """Carrier rate per 100 of payroll. Loss cost and pure premium states: the bureau value times the carrier multiplier.
        Rate states: the bureau rate times one plus the carrier deviation. Rounded to the places the carrier files."""
        from decimal import ROUND_HALF_UP
        row = self.one('loss_costs', as_of, state=state, class_code=class_code)
        if not row['published']: raise LookupError(f'{state} {class_code}: no value published')
        places = int(self.carrier_value(carrier, state, 'rate_rounding_places', as_of))
        if row['value_type'] == 'rate': factor = 1 + self.carrier_value(carrier, state, 'rate_deviation', as_of)
        else: factor = self.carrier_value(carrier, state, 'loss_cost_multiplier', as_of)
        return (row['value'] * factor).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)

    def carrier_value(self, carrier, state, item, as_of):
        return self.one('carrier_rating_values', as_of, carrier=carrier, state=state, item=item)['value']

    def state_value(self, state, item, as_of):
        return self.one('state_misc_values', as_of, state=state, item=item)['value']

if __name__ == '__main__':
    import sys
    pack = ReferencePack(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    errs = pack.validate()
    print(f"{pack.meta['name']} {pack.meta['version']}: {sum(len(r) for r in pack.rows.values())} rows in {len(pack.tables)} tables, {len(errs)} problems")
    for e in errs: print('  ', e)
    for c, s, cl, d in [('Peachstate Mutual Insurance Company', 'GA', '5551', '2025-03-01'), ('Peachstate Mutual Insurance Company', 'GA', '5551', '2026-03-01'), ('Allegheny Atlantic Insurance Company', 'PA', '0953', '2026-04-01'), ('Allegheny Atlantic Insurance Company', 'NJ', '6005', '2026-01-01')]:
        print(f'  {s} {cl} on {d}: carrier rate {pack.carrier_rate(c, s, cl, d)}')
