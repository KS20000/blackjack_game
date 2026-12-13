// seating.js - who sits where, for the felt on the Play and Rules pages. seating() is the same as the one in rules.py, so the
// felt can answer a click before Python has loaded. tests/test_seating.py checks that the two always agree.

/** One entry per betting spot, in playing order (seat 1 first): "you", "bot" or null (empty). */
export function seating(r) {
  const n = r.table_seats, mine = r.role === "house" ? 0 : r.hands;
  const first = mine ? Math.min(r.your_seat, n - mine + 1) - 1 : Math.floor(n / 2);
  const last = first + Math.max(mine, 1) - 1;
  const spots = Array.from({ length: n }, (_, i) => (mine && i >= first && i <= last ? "you" : null));
  const chosen = new Set((r.bot_seats || "").split(",").map((s) => Number(s) - 1));
  const away = (i) => Math.max(first - i, i - last);
  spots.map((s, i) => i).filter((i) => !spots[i])
    .sort((a, b) => chosen.has(b) - chosen.has(a) || away(a) - away(b) || a - b)
    .slice(0, r.bots).forEach((i) => { spots[i] = "bot"; });
  return spots;
}

/** The seats the bots are in, written the way the bot_seats setting wants them: "1,3,6". */
export const botSeats = (r) => seating(r).flatMap((who, i) => (who === "bot" ? [i + 1] : [])).join(",");

/** You move so that your first hand is in this seat. The bots stay put; any you land on take the seats you left,
 *  starting with `first` if that is one of them. */
export function moveYou(r, seat, first) {
  const before = seating(r);
  const your_seat = Math.max(1, Math.min(seat, r.table_seats - r.hands + 1));
  const mine = (i) => i + 1 >= your_seat && i + 1 < your_seat + r.hands;
  const left = before.flatMap((who, i) => (who === "you" && !mine(i) ? [i + 1] : [])).sort((a, b) => (b === first) - (a === first));
  const bots = before.flatMap((who, i) => (who !== "bot" ? [] : mine(i) ? [left.shift()] : [i + 1]));
  return { your_seat, bot_seats: bots.sort((a, b) => a - b).join(",") };
}

/** Someone is dragged from one seat to another: the settings that change (nothing for a bot dropped on a bot). */
export function moveSeat(r, from, to) {
  const spots = seating(r), who = spots[from - 1], there = spots[to - 1];
  const first = spots.indexOf("you") + 1;
  if (who === "you") return moveYou(r, to - (from - first));           // you grabbed one of your hands: they move together
  if (there === "you") return moveYou(r, from > to ? from - r.hands + 1 : from, to);      // a bot dropped on you: you swap
  if (who !== "bot" || there === "bot") return {};
  return { bot_seats: spots.flatMap((s, i) => (i + 1 === to || (s === "bot" && i + 1 !== from) ? [i + 1] : [])).join(",") };
}

/** The next empty seat from here, going up (step 1) or down (step -1); 0 if there is none. */
export function nextFree(r, from, step) {
  const spots = seating(r);
  for (let i = from + step; i >= 1 && i <= spots.length; i += step) if (!spots[i - 1]) return i;
  return 0;
}
