"""The guards. The first keeps the audit engine to its payload. While the engine runs, opening any file of the case folder other than its payload raises an error, and so does
opening the case specification, truth, labels or answer key anywhere. It uses an audit hook, so it also catches reads through
imported libraries."""
import os, sys, contextlib

_ACTIVE = {'on': False, 'folder': None, 'allowed': set()}
_FORBID = {'prefixes': ()}
FORBIDDEN_NAMES = ('spec.json', 'payroll_rows.csv', 'facts.json')


class GuardError(RuntimeError): pass


def _hook(event, args):
    if event != 'open' or not (_ACTIVE['on'] or _FORBID['prefixes']): return
    path = args[0]
    if not isinstance(path, (str, bytes, os.PathLike)): return
    path = os.fsdecode(path)
    if not path or path.startswith('/proc') or path.startswith('/dev'): return
    p = os.path.abspath(path)
    if _FORBID['prefixes'] and p.startswith(_FORBID['prefixes']): raise GuardError(f'a step that reads only its inputs tried to open {p}')
    if not _ACTIVE['on']: return
    folder = _ACTIVE['folder']
    if p in _ACTIVE['allowed']: return
    if p.startswith(folder + os.sep) or os.path.basename(p) in FORBIDDEN_NAMES or os.sep + 'truth' + os.sep in p or os.sep + 'labels' + os.sep in p:
        raise GuardError(f'the engine tried to open {p}, which is not its payload')


sys.addaudithook(_hook)


@contextlib.contextmanager
def guarded(folder, extra=()):
    """The engine may open the payload of the case and nothing else inside the case folder."""
    folder = os.path.abspath(folder)
    _ACTIVE.update(on=True, folder=folder, allowed={os.path.join(folder, 'expected', 'payload.json'), *[os.path.abspath(x) for x in extra]})
    try: yield
    finally: _ACTIVE.update(on=False)


@contextlib.contextmanager
def forbidden(*prefixes):
    """A step that reads only what it is given (party intelligence) may open no file under these paths."""
    old = _FORBID['prefixes']; _FORBID['prefixes'] = tuple(os.path.abspath(x) for x in prefixes)
    try: yield
    finally: _FORBID['prefixes'] = old
