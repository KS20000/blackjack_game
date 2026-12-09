// app.js - starts the engine and switches between the lobby, the table and the simulator.

import { engine, engineReady } from "./engine.js";
import { createLobby } from "./lobby.js";
import { createTable } from "./table.js";
import { money } from "./cards.js";

const $ = (id) => document.getElementById(id);
const VIEWS = ["lobby", "table", "simulator"];
let lobby, table, playing = false;

function showView(name) {
  for (const v of VIEWS) $(`view-${v}`).hidden = v !== name;
  document.querySelectorAll("[data-view-link]").forEach((a) => {
    const here = a.dataset.viewLink === name || (name === "table" && a.dataset.viewLink === "lobby");
    if (a.closest("nav")) here ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  });
  $("bank").hidden = name !== "table";
}

function route() {
  const name = location.hash.slice(1) || "lobby";
  if (name === "simulator") showView("simulator");
  else showView(playing ? "table" : "lobby");
}

async function leaveTable() {
  const end = await table.end();
  playing = false;
  showView("lobby");
  $("engine-status").textContent = end
    ? `You left after ${end.rounds} round${end.rounds === 1 ? "" : "s"} with ${money(end.bank)} (started with ${money(end.start_bank)}).`
    : "";
  $("engine-status").hidden = !end;
  $("take-seat").focus();
}

// The rules table is written at build time (py/info.json), so the lobby works while Python is still loading.
fetch("py/info.json").then((r) => r.json()).then((info) => {
  lobby = createLobby({
    rules: info.rules,
    ready: engineReady,
    onStart: async (changes, rules) => {
      $("engine-status").hidden = true;
      playing = true;
      if (location.hash !== "#lobby") history.replaceState(null, "", "#lobby");
      showView("table");
      try {
        await table.start(changes, rules);
      } catch (err) {
        playing = false;
        showView("lobby");
        $("rules-error").textContent = err.message;
      }
    },
  });
});

table = createTable({
  onLeave: leaveTable,
  onBank: (bank) => { $("bank-value").textContent = money(bank, bank % 1 !== 0); },
});

engineReady.then(() => {
  $("engine-status").hidden = true;
  $("run").disabled = false;
}, (err) => {
  $("engine-status").textContent = `The Python engine could not load (${err.message}). Check your connection and reload the page.`;
  $("engine-status").classList.add("engine-status--error");
});

window.addEventListener("hashchange", route);
route();

// ----- quick simulation (phase 4 replaces this with the full Monte Carlo page) -----
const pct = (x, digits = 2) => `${(x * 100).toFixed(digits)}%`;

$("run").addEventListener("click", async () => {
  const runButton = $("run"), status = $("sim-status"), results = $("results");
  runButton.disabled = true;
  status.textContent = "Simulating…";
  try {
    const r = await engine("quick_montecarlo", { hands: 1000, pool: 10000, changes: lobby.changes });
    const rows = [
      ["House edge", `${pct(r.edge)} (95% range ${pct(r.edge - r.ci)} to ${pct(r.edge + r.ci)})`],
      ["Hands won / lost", `${pct(r.win, 1)} / ${pct(r.lose, 1)}`],
      ["Median final bankroll", money(r.pct["50"])],
      ["Middle half of sessions ended between", `${money(r.pct["25"])} and ${money(r.pct["75"])}`],
      ["Sessions that finished ahead", pct(r.ahead, 1)],
      ["Sessions that went broke", pct(r.broke, 1)],
    ];
    results.replaceChildren(...rows.flatMap(([term, value]) => {
      const dt = document.createElement("dt");
      const dd = document.createElement("dd");
      dt.textContent = term;
      dd.textContent = value;
      return [dt, dd];
    }));
    results.hidden = false;
    status.textContent = `Done in ${r.secs.toFixed(1)} s. With only 10,000 hands the edge is noisy; run it again and it will move.`;
  } catch (err) {
    status.textContent = `The simulation failed: ${err.message}`;
  } finally {
    runButton.disabled = false;
  }
});
