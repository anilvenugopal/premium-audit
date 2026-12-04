"""Starts the demonstration server: python tools/demo/serve.py [--host 127.0.0.1] [--port 8080]"""
import os, sys, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import uvicorn

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--host', default='127.0.0.1'); ap.add_argument('--port', type=int, default=8080); a = ap.parse_args()
    from demo.app import app
    uvicorn.run(app, host=a.host, port=a.port, log_level='warning')
