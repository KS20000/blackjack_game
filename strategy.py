"""
strategy.py - "play it by the book": basic strategy for blackjack.

Used for three things, all from ONE function so they can never disagree:
  1. the AI bots at the table,
  2. the simulated player in montecarlo.py,
  3. the chart shown by /chart and printed in the README.

Based on the standard published multi-deck charts (4-8 decks), adjusted for:
  dealer hits/stands on soft 17, double-after-split, surrender, the well-known
  single-deck differences, and a dealer who does not peek. 2-deck games use the multi-deck chart
  (the true 2-deck chart differs in a couple of marginal spots).

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: THE DECISION      basic_action() - what to do with a hand
  SECTION 2: THE CHART         /chart screen and the README tables

This module deliberately imports nothing from game.py (game.py imports it),
so it works on plain numbers: total, softness, pair value and dealer card.
"""
from rules import dealer_text

# ===== SECTION 1: THE DECISION =====
DEALER_CARDS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]   # 11 = Ace


def _split_pair(pair, u, das, one_deck):
    """Should this pair be split against dealer card u? (`pair` = card value, Ace = 11)"""
    if pair in (8, 11): return True                       # always split Aces and 8s
    if pair == 9: return u in (2, 3, 4, 5, 6, 8, 9)       # not vs 7, 10, A
    if pair == 7: return u <= 7 or (one_deck and das and u == 8)
    if pair == 6: return (2 if das else 3) <= u <= 6 or (one_deck and das and u == 7)
    if pair == 4: return (das and u in (5, 6)) or (one_deck and das and u == 4)
    if pair in (2, 3):
        return ((2 if das else 4) <= u <= 7) or (pair == 3 and one_deck and das and u == 8)
    return False                                          # 5s play as hard 10, 10s always stand


def basic_action(t, soft, pair, u, rules, can_d, can_s, can_r, two=True):
    """
    Best action as 'h' hit, 's' stand, 'd' double, 'p' split or 'r' surrender.

    t = hand total, soft = Ace counted as 11, pair = value of each card if this
    is a two-card pair else 0, u = dealer up-card value (Ace = 11),
    can_d / can_s / can_r = which actions are legal right now.
    When a preferred action is illegal we fall back like the charts do
    ("double if allowed, otherwise hit/stand").
    """
    h17, das, one = rules.dealer_hits_soft_17, rules.double_after_split, rules.decks == 1
    # No peek: the dealer may still turn over a blackjack against a 10 or an Ace. If it takes doubled and split bets
    # too, the close ones are no longer worth it (11, 8-8, and A-A vs A): just hit.
    no_peek = not rules.dealer_peeks and u >= 10
    risky = no_peek and rules.dealer_bj_takes == "all"
    # Surrendering before the dealer can have blackjack is worth more: also give up 14 and 8-8 against a 10.
    early = no_peek and u == 10 and rules.surrender == "not-ace" and can_r and two

    def dbl(fallback):
        return "d" if can_d else fallback

    # 1) Pairs
    if pair and can_s:
        if pair == 8 and u == 11 and h17 and can_r: return "r"   # surrender 8-8 vs A (H17 only)
        if pair == 8 and early: return "r"
        too_risky = risky and (pair == 8 or (pair == 11 and u == 11))
        if pair == 8 and u == 11 and h17 and no_peek: too_risky = True   # split hands that bust are lost either way
        if _split_pair(pair, u, das, one) and not too_risky: return "p"

    # 2) Surrender: only hard hands, only as the first decision
    if can_r and two and not soft:
        if (t == 16 and u in (9, 10, 11)) or (t == 15 and (u == 10 or (u == 11 and h17))) \
                or (t == 17 and u == 11 and h17):
            return "r"
        if t == 14 and early and (pair == 7 or not one): return "r"

    # 3) Soft totals (Ace counted as 11)
    if soft:
        if t >= 20: return "s"
        if t == 19: return dbl("s") if u == 6 and (h17 or one) else "s"
        if t == 18:
            if u in (3, 4, 5, 6) or (u == 2 and h17): return dbl("s")
            if u in (2, 7, 8): return "s"
            if u == 11 and one and not h17: return "s"          # single deck, S17 only
            return "h"                                          # vs 9, 10, A
        if t == 17: return dbl("h") if 3 <= u <= 6 or (one and u == 2) else "h"
        if t in (15, 16): return dbl("h") if 4 <= u <= 6 else "h"
        if t in (13, 14): return dbl("h") if 5 <= u <= 6 or (one and u == 4) else "h"
        return "h"

    # 4) Hard totals
    if t >= 17: return "s"
    if t >= 13: return "s" if u <= 6 else "h"
    if t == 12: return "s" if 4 <= u <= 6 else "h"
    if t == 11: return dbl("h") if (u <= 10 or h17 or one) and not risky else "h"
    if t == 10: return dbl("h") if u <= 9 else "h"
    if t == 9: return dbl("h") if 3 <= u <= 6 else "h"
    return "h"


# ===== SECTION 2: THE CHART =====
def _cell(t, soft, pair, u, rules):
    """One chart cell as a short code: H S D Ds P Rh Rs Rp (see legend)."""
    can_r = rules.surrender == "late" or (rules.surrender == "not-ace" and u != 11)
    a = basic_action(t, soft, pair, u, rules, True, True, can_r)
    if a == "d":   # "Ds" = double if allowed, otherwise stand
        return "Ds" if basic_action(t, soft, pair, u, rules, False, True, can_r) == "s" else "D"
    if a == "r":   # what to do if surrender is not allowed
        return "R" + basic_action(t, soft, pair, u, rules, True, True, False)
    return a.upper()


def _rows(rules):
    """The three chart sections as (title, [(row label, [cells])])."""
    hard = [(("8 or less" if t == 8 else "17+" if t == 17 else str(t)), t) for t in range(8, 18)]
    sections = [
        ("HARD TOTALS", [(lab, [_cell(t, False, 0, u, rules) for u in DEALER_CARDS]) for lab, t in hard]),
        ("SOFT TOTALS (Ace counts as 11)",
         [(f"A,{x}", [_cell(11 + x, True, 0, u, rules) for u in DEALER_CARDS]) for x in range(2, 10)]),
        ("PAIRS", [("A,A", [_cell(12, True, 11, u, rules) for u in DEALER_CARDS])] +
                  [(f"{p},{p}", [_cell(2 * p, False, p, u, rules) for u in DEALER_CARDS]) for p in range(2, 11)]),
    ]
    return sections


LEGEND = ("H = hit   S = stand   D = double (hit if not allowed)   Ds = double (stand if not allowed)\n"
          "P = split   Rh/Rs/Rp = surrender if allowed, otherwise hit/stand/split")


def chart(rules, markdown=False):
    """Render the chart for the current rules as plain text, or as markdown tables for the README."""
    head = [str(u) if u < 11 else "A" for u in DEALER_CARDS]
    title = (f"Basic strategy: {rules.decks} deck(s), dealer {'hits' if rules.dealer_hits_soft_17 else 'stands on'} "
             f"soft 17, double after split {'on' if rules.double_after_split else 'off'}, "
             f"surrender {rules.surrender}, {dealer_text(rules.dealer_peeks, rules.dealer_bj_takes)}")
    out = [title, ""]
    for name, rows in _rows(rules):
        if markdown:
            out += [f"**{name}**", "", "| You have \\ Dealer shows | " + " | ".join(head) + " |",
                    "|---|" + "---|" * len(head)]
            out += ["| " + lab + " | " + " | ".join(c for c in cells) + " |" for lab, cells in rows]
            out.append("")
        else:
            out += [f"  {name}", "    Dealer shows: " + " ".join(f"{h:>3}" for h in head)]
            out += [f"    {lab:<12}  " + " ".join(f"{c:>3}" for c in cells) for lab, cells in rows]
            out.append("")
    out.append(LEGEND if markdown else "  " + LEGEND.replace("\n", "\n  "))
    return "\n".join(out)


if __name__ == "__main__":
    from rules import Rules
    print(chart(Rules()))
