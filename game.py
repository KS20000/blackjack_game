"""
game.py - the blackjack engine: cards, the shoe, hands, and how one round
plays out for both roles (PLAYER and HOUSE).

It never calls print()/input() directly. All talking goes through a `con`
(console) object with .say() and .ask(), so the engine stays separate from
the interface and could be driven by tests or a different front-end.

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: CARD HELPERS      cards, totals, how a hand is displayed
  SECTION 2: THE SHOE          the pile of cards and when to reshuffle
  SECTION 3: HANDS AND SEATS
  SECTION 4: THE GAME          one session of play
     4a. session   (run, summary)      4b. one round   (deal, insurance, peek)
     4c. playing   (actions, bots)     4d. money       (payouts, results)
"""
import random
from dataclasses import dataclass, field

from rules import WIDTH, seating
from strategy import basic_action

RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
SUITS = "♠♥♦♣"
PAY = {"3:2": 1.5, "6:5": 1.2, "1:1": 1.0, "2:1": 2.0}  # blackjack payout multipliers
HILO = {"2": 1, "3": 1, "4": 1, "5": 1, "6": 1, "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1}  # Hi-Lo tags; 7-9 are 0
IND = "  "  # indent for everything shown inside a round


class EndSession(Exception):
    """Raised by the console when the user types /end, to unwind out of any prompt."""


# ===== SECTION 1: CARD HELPERS =====
def rank(c):
    """'10♠' -> '10'. Cards are plain strings like 'K♥'."""
    return c[:-1]


def val(c):
    """Blackjack value of one card (Ace counted as 11 here)."""
    return 11 if rank(c) == "A" else 10 if rank(c) in ("10", "J", "Q", "K") else int(rank(c))


def total(cards):
    """Best hand total, demoting Aces from 11 to 1 as needed. Returns (total, is_soft)."""
    t, aces = sum(val(c) for c in cards), sum(rank(c) == "A" for c in cards)
    while t > 21 and aces:
        t -= 10; aces -= 1
    return t, aces > 0


def fmt(cards):
    """Display a hand as 'K♠ 6♦ (16)', marking soft totals."""
    t, soft = total(cards)
    return f"{' '.join(cards)} ({'soft ' if soft and t <= 21 else ''}{t})"


# ===== SECTION 2: THE SHOE =====
class Shoe:
    """
    The pile of cards dealt from. A class (not a list) because it must also
    remember how far into the shoe we are, to know when the cut card is reached.
    """

    def __init__(self, decks, penetration):
        self.decks, self.pen = decks, penetration
        self.build()

    def build(self):
        """(Re)fill with every card of every deck and shuffle."""
        self.cards = [r + s for r in RANKS for s in SUITS] * self.decks
        random.shuffle(self.cards)
        self.cut = int(len(self.cards) * self.pen / 100)  # reshuffle after this many cards
        self.dealt = 0
        self.running = 0                                  # Hi-Lo running count of every card dealt so far

    def draw(self):
        """Deal one card (rebuilds the shoe mid-round in the rare case it runs dry)."""
        if not self.cards:
            self.build()
        self.dealt += 1
        card = self.cards.pop()
        self.running += HILO.get(rank(card), 0)
        return card

    def needs_shuffle(self):
        return self.dealt >= self.cut

    def true_count(self):
        """
        Hi-Lo running count divided by the decks still in the shoe. Positive = the cards left are rich in
        tens and aces, which favours the player. Only used by montecarlo.py; the game never shows it.
        """
        return self.running / max(len(self.cards) / 52, 0.5)


# ===== SECTION 3: HANDS AND SEATS =====
@dataclass
class Hand:
    """
    One hand of cards with its own bet. Separate from Seat because a single
    seat can own several hands after splitting, each with its own state.
    """
    cards: list
    bet: float
    split: bool = False        # came from a split (a 21 is then NOT a natural blackjack)
    done: bool = False         # no more actions allowed (after double / split aces)
    surrendered: bool = False
    extra: float = 0           # the part of `bet` added after the deal (doubles, and all of a split-off hand)

    @property
    def bj(self):
        """A natural blackjack: exactly two cards totalling 21, not from a split."""
        return len(self.cards) == 2 and not self.split and total(self.cards)[0] == 21


@dataclass
class Seat:
    """
    One participant at the table: you, or an AI bot. Holds their bet, their
    hand(s), any insurance bet and running profit. Needed so the same round
    logic works for 1 human player or several bots.
    """
    name: str
    human: bool = False
    bet: float = 0
    hands: list = field(default_factory=list)
    ins: float = 0             # insurance stake for this round (0 = none)
    net: float = 0.0           # running profit/loss over the whole game


# ===== SECTION 4: THE GAME =====
class Game:
    """
    One game session = one bankroll and one shoe, played round after round
    until the user types /end or runs out of money. The rules cannot change
    during a Game; a new Game is created for each /start.

    auto=True makes YOUR hands play themselves by basic strategy (fixed
    min bets, no insurance). montecarlo.py uses that to simulate thousands of
    rounds with no typing.
    """

    def __init__(self, rules, con, auto=False):
        self.r, self.con, self.auto = rules, con, auto
        self.shoe = Shoe(rules.decks, rules.penetration)
        self.bank = float(rules.starting_bankroll)
        self.house = rules.role == "house"
        n = 0 if self.house else rules.hands          # your betting spots (none if you ARE the house)
        self.spots = [Seat("You" if n == 1 else f"You {k + 1}", human=True) for k in range(n)]
        self.bots = [Seat(f"Bot {i + 1}") for i in range(rules.bots)]
        random.randint(0, len(self.bots))              # no longer used; kept so that old seeds still deal the same cards
        you, bots = iter(self.spots), iter(self.bots)  # playing order: seat 1 first (see your_seat)
        self.order = [next(you if who == "you" else bots) for who in seating(rules) if who]
        self.last_bets = [0] * n
        self.rounds = 0
        self.log = None   # set to [] to record every measured hand's result (used by montecarlo.py)
        self.log_tc = []  # the true count when each logged hand was bet (filled alongside self.log)
        self.round_tc = 0.0
        self.dealer, self.dbj = [], False   # this round's dealer cards and whether they were a natural (set in round())
        self.turn = None                    # (seat, hand index) being played right now, or None

    # --- 4a. session (run, summary) ---
    def run(self):
        """Play rounds until broke (or until EndSession is raised by /end)."""
        r = self.r
        self.con.say(f"\n{'=' * WIDTH}\n  GAME STARTED - bankroll ${self.bank:.2f}"
                     f"\n  /rules to re-read the rules  |  /end to finish\n{'=' * WIDTH}")
        while True:
            if (self.house and self.bank <= 0) or \
                    (not self.house and self.bank < r.min_bet * len(self.spots)):
                self.con.say("\n  You're out of money - game over." if self.bank < r.min_bet
                             else f"\n  You can no longer cover {len(self.spots)} minimum bets - game over.")
                return
            self.round()

    def summary(self):
        """End-of-game report shown by main.py after /end or going broke."""
        net = self.bank - self.r.starting_bankroll
        lines = ["", "=" * WIDTH, "  GAME OVER", "=" * WIDTH, "",
                 f"{IND}Rounds played : {self.rounds}",
                 f"{IND}Final bankroll: ${self.bank:.2f}  ({net:+.2f})"]
        if self.bots:
            lines += ["", f"{IND}How the AI players did:"]
            lines += [f"{IND}  {b.name}: {b.net:+.2f}" for b in self.bots]
        return "\n".join(lines)

    # --- 4b. one round (deal, insurance, peek) ---
    def round(self):
        """
        Bet -> deal -> insurance/peek -> everyone plays -> dealer plays -> settle.
        A dealer who peeks takes both cards now; one who does not takes the second only after everyone has played.
        """
        r, con = self.r, self.con
        self.rounds += 1
        if r.shuffle_every_hand or self.shoe.needs_shuffle():
            self.shoe.build(); con.say(f"\n{IND}~ Shuffling the shoe ~")
        self.round_tc = self.shoe.true_count()           # what a card counter would see before betting
        seats = self.take_bets()          # also returns the playing order
        for s in seats:
            s.hands = [Hand([self.shoe.draw(), self.shoe.draw()], s.bet)]; s.ins = 0
        dealer = [self.shoe.draw() for _ in range(2 if r.dealer_peeks else 1)]
        up = dealer[0]
        self.dealer, self.dbj = dealer, total(dealer)[0] == 21   # kept on the game so a front-end can draw the table

        con.say(f"\n{'-' * WIDTH}\n  ROUND {self.rounds}   |   Bankroll ${self.bank:.2f}\n{'-' * WIDTH}\n")
        self.show(seats, dealer, hide=not self.house)

        if rank(up) == "A" and r.insurance and self.spots and not self.auto:
            wager = sum(sp.bet for sp in self.spots)
            con.say("")
            ans = con.ask(f"{IND}Dealer shows an Ace. Insurance for ${wager / 2:g}"
                          f"{' (all your hands)' if len(self.spots) > 1 else ''}? (y/n): ").lower()
            if ans.startswith("y") and self.bank >= wager * 1.5:
                for sp in self.spots: sp.ins = sp.bet / 2
        if r.dealer_peeks and val(up) >= 10:
            con.say(f"\n{IND}Dealer peeks for blackjack...")
            if self.dbj:
                con.say(f"{IND}Dealer has BLACKJACK: {fmt(dealer)}\n")
                return self.settle(seats, dealer, self.dbj)
            con.say(f"{IND}No blackjack.")

        for s in seats:
            i = 0
            while i < len(s.hands):          # while-loop: splits add hands as we go
                self.play_hand(s, i, up); i += 1
        # The dealer only draws if somebody is still in the running.
        live = any(total(h.cards)[0] <= 21 and not h.surrendered and not h.bj
                   for s in seats for h in s.hands)
        self.dealer_turn(dealer, live)
        self.settle(seats, dealer, self.dbj)

    def take_bets(self):
        """
        Collect every bet and return the seats in playing order.
        You are asked once per hand you play; AI players bet at random.
        """
        r, con = self.r, self.con
        if self.house:
            con.ask(f"{IND}Press Enter to deal the next round: ")
        n, spent = len(self.spots), 0
        for k, sp in enumerate(self.spots):
            # Leave enough bankroll for the minimum bet on each remaining hand.
            hi = int(min(r.max_bet, self.bank - spent - r.min_bet * (n - k - 1)))
            label = "your bet" if n == 1 else f"your bet for hand {k + 1} of {n}"
            last = self.last_bets[k]
            hint = f", Enter = ${last}" if last else ""
            while True:
                if self.auto:
                    s = str(r.min_bet)
                else:
                    s = con.ask(f"\n{IND}Place {label} (${r.min_bet}-${hi}{hint}): ")
                if s == "" and r.min_bet <= last <= hi: s = str(last)
                if s.isdigit() and r.min_bet <= int(s) <= hi: break
                con.say(f"{IND}Invalid bet.")
            sp.bet = self.last_bets[k] = int(s)
            spent += sp.bet
        for b in self.bots:
            b.bet = min(r.max_bet, r.min_bet * random.choice([1, 1, 2, 3, 5]))
        return self.order

    # --- 4c. playing hands (actions, bots) ---
    def committed(self):
        """Money already riding on your hands this round, incl. insurance (for affordability checks)."""
        return sum(h.bet for sp in self.spots for h in sp.hands) + sum(sp.ins for sp in self.spots)

    def afford(self, seat, extra):
        """Can this seat put `extra` more on the table? Bots have unlimited credit."""
        return not seat.human or self.bank >= self.committed() + extra

    def play_hand(self, seat, i, up):
        """Run one hand to completion: work out legal actions, get a choice, apply it."""
        r, con = self.r, self.con
        h, first = seat.hands[i], True
        self.turn = (seat, i)
        con.say("")
        while not h.done:
            t, soft = total(h.cards)
            if t >= 21: break
            two = len(h.cards) == 2
            ace_lock = rank(h.cards[0]) == "A" and h.split and not r.resplit_aces
            same = two and (rank(h.cards[0]) == rank(h.cards[1]) if r.split_by == "rank"
                            else val(h.cards[0]) == val(h.cards[1]))
            can_d = (two and (not h.split or r.double_after_split) and self.afford(seat, h.bet)
                     and (r.double_on == "any" or (not soft and (9 if r.double_on == "9-11" else 10) <= t <= 11)))
            can_s = same and not ace_lock and len(seat.hands) <= r.max_splits and self.afford(seat, h.bet)
            can_r = (r.surrender == "late" or (r.surrender == "not-ace" and rank(up) != "A")) and first and two and len(seat.hands) == 1 and not h.split
            act = self.human_action(seat, i, h, can_d, can_s, can_r) if seat.human and not self.auto \
                else self.ai_action(h, up, can_d, can_s, can_r)
            first = False
            if act == "h":
                h.cards.append(self.shoe.draw())
            elif act == "s":
                break
            elif act == "d":
                h.extra += h.bet; h.bet *= 2; h.cards.append(self.shoe.draw()); h.done = True
            elif act == "r":
                h.surrendered = True
                con.say(f"{IND}{seat.name} surrender{'s' if not seat.human else ''}.")
                break
            elif act == "p":
                h2 = Hand([h.cards.pop()], h.bet, split=True, extra=h.bet); h.split = True
                h.cards.append(self.shoe.draw()); h2.cards.append(self.shoe.draw())
                seat.hands.insert(i + 1, h2)
                if rank(h.cards[0]) == "A" and not r.hit_split_aces:
                    h.done = h2.done = True
            if seat.human:
                con.say(f"{IND}=> {fmt(h.cards)}")
            elif act in ("h", "d", "p"):
                verb = dict(h="hits", d="doubles", p="splits")[act]
                con.say(f"{IND}{seat.name} {verb} -> {fmt(h.cards)}")
        if not seat.human:
            if h.bj: con.say(f"{IND}{seat.name} has BLACKJACK: {fmt(h.cards)}")
            elif total(h.cards)[0] > 21: con.say(f"{IND}{seat.name} busts with {fmt(h.cards)}")
            elif not h.surrendered: con.say(f"{IND}{seat.name} stands on {fmt(h.cards)}")

    def ai_action(self, h, up, can_d, can_s, can_r):
        """Basic-strategy decision for bots (and for your hands in auto mode)."""
        t, soft = total(h.cards)
        two = len(h.cards) == 2
        pair = val(h.cards[0]) if two and val(h.cards[0]) == val(h.cards[1]) else 0
        return basic_action(t, soft, pair, val(up), self.r, can_d, can_s, can_r, two)

    def human_action(self, seat, i, h, can_d, can_s, can_r):
        """Ask the user for an action, offering only the legal ones."""
        opts = ["h", "s"] + ["d"] * can_d + ["p"] * can_s + ["r"] * can_r
        label = "  ".join(dict(h="[H]it", s="[S]tand", d="[D]ouble", p="s[P]lit", r="su[R]render")[o]
                          for o in opts)
        who = seat.name + (f" - hand {i + 1}" if len(seat.hands) > 1 else "")
        self.con.say(f"{IND}{who}: {fmt(h.cards)}")
        while True:
            a = self.con.ask(f"{IND}Your move  {label}: ").lower()[:1]
            if a in opts: return a
            self.con.say(f"{IND}Not an available action.")

    def dealer_turn(self, dealer, live):
        """Show (or first deal) the second card, then draw. In house role the user decides (unless forced by rules)."""
        r, con = self.r, self.con
        self.turn = None
        if len(dealer) == 1:                             # no peek: the second card is only dealt now
            dealer.append(self.shoe.draw())
            self.dbj = total(dealer)[0] == 21
            con.say(f"\n{IND}Dealer takes a second card: {fmt(dealer)}")
        else:
            con.say(f"\n{IND}Dealer reveals: {fmt(dealer)}")
        if not live: return
        while True:
            t, soft = total(dealer)
            if t >= 21: break
            must = t < 17 or (t == 17 and soft and r.dealer_hits_soft_17)
            if self.house and not r.house_must_follow_rules and not self.auto:
                while (a := con.ask(f"{IND}Dealer move  [H]it  [S]tand: ").lower()[:1]) not in ("h", "s"):
                    con.say(f"{IND}Type h or s.")
                hit = a == "h"
            else:
                hit = must
            if not hit: break
            dealer.append(self.shoe.draw())
            con.say(f"{IND}Dealer draws {dealer[-1]} -> {fmt(dealer)}")

    # --- 4d. money (payouts and results) ---
    def hand_net(self, h, dealer, dbj):
        """Profit/loss for one hand (negative = lost). Order of checks matters: see comments."""
        r = self.r
        dt, ht = total(dealer)[0], total(h.cards)[0]
        if h.surrendered:                                      # late surrender does not save you from a dealer natural
            return -h.bet if dbj and r.surrender == "late" else -h.bet / 2
        if ht > 21: return -h.bet                              # player busts first, always loses
        if h.bj: return 0 if dbj else h.bet * PAY[r.blackjack_payout]
        if dbj:                                                # dealer natural beats everything else
            return h.extra - h.bet if r.dealer_bj_takes == "original" else -h.bet
        if r.five_card_charlie and len(h.cards) >= 5: return h.bet
        if dt > 21: return 0 if (dt == 22 and r.dealer_22_pushes) else h.bet
        return h.bet if ht > dt else -h.bet if ht < dt else 0

    def settle(self, seats, dealer, dbj):
        """Pay out every hand (and insurance) and update the bankroll."""
        con = self.con
        con.say(f"\n{IND}RESULTS\n{IND}{'-' * 7}")
        for s in seats:
            net = 0.0
            for i, h in enumerate(s.hands, 1):
                n = self.hand_net(h, dealer, dbj); net += n
                word = "WIN " if n > 0 else "LOSE" if n < 0 else "PUSH"
                con.say(f"{IND}{s.name:<6} hand {i}: {fmt(h.cards):<28} {word} {n:+.2f}")
            if s.ins:
                net += s.ins * 2 if dbj else -s.ins
                con.say(f"{IND}{s.name:<6} insurance: {'won' if dbj else 'lost'}")
            s.net += net
            if self.log is not None and (s.human or self.house):
                self.log_tc.append(self.round_tc)
                self.log.append(net / s.bet)    # result in bet units: your hands (or the bots', if you are the house)
            if s.human: self.bank += net                # your own hands change your bankroll
            elif self.house: self.bank = max(self.bank - net, 0)   # as the house you win what the bots lose (and can lose it all, never more)
            # (bots next to you in the player role never touch your bankroll)
        con.say(f"\n{IND}Bankroll: ${self.bank:.2f}\n")

    def show(self, seats, dealer, hide):
        """Print the table after the deal. A hole card (only dealt if the dealer peeks) is hidden from the player role."""
        con = self.con
        con.say(f"{IND}Dealer : {dealer[0]}" if len(dealer) == 1 else f"{IND}Dealer : {dealer[0]} [??]" if hide
                else f"{IND}Dealer : {fmt(dealer)}   (you can see the hole card)")
        con.say("")
        for s in seats:
            for h in s.hands:
                con.say(f"{IND}{s.name:<6} : {fmt(h.cards):<26} bet ${h.bet:g}")
