// seating.js - who sits where, for the lobby's felt. The same as seating() in rules.py, so the felt can answer a click
// before Python has loaded. tests/test_seating.py checks that the two always agree.

/** One entry per betting spot, in playing order (seat 1 first): "you", "bot" or null (empty). */
export function seating(r) {
  const n = r.table_seats, mine = r.role === "house" ? 0 : r.hands;
  const first = mine ? Math.min(r.your_seat, n - mine + 1) - 1 : Math.floor(n / 2);
  const last = first + Math.max(mine, 1) - 1;
  const spots = Array.from({ length: n }, (_, i) => (mine && i >= first && i <= last ? "you" : null));
  const away = (i) => Math.max(first - i, i - last);
  spots.map((s, i) => i).filter((i) => !spots[i]).sort((a, b) => away(a) - away(b) || a - b)
    .slice(0, r.bots).forEach((i) => { spots[i] = "bot"; });
  return spots;
}
