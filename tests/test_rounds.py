"""Whole rounds played against a rigged (stacked) shoe, so every outcome is known in advance."""
import game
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
    g = play(["5♠", "6♥", "6♣", "10♠", "10♦", "8♦"])
    assert g.bank == 1020 and g.log == [2.0]


def test_late_surrender_16_vs_10_costs_half_a_bet():
    g = play(["10♠", "6♥", "10♣", "7♦"], surrender="late")
    assert g.bank == 995 and g.log == [-0.5]


def test_surrender_is_not_used_when_it_is_switched_off():
    # 16 vs 10 with no surrender: basic strategy hits. Draws 5 -> 21, dealer 17 -> win.
    g = play(["10♠", "6♥", "10♣", "5♠", "7♦"], surrender="none")
    assert g.bank == 1010


def test_split_aces_get_one_card_each_and_21_is_not_a_blackjack():
    # A,A vs 6: split; hand 1 gets 9 (soft 20), hand 2 gets K (21, but only pays 1:1).
    # Dealer 6+10 = 16 draws 10 -> bust. Both hands win 1 bet.
    g = play(["A♠", "A♥", "6♣", "9♠", "K♦", "10♦", "10♣"])
    assert g.bank == 1020 and g.log == [2.0]


def test_dealer_hits_soft_17_only_when_the_rule_is_on():
    # you stand on 18; dealer has soft 17 (A+6)
    seq = ["10♠", "8♥", "A♣", "6♦", "10♥"]
    assert play(seq).bank == 1010                      # S17: dealer stands on 17, you win with 18
    g = play(seq, dealer_hits_soft_17=True)            # H17: dealer hits, A+6+10 = hard 17, you still win
    assert g.bank == 1010


def test_a_busted_player_does_not_make_the_dealer_draw():
    g = rigged_game(["10♠", "6♥", "10♣", "10♦", "2♦"], surrender="none")   # 16 vs 10: hit, bust with 26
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
    # European style has no surrender: basic strategy hits 16 vs 10. Draws 5 -> 21, dealer 17 -> win.
    g = play(["10♠", "6♥", "10♣", "5♠", "7♦"], surrender="none")
    assert g.bank == 1010


def test_without_a_peek_a_dealer_blackjack_takes_a_split_bet_too():
    # you split aces against the King, then the dealer turns over a blackjack
    seq = ["A♠", "A♥", "K♣", "9♠", "9♥", "A♦"]
    assert play(seq, dealer_bj_takes="all").bank == 980
    assert play(seq, dealer_bj_takes="original").bank == 990       # only the original bet is lost


def test_mixed_tens_can_be_split_by_value_up_to_the_limit(monkeypatch):
    monkeypatch.setattr(game, "basic_action", lambda t, soft, pair, u, r, d, can_s, *_: "p" if can_s else "s")
    tens = ["K♠", "Q♥", "7♣", "J♠", "10♥", "K♦", "Q♣", "10♦"]
    assert len(play(tens, max_splits=2).spots[0].hands) == 3      # K-Q counts as a pair, and a 4th hand is not allowed
    assert len(play(tens + ["10♠", "J♦", "8♦"]).spots[0].hands) == 4   # the default table allows 4
    assert len(play(tens, split_by="rank").spots[0].hands) == 1   # identical ranks only: K-Q is not a pair


def test_a_dealer_blackjack_takes_only_the_original_bet_of_a_doubled_hand():
    seq = ["5♠", "6♥", "K♣", "4♠", "A♦"]                           # 11 vs K doubles, then the dealer has a natural
    assert play(seq).bank == 990
    assert play(seq, dealer_bj_takes="all").bank == 990             # this table just hits 11 vs K, so only one bet is out


def test_split_hands_that_bust_are_lost_even_if_the_dealer_has_blackjack(monkeypatch):
    moves = iter("phh")                                             # split 8-8, then hit both hands until they bust
    monkeypatch.setattr(game, "basic_action", lambda *_: next(moves))
    g = play(["8♠", "8♥", "A♣", "7♠", "7♥", "K♠", "K♥", "K♦"])
    assert g.bank == 980


def test_surrender_against_a_dealer_blackjack():
    seq = ["10♠", "6♥", "10♣", "A♦"]                                # 16 vs 10 gives up, then the dealer has a natural
    assert play(seq).bank == 995                                    # default: half the bet is safe
    assert play(seq, surrender="late").bank == 990                  # late surrender does not beat a dealer blackjack
    assert play(["10♠", "6♥", "A♣", "K♥", "9♦"]).bank == 990        # never against an Ace: 16 hits and busts


def test_the_second_dealer_card_is_dealt_before_the_players_act_only_if_the_dealer_peeks(monkeypatch):
    seen = []
    monkeypatch.setattr(game, "basic_action", lambda *_: seen.append(len(g.dealer)) or "s")
    for peeks in (False, True):
        g = rigged_game(["10♠", "8♥", "9♣", "8♦"], dealer_peeks=peeks)
        g.round()
        assert g.bank == 1010 and len(g.dealer) == 2            # 18 beats 17 either way
    assert seen == [1, 2]
