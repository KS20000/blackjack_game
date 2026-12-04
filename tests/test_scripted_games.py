"""
Smoke tests: play whole games through the real Console with random (but valid) keyboard answers,
in both roles and under many rule combinations. They pass if nothing crashes or breaks an invariant.
"""
import contextlib
import io
import random

import pytest

import main as m
from game import EndSession, Game
from rules import Rules, set_rule

SCENARIOS = [
    [],
    [("bots", "3"), ("starting_bankroll", "5000"), ("role", "house")],
    [("bots", "1"), ("hands", "2")],                                   # 1 bot, 2 hands at a 5-seat table
    [("bots", "0"), ("hands", "5")],
    [("table_seats", "7"), ("bots", "6"), ("starting_bankroll", "5000"), ("role", "house")],
    [("bots", "3"), ("surrender", "late"), ("dealer_peeks", "on")],     # the classic casino table
    [("max_splits", "0"), ("surrender", "none"), ("insurance", "off")],
    [("decks", "1"), ("dealer_hits_soft_17", "on"), ("dealer_peeks", "off"), ("five_card_charlie", "on"),
     ("split_by", "value"), ("resplit_aces", "on"), ("hit_split_aces", "on"),
     ("blackjack_payout", "6:5"), ("shuffle_every_hand", "on")],
]


def play(monkeypatch, changes, max_prompts=400):
    """Play one game with random answers until `max_prompts` prompts have been answered, then /end it."""
    rules = Rules()
    for k, v in changes:
        assert set_rule(rules, k, v) is None, (k, v)
    console = m.Console(rules)
    console.in_game = True
    asked = {"n": 0}

    def fake_input(prompt):
        asked["n"] += 1
        if asked["n"] > max_prompts:
            raise EndSession
        if "bet" in prompt:
            return random.choice(["10", "20", ""])
        if "Insurance" in prompt:
            return random.choice("yn")
        if "Press Enter" in prompt:
            return ""
        if "Dealer move" in prompt:
            return random.choice("hs")
        return random.choice("hsdpr")                                  # "your move"

    monkeypatch.setattr(m, "input", fake_input, raising=False)
    game = Game(rules, console)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            game.run()
        except EndSession:
            pass
    return game


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: ",".join(f"{k}={v}" for k, v in s) or "defaults")
def test_random_games_never_crash_and_keep_the_bankroll_sane(monkeypatch, seed, scenario):
    random.seed(seed)
    game = play(monkeypatch, scenario)
    assert game.rounds > 0
    assert game.bank >= 0              # neither role can ever end with a negative bankroll
    assert "GAME OVER" in game.summary()
