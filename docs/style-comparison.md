# Singapore, American or European: which table is kindest?

The same player, the same basic strategy, three ready-made table styles. We played **60 million real hands at each** with the
game's own engine. Back to the [README](../README.md).

**The short answer:** Singapore style is clearly the best for the player. American and European style cost about three times as
much, and those two are as good as tied.

![House edge of each table style: Singapore 0.18%, American 0.57%, European 0.56%](images/style-house-edge.png)

| | Singapore | American | European |
|---|---:|---:|---:|
| **House edge** | **0.18%** | **0.57%** | **0.56%** |
| 95% noise | ±0.03 | ±0.03 | ±0.03 |
| Average loss per $1,000 bet | $1.80 | $5.67 | $5.64 |
| Hands won | 41.9% | 42.2% | 43.3% |
| Hands lost | 49.7% | 49.5% | 47.9% |
| Hands pushed | 8.3% | 8.4% | 8.8% |

The house edge is the share of your first bet that the house keeps on average, so doubles and splits are included in what you win
and lose but not in the bet it is divided by. "Noise" is how far luck could still move the number after 60 million hands.

**Why does Singapore lose more hands and still come out best?** It lets you surrender more often. A surrender counts as a lost hand, but
it only costs half a bet, and it is used on hands that would lose most of the time anyway.

## The rules we compared

| | Singapore | American | European |
|---|---|---|---|
| Dealer's second card | after all players | at the start, checked for blackjack | after all players |
| Dealer on soft 17 | stands | hits | stands |
| Dealer blackjack after you double or split | loses only your original bet, plus hands that bust | found before you can double or split | loses every bet |
| Surrender (half your bet back) | yes, except against an ace | yes, after the dealer checks | no |
| Most hands after splitting | 4 | 4 | 3 |

The same in all three: 6 decks reshuffled at 75%, blackjack pays 3:2, split by value, double any two cards and after a split, aces
split once with one card each, insurance never taken. Real casinos vary, so these are typical versions; see
[where they come from](rules.md#table-styles).

## Which rules make the difference?

We took Singapore style, changed **one rule at a time**, and played another 60 million hands of each.

![What one rule change does to Singapore style](images/style-rule-effects.png)

| Change to Singapore style | House edge | Change (±0.04) |
|---|---:|---:|
| No surrender | 0.42% | +0.24 |
| Dealer blackjack takes doubles and splits too | 0.28% | +0.10 |
| Split to 3 hands instead of 4 | 0.19% | +0.01 |
| Dealer peeks, with late surrender | 0.37% | +0.19 |
| Dealer hits soft 17 | 0.40% | +0.22 |
| Blackjack pays 6 to 5 | 1.55% | **+1.37** |

- **European style** is the first three changes together. Losing surrender is most of the difference.
- **American style** is the next two. They add up to +0.41, close to the +0.39 we measured between the two styles.
- **The 3-hand limit** made no difference we could measure: you rarely get a third pair.
- **The payout matters more than all of it.** If blackjack pays 6 to 5, the best table here becomes the worst by a wide margin. Check
  the payout before anything else.

## What it means for $1,000

Flat $10 bets, starting with $1,000, replayed as thousands of imaginary sessions drawn from the hands above.

**1,000 hands** (a few long evenings), 20,000 sessions each:

| | Singapore | American | European |
|---|---:|---:|---:|
| Finished ahead | 48% | 43% | 44% |
| Went broke | 0.7% | 0.9% | 0.9% |
| Unlucky (worst 5% ended at or below) | $385 | $350 | $355 |
| Typical (median) | $980 | $940 | $950 |
| Lucky (best 5% ended at or above) | $1,565 | $1,540 | $1,535 |

**10,000 hands** (many months of playing), 5,000 sessions each:

| | Singapore | American | European |
|---|---:|---:|---:|
| Finished ahead | 40% | 29% | 28% |
| Went broke | 43% | 55% | 54% |
| Unlucky (worst 5% ended at or below) | $0 | $0 | $0 |
| Typical (median) | $605 | $5 | $5 |
| Lucky (best 5% ended at or above) | $2,655 | $2,315 | $2,300 |

Over one evening the style hardly shows: luck is far bigger than the rules. Play long enough and the small difference decides
whether the typical player still has money left. No style gives the player an edge.

## How much to trust this

- **The engine is checked** against [published figures for six other rule sets](monte-carlo.md#does-it-match-published-figures).
- **The player is perfect.** Every hand follows basic strategy for that table (`/chart`). Real players make mistakes and lose more.
- **The strategy is total-based.** It looks at your total, not at which cards made it, so a perfect player could do very slightly better.
- **Small gaps are noise.** The American and European results differ by less than 0.01, with noise of about ±0.04 on the difference.

## Run it yourself

```
python3 scripts/compare_styles.py                     # 60 million hands per table: about 30 minutes on 8 cores
python3 scripts/compare_styles.py --hands 1000000     # a quick, noisier look
python3 docs/make_style_charts.py                     # redraw the charts (needs matplotlib)
```

The random seeds are fixed, so the same number of hands gives the same results. The raw numbers are in
[`web/published.json`](../web/published.json). To try one style with your own bankroll:
`python3 montecarlo.py --style american --set starting_bankroll=2500`, or pick it on the
[website](https://blackjack-game.kelvinnothere.workers.dev) and press **Run simulation**.
