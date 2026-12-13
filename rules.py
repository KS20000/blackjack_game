"""
rules.py - every customisable rule, how to change one, and the help screens.

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: THE RULES TABLE        <- to add / edit / remove a rule, change ONLY this table (and the ready-made sets under it)
  SECTION 2: THE RULES OBJECT
  SECTION 3: CHANGING RULES         (/set and its validation, /rules <name>, who sits where)
  SECTION 4: SCREENS                (quick start, /rules, /?, command list)
"""

WIDTH = 62  # width of the divider lines used by every screen in the program
HOUSE_MIN_BANKROLL = 5000  # the house pays every winner, so it needs a deep bankroll


# =====================================================================
# SECTION 1: THE RULES TABLE
# One row per rule:  (group, name, default, allowed values, description)
#   allowed values:  (low, high)  for a number
#                    ("a", "b")   for a list of choices
#                    None         for an on/off rule
# =====================================================================
RULES = [
    # ---- table & role
    ("TABLE & ROLE", "role", "player", ("player", "house"), "Play as player or house (dealer). House needs bots >= 1 and starting_bankroll >= $5,000: set those first"),
    ("TABLE & ROLE", "decks", 6, (1, 8), "Number of decks in the shoe"),
    ("TABLE & ROLE", "penetration", 75, (20, 95), "Percent of the shoe dealt before reshuffling"),
    ("TABLE & ROLE", "shuffle_every_hand", False, None, "Reshuffle before every round"),
    ("TABLE & ROLE", "table_seats", 7, (1, 7), "Betting spots at the table (bots + your hands must fit)"),
    ("TABLE & ROLE", "your_seat", 4, (1, 7), "Where YOU sit: seat 1 plays first, the highest seat plays last (a smaller table gives you its last seat)"),
    ("TABLE & ROLE", "bots", 0, (0, 6), "AI players sitting at the table (they play basic strategy)"),
    ("TABLE & ROLE", "hands", 1, (1, 7), "Hands YOU play each round, each with its own bet (player role)"),
    # ---- dealer
    ("DEALER", "dealer_hits_soft_17", False, None, "Dealer hits on soft 17 (H17) instead of standing (S17)"),
    ("DEALER", "dealer_peeks", False, None, "On: hidden second card, checked for blackjack on an Ace or 10. Off: dealt after you play"),
    ("DEALER", "dealer_bj_takes", "original", ("original", "all"), "No peek only: a dealer blackjack takes just your original bet (plus hands that bust), or doubles and splits too"),
    ("DEALER", "dealer_22_pushes", False, None, "Dealer total of exactly 22 pushes instead of busting"),
    ("DEALER", "house_must_follow_rules", False, None, "House role: dealer is forced to hit/stand by the rules"),
    # ---- payouts & side rules
    ("PAYOUTS & SIDE RULES", "blackjack_payout", "3:2", ("3:2", "6:5", "1:1", "2:1"), "Payout for a natural blackjack"),
    ("PAYOUTS & SIDE RULES", "insurance", True, None, "Offer insurance when the dealer shows an Ace"),
    ("PAYOUTS & SIDE RULES", "five_card_charlie", False, None, "5 cards totalling 21 or less wins automatically"),
    ("PAYOUTS & SIDE RULES", "surrender", "not-ace", ("none", "late", "not-ace"), "Give up half your bet: never, late (a dealer blackjack still takes it all), or any time except against an Ace"),
    # ---- doubling & splitting
    ("DOUBLING & SPLITTING", "double_on", "any", ("any", "9-11", "10-11"), "Hard totals you may double on"),
    ("DOUBLING & SPLITTING", "double_after_split", True, None, "Allow doubling after a split"),
    ("DOUBLING & SPLITTING", "max_splits", 3, (0, 7), "Times you may split per round (0 = no splitting, 1 = split once)"),
    ("DOUBLING & SPLITTING", "split_by", "value", ("rank", "value"), "Split identical ranks only, or any equal-value cards (such as K-Q)"),
    ("DOUBLING & SPLITTING", "resplit_aces", False, None, "Allow re-splitting aces"),
    ("DOUBLING & SPLITTING", "hit_split_aces", False, None, "Allow drawing more than one card on split aces"),
    # ---- money
    ("MONEY", "starting_bankroll", 1000, (10, 1_000_000), "Starting bankroll in $ (also used by /montecarlo)"),
    ("MONEY", "flat_bet", 10, (1, 100_000), "Flat bet per hand used by /montecarlo (in a real game you type each bet)"),
    ("MONEY", "min_bet", 10, (1, 10_000), "Table minimum bet"),
    ("MONEY", "max_bet", 500, (1, 100_000), "Table maximum bet"),
]

# Ready-made sets of the rules a casino decides (shown as "Singapore rules" and so on). A set lists only what differs from the defaults above,
# so "singapore" IS the default table. Choosing one never touches your seats, bots, hands, bankroll or bet limits.
STYLES = {
    "singapore": {},
    "american": {"dealer_hits_soft_17": True, "dealer_peeks": True, "surrender": "late"},
    "european": {"dealer_bj_takes": "all", "surrender": "none", "max_splits": 2},
}
STYLE_RULES = ["decks"] + [name for group, name, *_ in RULES if name != "house_must_follow_rules"
                           and group in ("DEALER", "PAYOUTS & SIDE RULES", "DOUBLING & SPLITTING")]

# Extra words that /set accepts for a rule (typed -> real name).
ALIASES = {"players": "hands", "seats": "table_seats", "seat": "your_seat"}

# Handy lookup: name -> (default, allowed, description)
INFO = {name: (default, allowed, desc) for _, name, default, allowed, desc in RULES}


# =====================================================================
# SECTION 2: THE RULES OBJECT
# =====================================================================
class Rules:
    """
    Holds the CURRENT value of every rule as a plain attribute (rules.decks,
    rules.bots, ...). Built from the table above, so adding a rule to the
    table is all it takes to make it exist everywhere.
    """

    def __init__(self):
        for name, (default, _, _) in INFO.items():
            setattr(self, name, default)
        self.bot_seats = ""      # where the bots sit, such as "1,3,6"; "" = the seats nearest you. Not a rule: it changes no odds


def _show(value):
    """Booleans read better as on/off in every screen."""
    return ("on" if value else "off") if isinstance(value, bool) else str(value)


def _options(name):
    """The allowed values of a rule as short text, e.g. '1-8' or 'player/house' or 'on/off'."""
    default, allowed, _ = INFO[name]
    if isinstance(default, bool): return "on/off"
    if isinstance(default, int): return f"{allowed[0]}-{allowed[1]}"
    return "/".join(allowed)


# =====================================================================
# SECTION 3: CHANGING RULES  (/set <rule> <value>, /rules <name>)
# =====================================================================
def set_rule(rules, name, raw):
    """Validate and apply one rule change. Returns an error message, or None on success."""
    name = ALIASES.get(name, name)
    if name == "bot_seats": return _set_bot_seats(rules, raw)
    if name not in INFO:
        return f"Unknown rule '{name}'. Type /? to see the list."
    default, allowed, _ = INFO[name]
    raw = raw.lower()

    if isinstance(default, bool):                       # on/off rule
        if raw in ("on", "true", "yes", "1"): value = True
        elif raw in ("off", "false", "no", "0"): value = False
        else: return "Use on/off."
    elif isinstance(default, int):                      # number rule
        try: value = int(raw)
        except ValueError: return "Enter a whole number."
        if not allowed[0] <= value <= allowed[1]:
            return f"{name} must be {allowed[0]}-{allowed[1]}."
    else:                                               # choice rule
        if raw not in allowed: return f"{name} must be one of: {', '.join(allowed)}."
        value = raw

    old = getattr(rules, name)
    setattr(rules, name, value)
    problem = _cross_check(rules)                       # undo the change if rules now clash
    if problem:
        setattr(rules, name, old)
        return "Rejected: " + problem
    return None


def _set_bot_seats(rules, raw):
    """'/set bot_seats 1,3,6' says where the bots sit; 'auto' puts them back beside you. How many there are is the rule 'bots'."""
    if raw.lower() in ("", "auto"):
        rules.bot_seats = ""
        return None
    low, high = INFO["table_seats"][1]
    seats = raw.split(",")
    if not all(s.isascii() and s.isdigit() and low <= int(s) <= high for s in seats):
        return f"bot_seats must be seat numbers {low}-{high} with commas between them (such as 1,3,6), or auto."
    rules.bot_seats = ",".join(str(s) for s in sorted({int(s) for s in seats}))
    return None


def style_values(style):
    """Every rule a ready-made set decides, with its value."""
    return {name: STYLES[style].get(name, INFO[name][0]) for name in STYLE_RULES}


def set_style(rules, style):
    """Apply a ready-made set of rules. Returns an error message, or None on success."""
    if style.lower() not in STYLES:
        return f"Unknown rules '{style}'. Choose one of: {', '.join(STYLES)}."
    vars(rules).update(style_values(style.lower()))
    return None


def current_style(rules):
    """The ready-made set these rules match, or "custom"."""
    return next((s for s in STYLES if all(getattr(rules, k) == v for k, v in style_values(s).items())), "custom")


def _cross_check(r):
    """Rules that only make sense together. Returns a problem description or None."""
    if r.min_bet > r.max_bet or r.min_bet > r.starting_bankroll:
        return "min bet must be <= max bet and <= bankroll."
    if r.role == "house":
        if r.starting_bankroll < HOUSE_MIN_BANKROLL:
            return (f"the house needs a starting bankroll of at least ${HOUSE_MIN_BANKROLL:,} "
                    f"(try /set starting_bankroll {HOUSE_MIN_BANKROLL}; it also needs AI players: /set bots 1).")
        if r.bots < 1:
            return "the house role needs at least 1 AI player (try /set bots 1)."
        if r.bots > r.table_seats:
            return f"the table has {r.table_seats} seat(s) but {r.bots} AI players want to sit."
    elif r.bots + r.hands > r.table_seats:
        return (f"the table has {r.table_seats} seat(s) but bots ({r.bots}) + your hands ({r.hands}) "
                f"= {r.bots + r.hands}. Lower one of them, or raise table_seats first.")
    return None


def seating(r):
    """
    Who sits where: one entry per betting spot, in playing order, each "you", "bot" or None (empty).
    Your hands sit side by side starting at your_seat. The bots take the seats chosen for them (bot_seats),
    then the free spots closest to you. (web/seating.js has a copy; a test checks that the two agree.)
    """
    n, mine = r.table_seats, 0 if r.role == "house" else r.hands
    first = min(r.your_seat, n - mine + 1) - 1 if mine else n // 2
    last = first + max(mine, 1) - 1
    spots = ["you" if mine and first <= i <= last else None for i in range(n)]
    free = [i for i in range(n) if spots[i] is None]
    chosen = {int(s) - 1 for s in r.bot_seats.split(",") if s}
    for i in sorted(free, key=lambda i: (i not in chosen, max(first - i, i - last), i))[:r.bots]:
        spots[i] = "bot"
    return spots


# =====================================================================
# SECTION 4: SCREENS
# =====================================================================
def banner(title):
    """A boxed heading used at the top of each big screen."""
    return f"{'=' * WIDTH}\n  {title}\n{'=' * WIDTH}"


def _block(title, lines):
    """One titled block of indented lines inside a screen."""
    return f"  {title}\n" + "\n".join(f"    {line}" for line in lines)


def dealer_text(peeks, bj_takes):
    """How the dealer's second card works, in a few words (used by the chart and the simulation reports)."""
    if peeks: return "dealer peeks"
    return f"dealer does not peek (a dealer blackjack takes {'all bets' if bj_takes == 'all' else 'only the original bet'})"


def quick_start(r):
    """The 'how do I begin?' block shown at the top of the rules screen (lobby only)."""
    def row(step, label, command, now=""):
        return f"{step} {label:<34}{command:<22}{now}".rstrip()
    return _block("QUICK START", [
        row("1.", "Start the game", "/start"),
        row("2.", "Set how many hands YOU play", "/set hands 2", f"(now: {r.hands})"),
        row("3.", "Set how many AI players (bots)", "/set bots 1", f"(now: {r.bots})"),
        row("  ", "Set seats at the table", "/set table_seats 5", f"(now: {r.table_seats})"),
        "     (bots + your hands must fit in the seats; /set players works too)",
        f"     To play as the dealer: /set bots 1, /set starting_bankroll {HOUSE_MIN_BANKROLL} (minimum), then /set role house",
        row("  ", "Choose your seat", "/set your_seat 1", f"(now: {r.your_seat}; seat 1 plays first)"),
        row("4.", "See every rule you can change", "/?"),
        row("5.", "Re-read these rules any time", "/rules"),
        row("6.", "Finish a game (unlocks rules)", "/end"),
    ])


def commands_help():
    """The command cheat-sheet."""
    return _block("ALL COMMANDS (work at any prompt)", [
        "/start                  start a game (from the lobby)",
        "/end                    end the current game",
        "/set <rule> <value>     change a rule (between games only)",
        f"/rules <name>           play by ready-made rules: {', '.join(STYLES)}",
        "/rules                  re-read the current rules",
        "/?                      list the rules you can change",
        "/chart                  basic-strategy chart for the current rules",
        "/montecarlo [hands] [pool] [plot]   simulate what could happen to your money (lobby only)",
        "/montecarlo seats       check whether any seat is luckier (lobby only)",
        "/quit                   exit the program",
    ])


def describe(r, in_game=False):
    """The /rules screen: quick start (lobby only), then the current rules in plain English."""
    if r.role == "house":
        role = ["You are the HOUSE (the dealer).",
                f"{r.bots} AI player(s) sit at the {r.table_seats}-seat table and bet against you."]
    else:
        role = [f"You are the PLAYER, playing {r.hands} hand(s) per round.",
                f"The table has {r.table_seats} seat(s); {r.bots} AI player(s) sit with you.",
                f"You sit in seat {seating(r).index('you') + 1} (seat 1 plays first, seat {r.table_seats} last).",
                "AI players use basic strategy; their results never affect your bankroll."]
    blocks = [] if in_game else [quick_start(r)]
    blocks += [
        _block("ROLE & TABLE", [f"Playing {current_style(r).title()} rules."] + role),
        _block("THE SHOE", [
            f"{r.decks} deck(s) in play.",
            "Reshuffled before every round." if r.shuffle_every_hand
            else f"Reshuffled once {r.penetration}% of the cards are dealt."]),
        _block("THE DEALER", [
            f"{'Hits' if r.dealer_hits_soft_17 else 'Stands on'} soft 17.",
            "Peeks for blackjack when showing an Ace or 10." if r.dealer_peeks
            else "Takes the second card after everyone plays (no peek) - a dealer blackjack takes "
                 + ("doubles and splits too." if r.dealer_bj_takes == "all" else "only your original bet (and any hands that bust)."),
            f"A dealer 22 {'pushes' if r.dealer_22_pushes else 'busts'}."]),
        _block("MONEY & PAYOUTS", [
            f"Bankroll ${r.starting_bankroll}; bets ${r.min_bet} to ${r.max_bet}; /montecarlo flat bet ${r.flat_bet}.",
            f"Blackjack pays {r.blackjack_payout}.  Insurance: {_show(r.insurance)} (pays 2:1).",
            f"Five-card Charlie: {_show(r.five_card_charlie)}."]),
        _block("YOUR OPTIONS", [
            f"Double on: {'any two cards' if r.double_on == 'any' else 'hard ' + r.double_on}"
            f" (after split: {_show(r.double_after_split)}).",
            "Splitting: disabled." if r.max_splits == 0 else
            f"Splitting: up to {r.max_splits} time(s) per round, by {r.split_by}.",
            f"Re-split aces: {_show(r.resplit_aces)}.  Hit split aces: {_show(r.hit_split_aces)}.",
            "Surrender: " + {"none": "none.", "late": "late (half your bet back, unless the dealer has blackjack).",
                             "not-ace": "half your bet back, except against a dealer Ace."}[r.surrender]]),
        _block("BASICS", [
            "Get closer to 21 than the dealer without going over.",
            "Cards: 2-10 face value, J/Q/K = 10, Ace = 1 or 11."]),
        commands_help(),
        "  Rules are locked during a game. Type /end first, then /set to change them.",
    ]
    return banner("CURRENT RULES") + "\n\n" + "\n\n".join(blocks)


def list_rules(r):
    """The /? screen: every changeable rule, grouped, with options and current value."""
    blocks, group = [], None
    for g, name, _, _, desc in RULES:
        if g != group:
            blocks.append(("\n" if group else "") + f"  {g}")   # blank line between groups
            group = g
        blocks.append(f"\n    {name:<24}[{_options(name)}]   now: {_show(getattr(r, name))}\n        {desc}")
    return (banner("CHANGEABLE RULES") + "\n\n" + "\n".join(blocks) +
            "\n\n  Change one with:  /set <rule> <value>     e.g.  /set decks 2")
