# Monte Carlo: how it works and how far to trust it

The details behind the `/montecarlo` command. For a quick start, see the [README](../README.md#monte-carlo-what-could-happen-to-my-money).

> **In plain English.** The game plays thousands of real hands to find out how often you win and lose. It then uses those
> results to imagine thousands of pretend sessions, so you see the whole *range* of what could happen to your money, not just
> one lucky or unlucky night. The numbers come from a sample, so they wobble a little. Every report says how much (the "noise").

**Contents:** [How to use it](#how-to-use-it) - [Reading the report](#reading-the-report) - [Card counting and Kelly (steps 3 and 4)](#card-counting-and-kelly-sizing-steps-3-and-4) - [Does your seat matter?](#does-your-seat-matter) - [Charts](#charts) - [How it works: the pool and the noise](#how-it-works-the-pool-and-the-noise) - [Does it match published figures?](#does-it-match-published-figures) - [Limits](#limits-to-know-about)

## How to use it

1. In the lobby set up your game and your money, for example `/set starting_bankroll 2500` and `/set flat_bet 25`.
2. Run `/montecarlo`, or `/montecarlo [hands] [pool]` (examples: `/montecarlo 50000`, `/montecarlo 10000 1000000`).
3. Change a rule and run it **again**: from the second run on it prints a **comparison with your previous run** and says
   whether the change is bigger than the noise.

From the command line, without starting the game:
`python3 montecarlo.py -n 50000 --pool 200000 --set starting_bankroll=2500 --set flat_bet=25 --set decks=2 --seed 1`

| Setting | Where it comes from | Allowed | Default |
|---|---|---|---|
| **hands** - length of one imaginary session | the command | 1,000 - 100,000 | 10,000 |
| **pool** - real hands measured first | the command | 10,000 - 1,000,000 | 100,000 (about 10 s; 1,000,000 takes about 50 s) |
| starting money | rule `starting_bankroll` | $10 - $1,000,000 | $1,000 |
| flat bet per hand | rule `flat_bet` (must sit between `min_bet` and `max_bet`) | $1 - $100,000 | $10 |
| everything else (decks, payouts, dealer, role...) | your current rules | | |

*hands* is how long one pretend session of **your** play is, so it changes your outcome. *pool* is how many real hands are
played first to learn how the game behaves, so it changes how trustworthy the house edge is.

## Reading the report

A real report (the default table, Singapore style; $1,000 start, flat $10 bet, 10,000 hands per session):

```

==============================================================
  MONTE CARLO - WHAT COULD HAPPEN TO YOUR MONEY
==============================================================

  SETUP (your current rules)
    Rules      : 6 deck(s), dealer stands on soft 17, blackjack 3:2, surrender not-ace, dealer does not peek (a dealer blackjack takes only the original bet), double after split on
    You are    : the PLAYER, playing basic strategy
    Money      : start with $1,000 (starting_bankroll), flat bet $10 per hand (flat_bet)
    Session    : 10,000 hands      Sessions simulated: 1,000

  STEP 1 - THE GAME ITSELF (100,000 real hands played by the engine)
    Player wins 41.8%   House wins 49.9%   Pushes 8.3%
    HOUSE EDGE  +0.31%   (95% range: -0.39% to +1.02%)
    On average your result per hand: -$0.031
    So over 10,000 hands the expected result is -$313   (95% range: -$1,015 to +$389)

  THE FIRST REAL SESSION (hand by hand, from the real hands above)
    Ended with $770   lowest $555   highest $1,540

  STEP 2 - 1,000 IMAGINARY SESSIONS OF 10,000 HANDS (starting with $1,000)
    Worst 5% of sessions ended at or below  $           0
    25% ended at or below                   $           5
    Median (the middle session)             $         315
    75% ended at or below                   $       1,290
    Best 5% of sessions ended at or above   $       2,460
    Average final bankroll                  $         720

    Finished AHEAD of the starting $1,000: 32.3% of sessions
    Went BROKE (couldn't cover another $10 bet): 47.8% of sessions
    Average lowest point $256   Average highest point $1,690

    Where sessions ended (final bankroll):
      $         0 to $       363  ############################## 50.9%
      $       363 to $       726  #####                           8.8%
      $       726 to $     1,089  ######                          9.7%
      $     1,089 to $     1,452  #####                           9.1%
      $     1,452 to $     1,815  ####                            7.2%
      $     1,815 to $     2,178  ###                             5.7%
      $     2,178 to $     2,541  ##                              4.1%
      $     2,541 to $     2,904  #                               2.0%
      $     2,904 to $     3,267  #                               1.4%
      $     3,267 to $     3,630  #                               1.1%
```

- **STEP 1** is the game itself: how often the player and the house win, and the **house edge** with its 95% range.
  A positive edge means the house wins on average. "Your result per hand" and the expected result over the session are
  the same edge expressed in dollars.
- **THE FIRST REAL SESSION** is one actual run from the real hands, hand by hand.
- **STEP 2** is the spread of outcomes across the imaginary sessions: the worst 5%, the middle session (median), the best
  5%, the share that finished ahead, the share that went broke (could not cover another bet), and a histogram.

(In this sample the measured edge is +0.31%, but its 95% range runs from -0.39% to +1.02%: that is the noise explained below. With
60 million hands it is [0.18%](style-comparison.md). Even with an edge that small, nearly half the sessions went broke, because $1,000 is not much to
play 10,000 hands with.)

## Card counting and Kelly sizing (steps 3 and 4)

For the player role, every report continues with two extra steps that replay the **same real hands** with smarter betting:

- **Step 3 - card counting.** A silent Hi-Lo counter bets 1 unit normally and more when the shoe is rich in tens and aces.
  It is scored on the **same hands** as flat betting, so luck mostly cancels.
- **Step 4 - Kelly sizing.** Bets are a share of your current bankroll, compared as half and full Kelly. Kelly needs a deep
  bankroll: with $1,000 and a $10 minimum it plays like flat betting.

**A small example** ($10,000 bankroll on the default table, 1,000,000 real hands; trimmed):

```
                            flat bet   counting
House edge (- = you win)     +0.05%     -0.98%
Median final bankroll         $9,935    $11,625
Finished ahead                 48.0%      75.3%

Counting changed your result by +$0.148 per hand vs flat betting (95% range: +$0.116 to +$0.180).
That gain is bigger than the noise, so the count really helps.

                         flat bet   half Kelly   full Kelly
Median final bankroll      $9,935      $12,693      $16,217
Worst 5% ended at          $8,165       $6,758       $4,728
```

**This was a lucky sample.** Its measured edge is +0.05%, but over 60 million hands the default table's is
[0.18%](style-comparison.md), so every column here looks a little better than you should expect. Kelly is flattered most, because it
sizes its bets from the measured edge. With `--seed 1` the sample is unlucky instead (+0.54%): counting then ends at $10,720, half Kelly
at $10,796 and full Kelly at $11,762. The gain from counting is clear in both.

How to read it:
- **House edge:** + means the house is ahead, - means you are. Counting flipped it from +0.05% to -0.98%.
- **The "95% range" line:** if the range stays above zero (+$0.116 to +$0.180 here), the gain is real and not luck.
  If it includes zero, the report says the difference is within the noise.
- **Kelly:** a higher median means more growth in a typical session, but a lower "worst 5%" means a bigger hit in an unlucky
  one. That is the trade-off.

**What Hi-Lo, the true count, the spread table and Kelly mean, with worked examples:
[card-counting-and-kelly.md](card-counting-and-kelly.md).**

## Does your seat matter?

**No.** We played 40 million rounds at a full default table, with every seat playing basic strategy, and measured all seven seats
on the same rounds:

| Seat | House edge | 95% noise | From the table's average |
|---|---:|---:|---:|
| 1 | 0.18% | ±0.04 | -0.01 |
| 2 | 0.21% | ±0.04 | +0.01 |
| 3 | 0.22% | ±0.04 | +0.03 |
| 4 | 0.18% | ±0.04 | -0.01 |
| 5 | 0.19% | ±0.04 | -0.01 |
| 6 | 0.18% | ±0.04 | -0.02 |
| 7 | 0.20% | ±0.04 | +0.00 |

The furthest is seat 3, 0.03 points worse than the average, and luck alone can move one of seven seats by about ±0.04. People often say the last seat can "take the
dealer's bust card". It can, but it takes a good card from the dealer just as often: nobody knows which card comes next.

Try it under your own rules:

```
/montecarlo seats                                    # inside the game
python3 montecarlo.py --seats 200000 --seed 1        # from the command line (200,000 rounds)
```

or press **Compare every seat** on the website's simulator page. Short runs are noisy, and about 1 run in 20 will make some seat look
special by chance (we checked: 19 of 400). Run it again and see whether the *same* seat stands out. The numbers above come from
`python3 scripts/compare_seats.py`.

The bots don't change your odds either: over 16 million hands each, playing alone and playing beside six bots gave the same house
edge within the noise (0.18% and 0.16%, ±0.06). So the normal simulation leaves them out, which makes it about 5 times faster.

## Charts

Add `plot` to a run to save three PNG charts (the folder is `./plots`):

```
/montecarlo 10000 100000 plot                        # inside the game
python3 montecarlo.py -n 10000 --plot                # from the command line (or --plot my_folder)
```

Charts need **matplotlib**, which is optional (`pip install -r requirements-plot.txt`). Without it the report still prints and
you get one line saying how to install it.

**1. `bankroll-paths.png` - what twenty imaginary sessions look like.** Twenty single sessions in grey, the median of all the
sessions in blue, and a line for the starting bankroll. It shows why a short session is mostly luck: some lines soar, some
crash to zero, and the median drifts down.

![bankroll paths](images/bankroll-paths.png)

**2. `final-bankroll.png` - where the sessions ended.** A histogram of every session's final bankroll, with the start and the
median marked. The bar at $0 is the sessions that went broke.

![where the sessions ended](images/final-bankroll.png)

**3. `bet-sizing.png` - four ways to size a bet** (player role only). The same hands bet as flat, spread, half Kelly and full
Kelly. The left panel is the typical (median) session and the right panel is an unlucky one (worst 5%), so you see both
sides of the trade-off: Kelly grows faster, and its bad luck hurts more. Use a deep bankroll (`starting_bankroll=10000`), or
Kelly just looks like flat betting (the chart says so).

![bet sizing](images/bet-sizing.png)

The images on this page come from `sh docs/make_images.sh`. All charts are made from one run, with fixed colours for each
betting method, and the numbers on them are the same ones printed in the report.

## How it works: the pool and the noise

The short version: the game first plays real hands (the **pool**) to learn the odds, then reshuffles those results into many
pretend sessions. The longer version is below. You can skip the maths and still use the tool.

1. **Step 1 - measure the game (the pool).** The real game engine plays `pool` real hands with perfect basic strategy under
   your rules and writes down each hand's result in bet units (-1 = lost a bet, +1.5 = blackjack paid 3:2, -2 = lost a
   double...). That list is the **pool**. It tells us how the game behaves and gives the house edge.
2. **Step 2 - replay many sessions.** Playing real hands for every imaginary session would be far too slow, so it builds
   hundreds to thousands of sessions of your chosen length by **drawing results from the pool at random** (a "bootstrap"
   Monte Carlo), tracking the bankroll hand by hand. A session ends if you cannot cover another bet.

**Noise** is the measurement error in step 1. A single hand swings by a whole bet or more, so even 100,000 hands only pin the
edge down to about **+/-0.7%** - more than the edge itself. Think of a coin that is 50.5% heads: flip it 100,000 times and
you might see 50.2% or 50.8%. A bigger pool does not make the house edge bigger - it makes it **clearer**.

**How the noise is calculated** (optional reading: this is the standard 95% confidence interval for an average):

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

In short: **4x the hands only halves the noise.** When two runs are compared, the noise of the difference is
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

What this check can and can't tell you:

- **Luck still happens.** At 95% confidence about 1 comparison in 20 lands outside the noise by chance. At a 2-million-hand
  checkpoint the 6:5 row did, and it moved back inside with more hands.
- **The published numbers are a simulation too**, by a statistics site, not an exact calculation. It does not say exactly which
  strategy it used.
- **It cannot catch tiny mistakes.** A check at +/-0.13% would miss an error smaller than about 0.1 points.

Reproduce it yourself (about 3.5 minutes for all six rule sets at 1,000,000 hands each, on one core):
`python3 tests/validate_house_edge.py --hands 1000000 --accumulate results.json`. Run it repeatedly to add more hands.

## Limits to know about

- **You play alone in the simulation.** Bots are left out, because [they don't change your odds](#does-your-seat-matter).
- **Hands are separate flat bets, one after another.** If you play several hands per round they share one dealer, so real swings
  are slightly bigger than shown.
- **The flat-bet player is simple.** No bet spreading, no card counting, no insurance.
- **The counter only changes its bet size.** It plays every hand by basic strategy, never leaves a bad table, and counts as broke
  when it cannot cover one base bet.
- **Kelly relies on a rule of thumb.** The edge is assumed to be 0.5% per true count. If the real edge is lower, Kelly over-bets,
  which is why half Kelly is common. Kelly runs are also slower, because each bet depends on the current bankroll.
- **Counting and Kelly are for the player role only.** With `shuffle_every_hand` on there is nothing to count.
- **The house edge carries noise.** Every report prints its 95% range.
- **As the house** (`/set role house`) the AI players are the "player" side, and the report shows your result as the house.
