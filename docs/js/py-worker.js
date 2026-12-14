// Runs Python (Pyodide, fully offline) in a worker so the UI never freezes.
import { loadPyodide } from "../pyodide/pyodide.mjs";

let py = null;
const ready = (async () => {
  py = await loadPyodide({ indexURL: new URL("../pyodide/", import.meta.url).href });
  const src = await (await fetch(new URL("../py/harness.py", import.meta.url))).text();
  py.FS.writeFile("/home/pyodide/harness.py", src);
  py.runPython("import sys\nsys.path.insert(0, '/home/pyodide')\nimport harness");
  self.postMessage({ type: "ready" });
})().catch((e) => {
  self.postMessage({ type: "fatal", error: String(e && e.message || e) });
});

self.onmessage = async (e) => {
  const { id, code, meta, cases } = e.data;
  await ready;
  self.postMessage({ type: "start", id });
  try {
    py.globals.set("_code", code);
    py.globals.set("_meta", JSON.stringify(meta));
    py.globals.set("_cases", JSON.stringify(cases));
    const out = py.runPython("harness.run_all(_code, _meta, _cases)");
    self.postMessage({ type: "result", id, out: JSON.parse(out) });
  } catch (err) {
    self.postMessage({ type: "result", id, out: { compileError: String(err && err.message || err) } });
  }
};
