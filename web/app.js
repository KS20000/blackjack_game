// app.js - starts the engine and switches between the lobby, the table and the simulator.

import { engineReady, onLoading } from "./engine.js";
import { createLobby } from "./lobby.js";
import { createTable } from "./table.js";
import { createSimulator } from "./simulator.js";
import { money } from "./cards.js";

const $ = (id) => document.getElementById(id);
const VIEWS = ["lobby", "table", "simulator"];
let lobby, table, playing = false;
const sim = createSimulator({ getRules: () => lobby?.rules, getChanges: () => lobby?.changes });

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
  if (name === "simulator") { showView("simulator"); sim.refresh(); }
  else showView(playing ? "table" : "lobby");
}

async function leaveTable() {
  const end = await table.end();
  playing = false;
  showView("lobby");
  $("engine-status").classList.remove("engine-status--loading");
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
    styles: info.styles,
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
  sim.refresh();
});

table = createTable({
  onLeave: leaveTable,
  onBank: (bank) => { $("bank-value").textContent = money(bank, bank % 1 !== 0); },
});

const LOADING = {
  python: "Step 1 of 2: downloading Python (about 10 MB, only the first time)…",
  engine: "Step 2 of 2: loading the blackjack engine…",
};
onLoading((step) => {
  const status = $("engine-status");
  if (!status.classList.contains("engine-status--loading")) return;   // a message from leaving the table stays put
  status.querySelector(".engine-status-text").textContent = LOADING[step];
  status.dataset.step = step;
});

engineReady.then(() => {
  $("engine-status").hidden = true;
  $("engine-status").classList.remove("engine-status--loading");
  sim.enable();
}, (err) => {
  $("engine-status").classList.remove("engine-status--loading");
  $("engine-status").textContent = `The Python engine could not load (${err.message}). Check your connection and reload the page.`;
  $("engine-status").classList.add("engine-status--error");
});

window.addEventListener("hashchange", route);
route();
