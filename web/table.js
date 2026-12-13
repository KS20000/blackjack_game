// table.js - the table you play at. Draws whatever state web_api.py sends and turns clicks and keys into answers.

import { engine } from "./engine.js";
import { drawLayout, ruleItems } from "./layout.js";
import { seating } from "./seating.js";
import { cardEl, cardName, inlineCard, breakIntoChips, chipStack, chipValues, chipClass, money, signed } from "./cards.js";

const MOVES = { h: "Hit", s: "Stand", d: "Double", p: "Split", r: "Surrender" };
const $ = (id) => document.getElementById(id);

function button(text, onClick, { primary = false, key = null, cls = "", dflt = false } = {}) {
  const b = document.createElement("button");
  b.type = "button";
  b.className = `btn ${primary ? "btn--primary" : "btn--table"} ${cls}`.trim();
  b.append(text);
  if (dflt) b.dataset.default = "";              // gets the focus, but looks like the others
  if (key) {
    const k = document.createElement("kbd");
    k.textContent = key[0].toUpperCase() + key.slice(1);
    k.setAttribute("aria-hidden", "true");
    b.append(k);
    b.dataset.key = key;
    b.setAttribute("aria-keyshortcuts", key.toUpperCase());
  }
  b.addEventListener("click", onClick);
  return b;
}

export function createTable({ onLeave, onBank }) {
  let state = null, rules = null, busy = false;
  let seen = new Map();          // cards already on the table, so only new ones play the deal animation
  let betAmount = 0;
  let placed = [];               // the chips in your circle while you bet, in the order they landed

  // The chips and the moves sit on the felt. On a phone they are a bar under it that stays at the bottom of the screen.
  const phone = window.matchMedia("(max-width: 600px)");
  const placeControls = () => (phone.matches ? document.querySelector(".table-main") : document.querySelector(".felt--table")).append($("controls"));
  phone.addEventListener("change", placeControls);
  placeControls();

  // On a big monitor the cards, chips and seats grow with the window (style.css uses --grow): 1 up to a laptop, 1.75 at most.
  // 520 is the height of everything that does not grow, 364 that of the dealer's and the players' cards.
  let bigScreen = false;
  function fitScreen() {
    const grow = window.innerWidth <= 1440 ? 1 : Math.max(1, Math.min(window.innerWidth / 1440, (window.innerHeight - 520) / 364, 1.75));
    $("view-table").style.setProperty("--grow", grow.toFixed(3));
    bigScreen = grow >= 1.2;
    if (state) fitSeats();
  }

  /** Full tables share one row in equal places, and stack split hands. On a big monitor every wide table does, at full card size,
   *  and so does any table where split hands would spill onto a third row (a second is fine). */
  function fitSeats() {
    const { classList, children } = $("seats"), wide = rules.table_seats >= 6;
    const full = state.seats.length >= 6 || (wide && bigScreen);
    classList.remove("seats--tight");
    classList.toggle("seats--full", full);
    classList.toggle("seats--wide", wide);                       // the row reaches the felt's edges, where the curve is steeper
    const rows = new Set([...children].filter((seat) => seat.offsetParent).map((seat) => seat.offsetTop)).size;
    if (!full && rows > 2) classList.add("seats--full", "seats--tight");
  }
  window.addEventListener("resize", fitScreen);
  fitScreen();

  async function send(value) {
    if (busy) return;
    busy = true;
    $("controls").setAttribute("aria-busy", "true");
    $("control-row").querySelectorAll("button, input").forEach((b) => (b.disabled = true));
    try {
      show(await engine("answer", { value: String(value) }));
    } catch (err) {
      $("play-error").textContent = err.message;
    } finally {
      busy = false;
      $("controls").removeAttribute("aria-busy");
    }
  }

  // ----- drawing -----
  function cardsInto(container, key, cards) {
    // Cards on show between rounds belong to the round that just ended (the engine has already started the next).
    const k = `${["bet", "deal"].includes(state.question.kind) ? state.round - 1 : state.round}/${key}`;
    const before = seen.get(k) || 0;
    container.replaceChildren(...cards.map((c, i) => cardEl(c, i >= before)));
    seen.set(k, cards.length);
  }

  function handLabel(h) {
    if (h.blackjack) return "Blackjack";
    if (h.surrendered) return "Surrendered";
    if (h.bust) return `Bust, ${h.total}`;
    return h.soft ? `Soft ${h.total}` : String(h.total);
  }

  function results(seatName) {
    const last = state.last_round;
    return last ? last.results.filter((r) => r.seat === seatName) : [];
  }

  function drawSeats() {
    const seats = $("seats");
    seats.replaceChildren();
    const people = [...state.seats];                             // in playing order, so they fill the taken spots one by one
    const spots = seating(rules).map((who) => (who ? people.shift() : null));
    const q = state.question;
    const bettingSeat = q.kind === "bet" ? state.seats.filter((s) => s.human)[q.hand - 1] : null;
    spots.forEach((seat, index) => {
      if (!seat) { seats.append(emptySpot(index + 1)); return; }
      const col = document.createElement("div");
      col.className = `seat ${seat.human ? "seat--you" : "seat--bot"}`;
      col.style.setProperty("--lift", lift(index, spots.length));       // outer seats sit higher, along the felt's curve (style.css puts seat 1 on the right)
      col.setAttribute("role", "listitem");
      const name = document.createElement("h3");
      name.className = "spot-label";
      name.textContent = seat.name;
      const handsRow = document.createElement("div");
      handsRow.className = "hands";
      col.append(name, handsRow);
      const res = results(seat.name);
      seat.hands.forEach((h, i) => {
        const hand = document.createElement("div");
        hand.className = `hand${h.active ? " hand--active" : ""}`;
        if (h.active) hand.setAttribute("aria-current", "true");
        const cards = document.createElement("div");
        cards.className = "cards";
        cards.setAttribute("role", "list");
        cards.setAttribute("aria-label", `${seat.name}${seat.hands.length > 1 ? `, hand ${i + 1}` : ""}: ${h.cards.map(cardName).join(", ")}`);
        cardsInto(cards, `${seat.name}/${i}`, h.cards);
        const meta = document.createElement("p");
        meta.className = "hand-meta";
        const total = document.createElement("span");
        total.className = "total";
        total.textContent = handLabel(h);
        const bet = document.createElement("span");
        bet.className = "bet";
        bet.textContent = `bet ${money(h.bet)}`;
        meta.append(total, bet);
        hand.append(cards, meta);
        const r = res.find((x) => x.hand === i);
        if (r) hand.append(resultTag(r));
        handsRow.append(hand);
      });
      const ins = res.find((x) => x.insurance);
      if (ins) col.append(resultTag(ins));
      col.append(seat === bettingSeat ? myBetSpot(seat) : betSpot(seat));
      seats.append(col);
    });
    fitSeats();
    // On a narrow screen the seats scroll sideways: keep the hand being played, or the seat you are betting on, in view.
    const active = seats.querySelector(".hand--active") || $("my-bet")?.closest(".seat") || seats.querySelector(".seat--you");
    if (active && seats.scrollWidth > seats.clientWidth) {
      seats.scrollTo({ left: active.offsetLeft - (seats.clientWidth - active.offsetWidth) / 2, behavior: "smooth" });
    }
  }

  /** How far up the felt's curve a spot sits: 0 in the middle, 1 at either end. */
  const lift = (index, n) => (n > 1 ? ((2 * index) / (n - 1) - 1) ** 2 : 0).toFixed(2);

  /** A spot nobody took, so everyone else is where you put them. Only drawn where there is room (style.css). */
  function emptySpot(number) {
    const col = document.createElement("div");
    col.className = "seat seat--empty";
    col.style.setProperty("--lift", lift(number - 1, rules.table_seats));
    col.setAttribute("aria-hidden", "true");
    const [label, hands, spot] = ["spot-label", "hands", "bet-spot"].map((name) => {
      const part = document.createElement("div");
      part.className = name;
      return part;
    });
    label.textContent = "\u00a0";                                // keeps the circle level with the others
    spot.textContent = number;
    col.append(label, hands, spot);
    return col;
  }

  /** The printed betting circle under a seat, holding its chips (the same circles the lobby felt shows). */
  function betSpot(seat) {
    const spot = document.createElement("div");
    spot.className = "bet-spot";
    spot.setAttribute("aria-hidden", "true");
    const betting = state.question.kind === "bet" && seat.human;        // your cards on show are last round's; the circle holds the next bet
    const staked = (!betting && seat.hands.reduce((a, h) => a + h.bet, 0)) || seat.bet || 0;
    const stack = document.createElement("span");
    stack.className = "stack";
    chipStack(staked, 3).forEach((c) => { const chip = document.createElement("i"); chip.className = `chip ${c}`; stack.append(chip); });
    spot.append(stack);
    return spot;
  }

  /** Your circle while you bet: chips land here, and a click takes the last one back. drawMyBet() fills it. */
  function myBetSpot(seat) {
    const spot = document.createElement("button");
    spot.type = "button";
    spot.id = "my-bet";
    spot.className = "bet-spot bet-spot--live";
    spot.dataset.seat = seat.name;
    return spot;
  }

  function setBet(amount, chips = breakIntoChips(amount)) {
    betAmount = amount;
    placed = chips;
    $("bet-amount").value = amount;
    drawMyBet();
  }

  function drawMyBet(landing = false) {
    const spot = $("my-bet");
    const pile = document.createElement("span");
    pile.className = "pile";
    placed.slice(-8).forEach((v, i, all) => {
      const chip = document.createElement("i");
      chip.className = `chip ${chipClass(v)}${landing && i === all.length - 1 ? " chip--landing" : ""}`;
      chip.style.setProperty("--i", i);
      if (i === all.length - 1) chip.textContent = v.toLocaleString("en-US");
      pile.append(chip);
    });
    const amount = document.createElement("span");
    amount.className = "spot-amount";
    amount.textContent = money(betAmount);
    spot.replaceChildren(pile, amount);
    const bet = `${spot.dataset.seat === "You" ? "Your bet" : `${spot.dataset.seat}, bet`}: ${money(betAmount)}`;
    spot.setAttribute("aria-label", placed.length ? `${bet}. Take the last chip back` : bet);
    spot.title = placed.length ? "Take the last chip back" : "";
  }

  function resultTag(r) {
    const tag = document.createElement("p");
    tag.className = `result result--${r.word}`;
    const word = document.createElement("strong");
    word.textContent = r.insurance ? "Insurance" : { win: "Win", lose: "Lose", push: "Push" }[r.word];
    tag.append(word, ` ${signed(r.net)} `);
    const why = document.createElement("span");
    why.textContent = r.why;
    tag.append(why);
    return tag;
  }

  function drawDealer() {
    cardsInto($("dealer-cards"), "dealer", state.dealer.cards);
    $("dealer-total").textContent = state.dealer.total != null && state.dealer.cards.length ? state.dealer.total : "";
  }

  /** The engine's round text, reworded for the page. Results are left out: they are printed under each hand. */
  function tidy(line) {
    if (/^(GAME STARTED|\/rules|ROUND \d+\s+\||RESULTS$|-+$|Invalid bet\.|Not an available action\.|Type h or s\.)/.test(line)) return null;
    if (/ hand \d+: .* (WIN|LOSE|PUSH) /.test(line) || / insurance: (won|lost)$/.test(line)) return null;
    const bank = line.match(/^Bankroll: \$([\d.]+)/);
    if (bank) return `Bankroll now ${money(+bank[1], +bank[1] % 1 !== 0)}`;
    return line
      .replace(/^Dealer : (\S+)(?: \[\?\?\])?$/, "Dealer shows $1")
      .replace(/^Dealer : (.*?)\s+\(you can see the hole card\)$/, "Dealer has $1")
      .replace(/^(.+?)\s*: (.*?)\s+bet \$([\d.]+)$/, (_, who, cards, b) => `${who}: ${cards}, bet $${b}`)
      .replace(/^=> /, "Now holding ")
      .replace(/ - hand (\d+):/, ", hand $1:")
      .replace(/ -> /g, ": ")
      .replace(/^~ (.*) ~$/, "$1")
      .replace(/\$(\d+(?:\.\d+)?)/g, (_, x) => money(+x, +x % 1 !== 0));
  }

  function logItem(text) {
    const li = document.createElement("li");
    let last = 0;
    for (const m of text.matchAll(/(10|[2-9AJQK])([♠♥♦♣])/g)) {
      li.append(text.slice(last, m.index), inlineCard(m[1], m[2]));
      last = m.index + m[0].length;
    }
    li.append(text.slice(last));
    return li;
  }

  function drawLog() {
    const lines = state.last_round && ["bet", "deal", "over"].includes(state.question.kind) ? state.last_round.log : state.log;
    // The engine repeats a hand before each move ("You: 5♠ K♦ (15)"); drop it when the line above already shows it.
    const kept = lines.map(tidy).filter(Boolean).filter((line, i, all) => {
      const turn = line.match(/^([^:]+): (.+\))$/);
      return !(turn && i > 0 && all[i - 1].includes(turn[2]));
    });
    $("log").replaceChildren(...kept.map(logItem));
    $("log").scrollTop = $("log").scrollHeight;
  }

  function roundSummary() {
    const mine = (state.last_round?.results || []).filter((r) => r.human || state.house);
    if (!mine.length) return "";
    const net = state.house ? -mine.reduce((a, r) => a + r.net, 0) : mine.reduce((a, r) => a + r.net, 0);
    const verb = net > 0 ? `You won ${money(net, net % 1 !== 0)}` : net < 0 ? `You lost ${money(-net, net % 1 !== 0)}` : "You broke even";
    return `Round ${state.round - (state.question.kind === "over" ? 0 : 1)}: ${verb}${state.house ? " as the house" : ""}. `;
  }

  // ----- the controls for each kind of question -----
  function drawControls() {
    const q = state.question, row = $("control-row"), prompt = $("prompt");
    $("play-error").textContent = state.error ? (state.error === "Invalid bet." ? `Bets here are ${money(q.min)} to ${money(q.max)}.` : state.error) : "";
    row.replaceChildren();
    const summary = roundSummary();
    prompt.classList.toggle("visually-hidden", q.kind === "move");   // the gold ring already shows whose turn it is; screen readers still hear it

    if (q.kind === "bet") {
      prompt.textContent = `${summary}${q.of > 1 ? `Bet for hand ${q.hand} of ${q.of}` : "Place your bet"} (${money(q.min)} to ${money(q.max)}).`;
      betAmount = Math.min(Math.max(q.last ?? betAmount ?? q.min, q.min), q.max);
      const input = document.createElement("input");
      Object.assign(input, { type: "number", min: q.min, max: q.max, step: 1, id: "bet-amount", inputMode: "numeric" });
      const label = document.createElement("label");
      label.htmlFor = "bet-amount";
      label.className = "visually-hidden";
      label.textContent = "Bet amount in dollars";
      input.addEventListener("input", () => {          // a typed bet turns into chips too
        betAmount = Math.max(0, Math.min(Math.floor(Number(input.value)) || 0, q.max));
        placed = breakIntoChips(betAmount);
        drawMyBet();
      });
      const chips = document.createElement("div");
      chips.className = "chip-row";
      chips.setAttribute("role", "group");
      chips.setAttribute("aria-label", "Add chips to the bet");
      for (const v of chipValues(q.min, q.max)) {
        const chip = button(v.toLocaleString("en-US"), (e) => {
          const sum = betAmount + v;
          if (sum > q.max) setBet(q.max); else setBet(sum, [...placed, v]);
          drawMyBet(true);
          if (e.detail) place.focus({ preventScroll: true });       // after a mouse click, Enter deals
        }, { cls: `chip-btn ${chipClass(v)}` });
        chip.setAttribute("aria-label", `Add ${money(v)}`);
        chips.append(chip);
      }
      const clear = button("Clear", (e) => { setBet(0); if (e.detail) place.focus({ preventScroll: true }); }, { cls: "btn--quiet" });
      const place = button(q.hand < q.of ? "Place bet" : "Deal", () => {
        const n = Number(input.value);
        if (!Number.isInteger(n) || n < q.min || n > q.max) {
          $("play-error").textContent = `Bets here are ${money(q.min)} to ${money(q.max)}.`;
          input.focus();
          return;
        }
        send(n);
      }, { primary: true, key: "enter" });
      input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); place.click(); } });
      const amount = document.createElement("div");
      amount.className = "bet-amount";
      amount.append(label, "$", input);
      row.append(chips, amount, clear, place);
      $("my-bet").addEventListener("click", (e) => {
        if (!placed.length || busy) return;
        const last = placed.at(-1);
        setBet(betAmount - last, placed.slice(0, -1));
        if (e.detail) place.focus({ preventScroll: true });
      });
      setBet(betAmount);
    } else if (q.kind === "insurance") {
      prompt.textContent = `The dealer shows an Ace. Insurance costs ${money(q.cost, q.cost % 1 !== 0)}${q.all_hands ? " for all your hands" : ""} and pays 2 to 1 if the dealer has blackjack.`;
      row.append(button(`Take insurance`, () => send("y"), { key: "y" }), button("No insurance", () => send("n"), { primary: true, key: "n" }));
    } else if (q.kind === "move") {
      const active = state.seats.flatMap((s) => s.hands.map((h, i) => ({ s, h, i }))).find((x) => x.h.active);
      prompt.textContent = active
        ? `${active.s.name}${active.s.hands.length > 1 ? `, hand ${active.i + 1}` : ""}: ${handLabel(active.h)} against the dealer's ${cardName(state.dealer.cards[0])}.`
        : "Your move.";
      for (const m of q.moves) row.append(button(MOVES[m], () => send(m), { key: m, dflt: m === "s" }));   // no gold button: the table never hints at a move
    } else if (q.kind === "dealer") {
      prompt.textContent = `You are the house. Dealer has ${state.dealer.total}: hit or stand?`;
      row.append(button("Dealer hits", () => send("h"), { key: "h" }), button("Dealer stands", () => send("s"), { primary: true, key: "s" }));
    } else if (q.kind === "deal") {
      prompt.textContent = `${summary}Deal the next round when you are ready.`;
      row.append(button("Deal next round", () => send(""), { primary: true, key: "enter" }));
    } else if (q.kind === "over") {
      prompt.textContent = `${summary}Game over: ${state.house ? "the house is broke" : "you can no longer cover the minimum bet"}.`;
      row.append(button("Leave the table", () => onLeave(), { primary: true }));
    }
    const first = row.querySelector("input, .btn--primary, [data-default]");
    if (first && !row.contains(document.activeElement)) first.focus({ preventScroll: true });
  }

  /** The small print only: the first three lines are on the felt, and the limits are beside the bet. */
  function drawRules() {
    $("rule-list").replaceChildren(...ruleItems(rules).slice(3, -1).map((t) => { const li = document.createElement("li"); li.textContent = t; return li; }));
  }


  function show(next) {
    state = next;
    onBank(state.bank);
    drawDealer();
    drawSeats();
    drawLog();
    drawControls();
  }

  document.addEventListener("keydown", (e) => {
    if ($("view-table").hidden || busy || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target.matches?.("input, textarea, select")) return;
    const key = e.key === "Enter" ? "enter" : e.key.toLowerCase();
    if (key === "enter" && e.target.closest?.("button, a")) return;       // Enter presses the button you are on
    const b = $("control-row").querySelector(`[data-key="${key}"]`);
    if (b && !b.disabled) { e.preventDefault(); b.click(); }
  });

  $("end-game").addEventListener("click", () => onLeave());

  return {
    async start(changes, effective) {
      rules = effective;
      state = null;
      seen = new Map();
      betAmount = effective.min_bet;
      drawLayout($("table-layout"), rules, { kind: "table" });
      drawRules();
      $("play-error").textContent = "";
      show(await engine("new_game", { changes }));
    },
    async end() {
      try { return await engine("end_game"); } catch { return null; }
    },
  };
}
