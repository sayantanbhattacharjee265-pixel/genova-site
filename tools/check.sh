#!/usr/bin/env bash
# Run every check: build → design audit → behaviour tests (desktop Chromium + iPhone WebKit).
#
#   tools/check.sh                                     local: tests public/ on this machine
#   BASE_URL=https://www.genovaltd.com/ tools/check.sh --live
#                                                      live: tests only, against the real site
# First time: python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
#             && .venv/bin/python -m playwright install chromium webkit
set -euo pipefail
cd "$(dirname "$0")/.."

PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python
BROWSERS=(--browser chromium --browser webkit)

if [ "${1:-}" = "--live" ]; then
  : "${BASE_URL:?set BASE_URL, e.g. BASE_URL=https://www.genovaltd.com/ tools/check.sh --live}"
  echo "== Behaviour tests against $BASE_URL"
  exec "$PY" -m pytest tests -q -p no:cacheprovider "${BROWSERS[@]}" --deselect tests/test_structure.py
fi
unset BASE_URL

echo "== Build"
python3 build.py

echo "== Design audit"
PORT=8765
python3 tools/serve.py "$PORT" >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT
for _ in $(seq 50); do curl -s -o /dev/null "http://127.0.0.1:$PORT/" && break; sleep 0.1; done
"$PY" tools/ui_audit.py "http://127.0.0.1:$PORT/"

echo "== Behaviour tests"
"$PY" -m pytest tests -q -p no:cacheprovider "${BROWSERS[@]}"
