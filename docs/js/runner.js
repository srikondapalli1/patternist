// Talks to the Python worker. Restarts it if code runs too long (infinite loops).
let worker = null;
let readyP = null;
let seq = 0;
const pending = new Map();
let status = "idle"; // idle | loading | ready | error
const listeners = new Set();

function setStatus(s) { status = s; listeners.forEach((f) => f(s)); }
export function onStatus(f) { listeners.add(f); f(status); return () => listeners.delete(f); }
export const runnerStatus = () => status;

function boot() {
  setStatus("loading");
  worker = new Worker(new URL("./py-worker.js", import.meta.url), { type: "module" });
  readyP = new Promise((resolve, reject) => {
    worker.onmessage = (e) => {
      const m = e.data;
      if (m.type === "ready") { setStatus("ready"); resolve(); }
      else if (m.type === "fatal") { setStatus("error"); reject(new Error(m.error)); }
      else if (m.type === "start") { const p = pending.get(m.id); if (p) p.started(); }
      else if (m.type === "result") { const p = pending.get(m.id); if (p) { pending.delete(m.id); p.resolve(m.out); } }
    };
    worker.onerror = (e) => { setStatus("error"); reject(new Error(e.message || "worker failed")); };
  });
  readyP.catch(() => {});
}

export function warmUp() { if (!worker) boot(); return readyP; }

export async function runTests(code, meta, cases, timeoutMs = 6000) {
  if (!worker) boot();
  try { await readyP; } catch (e) { return { compileError: "Python failed to load: " + e.message }; }
  const id = ++seq;
  return new Promise((resolve) => {
    let timer = null;
    pending.set(id, {
      started: () => {
        timer = setTimeout(() => {
          pending.delete(id);
          worker.terminate();
          worker = null;
          boot();
          resolve({ timeout: true });
        }, timeoutMs);
      },
      resolve: (out) => { clearTimeout(timer); resolve(out); },
    });
    worker.postMessage({ id, code, meta, cases });
  });
}
