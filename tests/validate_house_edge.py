#!/usr/bin/env python3
"""
validate_house_edge.py - does our simulated house edge match published figures?

It plays millions of real hands (perfect basic strategy) for several rule sets and compares the
measured house edge with the figures published by scoresandstats.com ("Blackjack Odds: House
Edge, Bust Rates and Card Counting"), who simulated hundreds of millions of hands with these rules:
  double on any two cards, double after split, split to 4 hands (aces once, one card each),
  no surrender, dealer peeks for blackjack, reshuffle after 75% of the shoe.

Run:   python tests/validate_house_edge.py --hands 1000000
Sharper: add --accumulate results.json and run it again and again - each run adds to the totals.
Our noise shrinks with the square root of the hands (about +/-0.12% at 3 million hands per rule set).
"""
import argparse
import json
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from montecarlo import measure_game
from rules import Rules, set_rule

# (label, rule changes, published house edge %, published 95% interval low, high)
PUBLISHED = [
    ("6 decks, dealer stands soft 17, 3:2", [], 0.44, 0.43, 0.44),
    ("6 decks, dealer hits soft 17, 3:2", [("dealer_hits_soft_17", "on")], 0.64, 0.62, 0.65),
    ("6 decks, dealer stands soft 17, 6:5", [("blackjack_payout", "6:5")], 1.77, 1.76, 1.79),
    ("8 decks, dealer stands soft 17, 3:2", [("decks", "8")], 0.45, 0.43, 0.47),
    ("2 decks, dealer stands soft 17, 3:2", [("decks", "2")], 0.26, 0.25, 0.28),
    ("1 deck, dealer stands soft 17, 3:2", [("decks", "1")], 0.01, -0.01, 0.03),
]
BASE = [("surrender", "none"), ("dealer_peeks", "on"), ("max_splits", "3"), ("bots", "0")]   # match the published rules; no bots = faster


def measure(changes, hands, chunk=250_000):
    """Play `hands` real hands for one rule set. Returns (n, sum of results, sum of squares)."""
    rules = Rules()
    for k, v in BASE + changes:
        assert set_rule(rules, k, v) is None, (k, v)
    n = s = ss = 0
    while n < hands:                                # in chunks so memory stays small
        res = measure_game(rules, min(chunk, hands - n))
        n += len(res); s += sum(res); ss += sum(u * u for u in res)
    return n, s, ss


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hands", type=int, default=1_000_000, help="real hands per rule set in this run")
    ap.add_argument("--accumulate", metavar="FILE", help="add this run to totals saved in FILE (and save)")
    ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    if a.seed is not None:
        random.seed(a.seed)
    totals = json.load(open(a.accumulate)) if a.accumulate and os.path.exists(a.accumulate) else {}
    t0 = time.perf_counter()
    for label, changes, *_ in PUBLISHED:
        n, s, ss = measure(changes, a.hands)
        old = totals.get(label, [0, 0.0, 0.0])
        totals[label] = [old[0] + n, old[1] + s, old[2] + ss]
        if a.accumulate:
            json.dump(totals, open(a.accumulate, "w"))
    print(f"\n{'Rules (our run vs published)':<40}{'published':>10}{'ours':>9}{'+/-95%':>9}{'diff':>8}  hands   verdict")
    ok = 0
    for label, _, pub, plo, phi in PUBLISHED:
        n, s, ss = totals[label]
        mean = s / n
        sd = math.sqrt(max(ss / n - mean * mean, 0))
        ci = 1.96 * sd / math.sqrt(n)
        ours = -mean * 100
        pub_ci = (phi - plo) / 2                    # their (tiny) published uncertainty
        reach = math.hypot(ci * 100, pub_ci)        # combined uncertainty of the comparison
        good = abs(ours - pub) <= reach
        ok += good
        print(f"{label:<40}{pub:>9.2f}%{ours:>8.2f}%{ci * 100:>8.2f}%{ours - pub:>+7.2f}%  {n / 1e6:.1f}M  "
              f"{'consistent' if good else 'OUTSIDE noise'}")
    print(f"\n{ok} of {len(PUBLISHED)} rule sets are consistent with the published figure "
          f"(at 95% confidence about 1 in 20 can miss by chance). Run time {time.perf_counter() - t0:.0f} s.")


if __name__ == "__main__":
    main()
