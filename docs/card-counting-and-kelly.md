# Card counting (Hi-Lo) and Kelly sizing

A plain-language guide to the two ideas behind steps 3 and 4 of the `/montecarlo` report. Back to the [README](../README.md),
or see [Monte Carlo details](monte-carlo.md) for the statistics.

**Contents:** [Hi-Lo card counting](#hi-lo-card-counting) - [The bet spread](#the-bet-spread) - [Kelly sizing](#kelly-sizing) -
[Half Kelly or full Kelly?](#half-kelly-or-full-kelly) - [How the simulator does it](#how-the-simulator-does-it) -
[Try it yourself](#try-it-yourself) - [Limits](#limits) - [Questions you might be asked](#questions-you-might-be-asked)

> The game never shows a count. Counting is only simulated in `/montecarlo`. In a real game you would keep it in your head.

---

## Hi-Lo card counting

**The idea.** A shoe full of tens and aces helps the player: more blackjacks (which pay 3:2), and the dealer busts more often.
A shoe full of small cards helps the dealer. Counting tracks which kind of cards are left, so you can bet more when the shoe
favours you.

**The count.** Give every card that is dealt a score:

| Cards | Score | Why |
|---|---:|---|
| 2, 3, 4, 5, 6 | **+1** | low cards leaving the shoe means more high cards are left |
| 7, 8, 9 | **0** | neutral |
| 10, J, Q, K, A | **-1** | high cards leaving the shoe means fewer are left |

Add the scores up as cards are dealt. That total is the **running count**. A full deck adds up to exactly 0, because the
scores balance (20 cards at +1, 12 at 0, 20 at -1), which is why Hi-Lo is called a *balanced* system.

**The true count.** A running count of +6 means more when there is one deck left than when there are six. So divide by the
decks still in the shoe:

> **true count = running count / decks remaining**

Example: the running count is **+6** and **3 decks** are left, so the true count is **+2**.

**A tiny worked example.** The cards `K 5 3 9 A 2 6 Q` come out of the shoe:

| Card | K | 5 | 3 | 9 | A | 2 | 6 | Q |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Score | -1 | +1 | +1 | 0 | -1 | +1 | +1 | -1 |
| Running count | -1 | 0 | +1 | +1 | 0 | +1 | +2 | +1 |

The running count ends at **+1**. With 4 decks left the true count is +0.25, which is basically neutral.

**What it is worth.** As a rule of thumb, each +1 of true count adds about **0.5%** to the player's edge. Many games cost the
player roughly 0.5% at a true count of 0 (the default Singapore style costs less), so a true count of +2 or more is where the player is ahead. That is why the counter
bets more only when the count is high.

## The bet spread

Counting only tells you *when* the game favours you. You still have to bet more at those moments. The simulator's counter uses
this ladder (1 unit = your `flat_bet`):

| True count | below +2 | +2 | +3 | +4 | +5 or more |
|---|---:|---:|---:|---:|---:|
| Bet (units) | 1 | 2 | 4 | 6 | 8 |

It is capped by `max_bet`. This is called a **1-8 spread**. The counter plays perfect basic strategy on every hand; only the
bet size changes. About one hand in seven gets a raised bet, so counting looks like ordinary play most of the time.

---

## Kelly sizing

**The problem.** The spread is a fixed ladder of dollars. It does not know how much money you have. With $1,000 and bets up to
$80, a bad run can wipe you out even though the game favours you (in one sample run the counter went broke 58.7% of the time,
more than flat betting).

**The idea.** Bet a **share of your current bankroll**, and let the share depend on your edge:

> **bet = bankroll x edge / variance**

- **Edge**: how much you expect to win per dollar bet right now. It rises with the true count.
- **Variance**: how wildly one hand swings. For blackjack it is about **1.3** (a hand's standard deviation is about 1.14 bets,
  and 1.14 x 1.14 is about 1.3).
- **When the edge is zero or negative**, the Kelly player bets the table minimum, because the table does not allow less.

**Why a share of the bankroll?** The bet grows when you win and shrinks when you lose, so a losing streak cannot wipe you out
in one go. Kelly is also the bet size that grows money fastest in the long run (it is named after John Kelly, who worked it out at
Bell Labs in 1956).

**Example.** A $10,000 bankroll, and a game that costs the player 0.5% at a true count of 0:

| True count | Your edge | Spread bet | Full Kelly | Half Kelly |
|---|---:|---:|---:|---:|
| 0 or below | -0.5% or worse | $10 | $10 (minimum) | $10 (minimum) |
| +2 | +0.5% | $20 | 10,000 x 0.5% / 1.3 = **$38** | **$19** |
| +3 | +1.0% | $40 | **$77** | **$38** |
| +5 | +2.0% | $80 | **$154** | **$77** |

Now suppose you lose and the bankroll falls to $6,000. At +3 the spread still bets **$40**, but full Kelly bets
6,000 x 1.0% / 1.3 = about **$46**: it kept the same *share* of what you have left.

**Kelly needs a deep bankroll.** With $1,000 and a $10 minimum bet, the Kelly bet at +3 is only about $8, below the minimum. It
rounds up to $10, so Kelly plays almost exactly like flat betting. The report says so. Kelly only shows its strength when the
minimum bet is a small share of your bankroll (try `/set starting_bankroll 10000`).

## Half Kelly or full Kelly?

Neither is better; it is a trade-off between **growth** and **swings**.

- **Full Kelly** grows fastest in the long run, *if your edge estimate is exactly right*, but it is very swingy.
- **Half Kelly** bets half as much. In theory it keeps about **75% of the growth with about half the swings**.

An example run ($10,000 bankroll on the default table, 1,000,000 real hands, 10,000 hands per session, seed 2):

| | Median final bankroll | Worst 5% of sessions ended at |
|---|---:|---:|
| flat bet | $9,935 | $8,165 |
| spread | $11,625 | $7,815 |
| half Kelly | $12,693 | $6,758 |
| full Kelly | $16,217 | $4,728 |

![flat, spread, half Kelly and full Kelly: typical and unlucky sessions](images/bet-sizing.png)

Full Kelly ended higher in the middle (about $3,500 more than half Kelly), and lower in bad luck (about $2,000 less). Half Kelly
gave up some upside to avoid the worst outcomes.

**Don't read these as typical profits.** This sample was lucky: its house edge came out at 0.05%, while the table's real one is about
0.18%. The same run with seed 1 was unlucky (0.54%), and there the medians were $9,480 flat, $10,720 spread, $10,796 half Kelly and
$11,762 full Kelly. The order is the same; the size of the gain depends heavily on luck, even with a million hands.

**The bigger reason to use half Kelly is estimation error.** Real edges are never known exactly. If you overestimate your edge
and bet twice the right amount, your long-run growth falls to about zero, and bets beyond that lose money. Half Kelly turns
"I overestimated by 2x" into "I bet full Kelly", which still works. Betting a bit too little costs a little growth; betting too
much can cost everything. Half Kelly is the sensible default and full Kelly is the theoretical maximum.

---

## How the simulator does it

1. **The shoe counts silently.** `Shoe` in `game.py` adds the Hi-Lo score of every card it deals and can report the true count.
   The engine writes down the true count just before each hand is bet. Nothing is printed.
2. **Each real hand carries its count.** `measure_game(..., with_counts=True)` returns every hand's result and its true count.
3. **Step 3 (spread).** `bet_units()` turns the true count into a bet size, and `replay_sessions(..., units=...)` replays the
   sessions with each bet attached to its own hand. Flat betting and counting use the **same hands**, so luck cancels out of the
   comparison. The report gives the counter's edge per dollar wagered and the **paired gain** per hand with a 95% range.
4. **Step 4 (Kelly).** `replay_kelly()` plays the hands one after another, because each bet depends on the bankroll at that
   moment: `bet = bankroll x fraction`, rounded to whole dollars, kept between `min_bet` and `max_bet`, never more than you have.
   The fraction is `edge / variance`, where the edge is the game's measured edge at a true count of 0 plus
   `EDGE_PER_COUNT` (0.5%) per true count, and the variance is measured from the pooled hands. Half Kelly uses half the fraction.

## Try it yourself

In the game lobby:

```
/set starting_bankroll 10000
/montecarlo 10000 1000000
```

or from the command line:

```
python3 montecarlo.py -n 10000 --pool 1000000 --set starting_bankroll=10000 --seed 2
```

**The table matters more than the counting.** A counter only gains a little per hand, so a table with a bigger house edge can eat all
of it. Add `--style american` or `--style european` (in the game: `/style american`) and compare.

Read STEP 3 for flat vs counting, and STEP 4 for the four bet sizes. A bigger pool (the second number) makes the comparison
clearer; at the default pool the gain from counting is often "within the noise".

## Limits

- The counter only changes its **bet size**. It does not change how it plays hands based on the count (real counters do, using
  "deviations"), and it does not leave the table when the count is bad. Both would raise its edge a little.
- The edge model (0.5% per true count) is a rule of thumb. The real value changes with the rules and the number of decks.
  If it is too high, Kelly overbets, which is one more reason to prefer half Kelly.
- The game's edge at a true count of 0 is measured from the pool, so it carries the same noise as the house edge
  (see [Monte Carlo details](monte-carlo.md#how-it-works-the-pool-and-the-noise)).
- Counting is simulated for the **player** role only. With `shuffle_every_hand` on, there is nothing to count.
- A counter in a real casino faces things the simulator ignores: casinos watch for counters, and a real shoe has a cut card.
- The simulator plays millions of hands. In a real game you would have to keep a perfect count under pressure. The edge is
  small and the swings are large, so even a correct counter often loses money in a single session.

## Questions you might be asked

**What is Hi-Lo?** A balanced counting system: 2-6 are +1, 7-9 are 0, and 10 through A are -1. A positive count means the
cards left are rich in tens and aces, which favours the player.

**What is the true count and why divide?** Running count divided by decks left. The same running count means more when fewer
cards remain, so dividing makes the number comparable at any point in the shoe.

**Does counting guarantee a win?** No. It turns the player's edge from slightly negative to slightly positive by betting more at good
moments, but the edge is small and the variance is large. Short sessions are still mostly luck.

**What is the Kelly criterion?** The bet size that maximizes long-run growth of a bankroll when you have an edge: roughly
bankroll x edge / variance.

**Why half Kelly?** It keeps most of the growth with far smaller swings and protects against overestimating the edge.

**How do you know the counting result is not just luck?** Flat betting and counting are measured on the same hands, so the luck
mostly cancels. The report gives the paired gain with a 95% range; if the range is above zero, the gain is bigger than the noise.
