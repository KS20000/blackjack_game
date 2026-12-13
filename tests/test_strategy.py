"""Basic strategy spot checks (standard multi-deck, S17, DAS, late surrender, dealer peeks unless stated)."""
import pytest

import strategy
from conftest import make_rules
from strategy import basic_action


def cell(t, soft, pair, u, rules):
    return strategy._cell(t, soft, pair, u, rules)


@pytest.mark.parametrize("args, expected", [
    ((16, False, 0, 10), "Rh"),       # surrender 16 vs 10, otherwise hit
    ((11, False, 0, 6), "D"),
    ((11, False, 0, 11), "H"),        # S17: just hit 11 vs Ace
    ((18, True, 0, 3), "Ds"),
    ((18, True, 0, 9), "H"),
    ((17, False, 0, 11), "S"),
    ((18, False, 9, 7), "S"),         # 9,9 vs 7 stands
    ((16, False, 8, 10), "P"),        # always split 8,8
    ((12, True, 11, 11), "P"),        # always split aces
])
def test_chart_cells_with_late_surrender(args, expected):
    assert cell(*args, make_rules(surrender="late", dealer_peeks=True)) == expected


def test_without_surrender_the_chart_just_plays_the_hand():
    r = make_rules(surrender="none")
    assert cell(16, False, 0, 10, r) == "H"
    assert cell(15, False, 0, 10, r) == "H"
    assert cell(17, False, 0, 11, make_rules(dealer_hits_soft_17=True)) == "S"
    assert cell(16, False, 8, 11, make_rules(dealer_hits_soft_17=True, dealer_peeks=True)) == "P"


@pytest.mark.parametrize("args, expected", [
    ((11, False, 0, 11), "D"),        # H17: double 11 vs Ace
    ((17, False, 0, 11), "Rs"),       # H17: surrender 17 vs Ace
    ((16, False, 8, 11), "Rp"),       # H17: surrender 8,8 vs Ace
])
def test_chart_cells_when_dealer_hits_soft_17(args, expected):
    assert cell(*args, make_rules(dealer_hits_soft_17=True, surrender="late", dealer_peeks=True)) == expected


@pytest.mark.parametrize("h17", [False, True])
@pytest.mark.parametrize("decks", [1, 6])
def test_without_a_peek_risky_doubles_and_splits_become_hits(h17, decks):
    # a dealer blackjack would take the extra bet too, so 11, 8,8 and A,A (vs A only) are just hit
    r = make_rules(dealer_hits_soft_17=h17, decks=decks, dealer_bj_takes="all", surrender="none")
    for u in (10, 11):
        assert cell(11, False, 0, u, r) == "H"
        assert cell(16, False, 8, u, r) == "H"
    assert cell(12, True, 11, 11, r) == "H"
    # everything else is played as usual
    assert cell(12, True, 11, 10, r) == "P"
    assert cell(11, False, 0, 9, r) == "D"
    assert cell(16, False, 8, 9, r) == "P"


def test_singapore_style_plays_the_safe_doubles_and_splits_and_surrenders_early():
    # a dealer blackjack takes only the original bet, and surrender comes before the dealer can have one
    r = make_rules()
    assert cell(11, False, 0, 10, r) == "D" and cell(12, True, 11, 11, r) == "P"
    assert [cell(t, False, 0, 10, r) for t in (13, 14, 15, 16, 17)] == ["H", "Rh", "Rh", "Rh", "S"]
    assert cell(14, False, 7, 10, r) == "Rh" and cell(16, False, 8, 10, r) == "Rp"
    assert all(not cell(t, False, 0, 11, r).startswith("R") for t in range(12, 18))     # never against an Ace
    assert cell(16, False, 8, 11, r) == "P"
    assert cell(16, False, 8, 11, make_rules(dealer_hits_soft_17=True)) == "H"          # split hands bust too often


def test_never_split_tens_or_fives():
    r = make_rules()
    for u in strategy.DEALER_CARDS:
        assert basic_action(20, False, 10, u, r, True, True, False) == "s"
        assert basic_action(10, False, 5, u, r, True, True, False) != "p"


def test_double_falls_back_when_not_allowed():
    r = make_rules()
    assert basic_action(11, False, 0, 6, r, True, False, False) == "d"
    assert basic_action(11, False, 0, 6, r, False, False, False) == "h"       # D -> hit
    assert basic_action(18, True, 0, 3, r, False, False, False, True) == "s"  # Ds -> stand


def test_always_stands_on_hard_17_or_more():
    r = make_rules()
    for t in range(17, 22):
        for u in strategy.DEALER_CARDS:
            assert basic_action(t, False, 0, u, r, False, False, False) == "s"


def test_always_hits_hard_8_or_less():
    r = make_rules()
    for t in range(4, 9):
        for u in strategy.DEALER_CARDS:
            assert basic_action(t, False, 0, u, r, False, False, False) == "h"


def test_chart_renders_in_both_formats():
    r = make_rules()
    assert "HARD TOTALS" in strategy.chart(r)
    assert "|" in strategy.chart(r, markdown=True)
