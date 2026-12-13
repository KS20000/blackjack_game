// lobby.js - what you set before a game: the Play page (your seat, Play now) and the Rules page (the ready-made rules, then
// every rule). Every control is one rule from rules.py; the felt on both pages reprints as they change.

import { engine } from "./engine.js";
import { drawLayout, previewSeats } from "./layout.js";
import { seating, botSeats, moveYou, moveSeat, nextFree } from "./seating.js";
import { makeDraggable } from "./drag.js";
import { cardEl, money } from "./cards.js";

// Friendlier names for the sheet; the rule's own description from rules.py is shown under each one.
const LABELS = {
  role: "You play as", decks: "Decks in the shoe", penetration: "Deal before reshuffling (%)",
  shuffle_every_hand: "Shuffle every round", table_seats: "Seats at the table", your_seat: "Your seat", bots: "AI players",
  hands: "Hands you play", dealer_hits_soft_17: "Dealer hits soft 17", dealer_peeks: "Dealer peeks for blackjack",
  dealer_bj_takes: "Dealer blackjack takes",
  dealer_22_pushes: "Dealer 22 pushes", house_must_follow_rules: "House follows dealer rules",
  blackjack_payout: "Blackjack pays", insurance: "Offer insurance", five_card_charlie: "Five-card Charlie",
  surrender: "Surrender", double_on: "Double down on", double_after_split: "Double after split",
  max_splits: "Splits allowed", split_by: "Split pairs by", resplit_aces: "Re-split aces",
  hit_split_aces: "Hit split aces", starting_bankroll: "Starting bankroll ($)", flat_bet: "Simulator flat bet ($)",
  min_bet: "Table minimum ($)", max_bet: "Table maximum ($)",
};
const CLICK = matchMedia("(pointer: coarse)").matches ? "Tap" : "Click";
// Hints that differ from rules.py's, which talk about CLI commands.
const HINTS = {
  role: "Play against the dealer, or be the dealer against AI players (needs at least 1 AI player and a $5,000 bankroll).",
  starting_bankroll: "Your money at the start of a game, and in the simulator.",
  flat_bet: "The bet per hand the simulator uses. At the table you choose each bet.",
  hands: "Each hand has its own bet, side by side.",
  your_seat: `Or ${CLICK.toLowerCase()} a spot on the table. Seat 1, on the right, plays first.`,
  surrender: "Give up a hand on your first decision and get half your bet back. Late: a dealer blackjack still takes it all.",
  dealer_peeks: "On: the dealer checks a hidden second card for blackjack before you play. Off: that card is dealt after you play.",
  dealer_bj_takes: "When the dealer does not peek: only your first bet (plus any hands that bust), or your doubles and splits too.",
  // These would only repeat their label:
  decks: "", penetration: "", shuffle_every_hand: "", blackjack_payout: "", double_on: "Hard totals only, when limited.",
  double_after_split: "", resplit_aces: "", min_bet: "", max_bet: "",
};
const CHOICE_LABELS = { player: "Player", house: "House", none: "None", late: "Late", "not-ace": "Not vs ace", original: "First bet", all: "All bets", any: "Any two", rank: "Rank", value: "Value" };
const STYLE_NOTES = {
  singapore: "The dealer\u2019s second card comes last. Surrender is allowed, except against an ace.",
  american: "The dealer checks for blackjack before you play, and hits soft 17.",
  european: "The dealer\u2019s second card comes last, and a dealer blackjack takes doubles and splits too.",
};
/** A rule's name and a value as the sheet words them (the simulator lists what changed between runs). */
export const ruleLabel = (name) => (LABELS[name] || name).replace(/ \(.*\)$/, "");
export const valueLabel = (v) => (v === true ? "on" : v === false ? "off" : typeof v === "number" ? v.toLocaleString("en-US") : CHOICE_LABELS[v] || v);
const titleCase = (s) => s.toLowerCase().replace(/(^|\s)\S/g, (m) => m.toUpperCase());

/** The engine's /set messages mention CLI commands and rule ids: say the same thing in the sheet's words. */
function readable(message) {
  let text = message.replace(/^\w+: (Rejected: )?/, "").replace(/\s*\(try \/set[^)]*\)/g, "");
  for (const [name, label] of Object.entries(LABELS)) {
    text = text.replaceAll(name, `"${label.replace(/ \(.*\)$/, "")}"`);
  }
  return text.replace(/^./, (c) => c.toUpperCase());
}

// Your setup is kept in this browser, so it is still there after a refresh. Nothing is sent anywhere.
const SAVED = "blackjack-setup";

/** The saved setup as {base, changes}, without anything today's rules would not accept. */
function loadSetup(rules) {
  let saved;
  try { saved = JSON.parse(localStorage.getItem(SAVED)); } catch { /* storage is blocked, or not ours */ }
  const changes = {};
  for (const { name, type, allowed } of rules) {
    const v = saved?.changes?.[name];
    if (type === "bool" ? typeof v === "boolean" : type === "int" ? Number.isInteger(v) && v >= allowed[0] && v <= allowed[1] : allowed.includes(v)) changes[name] = v;
  }
  if (/^[1-7](,[1-7])*$/.test(saved?.changes?.bot_seats)) changes.bot_seats = saved.changes.bot_seats;
  return { base: saved?.base, changes };
}

export function createLobby({ rules, styles, ready, onStart }) {
  const fields = document.getElementById("rules-fields");
  const form = document.getElementById("rules-form");
  const error = document.getElementById("rules-error");
  const seat = document.getElementById("take-seat");
  const playNow = document.getElementById("play-now");
  const fewer = document.getElementById("bots-fewer"), more = document.getElementById("bots-more");
  const felts = ["play-layout", "preview-layout"].map((id) => document.getElementById(id));
  const defaults = Object.fromEntries(rules.map((r) => [r.name, r.default]));
  defaults.bot_seats = "";                           // where the bots sit: set on the felt, so it has no row on the Rules page
  const saved = loadSetup(rules);
  const values = { ...defaults, ...saved.changes };
  const startFrom = styles.find((s) => s.name === saved.base) || styles[0];
  let baseName = startFrom.name;
  let base = { ...defaults, ...startFrom.values };      // the style you picked: a dot marks every rule you changed from it
  let effective = { ...values };
  let checkId = 0;
  const maxBots = rules.find((r) => r.name === "bots").allowed[1];
  let engineUp = false, starting = false, playing = false;

  // ----- build the sheet, one chapter per rule group -----
  const groups = [...new Set(rules.map((r) => r.group))];
  for (const group of groups) {
    const chapter = document.createElement("fieldset");
    chapter.className = "chapter";
    const legend = document.createElement("legend");
    legend.textContent = titleCase(group);
    chapter.append(legend);
    for (const rule of rules.filter((r) => r.group === group)) chapter.append(field(rule));
    fields.append(chapter);
  }

  // ----- the ready-made rules (Singapore, American, European): each set has the rules a casino decides, and leaves seats, bots and money alone -----
  for (const style of styles) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    Object.assign(input, { type: "radio", name: "table-style", value: style.name });
    input.addEventListener("change", () => pickStyle(style));
    label.append(input, document.createTextNode(titleCase(style.name)));
    document.getElementById("style-options").append(label);
  }

  function pickStyle(style) {
    baseName = style.name;
    base = { ...defaults, ...style.values };
    Object.assign(values, style.values);
    check();
  }

  /** Select the style the rules match. If they match none, say which one they started from. */
  function showStyle() {
    const match = styles.find((s) => Object.entries(s.values).every(([k, v]) => values[k] === v));
    if (match && match.name !== baseName) { baseName = match.name; base = { ...defaults, ...match.values }; }
    document.querySelectorAll('[name="table-style"]').forEach((i) => { i.checked = i.value === match?.name; });
    document.getElementById("style-note").textContent = match ? STYLE_NOTES[match.name]
      : `Custom: ${titleCase(baseName)} rules with your own changes.`;
  }

  /** Make every control show the current values, and mark the rules that differ from the style. */
  function showValues() {
    for (const rule of rules) {
      const row = fields.querySelector(`[data-rule="${rule.name}"]`);
      if (rule.type === "choice") row.querySelectorAll("input").forEach((i) => { i.checked = i.value === values[rule.name]; });
      else if (rule.type === "bool") row.querySelector("input").checked = values[rule.name];
      else if (document.activeElement !== row.querySelector("input")) row.querySelector("input").value = values[rule.name];
      row.classList.toggle("changed", values[rule.name] !== base[rule.name]);
    }
  }

  function field(rule) {
    const row = document.createElement("div");
    row.className = `field field--${rule.type}`;
    row.dataset.rule = rule.name;
    const id = `rule-${rule.name}`;
    const hint = document.createElement("p");
    hint.className = "hint";
    hint.id = `${id}-hint`;
    hint.textContent = HINTS[rule.name] ?? rule.desc;

    if (rule.type === "choice") {
      const group = document.createElement("fieldset");
      group.className = "segmented";
      group.setAttribute("aria-describedby", hint.id);
      const legend = document.createElement("legend");
      legend.textContent = LABELS[rule.name] || rule.name;
      group.append(legend);
      const options = document.createElement("div");
      options.className = "segments";
      for (const value of rule.allowed) {
        const label = document.createElement("label");
        const input = document.createElement("input");
        Object.assign(input, { type: "radio", name: rule.name, value, checked: value === rule.default });
        input.addEventListener("change", () => update(rule.name, value));
        label.append(input, document.createTextNode(CHOICE_LABELS[value] || value));
        options.append(label);
      }
      group.append(options);
      row.append(group);
      if (hint.textContent) row.append(hint); else group.removeAttribute("aria-describedby");
      return row;
    }

    const label = document.createElement("label");
    label.htmlFor = id;
    label.textContent = LABELS[rule.name] || rule.name;
    const input = document.createElement("input");
    input.id = id;
    input.name = rule.name;
    if (hint.textContent) input.setAttribute("aria-describedby", hint.id);
    if (rule.type === "bool") {
      Object.assign(input, { type: "checkbox", checked: rule.default });
      input.setAttribute("role", "switch");
      input.className = "switch";
      input.addEventListener("change", () => update(rule.name, input.checked));
      row.append(input, label);
    } else {
      const [min, max] = rule.allowed;
      Object.assign(input, { type: "number", min, max, step: 1, value: rule.default, inputMode: "numeric", required: true });
      input.addEventListener("input", () => {
        const n = Number(input.value);
        if (input.value !== "" && Number.isInteger(n)) update(rule.name, n);
      });
      input.addEventListener("blur", () => { if (input.value === "") input.value = values[rule.name]; });
      row.append(label, input);
    }
    if (hint.textContent) row.append(hint);
    return row;
  }

  // ----- every change is checked by the engine's own /set rules -----
  function changes() {
    return Object.fromEntries(Object.entries(values).filter(([k, v]) => v !== defaults[k]));
  }

  function save() {
    try { localStorage.setItem(SAVED, JSON.stringify({ base: baseName, changes: changes() })); } catch { /* storage is blocked: play on */ }
  }

  function reset() {
    Object.assign(values, defaults);
    return check();
  }

  function update(name, value) {
    values[name] = value;
    if (name === "hands" || name === "table_seats") values.your_seat = Math.max(1, Math.min(values.your_seat, values.table_seats - values.hands + 1));
    if (["bots", "hands", "table_seats", "your_seat"].includes(name) && values.bot_seats) values.bot_seats = botSeats(values);
    return check();
  }

  // ----- who sits where, set on the felt -----
  /** Show new seats at once: the engine's check may still be waiting for Python to load. */
  function seatChange(change) {
    Object.assign(values, change);
    const { your_seat, bots, bot_seats } = values;
    effective = { ...effective, your_seat, bots, bot_seats };
    render();
    if (!error.textContent) save();
    check();
  }

  const sitAt = (seatNumber) => seatChange(moveYou(effective, seatNumber));

  /** An arrow key on a taken seat: you move one along, a bot moves to the next empty seat. The keyboard focus goes along. */
  function nudge(svg, from, step) {
    const you = seating(effective)[from - 1] === "you";
    const to = you ? from + step : nextFree(effective, from, step);
    if (to < 1 || to > effective.table_seats) return;
    const change = moveSeat(effective, from, to);
    if (you && change.your_seat === effective.your_seat) return;
    seatChange(change);
    svg.querySelectorAll(".spot")[to - 1].focus({ preventScroll: true });
  }

  /** The most bots that fit, and the fewest: the house needs someone to play against. */
  function botLimits(r) {
    const house = r.role === "house";
    return [house ? 1 : 0, Math.min(maxBots, r.table_seats - (house ? 0 : r.hands))];
  }

  /** The Play page's - and +: the others stay where they are. */
  function changeBots(step) {
    const [min, max] = botLimits(effective);
    const bots = Math.max(min, Math.min(max, effective.bots + step));
    if (bots === effective.bots) return;
    const bot_seats = botSeats({ ...effective, bots, bot_seats: botSeats(effective) });
    seatChange({ bots, bot_seats });
  }

  async function check() {
    showStyle();
    showValues();
    const id = ++checkId;
    const res = await engine("check_rules", { changes: changes() });
    if (id !== checkId) return;                      // a newer change is already being checked
    if (res.ok) {
      effective = res.rules;
      error.textContent = "";
      save();
      render();
    } else {
      error.textContent = readable(res.error);
    }
    seat.disabled = playNow.disabled = !res.ok;
    document.getElementById("play-now-error").textContent = res.ok ? "" : "Some of your rules clash. Fix them on the Rules page.";
    return res.ok;
  }

  function render() {
    const house = effective.role === "house";
    for (const svg of felts) {
      const onNudge = svg === felts[0] ? (from, step) => nudge(svg, from, step) : null;       // bots are moved on the Play page
      drawLayout(svg, effective, { seats: previewSeats(effective, !!onNudge), onPick: house ? null : sitAt, onNudge });
    }
    document.getElementById("seat-hint").textContent = [house ? "" : `${CLICK} a seat to sit there.`, effective.bots ? "Drag bots to move them." : ""].filter(Boolean).join(" ");
    const [min, max] = botLimits(effective);
    document.getElementById("bots-count").textContent = effective.bots;
    fewer.disabled = effective.bots <= min;
    more.disabled = effective.bots >= max;
    if (!starting) {
      playNow.textContent = house ? "Run the house" : "Play now";
      seat.textContent = playing ? "Start a new game" : "Play with these rules";
    }
    document.getElementById("rules-live").hidden = !playing;
    // the Play page's words follow the rules too
    const style = styles.find((s) => Object.entries(s.values).every(([k, v]) => effective[k] === v));
    document.getElementById("home-style").textContent = `${style ? `${titleCase(style.name)} rules` : "Your own rules"}, ${money(effective.starting_bankroll)} to start.`;
    document.getElementById("how-pays").textContent = effective.blackjack_payout.replace(":", " to ");
    document.getElementById("how-dealer").textContent = house && !effective.house_must_follow_rules
      ? "You are the dealer, so you decide when to stop." : "Then the dealer draws to at least 17.";
    document.querySelector('[data-move="split"]').hidden = effective.max_splits === 0;
    document.querySelector('[data-move="surrender"]').hidden = effective.surrender === "none";
  }

  /** Start a game. The buttons work while Python is still loading: the game then starts as soon as it can. */
  async function start(button, view) {
    if (starting) return;
    starting = true;
    if (!engineUp) button.textContent = "Starting when loaded\u2026";
    try {
      await ready;
      await check();                                 // the engine may not have checked the last change yet
      if (!error.textContent && !document.getElementById(view).hidden) await onStart(changes(), effective);
    } catch { /* the message at the top of the page says why Python could not load */ }
    starting = false;
    render();
  }

  document.getElementById("rules-reset").addEventListener("click", reset);

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!seat.disabled) start(seat, "view-rules");
  });
  playNow.addEventListener("click", () => start(playNow, "view-play"));
  fewer.addEventListener("click", () => changeBots(-1));
  more.addEventListener("click", () => changeBots(1));
  makeDraggable(felts[0], (from, to) => seatChange(moveSeat(effective, from, to)));

  document.getElementById("how-cards").append(cardEl({ rank: "A", suit: "♠" }), cardEl({ rank: "K", suit: "♥" }));
  showStyle();
  showValues();
  render();
  if (Object.keys(saved.changes).length) check().then((ok) => { if (ok === false) reset(); }, () => {});   // rules that no longer go together
  ready.then(() => { engineUp = true; }, () => {});
  return {
    get rules() { return effective; }, get changes() { return changes(); },
    setPlaying(on) { playing = on; render(); },      // a game is running: the Rules page says when changes count
  };
}
