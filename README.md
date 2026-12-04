# Custom Blackjack Simulator

A terminal blackjack game where **you make the rules**. Play as the player or as the house, choose the decks, AI players
and over twenty rules, then run a **Monte Carlo simulation** to see the house edge under your rules and what could happen
to your money. Pure Python, nothing to install (charts are optional).

- **Playable:** full blackjack with split, double, surrender, insurance, bots, and a house (dealer) role.
- **Configurable:** 25 rules, from decks and dealer soft-17 to blackjack payout, all changed in-game with `/set`.
- **Simulated:** millions of hands with perfect basic strategy give the house edge, risk of going broke and the spread of outcomes.
- **Card counting:** the same hands replayed by a silent Hi-Lo counter who bets more when the count is high, so you can see how much counting changes the edge, plus **Kelly sizing** (betting a share of your bankroll) as an alternative to a fixed bet spread.
- **Charts:** optional matplotlib charts of bankroll paths, final results and the betting methods (`--plot`).
- **Validated:** the simulated house edge matches published figures for 6 rule sets, within statistical noise ([details](docs/monte-carlo.md#does-it-match-published-figures)).
- **Tested:** 178 pytest tests, run on Python 3.10-3.14 by GitHub Actions.

**Jump to:** [Play now](#play-now) - [Rules](#rules) - [Monte Carlo](#monte-carlo-what-could-happen-to-my-money) - [Tests and development](#tests-and-development)

---

## Play now

You need Python 3.10 or newer (check with `python3 --version`). There is nothing else to install.

```
git clone https://github.com/KS20000/blackjack_game.git
cd blackjack_game
python3 main.py          # on Windows: py main.py
```

The cards use the symbols ♠ ♥ ♦ ♣, so use a terminal that shows Unicode (macOS Terminal, Windows Terminal and most Linux terminals do).

### Your first game in four steps

You start in the **lobby** (the `lobby>` prompt). The rules are shown at the top of the screen.

| Step | Type | What it does |
|---|---|---|
| 1 | `/set hands 2` | How many hands **you** play each round (optional) |
| 2 | `/set bots 1` | How many AI players sit with you (optional) |
| 3 | `/start` | Start the game |
| 4 | `/end` | Finish the game and return to the lobby, where you can change rules again |

Just want the standard rules? Type `/start`.

### Your moves

At each decision only the legal moves are offered. Type the letter in brackets.

| Key | Move | What it means |
|---|---|---|
| `h` | **H**it | Take another card |
| `s` | **S**tand | Keep your hand as it is |
| `d` | **D**ouble | Double your bet, take exactly one more card, then stand |
| `p` | s**P**lit | Two cards of the same rank become two hands, each with its own bet |
| `r` | su**R**render | Give up the hand and lose only half your bet (first decision only) |

Get closer to 21 than the dealer without going over. Cards 2-10 count face value, J/Q/K count 10, an Ace counts 1 or 11. A
two-card 21 is a **blackjack** and pays 3:2 by default. Not sure what to do? Type `/chart` for the basic-strategy chart.

### Commands (they work at any prompt)

| Command | What it does |
|---|---|
| `/start` | Start a game (from the lobby) |
| `/end` | End the current game and return to the lobby |
| `/set <rule> <value>` | Change a rule (**between games only** - end the game first) |
| `/rules` | Re-read the current rules |
| `/?` | List every rule you can change, with options and current value |
| `/chart` | Basic-strategy chart for your current rules |
| `/montecarlo [hands] [pool]` | Simulate what could happen to your money (lobby only) - see [Monte Carlo](#monte-carlo-what-could-happen-to-my-money) |
| `/quit` | Exit |

<details>
<summary>What a round looks like</summary>

```
  Place your bet ($10-$500): 10

--------------------------------------------------------------
  ROUND 1   |   Bankroll $1000.00
--------------------------------------------------------------

  Dealer : J♣ [??]

  You    : 4♠ 9♥ (13)                 bet $10
  Bot 1  : 10♠ 4♠ (14)                bet $10
  Bot 2  : Q♦ 6♦ (16)                 bet $30

  Dealer peeks for blackjack...
  No blackjack.

  You: 4♠ 9♥ (13)
  Your move  [H]it  [S]tand  [D]ouble  su[R]render: h
  => 4♠ 9♥ 6♦ (19)
  You: 4♠ 9♥ 6♦ (19)
  Your move  [H]it  [S]tand: s
  Bot 1 hits -> 10♠ 4♠ K♣ (24)
  Bot 1 busts with 10♠ 4♠ K♣ (24)

  Bot 2 surrenders.

  Dealer reveals: J♣ 5♦ (15)
  Dealer draws A♣ -> J♣ 5♦ A♣ (16)
  Dealer draws K♥ -> J♣ 5♦ A♣ K♥ (26)

  RESULTS
  -------
  You    hand 1: 4♠ 9♥ 6♦ (19)                WIN  +10.00
  Bot 1  hand 1: 10♠ 4♠ K♣ (24)               LOSE -10.00
  Bot 2  hand 1: Q♦ 6♦ (16)                   LOSE -15.00

  Bankroll: $1010.00
```

</details>

---

## Rules

The table has `table_seats` betting spots. AI players (`bots`) and **your** hands (`hands`) share them, so
`bots + hands <= table_seats`. The bots play basic strategy beside you and their results never touch your bankroll. To play as
the **dealer**, type `/set starting_bankroll 5000` and then `/set role house`: the bots bet against you and you make the
dealer's decisions. The house needs at least $5,000 to start, and if you lose it all the game ends.

`/?` lists every rule and `/set <rule> <value>` changes one (for example `/set decks 2` or `/set dealer_hits_soft_17 on`).
Rules are **locked during a game**: type `/end`, change what you like, then `/start` again.

The rules you are most likely to change:

| Rule | Options | Default | What it does |
|---|---|---|---|
| `decks` | 1-8 | 6 | Number of decks in the shoe |
| `dealer_hits_soft_17` | on / off | off | Dealer hits on soft 17 instead of standing |
| `blackjack_payout` | 3:2 / 6:5 / 1:1 / 2:1 | 3:2 | Payout for a natural blackjack |
| `surrender` | none / late | late | Allow surrender (forfeit half your bet) |
| `double_after_split` | on / off | on | Allow doubling after a split |
| `role` | player / house | player | Play as the player or as the dealer |

**See [docs/rules.md](docs/rules.md) for all 25 rules and the full basic-strategy chart.**

---

## Monte Carlo: what could happen to my money?

The house edge in blackjack is small, well under 1% with good rules, but luck swings a single hand by a whole bet. A short
session is mostly luck and only a very long one shows the edge. `/montecarlo` shows both sides for **your current rules**:

- the **house edge**: how much the casino keeps per $100 bet, on average, and
- the **range of outcomes**: if you sit down with $1,000 and play 10,000 hands, how often do you finish ahead, and how often do you go broke?

It plays a large number of real hands with perfect basic strategy, then replays that experience as thousands of imaginary sessions.

### How to use it

1. In the lobby set up your game and your money, for example `/set starting_bankroll 2500` and `/set flat_bet 25`.
2. Run `/montecarlo`, or `/montecarlo [hands] [pool]` (examples: `/montecarlo 50000`, `/montecarlo 10000 1000000`).
3. Change a rule and run it **again**: from the second run on it prints a **comparison with your previous run** and says whether the change is bigger than the noise.

From the command line, without starting the game:
`python3 montecarlo.py -n 50000 --pool 200000 --set starting_bankroll=2500 --set flat_bet=25 --set decks=2 --seed 1`

| Setting | Where it comes from | Allowed | Default |
|---|---|---|---|
| **hands** - length of one imaginary session | the command | 1,000 - 100,000 | 10,000 |
| **pool** - real hands measured first | the command | 10,000 - 1,000,000 | 100,000 (about 14 s; 1,000,000 takes about 2.5 min) |
| starting money | rule `starting_bankroll` | $10 - $1,000,000 | $1,000 |
| flat bet per hand | rule `flat_bet` (must sit between `min_bet` and `max_bet`) | $1 - $100,000 | $10 |
| everything else (decks, payouts, dealer, role...) | your current rules | | |

*hands* is how long one pretend session of **your** play is, so it changes your outcome. *pool* is how many real hands are
played first to learn how the game behaves, so it changes how trustworthy the house edge is.

### A sample report (shortened)

```
  STEP 1 - THE GAME ITSELF (100,000 real hands played by the engine)
    Player wins 42.5%   House wins 48.9%   Pushes 8.6%
    HOUSE EDGE  +0.07%   (95% range: -0.64% to +0.78%)

  STEP 2 - 1,000 IMAGINARY SESSIONS OF 10,000 HANDS (starting with $1,000)
    Worst 5% of sessions ended at or below  $           0
    Median (the middle session)             $         785
    Best 5% of sessions ended at or above   $       2,890

    Finished AHEAD of the starting $1,000: 43.7% of sessions
    Went BROKE (couldn't cover another $10 bet): 38.5% of sessions

  STEP 3 - THE SAME HANDS, BUT BETTING BY THE COUNT (silent Hi-Lo card counting)
                                      flat bet      counting
    House edge (- = you win)            +0.28%        -0.46%
    Your result per hand               -$0.028       +$0.067
```

![Twenty imaginary sessions from a $1,000 bankroll: most drift down, some soar, and about half go broke](docs/images/bankroll-paths.png)

**Card counting and Kelly sizing** are simulated only. The game never shows a count: in a real game you would have to keep it in your head.
Step 3 replays the *same* real hands with a counter who bets 1 unit normally and up to 8 units when the shoe is rich in tens
and aces, and shows how far that moves the edge. A positive count of cards left favours the player, so the counter's edge
turns negative (the player is ahead). Step 4 then sizes bets as a share of your bankroll (**Kelly**) and compares flat, spread,
half Kelly and full Kelly. Kelly needs a deep bankroll: with $1,000 and a $10 minimum it plays like flat betting, so try
`/set starting_bankroll 10000`.

![Flat, spread, half Kelly and full Kelly compared on a $10,000 bankroll: Kelly grows faster in a typical session and falls further in an unlucky one](docs/images/bet-sizing.png)

**Takeaway:** the house edge is small but relentless. Counting cards can turn it around, but only with a deep bankroll and
perfect play, and even then a single session can end badly.

**Charts.** Add `plot` to save PNG charts into `./plots` (`/montecarlo 10000 100000 plot`, or `python3 montecarlo.py --plot`).
They need matplotlib, which is optional: `pip install -r requirements-plot.txt`. See [docs/monte-carlo.md](docs/monte-carlo.md#charts).

**Want the full report, the statistics, or the proof it is correct?** See [docs/monte-carlo.md](docs/monte-carlo.md): how to
read every line, how the noise is calculated, and the comparison with published house-edge figures. New to card counting or
Kelly? Start with [docs/card-counting-and-kelly.md](docs/card-counting-and-kelly.md).

---

## Tests and development

```
pip install -r requirements-dev.txt     # pytest + matplotlib (the chart tests are skipped without it)
python3 -m pytest                      # about 2 seconds; add -m "not slow" to skip the simulation tests
python3 tests/validate_house_edge.py   # slow (minutes): house edge vs published figures
```

GitHub Actions runs the suite on Python 3.10-3.14 for every push and pull request.

Every code file starts with a CONTENTS list; search `SECTION` inside a file to jump between its parts.

| File | Purpose |
|---|---|
| `main.py` | Lobby, slash-commands, rule locking |
| `rules.py` | All rules, validation, help screens (**the rules table is at the top**) |
| `game.py` | Cards, shoe, hands, a round of play |
| `strategy.py` | Basic strategy and the chart |
| `montecarlo.py` | The Monte Carlo simulation |
| `plot.py` | Optional PNG charts (needs matplotlib) |
| `tests/test_*.py` | pytest suite: cards, payouts, rules, strategy, rigged-shoe rounds, Monte Carlo, scripted games |
| `tests/validate_house_edge.py` | House edge vs published figures (a slow script, not part of pytest) |

**Add or change a rule:** edit the one table at the top of `rules.py`. Every screen, the `/set` validation and the rule
tables are built from it; the game logic that uses the rule goes in `game.py`.
