// engine-worker.js - runs the Python engine in a background thread, so long
// simulations never freeze the page.
//
// Messages in:  { id, fn, args }   fn is a function name in web_api.py, args a plain object of keyword arguments
// Messages out: { id, ok: true, value } or { id, ok: false, error }
//               { id, progress, step } while a long call (simulate) runs: progress is 0 to 1
//               { loading: "python" | "engine" } as start-up moves along
//               { ready: true } once Python and the engine have loaded

const PYODIDE_VERSION = "v314.0.8";
async function boot() {
  postMessage({ loading: "python" });
  const { loadPyodide } = await import(`https://cdn.jsdelivr.net/pyodide/${PYODIDE_VERSION}/full/pyodide.mjs`);
  const pyodide = await loadPyodide();
  postMessage({ loading: "engine" });
  // The build script lists the engine's .py files in py/manifest.json.
  const files = await (await fetch("py/manifest.json")).json();
  pyodide.FS.mkdirTree("/engine");
  await Promise.all(files.map(async (name) => {
    const text = await (await fetch(`py/${name}`)).text();
    pyodide.FS.writeFile(`/engine/${name}`, text);
  }));
  pyodide.runPython("import sys; sys.path.insert(0, '/engine')");
  return { pyodide, api: pyodide.pyimport("web_api") };
}

const ready = boot();
ready.then(() => postMessage({ ready: true }),
           (err) => postMessage({ ready: false, error: String(err) }));

onmessage = async ({ data: { id, fn, args } }) => {
  try {
    const { api } = await ready;
    self.currentId = id;                                      // web_api reads it to tag progress messages
    const json = api.call(fn, JSON.stringify(args || {}));   // JSON both ways: no Python objects leak into JS
    postMessage({ id, ok: true, value: JSON.parse(json) });
  } catch (err) {
    postMessage({ id, ok: false, error: String(err.message || err) });
  }
};
