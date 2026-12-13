# The website

The website runs the **same Python engine** as the command-line game, inside the visitor's browser with
[Pyodide](https://pyodide.org). There is no server: Cloudflare Pages hosts plain files. Back to the [README](../README.md).

## How it fits together

| File | Purpose |
|---|---|
| `web/index.html`, `web/style.css` | The three pages: Play (home: what blackjack is, your seat, **Play now**; it becomes the table during a game), Rules, Simulator |
| `web/app.js` | Starts everything and switches between the pages (`#play`, `#rules`, `#simulator`) |
| `web/published.json` | The measured house edge of each set of table rules, shown on the simulator page (made by `scripts/compare_styles.py`) |
| `web/published-seats.json` | The measured house edge of every seat, for "Does your seat matter?" on the simulator page (made by `scripts/compare_seats.py`) |
| `web/seating.js` | Who sits where, and what changes when someone is dragged to another seat. `seating()` is the same as the one in `rules.py`, which a test checks |
| `web/drag.js` | Picking up a bot (or yourself) on the Play page's felt with a mouse or a finger |
| `web/lobby.js` | Everything before a game: the Play page's seats, **Bots** counter and **Play now**, and the Rules page with the Singapore, American and European buttons, clicking a spot to sit there, and one control per rule in `rules.py`, checked by the engine as you change it. The setup is saved in the browser (`localStorage`) |
| `web/table.js` | The table: draws the state the engine sends, turns clicks and keys (H, S, D, P, R, Enter) into answers. While you bet, chips land in your circle. Empty seats are drawn too, where there is room. On a big monitor the cards, chips and seats grow with the window |
| `web/simulator.js` | The Monte Carlo page: Quick / Standard / Deep or an exact size, a progress bar, each run beside the previous one with what changed and whether it beats the noise, the charts, and the comparison of every seat |
| `web/layout.js` | Prints the rules along the felt's arcs; changing a rule reprints only that line |
| `web/cards.js` | Cards, chips and money formatting |
| `web/engine.js` | `engine("new_game", {...})` calls a Python function and returns its JSON result; `engine("simulate", {...}, { onProgress })` also reports progress; `onLoading(fn)` reports the two start-up steps for the loading message |
| `web/engine-worker.js` | Loads Pyodide and the engine in a background thread, so long runs never freeze the page |
| `web/favicon.svg`, `web/apple-touch-icon.png`, `web/og-image.png` | The tab icon, the phone home-screen icon, and the preview image shown when the link is shared (its full address is in the `og:` tags in `index.html`; change it there if the site moves) |
| `web/web_api.py` | The bridge: the only Python functions the page may call. Each takes plain values and returns JSON |
| `scripts/build_web.sh` | Copies `web/` and the engine (`game.py`, `rules.py`, `strategy.py`, `montecarlo.py`) into `dist/`, and writes `py/info.json` (every rule and ready-made set) so the Play and Rules pages draw before Python has loaded |
| `tests/test_web_api.py` | Tests the bridge in normal Python, including whole games and simulator runs (which match the CLI for the same seed) |

To let the page use a new engine feature, add a function to `web_api.py` and list it in `PUBLIC` at the bottom.

### How the table plays the engine without changing it

`game.py` asks for every decision through `con.ask()` and waits for the answer, which a web page cannot do. So the
website plays each round by **replay**: between rounds `web_api.py` keeps a copy of the game and the random-number state.
When you answer, it restores that copy and plays the round again from the start with every answer so far. Same random
state plus same answers gives exactly the same cards, so the round continues where it left off. When the engine asks a
question it has no answer for yet, the replay stops and the page draws the table and the buttons for that question.

The engine only gained three attributes for this (`game.dealer`, `game.dbj` and `game.turn`), so the page can draw the
dealer's cards and ring the hand being played.

### How the simulator page works

`web_api.simulate` runs `montecarlo.run`, the same function as `/montecarlo` in the CLI, so a run with the same seed gives
the same numbers. It sends back the report plus what the charts need (20 sample sessions, the median and 5%/95% lines,
where sessions ended). `montecarlo.run` takes an optional `progress(step, share)` function; in the browser `web_api`
turns those calls into `{id, progress, step}` messages, which drive the progress bar. The CLI leaves it out. The page
keeps the previous run in memory, so each new run is shown beside it, with the house-edge change checked against the
combined noise of both runs.

## Run it locally

```
bash scripts/build_web.sh
python3 -m http.server 8765 --directory dist
```

Then open http://localhost:8765. The build needs `python3` (to write `py/info.json`); Cloudflare's build image has it. Rebuild after every change (`dist/` is a copy, and it is not committed).
The first load downloads Pyodide (about 10 MB) from the jsDelivr CDN, so you need to be online.

## Deploy on Cloudflare Pages (free)

One-time setup, in the Cloudflare dashboard:

1. **Workers & Pages** -> **Create** -> **Pages** -> **Connect to Git**, and pick the `blackjack_game` repository.
2. Build settings:
   - Framework preset: **None**
   - Build command: `bash scripts/build_web.sh`
   - Build output directory: `dist`
3. **Save and Deploy**. The site goes live at `https://<project-name>.pages.dev`.

After that, every push to `main` redeploys the site, and every pull request gets its own preview link.
