"""Silent Hi-Lo card counting: the shoe's count, the bet spread, and the counter in the Monte Carlo report."""
import random

import pytest

import montecarlo
from conftest import SilentConsole, make_rules, rigged_game
from game import Game, Shoe


# ---------- the count itself
def test_a_full_deck_counts_to_zero_because_hilo_is_balanced():
    shoe = Shoe(1, 95)
    for _ in range(52):
        shoe.draw()
    assert shoe.running == 0


def test_hilo_tags_low_cards_plus_one_and_tens_and_aces_minus_one():
    shoe = Shoe(1, 75)
    shoe.cards = ["A♠", "K♥", "9♦", "7♣", "6♠", "2♥"]            # dealt from the end: 2, 6, 7, 9, K, A
    expected = [1, 2, 2, 2, 1, 0]
    for want in expected:
        shoe.draw()
        assert shoe.running == want


def test_true_count_divides_by_the_decks_left():
    shoe = Shoe(2, 75)
    shoe.running = 6
    assert shoe.true_count() == pytest.approx(6 / 2)             # 104 cards = 2 decks left
    shoe.cards = shoe.cards[:52]
    assert shoe.true_count() == pytest.approx(6 / 1)


def test_true_count_never_divides_by_almost_nothing():
    shoe = Shoe(1, 95)
    shoe.cards = shoe.cards[:2]
    shoe.running = 4
    assert shoe.true_count() == pytest.approx(4 / 0.5)           # decks left is floored at half a deck


def test_a_new_shoe_resets_the_count():
    shoe = Shoe(1, 75)
    for _ in range(20):
        shoe.draw()
    shoe.build()
    assert shoe.running == 0


# ---------- the engine records the count, and never shows it
def test_engine_logs_the_true_count_seen_before_each_bet():
    g = rigged_game(["2♠", "3♥", "4♣", "5♦", "K♠", "Q♥", "6♣", "9♦", "10♠", "8♥"])
    g.round()                                                    # first round: nothing dealt yet
    g.round()                                                    # second: 2,3,4,5 dealt = +4 (and more), tc > 0
    assert len(g.log_tc) == len(g.log) == 2
    assert g.log_tc[0] == 0
    assert g.log_tc[1] > 0


def test_the_count_is_never_printed_in_the_game():
    said = []

    class Recorder(SilentConsole):
        def say(self, *a): said.extend(str(x) for x in a)

    random.seed(3)
    g = Game(make_rules(), Recorder(), auto=True)
    for _ in range(30):
        g.round()
    text = " ".join(said).lower()
    assert said and "hi-lo" not in text and "running count" not in text and "true count" not in text


# ---------- the bet spread
@pytest.mark.parametrize("tc, units", [
    (-5, 1), (-0.5, 1), (0, 1), (1.9, 1),                       # low or negative count: bet the minimum
    (2, 2), (2.9, 2), (3, 4), (4, 6), (5, 8), (12, 8),          # rising spread, flat at 8 units
])
def test_bet_units_spread(tc, units):
    assert montecarlo.bet_units(tc) == units


def test_bet_units_respects_the_table_limit():
    assert montecarlo.bet_units(9, max_units=5) == 5
    assert montecarlo.bet_units(9, max_units=1) == 1


# ---------- replay with bet sizes
def test_replay_with_bet_units_scales_each_win():
    finals, *_ = montecarlo.replay_sessions([1.0], 10, 1000, 10, 5, sign=1, units=[4])
    assert finals == [1000 + 10 * 10 * 4] * 5


def test_replay_keeps_each_bet_attached_to_its_own_hand():
    random.seed(0)
    # a win at 8 units and a loss at 1 unit: every session must contain only those two outcomes
    pool, units = [1.0, -1.0], [8, 1]
    finals, *_ = montecarlo.replay_sessions(pool, 1, 1000, 10, 400, sign=1, units=units)
    assert set(finals) == {1080, 990}


# ---------- the report
def test_counter_is_reported_for_the_player_only():
    random.seed(1)
    player = montecarlo.run(make_rules(bots=0), 1_000, pool=3_000, sessions=50)
    assert player["count"] and "STEP 3" in montecarlo.report(player)
    house = montecarlo.run(make_rules(starting_bankroll=5000, role="house"), 1_000, pool=3_000, sessions=50)
    assert house["count"] is None and "STEP 3" not in montecarlo.report(house)


@pytest.mark.slow
def test_counting_beats_flat_betting_on_the_same_hands():
    random.seed(1)
    res = montecarlo.run(make_rules(bots=0), 1_000, pool=300_000, sessions=50)
    c = res["count"]
    assert c["edge"] < res["edge"]                                 # a better (lower) house edge per dollar
    assert c["gain"] - c["gain_ci"] > 0                            # and the gain is bigger than the noise
    assert c["avg_bet"] > res["bet"]                               # because it bets more when the count is high
    assert 0.05 < c["raised"] < 0.30                               # roughly 1 hand in 7 is a raised bet
