"""Rule records, rule sets and the rule engine of the answer key.

Every rule has one record in reference/rules/<rule_id>.yaml. The record holds the rule's details: its authority, dates, inputs, parameters
and outputs. An answer-key function is bound to its record by @rule("<rule_id>") and holds the body only. At start-up the catalogue loads
every record, validates it, and refuses to run if a record has no function or a function has no record.

The engine runs the rules in a fixed order: by kind, then by depends_on, then by sequence, then by rule id. It selects each rule's version,
gives the function the parameter rows it may read, and writes a trace entry for every run. The trace comes from what the engine saw the
rule read and write. Nothing in it is typed in.
"""
import os, re, json, glob, hashlib, datetime as dt, contextlib
import yaml
from jsonschema import Draft202012Validator
import expr

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
RULES_DIR = os.path.join(ROOT, 'reference', 'rules')
SCHEMA_FILE = os.path.join(ROOT, 'schemas', 'rule_record.v0.1.schema.json')
STAGES = ['date_check', 'check', 'classification', 'exposure_adjustment', 'finding', 'premium_step', 'outcome', 'collectability']
REGISTRY = {}

class RuleError(RuntimeError): pass

def rule(rule_id):
    """Binds an answer-key function to the record with this id. The function holds the body only."""
    def wrap(fn):
        if rule_id in REGISTRY and REGISTRY[rule_id].__qualname__ != fn.__qualname__: raise RuleError(f'rule {rule_id} is bound twice')
        REGISTRY[rule_id] = fn; fn.rule_id = rule_id; return fn
    return wrap

def load_yaml(path): return yaml.safe_load(open(path))

class Catalogue:
    """Every rule record, validated."""
    def __init__(self, directory=RULES_DIR):
        self.dir = directory; self.records = {}; self.errors = []
        validator = Draft202012Validator(json.load(open(SCHEMA_FILE)))
        for f in sorted(glob.glob(os.path.join(directory, '*.yaml'))):
            rec = load_yaml(f)
            for e in validator.iter_errors(rec): self.errors.append(f'{os.path.basename(f)}: {"/".join(str(p) for p in e.path)}: {e.message[:140]}')
            if isinstance(rec, dict) and 'id' in rec:
                if rec['id'] in self.records: self.errors.append(f"{rec['id']}: two records share the id")
                self.records[rec['id']] = rec; rec['_file'] = f
        self._hash = None

    def bound(self):
        """Raises if a record has no function or a function has no record."""
        missing = sorted(set(self.records) - set(REGISTRY)); extra = sorted(set(REGISTRY) - set(self.records))
        if missing or extra or self.errors: raise RuleError(f'catalogue mismatch. Records with no function: {missing}. Functions with no record: {extra}. Record errors: {self.errors[:5]}')
        for rid, fn in REGISTRY.items():
            named = self.records[rid].get('function')
            if named != f'tools/builder/{fn.__module__}.py::{fn.__name__}': raise RuleError(f"{rid}: the record names {named} but the function bound to it is tools/builder/{fn.__module__}.py::{fn.__name__}")

    def content_hash(self):
        """The content hash of every record, decision table and reference table."""
        if self._hash: return self._hash
        h = hashlib.sha256(); files = sorted(glob.glob(os.path.join(self.dir, '*.yaml')) + glob.glob(os.path.join(self.dir, 'tables', '*.csv')) + glob.glob(os.path.join(ROOT, 'reference', 'data', '*.csv')))
        for f in files: h.update(os.path.relpath(f, ROOT).encode()); h.update(open(f, 'rb').read())
        self._hash = 'sha256:' + h.hexdigest(); return self._hash

    def ruleset(self):
        """The rule set this catalogue is: its id from RULESETS.md when the content hash is published there, and its content hash."""
        h = self.content_hash(); rid = 'RS-UNPUBLISHED'; p = os.path.join(self.dir, 'RULESETS.md')
        if os.path.exists(p):
            for line in open(p):
                cells = [c.strip() for c in line.strip().strip('|').split('|')]
                if len(cells) >= 2 and cells[1] == h: rid = cells[0]
        return {'id': rid, 'content_hash': h}

    def order(self, kind, ids=None):
        """The rules of one kind in the order they run: by depends_on, then sequence, then id."""
        ids = [i for i in (ids or self.records) if self.records[i]['kind'] == kind]
        done, out = set(), []
        key = lambda i: (self.records[i].get('sequence', 10 ** 6), i)
        pending = sorted(ids, key=key)
        while pending:
            ready = [i for i in pending if all(d in done or d not in ids for d in self.records[i].get('depends_on', []))]
            if not ready: raise RuleError(f'depends_on has a cycle among {pending}')
            nxt = ready[0]; out.append(nxt); done.add(nxt); pending.remove(nxt)
        return out

    def select(self, rule_id, state, dates, facts=None):
        """The version of a rule that applies: by jurisdiction, by the date its effective_basis names, then by its applies_when."""
        rec = self.records[rule_id]; st = rec['jurisdiction']['states']
        if st != 'all' and state not in st: return None, None
        for v in rec['versions']:
            basis = v['effective_basis']; d = dates.get(basis)
            if d is None: raise RuleError(f'{rule_id}: no {basis} given to select a version')
            if d >= dt.date.fromisoformat(str(v['effective_from'])) and (v.get('effective_to') in (None, '') or d < dt.date.fromisoformat(str(v['effective_to']))):
                cond = v.get('applies_when')
                if cond and cond != 'true' and not expr.run(cond, facts or {}): continue
                return v, d
        return None, None

class ParamReader:
    """Gives a rule the reference rows it may read, and remembers which rows it read."""
    def __init__(self, pack, on, declared, log):
        self.pack, self.on, self.declared, self.log = pack, on, declared, log; self.ver = None
    def _check(self, table):
        if table not in self.declared: raise RuleError(f'the rule reads {table}, which its record does not declare')
    def lookup(self, table, **keys):
        self._check(table); rows = self.pack.lookup(table, self.on, **keys)
        for r in rows: self._log(table, r)
        return rows
    def one(self, table, **keys):
        self._check(table); r = self.pack.one(table, self.on, **keys); self._log(table, r); return r
    def value(self, table, column='value', **keys): return self.one(table, **keys)[column]
    def touch(self, table, **keys):
        """Records that the rule read a row that the engine's own lookups already used."""
        self.one(table, **keys)
    def _log(self, table, r):
        m = self.pack.tables[table]; k = {c: str(r[c]) for c in m['key'] if r.get(c) is not None}
        e = {'table': table, 'key': k}
        if e not in self.log: self.log.append(e)

class Inputs(dict):
    """The facts a rule reads, by name. A name the record does not declare is an error."""
    def __init__(self, given, declared, rid): super().__init__(given); self._declared, self._rid = declared, rid
    def __getitem__(self, k):
        if k not in self._declared: raise RuleError(f'{self._rid} reads input {k!r}, which its record does not declare')
        return super().__getitem__(k)
    def get(self, k, default=None):
        if k not in self._declared: raise RuleError(f'{self._rid} reads input {k!r}, which its record does not declare')
        return super().get(k, default)

class Engine:
    def __init__(self, catalogue, pack, dates, facts=None):
        catalogue.bound(); self.cat, self.pack, self.dates, self.facts = catalogue, pack, dates, facts or {}
        self.trace = []; self.tracing = True

    @contextlib.contextmanager
    def quiet(self):
        """Runs rules without writing trace entries, as when the answer key recomputes premium to size a finding."""
        old = self.tracing; self.tracing = False
        try: yield
        finally: self.tracing = old

    def run(self, rule_id, ctx, **given):
        """Runs one rule: selects its version, gives it its parameters and inputs, and records what it read and wrote."""
        rec = self.cat.records[rule_id]; state = self.facts.get('state')
        ver, selected = self.cat.select(rule_id, state, self.dates, self.facts)
        if ver is None: return None
        declared = {i['name']: i for i in ver.get('inputs', []) if 'name' in i}
        for name, spec_ in declared.items():
            if spec_.get('required', True) and given.get(name) is None and spec_.get('when_missing', 'hold') in ('skip', 'hold', 'request_records'):
                ctx.acc.setdefault('missing', []).append({'rule': rule_id, 'input': name, 'when_missing': spec_.get('when_missing', 'hold')})
                if spec_.get('when_missing', 'hold') == 'skip': return None
                if spec_.get('when_missing', 'hold') in ('hold', 'request_records'): return self._entry(rule_id, ver, selected, [], {'held': name}, rec, ctx, held=True)
        log = []; params = ParamReader(self.pack, self.dates['policy_effective_date'], {p['table'] for p in ver.get('parameters', [])}, log); params.ver = ver
        before = {k: len(v) for k, v in ctx.acc.items() if isinstance(v, list)}
        facts = REGISTRY[rule_id](ctx, Inputs(given, set(declared), rule_id), params) or {}
        out = {k: len(v) - before.get(k, 0) for k, v in ctx.acc.items() if isinstance(v, list) and len(v) != before.get(k, 0)}
        out.update({k: v for k, v in facts.items()})
        return self._entry(rule_id, ver, selected, log, out, rec, ctx)

    def _entry(self, rule_id, ver, selected, log, out, rec, ctx, held=False):
        if not self.tracing: return out
        tpl = rec.get('explanation_template') or rec['title']
        class Safe(dict):
            def __missing__(self, k): return '0'
        entry = {'rule_id': rule_id, 'version': ver['version'], 'inputs': [{'path': i['path']} for i in ver.get('inputs', [])],
                 'parameters': sorted(log, key=lambda e: (e['table'], json.dumps(e['key'], sort_keys=True))), 'selected_by': {'date': selected.isoformat(), 'basis': ver['effective_basis']},
                 'output': {k: (str(v) if not isinstance(v, (int, float, bool, str)) else v) for k, v in out.items()}, 'explanation': tpl.format_map(Safe({k: v for k, v in out.items()}))}
        if held: entry['held'] = True
        self.trace.append(entry); return out

def resolve_inputs(trace, payload):
    """Fills each trace entry's inputs from the payload: for each input path, how many values it holds, the dates they cover and the records they come from."""
    def walk(o, parts, acc):
        if not parts:
            acc.append(o); return
        p = parts[0]; m = re.fullmatch(r'([A-Za-z_0-9]+)(\[\*\])?', p)
        if not m or not isinstance(o, dict) or m[1] not in o: return
        v = o[m[1]]
        if m[2]:
            for x in (v if isinstance(v, list) else []): walk(x, parts[1:], acc)
        else: walk(v, parts[1:], acc)
    def leaves(o, acc):
        if isinstance(o, dict):
            if 'status' in o and 'source' in o and 'valid' in o: acc.append(o)
            else: [leaves(x, acc) for x in o.values()]
        elif isinstance(o, list): [leaves(x, acc) for x in o]
    for e in trace:
        res = []
        for i in e['inputs']:
            hit = []; walk(payload, i['path'].split('.'), hit); vals = []; [leaves(h, vals) for h in hit]
            vals = [v for v in vals if v.get('status') == 'stated']
            lo = [v['valid'].get('from') or v['valid'].get('as_of') for v in vals if v.get('valid') and v['valid'].get('kind') != 'unknown']
            hi = [v['valid'].get('to') or v['valid'].get('as_of') for v in vals if v.get('valid') and v['valid'].get('kind') != 'unknown']
            docs = sorted({v['source'].get('document_id') or p.get('document_id') for v in vals for p in ([v['source']] + list(v['source'].get('parts', []))) if (v.get('source') or {}) and (p.get('document_id'))} - {None})
            res.append({'path': i['path'], 'values': len(vals), **({'from': min(lo), 'to': max(hi)} if lo else {}), 'documents': docs[:20]})
        e['inputs'] = res
    return trace

def decision_table(path, ctx_vars, on):
    """The first row of a dated decision table whose dates contain the date and whose condition is true, with its formula applied."""
    import csv
    rows = list(csv.DictReader(open(path)))
    if not rows or rows[-1]['condition'].strip() != 'true': raise RuleError(f'{os.path.basename(path)}: the last row must have the condition true')
    for r in sorted(rows, key=lambda r: r['row_id']):
        if dt.date.fromisoformat(r['effective_from']) <= on and (not r['effective_to'] or on <= dt.date.fromisoformat(r['effective_to'])) and expr.run(r['condition'], ctx_vars):
            return r['row_id'], expr.run(r['formula'], ctx_vars)
    raise RuleError(f'{os.path.basename(path)}: no row applies')


def trace_entry(cat, rule_id, on, out, params=None):
    """A trace entry for a rule that ran outside the engine's loop, such as the date check, which reads the finished payload."""
    rec = cat.records[rule_id]; ver, selected = cat.select(rule_id, None, {'policy_effective_date': on})
    class Safe(dict):
        def __missing__(self, k): return '0'
    return {'rule_id': rule_id, 'version': ver['version'], 'inputs': [{'path': i['path']} for i in ver.get('inputs', [])], 'parameters': params or [],
            'selected_by': {'date': selected.isoformat(), 'basis': ver['effective_basis']}, 'output': out, 'explanation': rec['explanation_template'].format_map(Safe(out))}

class LoggedPack:
    """Wraps a reference pack and records each date rule that is read."""
    def __init__(self, pack): self.pack, self.log = pack, []
    def date_rule(self, rule_id, on):
        r = self.pack.one('date_rules', on, rule_id=rule_id); self.log.append({'table': 'date_rules', 'key': {'rule_id': rule_id, 'effective_from': str(r['effective_from'])}}); return r['value']
