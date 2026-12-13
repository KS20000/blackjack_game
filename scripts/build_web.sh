#!/usr/bin/env bash
# build_web.sh - assemble the website into dist/ (what Cloudflare Pages serves).
#
#   bash scripts/build_web.sh
#
# Copies web/ and the engine's Python files into one folder, and writes
# py/manifest.json so the browser knows which .py files to load.
# No Node, no pip: it copies files, and uses python3 once to write the rules table.
set -euo pipefail
cd "$(dirname "$0")/.."

ENGINE=(game.py rules.py strategy.py montecarlo.py)   # the engine modules the website runs (no CLI, no plotting)

rm -rf dist
mkdir -p dist/py
cp web/*.html web/*.js web/*.css web/*.svg web/*.png web/*.json dist/
cp "${ENGINE[@]}" web/web_api.py dist/py/

# manifest.json: ["game.py", "rules.py", ...]
{
  printf '['
  sep=''
  for f in dist/py/*.py; do printf '%s"%s"' "$sep" "$(basename "$f")"; sep=', '; done
  printf ']\n'
} > dist/py/manifest.json

# info.json: every rule and its default, so the lobby can draw before the engine has loaded in the browser
python3 -I -c "import sys; sys.path[:0] = ['web', '.']; import web_api; print(web_api.info())" > dist/py/info.json

echo "Built dist/ ($(ls dist/py/*.py | wc -l | tr -d ' ') Python files)"
