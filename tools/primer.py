"""Section hashes of the primer extract that the rule records cite.

A section runs from its heading line to the line before the next heading of the same or a higher level. Its hash is the SHA-256 of that text.
"""
import re, os, hashlib
EXTRACT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reference', 'primer', 'premium-audit-primer-extract.md')

def sections(path=EXTRACT):
    """Returns {section number: text} for every numbered section in the extract."""
    lines = open(path).read().split('\n'); out = {}
    pat = re.compile(r'^(#+) (\d+(?:\.\d+)?)\.? ')
    heads = [(i, len(m[1]), m[2]) for i, l in enumerate(lines) for m in [pat.match(l)] if m]
    for k, (i, level, num) in enumerate(heads):
        end = next((hi for hi, lv, _ in heads[k + 1:] if lv <= level), len(lines))
        out[num] = '\n'.join(lines[i:end]).rstrip('\n') + '\n'
    return out

def section_hash(number, path=EXTRACT):
    t = sections(path).get(str(number))
    if t is None: raise KeyError(f'the primer extract has no section {number}')
    return 'sha256:' + hashlib.sha256(t.encode()).hexdigest()

if __name__ == '__main__':
    for n, t in sections().items(): print(n, len(t.splitlines()), section_hash(n)[:20])
