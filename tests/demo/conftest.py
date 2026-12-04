"""A real server on a free port for the demonstration tests, with its runs in a temporary folder."""
import os, sys, json, socket, threading, time, tempfile, shutil, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TMP = tempfile.mkdtemp(); os.environ['DEMO_RUNS'] = os.path.join(TMP, 'runs')
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import pytest, uvicorn
from demo.app import app


@pytest.fixture(scope='session')
def server():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    srv = uvicorn.Server(uvicorn.Config(app, host='127.0.0.1', port=port, log_level='error')); t = threading.Thread(target=srv.run, daemon=True); t.start()
    for _ in range(100):
        try: urllib.request.urlopen(f'http://127.0.0.1:{port}/api/cases', timeout=1); break
        except Exception: time.sleep(0.1)
    yield f'http://127.0.0.1:{port}'
    srv.should_exit = True; t.join(5); shutil.rmtree(TMP, ignore_errors=True)


@pytest.fixture(autouse=True)
def clean(server): call(server, 'DELETE', '/api/runs'); yield


def call(base, method, path, body=None, raw=False):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, method=method, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: out = r.read(); return (r.status, out if raw else json.loads(out))
    except urllib.error.HTTPError as e:
        out = e.read()
        try: return e.code, json.loads(out)
        except Exception: return e.code, out


def ok(r): assert r[0] == 200, r; return r[1]
