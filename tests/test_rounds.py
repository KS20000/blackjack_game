"""Whole rounds played against a rigged (stacked) shoe, so every outcome is known in advance."""
from conftest import rigged_game


def play(sequence, **rules):
    g = rigged_game(sequence, **rules)
    g.round()
    return g


def test_player_blackjack_pays_3_to_2():
    g = play(["A♠", "K♥", "9♣", "8♦"])
    assert g.bank == 1015 and g.log == [1.5]


def test_player_blackjack_vs_dealer_blackjack_pushes():
    g = play(["A♠", "K♥", "A♦", "Q♣"])
    assert g.bank == 1000 and g.log == [0]


def test_dealer_blackjack_is_found_by_the_peek_before_the_player_acts():
    g = play(["K♠", "Q♥", "A♦", "K♣"], dealer_peeks=True)                 # player 20 loses to a dealer natural
    assert g.bank == 990 and g.log == [-1]


def test_no_peek_means_the_player_still_plays_and_can_win_a_stand_off():
    g = play(["K♠", "Q♥", "A♦", "K♣"], dealer_peeks=False)
    assert g.bank == 990                               # dealer 21 still beats 20


def test_stand_on_20_beats_dealer_17():
    g = play(["K♠", "Q♥", "10♦", "7♣"])
    assert g.bank == 1010


def test_doubling_11_against_6_wins_double_when_dealer_busts():
    # you: 5+6 doubles, draws 10 (21). Dealer 6+10 = 16 must hit, draws 8 -> 24.
    g = play(["5♠", "6♥", "6♣", "10♦", "10♠", "8♦"])
    assert g.bank == 1020 and g.log == [2.0]


def test_late_surrender_16_vs_10_costs_half_a_bet():
    g = play(["10♠", "6♥", "10♣", "7♦"], surrender="late")
    assert g.bank == 995 and g.log == [-0.5]


def test_surrender_is_not_used_when_it_is_switched_off():
    # 16 vs 10 with no surrender: basic strategy hits. Draws 5 -> 21, dealer 17 -> win.
    g = play(["10♠", "6♥", "10♣", "7♦", "5♠"], surrender="none")
    assert g.bank == 1010


def test_split_aces_get_one_card_each_and_21_is_not_a_blackjack():
    # A,A vs 6: split; hand 1 gets 9 (soft 20), hand 2 gets K (21, but only pays 1:1).
    # Dealer 6+10 = 16 draws 10 -> bust. Both hands win 1 bet.
    g = play(["A♠", "A♥", "6♣", "10♦", "9♠", "K♦", "10♣"])
    assert g.bank == 1020 and g.log == [2.0]


def test_dealer_hits_soft_17_only_when_the_rule_is_on():
    # you stand on 18; dealer has soft 17 (A+6)
    seq = ["10♠", "8♥", "A♣", "6♦", "10♥"]
    assert play(seq).bank == 1010                      # S17: dealer stands on 17, you win with 18
    g = play(seq, dealer_hits_soft_17=True)            # H17: dealer hits, A+6+10 = hard 17, you still win
    assert g.bank == 1010


def test_a_busted_player_does_not_make_the_dealer_draw():
    g = rigged_game(["10♠", "6♥", "10♣", "2♦", "10♦"], surrender="none")   # 16 vs 10: hit, bust with 26
    g.round()
    assert g.bank == 990 and len(g.shoe.cards) == 0    # dealer drew nothing beyond the deal


def test_house_bankroll_stops_at_zero_instead_of_going_negative():
    from conftest import SilentConsole, make_rules
    from game import Game, Hand
    g = Game(make_rules(bots=3, starting_bankroll=5000, role="house"), SilentConsole(), auto=True)
    g.bank = 5
    bot = g.bots[0]
    bot.hands = [Hand(["10♠", "9♥"], 50)]                      # bot wins $50 from a house holding $5
    g.settle([bot], ["10♦", "7♣"], dbj=False)
    assert g.bank == 0


def test_with_no_surrender_a_16_against_10_is_played_out_instead():
    # the default table has no surrender: basic strategy hits 16 vs 10. Draws 5 -> 21, dealer 17 -> win.
    g = play(["10♠", "6♥", "10♣", "7♦", "5♠"])
    assert g.bank == 1010


def test_without_a_peek_a_dealer_blackjack_takes_a_doubled_bet_too():
    # the default table does not peek. Dealer hits soft 17, so you double 11 against the Ace, then lose twice your bet
    g = play(["5♠", "6♥", "A♦", "K♣", "10♠"], dealer_hits_soft_17=True)
    assert g.bank == 980
