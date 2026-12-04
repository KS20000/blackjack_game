# Monte Carlo: how it works and how far to trust it

The details behind the `/montecarlo` command. For how to run it, see the [README](../README.md#monte-carlo-what-could-happen-to-my-money).

**Contents:** [Reading the report](#reading-the-report) - [Card counting (step 3)](#card-counting-step-3) - [How it works: the pool and the noise](#how-it-works-the-pool-and-the-noise) - [Does it match published figures?](#does-it-match-published-figures) - [Limits](#limits-to-know-about)

## Reading the report

A real report (default rules, $1,000 start, flat $10 bet, 10,000 hands per session):

```
==============================================================
  MONTE CARLO - WHAT COULD HAPPEN TO YOUR MONEY
==============================================================

  SETUP (your current rules)
    Rules      : 6 deck(s), dealer stands on soft 17, blackjack 3:2, surrender late, double after split on
    You are    : the PLAYER, playing basic strategy
    Money      : start with $1,000 (starting_bankroll), flat bet $10 per hand (flat_bet)
    Session    : 10,000 hands      Sessions simulated: 1,000

  STEP 1 - THE GAME ITSELF (100,000 real hands played by the engine)
    Player wins 42.5%   House wins 48.9%   Pushes 8.6%
    HOUSE EDGE  +0.07%   (95% range: -0.64% to +0.78%)
    On average your result per hand: -$0.007
    So over 10,000 hands the expected result is -$68   (95% range: -$778 to +$641)

  THE FIRST REAL SESSION (hand by hand, from the real hands above)
    Ended with $5   lowest $5   highest $1,485   - WENT BROKE

  STEP 2 - 1,000 IMAGINARY SESSIONS OF 10,000 HANDS (starting with $1,000)
    Worst 5% of sessions ended at or below  $           0
    25% ended at or below                   $           5
    Median (the middle session)             $         785
    75% ended at or below                   $       1,665
    Best 5% of sessions ended at or above   $       2,890
    Average final bankroll                  $         973

    Finished AHEAD of the starting $1,000: 43.7% of sessions
    Went BROKE (couldn't cover another $10 bet): 38.5% of sessions
    Average lowest point $328   Average highest point $1,876

    Where sessions ended (final bankroll):
      $         0 to $       432  ############################## 41.0%
      $       432 to $       865  ########                       10.9%
      $       865 to $     1,298  #########                      12.4%
      $     1,298 to $     1,730  #########                      12.1%
      $     1,730 to $     2,162  #######                         9.7%
      $     2,162 to $     2,595  ####                            5.6%
      $     2,595 to $     3,028  ###                             4.3%
      $     3,028 to $     3,460  ##                              2.2%
      $     3,460 to $     3,892  #                               1.3%
      $     3,892 to $     4,325                                  0.5%
```

- **STEP 1** is the game itself: how often the player and the house win, and the **house edge** with its 95% range.
  A positive edge means the house wins on average. "Your result per hand" and the expected result over the session are
  the same edge expressed in dollars.
- **THE FIRST REAL SESSION** is one actual run from the real hands, hand by hand.
- **STEP 2** is the spread of outcomes across the imaginary sessions: the worst 5%, the middle session (median), the best
  5%, the share that finished ahead, the share that went broke (could not cover another bet), and a histogram.

(In this sample the measured edge is only +0.07% with a range of about +/-0.7% - an example of the noise explained next.)

## Card counting (step 3)

For the player role, every report ends with a third step: the **same real hands**, replayed by a card counter.

**The Hi-Lo count.** Each card dealt changes a running count: 2-6 count **+1** (they help the dealer, and leaving the shoe helps
you), 7-9 count **0**, and 10, J, Q, K, A count **-1**. A positive count means the cards still in the shoe are rich in tens and
aces, which favours the player (more blackjacks, more dealer busts). The **true count** is the running count divided by the
decks still in the shoe, so it means the same thing early or late in the shoe.

**The bet spread.** The counter bets 1 unit (your `flat_bet`) when the true count is below +2, then more as it rises:

| True count | below +2 | +2 | +3 | +4 | +5 or more |
|---|---:|---:|---:|---:|---:|
| Bet (units) | 1 | 2 | 4 | 6 | 8 |

The bet is capped by `max_bet`. The playing decisions stay perfect basic strategy; only the bet size changes.

**How it is measured.** The engine tracks the count silently and writes down the true count before each hand is bet (the game
never shows it). Each pooled hand therefore has a result *and* the bet a counter would have put on it. Because flat betting and
counting are scored on the **same hands**, most of the luck cancels out of the comparison. The counter's edge is measured per
dollar wagered, with its own 95% noise, and the report also gives the **paired gain**: how much more per hand counting earned on
exactly the same hands, with a 95% range. If that range is above zero the gain is bigger than the noise.

With default rules the counter's edge usually lands around **-0.3% to -0.5%** (the player is ahead), against about **+0.3%** for
flat betting. Watch the "went broke" line: a counter bets up to 8 times as much, so with a small bankroll the swings can wipe
you out *even though the edge is positive*. Matching the bet size to the bankroll is a separate problem (see the Kelly
criterion).

## How it works: the pool and the noise

1. **Step 1 - measure the game (the pool).** The real game engine plays `pool` real hands with perfect basic strategy under
   your rules and writes down each hand's result in bet units (-1 = lost a bet, +1.5 = blackjack paid 3:2, -2 = lost a
   double...). That list is the **pool**. It tells us how the game behaves and gives the house edge.
2. **Step 2 - replay many sessions.** Playing real hands for every imaginary session would be far too slow, so it builds
   hundreds to thousands of sessions of your chosen length by **drawing results from the pool at random** (a "bootstrap"
   Monte Carlo), tracking the bankroll hand by hand. A session ends if you cannot cover another bet.

**Noise** is the measurement error in step 1. A single hand swings by a whole bet or more, so even 100,000 hands only pin the
edge down to about **+/-0.7%** - more than the edge itself. Think of a coin that is 50.5% heads: flip it 100,000 times and
you might see 50.2% or 50.8%. A bigger pool does not make the house edge bigger - it makes it **clearer**.

**How the noise is calculated** (the standard 95% confidence interval for an average):

1. Every pooled hand has a result in bet units. Take their average `m`; the house edge is `-m`.
2. Take their spread, the standard deviation `sd` = sqrt(average of result^2 - m^2). In this game `sd` is about 1.14 bets.
3. The wobble of an average over `n` hands is the standard error `sd / sqrt(n)`.
4. The 95% noise is `1.96 x sd / sqrt(n)`.

| Pool (n) | Standard error | 95% noise |
|---:|---:|---:|
| 1,000 | 3.61% | +/-7.07% |
| 10,000 | 1.14% | +/-2.24% |
| 100,000 | 0.36% | +/-0.71% |
| 1,000,000 | 0.11% | +/-0.22% |

4x the hands only halves the noise. When two runs are compared, the noise of the difference is
`sqrt(noise1^2 + noise2^2)` and a change is called "probably real" only if it is bigger than that. At the default pool a
big change (such as blackjack paying 6:5 instead of 3:2, worth about 1.3 points) is clearly visible; a small one (such as
the dealer hitting soft 17, worth about 0.2) is buried in the noise - use a bigger pool or run it several times.

## Does it match published figures?

Yes. We compared the simulator's house edge with published figures for the same rules: **double on any two cards, double
after split, split to 4 hands (aces once, one card each), no surrender, dealer peeks, reshuffle at 75%**. The published
figures come from a simulation of hundreds of millions of hands by
[scoresandstats.com](https://www.scoresandstats.com/blog/blackjack-odds/). We played **3,000,000 real hands per rule set**:

| Rule set | Published house edge | Ours (3M hands) | Difference |
|---|---:|---:|---:|
| 6 decks, dealer stands on soft 17, 3:2 | 0.44% | 0.41% +/-0.13% | -0.03 |
| 6 decks, dealer hits on soft 17, 3:2 | 0.64% | 0.62% +/-0.13% | -0.02 |
| 6 decks, dealer stands on soft 17, 6:5 | 1.77% | 1.70% +/-0.13% | -0.07 |
| 8 decks, dealer stands on soft 17, 3:2 | 0.45% | 0.50% +/-0.13% | +0.05 |
| 2 decks, dealer stands on soft 17, 3:2 | 0.26% | 0.29% +/-0.13% | +0.03 |
| 1 deck, dealer stands on soft 17, 3:2 | 0.01% | -0.09% +/-0.13% | -0.10 |

All six are within the noise of the published numbers, and the *effects* of rule changes match too: dealer hitting soft
17 costs the player +0.21 points here versus +0.20 published, and 6:5 costs +1.29 here versus +1.33 published.

Honest limits: (1) at 95% confidence about 1 in 20 comparisons can land outside the noise by luck - at a 2-million-hand
checkpoint the 6:5 row did, and it moved back inside with more hands; (2) the published source is a simulation by a
statistics site, not an exact calculation, and it does not say which exact strategy it used; (3) a check at +/-0.13% cannot
detect an error smaller than about 0.1 points. Reproduce it yourself (about 3.5 minutes for all six rule sets at 1,000,000
hands each, on one core): `python3 tests/validate_house_edge.py --hands 1000000 --accumulate results.json` - run it repeatedly to add
more hands.

## Limits to know about

- Hands are treated as separate flat bets, one after another. If you play several hands per round they share one dealer, so
  real swings are slightly bigger than shown.
- The flat-bet player has no bet spreading, card counting or insurance. The step 3 counter varies only its bet size: it does not change how it plays hands based on the count, does not leave the table when the count is bad, and does not adjust for a bankroll that cannot cover a big bet (it is counted as broke when it cannot cover one base bet).
- Card counting is simulated for the player role only, and a shoe that reshuffles every hand (`shuffle_every_hand`) leaves nothing to count.
- The house-edge estimate carries the noise described above; every report prints its 95% range.
- If you run it as the **house** (`/set role house`), the "player" side is the AI players, and the report shows your result
  as the house.
