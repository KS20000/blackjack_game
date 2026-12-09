"""
web_api.py - the bridge between the website and the Python engine.

The browser runs this file (and game.py, rules.py, strategy.py, montecarlo.py)
inside Pyodide. Every function here takes plain values and returns a JSON
string, so the JavaScript side never has to touch Python objects.
"""
import json
import sys

import montecarlo
from rules import Rules, INFO, set_rule


def call(fn, args_json):
    """The one entry point the browser uses: call a public function here by name with JSON keyword arguments."""
    if fn.startswith("_") or fn == "call" or fn not in PUBLIC:
        raise ValueError(f"Unknown function: {fn}")
    return PUBLIC[fn](**json.loads(args_json))


def _rules(changes=None):
    """Default rules, with any {name: value} changes applied the same way /set does."""
    r = Rules()
    for name, value in (changes or {}).items():
        error = set_rule(r, name, str(value))
        if error:
            raise ValueError(f"{name}: {error}")
    return r


def info():
    """What the page needs to know at start-up: the Python version and every rule's default."""
    return json.dumps({
        "python": sys.version.split()[0],
        "rules": {name: default for name, (default, _, _) in INFO.items()},
    })


def quick_montecarlo(hands=1000, pool=10_000, seed=None, changes=None):
    """A small Monte Carlo run: enough to show the engine works in the browser."""
    res = montecarlo.run(_rules(changes), hands, pool=pool, seed=seed)
    keep = ("hands", "bankroll", "bet", "sessions", "pool", "win", "lose",
            "edge", "ci", "per_hand", "ahead", "broke", "secs")
    out = {k: res[k] for k in keep}
    out["pct"] = {str(k): v for k, v in res["pct"].items()}
    return json.dumps(out)


PUBLIC = {"info": info, "quick_montecarlo": quick_montecarlo}   # what the browser may call
