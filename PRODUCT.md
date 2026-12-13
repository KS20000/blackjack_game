# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML, CSS and plain JavaScript; no framework and no server. The existing Python engine runs in the visitor's
browser through Pyodide (loaded from the jsDelivr CDN) inside a Web Worker. `scripts/build_web.sh` copies `web/` and the
engine modules into `dist/`. Hosted on Cloudflare Pages (free tier), deployed from the GitHub repo on every push.
See `docs/website.md`.

## Users

A mix of three audiences, served by one site:

- **Curious players**: casual blackjack players who want to try a game under rules they choose and see why the house wins.
- **Strategy and stats enthusiasts**: people who want to dig into basic strategy, Hi-Lo counting, Kelly bet sizing and the
  numbers behind them.
- **Portfolio viewers**: recruiters and engineers looking at the project as a showcase of the author's work.

Play comes first for casual visitors; depth is there for those who look for it; the whole thing must hold up to scrutiny.

## Product Purpose

The web version of a terminal blackjack simulator, so people can play online instead of installing Python. Visitors play
hands under rules they set, then run a Monte Carlo simulation to see what those rules do to a bankroll over many hands.

Success is both, equally: a visitor plays a few hands and enjoys it, then sees what long-run play would do to their money
and leaves understanding the README's takeaway: the house edge is small but relentless, counting can turn it around only
with a deep bankroll and perfect play, and a single session can still end badly.

## Positioning

"You make the rules": over twenty rules are configurable (decks, dealer hits soft 17, blackjack payout, surrender, peeking,
double after split, playing as the house, and more), and every number shown comes from actually playing those hands with
the same tested engine. The simulated house edge matches published figures for six rule sets. A generic blackjack game or
a static house-edge table cannot truthfully claim both.

## Operating Context

- A single visitor in a browser, desktop or phone; no accounts and no saved data yet.
- Three pages: Play (home: a short explanation, choose a seat, Play now), Rules and Simulator. Play mirrors the CLI: rounds with hit, stand, double, split, surrender and insurance,
  optional AI players at the table, and a house (dealer) role.
- Simulations run on the visitor's own machine. They take seconds (a 10,000-hand pool is about 2 s in Pyodide, roughly
  3x slower than native Python), so long runs need visible progress and must not freeze the page.
- First visit downloads about 10 MB for Pyodide; later visits are cached.

## Capabilities and Constraints

- **Engine**: `game.py`, `rules.py`, `strategy.py`, `montecarlo.py` are the single source of truth. The website calls
  them through `web/web_api.py` and never reimplements game logic or statistics in JavaScript.
- **Rules**: three ready-made sets (Singapore is the default) and 27 rules with defaults and allowed values in `rules.py` (`RULES`, `INFO`); cross-checks reject clashing
  combinations (e.g. the house role needs bots and a deep bankroll).
- **Monte Carlo**: house edge with its 95% noise range, win/lose/push rates, bankroll percentiles across imaginary
  sessions, chance of finishing ahead or going broke, comparison with the previous run, Hi-Lo counting with a bet spread,
  and half/full Kelly sizing. Pool 10,000 to 1,000,000 hands; session length 1,000 to 100,000 hands.
- **Charts**: the CLI makes matplotlib PNGs (bankroll paths, final bankroll, bet sizing); the website draws the same
  three in the browser.
- **Basic-strategy chart** available for the current rules (`strategy.chart`).
- Built: engine loading, the Play and Rules pages, the table with every CLI move, AI players, several hands and the
  house role, and the Monte Carlo page (the CLI's whole report, each run beside the previous one). Still to come: polish.
- Undecided: whether game state or past runs persist between visits; whether to show counting during play (the CLI
  deliberately never shows a count).

## Brand Commitments

- Name in use: "Custom Blackjack" (README title "Custom Blackjack Simulator").
- Voice from the existing docs: plain English, honest about uncertainty (every number says how noisy it is), explains
  terms before using them, no hype.
- It is a simulator, never real-money gambling: no deposits, wagering, odds offers or links to gambling sites, and the
  site says so plainly.

## Evidence on Hand

- Validation against published house-edge figures for six rule sets: `docs/monte-carlo.md`, `tests/validate_house_edge.py`.
- 235 pytest tests run on Python 3.10-3.14 in GitHub Actions.
- Guides: `docs/how-to-play.md`, `docs/rules.md`, `docs/monte-carlo.md`, `docs/card-counting-and-kelly.md`.
- Example charts: `docs/images/bankroll-paths.png`, `final-bankroll.png`, `bet-sizing.png`.
- Source: https://github.com/KS20000/blackjack_game
- None exist and none may be invented: user counts, testimonials, press, or claims of winning money.

## Product Principles

1. **One engine, honest numbers.** Everything shown comes from the tested Python engine, with its noise stated.
2. **Play first, then the long run.** A visitor should be dealing cards within seconds; the simulation shows what many
   such sessions add up to.
3. **Your rules, side by side.** Changing a rule and seeing what it did is the core loop; comparison beats a single result.
4. **Depth on demand.** Casual visitors are never forced through statistics; enthusiasts can always go deeper.
5. **A simulator, not a casino.** Nothing encourages or enables real-money gambling.

## Accessibility & Inclusion

WCAG 2.1 AA. The whole game is playable by keyboard and with a screen reader (cards and results announced as text, not
only shown as images), colour is never the only signal (wins, losses, suits), and the site works on phone screens.
