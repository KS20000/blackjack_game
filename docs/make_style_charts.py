#!/usr/bin/env python3
"""
make_style_charts.py - draws the two charts in docs/style-comparison.md from web/published.json (needs matplotlib).

    python3 scripts/compare_styles.py && python3 docs/make_style_charts.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from plot import COLOURS, INK, INK_SOFT, SURFACE, _plt, _style  # noqa: E402

LABELS = {
    "no_surrender": "No surrender", "bj_takes_all": "Dealer blackjack takes\ndoubles and splits too",
    "three_hands": "Split to 3 hands, not 4", "peek_late_surrender": "Dealer peeks, with\nlate surrender",
    "hits_soft_17": "Dealer hits soft 17", "pays_6_to_5": "Blackjack pays 6 to 5",
}


def bars(path, rows, title, subtitle, signed, height):
    """Horizontal bars: rows = [(label, value, 95% noise)], all in percentage points."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(9, height), dpi=150, facecolor=SURFACE)
    fig.subplots_adjust(left=0.27, right=0.93, top=1 - 1.25 / height, bottom=0.55 / height)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#e6e6e6", linewidth=1)
    ys = range(len(rows))[::-1]
    ax.barh(ys, [v for _, v, _ in rows], height=0.5, color=COLOURS["flat"])
    ax.errorbar([v for _, v, _ in rows], ys, xerr=[c for *_, c in rows], fmt="none", ecolor=INK, elinewidth=1.5, capsize=4)
    for y, (_, v, c) in zip(ys, rows):
        right = max(v, 0) + c
        ax.annotate(f"{v:+.2f}" if signed else f"{v:.2f}%", (right, y), xytext=(7, 0), textcoords="offset points",
                    va="center", fontsize=11, fontweight="bold", color=INK)
    ax.axvline(0, color=INK_SOFT, linewidth=1)
    ax.set_yticks(list(ys), [label for label, *_ in rows], fontsize=11, color=INK)
    low = min(0, *(v - c for _, v, c in rows))
    ax.set_xlim(low * 1.2, max(v + c for _, v, c in rows) * 1.14)
    ax.xaxis.set_major_formatter(lambda x, _p: f"{x:+.1f}" if signed and x else f"{x:.1f}" + ("" if signed else "%"))
    fig.text(0.04, 1 - 0.22 / height, title, fontsize=15, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 1 - 0.6 / height, subtitle, fontsize=10.5, color=INK_SOFT, ha="left", va="top")
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def main():
    data = json.loads((ROOT / "web" / "published.json").read_text())
    styles, base = data["styles"], data["styles"]["singapore"]
    hands = f"{base['hands'] / 1e6:.0f} million hands"
    out = ROOT / "docs" / "images"
    bars(out / "style-house-edge.png", [(s.title(), 100 * r["edge"], 100 * r["ci"]) for s, r in styles.items()],
         "House edge of each table style", f"{hands} each, basic strategy. Lower is better for you. Black lines show the 95% noise.",
         False, 3.2)
    bars(out / "style-rule-effects.png",
         [(LABELS[k], 100 * (r["edge"] - base["edge"]), 100 * (r["ci"] ** 2 + base["ci"] ** 2) ** 0.5)
          for k, r in data["one_change"].items()],
         "What one rule change does to Singapore style",
         f"Change in house edge, in percentage points. {hands} each. Black lines show the 95% noise.", True, 5.0)
    print("Saved docs/images/style-house-edge.png and style-rule-effects.png")


if __name__ == "__main__":
    main()
