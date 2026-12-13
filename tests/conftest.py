"""Shared helpers for the tests."""
import pytest

from game import Game
from rules import Rules, set_rule


class SilentConsole:
    """A console that says nothing and 'types' nothing, so the engine can run without a keyboard."""
    def say(self, *a): pass
    def ask(self, prompt): return ""


def make_rules(**changes):
    """Rules() with changes applied through the real validator, e.g. make_rules(decks=1, bots=0)."""
    rules = Rules()
    for name, value in changes.items():
        value = "on" if value is True else "off" if value is False else str(value)
        assert set_rule(rules, name, value) is None, (name, value)
    return rules


def rigged_game(sequence, **changes):
    """
    An auto-playing game (basic strategy, minimum bet, no bots) whose shoe deals `sequence` in order.
    Deal order: your 2 cards, the dealer's up-card, your draws, then the dealer's second card and draws.
    With dealer_peeks on, the dealer's second card comes right after the up-card instead.
    """
    rules = make_rules(bots=0, **changes)
    game = Game(rules, SilentConsole(), auto=True)
    game.shoe.cards = list(reversed(sequence))      # the shoe deals from the end of the list
    game.log = []
    return game


@pytest.fixture
def game():
    """A plain default game with a silent console."""
    return Game(Rules(), SilentConsole(), auto=True)
