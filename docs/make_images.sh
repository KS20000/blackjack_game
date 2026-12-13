#!/bin/sh
# Regenerates the chart images used in the README (docs/images/*.png). Needs matplotlib.
# Usage:  sh docs/make_images.sh        (or PYTHON=path/to/python sh docs/make_images.sh)
set -e
PY="${PYTHON:-python3}"
cd "$(dirname "$0")/.."
TMP="$(mktemp -d)"

# The first two charts use the default $1,000 bankroll, where most sessions go broke.
"$PY" montecarlo.py -n 10000 --pool 1000000 --sessions 500 --seed 2 --plot "$TMP/default" > /dev/null
cp "$TMP/default/bankroll-paths.png" "$TMP/default/final-bankroll.png" docs/images/

# The bet-sizing chart needs a deep bankroll, or Kelly just looks like flat betting.
"$PY" montecarlo.py -n 10000 --pool 1000000 --sessions 500 --seed 2 --set starting_bankroll=10000 \
    --plot "$TMP/deep" > /dev/null
cp "$TMP/deep/bet-sizing.png" docs/images/

rm -rf "$TMP"
echo "Saved docs/images/bankroll-paths.png, final-bankroll.png and bet-sizing.png"
