// app.js - starts the engine and switches between the pages: Play (or the table, during a game), Rules and Simulator.

import { engineReady, onLoading } from "./engine.js";
import { createLobby } from "./lobby.js";
import { createTable } from "./table.js";
import { createSimulator } from "./simulator.js";
import { money } from "./cards.js";

const $ = (id) => document.getElementById(id);
const VIEWS = ["play", "rules", "table", "simulator"];
const TITLES = { play: "Custom Blackjack", table: "Custom Blackjack", rules: "Rules · Custom Blackjack", simulator: "Simulator · Custom Blackjack" };
let lobby, table, playing = false;
const sim = createSimulator({ getRules: () => lobby?.rules, getChanges: () => lobby?.changes });

function showView(name) {
  for (const v of VIEWS) $(`view-${v}`).hidden = v !== name;
  document.querySelectorAll("[data-view-link]").forEach((a) => {
    const here = a.dataset.viewLink === name || (name === "table" && a.dataset.viewLink === "play");
    if (a.closest("nav")) here ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  });
  $("bank").hidden = name !== "table";
  document.title = TITLES[name];
}

function setPlaying(on) {
  playing = on;
  lobby.setPlaying(on);
}

// A refresh or a closed tab ends the game, so the browser asks first.
window.addEventListener("beforeunload", (e) => { if (playing) e.preventDefault(); });

function route() {
  const name = location.hash.slice(1);
  if (name === "main") return;                        // the "Skip to content" link, not a page
  if (name === "simulator") { showView("simulator"); sim.refresh(); }
  else if (name === "rules") showView("rules");
  else showView(playing ? "table" : "play");
  window.scrollTo(0, 0);
}

async function leaveTable() {
  const end = await table.end();
  setPlaying(false);
  showView("play");
  window.scrollTo(0, 0);
  $("engine-status").classList.remove("engine-status--loading");
  const played = end && end.rounds > 0;
  $("engine-status").textContent = played
    ? `You left after ${end.rounds} round${end.rounds === 1 ? "" : "s"} with ${money(end.bank)} (started with ${money(end.start_bank)}).`
    : "";
  $("engine-status").hidden = !played;
  $("play-now").focus({ preventScroll: true });
}

// The rules table is written at build time (py/info.json), so the Play and Rules pages work while Python is still loading.
fetch("py/info.json").then((r) => r.json()).then((info) => {
  lobby = createLobby({
    rules: info.rules,
    styles: info.styles,
    ready: engineReady,
    onStart: async (changes, rules) => {
      $("engine-status").hidden = true;
      const from = location.hash;
      setPlaying(true);
      if (from !== "#play") history.pushState(null, "", "#play");
      showView("table");
      window.scrollTo(0, 0);
      try {
        await table.start(changes, rules);
      } catch (err) {
        setPlaying(false);
        showView("play");
        $("play-now-error").textContent = err.message;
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
