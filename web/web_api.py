"""
web_api.py - the bridge between the website and the Python engine.

The browser runs this file (and game.py, rules.py, strategy.py, montecarlo.py)
inside Pyodide. Every function here takes plain values and returns a JSON
string, so the JavaScript side never has to touch Python objects.

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: ENTRY POINT AND RULES   call(), info(), check_rules()
  SECTION 2: PLAYING A GAME          new_game(), answer(), end_game()
  SECTION 3: SIMULATION              simulate(), compare_seats(), quick_montecarlo()

How play works without changing the engine: game.py asks for input through
con.ask() and waits for the answer, which a web page cannot do. So the page
plays a round by REPLAY. Between rounds we keep a copy of the game and the
random-number state. Each time the player answers, we restore that copy and
run the round again from the start, feeding it every answer given so far.
When the engine asks a question we have no answer for yet, we stop there and
send the table to the page. Same random state + same answers = the exact same
cards, so the round simply continues where it left off.
"""
import copy
import json
import math
import random
import re
import sys

import montecarlo
from game import Game, total, rank, PAY
from rules import Rules, INFO, RULES, STYLES, set_rule, style_values, describe


# =====================================================================
# SECTION 1: ENTRY POINT AND RULES
# =====================================================================
def call(fn, args_json):
    """The one entry point the browser uses: call a public function here by name with JSON keyword arguments."""
    if fn.startswith("_") or fn == "call" or fn not in PUBLIC:
        raise ValueError(f"Unknown function: {fn}")
    return PUBLIC[fn](**json.loads(args_json))


def _rules(changes=None):
    """
    Default rules with {name: value} changes applied the same way /set does.
    Some rules depend on others (the house role needs bots first), so failed
    changes are retried until nothing more can be applied.
    """
    r = Rules()
    todo = {k: str(v) for k, v in (changes or {}).items()}
    while todo:
        errors = {}
        for name, value in todo.items():
            error = set_rule(r, name, value)
            if error:
                errors[name] = error
        if len(errors) == len(todo):       # no progress: report the first problem
            name, error = next(iter(errors.items()))
            raise ValueError(f"{name}: {error}")
        todo = {k: todo[k] for k in errors}
    return r


def info():
    """What the page needs at start-up: the Python version, every rule (group, default, allowed values, description) and the table styles."""
    rules = [{"group": group, "name": name, "default": default,
              "type": "bool" if isinstance(default, bool) else "int" if isinstance(default, int) else "choice",
              "allowed": list(allowed) if allowed else None, "desc": desc}
             for group, name, default, allowed, desc in RULES]
    return json.dumps({"python": sys.version.split()[0], "rules": rules,
                       "styles": [{"name": s, "values": style_values(s)} for s in STYLES]})


def check_rules(changes=None):
    """Validate a set of rule changes. Returns {ok, error, rules} where rules are the values that would apply."""
    try:
        r = _rules(changes)
    except ValueError as e:
        return json.dumps({"ok": False, "error": str(e), "rules": None})
    return json.dumps({"ok": True, "error": None, "rules": dict(vars(r))})


# =====================================================================
# SECTION 2: PLAYING A GAME
# =====================================================================
class _NeedInput(Exception):
    """Raised when the engine asks a question that has not been answered yet."""
    def __init__(self, prompt):
        super().__init__(prompt)
        self.prompt = prompt


class _WebConsole:
    """Stands in for the keyboard and screen: answers from a list, and records everything the engine says."""
    def __init__(self, answers):
        self.answers, self.lines = list(answers), []

    def say(self, *a):
        self.lines.extend(" ".join(str(x) for x in a).split("\n"))

    def ask(self, prompt):
        if self.answers:
            return self.answers.pop(0)
        raise _NeedInput(prompt.strip())


class _Session:
    """One game in the browser: the game as it was at the start of this round, and the answers given since."""
    def __init__(self, rules):
        self.rules = rules
        self.base = Game(rules, None)          # Game() shuffles the shoe, so save the random state after it
        self.base_random = random.getstate()
        self.answers = []
        self.last_round = None                 # results of the round that just finished
        self.game = self.base                  # the replayed game, as far as the answers go


_session = None
ERRORS = ("Invalid bet.", "Not an available action.", "Type h or s.")


def _over(g):
    """The same 'out of money' check that Game.run() makes before each round."""
    if g.house:
        return g.bank <= 0
    return g.bank < g.r.min_bet * len(g.spots)


def _replay(s):
    """Run the current round from its start with the answers so far. Returns the question it stops at, or None if the round finished."""
    g = copy.deepcopy(s.base)
    random.setstate(s.base_random)
    g.con = con = _WebConsole(s.answers)
    s.game, s.lines = g, con.lines
    try:
        g.round()
    except _NeedInput as q:
        return q.prompt
    finally:
        g.con = None
    return None


def _advance(s):
    """Replay; when a round finishes, keep its results, make it the new starting point and begin the next round."""
    prompt = _replay(s)
    if prompt is None:
        s.last_round = _round_results(s.game, s.lines)
        s.base, s.base_random, s.answers = s.game, random.getstate(), []
        if _over(s.base):
            return None
        prompt = _replay(s)
    return prompt


def _card(c):
    return {"rank": rank(c), "suit": c[len(rank(c)):]}


def _why(g, h, dealer, dbj):
    """A short reason for a hand's result, naming the rule that decided it where one did."""
    r = g.r
    dt, ht = total(dealer)[0], total(h.cards)[0]
    if h.surrendered: return "Surrendered, but the dealer has blackjack" if dbj and r.surrender == "late" else "Surrendered: half the bet back"
    if ht > 21: return "Bust"
    if h.bj: return "Blackjack vs dealer blackjack: push" if dbj else f"Blackjack pays {r.blackjack_payout}"
    if dbj and h.extra and r.dealer_bj_takes == "original":
        return "Dealer blackjack: extra bet returned"
    if dbj: return "Dealer blackjack"
    if r.five_card_charlie and len(h.cards) >= 5: return "Five-card Charlie"
    if dt > 21: return "Dealer 22 pushes" if (dt == 22 and r.dealer_22_pushes) else "Dealer busts"
    return f"{ht} vs dealer {dt}"


def _round_results(g, lines):
    """Every hand's result in the round that just finished, from the engine's own payout rules."""
    out = []
    for s in g.order:
        for i, h in enumerate(s.hands):
            net = g.hand_net(h, g.dealer, g.dbj)
            out.append({"seat": s.name, "human": s.human, "hand": i, "net": net,
                        "word": "win" if net > 0 else "lose" if net < 0 else "push",
                        "why": _why(g, h, g.dealer, g.dbj)})
        if s.ins:
            out.append({"seat": s.name, "human": s.human, "hand": None, "insurance": True,
                        "net": s.ins * 2 if g.dbj else -s.ins,
                        "word": "win" if g.dbj else "lose",
                        "why": "Insurance pays 2:1" if g.dbj else "Insurance lost"})
    return {"results": out, "log": _clean(lines), "bank": g.bank}


def _clean(lines):
    """The engine's text, minus blank lines and dividers, for the page's round log."""
    return [l.strip() for l in lines if l.strip() and not set(l.strip()) <= set("=-")]


def _question(prompt):
    """Turn one of the engine's prompts into something the page can draw buttons for."""
    if prompt is None:
        return {"kind": "over"}
    if prompt.startswith("Press Enter to deal"):
        return {"kind": "deal"}
    if prompt.startswith("Place"):
        m = re.search(r"\(\$(\d+)-\$(\d+)(?:, Enter = \$(\d+))?\)", prompt)
        hand = re.search(r"hand (\d+) of (\d+)", prompt)
        return {"kind": "bet", "min": int(m[1]), "max": int(m[2]), "last": int(m[3]) if m[3] else None,
                "hand": int(hand[1]) if hand else 1, "of": int(hand[2]) if hand else 1}
    if prompt.startswith("Dealer shows an Ace"):
        return {"kind": "insurance", "cost": float(re.search(r"\$([\d.]+)", prompt)[1]),
                "all_hands": "all your hands" in prompt}
    if prompt.startswith("Your move"):
        return {"kind": "move", "moves": [m.lower() for m in re.findall(r"\[(\w)\]", prompt)]}
    if prompt.startswith("Dealer move"):
        return {"kind": "dealer"}
    return {"kind": "unknown", "prompt": prompt}


def _state(s, prompt, error=None):
    """Everything the page needs to draw the table, as JSON."""
    g, q = s.game, _question(prompt)
    in_round = q["kind"] in ("insurance", "move", "dealer")
    hide = q["kind"] in ("insurance", "move") and not g.house   # the player never sees the hole card mid-round
    seats = []
    for seat in g.order:
        hands = []
        for i, h in enumerate(seat.hands):
            t, soft = total(h.cards)
            hands.append({"cards": [_card(c) for c in h.cards], "bet": h.bet, "total": t, "soft": soft,
                          "blackjack": h.bj, "bust": t > 21, "surrendered": h.surrendered, "split": h.split,
                          "active": in_round and g.turn is not None and g.turn[0] is seat and g.turn[1] == i})
        seats.append({"name": seat.name, "human": seat.human, "bet": seat.bet, "insurance": seat.ins,
                      "net": seat.net, "hands": hands})
    dealer = [_card(c) for c in g.dealer]
    if hide:
        dealer = dealer[:1] + [{"rank": None, "suit": None}] * (len(dealer) > 1)   # no hole card unless the dealer peeks
        dealer_total = None
    else:
        dealer_total = total(g.dealer)[0] if g.dealer else None
    return json.dumps({
        "question": q, "error": error,
        "bank": g.bank, "start_bank": g.r.starting_bankroll, "house": g.house,
        "round": g.rounds, "dealer": {"cards": dealer, "total": dealer_total},
        "seats": seats, "log": _clean(s.lines),
        "last_round": s.last_round if q["kind"] in ("bet", "deal", "over") else None,
        "summary": s.base.summary().strip("\n") if q["kind"] == "over" else None,
    })


def new_game(changes=None):
    """Start a game under these rules and play until the first question (usually your first bet)."""
    global _session
    _session = s = _Session(_rules(changes))
    s.lines = []
    if _over(s.base):
        return _state(s, None)
    return _state(s, _advance(s))


def answer(value):
    """Give the engine the answer to its current question ('25', 'y', 'h', ...) and play on to the next one."""
    s = _session
    if s is None:
        raise ValueError("No game is running.")
    s.answers.append(str(value))
    prompt = _advance(s)
    error = None
    if prompt is not None and s.answers and s.lines and s.lines[-1].strip() in ERRORS:
        error = s.lines[-1].strip()            # the engine rejected that answer: forget it and ask again
        s.answers.pop()
        prompt = _advance(s)
    return _state(s, prompt, error)


def end_game():
    """End the game like /end: an unfinished round is abandoned. Returns the end-of-game summary."""
    global _session
    s, _session = _session, None
    if s is None:
        raise ValueError("No game is running.")
    return json.dumps({"summary": s.base.summary().strip("\n"), "bank": s.base.bank,
                       "start_bank": s.rules.starting_bankroll, "rounds": s.base.rounds})


def rules_text(changes=None):
    """The CLI's own description of these rules (the /rules screen)."""
    return json.dumps({"text": describe(_rules(changes))})


# =====================================================================
# SECTION 3: SIMULATION
# =====================================================================
PRESETS = {"quick": (1_000, 20_000), "standard": (10_000, 100_000), "deep": (10_000, 1_000_000)}
# How long each step takes, roughly, as a share of a whole run (used only for the progress bar).
_WEIGHTS = {"player": {"measure": 0.15, "flat": 0.1, "spread": 0.1, "half": 0.325, "full": 0.325},
            "house": {"measure": 0.6, "flat": 0.4}, "seats": {"seats": 1}}


def _progress_reporter(kind):
    """
    In the browser, post {progress, step} to the page while a run is going (engine-worker.js sets js.currentId).
    In normal Python (the tests) there is no `js` module, so it does nothing.
    """
    try:
        import js
    except ImportError:
        return None
    weights = _WEIGHTS[kind]
    order = list(weights)
    last = [-1]

    def report(step, share):
        done = sum(weights[s] for s in order[:order.index(step)]) + weights[step] * share
        pct = int(done * 100)
        if pct != last[0]:
            last[0] = pct
            js.postMessage(js.JSON.parse(json.dumps({"id": js.currentId, "progress": done, "step": step})))
    return report


def _band(paths, q):
    """The q-th quantile (0 to 1) of every column of equal-length paths: one line through the sessions."""
    return [round(sorted(col)[int(q * (len(col) - 1))], 2) for col in zip(*paths)]


def _histogram(finals, bins=24):
    lo, hi = min(finals), max(finals)
    step = (hi - lo) / bins or 1
    counts = [0] * bins
    for f in finals:
        counts[min(int((f - lo) / step), bins - 1)] += 1
    return {"lo": lo, "step": step, "counts": counts}


def _session_noise(finals, ahead, broke):
    """
    95% ranges for the session figures: the median from the order statistics around it, and the two shares from the
    binomial standard error. They say how much these figures move from run to run with this many sessions.
    """
    n = len(finals)
    fs = sorted(finals)
    k = 1.96 * math.sqrt(n) / 2
    share = lambda p: 1.96 * math.sqrt(max(p * (1 - p), 0) / n)
    return {"median": [fs[max(0, int(n / 2 - k))], fs[min(n - 1, int(n / 2 + k))]], "ahead": share(ahead), "broke": share(broke)}


def simulate(hands=10_000, pool=100_000, changes=None, seed=None):
    """
    The whole Monte Carlo report (montecarlo.run, the same as /montecarlo in the CLI) for the simulator page,
    plus what its charts need: sample sessions, the median and 5%/95% lines, and where sessions ended.
    """
    rules = _rules(changes)
    error = montecarlo.validate(rules, hands, pool)
    if error:
        raise ValueError(error[0].upper() + error[1:])
    res = montecarlo.run(rules, hands, pool=pool, seed=seed, keep_paths=True, progress=_progress_reporter(rules.role))
    paths = res["paths"]
    flat = paths["flat"]
    keep = ("role", "hands", "bankroll", "bet", "sessions", "pool", "win", "lose", "edge", "ci", "per_hand",
            "exp_range", "mean_final", "mean_low", "mean_high", "ahead", "broke", "secs")
    out = {k: res[k] for k in keep}
    out["rules"] = res["rules"]
    end, low, high, broke = res["real"]
    out["real"] = {"end": end, "low": low, "high": high, "broke": broke}
    out["pct"] = {str(k): v for k, v in res["pct"].items()}
    out["noise"] = _session_noise(res["finals"], res["ahead"], res["broke"])
    out["hist"] = _histogram(res["finals"])
    out["paths"] = {"every": paths["every"], "sample": [[round(x, 2) for x in p] for p in flat[:20]],
                    "median": _band(flat, 0.5), "p5": _band(flat, 0.05), "p95": _band(flat, 0.95)}
    c = res["count"]
    if c:
        out["count"] = {k: c[k] for k in ("edge", "ci", "avg_bet", "raised", "per_hand", "gain", "gain_ci",
                                          "median", "mean_final", "ahead", "broke", "p5", "kelly", "kelly_model")}
        out["count"]["spread"] = sorted(montecarlo.SPREAD)
        out["count"]["lines"] = {k: {"median": _band(paths[k], 0.5), "p5": _band(paths[k], 0.05)}
                                 for k in ("flat", "spread", "half", "full")}
    else:
        out["count"] = None
    out["min_bet"], out["max_bet"] = rules.min_bet, rules.max_bet
    return json.dumps(out)


def compare_seats(rounds=montecarlo.SEAT_ROUNDS, changes=None, seed=None):
    """Every seat's house edge at a full table under these rules, and whether any seat differs by more than luck."""
    return json.dumps(montecarlo.compare_seats(_rules(changes), rounds, seed, _progress_reporter("seats")))


def quick_montecarlo(hands=1000, pool=10_000, seed=None, changes=None):
    """A small Monte Carlo run with only the headline numbers (kept for scripts; the page uses simulate)."""
    res = montecarlo.run(_rules(changes), hands, pool=pool, seed=seed)
    keep = ("hands", "bankroll", "bet", "sessions", "pool", "win", "lose",
            "edge", "ci", "per_hand", "ahead", "broke", "secs")
    out = {k: res[k] for k in keep}
    out["pct"] = {str(k): v for k, v in res["pct"].items()}
    return json.dumps(out)


PUBLIC = {f.__name__: f for f in (info, check_rules, new_game, answer, end_game, rules_text, simulate, compare_seats, quick_montecarlo)}
