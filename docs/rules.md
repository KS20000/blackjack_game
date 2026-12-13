# Rules reference

Every rule you can change with `/set <rule> <value>` in the game, and the basic-strategy chart the AI players use.
Back to the [README](../README.md).

**Contents:** [Ready-made rules](#ready-made-rules) - [Every rule](#every-rule) - [Strategy chart](#strategy-chart)

## Ready-made rules

`/rules <name>` sets all the rules a casino decides in one go (on the website, use the buttons above the rules). It leaves your
seats, bots, bankroll and bet limits alone, and you can still change any rule afterwards.

| | `singapore` (default) | `american` | `european` |
|---|---|---|---|
| Dealer's second card | after all players | at the start, checked for blackjack | after all players |
| Dealer on soft 17 | stands | hits | stands |
| Dealer blackjack after you double or split | loses only your original bet, plus hands that bust | found before you can double or split | loses every bet |
| Surrender (half your bet back) | yes, except against an ace | yes, after the dealer checks | no |
| Most hands after splitting | 4 | 4 | 3 |

All three use 6 decks, pay 3:2 for blackjack, split by value, let you double any two cards and after a split, and split aces once
with one card each. Casinos differ, even within a country, so these are typical versions and not a promise about any one table.
The Singapore rules follow the published rulebooks for live tables there
([Marina Bay Sands Lucky 8](https://www.gra.gov.sg/api/media/de4bc036-40b1-44bf-b5ef-4869cd61f52c/mbs-blackjack-lucky-8-game-rules-version-5.pdf),
[Resorts World Sentosa Blackjack](https://www.gra.gov.sg/api/media/262f1827-6fe8-4d49-853b-ed5fd853ee00/rws-game-rules---blackjack-v5.pdf)),
without their side bets. The rulebooks allow a range of decks; 6 is our choice. How the three compare, over 60 million hands
each: [the full comparison](style-comparison.md).

## Every rule

Type `/?` in the game for this list with your current values. Rules are locked during a game: `/end` first, then `/set`.

| Rule | Options | Default | What it does |
|---|---|---|---|
| **Table & Role** | | | |
| `role` | player / house | player | Play as the player or as the house (dealer). The house needs at least 1 bot and a `starting_bankroll` of at least $5,000: set those first |
| `decks` | 1-8 | 6 | Number of decks in the shoe |
| `penetration` | 20-95 | 75 | Percent of the shoe dealt before reshuffling |
| `shuffle_every_hand` | on / off | off | Reshuffle before every round |
| `table_seats` | 1-7 | 7 | Betting spots at the table (bots + your hands must fit) |
| `your_seat` | 1-7 | 4 | Where YOU sit: seat 1 plays first, the highest seat plays last (a smaller table gives you its last seat) |
| `bots` | 0-6 | 0 | AI players sitting at the table (they play basic strategy) |
| `hands` | 1-7 | 1 | Hands YOU play each round, each with its own bet (player role) |
| **Dealer** | | | |
| `dealer_hits_soft_17` | on / off | off | Dealer hits on soft 17 (H17) instead of standing (S17) |
| `dealer_peeks` | on / off | off | On: hidden second card, checked for blackjack on an Ace or 10. Off: dealt after you play |
| `dealer_bj_takes` | original / all | original | No peek only: a dealer blackjack takes just your original bet (plus hands that bust), or doubles and splits too |
| `dealer_22_pushes` | on / off | off | Dealer total of exactly 22 pushes instead of busting |
| `house_must_follow_rules` | on / off | off | House role: dealer is forced to hit/stand by the rules |
| **Payouts & Side Rules** | | | |
| `blackjack_payout` | 3:2 / 6:5 / 1:1 / 2:1 | 3:2 | Payout for a natural blackjack |
| `insurance` | on / off | on | Offer insurance when the dealer shows an Ace |
| `five_card_charlie` | on / off | off | 5 cards totalling 21 or less wins automatically |
| `surrender` | none / late / not-ace | not-ace | Give up half your bet: never, late (a dealer blackjack still takes it all), or any time except against an Ace |
| **Doubling & Splitting** | | | |
| `double_on` | any / 9-11 / 10-11 | any | Hard totals you may double on |
| `double_after_split` | on / off | on | Allow doubling after a split |
| `max_splits` | 0-7 | 3 | Times you may split per round (0 = no splitting, 1 = split once) |
| `split_by` | rank / value | value | Split identical ranks only, or any equal-value cards (such as K-Q) |
| `resplit_aces` | on / off | off | Allow re-splitting aces |
| `hit_split_aces` | on / off | off | Allow drawing more than one card on split aces |
| **Money** | | | |
| `starting_bankroll` | 10-1000000 | 1000 | Starting bankroll in $ (also used by /montecarlo) |
| `flat_bet` | 1-100000 | 10 | Flat bet per hand used by /montecarlo (in a real game you type each bet) |
| `min_bet` | 1-10000 | 10 | Table minimum bet |
| `max_bet` | 1-100000 | 500 | Table maximum bet |

`/set bot_seats 1,3,6` also works: it says which seats the bots sit in (`auto` puts them next to you). It is not one of the rules, because
where anyone sits [does not change the odds](monte-carlo.md).

## Strategy chart

Find your hand on the left and the dealer's **up-card** across the top. This chart is for the **default table** (Singapore rules). It is generated by the same code the AI players use, and `/chart` in the game shows the chart for **your** current rules.

Basic strategy: 6 deck(s), dealer stands on soft 17, double after split on, surrender not-ace, dealer does not peek (a dealer blackjack takes only the original bet)

**HARD TOTALS**

| You have \ Dealer shows | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | A |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 or less | H | H | H | H | H | H | H | H | H | H |
| 9 | H | D | D | D | D | H | H | H | H | H |
| 10 | D | D | D | D | D | D | D | D | H | H |
| 11 | D | D | D | D | D | D | D | D | D | H |
| 12 | H | H | S | S | S | H | H | H | H | H |
| 13 | S | S | S | S | S | H | H | H | H | H |
| 14 | S | S | S | S | S | H | H | H | Rh | H |
| 15 | S | S | S | S | S | H | H | H | Rh | H |
| 16 | S | S | S | S | S | H | H | Rh | Rh | H |
| 17+ | S | S | S | S | S | S | S | S | S | S |

**SOFT TOTALS (Ace counts as 11)**

| You have \ Dealer shows | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | A |
|---|---|---|---|---|---|---|---|---|---|---|
| A,2 | H | H | H | D | D | H | H | H | H | H |
| A,3 | H | H | H | D | D | H | H | H | H | H |
| A,4 | H | H | D | D | D | H | H | H | H | H |
| A,5 | H | H | D | D | D | H | H | H | H | H |
| A,6 | H | D | D | D | D | H | H | H | H | H |
| A,7 | S | Ds | Ds | Ds | Ds | S | S | H | H | H |
| A,8 | S | S | S | S | S | S | S | S | S | S |
| A,9 | S | S | S | S | S | S | S | S | S | S |

**PAIRS**

| You have \ Dealer shows | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | A |
|---|---|---|---|---|---|---|---|---|---|---|
| A,A | P | P | P | P | P | P | P | P | P | P |
| 2,2 | P | P | P | P | P | P | H | H | H | H |
| 3,3 | P | P | P | P | P | P | H | H | H | H |
| 4,4 | H | H | H | P | P | H | H | H | H | H |
| 5,5 | D | D | D | D | D | D | D | D | H | H |
| 6,6 | P | P | P | P | P | H | H | H | H | H |
| 7,7 | P | P | P | P | P | P | H | H | Rh | H |
| 8,8 | P | P | P | P | P | P | P | P | Rp | P |
| 9,9 | P | P | P | P | P | S | P | P | S | S |
| 10,10 | S | S | S | S | S | S | S | S | S | S |

H = hit   S = stand   D = double (hit if not allowed)   Ds = double (stand if not allowed)
P = split   Rh/Rs/Rp = surrender if allowed, otherwise hit/stand/split

**What changes the chart** (type `/chart` to see it for your rules):

- **Surrender.** `Rh` and `Rp` mean surrender, or hit / split if you cannot. With `not-ace` and no peek you give up before the
  dealer can have blackjack, so it is worth doing more often: 14, 15, 16 and 8,8 against a 10. With `late` it is 16 vs 9, 10 and
  A, and 15 vs 10.
- **What a dealer blackjack takes.** With `dealer_bj_takes all` and no peek, a dealer blackjack also takes your doubles and
  splits, so just hit 11 vs 10, 8,8 vs 10 and A, and A,A vs A.
- **Dealer hits soft 17.** Also double 11 vs A, A,7 vs 2 and A,8 vs 6. With late surrender, also give up 15 and 17 vs A and 8,8
  vs A. Without a peek, hit 8,8 vs A: split hands bust too often to be worth a second bet.
- **Fewer decks, or no double after a split.** Single deck has a few more doubles and splits, and without double-after-split you
  split fewer small pairs. Two-deck games use the multi-deck chart (the true one differs in a couple of marginal spots).

Basic strategy minimises the house edge; it does **not** make you win every session.
