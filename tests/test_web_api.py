"""The website's bridge to the engine (web/web_api.py), run in normal Python."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "web"))
import web_api  # noqa: E402


def test_info_lists_every_rule_default():
    info = json.loads(web_api.call("info", "{}"))
    decks = next(r for r in info["rules"] if r["name"] == "decks")
    assert decks["default"] == 6 and decks["allowed"] == [1, 8] and decks["type"] == "int"
    assert info["python"]


def test_quick_montecarlo_applies_rule_changes():
    res = json.loads(web_api.call("quick_montecarlo", json.dumps(
        {"hands": 1000, "pool": 10000, "seed": 1, "changes": {"decks": 2, "surrender": "late"}})))
    assert res["pool"] == 10000 and res["hands"] == 1000
    assert set(res["pct"]) == {"5", "25", "50", "75", "95"}


def test_bad_rule_is_rejected():
    with pytest.raises(ValueError, match="decks"):
        web_api.call("quick_montecarlo", json.dumps({"changes": {"decks": 99}}))


@pytest.mark.parametrize("fn", ["call", "_rules", "json", "nope"])
def test_only_public_functions_can_be_called(fn):
    with pytest.raises(ValueError, match="Unknown function"):
        web_api.call(fn, "{}")


# ----- playing a game through the page's API -----
def _play(changes, rounds, seed=0):
    """Play `rounds` rounds answering every question sensibly; return the last state."""
    import random
    random.seed(seed)
    st = json.loads(web_api.new_game(changes))
    done = 0
    while done < rounds and st["question"]["kind"] != "over":
        q = st["question"]
        if q["kind"] == "bet":
            if st["last_round"]:
                done += 1
            a = q["min"]
        elif q["kind"] == "move":
            assert [c["rank"] for c in st["dealer"]["cards"][1:]] == [None] * bool(changes.get("dealer_peeks"))   # hidden, or not dealt yet
            assert st["dealer"]["total"] is None
            assert sum(h["active"] for s in st["seats"] for h in s["hands"]) == 1
            a = q["moves"][-1]                                   # exercise double/split/surrender when offered
        elif q["kind"] == "insurance":
            a = "y"
        else:
            a = ""
        st = json.loads(web_api.answer(a))
    return st


@pytest.mark.parametrize("peeks", [False, True])
def test_play_many_rounds_with_bots_and_two_hands(peeks):
    st = _play({"bots": 2, "hands": 2, "surrender": "late", "dealer_peeks": peeks}, rounds=25)
    assert st["question"]["kind"] in ("bet", "over")
    assert len(st["seats"]) == 4
    assert all(r["word"] in ("win", "lose", "push") for r in st["last_round"]["results"])


def test_bankroll_matches_the_results():
    import random
    random.seed(5)
    st = json.loads(web_api.new_game({}))
    bank = st["bank"]
    st = json.loads(web_api.answer(10))
    while st["question"]["kind"] != "bet":
        st = json.loads(web_api.answer("s" if st["question"]["kind"] == "move" else "n"))
    mine = sum(r["net"] for r in st["last_round"]["results"] if r["human"])
    assert st["bank"] == bank + mine


def test_invalid_bet_is_reported_and_asked_again():
    json.loads(web_api.new_game({}))
    st = json.loads(web_api.answer(999999))
    assert st["error"] == "Invalid bet." and st["question"]["kind"] == "bet"


def test_house_role_deals_and_decides():
    st = json.loads(web_api.new_game({"role": "house", "bots": 1, "starting_bankroll": 5000}))
    assert st["question"]["kind"] == "deal" and st["house"]
    st = json.loads(web_api.answer(""))
    assert st["question"]["kind"] in ("dealer", "deal")


def test_check_rules_reports_clashes_and_end_game_summarises():
    assert json.loads(web_api.check_rules({"role": "house"}))["ok"] is False
    ok = json.loads(web_api.check_rules({"role": "house", "bots": 1, "starting_bankroll": 5000}))
    assert ok["ok"] and ok["rules"]["role"] == "house"
    web_api.new_game({})
    assert "GAME OVER" in json.loads(web_api.end_game())["summary"]


# ----- the simulator page -----
def _simulate(**kw):
    return json.loads(web_api.call("simulate", json.dumps({"hands": 1000, "pool": 10_000, "seed": 7, **kw})))


def test_simulate_matches_the_cli_run_for_the_same_seed():
    import montecarlo
    from rules import Rules
    page = _simulate()
    cli = montecarlo.run(Rules(), 1000, pool=10_000, seed=7)
    assert page["edge"] == cli["edge"] and page["pct"]["50"] == cli["pct"][50]
    assert page["count"]["kelly"]["half"]["median"] == cli["count"]["kelly"]["half"]["median"]


def test_simulate_sends_what_the_charts_need():
    res = _simulate()
    paths = res["paths"]
    assert len(paths["sample"]) == 20
    assert len(paths["median"]) == len(paths["p5"]) == len(paths["p95"]) == len(paths["sample"][0])
    assert all(lo <= mid <= hi for lo, mid, hi in zip(paths["p5"], paths["median"], paths["p95"]))
    assert sum(res["hist"]["counts"]) == res["sessions"]
    assert set(res["count"]["lines"]) == {"flat", "spread", "half", "full"}


def test_simulate_as_the_house_has_no_counting():
    res = _simulate(changes={"bots": 1, "starting_bankroll": 5000, "role": "house"})
    assert res["role"] == "house" and res["count"] is None


@pytest.mark.parametrize("hands, pool", [(10, 10_000), (1000, 5)])
def test_simulate_rejects_sizes_out_of_range(hands, pool):
    with pytest.raises(ValueError):
        _simulate(hands=hands, pool=pool)


def test_progress_reports_every_step_in_order():
    import montecarlo
    from rules import Rules
    steps = []
    montecarlo.run(Rules(), 1000, pool=10_000, seed=1, progress=lambda step, share: steps.append(step))
    seen = list(dict.fromkeys(steps))
    assert seen == ["measure", "flat", "spread", "half", "full"]


def test_compare_seats_reports_every_seat_under_the_players_rules():
    res = json.loads(web_api.call("compare_seats", json.dumps({"rounds": 1000, "seed": 1, "changes": {"your_seat": 5, "bots": 6}})))
    assert len(res["seats"]) == 7 and res["yours"] == 5 and res["rounds"] == 1000
