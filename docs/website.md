# The website

The website runs the **same Python engine** as the command-line game, inside the visitor's browser with
[Pyodide](https://pyodide.org). There is no server: Cloudflare Pages hosts plain files. Back to the [README](../README.md).

## How it fits together

| File | Purpose |
|---|---|
| `web/index.html`, `web/style.css` | The page |
| `web/app.js` | The page's code. `engine("quick_montecarlo", {...})` calls the Python engine and returns its result |
| `web/engine-worker.js` | Loads Pyodide and the engine in a background thread, so simulations never freeze the page |
| `web/web_api.py` | The bridge: the only Python functions the page may call. Each takes plain values and returns JSON |
| `scripts/build_web.sh` | Copies `web/` and the engine (`game.py`, `rules.py`, `strategy.py`, `montecarlo.py`) into `dist/` |
| `tests/test_web_api.py` | Tests the bridge in normal Python |

To let the page use a new engine feature, add a function to `web_api.py` and list it in `PUBLIC` at the bottom.

## Run it locally

```
bash scripts/build_web.sh
python3 -m http.server 8765 --directory dist
```

Then open http://localhost:8765. Rebuild after every change (`dist/` is a copy, and it is not committed).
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
