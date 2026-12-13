// simulator.js - the Monte Carlo page. Runs web_api.simulate under the rules from the Rules page and shows each run
// next to the previous one, so a rule change shows what it did to your money and whether that beats the noise.

import { engine } from "./engine.js";
import { money } from "./cards.js";
import { ruleItems } from "./layout.js";
import { ruleLabel, valueLabel } from "./lobby.js";

const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
// Times measured on a laptop. Phones run the Python engine roughly 1.5 to 4 times slower,
// and Deep holds about 180 MB while it runs, so phones see longer estimates.
const PHONE = matchMedia("(pointer: coarse)").matches;
const PRESETS = {
  quick: { hands: 1_000, pool: 20_000, time: PHONE ? "about 10 seconds" : "a few seconds" },
  standard: { hands: 10_000, pool: 100_000, time: PHONE ? "under a minute" : "about 15 seconds" },
  deep: { hands: 10_000, pool: 1_000_000, time: PHONE ? "a few minutes on a phone" : "under a minute" },
};
const SEAT_ROUNDS = { quick: 10_000, standard: 50_000, deep: 250_000 };   // each round plays every seat at the table
const STEPS = {
  measure: "Playing real hands by basic strategy",
  flat: "Replaying them as imaginary sessions",
  spread: "Betting the same hands by the count",
  half: "Sizing bets by half Kelly",
  full: "Sizing bets by full Kelly",
};
// Fixed order; validated on the rail panel (#211913) for lightness, chroma, colour-blind separation and 3:1 contrast.
// Gold and red are left out on purpose: on this page they mean the typical session and losses.
const METHODS = [
  { key: "flat", name: "Flat bet", colour: "#338ced" },
  { key: "spread", name: "Count spread", colour: "#00a888" },
  { key: "half", name: "Half Kelly", colour: "#9887ef" },
  { key: "full", name: "Full Kelly", colour: "#e24d8b" },
];

const pct = (x, digits = 2) => `${x < 0 ? "−" : ""}${Math.abs(x * 100).toFixed(digits)}%`;
const pts = (x, digits = 2) => `${x > 0 ? "+" : x < 0 ? "−" : "±"}${(Math.abs(x) * 100).toFixed(digits)}`;
const num = (x) => x.toLocaleString("en-US");
const dollars = (x, cents = false) => money(Math.round(cents ? x * 100 : x) / (cents ? 100 : 1), cents);
const signedMoney = (x, cents = false) => (x > 0 ? "+" : x < 0 ? "−" : "±") + dollars(Math.abs(x), cents);

function h(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") node.className = v; else if (k === "text") node.textContent = v; else node.setAttribute(k, v);
  }
  node.append(...children.flat().filter((c) => c != null && c !== false));
  return node;
}
function s(tag, attrs = {}, text) {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text != null) node.textContent = text;
  return node;
}

// The published house edge of each set of table rules, measured once with far more hands than a run here (scripts/compare_styles.py).
fetch("published.json").then((r) => r.json()).then(({ styles }) => {
  const names = Object.keys(styles);
  const parts = names.flatMap((name, i) => [i ? ", " : "", h("strong", { text: `${name[0].toUpperCase()}${name.slice(1)} ${pct(styles[name].edge)}` })]);
  $("sim-published-text").append(`House edge over ${num(Math.round(styles[names[0]].hands / 1e6))} million hands each: `, ...parts, ".");
  $("sim-published").hidden = false;
}).catch(() => {});                                   // only a reference line: the page works without it

/** Round numbers for an axis from 0 to max. */
function ticks(max, count = 4) {
  const raw = max / count, mag = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((x) => x >= raw);
  return Array.from({ length: Math.floor(max / step) + 1 }, (_, i) => i * step);
}
const short = (x) => (x >= 10_000 ? `$${num(Math.round(x / 1000))}k` : dollars(x));

/** How counting compared with flat betting per hand; a gain that rounds to $0.00 is "about the same". */
export const countingGain = (gain) => Math.abs(gain) < 0.005
  ? "counting did about the same as flat betting per hand"
  : `counting ${gain > 0 ? "made" : "cost"} you ${dollars(Math.abs(gain), true)} more per hand than flat betting`;

// A far longer run of "Does your seat matter?" on the default table (scripts/compare_seats.py).
fetch("published-seats.json").then((r) => r.json()).then(({ rounds, seats, real, style }) => {
  if (real) return;                                   // the sentence below would not be true
  const edges = seats.map((x) => x.edge);
  $("seats-published").textContent = `No. Over ${num(Math.round(rounds / 1e6))} million rounds at a full ${style[0].toUpperCase()}${style.slice(1)} rules table, every seat's house edge came out between ${pct(Math.min(...edges))} and ${pct(Math.max(...edges))}: the gaps are only luck. Nobody knows which card comes next, so the players before you help as often as they hurt.`;
}).catch(() => {});

export function createSimulator({ getRules, getChanges }) {
  let prev = null, cur = null, running = false;
  const form = $("sim-form"), runButton = $("run"), seatsButton = $("seats-button");

  // ----- run size -----
  function size() {
    const choice = form.querySelector('[name="sim-size"]:checked')?.value;
    if (choice) return { ...PRESETS[choice], preset: choice };
    return { hands: Number($("sim-hands").value), pool: Number($("sim-pool").value), time: null, preset: null };
  }
  function drawSize() {
    const z = size();
    if (z.preset) { $("sim-hands").value = z.hands; $("sim-pool").value = z.pool; }
    $("sim-size").textContent = `Plays ${num(z.pool)} real hands, then replays them as sessions of ${num(z.hands)} hands${z.time ? ` · ${z.time}` : ""}`;
  }
  form.querySelectorAll('[name="sim-size"]').forEach((r) => r.addEventListener("change", drawSize));
  for (const id of ["sim-hands", "sim-pool"]) {
    $(id).addEventListener("input", () => { form.querySelectorAll('[name="sim-size"]').forEach((r) => { r.checked = false; }); drawSize(); });
  }

  // ----- the rules in force, with a gold dot on any that changed since the last run -----
  function chipTexts(r) {
    const items = ruleItems(r);
    items.push(`${dollars(r.starting_bankroll)} bankroll, ${dollars(r.flat_bet)} bets`);
    if (r.role === "house") items.unshift("You are the house");
    return items;
  }
  let showAll = false;
  function refresh() {
    const r = getRules();
    if (!r) return;
    const before = cur ? new Set(chipTexts(cur.rules)) : null;
    const phoneNow = matchMedia("(max-width: 600px)").matches;   // phones keep only changed rules and the money in view
    const texts = chipTexts(r), lead = phoneNow ? 0 : r.role === "house" ? 4 : 3;   // the lines printed on the felt come first
    let hiddenCount = 0;
    $("sim-rules").replaceChildren(...texts.map((t, i) => {
      const changed = before && !before.has(t);
      const folded = !showAll && !changed && i >= lead && i < texts.length - 1;   // the money chip always shows
      if (folded) hiddenCount++;
      return h("li", { class: `rule-chip${changed ? " rule-chip--changed" : ""}`, hidden: folded ? "" : null },
        changed ? h("span", { class: "visually-hidden", text: "Changed since the last run: " }) : null, t);
    }));
    const more = $("sim-more");
    more.hidden = !showAll && hiddenCount === 0;
    more.textContent = showAll ? "Fewer rules" : `+${hiddenCount} more rules`;
    more.setAttribute("aria-expanded", String(showAll));
  }
  $("sim-more").addEventListener("click", () => { showAll = !showAll; refresh(); });
  $("sim-help-toggle").addEventListener("click", () => {
    const open = $("sim-help").hidden;
    $("sim-help").hidden = !open;
    $("sim-help-toggle").setAttribute("aria-expanded", String(open));
    $("sim-help-toggle").textContent = open ? "Hide the explanation" : "What do these numbers mean?";
  });
  matchMedia("(max-width: 600px)").addEventListener("change", refresh);

  // ----- running -----
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (running) return;
    const z = size();
    running = true;
    runButton.disabled = seatsButton.disabled = true;
    $("sim-error").textContent = "";
    const bar = $("sim-bar"), status = $("sim-status");
    $("sim-progress").hidden = false;
    $("sim-size").hidden = true;
    bar.style.setProperty("--done", "0");
    bar.setAttribute("aria-valuenow", "0");
    status.textContent = `${STEPS.measure}…`;
    let lastStep = "measure";
    try {
      const res = await engine("simulate", { hands: z.hands, pool: z.pool, changes: getChanges() }, {
        onProgress: (share, step) => {
          bar.style.setProperty("--done", share.toFixed(3));
          bar.setAttribute("aria-valuenow", String(Math.round(share * 100)));
          if (step !== lastStep) { lastStep = step; status.textContent = `${STEPS[step]}…`; }
        },
      });
      prev = cur;
      cur = res;
      status.textContent = `Last run took ${res.secs.toFixed(1)} seconds.`;
      $("sim-progress").hidden = true;
      $("sim-size").hidden = false;
      render();
      refresh();
      $("sim-head-title").focus();
    } catch (err) {
      $("sim-progress").hidden = true;
      $("sim-size").hidden = false;
      status.textContent = "";
      $("sim-error").textContent = err.message;
    } finally {
      running = false;
      runButton.disabled = seatsButton.disabled = false;
    }
  });

  // ----- does your seat matter? -----
  seatsButton.addEventListener("click", async () => {
    if (running) return;
    const rounds = SEAT_ROUNDS[size().preset] || SEAT_ROUNDS.standard;
    running = true;
    runButton.disabled = seatsButton.disabled = true;
    const status = $("seats-status"), playing = `Playing ${num(rounds)} rounds at a full table under your rules…`;
    status.textContent = playing;
    try {
      const res = await engine("compare_seats", { rounds, changes: getChanges() }, { onProgress: (share) => { status.textContent = `${playing} ${Math.round(share * 100)}%`; } });
      drawSeats(res);
      status.textContent = `${num(rounds)} rounds in ${res.secs.toFixed(1)} seconds.${rounds < SEAT_ROUNDS.deep ? " Pick Deep above for a closer look." : ""}`;
    } catch (err) {
      status.textContent = err.message;
    } finally {
      running = false;
      runButton.disabled = seatsButton.disabled = false;
    }
  });

  /** One row per seat: its house edge, and how far luck could have moved it, drawn on one shared scale. */
  function drawSeats(r) {
    const lo = Math.min(0, ...r.seats.map((x) => x.edge - x.ci)), hi = Math.max(0, ...r.seats.map((x) => x.edge + x.ci));
    const at = (v) => `${((v - lo) / (hi - lo || 1) * 100).toFixed(2)}%`;
    const rows = r.seats.map((x) => h("tr", { class: x.seat === r.yours ? "seat-row--you" : null },
      h("th", { scope: "row", text: `Seat ${x.seat}${x.seat === r.yours ? " (you)" : ""}` }),
      h("td", { text: pct(x.edge) }), h("td", { text: `±${pct(x.ci)}` }),
      h("td", { class: "range-cell", "aria-hidden": "true" }, h("div", { class: "range" },
        h("i", { class: "range-mean", style: `left:${at(r.edge)}` }),
        h("i", { class: "range-line", style: `left:${at(x.edge - x.ci)};right:${(100 - parseFloat(at(x.edge + x.ci))).toFixed(2)}%` }),
        h("i", { class: "range-dot", style: `left:${at(x.edge)}` })))));
    const odd = r.seats.reduce((a, b) => (Math.abs(b.diff) / (b.limit || 1) > Math.abs(a.diff) / (a.limit || 1) ? b : a));
    const verdict = r.seats.length < 2 ? "This table has only one seat, so there is nothing to compare."
      : r.real ? `Seat ${odd.seat} came out ${pct(Math.abs(odd.diff))} ${odd.diff > 0 ? "worse" : "better"} than the average, more than luck usually explains. About 1 run in 20 shows this by chance, so run it again and see whether the same seat stands out.`
        : `Under your rules the seats average ${pct(r.edge)}. Seat ${odd.seat} is furthest from that, but luck alone could do it: no seat is better than another.`;
    $("seats-result").replaceChildren(h("p", { text: verdict }),
      h("table", { class: "sim-table seats-table" }, h("caption", { class: "visually-hidden", text: "House edge of every seat" }),
        h("thead", {}, h("tr", {}, h("td"), h("th", { scope: "col", text: "House edge" }), h("th", { scope: "col", text: "Luck" }), h("td", { class: "range-cell", "aria-hidden": "true", text: "Line: the table's average" }))),
        h("tbody", {}, rows)));
  }

  // ----- what changed between two runs -----
  function changes(a, b) {
    const list = [];
    for (const k of Object.keys(b.rules)) {
      if (a.rules[k] !== b.rules[k]) list.push({ label: ruleLabel(k), was: valueLabel(a.rules[k]), now: valueLabel(b.rules[k]) });
    }
    if (a.hands !== b.hands) list.push({ label: "Session length", was: `${num(a.hands)} hands`, now: `${num(b.hands)} hands` });
    if (a.pool !== b.pool) list.push({ label: "Pool", was: `${num(a.pool)} hands`, now: `${num(b.pool)} hands` });
    return list;
  }
  const changeText = (c) => `${c.label} ${c.was} → ${c.now}`;
  const stateText = (list, side) => list.map((c) => `${c.label} ${c[side]}`).join(" · ");
  const ruleChanged = (a, b) => Object.keys(b.rules).some((k) => a.rules[k] !== b.rules[k]);

  /** The headline under the title: what the change did, in points and money, and whether it beats the noise. */
  function verdict() {
    const r = cur, who = r.role === "house" ? "the house (you)" : "the house";
    const mark = (text, good) => h("strong", { class: `verdict-mark verdict-mark--${good ? "gain" : "loss"}`, text });
    if (!prev) {
      $("sim-head-title").textContent = "What these rules do to your money";
      const edge = r.edge >= 0
        ? [`Under these rules ${who} keeps `, mark(`${pct(r.edge)} of every dollar bet`, r.role === "house"), ` (give or take ${pct(r.ci)}). `]
        : ["Under these rules the player has the edge: ", mark(`${pct(-r.edge)} of every dollar bet`, r.role !== "house"), ` (give or take ${pct(r.ci)}). `];
      const sessions = r.broke >= 0.5
        ? `Over ${num(r.hands)} hands of ${dollars(r.bet)}, ${pct(r.broke, 1)} of sessions lose the whole ${dollars(r.bankroll)}; ${pct(r.ahead, 0)} finish ahead.`
        : `Over ${num(r.hands)} hands of ${dollars(r.bet)}, a typical ${dollars(r.bankroll)} ends at ${dollars(r.pct["50"])}; ${pct(r.ahead, 0)} of sessions finish ahead and ${pct(r.broke, 0)} go broke.`;
      return [...edge, sessions, Math.abs(r.edge) < r.ci ? " The edge is smaller than its noise: a Deep run pins it down." : ""];
    }
    const list = changes(prev, cur), d = cur.edge - prev.edge, noise = Math.hypot(prev.ci, cur.ci);
    const real = Math.abs(d) > noise;
    const noiseLine = real
      ? ` That is bigger than the noise (±${pts(noise).slice(1)} points), so the change is real.`
      : ` That is within the noise (±${pts(noise).slice(1)} points), so it may just be luck. A Deep run measures it more closely.`;
    const moveLine = `the house edge from ${pct(prev.edge)} to ${pct(cur.edge)}`;
    const forYou = (d > 0) !== (cur.role === "house");   // true when the change is bad for you
    const money = mark(`about ${dollars(Math.abs(d) * cur.bet * 1000)} ${forYou ? "more lost" : "more won"} per 1,000 hands`, !forYou);
    if (!list.length) {
      $("sim-head-title").textContent = "Same rules, run again";
      return [`Nothing changed since the last run, so every difference below is luck: this is how big the noise is. The house edge moved from ${pct(prev.edge)} to ${pct(cur.edge)}.`];
    }
    $("sim-head-title").textContent = "What your change did";
    if (!ruleChanged(prev, cur)) {
      return [`Only the run size changed (${list.map(changeText).join("; ")}), so the house edge should stay put. It moved from ${pct(prev.edge)} to ${pct(cur.edge)}.`, noiseLine];
    }
    return [`${list.map(changeText).join("; ")} ${d > 0 ? "raised" : "lowered"} ${moveLine}: `, money, ".", noiseLine];
  }

  // ----- the page -----
  function figure(term, value, { sub, delta, bad } = {}) {
    // delta.real: true = bigger than the noise, false = within it
    return h("div", { class: "run-figure" },
      h("dt", { text: term }),
      h("dd", {}, h("span", { class: `run-value${bad ? " run-value--bad" : ""}`, text: value }),
        sub ? h("span", { class: "run-sub", text: sub }) : null,
        delta ? h("span", { class: `run-delta${delta.real === false ? " run-delta--noise" : ""}` }, delta.text) : null));
  }

  function runColumn(r, other, label, list) {
    const d = other && label === "This run";
    const nz = r.noise;
    const delta = (diff, noiseA, noiseB, fmt, floor = 0) => {
      const real = Math.abs(diff) > Math.max(Math.hypot(noiseA, noiseB), floor);
      return { text: `${fmt(diff)}, ${real ? "real" : "noise"}`, real };
    };
    const medianHalf = (x) => (x.noise.median[1] - x.noise.median[0]) / 2;
    const sub = list && list.length ? stateText(list, label === "This run" ? "now" : "was") : `Sessions of ${num(r.hands)} hands · ${num(r.pool)} real hands`;
    const chart = h("figure", { class: "fan" });
    const col = h("article", { class: `felt felt--run run${label === "This run" ? " run--this" : ""}`, "aria-label": label },
      h("header", { class: "run-head" }, h("h2", { text: label }), h("p", { text: sub })),
      h("dl", { class: "run-figures" },
        figure("House edge", pct(r.edge), { sub: `±${pct(r.ci)}`, delta: d ? delta(r.edge - other.edge, r.ci, other.ci, (x) => `${pts(x)} pts`) : null }),
        figure("Typical ending", r.pct["50"] < r.bet ? "Broke" : dollars(r.pct["50"]), {
          bad: r.pct["50"] < r.bet,
          sub: r.pct["50"] < r.bet ? `under one ${dollars(r.bet)} bet left` : `${dollars(nz.median[0])}–${dollars(nz.median[1])}`,
          // a change smaller than one bet is never "real": below one bet every session is simply broke
          delta: d ? delta(r.pct["50"] - other.pct["50"], medianHalf(r), medianHalf(other), (x) => signedMoney(x), r.bet) : null }),
        figure("Finished ahead", pct(r.ahead, 0), { sub: `±${pts(nz.ahead, 0).slice(1)} pts`, delta: d ? delta(r.ahead - other.ahead, nz.ahead, other.noise.ahead, (x) => `${pts(x, 0)} pts`) : null }),
        figure("Went broke", pct(r.broke, 0), { bad: r.broke >= 0.005, sub: `±${pts(nz.broke, 0).slice(1)} pts`, delta: d ? delta(r.broke - other.broke, nz.broke, other.noise.broke, (x) => `${pts(x, 0)} pts`) : null })),
      chart);
    if (label === "This run") col.querySelectorAll(".run-value").forEach((v) => v.classList.add("reprint"));
    return { col, chart, r };
  }

  let charts = [];
  function render() {
    $("sim-verdict").replaceChildren(...verdict());
    const runs = $("runs");
    charts = [];
    if (prev) {
      const list = ruleChanged(prev, cur) ? changes(prev, cur).filter((c) => c.label !== "Pool" && c.label !== "Session length") : null;
      const a = runColumn(prev, null, "Previous run", list), b = runColumn(cur, prev, "This run", list);
      runs.replaceChildren(a.col, b.col);
      runs.className = "runs runs--two";
      charts.push(a, b);
    } else {
      const b = runColumn(cur, null, "This run");
      runs.replaceChildren(b.col, h("aside", { class: "run-next" },
        h("h2", { text: "Previous run" }),
        h("p", { text: "Change a rule or the run size, then run again. This run moves here, and every change is checked against the noise." }),
        h("a", { href: "#rules", text: "Edit the house rules" })));
      runs.className = "runs runs--one";
      charts.push(b);
    }
    $("sim-results").hidden = false;
    drawDetails();
    drawCharts();
  }

  function drawCharts() {
    const top = Math.max(...charts.map(({ r }) => Math.max(r.bankroll * 1.25, ...r.paths.p95, ...r.paths.sample.flat()))) * 1.05;
    for (const c of charts) fanChart(c.chart, c.r, top);
    histChart($("sim-hist"), cur, prev);
    if (cur.count) betChart($("sim-bet-chart"), cur);
  }
  let resizeTimer;
  new ResizeObserver(() => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => cur && !$("sim-results").hidden && drawCharts(), 120); }).observe($("view-simulator"));

  // ----- chart: the bankroll fan on the felt -----
  function frame(box, height) {
    const width = Math.max(260, box.clientWidth);
    const svg = s("svg", { width, height, viewBox: `0 0 ${width} ${height}`, class: "chart-svg" });
    return { svg, width, height };
  }
  function tip(box) {
    let t = box.querySelector(".chart-tip");
    if (!t) { t = h("div", { class: "chart-tip", hidden: "" }); box.append(t); }
    return t;
  }
  function hover(box, svg, left, right, top, bottom, onMove) {
    const line = s("line", { y1: top, y2: bottom, class: "chart-cross", visibility: "hidden" });
    const catcher = s("rect", { x: left, y: top, width: right - left, height: bottom - top, fill: "transparent" });
    svg.append(line, catcher);
    const t = tip(box);
    catcher.addEventListener("pointermove", (e) => {
      const rect = svg.getBoundingClientRect();
      const x = Math.min(right, Math.max(left, e.clientX - rect.left));
      const res = onMove(x);
      line.setAttribute("x1", res.x); line.setAttribute("x2", res.x); line.setAttribute("visibility", "visible");
      t.replaceChildren(...res.lines.map((l, i) => h("div", { class: i ? "" : "chart-tip-head" }, l)));
      t.hidden = false;
      const tw = t.offsetWidth;
      t.style.left = `${Math.min(Math.max(res.x - tw / 2, 0), rect.width - tw)}px`;
      t.style.top = `${top}px`;
    });
    catcher.addEventListener("pointerleave", () => { t.hidden = true; line.setAttribute("visibility", "hidden"); });
  }

  function fanChart(box, r, ymax) {
    const phone = box.clientWidth < 420;
    const { svg, width, height } = frame(box, phone ? 180 : 176);
    const L = 48, R = 12, T = 12, B = 24, n = r.paths.median.length, every = r.paths.every;
    const X = (i) => L + Math.min(i * every, r.hands) / r.hands * (width - L - R);
    const Y = (v) => T + (1 - Math.min(v, ymax) / ymax) * (height - T - B);
    const line = (arr) => arr.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)} ${Y(v).toFixed(1)}`).join("");
    for (const v of ticks(ymax)) {
      svg.append(s("line", { x1: L, x2: width - R, y1: Y(v), y2: Y(v), class: "chart-grid" }));
      svg.append(s("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", class: "chart-axis" }, short(v)));
    }
    svg.append(s("text", { x: L, y: height - 6, class: "chart-axis" }, "0"),
      s("text", { x: width - R, y: height - 6, "text-anchor": "end", class: "chart-axis" }, `${num(r.hands)} hands`));
    const band = `${line(r.paths.p95)}${r.paths.p5.map((v, i) => [i, v]).reverse().map(([i, v]) => `L${X(i).toFixed(1)} ${Y(v).toFixed(1)}`).join("")}Z`;
    svg.append(s("path", { d: band, class: "fan-band" }));
    for (const p of r.paths.sample) svg.append(s("path", { d: line(p), class: "fan-session" }));
    svg.append(s("line", { x1: L, x2: width - R, y1: Y(r.bankroll), y2: Y(r.bankroll), class: "fan-start" }));
    svg.append(s("text", { x: L + 6, y: Y(r.bankroll) - 6, class: "fan-label" }, `start ${dollars(r.bankroll)}`));
    svg.append(s("path", { d: line(r.paths.median), class: "fan-median" }));
    const end = r.paths.median[n - 1];
    svg.append(s("text", { x: width - R - 2, y: Y(end) + (Y(end) > height - B - 14 ? -8 : 16), "text-anchor": "end", class: "fan-label fan-label--median" }, end < r.bet ? "typical: broke" : `typical ${dollars(end)}`));
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", `Bankroll over ${num(r.hands)} hands: the typical session ends at ${dollars(end)}; 90% of sessions end between ${dollars(r.pct["5"])} and ${dollars(r.pct["95"])}.`);
    const item = (cls, text) => h("span", { class: "key-item" }, h("span", { class: `key ${cls}` }), text);
    box.replaceChildren(svg, h("figcaption", {}, item("key--median", "Typical session"), item("key--band", "90% of sessions"), item("key--session", "20 single sessions")));
    hover(box, svg, L, width - R, T, height - B, (x) => {
      const i = Math.round((x - L) / (width - L - R) * r.hands / every);
      const k = Math.max(0, Math.min(n - 1, i));
      return { x: X(k), lines: [`After ${num(Math.min(k * every, r.hands))} hands`, `Typical ${dollars(r.paths.median[k])}`, `90% between ${dollars(r.paths.p5[k])} and ${dollars(r.paths.p95[k])}`] };
    });
  }

  // ----- chart: where sessions ended -----
  function histChart(box, r, before) {
    const { svg, width, height } = frame(box, 200);
    const marksCount = before ? 3 : 2;
    const L = 44, R = 12, T = 12 + marksCount * 16, B = 26, { lo, step, counts } = r.hist, total = r.sessions;
    const hi = lo + step * counts.length, top = Math.max(...counts) / total * 1.15;
    const X = (v) => L + (v - lo) / (hi - lo || 1) * (width - L - R);
    const Y = (share) => T + (1 - share / top) * (height - T - B);
    for (const v of ticks(top * 100, 3)) {
      svg.append(s("line", { x1: L, x2: width - R, y1: Y(v / 100), y2: Y(v / 100), class: "chart-grid" }));
      svg.append(s("text", { x: L - 6, y: Y(v / 100) + 4, "text-anchor": "end", class: "chart-axis" }, `${v}%`));
    }
    const bw = (width - L - R) / counts.length;
    counts.forEach((c, i) => {
      if (!c) return;
      const x = L + i * bw + 1, y = Y(c / total), w = Math.max(1, bw - 2), hgt = height - B - y, rr = Math.min(4, w / 2, hgt);
      const broke = i === 0 && r.broke > 0 && lo < r.bet;   // the bar that holds the sessions that went broke
      svg.append(s("path", { d: `M${x} ${height - B}V${y + rr}Q${x} ${y} ${x + rr} ${y}H${x + w - rr}Q${x + w} ${y} ${x + w} ${y + rr}V${height - B}Z`, class: broke ? "hist-bar hist-bar--broke" : "hist-bar" }));
    });
    const marks = [[r.bankroll, `start ${dollars(r.bankroll)}`, "hist-start"], [r.pct["50"], r.pct["50"] < r.bet ? "typical: broke" : `typical ${dollars(r.pct["50"])}`, "hist-median"]];
    if (before) marks.push([before.pct["50"], before.pct["50"] < before.bet ? "last run: broke" : `last run ${dollars(before.pct["50"])}`, "hist-before"]);
    marks.sort((a, b) => a[0] - b[0]).forEach(([v, text, cls], i) => {
      if (v < lo || v > hi) return;
      const y = 12 + i * 16;
      svg.append(s("line", { x1: X(v), x2: X(v), y1: y + 3, y2: height - B, class: cls }));
      const leftSide = X(v) > width - 120;
      svg.append(s("text", { x: X(v) + (leftSide ? -5 : 5), y: y + 4, "text-anchor": leftSide ? "end" : "start", class: `hist-label ${cls}-label` }, text));
    });
    svg.append(s("text", { x: L, y: height - 6, class: "chart-axis" }, dollars(lo)),
      s("text", { x: width - R, y: height - 6, "text-anchor": "end", class: "chart-axis" }, dollars(hi)));
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", `Where ${num(total)} sessions ended, from ${dollars(lo)} to ${dollars(hi)}. The table below lists the same figures.`);
    box.replaceChildren(svg);
    hover(box, svg, L, width - R, T, height - B, (x) => {
      const i = Math.max(0, Math.min(counts.length - 1, Math.floor((x - L) / bw)));
      return { x: L + (i + 0.5) * bw, lines: [`${dollars(lo + i * step)} to ${dollars(lo + (i + 1) * step)}`, `${pct(counts[i] / total, 1)} of sessions`] };
    });
  }

  // ----- chart: four ways to size a bet -----
  function betChart(box, r) {
    const lines = r.count.lines, every = r.paths.every, n = lines.flat.median.length;
    const ymax = Math.max(r.bankroll * 1.05, ...METHODS.flatMap((m) => lines[m.key].median)) * 1.08;
    const panels = [["median", "A typical session"], ["p5", "An unlucky session (worst 5%)"]];
    const out = panels.map(([q, title]) => {
      const holder = h("figure", { class: "bet-panel" }, h("figcaption", { text: title }));
      return { holder, q };
    });
    box.replaceChildren(h("ul", { class: "legend" }, METHODS.map((m) => h("li", {}, h("span", { class: "key", style: `background:${m.colour}` }), m.name))), h("div", { class: "bet-panels" }, out.map((o) => o.holder)));
    for (const { holder, q } of out) {
      const area = h("div", { class: "bet-area" });
      holder.append(area);
      const { svg, width, height } = frame(area, 220);
      const L = 48, R = 64, T = 10, B = 24;
      const X = (i) => L + Math.min(i * every, r.hands) / r.hands * (width - L - R);
      const Y = (v) => T + (1 - Math.min(v, ymax) / ymax) * (height - T - B);
      for (const v of ticks(ymax)) {
        svg.append(s("line", { x1: L, x2: width - R, y1: Y(v), y2: Y(v), class: "chart-grid" }));
        svg.append(s("text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", class: "chart-axis" }, short(v)));
      }
      svg.append(s("line", { x1: L, x2: width - R, y1: Y(r.bankroll), y2: Y(r.bankroll), class: "bet-start" }));
      svg.append(s("text", { x: L, y: height - 6, class: "chart-axis" }, "0"),
        s("text", { x: width - R, y: height - 6, "text-anchor": "end", class: "chart-axis" }, `${num(r.hands)} hands`));
      const placed = [];
      for (const m of METHODS) {
        const arr = lines[m.key][q];
        svg.append(s("path", { d: arr.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)} ${Y(v).toFixed(1)}`).join(""), fill: "none", stroke: m.colour, "stroke-width": 2, "stroke-linejoin": "round" }));
        const y = Y(arr[n - 1]);
        if (placed.every((p) => Math.abs(p - y) > 13)) {
          placed.push(y);
          svg.append(s("text", { x: width - R + 6, y: y + 4, class: "bet-end" }, arr[n - 1] < r.min_bet ? "broke" : short(arr[n - 1])));
        }
      }
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", `${q === "median" ? "Typical" : "Unlucky"} session by betting method: ${METHODS.map((m) => `${m.name} ends at ${dollars(lines[m.key][q][n - 1])}`).join(", ")}.`);
      area.replaceChildren(svg);
      hover(area, svg, L, width - R, T, height - B, (x) => {
        const k = Math.max(0, Math.min(n - 1, Math.round((x - L) / (width - L - R) * r.hands / every)));
        return { x: X(k), lines: [`After ${num(Math.min(k * every, r.hands))} hands`, ...METHODS.map((m) => `${m.name}: ${dollars(lines[m.key][q][k])}`)] };
      });
    }
  }

  // ----- the sections under the runs -----
  function table(head, rows, caption) {
    return h("table", { class: "sim-table" },
      caption ? h("caption", { class: "visually-hidden", text: caption }) : null,
      h("thead", {}, h("tr", {}, head.map((c, i) => h(i ? "th" : "td", i ? { scope: "col" } : {}, c)))),
      h("tbody", {}, rows.map((row) => h("tr", {}, row.map((c, i) => h(i ? "td" : "th", i ? {} : { scope: "row" }, c))))));
  }

  function drawDetails() {
    const r = cur, p = r.pct;
    const endAt = (x, min = r.bet) => (x < min ? "went broke" : dollars(x));   // a session that cannot cover a bet is broke
    const push = 1 - r.win - r.lose;
    $("sim-ended-text").textContent =
      (p["75"] < r.bet ? "At least three quarters of the sessions went broke"
        : p["25"] < r.bet ? `At least a quarter of the sessions went broke, and three quarters ended at ${dollars(p["75"])} or less`
        : `Half the sessions ended between ${dollars(p["25"])} and ${dollars(p["75"])}`) +
      (p["75"] < r.bet ? `; the best 5% ended at ${dollars(p["95"])} or more.`
        : `. ${p["5"] < r.bet ? "The worst 5% went broke" : `The worst 5% ended at ${dollars(p["5"])} or less`}, the best 5% at ${dollars(p["95"])} or more.`);
    $("sim-ended-table").replaceChildren(table(["", "Final bankroll"], [
      ["Worst 5% of sessions", p["5"] < r.bet ? "went broke" : `${dollars(p["5"])} or less`], ["A quarter ended at or below", endAt(p["25"])],
      ["Typical (median) session", endAt(p["50"])], ["Three quarters ended at or below", endAt(p["75"])],
      ["Best 5% of sessions", `${dollars(p["95"])} or more`], ["Average", dollars(r.mean_final)],
      ["Average lowest point", dollars(r.mean_low)], ["Average highest point", dollars(r.mean_high)],
    ], "Where the sessions ended"));
    const [lo, hi] = r.exp_range;
    $("sim-game").replaceChildren(
      h("p", {}, `The engine played ${num(r.pool)} real hands: the player won ${pct(r.win, 1)}, the house won ${pct(r.lose, 1)} and ${pct(push, 1)} were pushes. Blackjacks paying extra and doubles winning twice are why the player can win fewer hands and still lose only a little.`),
      h("p", {}, `On average ${r.role === "house" ? "the house (you)" : "you"} ${r.per_hand >= 0 ? "won" : "lost"} ${dollars(Math.abs(r.per_hand), true)} per hand, so ${num(r.hands)} hands are expected to come to ${signedMoney(r.per_hand * r.hands)} (95% range ${signedMoney(lo)} to ${signedMoney(hi)}).`),
      h("p", {}, `The first ${num(r.hands)} of those real hands, played in order, ended at ${dollars(r.real.end)} (lowest ${dollars(r.real.low)}, highest ${dollars(r.real.high)})${r.real.broke ? ", and went broke" : ""}.`));

    const countBox = $("sim-count"), betBox = $("sim-bet");
    if (!r.count) {
      countBox.hidden = betBox.hidden = true;
      $("sim-house-note").hidden = false;
      return;
    }
    $("sim-house-note").hidden = true;
    countBox.hidden = betBox.hidden = false;
    const c = r.count, helps = c.gain - c.gain_ci > 0;
    const spread = c.spread.map(([t, u], i) => `${u} at +${t}${i === c.spread.length - 1 ? " or higher" : ""}`).join(", ");
    $("sim-count-answer").textContent =
      `On the same ${num(r.pool)} hands, ${countingGain(c.gain)} (95% range ${signedMoney(c.gain - c.gain_ci, true)} to ${signedMoney(c.gain + c.gain_ci, true)}). ` +
      (helps ? "That is bigger than the noise: the count really helps." : "That is within the noise: run Deep to see it clearly.");
    $("sim-count-how").textContent =
      `The counter keeps a running Hi-Lo count (low cards +1, tens and aces −1) and divides it by the decks left. It bets 1 unit (${dollars(r.bet)}) normally and more when the true count is high: ${spread} (units, capped by the table maximum). It raised its bet on ${pct(c.raised, 1)} of hands, for an average bet of ${dollars(c.avg_bet, true)}.`;
    $("sim-count-table").replaceChildren(table(["", "Flat bet", "Counting"], [
      ["House edge (per dollar bet)", `${pct(r.edge)} ±${pct(r.ci)}`, `${pct(c.edge)} ±${pct(c.ci)}`],
      ["Your result per hand", signedMoney(r.per_hand, true), signedMoney(c.per_hand, true)],
      ["Typical ending", endAt(p["50"]), endAt(c.median)],
      ["Finished ahead", pct(r.ahead, 1), pct(c.ahead, 1)],
      ["Went broke", pct(r.broke, 1), pct(c.broke, 1)],
    ], "Flat betting and counting on the same hands"));

    const k = c.kelly, m = c.kelly_model;
    const best = [["flat", p["50"], r.broke], ["spread", c.median, c.broke], ["half", k.half.median, k.half.broke], ["full", k.full.median, k.full.broke]]
      .sort((a, b) => b[1] - a[1])[0];
    const bestName = METHODS.find((x) => x.key === best[0]).name;
    $("sim-bet-answer").textContent = (best[1] < r.bet
      ? `Here the typical session went broke whatever the bet size: ${METHODS.map((x, i) => `${x.name} ${pct([r.broke, c.broke, k.half.broke, k.full.broke][i], 0)}`).join(", ")} of sessions went broke.`
      : `${bestName} gave the best typical ending here (${dollars(best[1])}), and ${pct(best[2], 1)} of its sessions went broke.`) +
      (k.full.avg_bet < 1.5 * r.min_bet
        ? ` With ${dollars(r.bankroll)} and a ${dollars(r.min_bet)} minimum, Kelly bets hardly rise above the minimum, so Kelly plays almost like flat betting. Kelly needs a deep bankroll: set the starting bankroll to $10,000 and run again.`
        : " Compare the unlucky panel: the bigger the bets, the harder bad luck hits.");
    $("sim-bet-how").textContent =
      `A Kelly bet is a share of what you have now: bankroll × edge ÷ variance, so it grows as you win and shrinks as you lose. Half Kelly bets half as much. Here your edge is taken as ${pct(m.base)} at a true count of 0, plus ${pct(m.slope)} per point of true count (variance ${m.variance.toFixed(2)}). Bets are whole dollars between ${dollars(r.min_bet)} and ${dollars(r.max_bet)}, and drop to the minimum when there is no edge.`;
    $("sim-bet-table").replaceChildren(table(["", ...METHODS.map((x) => x.name)], [
      ["Average bet", dollars(r.bet, true), dollars(c.avg_bet, true), dollars(k.half.avg_bet, true), dollars(k.full.avg_bet, true)],
      ["Worst 5% ended at", endAt(p["5"]), endAt(c.p5), endAt(k.half.p5, r.min_bet), endAt(k.full.p5, r.min_bet)],
      ["Typical ending", endAt(p["50"]), endAt(c.median), endAt(k.half.median, r.min_bet), endAt(k.full.median, r.min_bet)],
      ["Finished ahead", pct(r.ahead, 1), pct(c.ahead, 1), pct(k.half.ahead, 1), pct(k.full.ahead, 1)],
      ["Went broke", pct(r.broke, 1), pct(c.broke, 1), pct(k.half.broke, 1), pct(k.full.broke, 1)],
    ], "Four ways to size a bet on the same hands"));
  }

  drawSize();
  return { refresh, enable() { runButton.disabled = seatsButton.disabled = false; } };
}
