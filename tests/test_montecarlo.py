"""The Monte Carlo layer: input checks, the session replay maths, reproducibility and the reports."""
import random

import pytest

import montecarlo
from conftest import make_rules
from rules import Rules


# ---------- input validation
@pytest.mark.parametrize("hands, pool", [(500, 100_000), (5_000, 5_000), (5_000, 2_000_000), (200_000, 100_000)])
def test_validate_rejects_out_of_range_hands_or_pool(hands, pool):
    assert montecarlo.validate(Rules(), hands, pool)


def test_validate_accepts_the_defaults():
    assert montecarlo.validate(Rules(), 5_000) is None


def test_validate_rejects_a_bet_outside_table_limits_or_above_bankroll():
    assert montecarlo.validate(make_rules(flat_bet=5), 5_000)                    # below min_bet 10
    assert montecarlo.validate(make_rules(starting_bankroll=10, flat_bet=20), 5_000)


# ---------- replay_sessions: with a fixed pool the answers are exact
def test_replay_with_only_wins_is_deterministic():
    finals, lows, highs, broke = montecarlo.replay_sessions([1.0], 100, 1000, 10, 20, sign=1)
    assert finals == [2000] * 20 and broke == 0
    assert lows == [1000] * 20 and highs == [2000] * 20


def test_replay_with_only_losses_goes_broke_and_never_negative():
    finals, lows, highs, broke = montecarlo.replay_sessions([-1.0], 500, 100, 10, 20, sign=1)
    assert broke == 20 and finals == [0] * 20 and min(lows) == 0


def test_replay_house_sign_flips_the_result():
    finals, *_ = montecarlo.replay_sessions([-1.0], 10, 1000, 10, 5, sign=-1)    # players lose, house wins
    assert finals == [1100] * 5


def test_replay_average_matches_the_pool_mean():
    random.seed(7)
    pool = [1, -1, -1, 1.5, 0, -1, 1, -2]            # mean -0.3125
    finals, *_ = montecarlo.replay_sessions(pool, 200, 10**9, 1, 400, sign=1)
    avg_per_hand = (sum(finals) / len(finals) - 10**9) / 200
    assert avg_per_hand == pytest.approx(sum(pool) / len(pool), abs=0.1)


# ---------- measuring the real game
def test_measure_game_returns_exactly_pool_results_in_valid_bet_units():
    random.seed(1)
    results = montecarlo.measure_game(make_rules(bots=0), 2_000)
    assert len(results) == 2_000
    allowed = {-0.5, 1.5, *range(-8, 9)}           # at most 4 split hands, each doubled
    assert set(results) <= allowed | {float(x) for x in allowed}


@pytest.mark.slow
def test_house_edge_is_in_a_sane_range_for_the_default_game():
    random.seed(2024)
    res = montecarlo.run(make_rules(bots=0), 5_000, pool=30_000, sessions=100)
    # true edge is about 0.4%; with 30k hands the 95% noise is about +/-1.3%. 4 sigma = a generous bug-catcher.
    assert abs(res["edge"]) < 0.03
    assert res["ci"] == pytest.approx(0.0129, abs=0.003)


@pytest.mark.slow
def test_six_to_five_blackjack_is_clearly_worse_for_the_player_than_three_to_two():
    random.seed(11)
    good = montecarlo.measure_game(make_rules(bots=0), 40_000)
    bad = montecarlo.measure_game(make_rules(bots=0, blackjack_payout="6:5"), 40_000)
    assert sum(bad) / len(bad) < sum(good) / len(good) - 0.003      # truth: about 1.3 points worse


# ---------- run / reports
@pytest.mark.slow
def test_same_seed_gives_identical_results():
    a = montecarlo.run(Rules(), 1_000, pool=3_000, sessions=50, seed=5)
    b = montecarlo.run(Rules(), 1_000, pool=3_000, sessions=50, seed=5)
    assert a["finals"] == b["finals"] and a["edge"] == b["edge"]


@pytest.mark.slow
@pytest.mark.parametrize("role", ["player", "house"])
def test_report_contains_the_key_sections_and_no_negative_bankroll(role):
    out = montecarlo.run_report(make_rules(bots=3, starting_bankroll=5000, role=role), 1_000, pool=3_000, sessions=50, seed=1)
    assert "HOUSE EDGE" in out and "Went BROKE" in out
    assert "$-" not in out


@pytest.mark.slow
def test_compare_reports_the_rule_change_and_says_nothing_when_identical():
    a = montecarlo.run(Rules(), 1_000, pool=3_000, sessions=50, seed=1)
    b = montecarlo.run(make_rules(blackjack_payout="6:5"), 1_000, pool=3_000, sessions=50, seed=2)
    text = montecarlo.compare(a, b)
    assert "blackjack_payout: 3:2 -> 6:5" in text and "House edge" in text
    assert "nothing" in montecarlo.compare(a, a)
