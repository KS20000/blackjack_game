#!/usr/bin/env python3
"""
main.py - the command-line interface for the Custom Blackjack Simulator.

Run:  python main.py

CONTENTS (press Ctrl+F and search the section name):
  SECTION 1: CONSOLE AND COMMANDS   every /command, and the rule-locking during games
  SECTION 2: THE LOBBY              start-up screen and the lobby > game > lobby loop

The game itself lives in game.py, the rules in rules.py, the simulation in montecarlo.py.
"""
from rules import STYLES, Rules, describe, list_rules, set_rule, set_style, banner
from game import Game, EndSession
import montecarlo
import strategy


class Quit(Exception):
    """Raised by /quit (or end of input) to leave the program from anywhere."""


# =====================================================================
# SECTION 1: CONSOLE AND COMMANDS
# =====================================================================
class Console:
    """
    The single place that talks to the user. It understands /commands at EVERY
    prompt (lobby or mid-round). Tracks `in_game` so rule changes and
    simulations are locked while a game is running.
    """

    def __init__(self, rules):
        self.rules, self.in_game = rules, False
        self.last_mc = None      # the previous /montecarlo result, so a new run can be compared with it

    def say(self, *a):
        print(*a)

    def ask(self, prompt):
        """Prompt until the user types something that isn't a slash-command."""
        while True:
            try: s = input(prompt).strip()
            except EOFError: raise Quit
            if not s.startswith("/"): return s
            if self.command(s) == "start": return "/start"
            print()  # breathing room after a command's output

    def command(self, s):
        """Handle one slash-command. Returns 'start' when the lobby should begin a game."""
        parts = s.split(); cmd = parts[0].lower()
        print()
        if cmd == "/rules" and len(parts) > 1: self._rules_set(parts)
        elif cmd == "/rules": print(describe(self.rules, self.in_game))
        elif cmd == "/?": print(list_rules(self.rules))
        elif cmd == "/chart": print("  " + strategy.chart(self.rules).replace("\n", "\n  "))
        elif cmd == "/set": self._set(parts)
        elif cmd == "/montecarlo": self._montecarlo(parts)
        elif cmd == "/end":
            if self.in_game: raise EndSession
            print("  No game is running. Use /start.")
        elif cmd == "/start":
            if self.in_game: print("  A game is already running.")
            else: return "start"
        elif cmd == "/quit": raise Quit
        else: print("  Unknown command. Type /rules for the quick start and the full command list.")

    # ----- individual commands -----
    def _set(self, parts):
        if self.in_game:
            print("  Rules are locked during a game. Type /end to finish the current game first.")
        elif len(parts) != 3:
            print("  Usage: /set <rule> <value>     (see /? for the list)")
        else:
            print("  " + (set_rule(self.rules, parts[1].lower(), parts[2])
                          or f"OK: {parts[1].lower()} is now {parts[2].lower()}"))

    def _rules_set(self, parts):
        if self.in_game:
            print("  Rules are locked during a game. Type /end to finish the current game first.")
        elif len(parts) != 2:
            print(f"  Usage: /rules <name>     ({', '.join(STYLES)})")
        else:
            print("  " + (set_style(self.rules, parts[1]) or f"OK: the table now plays {parts[1].title()} rules. Type /rules to see it."))

    def _montecarlo(self, parts):
        if self.in_game:
            print("  Monte Carlo runs from the lobby. Type /end to finish the current game first.")
            return
        r = self.rules
        if [x.lower() for x in parts[1:]] == ["seats"]:
            print(f"  Playing {montecarlo.SEAT_ROUNDS:,} rounds at a full table... a few seconds.", flush=True)
            print(montecarlo.seats_report(montecarlo.compare_seats(r)))
            return
        want_plot = any(x.lower() == "plot" for x in parts)
        parts = [x for x in parts if x.lower() != "plot"]
        try:
            nums = [int(x.replace(",", "")) for x in parts[1:3]]
        except ValueError:
            nums = None
        usage = (f"  Usage: /montecarlo [hands] [pool] [plot]\n"
                 f"    hands  {montecarlo.MIN_HANDS:,}-{montecarlo.MAX_HANDS:,} per session (default 10,000)\n"
                 f"    pool   real hands measured first, {montecarlo.MIN_POOL:,}-{montecarlo.MAX_POOL:,} "
                 f"(default {montecarlo.POOL_HANDS:,}); bigger = less noise but slower\n"
                 f"    plot   also save charts as PNG files into ./plots (needs matplotlib)\n"
                 f"    /montecarlo seats   compare every seat at the table instead\n"
                 f"    Uses your current rules, starting_bankroll (${r.starting_bankroll:,}) and flat_bet (${r.flat_bet}).")
        if nums is None or len(parts) > 3:
            print(usage); return
        hands, pool = (nums + [None] * 2)[:2]
        hands = hands or 10_000
        pool = pool or montecarlo.POOL_HANDS
        err = montecarlo.validate(r, hands, pool)
        if err:
            print(f"  {err}\n{usage}"); return
        secs = max(pool, hands) * 4.5e-5 + 4          # rough: ~9 s for 100,000 pool hands, ~50 s for 1,000,000
        print(f"  Running Monte Carlo ({hands:,} hands, pool {max(pool, hands):,}, start ${r.starting_bankroll:,}, "
              f"flat bet ${r.flat_bet})... about {secs:.0f} seconds.", flush=True)
        res = montecarlo.run(r, hands, pool, keep_paths=want_plot)
        print(montecarlo.report(res))
        if want_plot:
            montecarlo.save_charts(res)
        if self.last_mc:                              # a second run: show what changed
            print(montecarlo.compare(self.last_mc, res))
        self.last_mc = res
        print("  Change a rule with /set and run /montecarlo again to compare.\n")


# =====================================================================
# SECTION 2: THE LOBBY
# =====================================================================
def main():
    """Lobby loop: show the rules + quick start, let the user /set rules, /start a game, repeat."""
    rules = Rules(); con = Console(rules)
    print("\n" + banner("CUSTOM BLACKJACK SIMULATOR") + "\n")
    print(describe(rules) + "\n")
    try:
        while True:
            con.in_game = False
            if con.ask("lobby> ") != "/start": continue
            print("\n" + describe(rules, in_game=True))
            game, con.in_game = Game(rules, con), True
            try: game.run()
            except EndSession: pass
            con.in_game = False
            print(game.summary())
            print("\n  Back in the lobby - you can now /set rules, then /start a new game.\n")
    except (Quit, KeyboardInterrupt):
        print("\n  Thanks for playing!\n")


if __name__ == "__main__":
    main()
