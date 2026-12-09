// engine.js - talks to the Python engine running in engine-worker.js.
//
//   import { engine, engineReady } from "./engine.js";
//   await engineReady;                                   // resolves with info() once Python has loaded
//   const state = await engine("new_game", { changes }); // any function listed in web_api.py's PUBLIC

const worker = new Worker("engine-worker.js", { type: "module" });
const pending = new Map();
let nextId = 0;
let resolveReady, rejectReady;

export const engineReady = new Promise((resolve, reject) => { resolveReady = resolve; rejectReady = reject; });

/** Start-up steps, for the loading message: "python" (the big download) then "engine". */
let onLoadingStep = () => {};
export const onLoading = (fn) => { onLoadingStep = fn; };

/**
 * Call a function in web_api.py with keyword arguments. Resolves with its JSON result, rejects with its error.
 * onProgress(share, step) is called while a long call such as simulate runs.
 */
export function engine(fn, args = {}, { onProgress } = {}) {
  const id = nextId++;
  return new Promise((resolve, reject) => {
    pending.set(id, { resolve, reject, onProgress });
    worker.postMessage({ id, fn, args });
  });
}

worker.onmessage = ({ data }) => {
  if ("loading" in data) { onLoadingStep(data.loading); return; }
  if ("ready" in data) {
    if (data.ready) engine("info").then(resolveReady, rejectReady);
    else rejectReady(new Error(data.error));
    return;
  }
  const call = pending.get(data.id);
  if ("progress" in data) { call?.onProgress?.(data.progress, data.step); return; }
  pending.delete(data.id);
  data.ok ? call.resolve(data.value) : call.reject(new Error(cleanError(data.error)));
};

worker.onerror = (e) => rejectReady(new Error(e.message || "The engine could not start."));

/** Python errors arrive with a traceback; keep the last line, which says what went wrong. */
function cleanError(text) {
  const lines = String(text).trim().split("\n");
  return lines[lines.length - 1].replace(/^\w*Error:\s*/, "");
}
