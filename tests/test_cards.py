"""Card values, hand totals and the shoe."""
import pytest

from game import Hand, Shoe, fmt, total, val


@pytest.mark.parametrize("cards, expected", [
    (["2♠", "3♥"], (5, False)),
    (["K♠", "Q♥"], (20, False)),
    (["A♠", "K♥"], (21, True)),                  # blackjack is a soft 21
    (["A♠", "6♥"], (17, True)),                  # soft 17
    (["A♠", "6♥", "10♦"], (17, False)),          # the ace drops to 1, so it is now hard
    (["A♠", "A♥"], (12, True)),                  # one ace counts 11, the other 1
    (["A♠", "A♥", "9♦"], (21, True)),
    (["A♠", "K♥", "K♦"], (21, False)),
    (["10♠", "6♥", "9♦"], (25, False)),          # bust
    (["A♠"] * 4, (14, True)),
])
def test_total(cards, expected):
    assert total(cards) == expected


def test_card_values():
    assert val("A♠") == 11
    assert [val(c + "♥") for c in ("10", "J", "Q", "K")] == [10, 10, 10, 10]
    assert val("7♦") == 7


def test_fmt_marks_soft_totals_only_when_they_are_not_bust():
    assert fmt(["A♠", "6♥"]) == "A♠ 6♥ (soft 17)"
    assert fmt(["K♠", "6♥"]) == "K♠ 6♥ (16)"


def test_blackjack_needs_two_cards_and_no_split():
    assert Hand(["A♠", "K♥"], 10).bj
    assert not Hand(["7♠", "7♥", "7♦"], 10).bj                # 21 with three cards
    assert not Hand(["A♠", "K♥"], 10, split=True).bj          # 21 after a split is not a natural


@pytest.mark.parametrize("decks", [1, 2, 6, 8])
def test_shoe_has_every_card_of_every_deck(decks):
    shoe = Shoe(decks, 75)
    assert len(shoe.cards) == 52 * decks
    assert len(set(shoe.cards)) == 52
    assert all(shoe.cards.count(c) == decks for c in set(shoe.cards))


def test_shoe_reshuffle_point_and_draw_counter():
    shoe = Shoe(1, 50)
    assert shoe.cut == 26 and not shoe.needs_shuffle()
    for _ in range(25):
        shoe.draw()
    assert not shoe.needs_shuffle()
    shoe.draw()
    assert shoe.needs_shuffle()
    shoe.build()
    assert shoe.dealt == 0 and not shoe.needs_shuffle() and len(shoe.cards) == 52


def test_shoe_rebuilds_instead_of_crashing_when_empty():
    shoe = Shoe(1, 95)
    for _ in range(52):
        shoe.draw()
    assert shoe.draw()                                         # no IndexError
