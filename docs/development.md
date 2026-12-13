# Development

For anyone changing the code. Back to the [README](../README.md).

## Run the tests

```
pip install -r requirements-dev.txt     # pytest + matplotlib (the chart tests are skipped without it)
python3 -m pytest                       # about 10 seconds; add -m "not slow" to skip the simulation tests
python3 tests/validate_house_edge.py    # slow (minutes): house edge vs published figures
```

`validate_house_edge.py` is a script, not a test, so pytest skips it on purpose.

## Continuous integration

GitHub Actions (`.github/workflows/ci.yml`) runs on every push to `main` and every pull request:
- **pytest** on Python 3.10, 3.11, 3.12, 3.13 and 3.14 runs the whole suite.
- **entry-points** runs `montecarlo.py`, then `montecarlo.py --plot` (checking the three PNGs are created), then starts the game and quits.

## The files

Every code file starts with a CONTENTS list; search `SECTION` inside a file to jump between its parts.

| File | Purpose |
|---|---|
| `main.py` | Lobby, slash-commands, rule locking |
| `rules.py` | All rules, validation, help screens (**the rules table is at the top**) |
| `game.py` | Cards, shoe (with the silent Hi-Lo count), hands, a round of play |
| `strategy.py` | Basic strategy and the chart |
| `montecarlo.py` | The Monte Carlo simulation, card counting and Kelly sizing, the reports |
| `plot.py` | Optional PNG charts (needs matplotlib) |
| `tests/test_*.py` | pytest suite: cards, payouts, rules, strategy, rigged-shoe rounds, Monte Carlo, counting, charts, scripted games |
| `tests/validate_house_edge.py` | House edge vs published figures (a slow script, not part of pytest) |
| `pyproject.toml` | pytest settings (where the tests are, which files count as tests) |
| `requirements-dev.txt`, `requirements-plot.txt` | What to install to run the tests, and for the optional charts |
| `web/`, `scripts/build_web.sh` | The website (see [website.md](website.md)) |
| `scripts/compare_styles.py` | Plays 60 million hands per set of table rules and writes `web/published.json` (about 30 minutes on 8 cores) |
| `scripts/compare_seats.py` | Plays 40 million rounds at a full table and writes `web/published-seats.json` (about 18 minutes on 8 cores) |
| `docs/` | The guides; `docs/make_images.sh` and `docs/make_style_charts.py` regenerate the chart images |

## Add or change a rule

Edit the one table at the top of `rules.py`. Every screen, the `/set` validation and the rule tables are built from it; the
game logic that uses the rule goes in `game.py`. The ready-made sets (Singapore, American, European) sit right under the rules table. If you change one, a test reminds
you to run `scripts/compare_styles.py` again, because the published comparison would no longer match.
