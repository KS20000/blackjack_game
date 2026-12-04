"""Game.hand_net: profit or loss of one hand. The order of the checks decides who wins ties."""
import pytest

from conftest import SilentConsole, make_rules
from game import Game, Hand, total


def net(player, dealer, bet=10, split=False, surrendered=False, **rules):
    g = Game(make_rules(**rules), SilentConsole(), auto=True)
    hand = Hand(list(player), bet, split=split, surrendered=surrendered)
    dealer = list(dealer)
    dealer_bj = len(dealer) == 2 and total(dealer)[0] == 21
    return g.hand_net(hand, dealer, dealer_bj)


BJ = ["A♠", "K♥"]
T20 = ["K♠", "Q♥"]
T18 = ["10♠", "8♥"]
BUST = ["10♠", "6♥", "9♦"]


@pytest.mark.parametrize("payout, expected", [("3:2", 15), ("6:5", 12), ("1:1", 10), ("2:1", 20)])
def test_blackjack_payouts(payout, expected):
    assert net(BJ, T18, blackjack_payout=payout) == expected


def test_blackjack_pushes_dealer_blackjack():
    assert net(BJ, ["A♦", "Q♦"]) == 0


def test_dealer_blackjack_beats_a_normal_21():
    assert net(["7♠", "7♥", "7♦"], BJ) == -10


def test_split_21_is_not_a_blackjack_so_it_only_wins_1_to_1():
    assert net(BJ, T18, split=True) == 10


def test_player_bust_loses_even_if_dealer_busts_too():
    assert net(BUST, BUST) == -10


def test_dealer_bust_pays_even_money():
    assert net(T18, BUST) == 10


def test_higher_total_wins_lower_loses_equal_pushes():
    assert net(T20, T18) == 10
    assert net(T18, T20) == -10
    assert net(T18, ["9♠", "9♥"]) == 0


def test_surrender_loses_half():
    assert net(T18, T20, surrendered=True) == -5


def test_doubled_bet_scales_the_result():
    assert net(T20, T18, bet=20) == 20


def test_dealer_22_push_rule():
    dealer22 = ["10♠", "6♥", "6♦"]
    assert net(T18, dealer22) == 10
    assert net(T18, dealer22, dealer_22_pushes=True) == 0
    assert net(T18, BUST, dealer_22_pushes=True) == 10          # 25 still busts


def test_five_card_charlie():
    charlie = ["2♠", "3♥", "4♦", "5♣", "2♥"]                   # 16 with five cards
    assert net(charlie, T20) == -10
    assert net(charlie, T20, five_card_charlie=True) == 10
    assert net(BUST + ["2♠", "3♠"], T18, five_card_charlie=True) == -10   # a bust is still a bust
