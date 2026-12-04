#!/bin/sh
# One command to start the demonstration: tools/demo/start.sh
# With podman or docker installed it builds the image the first time and runs it. Otherwise it runs the server with the local Python.
# Open http://127.0.0.1:8080 when it says it is ready. Stop it with Control-C. Every run is deleted when it stops.
set -e
cd "$(dirname "$0")/../.."
PORT="${PORT:-8080}"
ENGINE=""
for c in podman docker; do if command -v "$c" >/dev/null 2>&1; then ENGINE="$c"; break; fi; done
if [ -n "$ENGINE" ] && [ -z "$NO_CONTAINER" ]; then
  if ! "$ENGINE" image exists premium-audit-demo 2>/dev/null && ! "$ENGINE" image inspect premium-audit-demo >/dev/null 2>&1 || [ -n "$REBUILD" ]; then
    echo "Building the image with $ENGINE. This takes a few minutes the first time."
    "$ENGINE" build -t premium-audit-demo -f Containerfile .
  fi
  echo "The demonstration is ready at http://127.0.0.1:$PORT"
  exec "$ENGINE" run --rm -p "127.0.0.1:$PORT:8080" premium-audit-demo
fi
echo "No container tool found, or NO_CONTAINER is set. Running with a Python virtual environment in .venv."
if ! command -v pdftoppm >/dev/null 2>&1; then echo "Warning: pdftoppm is not installed, so document pages will not draw. On Debian or Ubuntu: sudo apt install poppler-utils"; fi
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv || { echo "Could not make a virtual environment. On Debian or Ubuntu: sudo apt install python3-venv"; exit 1; }
fi
.venv/bin/pip install -q -r requirements-demo.txt
.venv/bin/python tools/demo/prepare.py
echo "The demonstration is ready at http://127.0.0.1:$PORT"
exec .venv/bin/python tools/demo/serve.py --port "$PORT"
