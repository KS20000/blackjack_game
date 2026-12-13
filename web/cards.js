// cards.js - draws playing cards and chips as HTML, with text for screen readers.

const SUIT = { "♠": ["s", "spades"], "♥": ["h", "hearts"], "♦": ["d", "diamonds"], "♣": ["c", "clubs"] };
const RANK_NAME = { A: "Ace", J: "Jack", Q: "Queen", K: "King" };

export const cardName = (c) => c.rank ? `${RANK_NAME[c.rank] || c.rank} of ${SUIT[c.suit][1]}` : "face-down card";

function suitIcon(suit, cls) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", cls);
  svg.setAttribute("aria-hidden", "true");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", `#suit-${SUIT[suit][0]}`);
  svg.append(use);
  return svg;
}

/** A card written inline in text: its rank and a drawn suit, read aloud as "Ace of spades". */
export function inlineCard(rank, suit) {
  const span = document.createElement("span");
  span.className = `inline-card${suit === "♥" || suit === "♦" ? " inline-card--red" : ""}`;
  span.setAttribute("role", "img");
  span.setAttribute("aria-label", cardName({ rank, suit }));
  span.append(rank, suitIcon(suit, "pip"));
  return span;
}

/** One card. `fresh` plays the deal animation (only for cards that were not on the table a moment ago). */
export function cardEl(c, fresh = false) {
  const card = document.createElement("div");
  card.setAttribute("role", "listitem");
  card.setAttribute("aria-label", cardName(c));
  if (!c.rank) {
    card.className = "card card--back";
  } else {
    const red = c.suit === "♥" || c.suit === "♦";
    card.className = `card ${red ? "card--red" : ""}`;
    for (const pos of ["tl", "br"]) {
      const corner = document.createElement("span");
      corner.className = `corner corner--${pos}`;
      corner.append(c.rank, suitIcon(c.suit, "pip"));
      card.append(corner);
    }
    const face = document.createElement("span");
    face.className = "face";
    if ("JQK".includes(c.rank)) {
      face.classList.add("face--court");
      face.append(c.rank);
    }
    face.append(suitIcon(c.suit, "face-suit"));
    card.append(face);
  }
  if (fresh) card.classList.add("dealt");
  return card;
}

const CHIPS = [[5000, "chip--5000"], [1000, "chip--1000"], [500, "chip--500"], [100, "chip--100"], [25, "chip--25"], [5, "chip--5"], [1, "chip--1"]];

/** The chip colours a bet is made of (largest first, at most `max` chips), for drawing a small stack. */
export function chipStack(amount, max = 5) {
  const out = [];
  let left = Math.round(amount);
  for (const [value, cls] of CHIPS) {
    while (left >= value && out.length < max) { out.push(cls); left -= value; }
  }
  return out;
}

/** An amount as chips, largest first: 135 is [100, 25, 5, 5]. */
export function breakIntoChips(amount) {
  const out = [];
  for (const [value] of CHIPS) for (; amount >= value; amount -= value) out.push(value);
  return out;
}

/** The chip values offered as bet buttons at a table with these limits. */
export const chipValues = (min, max) => CHIPS.map(([v]) => v).filter((v) => v <= max && v >= Math.min(min, 5)).reverse();

export const chipClass = (v) => CHIPS.find(([value]) => value === v)[1];

export const money = (x, cents = false) =>
  `${x < 0 ? "−" : ""}$${Math.abs(x).toLocaleString("en-US", { minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: cents ? 2 : 0 })}`;

export const signed = (x) => (x > 0 ? "+" : x < 0 ? "−" : "±") + money(Math.abs(x), x % 1 !== 0);
