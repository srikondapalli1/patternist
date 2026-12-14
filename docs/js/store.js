// Persistent state in localStorage. Everything about your progress lives here.
const KEY = "patternist-v1";

export const DEFAULT_SETTINGS = { newPerDay: 15, recallDelay: 1.5, haptics: true };

function fresh() {
  return {
    v: 1,
    created: Date.now(),
    cards: {},     // cardId -> { s, d, due, last, reps, lapses }
    days: {},      // "YYYY-MM-DD" -> { n, ok, xp, fresh, goal, celebrated, idMs, idN }
    saved: [],     // problem ids queued for coding
    code: {},      // problem id -> { draft, passed, attempts, bestMs, lastAt }
    mocks: [],     // { pid, at, ms, passed, plan, checks }
    flags: {},     // cardId -> { at, note }
    settings: { ...DEFAULT_SETTINGS },
    stats: { bestCombo: 0, xp: 0 },
    seenIntro: false,
    focus: null,
    log: [],       // recent reviews: [t, cardId, grade, ms]
  };
}

let state;
try {
  state = JSON.parse(localStorage.getItem(KEY)) || fresh();
} catch (_) {
  state = fresh();
}
state = { ...fresh(), ...state, settings: { ...DEFAULT_SETTINGS, ...(state.settings || {}) } };

let timer = null;
function writeNow() {
  clearTimeout(timer);
  timer = null;
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch (e) {
    console.warn("save failed", e);
  }
}

export const store = {
  get s() { return state; },
  save() {
    if (!timer) timer = setTimeout(writeNow, 250);
  },
  flush: writeNow,
  replace(next) {
    state = { ...fresh(), ...next, settings: { ...DEFAULT_SETTINGS, ...(next.settings || {}) } };
    writeNow();
  },
  reset() {
    state = fresh();
    writeNow();
  },
  exportJSON() {
    return JSON.stringify({ app: "patternist", exportedAt: new Date().toISOString(), state }, null, 0);
  },
};

document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") writeNow(); });
window.addEventListener("pagehide", writeNow);

// Ask the browser not to evict our data (helps on iOS home-screen apps too).
if (navigator.storage && navigator.storage.persist) {
  navigator.storage.persisted().then((p) => { if (!p) navigator.storage.persist().catch(() => {}); }).catch(() => {});
}

export function todayKey(d = new Date()) {
  // Days roll over at 4am so late-night sessions count for the same day.
  const t = new Date(d.getTime() - 4 * 3600 * 1000);
  return t.getFullYear() + "-" + String(t.getMonth() + 1).padStart(2, "0") + "-" + String(t.getDate()).padStart(2, "0");
}

export function today() {
  const k = todayKey();
  if (!state.days[k]) state.days[k] = { n: 0, ok: 0, xp: 0, fresh: 0, goal: 0, celebrated: false, idMs: 0, idN: 0 };
  return state.days[k];
}

export function streak() {
  let n = 0;
  const d = new Date();
  // today counts if you've done something; otherwise the streak is still alive from yesterday
  if (!(state.days[todayKey(d)] && state.days[todayKey(d)].n > 0)) d.setDate(d.getDate() - 1);
  while (true) {
    const day = state.days[todayKey(d)];
    if (!day || day.n === 0) break;
    n++;
    d.setDate(d.getDate() - 1);
  }
  return n;
}
