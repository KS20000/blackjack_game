// app.js - the page. Talks to the Python engine through engine-worker.js.

const worker = new Worker("engine-worker.js", { type: "module" });
const pending = new Map();
let nextId = 0;

/** Call a function in web_api.py, e.g. engine("quick_montecarlo", { hands: 1000 }). Resolves with its JSON result. */
function engine(fn, args = {}) {
  const id = nextId++;
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject });
    worker.postMessage({ id, fn, args });
  });
}

const status = document.getElementById("status");
const runButton = document.getElementById("run");
const results = document.getElementById("results");

worker.onmessage = ({ data }) => {
  if ("ready" in data) {
    if (data.ready) {
      engine("info").then((info) => {
        status.textContent = `Engine ready (Python ${info.python} in your browser).`;
        runButton.disabled = false;
      });
    } else {
      status.textContent = `The engine failed to load: ${data.error}`;
    }
    return;
  }
  const call = pending.get(data.id);
  pending.delete(data.id);
  data.ok ? call.resolve(data.value) : call.reject(new Error(data.error));
};

const pct = (x, digits = 2) => `${(x * 100).toFixed(digits)}%`;
const money = (x) => `$${Math.round(x).toLocaleString("en-US")}`;

runButton.addEventListener("click", async () => {
  runButton.disabled = true;
  status.textContent = "Simulating…";
  try {
    const r = await engine("quick_montecarlo", { hands: 1000, pool: 10000 });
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
