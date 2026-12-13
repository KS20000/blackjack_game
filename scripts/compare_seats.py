#!/usr/bin/env python3
"""
compare_seats.py - is any seat at the table luckier? Measures all 7 seats on the same rounds, with a lot of rounds.
Its numbers are in docs/monte-carlo.md and on the simulator page.

    python3 scripts/compare_seats.py                      # 40 million rounds at a full table (takes a while)
    python3 scripts/compare_seats.py --rounds 1000000     # a quick, noisier look

Uses the default table (Singapore style) with every seat playing basic strategy. The work is split into blocks with
fixed seeds, so the same --rounds always gives the same numbers, on any number of processors.
Writes web/published-seats.json (the simulator page reads it).
"""
import argparse
import json
import os
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from montecarlo import play_every_seat, summarise_seats  # noqa: E402
from rules import Rules, current_style, style_values  # noqa: E402

BLOCK = 50_000


def play_block(block):
    random.seed(f"seats/{block}")
    return play_every_seat(Rules(), BLOCK)


def main():
    ap = argparse.ArgumentParser(description="Compare every seat at the table.")
    ap.add_argument("--rounds", type=int, default=40_000_000, help="rounds at a full table (default 40,000,000)")
    ap.add_argument("--out", default=str(ROOT / "web" / "published-seats.json"), help="where to write the results")
    a = ap.parse_args()
    blocks, t0 = max(1, a.rounds // BLOCK), time.time()
    sums = [[0.0] * 4 for _ in range(Rules().table_seats)]
    with Pool(os.cpu_count()) as pool:
        for i, block in enumerate(pool.imap(play_block, range(blocks)), 1):     # in order, so the sums always round the same way
            for seat, more in zip(sums, block):
                for k in range(4):
                    seat[k] += more[k]
            if i % 80 == 0 or i == blocks:
                print(f"{i}/{blocks} blocks, {time.time() - t0:.0f} s", flush=True)
    style = current_style(Rules())
    res = {"style": style, "rules": style_values(style), **summarise_seats(sums, blocks * BLOCK)}
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    for s in res["seats"]:
        print(f"seat {s['seat']}  house edge {s['edge']:+.3%} +/- {s['ci']:.3%}   from the average {s['diff']:+.3%} (limit {s['limit']:.3%})")
    print(f"average {res['edge']:+.3%}   any real difference: {res['real']}\nWrote {a.out}")


if __name__ == "__main__":
    main()
