#!/usr/bin/env python3
"""
plot.py - optional charts for the Monte Carlo report (needs matplotlib; the game itself does not).

Three PNG charts from one montecarlo.run(..., keep_paths=True) result:
  1. bankroll-paths.png    what 20 imaginary sessions look like, with the median session in bold
  2. final-bankroll.png    where all the sessions ended (histogram), with the start and the median marked
  3. bet-sizing.png        flat vs spread vs half Kelly vs full Kelly on the same hands (player role only)

Use:   python3 montecarlo.py -n 10000 --set starting_bankroll=10000 --plot        (saves into ./plots)
       /montecarlo 10000 100000 plot                                              (inside the game)

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: LOOK AND FEEL      colours and the shared chart style
  SECTION 2: THE CHARTS         one function per chart
  SECTION 3: MAKE THEM ALL      make_charts() - what montecarlo.py and main.py call
"""
import os

from rules import dealer_text

INSTALL_HINT = "Charts need matplotlib. Install it with:  pip install -r requirements-plot.txt"


# =====================================================================
# SECTION 1: LOOK AND FEEL
# =====================================================================
SURFACE = "#ffffff"
INK, INK_SOFT, GRID = "#191919", "#666666", "#e6e6e6"
MUTED = "#9c9c9c"                       # the "background" sessions in chart 1
# One colour per betting method, in a fixed order (checked for colour-blind separation).
COLOURS = {"flat": "#257de0", "spread": "#f47230", "half": "#00b894", "full": "#f2a600"}
NAMES = {"flat": "Flat bet", "spread": "Spread (1-8 units)", "half": "Half Kelly", "full": "Full Kelly"}


def _plt():
    """Import matplotlib lazily (so the game works without it) and use the no-window backend."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _style(ax):
    """Quiet axes: no box, a faint horizontal grid, small grey text."""
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=1, linestyle="-")
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK_SOFT, labelsize=10, length=0)


def _t(text):
    """matplotlib reads $...$ as maths, so every dollar sign in a label must be escaped."""
    return text.replace("$", r"\$")


def _titles(fig, title, subtitle):
    fig.text(0.07, 0.95, _t(title), fontsize=15, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.07, 0.895, _t(subtitle), fontsize=10.5, color=INK_SOFT, ha="left", va="top", linespacing=1.5)


def _dollars(x):
    return f"${x:,.0f}"


def _money_tick(x, _pos=None):
    """Axis tick label: dollars, escaped for matplotlib."""
    return _t(_dollars(x))


_BOX = dict(facecolor=SURFACE, edgecolor="none", alpha=0.85, pad=1.5)   # keeps a label readable over lines


def _band(paths, q):
    """The q-th quantile (0-1) of every column of a list of equal-length paths."""
    cols = list(zip(*paths))
    return [sorted(c)[int(q * (len(c) - 1))] for c in cols]


def _hands_axis(ax, res):
    ax.set_xlim(0, res["hands"])
    ax.set_xlabel("Hands played in the session", color=INK_SOFT, fontsize=10)
    ax.xaxis.set_major_formatter(lambda x, _p: f"{x:,.0f}")


def _new_figure(plt):
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150, facecolor=SURFACE)
    fig.subplots_adjust(left=0.1, right=0.93, top=0.78, bottom=0.14)
    _style(ax)
    return fig, ax


# =====================================================================
# SECTION 2: THE CHARTS
# =====================================================================
def chart_paths(res, path):
    """Chart 1: twenty sessions in grey, the median of all sessions in blue, the starting bankroll as a line."""
    plt = _plt()
    paths, every = res["paths"]["flat"], res["paths"]["every"]
    xs = [i * every for i in range(len(paths[0]))]
    fig, ax = _new_figure(plt)
    for p in paths[:20]:
        ax.plot(xs, p, color=MUTED, linewidth=1, alpha=0.55, solid_capstyle="round")
    median = _band(paths, 0.5)
    ax.plot(xs, median, color=COLOURS["flat"], linewidth=2.5, solid_capstyle="round")
    ax.axhline(res["bankroll"], color=INK_SOFT, linewidth=1)
    ax.annotate(_t(f"start {_dollars(res['bankroll'])}"), (res["hands"], res["bankroll"]), xytext=(-4, 6),
                textcoords="offset points", ha="right", fontsize=10, color=INK_SOFT, bbox=_BOX)
    k = len(xs) // 8                                             # label the median near the left, where it is never at the axis
    ax.annotate(_t(f"median session (ends at {_dollars(median[-1])})"), (xs[k], median[k]), xytext=(8, 16),
                textcoords="offset points", ha="left", fontsize=10, color=INK, bbox=_BOX,
                arrowprops=dict(arrowstyle="-", color=INK_SOFT, linewidth=1))
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(_money_tick)
    _hands_axis(ax, res)
    _titles(fig, "What twenty imaginary sessions look like",
            f"{res['hands']:,} hands each, flat ${res['bet']} bets, starting with {_dollars(res['bankroll'])}.\n"
            f"Grey = single sessions, blue = the median of all {res['sessions']:,} sessions. "
            f"{res['broke']:.0%} of sessions went broke.")
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def chart_final(res, path):
    """Chart 2: histogram of final bankrolls with the start and the median marked."""
    plt = _plt()
    finals = res["finals"]
    fig, ax = _new_figure(plt)
    weights = [100 / len(finals)] * len(finals)
    ax.hist(finals, bins=30, weights=weights, color=COLOURS["flat"], edgecolor=SURFACE, linewidth=1.2)
    ax.axvline(res["bankroll"], color=INK_SOFT, linewidth=1)
    ax.axvline(res["pct"][50], color=INK, linewidth=2)
    ax.set_ylim(top=ax.get_ylim()[1] * 1.14)                      # headroom so the labels sit above the bars
    top = ax.get_ylim()[1]
    xmin, xmax = ax.get_xlim()
    lines = sorted([(res["pct"][50], "median", INK), (res["bankroll"], "start", INK_SOFT)])
    close = lines[1][0] - lines[0][0] < 0.22 * (xmax - xmin)     # two labels this near would collide on one side
    for i, (x, word, colour) in enumerate(lines):
        left_side = close and i == 0
        ax.annotate(_t(f"{word} {_dollars(x)}"), (x, top), xytext=(-6 if left_side else 6, -15), textcoords="offset points",
                    ha="right" if left_side else "left", fontsize=10, color=colour, bbox=_BOX)
    ax.xaxis.set_major_formatter(_money_tick)
    ax.yaxis.set_major_formatter(lambda y, _p: f"{y:.0f}%")
    ax.set_xlabel("Final bankroll", color=INK_SOFT, fontsize=10)
    ax.set_ylabel("Share of sessions", color=INK_SOFT, fontsize=10)
    _titles(fig, "Where the sessions ended",
            f"{res['sessions']:,} sessions of {res['hands']:,} hands, flat ${res['bet']} bets, starting with "
            f"{_dollars(res['bankroll'])}.\n{res['ahead']:.0%} finished ahead of the start and {res['broke']:.0%} went broke.")
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def chart_bet_sizing(res, path):
    """
    Chart 3: two panels, same scale. Left = the typical (median) session for each bet-sizing method, right = an
    unlucky one (worst 5%). Together they show the trade-off: Kelly grows more, and its bad luck hurts more.
    """
    plt = _plt()
    paths, every = res["paths"], res["paths"]["every"]
    xs = [i * every for i in range(len(paths["flat"][0]))]
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 5.2), dpi=150, sharey=True, facecolor=SURFACE)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.74, bottom=0.14, wspace=0.12)
    for ax, q, heading in ((left, 0.5, "A typical session (the median)"), (right, 0.05, "An unlucky session (worst 5%)")):
        _style(ax)
        ends = {}
        for key in ("flat", "spread", "half", "full"):
            line = _band(paths[key], q)
            ax.plot(xs, line, color=COLOURS[key], linewidth=2.2, label=NAMES[key], solid_capstyle="round")
            ends[key] = line[-1]
        ax.axhline(res["bankroll"], color=INK_SOFT, linewidth=1)
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(_money_tick)
        _hands_axis(ax, res)
        ax.set_xlim(0, res["hands"] * 1.22)                      # room on the right for the end labels
        ax.set_title(heading, loc="left", fontsize=11, color=INK, pad=8)
        top, placed = ax.get_ylim()[1], []
        for key, y in sorted(ends.items(), key=lambda kv: -kv[1]):
            if all(abs(y - other) > 0.06 * top for other in placed):   # only label values that do not collide
                ax.annotate(_t(_dollars(y)), (res["hands"], y), xytext=(6, 0), textcoords="offset points",
                            va="center", fontsize=10, color=INK)
                placed.append(y)
    left.legend(loc="best", frameon=False, fontsize=10, labelcolor=INK_SOFT)
    note = ""
    if res["count"]["kelly"]["full"]["avg_bet"] < 1.5 * res["rules"]["min_bet"]:
        note = "\nKelly bets stay near the minimum at this bankroll, so Kelly looks like flat betting here."
    _titles(fig, "Four ways to size a bet, on the same hands",
            f"Start {_dollars(res['bankroll'])}, {res['hands']:,} hands, {res['sessions']:,} sessions. "
            f"Lines show the middle and the unlucky end of the sessions.{note}\n"
            f"Table: surrender {res['rules']['surrender']}, {dealer_text(res['rules']['dealer_peeks'], res['rules']['dealer_bj_takes'])}.")
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


# =====================================================================
# SECTION 3: MAKE THEM ALL
# =====================================================================
def make_charts(res, outdir="plots"):
    """
    Save every chart that applies to this result into `outdir` and return the file paths.
    `res` must come from montecarlo.run(..., keep_paths=True). Raises ImportError if matplotlib is missing.
    """
    _plt()                                                      # fail early, before any work, if it is missing
    if not res.get("paths"):
        raise ValueError("this result has no paths - run montecarlo.run(..., keep_paths=True)")
    os.makedirs(outdir, exist_ok=True)
    made = []
    for name, chart, needs_counting in (("bankroll-paths.png", chart_paths, False),
                                        ("final-bankroll.png", chart_final, False),
                                        ("bet-sizing.png", chart_bet_sizing, True)):
        if needs_counting and not res.get("count"):             # the house role has no counter or Kelly player
            continue
        path = os.path.join(outdir, name)
        chart(res, path)
        made.append(path)
    return made
