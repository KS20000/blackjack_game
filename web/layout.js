// layout.js - draws the printed table layout: the rules lettered along the felt's arcs, as on a real table.
// Changing a rule reprints only the lines it changes.
//
// Two layouts share one look: the lobby PREVIEW (deep arcs and the betting circles, like the whole felt seen from
// above) and the TABLE (flatter arcs, so the lettering stays large without pushing the cards down). On a phone both
// crop to the middle of the felt and drop the small print, so every printed line stays readable.

const NS = "http://www.w3.org/2000/svg";
const CX = 500;
const phone = window.matchMedia("(max-width: 600px)");

// Each printed line: [y of the arc's lowest point, half its width, class]. Arcs share a centre above the felt.
const GEOMETRY = {
  preview: {
    cy: -620,
    lines: [[140, 380, "print-1"], [198, 371, "print-2"], [264, 360, "print-3"], [330, 416, "print-4"], [358, 429, "print-4"]],
    rules: [[230, 359], [298, 359]],
    viewBox: "0 0 1000 560", phoneViewBox: "200 40 600 470",
  },
  table: {
    cy: -1500,
    lines: [[64, 420, "print-1"], [114, 400, "print-2"], [170, 380, "print-3"]],
    rules: [[138, 395], [190, 385]],
    viewBox: "0 -34 1000 232", phoneViewBox: "170 -34 660 232",
  },
};

/** The words printed on the felt for these rules: [payout, dealer line, insurance band, small print, small print]. */
export function feltLines(r) {
  const payout = r.blackjack_payout.replace(":", " to ");
  const dealer = r.role === "house" && !r.house_must_follow_rules
    ? "The dealer plays as the house decides"
    : r.dealer_hits_soft_17 ? "Dealer must hit soft 17" : "Dealer must draw to 16 and stand on all 17s";
  const insurance = r.insurance ? "Insurance pays 2 to 1" : "No insurance";
  const small = [
    `${r.decks} ${r.decks === 1 ? "deck" : "decks"}`,
    r.dealer_peeks && "dealer peeks",
    r.surrender === "late" ? "late surrender" : r.surrender === "not-ace" && "surrender",
    r.double_on === "any" ? "double any two" : `double ${r.double_on}`,
    r.double_after_split && "double after split",
    r.max_splits === 0 ? "no splitting" : `split ${r.max_splits === 1 ? "once" : `to ${r.max_splits + 1} hands`}`,
    r.dealer_22_pushes && "dealer 22 pushes",
    r.five_card_charlie && "five-card Charlie",
    `bets $${r.min_bet.toLocaleString("en-US")}–$${r.max_bet.toLocaleString("en-US")}`,
  ].filter(Boolean);
  const half = Math.ceil(small.length / 2);
  return [`Blackjack pays ${payout}`, dealer, insurance, small.slice(0, half).join(" · "), small.slice(half).join(" · ")];
}

/** The rules in force as short lines: the three printed on the felt, then the small print. Used by the table and the simulator. */
export function ruleItems(r) {
  const money = (x) => `$${x.toLocaleString("en-US")}`;
  const items = feltLines(r).slice(0, 3);
  items.push(`${r.decks} ${r.decks === 1 ? "deck" : "decks"}, reshuffled at ${r.shuffle_every_hand ? "every round" : `${r.penetration}%`}`);
  items.push({ none: "No surrender", late: "Late surrender allowed", "not-ace": "Surrender allowed, except against an ace" }[r.surrender]);
  items.push(r.double_on === "any" ? "Double on any two cards" : `Double on ${r.double_on} only`);
  items.push(r.max_splits ? `Split up to ${r.max_splits} time${r.max_splits > 1 ? "s" : ""}${r.double_after_split ? ", double after split" : ""}` : "No splitting");
  items.push(r.dealer_peeks ? "Dealer peeks for blackjack" : "Dealer's second card comes after you play");
  if (!r.dealer_peeks) items.push(r.dealer_bj_takes === "all" ? "Dealer blackjack takes doubles and splits too" : "Dealer blackjack takes only your original bet");
  if (r.dealer_22_pushes) items.push("Dealer 22 pushes");
  if (r.five_card_charlie) items.push("Five-card Charlie wins");
  items.push(`Bets ${money(r.min_bet)} to ${money(r.max_bet)}`);
  return items;
}

function arcPath(cy, yMid, halfWidth) {
  const r = yMid - cy;
  const y = cy + Math.sqrt(r * r - halfWidth * halfWidth);
  return `M ${CX - halfWidth} ${y.toFixed(1)} A ${r} ${r} 0 0 0 ${CX + halfWidth} ${y.toFixed(1)}`;
}

function el(name, attrs = {}, text) {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text != null) node.textContent = text;
  return node;
}

const drawn = new Map();          // svg -> its last arguments, to redraw when the screen crosses the phone width
phone.addEventListener("change", () => drawn.forEach((args, svg) => drawLayout(svg, ...args)));

/**
 * Draw (or update) a layout into an <svg>. options.kind is "preview" (default) or "table";
 * options.seats: [{label, kind: "you"|"bot"|"open"}] draws betting circles (preview only).
 */
export function drawLayout(svg, rules, options = {}) {
  drawn.set(svg, [rules, options]);
  const g = GEOMETRY[options.kind || "preview"];
  const id = svg.id;
  const lines = feltLines(rules);
  if (phone.matches) lines[1] = lines[1].replace("must draw to 16 and stand", "stands");   // the full line does not fit
  svg.setAttribute("viewBox", phone.matches ? g.phoneViewBox : g.viewBox);
  svg.classList.toggle("layout--phone", phone.matches);
  if (!svg.dataset.built) {
    for (const [y, w] of g.rules) svg.append(el("path", { d: arcPath(g.cy, y, w), class: "rule-line" }));
    g.lines.forEach(([y, w, cls], i) => {
      svg.append(el("path", { id: `${id}-arc${i}`, d: arcPath(g.cy, y, w), fill: "none" }));
      const text = el("text", { class: `print ${cls}` });
      text.append(el("textPath", { href: `#${id}-arc${i}`, startOffset: "50%", "text-anchor": "middle" }));
      svg.append(text);
    });
    svg.append(el("g", { class: "spots" }));
    svg.dataset.built = "1";
  }
  svg.querySelectorAll("textPath").forEach((tp, i) => {
    if (tp.textContent === lines[i]) return;
    tp.textContent = lines[i];
    const text = tp.parentNode;
    if (svg.dataset.printed) {                    // reprint: replay the ink animation on this line only
      text.classList.remove("reprint");
      void text.getBBox();
      text.classList.add("reprint");
    }
  });
  svg.dataset.printed = "1";

  const spots = svg.querySelector(".spots");
  spots.replaceChildren();
  if (options.seats) {
    const n = options.seats.length, r = 1090;
    const spread = phone.matches ? Math.min(13, 3 + n * 2) : Math.min(23, 6 + n * 3.2);
    options.seats.forEach((seat, i) => {
      const angle = n === 1 ? 0 : -spread + (2 * spread * i) / (n - 1);
      const a = (angle * Math.PI) / 180;
      const x = CX - r * Math.sin(a), y = g.cy + r * Math.cos(a);
      const spot = el("g", { class: `spot spot--${seat.kind}`, transform: `translate(${x.toFixed(1)} ${y.toFixed(1)})` });
      spot.append(el("circle", { r: phone.matches ? 34 : 38 }), el("text", { y: 6, "text-anchor": "middle" }, seat.label));
      spots.append(spot);
    });
  }
}

/** Seat labels for the lobby preview, in the order players sit (bots on both sides, like the real game). */
export function previewSeats(r) {
  const seats = [];
  const yours = r.role === "house" ? 0 : r.hands;
  const left = Math.floor(r.bots / 2);
  for (let i = 0; i < r.table_seats; i++) {
    if (i < left) seats.push({ label: "Bot", kind: "bot" });
    else if (i < left + yours) seats.push({ label: yours > 1 ? `You ${i - left + 1}` : "You", kind: "you" });
    else if (i < r.bots + yours) seats.push({ label: "Bot", kind: "bot" });
    else seats.push({ label: "", kind: "open" });
  }
  return seats;
}
