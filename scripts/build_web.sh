#!/usr/bin/env bash
# build_web.sh - assemble the website into dist/ (what Cloudflare Pages serves).
#
#   bash scripts/build_web.sh
#
# Copies web/ and the engine's Python files into one folder, and writes
# py/manifest.json so the browser knows which .py files to load.
# No Node, no pip: it only copies files.
set -euo pipefail
cd "$(dirname "$0")/.."

ENGINE=(game.py rules.py strategy.py montecarlo.py)   # the engine modules the website runs (no CLI, no plotting)

rm -rf dist
mkdir -p dist/py
cp web/index.html web/app.js web/engine-worker.js web/style.css dist/
cp "${ENGINE[@]}" web/web_api.py dist/py/

# manifest.json: ["game.py", "rules.py", ...]
{
  printf '['
  sep=''
  for f in dist/py/*.py; do printf '%s"%s"' "$sep" "$(basename "$f")"; sep=', '; done
  printf ']\n'
} > dist/py/manifest.json

echo "Built dist/ ($(ls dist/py/*.py | wc -l | tr -d ' ') Python files)"
