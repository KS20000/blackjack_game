# Custom Blackjack Simulator

A blackjack game where **you make the rules**. Play as the player or as the house, pick ready-made rules or change any of them, then
run a **Monte Carlo simulation** to see the house edge under your rules and what could happen to your money.

**▶ Play it in your browser: [blackjack-game.kelvinnothere.workers.dev](https://blackjack-game.kelvinnothere.workers.dev)**
(nothing to install), or run it in your terminal with plain Python.

![The simulator page: changing blackjack's payout from 3:2 to 6:5, shown side by side with the previous run](docs/images/website-simulator.png)

- **Two ways to play:** a website with a card table and a simulator page, and the original terminal game. Both run the same Python engine.
- **Playable:** split, double, surrender, insurance, AI players, and a house (dealer) role.
- **Configurable:** Singapore, American and European rules, and 27 settings you can change one by one.
- **Simulated:** house edge and risk of going broke, plus silent Hi-Lo card counting and Kelly bet sizing.
- **Validated:** the simulated house edge matches published figures for 6 rule sets ([details](docs/monte-carlo.md#does-it-match-published-figures)).
- **Tested:** 238 pytest tests, run on Python 3.10-3.14 by GitHub Actions.

---

## Play in your browser

Open **[blackjack-game.kelvinnothere.workers.dev](https://blackjack-game.kelvinnothere.workers.dev)**. The first visit
downloads the Python engine (about 10 MB), then everything runs on your own device.

- **Play:** how blackjack works, then press **Play now**. Before you start, click a seat to sit there, add bots with **+**, and drag them to any seat. Click chips to bet: they land in your circle, and clicking the circle takes the last one back.
- **Rules:** pick ready-made rules or change any of them, and see it printed on the felt. Your setup is saved in your browser for next time.
- **Simulator:** pick Quick, Standard or Deep, run it, then change a rule and run again to see what the change did to your money, with the noise marked on every number.

---

## Play in the terminal

You need Python 3.10 or newer (check with `python3 --version`). There is nothing else to install.

```
git clone https://github.com/KS20000/blackjack_game.git
cd blackjack_game
python3 main.py          # on Windows: py main.py
```

You start in the **lobby** (the `lobby>` prompt). Type `/start` to play with the standard rules, or set things up first:

| Type | What it does |
|---|---|
| `/set hands 2` | How many hands **you** play each round (optional) |
| `/set bots 1` | How many AI players sit with you (optional) |
| `/set your_seat 1` | Where you sit: seat 1 plays first (optional; [no seat is luckier](docs/monte-carlo.md#does-your-seat-matter)) |
| `/start` | Start the game |
| `/end` | Finish the game and return to the lobby, where you can change rules again |

In a hand you type **h**it, **s**tand, **d**ouble, s**p**lit or su**r**render. Type `/?` for every rule, `/chart` for the
basic-strategy chart, and `/quit` to exit. More in the **[how-to-play guide](docs/how-to-play.md)**.

---

## Rules

The default table plays **Singapore rules**. `/rules american` or `/rules european` switches all the casino's rules at once, and
`/set <rule> <value>` changes one rule (for example `/set decks 2`). Both work between games. The rules people change most:

| Rule | Options | Default | What it does |
|---|---|---|---|
| `decks` | 1-8 | 6 | Number of decks in the shoe |
| `dealer_hits_soft_17` | on / off | off | Dealer hits on soft 17 instead of standing |
| `blackjack_payout` | 3:2 / 6:5 / 1:1 / 2:1 | 3:2 | Payout for a natural blackjack |
| `surrender` | none / late / not-ace | not-ace | Give up half your bet: never, late, or any time except against an ace |
| `role` | player / house | player | Play as the player or as the dealer (the house needs `/set bots 1` and a `starting_bankroll` of at least 5000) |

All 27 rules, the three ready-made sets and the basic-strategy chart are in **[docs/rules.md](docs/rules.md)**.

---

## Monte Carlo: what could happen to my money?

A short blackjack session is mostly luck, and only a very long one shows the house edge. `/montecarlo` plays thousands of
real hands with perfect basic strategy under **your** rules, then replays them as imaginary sessions to show the **house edge**
and how often you would finish ahead or go broke. Run it again after changing a rule and it compares the two runs.

```
/montecarlo                     # in the game
python3 montecarlo.py -n 10000  # or from the command line
```

![Twenty imaginary sessions from a $1,000 bankroll: most drift down, some soar, and about four in ten go broke](docs/images/bankroll-paths.png)

The same hands are also replayed by a silent **Hi-Lo card counter** and by **Kelly** bet sizing (a share of your bankroll), so
you can compare betting methods. Add `plot` for PNG charts (`/montecarlo 10000 100000 plot`; needs the optional
`pip install -r requirements-plot.txt`).

![Flat, spread, half Kelly and full Kelly on a $10,000 bankroll: Kelly grows faster in a typical session and falls further in an unlucky one](docs/images/bet-sizing.png)

**Takeaway:** the house edge is small but relentless. Counting cards can turn it around, but only with a deep bankroll and
perfect play, and even then a single session can end badly.

### Which rules are kindest?

We played 60 million hands at each. Singapore rules keep the least of your money: **0.18%** of every bet, against 0.57% at the
American table and 0.56% at the European one. The rules behind the gap, and what it does to $1,000, are in
**[the full comparison](docs/style-comparison.md)**.

![House edge by table rules: Singapore 0.18%, American 0.57%, European 0.56%](docs/images/style-house-edge.png)

**Learn more:** [Monte Carlo details and proof it is correct](docs/monte-carlo.md) - [Card counting and Kelly explained](docs/card-counting-and-kelly.md)

---

## Tests and development

```
pip install -r requirements-dev.txt
python3 -m pytest
```

GitHub Actions runs the tests on Python 3.10-3.14 for every push and pull request. The file overview, CI details and how to
add a rule are in **[docs/development.md](docs/development.md)**. How the website is built and deployed (Pyodide on
Cloudflare) is in **[docs/website.md](docs/website.md)**.

Built with [Claude Code](https://claude.com/claude-code). The website was designed with the [Impeccable](https://github.com/pbakaus/impeccable) skill; its notes are in
[PRODUCT.md](PRODUCT.md) and [DESIGN.md](DESIGN.md).
