"""Rule validation: /set must accept good values and reject bad ones without changing anything."""
import json
from pathlib import Path

import pytest

from rules import INFO, RULES, STYLES, Rules, current_style, describe, list_rules, set_rule, set_style, style_values


def test_every_rule_starts_at_its_default():
    r = Rules()
    assert all(getattr(r, name) == default for name, (default, _, _) in INFO.items())


@pytest.mark.parametrize("name, raw, expected", [
    ("decks", "2", 2),
    ("dealer_hits_soft_17", "on", True),
    ("dealer_hits_soft_17", "NO", False),
    ("blackjack_payout", "6:5", "6:5"),
    ("surrender", "NONE", "none"),
    ("double_on", "9-11", "9-11"),
])
def test_valid_changes_are_applied(name, raw, expected):
    r = Rules()
    assert set_rule(r, name, raw) is None
    assert getattr(r, name) == expected


@pytest.mark.parametrize("name, raw", [
    ("decks", "0"), ("decks", "9"), ("decks", "two"), ("penetration", "10"),
    ("dealer_peeks", "maybe"), ("blackjack_payout", "7:5"), ("nonsense", "1"),
])
def test_invalid_changes_are_rejected_and_leave_rules_unchanged(name, raw):
    r = Rules()
    before = dict(vars(r))
    assert set_rule(r, name, raw)                                # returns an error message
    assert vars(r) == before


def test_aliases():
    r = Rules()
    assert set_rule(r, "players", "2") is None and r.hands == 2
    assert set_rule(r, "seats", "4") is None and r.table_seats == 4


def test_bots_plus_hands_must_fit_the_table():
    r = Rules()
    assert set_rule(r, "table_seats", "5") is None and set_rule(r, "bots", "3") is None   # 5 seats, 3 bots, 1 hand
    assert "Rejected" in set_rule(r, "hands", "5")
    assert r.hands == 1
    assert set_rule(r, "bots", "1") is None and set_rule(r, "hands", "2") is None


def test_house_role_needs_a_bot():
    r = Rules()
    r.bots = 0
    r.starting_bankroll = 5000
    assert "AI player" in set_rule(r, "role", "house")
    assert r.role == "player"


def test_house_needs_a_deep_bankroll():
    r = Rules()                                                  # default bankroll is $1,000
    r.bots = 3
    assert "5,000" in set_rule(r, "role", "house")
    assert r.role == "player"
    assert set_rule(r, "starting_bankroll", "5000") is None
    assert set_rule(r, "role", "house") is None
    assert "5,000" in set_rule(r, "starting_bankroll", "4999")   # cannot shrink it again as the house
    assert r.starting_bankroll == 5000


def test_min_bet_cannot_exceed_max_bet():
    r = Rules()
    assert set_rule(r, "min_bet", "600")                         # max_bet is 500
    assert r.min_bet == 10


def test_screens_render_for_every_role():
    for role in ("player", "house"):
        r = Rules()
        set_rule(r, "bots", "3")
        set_rule(r, "starting_bankroll", "5000")
        set_rule(r, "role", role)
        assert "CURRENT RULES" in describe(r)
        assert "QUICK START" in describe(r) and "QUICK START" not in describe(r, in_game=True)
        text = list_rules(r)
        assert all(name in text for _, name, *_ in RULES)


def test_players_are_told_about_the_house_bankroll_before_they_try():
    r = Rules()
    assert "5,000" in list_rules(r)                              # in /?
    assert "/set bots 1" in describe(r) and "starting_bankroll 5000" in describe(r)   # in the lobby quick start


def test_the_default_table_is_singapore_style_with_no_bots():
    r = Rules()
    assert current_style(r) == "singapore" and r.bots == 0
    assert (r.surrender, r.dealer_peeks, r.dealer_bj_takes, r.max_splits) == ("not-ace", False, "original", 3)


@pytest.mark.parametrize("style", STYLES)
def test_a_style_sets_the_casino_rules_and_leaves_your_seats_and_money_alone(style):
    r = Rules()
    for name, value in [("bots", "2"), ("starting_bankroll", "5000"), ("min_bet", "25"), ("five_card_charlie", "on"), ("decks", "2")]:
        assert set_rule(r, name, value) is None
    assert set_style(r, style.upper()) is None
    assert current_style(r) == style
    assert (r.bots, r.starting_bankroll, r.min_bet, r.five_card_charlie, r.decks) == (2, 5000, 25, False, 6)
    assert f"Playing {style.title()} rules." in describe(r)
    set_rule(r, "decks", "1")
    assert current_style(r) == "custom"


def test_every_style_value_is_one_set_would_accept_and_unknown_styles_change_nothing():
    for style in STYLES:
        for name, value in style_values(style).items():
            assert set_rule(Rules(), name, str(value)) is None, (style, name)
    r = Rules()
    assert "Unknown rules" in set_style(r, "martian") and vars(r) == vars(Rules())


def test_the_published_comparison_was_measured_with_todays_style_rules():
    # if this fails, a style changed: run scripts/compare_styles.py and docs/make_style_charts.py, then update docs/style-comparison.md
    published = json.loads((Path(__file__).resolve().parent.parent / "web" / "published.json").read_text())["styles"]
    assert {s: r["rules"] for s, r in published.items()} == {s: style_values(s) for s in STYLES}
