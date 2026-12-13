#!/usr/bin/env python3
"""
compare_styles.py - measures the Singapore, American and European table rules with a lot of hands, and shows
which single rules make the difference. Its numbers are in docs/style-comparison.md and on the simulator page.

    python3 scripts/compare_styles.py                     # 60 million hands per table (takes a while)
    python3 scripts/compare_styles.py --hands 1000000     # a quick, noisier look

Every hand is played by the real engine with basic strategy for that table and a flat bet. The work is split into
blocks with fixed seeds, so the same --hands always gives the same numbers, on any number of processors.
Writes web/published.json (the simulator page reads it). docs/make_style_charts.py draws the charts from it.
"""
import argparse
import json
import math
import os
import random
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from montecarlo import measure_game, replay_sessions  # noqa: E402
from rules import STYLES, Rules, set_rule, set_style, style_values  # noqa: E402

BLOCK = 250_000                      # hands per block: big enough that starting each one from a fresh shoe does not matter
BANKROLL, BET = 1000, 10
SESSIONS = [(1_000, 20_000), (10_000, 5_000)]        # (hands in a session, how many sessions to imagine)
# Singapore style with one thing changed. The first three lead to European style, the next two to American style.
ONE_CHANGE = {
    "no_surrender": {"surrender": "none"},
    "bj_takes_all": {"dealer_bj_takes": "all"},
    "three_hands": {"max_splits": 2},
    "peek_late_surrender": {"dealer_peeks": True, "surrender": "late"},
    "hits_soft_17": {"dealer_hits_soft_17": True},
    "pays_6_to_5": {"blackjack_payout": "6:5"},
}


def table(name):
    """The Rules for a style, or for Singapore style with one change."""
    r = Rules()
    set_style(r, name if name in STYLES else "singapore")
    for rule, value in ONE_CHANGE.get(name, {}).items():
        error = set_rule(r, rule, str(value))
        assert error is None, error
    return r


def play_block(job):
    """Play one block and return how often each result (in bets) came up."""
    name, block = job
    random.seed(f"{name}/{block}")
    return name, Counter(measure_game(table(name), BLOCK))


def summary(counts):
    n = sum(counts.values())
    mean = sum(u * k for u, k in counts.items()) / n
    sd = math.sqrt(sum(u * u * k for u, k in counts.items()) / n - mean * mean)
    return {"hands": n, "edge": -mean, "ci": 1.96 * sd / math.sqrt(n), "sd": sd,
            "win": sum(k for u, k in counts.items() if u > 0) / n,
            "lose": sum(k for u, k in counts.items() if u < 0) / n}


def sessions(job):
    """What happens to a bankroll over many imaginary sessions drawn from the measured hands."""
    name, counts, hands, how_many = job
    random.seed(f"{name}/sessions/{hands}")
    thin = [u for u, k in counts.items() for _ in range(round(k * 1_000_000 / sum(counts.values())))]   # same mix, fewer items
    finals, _, _, broke = replay_sessions(thin, hands, BANKROLL, BET, how_many, 1)
    finals.sort()
    at = lambda p: finals[int(p * (how_many - 1))]
    return name, {"hands": hands, "sessions": how_many, "broke": broke / how_many,
                  "ahead": sum(f > BANKROLL for f in finals) / how_many, "p5": at(0.05), "median": at(0.5), "p95": at(0.95)}


def main():
    ap = argparse.ArgumentParser(description="Compare the Singapore, American and European table rules.")
    ap.add_argument("--hands", type=int, default=60_000_000, help="hands per table (default 60,000,000)")
    ap.add_argument("--out", default=str(ROOT / "web" / "published.json"), help="where to write the results")
    a = ap.parse_args()
    names = [*STYLES, *ONE_CHANGE]
    jobs = [(n, b) for n in names for b in range(max(1, a.hands // BLOCK))]
    counts, t0 = {n: Counter() for n in names}, time.time()
    with Pool(os.cpu_count()) as pool:
        for i, (name, c) in enumerate(pool.imap_unordered(play_block, jobs), 1):
            counts[name] += c
            if i % 40 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} blocks, {time.time() - t0:.0f} s", flush=True)
        out = {"bankroll": BANKROLL, "bet": BET,
               "styles": {s: {**summary(counts[s]), "rules": style_values(s), "sessions": []} for s in STYLES},
               "one_change": {c: {**summary(counts[c]), "changes": ONE_CHANGE[c]} for c in ONE_CHANGE}}
        for name, res in pool.map(sessions, [(s, counts[s], h, k) for s in STYLES for h, k in SESSIONS], chunksize=1):
            out["styles"][name]["sessions"].append(res)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    for n in names:
        r = out["styles"].get(n) or out["one_change"][n]
        print(f"{n:<22} house edge {r['edge']:+.3%} +/- {r['ci']:.3%}   win {r['win']:.1%}  lose {r['lose']:.1%}")
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
