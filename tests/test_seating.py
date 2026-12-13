"""Who sits where, and whether the seat matters."""
import json
import shutil
import subprocess
from itertools import product
from pathlib import Path

import pytest

import montecarlo
from conftest import SilentConsole, make_rules
from game import Game
from rules import STYLES, Rules, describe, seating, set_rule, style_values

ROOT = Path(__file__).resolve().parent.parent


def spots(**changes):
    return " ".join(s or "-" for s in seating(make_rules(**changes)))


def test_you_sit_where_you_choose_and_the_bots_take_the_nearest_spots():
    assert spots() == "- - - you - - -"
    assert spots(your_seat=1, bots=6) == "you bot bot bot bot bot bot"
    assert spots(your_seat=7, bots=2) == "- - - - bot bot you"
    assert spots(your_seat=3, bots=3) == "bot bot you bot - - -"
    assert spots(your_seat=2, hands=3, bots=1) == "bot you you you - - -"


def test_a_seat_past_the_end_becomes_the_last_one_that_fits():
    assert spots(your_seat=7, table_seats=3) == "- - you"
    assert spots(your_seat=7, hands=2, bots=5) == "bot bot bot bot bot you you"


def test_the_house_has_no_seat():
    assert spots(bots=3, starting_bankroll=5000, role="house") == "- - bot bot bot - -"


def test_the_game_plays_the_seats_in_order():
    order = lambda **c: [s.name for s in Game(make_rules(**c), SilentConsole(), auto=True).order]
    assert order(your_seat=1, bots=2) == ["You", "Bot 1", "Bot 2"]
    assert order(your_seat=3, bots=6) == ["Bot 1", "Bot 2", "You", "Bot 3", "Bot 4", "Bot 5", "Bot 6"]
    assert order(your_seat=6, bots=5, hands=2) == ["Bot 1", "Bot 2", "Bot 3", "Bot 4", "Bot 5", "You 1", "You 2"]


def test_bots_sit_where_they_are_put():
    assert spots(bots=3, bot_seats="1,2,7") == "bot bot - you - - bot"
    assert spots(bots=1, bot_seats="1,7") == "bot - - you - - -"                  # fewer bots than seats: the nearest, then the lowest
    assert spots(bots=3, bot_seats="7") == "- - bot you bot - bot"                # more bots than seats: the rest sit beside you
    assert spots(bots=2, bot_seats="4,7") == "- - bot you - - bot"                # your own seat stays yours
    assert spots(bots=2, bot_seats="1,7", table_seats=4) == "bot - bot you"
    order = Game(make_rules(bots=2, bot_seats="1,7"), SilentConsole(), auto=True).order
    assert [s.name for s in order] == ["Bot 1", "You", "Bot 2"]


def test_setting_the_bot_seats():
    r = make_rules(bots=2)
    assert set_rule(r, "bot_seats", "7,1,7") is None and r.bot_seats == "1,7"
    for bad in ("8", "0", "1,,2", "x", "1.5", "\u00b2"):
        assert "seat numbers 1-7" in set_rule(r, "bot_seats", bad) and r.bot_seats == "1,7"
    assert set_rule(r, "bot_seats", "auto") is None and r.bot_seats == ""
    assert "bot_seats" not in montecarlo.run(make_rules(bots=1, bot_seats="7"), 1_000, pool=3_000, sessions=20, seed=5)["rules"]


def run_js(expression):
    # the file's own text plus one line, rather than importing it: older Node versions need a package.json for that
    script = (ROOT / "web" / "seating.js").read_text() + f"\nconsole.log(JSON.stringify({expression}));"
    return json.loads(subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True).stdout)


def test_seat_is_a_short_name_for_your_seat():
    r = Rules()
    assert set_rule(r, "seat", "2") is None and r.your_seat == 2
    assert set_rule(r, "seat", "8") == "your_seat must be 1-7."
    assert "You sit in seat 2" in describe(r)


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the website's copy")
def test_the_website_draws_the_same_seats():
    cases = []
    for role, n, seat, bots, hands, at in product(("player", "house"), range(1, 8), range(1, 8), range(7), range(1, 8), ("", "1", "2,7", "1,3,4,6")):
        if bots + (hands if role == "player" else 0) <= n:
            cases.append({"role": role, "table_seats": n, "your_seat": seat, "bots": bots, "hands": hands, "bot_seats": at})
    for case, theirs in zip(cases, run_js(f"{json.dumps(cases)}.map((c) => seating(c))"), strict=True):
        r = Rules()
        vars(r).update(case)
        assert theirs == seating(r), case


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the website's code")
def test_dragging_someone_to_another_seat():
    def after(start, *moves):
        steps = "".join(f"r = {{...r, ...moveSeat(r, {a}, {b})}};" for a, b in moves)
        rules = json.dumps({"role": "player", "table_seats": 7, "your_seat": 4, "hands": 1, "bot_seats": "", **start})
        return " ".join(s or "-" for s in run_js(f"(() => {{ let r = {rules}; {steps} return seating(r); }})()"))

    two = {"bots": 2}                                                            # - - bot you bot - -
    assert after(two, (3, 1)) == "bot - - you bot - -"                           # a bot to an empty seat; the other stays
    assert after(two, (3, 1), (5, 7)) == "bot - - you - - bot"
    assert after(two, (3, 5)) == "- - bot you bot - -"                           # a bot on a bot: nothing to see
    assert after(two, (3, 1), (1, 4)) == "you - - bot bot - -"                   # a bot on you: you swap
    assert after(two, (4, 5)) == "- - bot bot you - -"                           # you on a bot: you swap
    assert after(two, (4, 7)) == "- - bot - bot - you"                           # you to an empty seat
    assert after({"bots": 1, "hands": 2, "bot_seats": "1"}, (5, 7)) == "bot - - - - you you"
    assert after({"bots": 2, "hands": 2, "bot_seats": "1,7"}, (7, 4)) == "bot - - bot - you you"
    assert after({"bots": 2, "hands": 2, "bot_seats": "1,7"}, (7, 5)) == "bot - - - bot you you"
    assert after({"bots": 2, "role": "house"}, (3, 7)).split().count("bot") == 2
    # nobody is ever lost, and nobody else is added, whatever is dragged where
    tables = [{"role": "player", "table_seats": 7, "your_seat": y, "hands": h, "bots": b, "bot_seats": at}
              for y in range(1, 8) for h in (1, 2, 3) for b in range(5) for at in ("", "1,3", "2,6,7")]
    lost = run_js(f"""{json.dumps(tables)}.flatMap((r) => [1,2,3,4,5,6,7].flatMap((a) => [1,2,3,4,5,6,7].filter((b) => {{
        const count = (x) => seating(x).filter((s) => s === "bot").length * 10 + seating(x).filter((s) => s === "you").length;
        const n = {{ ...r, ...moveSeat(r, a, b) }};
        return count(n) !== count(r) || (seating(r)[a - 1] === "bot" && seating(r)[b - 1] && !seating(n)[b - 1]);
    }})))""")
    assert lost == []


# ----- does the seat matter? -----
def test_compare_seats_measures_every_seat():
    res = montecarlo.compare_seats(make_rules(your_seat=2, table_seats=5), 2_000, seed=3)
    assert [s["seat"] for s in res["seats"]] == [1, 2, 3, 4, 5] and res["yours"] == 2
    assert abs(sum(s["diff"] for s in res["seats"])) < 1e-9            # measured from the table's own average
    assert all(0.03 < s["ci"] < 0.07 for s in res["seats"])            # about 1.96 * 1.13 / sqrt(2000)
    text = montecarlo.seats_report(res)
    assert "2 (you)" in text and "within the noise" in text


def test_compare_seats_spots_a_seat_that_really_is_better():
    rounds = 10_000
    fair = [[0.0, rounds * 1.3, 0.0, rounds * 1.1] for _ in range(7)]
    assert not montecarlo.summarise_seats(fair, rounds)["real"]
    fair[2][2] = 0.05 * rounds                                         # one seat wins 5% of a bet more each round
    assert montecarlo.summarise_seats(fair, rounds)["real"]


def test_compare_seats_works_for_the_house_and_a_one_seat_table():
    assert montecarlo.compare_seats(make_rules(bots=3, starting_bankroll=5000, role="house"), 1_000, seed=1)["yours"] is None
    one = montecarlo.compare_seats(make_rules(table_seats=1), 1_000, seed=1)
    assert len(one["seats"]) == 1 and not one["real"]


@pytest.mark.parametrize("rounds", [999, 1_000_001])
def test_compare_seats_rejects_sizes_out_of_range(rounds):
    with pytest.raises(ValueError, match="rounds must be between"):
        montecarlo.compare_seats(Rules(), rounds)


def test_bots_beside_you_do_not_change_the_simulation():
    runs = [montecarlo.run(make_rules(bots=b), 1_000, pool=3_000, sessions=20, seed=5) for b in (0, 6)]
    assert runs[0]["edge"] == runs[1]["edge"] and runs[1]["rules"]["bots"] == 6
    assert "AI players are left out" in montecarlo.report(runs[1]) and "AI players are left out" not in montecarlo.report(runs[0])


def test_the_published_seats_were_measured_with_todays_rules():
    # if this fails, the default table changed: run scripts/compare_seats.py, then update docs/monte-carlo.md
    published = json.loads((ROOT / "web" / "published-seats.json").read_text())
    assert published["style"] in STYLES and published["rules"] == style_values(published["style"])
    assert len(published["seats"]) == Rules().table_seats and not published["real"]
