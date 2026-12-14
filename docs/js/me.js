// Progress tab: streak, heatmap, speed, mastery, mocks, settings and backups.
import { h, toast, confirmSheet, sheet, fmtMs, fmtClock, setHaptics, ring } from "./ui.js";
import { C, patternMastery, patternSeen } from "./content.js";
import { store, today, todayKey, streak } from "./store.js";
import { dueCount } from "./scheduler.js";
import { nav } from "./nav.js";
import { hasKey, aiCfg, MODELS, openAiSettings } from "./ai.js";

const isStandalone = () => window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;

export function renderMeTab(container) {
  const s = store.s;
  const view = h("div", { class: "view" });
  view.append(h("h1", null, "Progress"));
  const d = today();
  const acc = d.n ? Math.round((100 * d.ok) / d.n) + "%" : "–";
  view.append(h("div", { class: "stats" },
    stat("🔥 " + streak(), "day streak"), stat(d.n, "cards today"), stat(acc, "correct today"),
    stat(dueCount(), "due now"), stat(s.stats.bestCombo || 0, "best combo"), stat((s.stats.xp || 0).toLocaleString(), "total XP")));

  // Heatmap: last 18 weeks
  view.append(h("h2", null, "Activity"));
  const heat = h("div", { class: "heat" });
  const end = new Date();
  const start = new Date(end);
  start.setDate(start.getDate() - (17 * 7 + end.getDay()));
  for (let dt = new Date(start); dt <= end; dt.setDate(dt.getDate() + 1)) {
    const n = s.days[todayKey(new Date(dt.getTime() + 4 * 3600 * 1000))]?.n || 0;
    const lvl = n === 0 ? "" : n < 10 ? "l1" : n < 25 ? "l2" : n < 50 ? "l3" : "l4";
    heat.append(h("i", { class: lvl, title: dt.toDateString() + ": " + n }));
  }
  view.append(h("div", { class: "panel" }, heat));

  // Recognition speed
  const speed = recognitionSpeed();
  view.append(h("h2", null, "Pattern recognition speed"));
  view.append(h("div", { class: "panel" },
    speed.cur ? h("div", null,
      h("div", { style: { fontSize: "28px", fontWeight: 800 } }, fmtMs(speed.cur)),
      h("div", { class: "muted small" }, "average time to a correct “which pattern?” answer, last 7 days" +
        (speed.prev ? ` · previous 7 days ${fmtMs(speed.prev)} (${speed.cur <= speed.prev ? "faster ↓" : "slower ↑"})` : "")))
      : h("div", { class: "muted" }, "Answer a few “Which pattern?” cards to see this.")));

  // Mastery
  view.append(h("h2", null, "Mastery by pattern"));
  const rows = C.patterns.map((p) => [p, patternMastery(p.id), patternSeen(p.id)]).sort((a, b) => b[1] - a[1]);
  view.append(h("div", { class: "panel bars" }, rows.map(([p, m]) =>
    h("button", { class: "bar-row", style: { background: "none", border: 0, padding: 0, textAlign: "left" }, onclick: () => nav.openPattern(p.id) },
      h("span", null, p.short), h("span", { class: "track", "--pc": p.color }, h("i", { style: { width: Math.round(m * 100) + "%" } })), h("span", { class: "muted small" }, Math.round(m * 100) + "%")))));

  // Mocks
  view.append(h("h2", null, "Mock interviews"));
  const mocks = s.mocks.slice(-6).reverse();
  view.append(h("div", { class: "panel" }, mocks.length ? h("div", { class: "list" }, mocks.map((m) => {
    const q = C.prob[m.pid];
    const checks = Object.values(m.checks || {}).filter(Boolean).length;
    return h("div", { class: "row" }, h("span", { style: { fontSize: "18px" } }, m.passed ? "✅" : "❌"),
      h("div", { style: { flex: 1, minWidth: 0 } }, h("div", { style: { fontWeight: 650, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" } }, q ? q.title : m.pid),
        h("div", { class: "muted small" }, `${new Date(m.at).toLocaleDateString()} · ${fmtClock(m.ms)} · self-check ${checks}/4`)));
  })) : h("div", { class: "muted" }, "Do a weekly mock on an unseen problem. It's the best check that recognition is turning into solving.")));

  // Settings
  view.append(h("h2", null, "Settings"));
  const set = s.settings;
  const newVal = h("b", null, set.newPerDay);
  const step = (delta) => { set.newPerDay = Math.max(0, Math.min(60, set.newPerDay + delta)); newVal.textContent = set.newPerDay; today().goal = 0; store.save(); nav.refreshFeedTop(); };
  const delaySeg = h("div", { class: "segsm" });
  const drawDelay = () => { delaySeg.innerHTML = ""; [[0, "Off"], [1.5, "1.5s"], [3, "3s"]].forEach(([v, l]) => delaySeg.append(h("button", { class: set.recallDelay === v ? "on" : "", onclick: () => { set.recallDelay = v; store.save(); drawDelay(); } }, l))); };
  drawDelay();
  const hapt = h("button", { class: "toggle" + (set.haptics ? " on" : ""), "aria-label": "Haptics", onclick: () => { set.haptics = !set.haptics; setHaptics(set.haptics); hapt.classList.toggle("on", set.haptics); store.save(); } });
  view.append(h("div", { class: "panel", style: { paddingTop: "2px", paddingBottom: "2px" } },
    setting("New cards per day", "More = faster coverage, bigger review load later", h("div", { class: "stepper" }, h("button", { onclick: () => step(-5) }, "−"), newVal, h("button", { onclick: () => step(5) }, "+"))),
    setting("Think-first pause", "Options appear after a pause so you recall instead of recognise", delaySeg),
    setting("Haptics", "Taps on answers (iPhone with iOS 18+)", hapt),
    aiRow()));

  // Data
  view.append(h("h2", null, "Your data"));
  const flags = Object.keys(s.flags).length;
  view.append(h("div", { class: "panel" },
    h("p", { class: "muted small", style: { marginTop: 0 } }, "Progress is stored only on this device. Export a backup now and then; iOS can clear website data for apps that aren't on your Home Screen."),
    h("div", { class: "row", style: { flexWrap: "wrap" } },
      h("button", { class: "btn sm primary", onclick: exportBackup }, "Export backup"),
      h("button", { class: "btn sm", onclick: importBackup }, "Import backup"),
      h("button", { class: "btn sm ghost", style: { color: "var(--bad)" }, onclick: () => confirmSheet("Reset all progress?", "This deletes every review, streak and saved draft on this device. Export a backup first if you might want it back.", "Reset everything", () => { store.reset(); location.reload(); }, true) }, "Reset")),
    flags ? h("p", { class: "muted small" }, `${flags} card${flags > 1 ? "s" : ""} flagged as wrong (included in the export).`) : null));

  // Install / offline
  view.append(h("h2", null, "App"));
  const offline = h("span", { class: "muted small" }, "Checking offline status…");
  checkOffline().then((ok) => { offline.textContent = ok ? "✓ Ready to work offline" : "Offline files still downloading. Keep the app open on Wi-Fi for a minute."; });
  view.append(h("div", { class: "panel" },
    offline,
    isStandalone() ? h("p", { class: "muted small" }, "✓ Installed on your Home Screen.") :
      h("p", { class: "small" }, "To install: open this page in Safari, tap ", h("b", null, "Share"), " → ", h("b", null, "Add to Home Screen"), ". It then opens full-screen and works in airplane mode."),
    h("p", { class: "faint small", style: { marginBottom: 0 } }, `${C.problems.length} problems · ${C.cards.length} cards · version ${window.__VERSION__ || "dev"}`)));
  container.append(view);
}

function aiRow() {
  const sub = h("div");
  const btn = h("button", { class: "btn sm", onclick: () => openAiSettings(draw) });
  const draw = () => {
    const m = MODELS.find((x) => x.id === aiCfg().model) || MODELS[0];
    sub.textContent = hasKey() ? `On · Claude ${m.name} · online only` : "Optional. Hints, debugging help and mock feedback when you're online";
    btn.textContent = hasKey() ? "Manage" : "Set up";
  };
  draw();
  return h("div", { class: "setting" }, h("div", { class: "t" }, h("div", null, "✦ AI coach"), sub), btn);
}

function stat(v, label) { return h("div", { class: "stat" }, h("b", null, String(v)), h("span", null, label)); }
function setting(title, sub, control) {
  return h("div", { class: "setting" }, h("div", { class: "t" }, h("div", null, title), h("div", null, sub)), control);
}

function recognitionSpeed() {
  const now = Date.now(), wk = 7 * 86400000;
  let a = 0, an = 0, b = 0, bn = 0;
  for (const [t, id, g, ms] of store.s.log) {
    if (!id.startsWith("id:") || g < 2 || !ms) continue;
    if (now - t < wk) { a += ms; an++; } else if (now - t < 2 * wk) { b += ms; bn++; }
  }
  return { cur: an ? Math.round(a / an) : 0, prev: bn ? Math.round(b / bn) : 0 };
}

async function checkOffline() {
  try {
    if (!("serviceWorker" in navigator) || !navigator.serviceWorker.controller) return false;
    const keys = await caches.keys();
    for (const k of keys) {
      const c = await caches.open(k);
      if (await c.match("pyodide/pyodide.asm.wasm") && await c.match("data/content.json")) return true;
    }
  } catch (_) { /* ignore */ }
  return false;
}

async function exportBackup() {
  const json = store.exportJSON();
  const name = `patternist-backup-${todayKey()}.json`;
  const file = new File([json], name, { type: "application/json" });
  try {
    if (navigator.canShare && navigator.canShare({ files: [file] })) {
      await navigator.share({ files: [file], title: "Patternist backup" });
      return;
    }
  } catch (e) {
    if (e && e.name === "AbortError") return;
  }
  const url = URL.createObjectURL(file);
  const a = h("a", { href: url, download: name });
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
}

function importBackup() {
  const input = h("input", { type: "file", accept: "application/json,.json" });
  input.addEventListener("change", async () => {
    const f = input.files[0];
    if (!f) return;
    try {
      const data = JSON.parse(await f.text());
      if (data.app !== "patternist" || !data.state) throw new Error("not a Patternist backup");
      confirmSheet("Import backup?", `This replaces your current progress with the backup from ${data.exportedAt ? new Date(data.exportedAt).toLocaleString() : "the file"}.`, "Import", () => {
        store.replace(data.state);
        location.reload();
      });
    } catch (e) {
      toast("Couldn't import: " + e.message);
    }
  });
  input.click();
}

export function maybeShowInstallTip() {
  const s = store.s;
  const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent);
  if (!isIOS || isStandalone() || s.installTipShown) return;
  s.installTipShown = true;
  store.save();
  sheet("Install for offline use", [
    h("p", { class: "prose" }, "Add Patternist to your Home Screen so it works in airplane mode and keeps your progress safe:"),
    h("ol", { class: "prose" }, h("li", null, "Tap the ", h("b", null, "Share"), " button in Safari"), h("li", null, "Choose ", h("b", null, "Add to Home Screen")), h("li", null, "Open it from the new icon")),
  ]);
}
