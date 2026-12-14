// The vertical swipe feed.
import { h, toast, sheet, haptic } from "./ui.js";
import { C, unlockChildren } from "./content.js";
import { store, today } from "./store.js";
import { review } from "./fsrs.js";
import { Session, ensureGoal } from "./scheduler.js";
import { renderCard, fluentMs } from "./cards.js";
import { nav } from "./nav.js";

let session = null;
let root, feedEl, topEl, goalBar, goalTxt, comboEl, focusBtn;
let ctls = [];
let active = -1;
let io = null;
let pruneTimer = null;

export function isSaved(pid) { return store.s.saved.includes(pid); }
export function saveToggle(pid) {
  const s = store.s.saved;
  const i = s.indexOf(pid);
  if (i >= 0) { s.splice(i, 1); toast("Removed from Code queue"); }
  else { s.unshift(pid); toast("Saved to your Code queue ❤️"); }
  store.save();
  return i < 0;
}

const api = {
  isSaved, saveToggle,
  openSolution: (model) => nav.openSolution(model.pid, model.cardId),
  openCode: (pid) => nav.openProblem(pid, "code"),
  openPattern: (pat) => nav.openPattern(pat),
  grade,
};

let answeredThisSession = 0;
function grade(model, { correct, ms = 0, g, skipped, speed }) {
  const s = store.s;
  const day = today();
  const fluent = !skipped && correct && ms < fluentMs(model.kind);
  if (model.cardId) {
    let grade = g;
    if (!grade) grade = !correct ? 1 : ms < fluentMs(model.kind) * 0.4 ? 4 : fluent ? 3 : 2;
    if (skipped) grade = 1;
    const prev = s.cards[model.cardId];
    const first = !prev || !prev.reps;
    s.cards[model.cardId] = review(prev, grade);
    if (first) {
      unlockChildren(model.cardId);
      if (C.card[model.cardId].intro && !model.practice && !model.boss) day.fresh++;
    }
    day.n++;
    if (correct) day.ok++;
    if (model.kind === "id" && correct && ms) { day.idMs += ms; day.idN++; }
    s.log.push([Date.now(), model.cardId, grade, Math.round(ms)]);
    if (s.log.length > 3000) s.log.splice(0, s.log.length - 3000);
  } else {
    day.drills = (day.drills || 0) + 1;
  }
  let xp = 0;
  if (speed != null) {
    xp = speed * 8;
  } else if (correct && !skipped) {
    session.combo++;
    xp = 10 + (fluent ? 5 : 0) + Math.min(10, session.combo - 1);
    if (model.boss) xp *= 3;
  } else {
    if (session.combo >= 5) toast(`Combo of ${session.combo} ended`);
    session.combo = 0;
  }
  if (session.combo > s.stats.bestCombo) s.stats.bestCombo = session.combo;
  day.xp += xp;
  s.stats.xp = (s.stats.xp || 0) + xp;
  if (skipped) toast("Skipped: it'll come back soon");
  store.save();
  updateTop();
  answeredThisSession++;
  nav.afterAnswers(answeredThisSession);
  return { xp, fluent, combo: session.combo };
}

function updateTop() {
  if (!goalBar) return;
  const d = ensureGoal();
  const pct = d.goal ? Math.min(1, d.n / d.goal) : 0;
  goalBar.style.width = pct * 100 + "%";
  goalTxt.textContent = d.n >= d.goal ? `Goal ✓ · ${d.n}` : `${d.n}/${d.goal}`;
  const c = session ? session.combo : 0;
  const prev = comboEl.dataset.v | 0;
  comboEl.textContent = "🔥 " + c;
  comboEl.dataset.v = c;
  comboEl.classList.toggle("zero", c === 0);
  if (c > prev && (c % 5 === 0 || c === 3)) {
    comboEl.classList.remove("pop");
    void comboEl.offsetWidth;
    comboEl.classList.add("pop");
    haptic("success");
  }
  const f = store.s.focus;
  focusBtn.innerHTML = "";
  if (f && C.pat[f]) {
    focusBtn.append(h("span", { class: "dot", "--pc": C.pat[f].color }), C.pat[f].short, h("span", { class: "x" }, "✕"));
  } else focusBtn.append("All patterns ▾");
}

function addCard() {
  const model = session.next();
  const ctl = renderCard(model, api);
  ctl.el.dataset.idx = ctls.length;
  ctls.push(ctl);
  feedEl.append(ctl.el);
  io.observe(ctl.el);
}

function setActive(i) {
  if (i === active) return;
  const prev = ctls[active];
  if (prev) {
    if (prev.gradeable && !prev.answered && i > active) prev.skip();
    else if (!prev.answered && i > active) prev.skip();
    prev.onInactive();
  }
  active = i;
  const cur = ctls[i];
  if (cur) cur.onActive();
  while (ctls.length - active < 3) addCard();
  schedulePrune();
}

// Keep the DOM small: drop cards far above the current one.
function schedulePrune() {
  clearTimeout(pruneTimer);
  pruneTimer = setTimeout(() => {
    const extra = active - 6;
    if (extra <= 0) return;
    let removedH = 0;
    for (let k = 0; k < extra; k++) {
      const c = ctls[k];
      if (!c || !c.el.isConnected) continue;
      removedH += c.el.offsetHeight;
      io.unobserve(c.el);
      c.el.remove();
    }
    ctls = ctls.slice(extra);
    ctls.forEach((c, k) => (c.el.dataset.idx = k));
    active -= extra;
    feedEl.scrollTop -= removedH;
  }, 900);
}

function openFocusSheet() {
  if (store.s.focus) { setFocus(null); return; }
  const list = h("div", { class: "list" });
  list.append(h("button", { class: "prow", onclick: () => { sh.close(); setFocus(null); } },
    h("span", { class: "dot", "--pc": "#fff" }), h("div", { class: "t" }, h("div", null, "All patterns, interleaved"), h("div", null, "Recommended: mixing patterns trains recognition"))));
  for (const p of C.patterns) {
    list.append(h("button", { class: "prow", onclick: () => { sh.close(); setFocus(p.id); } },
      h("span", { class: "dot", "--pc": p.color }), h("div", { class: "t" }, h("div", null, p.name), h("div", null, p.signals[0]))));
  }
  const sh = sheet("Focus on one pattern", list);
}

export function setFocus(pat) {
  store.s.focus = pat;
  store.save();
  rebuild();
  toast(pat ? "Focusing on " + C.pat[pat].name : "Back to all patterns");
}

function rebuild() {
  if (!root) return;
  const combo = session ? session.combo : 0;
  session = new Session();
  session.combo = combo;
  ctls.forEach((c) => io.unobserve(c.el));
  ctls = [];
  active = -1;
  feedEl.innerHTML = "";
  feedEl.scrollTop = 0;
  addCard(); addCard(); addCard();
  requestAnimationFrame(() => setActive(0));
  updateTop();
}

export function mountFeed(container) {
  if (root) { container.append(root); updateTop(); ctls[active]?.onActive(); return; }
  session = new Session();
  root = h("div", { class: "view", style: { padding: 0, overflow: "hidden" } });
  feedEl = h("div", { class: "feed" });
  goalBar = h("i");
  goalTxt = h("span", { class: "goal-txt" });
  comboEl = h("span", { class: "combo zero" }, "🔥 0");
  focusBtn = h("button", { class: "chip focus-chip", onclick: openFocusSheet });
  topEl = h("div", { class: "feed-top" },
    h("div", { class: "goalbar" }, goalBar),
    h("div", { class: "row" }, focusBtn, h("span", { class: "spacer" }), goalTxt, comboEl));
  root.append(feedEl, topEl);
  container.append(root);
  io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting && e.intersectionRatio >= 0.6) setActive(Number(e.target.dataset.idx));
    }
  }, { root: feedEl, threshold: [0.6] });
  addCard(); addCard(); addCard();
  requestAnimationFrame(() => setActive(0));
  updateTop();
  nav.refreshFeedTop = updateTop;
}

export function feedHidden() {
  ctls[active]?.onInactive();
}
