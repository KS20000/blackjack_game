#!/usr/bin/env python3
"""
montecarlo.py - "what could actually happen to MY money under these rules?"

Plays blackjack by perfect basic strategy under the rules you have set, then shows the house
edge and the whole range of outcomes if you sat down with a bankroll (default $1,000) and
played N hands. Change a rule, run it again, and it shows what changed.

How it works (a "bootstrap" Monte Carlo):
  STEP 1  Play a large POOL of REAL hands with the real game engine and record each hand's
          result. This measures the house edge under your current rules.
  STEP 2  Build many imaginary sessions of N hands by drawing results at random from that pool,
          tracking the bankroll hand by hand. This shows the range of possible outcomes.

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: SETTINGS AND CHECKS
  SECTION 2: STEP 1 - MEASURE THE GAME
  SECTION 3: STEP 2 - REPLAY MANY SESSIONS
  SECTION 4: RUN IT                 run() collects every number (incl. STEP 3, the card counter) into one dictionary
             4b: EVERY SEAT         compare_seats() plays a full table and measures each seat
  SECTION 5: THE REPORTS            report() prints one run, compare() shows two runs side by side
  SECTION 6: COMMAND LINE           python montecarlo.py -n 50000   (add --plot for PNG charts)
"""
import argparse
import copy
import math
import random
import time
from bisect import bisect
from collections import Counter
from itertools import accumulate, repeat
from statistics import NormalDist

from game import Game
from rules import INFO, STYLES, Rules, dealer_text, seating, set_rule, set_style, WIDTH


# =====================================================================
# SECTION 1: SETTINGS AND CHECKS
# =====================================================================
MIN_HANDS, MAX_HANDS = 1_000, 100_000     # session lengths you can ask for
MIN_POOL, MAX_POOL = 10_000, 1_000_000   # pool sizes you can ask for
POOL_HANDS = 100_000                      # default pool: real hands measured in step 1 (more = less noise, slower)
# The counting player's bet spread: (true count at least, bet in units of flat_bet). Below +2 it bets 1 unit.
# Every unit is flat_bet dollars, and the spread is limited by max_bet.
SPREAD = [(5, 8), (4, 6), (3, 4), (2, 2)]
# Kelly sizing needs the player's edge at each true count. Rule of thumb for Hi-Lo: each +1 of true count
# is worth about +0.5% to the player, on top of the game's own edge at a true count of 0.
EDGE_PER_COUNT = 0.005
MIN_ROUNDS, MAX_ROUNDS, SEAT_ROUNDS = 1_000, 1_000_000, 50_000   # rounds for compare_seats(), and its default
DRAW_BUDGET = 20_000_000                  # caps step 2: sessions * hands <= this, to keep runs short


def bet_units(true_count, max_units=8):
    """How many units a Hi-Lo counter bets at this true count (1 unit when the count is low or negative)."""
    n = math.floor(true_count)
    for at_least, units in SPREAD:
        if n >= at_least:
            return min(units, max_units)
    return 1


class NullConsole:
    """A silent stand-in for the keyboard and screen, so the game engine can play with no typing."""
    def say(self, *a): pass
    def ask(self, prompt): return ""


def validate(rules, hands, pool=POOL_HANDS):
    """Return an error message if the inputs make no sense, else None."""
    bankroll, bet = rules.starting_bankroll, rules.flat_bet
    if not MIN_HANDS <= hands <= MAX_HANDS:
        return f"hands must be between {MIN_HANDS:,} and {MAX_HANDS:,}."
    if not MIN_POOL <= pool <= MAX_POOL:
        return f"pool must be between {MIN_POOL:,} and {MAX_POOL:,}."
    if not rules.min_bet <= bet <= rules.max_bet:
        return f"your flat_bet (${bet}) must be between the table limits ${rules.min_bet} and ${rules.max_bet}."
    if bankroll < bet:
        return f"your starting_bankroll (${bankroll:,}) must cover at least one flat_bet (${bet})."
    return None


# =====================================================================
# SECTION 2: STEP 1 - MEASURE THE GAME
# =====================================================================
def measure_game(rules, pool, with_counts=False, progress=None):
    """
    Play real rounds on auto-pilot (basic strategy, flat bet) until `pool` hands are recorded.
    Returns a list with each hand's result in bet units (+1.5 = blackjack paid 3:2, -1 = lost one bet, ...).
    With with_counts=True it returns (results, true_counts): the Hi-Lo true count just before each hand was bet.
    progress = optional function called now and then with the share of the pool measured so far (0 to 1).
    """
    g = Game(rules, NullConsole(), auto=True)
    g.bank = 1e15                      # never run out of money while measuring
    g.log = []                         # ask the engine to record every measured hand
    while len(g.log) < pool:
        g.round()
        if progress and g.rounds % 500 == 0:
            progress(len(g.log) / pool)
    return (g.log[:pool], g.log_tc[:pool]) if with_counts else g.log[:pool]


# =====================================================================
# SECTION 3: STEP 2 - REPLAY MANY SESSIONS
# =====================================================================
TRACE_POINTS = 100        # a chart needs about this many points per line, not every one of 10,000 hands


def _trace_every(hands):
    """Record a bankroll point every this many hands, so a traced session has about TRACE_POINTS + 1 points."""
    return max(1, hands // TRACE_POINTS)


def replay_sessions(results, hands, bankroll, bet, sessions, sign, units=None, trace=None, progress=None):
    """
    Build `sessions` imaginary sessions of `hands` hands by random draws from `results`.
    sign = +1 if you are the player, -1 if you are the house (you win what the players lose).
    units = optional list (same length as results) of how many `bet`s were wagered on each hand; a hand is then
    drawn together with its bet size, so a counter's big bets stay attached to the hands they were placed on.
    trace = optional list: every session's bankroll after every `trace_every` hands is appended to it as a list
    (see _trace_every); a session that went broke stays at its last value. Only used to draw charts.
    Returns (finals, lows, highs, broke_count). A session ends early if you cannot cover a bet.
    progress = optional function called after every 20th session with the share done (0 to 1).
    """
    counts = Counter(zip(results, units if units is not None else repeat(1)))
    values = [sign * u * m * bet for u, m in counts]        # each distinct (result, bet size), in dollars to you
    cum = list(accumulate(counts.values()))                  # cumulative weights for fast drawing
    total = cum[-1]
    finals, lows, highs, broke = [], [], [], 0
    for s in range(sessions):
        if progress and s % 20 == 0:
            progress(s / sessions)
        draws = [values[bisect(cum, random.random() * total)] for _ in range(hands)]
        path = list(accumulate(draws, initial=bankroll))     # bankroll after every hand
        if min(path) < bet:                                  # went broke at some point
            stop = next(i for i, v in enumerate(path) if v < bet)
            path = path[:stop + 1]
            path[-1] = max(path[-1], 0)                      # you cannot lose more than you have
            broke += 1
        finals.append(path[-1]); lows.append(min(path)); highs.append(max(path))
        if trace is not None:
            every = _trace_every(hands)
            points = path[::every]
            trace.append(points + [path[-1]] * (hands // every + 1 - len(points)))
    return finals, lows, highs, broke


# =====================================================================
# SECTION 4: RUN IT
# =====================================================================
def replay_kelly(results, fractions, hands, bankroll, sessions, min_bet, max_bet, trace=None, progress=None):
    """
    Like replay_sessions, but every bet is a fraction of the CURRENT bankroll (Kelly sizing), so the hands must be
    played one after another. fractions[i] is the share of the bankroll to bet on hand i (0 = no edge: bet the minimum).
    Each bet is rounded to whole dollars, kept between min_bet and max_bet, and never more than the bankroll.
    A session ends if the bankroll cannot cover min_bet. Returns (finals, lows, highs, broke_count, average_bet).
    trace and progress work as in replay_sessions.
    """
    every = _trace_every(hands)
    counts = Counter(zip(results, fractions))
    pairs = list(counts)
    cum = list(accumulate(counts.values()))
    finals, lows, highs, broke, wagered, played = [], [], [], 0, 0.0, 0
    for s in range(sessions):
        if progress and s % 20 == 0:
            progress(s / sessions)
        bank = low = high = bankroll
        points = [bank] if trace is not None else None
        for i, (u, f) in enumerate(random.choices(pairs, cum_weights=cum, k=hands), 1):
            if bank < min_bet:
                broke += 1
                break
            bet = round(bank * f)
            bet = min_bet if bet < min_bet else max_bet if bet > max_bet else bet
            if bet > bank:
                bet = bank
            wagered += bet
            played += 1
            bank += u * bet
            if bank < low: low = bank
            elif bank > high: high = bank
            if points is not None and i % every == 0:
                points.append(bank)
        finals.append(bank); lows.append(low); highs.append(high)
        if trace is not None:
            trace.append(points + [bank] * (hands // every + 1 - len(points)))
    return finals, lows, highs, broke, wagered / max(played, 1)


def _percentile(sorted_list, p):
    return sorted_list[int(p * (len(sorted_list) - 1))]


def run(rules, hands, pool=POOL_HANDS, sessions=None, seed=None, keep_paths=False, progress=None):
    """
    Run both steps for the CURRENT rules and return every number in one dictionary.
    Your bankroll is the starting_bankroll rule and your bet is the flat_bet rule.
    keep_paths=True also keeps every session's bankroll over time (for plot.py): res["paths"]["flat" / "spread" /
    "half" / "full"] is a list of sessions, each a list of bankrolls after every res["paths"]["every"] hands.
    progress = optional function(step, share): step is "measure", "flat", "spread", "half" or "full", share is 0 to 1.
    The website uses it to show a progress bar; the CLI leaves it out.
    """
    step = (lambda name: (lambda share: progress(name, share))) if progress else (lambda name: None)
    bankroll, bet = rules.starting_bankroll, rules.flat_bet
    sessions = sessions or max(100, min(1000, DRAW_BUDGET // hands))
    pool = max(pool, hands)
    if seed is not None:
        random.seed(seed)
    sign = -1 if rules.role == "house" else 1
    t0 = time.perf_counter()

    game = rules
    if sign == 1:                                            # AI players beside you don't change your odds, only the time this takes
        game = copy.copy(rules); game.bots = 0
    results, tcs = measure_game(game, pool, with_counts=True, progress=step("measure"))   # STEP 1
    n = len(results)
    mean = sum(results) / n                                  # average result per hand, in bet units
    sd = math.sqrt(max(sum(u * u for u in results) / n - mean * mean, 0))
    ci = 1.96 * sd / math.sqrt(n)                            # 95% "noise" on that average

    real = [bankroll]                                        # the first real session, hand by hand
    for u in results[:hands]:
        if real[-1] < bet: break
        real.append(max(real[-1] + sign * u * bet, 0))

    traces = {k: [] for k in ("flat", "spread", "half", "full")} if keep_paths else None
    finals, lows, highs, broke = replay_sessions(results, hands, bankroll, bet, sessions, sign,
                                                 trace=traces["flat"] if traces else None,
                                                 progress=step("flat"))                                # STEP 2
    fs = sorted(finals)
    count = _counting(rules, results, tcs, hands, bankroll, bet, sessions, traces, step) if sign == 1 else None   # STEP 3
    return {
        "rules": {name: getattr(rules, name) for name in INFO}, "role": rules.role,
        "hands": hands, "bankroll": bankroll, "bet": bet, "sessions": sessions, "pool": n,
        "win": sum(u > 0 for u in results) / n, "lose": sum(u < 0 for u in results) / n,
        "edge": -mean, "ci": ci,                             # house edge and its 95% noise
        "per_hand": sign * mean * bet,                       # your average result per hand ($)
        "exp_range": sorted(sign * (mean + e * ci) * bet * hands for e in (-1, 1)),
        "real": (real[-1], min(real), max(real), real[-1] < bet),
        "pct": {p: _percentile(fs, p / 100) for p in (5, 25, 50, 75, 95)},
        "mean_final": sum(finals) / sessions, "mean_low": sum(lows) / sessions, "mean_high": sum(highs) / sessions,
        "ahead": sum(f > bankroll for f in finals) / sessions, "broke": broke / sessions,
        "finals": finals, "count": count, "secs": time.perf_counter() - t0,
        "paths": {"every": _trace_every(hands), **{k: v for k, v in traces.items() if v}} if traces else None,
    }


# ----- 4b. every seat -----
def play_every_seat(rules, rounds, progress=None):
    """
    Play `rounds` rounds at a FULL table where every seat plays basic strategy, so one run measures every seat on the
    very same rounds. Returns one list of sums per seat: [x, x*x, d, d*d], where x is the seat's result in bet units and
    d is how much better that was than the table's average seat in the same round. Blocks of rounds can be added together.
    """
    r = copy.copy(rules)
    r.role, r.hands, r.bots = "player", 1, rules.table_seats - 1
    g = Game(r, NullConsole(), auto=True)
    g.bank = 1e15
    sums = [[0.0] * 4 for _ in g.order]
    for i in range(rounds):
        g.round()
        xs = [sum(g.hand_net(h, g.dealer, g.dbj) for h in s.hands) / s.bet for s in g.order]
        avg = sum(xs) / len(xs)
        for t, x in zip(sums, xs):
            d = x - avg
            t[0] += x; t[1] += x * x; t[2] += d; t[3] += d * d
        if progress and i % 200 == 0:
            progress("seats", i / rounds)
    return sums


def summarise_seats(sums, rounds):
    """
    Turn the sums into each seat's house edge and its 95% noise, plus a verdict: does any seat differ from the table's
    average by more than luck? With several seats, one of them will often look odd by chance, so the limit is stricter
    the more seats there are (a 5% chance of a false alarm for the whole table, not for each seat).
    """
    def noise(total, squares, z):
        return z * math.sqrt(max(squares / rounds - (total / rounds) ** 2, 0) / rounds)
    z = NormalDist().inv_cdf(1 - 0.05 / (2 * len(sums)))
    seats = [{"seat": i, "edge": -x / rounds, "ci": noise(x, xx, 1.96), "diff": -d / rounds, "limit": noise(d, dd, z)}
             for i, (x, xx, d, dd) in enumerate(sums, 1)]
    return {"rounds": rounds, "edge": sum(s["edge"] for s in seats) / len(seats), "seats": seats,
            "real": len(seats) > 1 and any(abs(s["diff"]) > s["limit"] for s in seats)}


def compare_seats(rules, rounds=SEAT_ROUNDS, seed=None, progress=None):
    """Is any seat luckier? Measures every seat at a full table under these rules. Your own seat is in "yours" (None for the house)."""
    if not MIN_ROUNDS <= rounds <= MAX_ROUNDS:
        raise ValueError(f"rounds must be between {MIN_ROUNDS:,} and {MAX_ROUNDS:,}.")
    if seed is not None:
        random.seed(seed)
    t0 = time.perf_counter()
    res = summarise_seats(play_every_seat(rules, rounds, progress), rounds)
    spots = seating(rules)
    return {**res, "yours": spots.index("you") + 1 if "you" in spots else None, "rules": {name: getattr(rules, name) for name in INFO},
            "secs": time.perf_counter() - t0}


# =====================================================================
# SECTION 5: THE REPORTS
# =====================================================================
def _counting(rules, results, tcs, hands, bankroll, bet, sessions, traces=None, step=lambda name: None):
    """
    STEP 3: the same real hands, but a silent Hi-Lo counter bets more when the true count is high.
    Returns the counter's edge per dollar wagered, its sessions, and how much it gains over flat betting.
    """
    n = len(results)
    units = [bet_units(tc, max(1, rules.max_bet // bet)) for tc in tcs]
    wagered = sum(units)                                       # total bet, in units
    won = sum(u * m for u, m in zip(results, units))           # total result, in units
    ratio = won / wagered                                      # average result per unit wagered
    se = math.sqrt(sum((u * m - ratio * m) ** 2 for u, m in zip(results, units))) / wagered
    extra = [u * (m - 1) for u, m in zip(results, units)]      # what each hand gained over betting 1 unit
    extra_mean = sum(extra) / n
    extra_sd = math.sqrt(max(sum(x * x for x in extra) / n - extra_mean ** 2, 0))
    finals, lows, highs, broke = replay_sessions(results, hands, bankroll, bet, sessions, 1, units,
                                                 traces["spread"] if traces else None, step("spread"))
    fs = sorted(finals)
    mean = sum(results) / n
    variance = max(sum(u * u for u in results) / n - mean * mean, 1e-9)
    kelly = {}
    for name, share in (("half", 0.5), ("full", 1.0)):
        fracs = [share * max(mean + EDGE_PER_COUNT * round(tc), 0) / variance for tc in tcs]
        kf, _, _, kbroke, kavg = replay_kelly(results, fracs, hands, bankroll, sessions, rules.min_bet, rules.max_bet,
                                              traces[name] if traces else None, step(name))
        ks = sorted(kf)
        kelly[name] = {"avg_bet": kavg, "p5": _percentile(ks, 0.05), "median": _percentile(ks, 0.5),
                       "ahead": sum(f > bankroll for f in kf) / sessions, "broke": kbroke / sessions}
    return {
        "kelly": kelly, "kelly_model": {"base": mean, "slope": EDGE_PER_COUNT, "variance": variance},
        "p5": _percentile(fs, 0.05),
        "edge": -ratio, "ci": 1.96 * se,                        # house edge per dollar wagered, and its 95% noise
        "avg_bet": bet * wagered / n, "raised": sum(m > 1 for m in units) / n,
        "per_hand": won / n * bet,                              # average result per hand in dollars
        "gain": extra_mean * bet, "gain_ci": 1.96 * extra_sd / math.sqrt(n) * bet,   # paired: same hands as flat
        "median": _percentile(fs, 0.5), "mean_final": sum(finals) / sessions,
        "ahead": sum(f > bankroll for f in finals) / sessions, "broke": broke / sessions, "finals": finals,
    }


def _money(x, decimals=0):
    """-1234.5 -> '-$1,235'; 50 -> '+$50' (always shows the sign)."""
    return f"{'-' if x < 0 else '+'}${abs(x):,.{decimals}f}"


def _histogram(finals, bins=10, width=30):
    """Text bar chart of final bankrolls."""
    lo, hi = min(finals), max(finals)
    if hi - lo < 1e-9:
        return []
    step = (hi - lo) / bins
    counts = [0] * bins
    for f in finals:
        counts[min(int((f - lo) / step), bins - 1)] += 1
    top = max(counts)
    return [f"      ${lo + i * step:>10,.0f} to ${lo + (i + 1) * step:>10,.0f}  "
            f"{'#' * round(c / top * width):<{width}} {c / len(finals):5.1%}" for i, c in enumerate(counts)]


def _counting_lines(res):
    """The STEP 3 block: flat betting and card counting on the very same hands, side by side."""
    c = res["count"]
    steps = list(reversed(SPREAD))
    spread = ", ".join(f"{u} at +{t}" + (" or higher" if (t, u) == SPREAD[0] else "") for t, u in steps)
    row = lambda label, a, b: f"    {label:<28}{a:>14}{b:>14}"
    L = ["", f"  STEP 3 - THE SAME {res['pool']:,} HANDS, BUT BETTING BY THE COUNT (silent Hi-Lo card counting)",
            f"    The counter bets ${res['bet']} (1 unit) normally, and more when the shoe is rich in tens and aces:",
            f"    {spread} (units, capped by max_bet). It bets more than 1 unit on {c['raised']:.1%} of",
            f"    hands; its average bet is ${c['avg_bet']:.2f}.", "",
            row("", "flat bet", "counting"),
            row("House edge (- = you win)", f"{res['edge']:+.2%}", f"{c['edge']:+.2%}"),
            row("  95% noise", f"+/-{res['ci']:.2%}", f"+/-{c['ci']:.2%}"),
            row("Your result per hand", _money(res["per_hand"], 3), _money(c["per_hand"], 3)),
            row("Median final bankroll", f"${res['pct'][50]:,.0f}", f"${c['median']:,.0f}"),
            row("Finished ahead", f"{res['ahead']:.1%}", f"{c['ahead']:.1%}"),
            row("Went broke", f"{res['broke']:.1%}", f"{c['broke']:.1%}"), "",
            f"    Counting changed your result by {_money(c['gain'], 3)} per hand vs flat betting on these same hands "
            f"(95% range: {_money(c['gain'] - c['gain_ci'], 3)} to {_money(c['gain'] + c['gain_ci'], 3)}).",
            "    " + ("That gain is bigger than the noise, so the count really helps." if c["gain"] - c["gain_ci"] > 0
                      else "That is within the noise - use a bigger pool to see it clearly: /montecarlo 10000 1000000.")]
    return L + _kelly_lines(res)


def _kelly_lines(res):
    """The STEP 4 block: four ways to size a bet, compared on the same hands."""
    c, k, m = res["count"], res["count"]["kelly"], res["count"]["kelly_model"]
    r, bankroll = res["rules"], res["bankroll"]
    cols = lambda label, *vals: f"    {label:<24}" + "".join(f"{v:>12}" for v in vals)
    money = lambda x: f"${x:,.0f}"
    L = ["", "  STEP 4 - BETTING A SHARE OF YOUR BANKROLL (Kelly sizing)",
         "    A Kelly bet is  bankroll x edge / variance:  it grows as you win and shrinks as you lose.",
         f"    Your edge is taken as {m['base']:+.2%} at a true count of 0, plus {m['slope']:.2%} per true count (variance {m['variance']:.2f}).",
         f"    Half Kelly bets half as much. Bets are whole dollars between ${r['min_bet']} and ${r['max_bet']}, never more",
         "    than you have, and when the edge is not positive they drop to the table minimum.", "",
         cols("", "flat bet", "spread", "half Kelly", "full Kelly"),
         cols("Average bet", f"${res['bet']:.2f}", f"${c['avg_bet']:.2f}", f"${k['half']['avg_bet']:.2f}", f"${k['full']['avg_bet']:.2f}"),
         cols("Worst 5% ended at", money(res["pct"][5]), money(c["p5"]), money(k["half"]["p5"]), money(k["full"]["p5"])),
         cols("Median final bankroll", money(res["pct"][50]), money(c["median"]), money(k["half"]["median"]), money(k["full"]["median"])),
         cols("Finished ahead", *[f"{x:.1%}" for x in (res["ahead"], c["ahead"], k["half"]["ahead"], k["full"]["ahead"])]),
         cols("Went broke", *[f"{x:.1%}" for x in (res["broke"], c["broke"], k["half"]["broke"], k["full"]["broke"])])]
    if k["full"]["avg_bet"] < 1.5 * r["min_bet"]:
        L += ["", f"    With ${bankroll:,} and a ${r['min_bet']} minimum bet, Kelly bets hardly rise above the minimum, so it plays",
              "    almost like flat betting. Kelly needs a deep bankroll: try /set starting_bankroll 10000 and run it again."]
    return L





def report(res):
    """Turn one run() result into the full report text."""
    r, p = res["rules"], res["pct"]
    end, low, high, broke_real = res["real"]
    lo, hi = res["exp_range"]
    who = "your" if res["role"] == "player" else "your (as the house)"
    L = ["", "=" * WIDTH, "  MONTE CARLO - WHAT COULD HAPPEN TO YOUR MONEY", "=" * WIDTH, "",
         "  SETUP (your current rules)",
         f"    Rules      : {r['decks']} deck(s), dealer {'hits' if r['dealer_hits_soft_17'] else 'stands on'} soft 17, "
         f"blackjack {r['blackjack_payout']}, surrender {r['surrender']}, {dealer_text(r['dealer_peeks'], r['dealer_bj_takes'])}, "
         f"double after split {'on' if r['double_after_split'] else 'off'}",
         f"    You are    : the {res['role'].upper()}, playing basic strategy",
         f"    Money      : start with ${res['bankroll']:,} (starting_bankroll), flat bet ${res['bet']} per hand (flat_bet)",
         f"    Session    : {res['hands']:,} hands      Sessions simulated: {res['sessions']:,}", "",
         f"  STEP 1 - THE GAME ITSELF ({res['pool']:,} real hands played by the engine)",
         f"    Player wins {res['win']:.1%}   House wins {res['lose']:.1%}   Pushes {1 - res['win'] - res['lose']:.1%}",
         f"    HOUSE EDGE  {res['edge']:+.2%}   (95% range: {res['edge'] - res['ci']:+.2%} to {res['edge'] + res['ci']:+.2%})",
         f"    On average {who} result per hand: {_money(res['per_hand'], 3)}",
         f"    So over {res['hands']:,} hands the expected result is {_money(res['per_hand'] * res['hands'])}"
         f"   (95% range: {_money(lo)} to {_money(hi)})", "",
         "  THE FIRST REAL SESSION (hand by hand, from the real hands above)",
         f"    Ended with ${end:,.0f}   lowest ${low:,.0f}   highest ${high:,.0f}" + ("   - WENT BROKE" if broke_real else ""), "",
         f"  STEP 2 - {res['sessions']:,} IMAGINARY SESSIONS OF {res['hands']:,} HANDS (starting with ${res['bankroll']:,})",
         f"    Worst 5% of sessions ended at or below  ${p[5]:>12,.0f}",
         f"    25% ended at or below                   ${p[25]:>12,.0f}",
         f"    Median (the middle session)             ${p[50]:>12,.0f}",
         f"    75% ended at or below                   ${p[75]:>12,.0f}",
         f"    Best 5% of sessions ended at or above   ${p[95]:>12,.0f}",
         f"    Average final bankroll                  ${res['mean_final']:>12,.0f}", "",
         f"    Finished AHEAD of the starting ${res['bankroll']:,}: {res['ahead']:.1%} of sessions",
         f"    Went BROKE (couldn't cover another ${res['bet']} bet): {res['broke']:.1%} of sessions",
         f"    Average lowest point ${res['mean_low']:,.0f}   Average highest point ${res['mean_high']:,.0f}"]
    hist = _histogram(res["finals"])
    if hist:
        L += ["", "    Where sessions ended (final bankroll):"] + hist
    if res.get("count"):
        L += _counting_lines(res)
    beside = ["    * The AI players are left out: they don't change your odds, only how long this takes."] if res["role"] == "player" and r["bots"] else []
    L += ["", "  HOW TO READ THIS",
          "    * The house edge is tiny per hand, but it is charged on every hand, so long sessions",
          "      drift downhill while short sessions are mostly luck - see the wide spread above.",
          f"    * The edge is measured from {res['pool']:,} real hands, so it carries noise of about "
          f"+/-{res['ci']:.2%}. See the 95% range.",
          "    * Hands are treated as separate flat bets in a row. If you play several hands per",
          "      round they share one dealer, so real swings can be a little bigger than shown.",
          *beside,
          f"    * Total run time: {res['secs']:.1f} s", ""]
    return "\n".join(L)


def compare(prev, res):
    """Show two runs side by side (the previous run and this one) and what changed between them."""
    changes = [f"{k}: {prev['rules'][k]} -> {res['rules'][k]}" for k in res["rules"] if prev["rules"][k] != res["rules"][k]]
    changes += [f"{k}: {prev[k]:,} -> {res[k]:,}" for k in ("hands", "pool") if prev[k] != res[k]]
    d = res["edge"] - prev["edge"]
    noise = math.hypot(prev["ci"], res["ci"])               # noise of a difference of two noisy numbers

    def row(label, a, b, fmt):
        return f"    {label:<24}{fmt(a):>14}{fmt(b):>14}"
    pct = lambda x: f"{x:+.2%}"
    L = ["", "=" * WIDTH, "  COMPARED WITH YOUR PREVIOUS RUN", "=" * WIDTH, "",
         "  WHAT YOU CHANGED",
         "    " + ("; ".join(changes) if changes else "nothing - the differences below are pure randomness"), "",
         f"    {'':<24}{'previous':>14}{'this run':>14}",
         row("House edge", prev["edge"], res["edge"], pct),
         row("Your result per hand", prev["per_hand"], res["per_hand"], lambda x: _money(x, 3)),
         row("Median final bankroll", prev["pct"][50], res["pct"][50], lambda x: f"${x:,.0f}"),
         row("Finished ahead", prev["ahead"], res["ahead"], lambda x: f"{x:.1%}"),
         row("Went broke", prev["broke"], res["broke"], lambda x: f"{x:.1%}"), "",
         f"    The house edge moved by {d:+.2%}; the measurement noise on that difference is about +/-{noise:.2%},",
         "    so this change is " + ("probably REAL." if abs(d) > noise else
                                    "within the noise - it may just be luck. Re-run it with a bigger pool, e.g. /montecarlo 10000 1000000.") , ""]
    return "\n".join(L)


def seats_report(res):
    """Every seat's house edge as a small table, then the verdict."""
    worst = max(res["seats"], key=lambda s: abs(s["diff"]) / (s["limit"] or 1))
    L = ["", "=" * WIDTH, "  DOES YOUR SEAT MATTER?", "=" * WIDTH, "",
         f"  {res['rounds']:,} rounds at a full table, every seat playing basic strategy.", "",
         f"    {'seat':<16}{'house edge':>12}{'95% noise':>14}"]
    for s in res["seats"]:
        label = f"{s['seat']}" + (" (you)" if s["seat"] == res["yours"] else "")
        L.append(f"    {label:<16}{s['edge']:>+12.2%}{'+/-' + format(s['ci'], '.2%'):>14}")
    L += ["", f"    Furthest from the average: seat {worst['seat']}, by {worst['diff']:+.2%} (luck alone can reach about +/-{worst['limit']:.2%}).",
          "    " + ("That is more than luck usually explains. Run it again with more rounds before you believe it." if res["real"]
                    else "That is within the noise: no seat is better than another."),
          f"    Total run time: {res['secs']:.1f} s", ""]
    return "\n".join(L)


def run_report(rules, hands, pool=POOL_HANDS, sessions=None, seed=None):
    """Convenience: run() then report(), returning the text."""
    return report(run(rules, hands, pool, sessions, seed))


# =====================================================================
# SECTION 6: COMMAND LINE
# =====================================================================
def save_charts(res, outdir="plots"):
    """Save the charts for a run() result made with keep_paths=True. Prints where they went, or how to get matplotlib."""
    import plot
    try:
        files = plot.make_charts(res, outdir)
    except ImportError:
        print(f"  {plot.INSTALL_HINT}")
        return []
    print("  Charts saved:")
    for f in files:
        print(f"    {f}")
    return files


def main():
    ap = argparse.ArgumentParser(description="Monte Carlo: what could happen to your bankroll?",
                                 epilog="Change money and bet with --set starting_bankroll=2500 --set flat_bet=25")
    ap.add_argument("-n", "--hands", type=int, default=10_000, help=f"hands per session ({MIN_HANDS:,}-{MAX_HANDS:,})")
    ap.add_argument("--pool", type=int, default=POOL_HANDS, help=f"real hands to measure the game with ({MIN_POOL:,}-{MAX_POOL:,}, default {POOL_HANDS:,})")
    ap.add_argument("--sessions", type=int, default=None, help="imaginary sessions to simulate")
    ap.add_argument("--rules", "--style", dest="style", choices=STYLES, default=None, help="start from ready-made rules (default: singapore)")
    ap.add_argument("--set", action="append", default=[], metavar="RULE=VALUE", help="set a rule (repeatable)")
    ap.add_argument("--seats", nargs="?", type=int, const=SEAT_ROUNDS, default=None, metavar="ROUNDS",
                    help=f"compare every seat at a full table instead (default {SEAT_ROUNDS:,} rounds)")
    ap.add_argument("--seed", type=int, default=None, help="fixed seed for repeatable results")
    ap.add_argument("--plot", nargs="?", const="plots", default=None, metavar="DIR",
                    help="also save charts as PNG files into DIR (default: plots). Needs matplotlib")
    a = ap.parse_args()
    rules = Rules()
    if a.style:
        set_style(rules, a.style)
    for item in a.set:
        name, _, value = item.partition("=")
        err = set_rule(rules, name.strip(), value.strip())
        if err:
            ap.error(f"{item}: {err}")
    if a.seats is not None:
        try:
            print(seats_report(compare_seats(rules, a.seats, a.seed)))
        except ValueError as e:
            ap.error(str(e))
        return
    err = validate(rules, a.hands, a.pool)
    if err:
        ap.error(err)
    res = run(rules, a.hands, a.pool, a.sessions, a.seed, keep_paths=bool(a.plot))
    print(report(res))
    if a.plot:
        save_charts(res, a.plot)


if __name__ == "__main__":
    main()
