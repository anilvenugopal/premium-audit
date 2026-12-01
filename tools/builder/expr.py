"""The expression language of rule records and decision tables, defined in reference/rules/EXPRESSIONS.md.

Values: payload paths and parameter columns (names joined by dots), and literals of type decimal, integer, date, string and boolean.
Operators: + - * /, comparisons, and, or, not, in. Functions: min, max, sum, round, days_between, weeks_between, prorate, lookup.
Arithmetic is Decimal, never binary floating point. There are no loops, assignments, user functions, or file or network access.
The parser rejects anything outside this list, so a record can never run arbitrary code.
"""
import re, datetime as dt
from decimal import Decimal as D, ROUND_HALF_UP

class ExpressionError(ValueError): pass

TOKEN = re.compile(r"""\s*(?:(?P<date>\d{4}-\d{2}-\d{2})|(?P<num>\d+(?:\.\d+)?)|(?P<str>'[^']*')|(?P<op><=|>=|==|!=|[-+*/<>(),\[\]])|(?P<name>[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*))""")
KEYWORDS = {'and', 'or', 'not', 'in', 'true', 'false'}
FUNCTIONS = {'min', 'max', 'sum', 'round', 'days_between', 'weeks_between', 'prorate', 'lookup'}

def tokenize(text):
    pos, out = 0, []
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos: raise ExpressionError(f'cannot read the expression at: {text[pos:pos + 20]!r}')
        pos = m.end(); kind = m.lastgroup; out.append((kind, m.group(kind)))
    return out

class Parser:
    def __init__(self, text): self.t = tokenize(text); self.i = 0
    def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, None)
    def take(self, val=None):
        k, v = self.peek()
        if k is None or (val is not None and v != val): raise ExpressionError(f'expected {val!r}, found {v!r}')
        self.i += 1; return k, v
    def parse(self):
        node = self.or_();
        if self.i != len(self.t): raise ExpressionError(f'unexpected {self.peek()[1]!r}')
        return node
    def or_(self):
        n = self.and_()
        while self.peek() == ('name', 'or'): self.take(); n = ('or', n, self.and_())
        return n
    def and_(self):
        n = self.not_()
        while self.peek() == ('name', 'and'): self.take(); n = ('and', n, self.not_())
        return n
    def not_(self):
        if self.peek() == ('name', 'not'): self.take(); return ('not', self.not_())
        return self.cmp()
    def cmp(self):
        n = self.add(); k, v = self.peek()
        if (k == 'op' and v in ('<', '<=', '>', '>=', '==', '!=')) or (k == 'name' and v == 'in'): self.take(); return ('cmp', v, n, self.add())
        return n
    def add(self):
        n = self.mul()
        while self.peek()[0] == 'op' and self.peek()[1] in '+-': _, o = self.take(); n = ('bin', o, n, self.mul())
        return n
    def mul(self):
        n = self.unary()
        while self.peek()[0] == 'op' and self.peek()[1] in '*/': _, o = self.take(); n = ('bin', o, n, self.unary())
        return n
    def unary(self):
        if self.peek() == ('op', '-'): self.take(); return ('neg', self.unary())
        return self.atom()
    def atom(self):
        k, v = self.take()
        if k == 'num': return ('lit', D(v))
        if k == 'str': return ('lit', v[1:-1])
        if k == 'date': return ('lit', dt.date.fromisoformat(v))
        if k == 'op' and v == '(': n = self.or_(); self.take(')'); return n
        if k == 'op' and v == '[':
            items = []
            while self.peek() != ('op', ']'):
                items.append(self.or_())
                if self.peek() == ('op', ','): self.take()
                elif self.peek() != ('op', ']'): raise ExpressionError('items of a list are separated by commas')
            self.take(']'); return ('list', items)
        if k == 'name':
            if v in ('true', 'false'): return ('lit', v == 'true')
            if v in KEYWORDS: raise ExpressionError(f'{v!r} is not allowed here')
            if self.peek() == ('op', '('):
                if v not in FUNCTIONS: raise ExpressionError(f'function {v!r} is not allowed')
                self.take(); args = []
                while self.peek() != ('op', ')'):
                    args.append(self.or_())
                    if self.peek() == ('op', ','): self.take()
                    elif self.peek() != ('op', ')'): raise ExpressionError('arguments are separated by commas')
                self.take(')'); return ('call', v, args)
            return ('path', v)
        raise ExpressionError(f'unexpected {v!r}')

def parse(text): return Parser(text).parse()

def paths(text):
    """The payload paths and parameter columns an expression reads."""
    out = []
    def walk(n):
        if n[0] == 'path': out.append(n[1])
        elif n[0] in ('and', 'or', 'bin', 'cmp'): [walk(x) for x in n[-2:]]
        elif n[0] in ('not', 'neg'): walk(n[1])
        elif n[0] == 'call': [walk(x) for x in n[2]]
        elif n[0] == 'list': [walk(x) for x in n[1]]
    walk(parse(text)); return out

def _num(x):
    if isinstance(x, bool) or not isinstance(x, (int, D, float)): return x
    return x if isinstance(x, D) else D(str(x))

def evaluate(node, ctx):
    k = node[0]
    if k == 'lit': return node[1]
    if k == 'path':
        cur = ctx
        for part in node[1].split('.'):
            if not isinstance(cur, dict) or part not in cur: raise ExpressionError(f'no value for {node[1]!r}')
            cur = cur[part]
        return _num(cur)
    if k == 'list': return [evaluate(x, ctx) for x in node[1]]
    if k == 'neg': return -evaluate(node[1], ctx)
    if k == 'not': return not evaluate(node[1], ctx)
    if k == 'and': return bool(evaluate(node[1], ctx)) and bool(evaluate(node[2], ctx))
    if k == 'or': return bool(evaluate(node[1], ctx)) or bool(evaluate(node[2], ctx))
    if k == 'bin':
        a, b = evaluate(node[2], ctx), evaluate(node[3], ctx)
        return {'+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b, '/': lambda: a / b}[node[1]]()
    if k == 'cmp':
        a, b = evaluate(node[2], ctx), evaluate(node[3], ctx)
        return {'<': lambda: a < b, '<=': lambda: a <= b, '>': lambda: a > b, '>=': lambda: a >= b, '==': lambda: a == b, '!=': lambda: a != b, 'in': lambda: a in b}[node[1]]()
    if k == 'call':
        args = [evaluate(x, ctx) for x in node[2]]; f = node[1]
        if f == 'min': return min(args)
        if f == 'max': return max(args)
        if f == 'sum': return sum(args[0] if len(args) == 1 and isinstance(args[0], list) else args, D(0))
        if f == 'round': return args[0].quantize(D(1).scaleb(-int(args[1])), rounding=ROUND_HALF_UP)
        if f == 'days_between': return D((args[1] - args[0]).days)
        if f == 'weeks_between': return D((args[1] - args[0]).days) / D(7)
        if f == 'prorate': return args[0] * args[1] / args[2]
        if f == 'lookup':
            fn = ctx.get('__lookup__')
            if not fn: raise ExpressionError('lookup needs a reference pack')
            return _num(fn(args[0], args[1]))
    raise ExpressionError(f'cannot evaluate {node[0]!r}')

def run(text, ctx): return evaluate(parse(text), ctx)
