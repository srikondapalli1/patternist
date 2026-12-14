// Patterns tab: mastery overview + a learn page per pattern.
import { h, pushPage, codeBlock, ring, DIFF } from "./ui.js";
import { C, patternMastery, patternSeen, problemCount } from "./content.js";
import { store } from "./store.js";
import { nav } from "./nav.js";

export function renderPatternsTab(container) {
  const view = h("div", { class: "view" });
  const all = C.patterns.map((p) => patternMastery(p.id));
  const avg = all.reduce((a, b) => a + b, 0) / all.length;
  view.append(h("div", { class: "row", style: { alignItems: "flex-end" } },
    h("h1", { style: { flex: 1 } }, "Patterns"), ring(avg, "var(--accent)")));
  view.append(h("p", { class: "muted", style: { marginTop: "-6px" } }, "Rings fill as cards move into long-term memory. Tap a pattern to learn it or drill it."));
  const grid = h("div", { class: "pgrid" });
  C.patterns.forEach((p, i) => {
    const seen = patternSeen(p.id), total = problemCount(p.id);
    grid.append(h("button", { class: "pcard", "--pc": p.color, onclick: () => openPattern(p.id) },
      ring(all[i], p.color), h("div", { class: "nm" }, p.name), h("div", { class: "sub" }, `${seen}/${total} problems seen`)));
  });
  view.append(grid);
  container.append(view);
}

export function openPattern(pat) {
  const p = C.pat[pat];
  const body = h("div");
  body.append(h("div", { class: "phead", "--pc": p.color },
    h("div", { class: "row" }, h("h2", null, p.name), h("span", { class: "spacer" }), ring(patternMastery(p.id), p.color)),
    h("p", { class: "prose", style: { margin: "10px 0 0" } }, p.when)));
  body.append(h("button", { class: "btn primary block", style: { marginTop: "12px" }, onclick: () => { page.close(); nav.focusPattern(p.id); } }, "▶ Drill this pattern in the feed"));
  const sec = (title, ...els) => [h("h2", { style: { fontSize: "13px", textTransform: "uppercase", letterSpacing: ".08em", color: "var(--muted)", margin: "24px 0 8px" } }, title), ...els];
  body.append(...sec("Signals: when you see…", h("ul", { class: "clean prose" }, p.signals.map((s) => h("li", null, s)))));
  body.append(...sec("Template", codeBlock(p.template)));
  body.append(...sec("Gotchas", h("ul", { class: "clean prose" }, p.gotchas.map((s) => h("li", null, s)))));
  const probs = C.problems.filter((q) => q.pat === p.id);
  const list = h("div", { class: "list" });
  for (const q of probs) {
    const st = store.s.code[q.id];
    const seen = store.s.cards["id:" + q.id]?.reps;
    list.append(h("button", { class: "prow", onclick: () => nav.openProblem(q.id, "problem") },
      h("div", { class: "t" }, h("div", null, `${q.lc}. ${q.title}`), h("div", null, `${DIFF[q.diff]}${seen ? " · seen in feed" : ""}`)),
      st?.passed ? h("span", { class: "check" }, "✓") : null));
  }
  body.append(...sec(`Problems · ${probs.length}`, list));
  const confusers = (C.confusers[p.id] || []).slice(0, 3);
  if (confusers.length) {
    body.append(...sec("Often confused with", h("div", { class: "chips", style: { flexWrap: "wrap", margin: 0, padding: 0 } },
      confusers.map((c) => h("button", { class: "chip", onclick: () => openPattern(c) }, h("span", { class: "dot", "--pc": C.pat[c].color }), C.pat[c].name)))));
  }
  const page = pushPage({ title: p.name, body });
}
