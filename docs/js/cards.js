// Renders every kind of feed card. Each renderer returns a controller:
//   { el, gradeable, answered, onActive(), onInactive(), skip() }
import { h, haptic, highlight, codeBlock, shuffle, pick, fmtMs, ICONS, DIFF, confetti } from "./ui.js";
import { C } from "./content.js";
import { hasKey, openCoach } from "./ai.js";
import { speedRoundQuestions } from "./scheduler.js";
import { store, today, streak } from "./store.js";

const NEUTRAL = "#6b6b8a";
const COMPLEXITIES = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(n³)", "O(2ⁿ)", "O(n · 2ⁿ)", "O(n!)", "O(m·n)", "O(V + E)", "O(n log k)", "O(n · k)", "O(n + m)"];

const patColor = (id) => (id && C.pat[id] ? C.pat[id].color : NEUTRAL);
const patName = (id) => (C.pat[id] ? C.pat[id].name : id);

export function fluentMs(kind) {
  const d = (store.s.settings.recallDelay || 0) * 1000;
  return { id: d + 6000, sg: d + 5000, nm: 6000, cx: 8000, fl: 12000, bg: 15000, gen: 20000 }[kind] || 10000;
}

// Distractor patterns: the trap first, then commonly-confused patterns, then random.
function patternOptions(correct, trap, n = 4) {
  const opts = [correct];
  const add = (p) => { if (p && !opts.includes(p) && C.pat[p] && opts.length < n) opts.push(p); };
  add(trap);
  shuffle(C.confusers[correct] || []).forEach(add);
  shuffle(C.patterns.map((p) => p.id)).forEach(add);
  return shuffle(opts);
}

// ---------- Shell ----------
function shell(model, api, { badge, badgeCls, color, colored, rail = true }) {
  const card = h("section", { class: "card", "--cardc": colored ? color : NEUTRAL });
  const inner = h("div", { class: "card-in" });
  const head = h("div", { class: "card-head" });
  const tags = [];
  if (model.boss) tags.push(h("span", { class: "badge boss" }, "Boss ×3"));
  tags.push(h("span", { class: "badge " + (badgeCls || "") }, badge));
  if (model.flashback) tags.push(h("span", { class: "badge flash" }, "Flashback"));
  else if (model.practice) tags.push(h("span", { class: "badge practice" }, "Extra practice"));
  else if (model.isNew && model.card && model.card.intro) tags.push(h("span", { class: "badge new" }, "New"));
  head.append(...tags);
  const body = h("div", { class: "card-body" });
  const foot = h("div", { class: "card-foot" });
  inner.append(head, body, foot);
  card.append(inner);

  const q = model.pid ? C.prob[model.pid] : null;
  if (rail && q) {
    const saveBtn = h("button", { class: api.isSaved(q.id) ? "saved" : "", "aria-label": "Save to Code queue",
      onclick: () => { const on = api.saveToggle(q.id); saveBtn.classList.toggle("saved", on); haptic(); } },
      h("span", { class: "ic", html: `<svg viewBox="0 0 24 24">${ICONS.heart}</svg>` }), "Save");
    const ansBtn = h("button", { "aria-label": "Show answer", onclick: () => api.openSolution(model) },
      h("span", { class: "ic", html: `<svg viewBox="0 0 24 24">${ICONS.bulb}</svg>` }), "Answer");
    const codeBtn = h("button", { "aria-label": "Code it", onclick: () => api.openCode(q.id) },
      h("span", { class: "ic", html: `<svg viewBox="0 0 24 24">${ICONS.code}</svg>` }), "Code");
    card._rail = h("div", { class: "rail" }, saveBtn, ansBtn, codeBtn);
    body.append(card._rail);
    card._saveBtn = saveBtn;
  }

  // Double-tap = save, long-press = answer
  let lastTap = 0, pressTimer = null, startXY = null;
  const ignore = (t) => t.closest("button, a, .opt, .pz-line, .tap .ln, input, textarea, .fulltext, .more-btn");
  card.addEventListener("pointerdown", (e) => {
    if (ignore(e.target)) return;
    startXY = [e.clientX, e.clientY];
    clearTimeout(pressTimer);
    pressTimer = setTimeout(() => {
      pressTimer = null;
      haptic();
      if (q) api.openSolution(model); else if (model.pat) api.openPattern(model.pat);
    }, 550);
  });
  const cancel = () => { clearTimeout(pressTimer); pressTimer = null; };
  card.addEventListener("pointermove", (e) => {
    if (startXY && Math.hypot(e.clientX - startXY[0], e.clientY - startXY[1]) > 10) cancel();
  });
  card.addEventListener("pointercancel", cancel);
  card.addEventListener("pointerup", (e) => {
    const wasPress = pressTimer !== null;
    cancel();
    if (!wasPress || ignore(e.target)) return;
    const now = Date.now();
    if (now - lastTap < 320) {
      lastTap = 0;
      if (q) {
        if (!api.isSaved(q.id)) {
          api.saveToggle(q.id);
          card._saveBtn && card._saveBtn.classList.add("saved");
        }
        haptic("success");
        const burst = h("div", { class: "heart-burst" }, "❤️");
        card.append(burst);
        setTimeout(() => burst.remove(), 800);
      }
    } else lastTap = now;
  });
  card.addEventListener("contextmenu", (e) => e.preventDefault());

  const setColor = (c) => card.style.setProperty("--cardc", c);
  return { card, inner, head, body, foot, q, setColor };
}

// ---------- Timer ring ----------
function timerRing(limit) {
  const r = 10, c = 2 * Math.PI * r;
  const el = h("span", { html: `<svg class="ring" viewBox="0 0 26 26"><circle class="bg" cx="13" cy="13" r="${r}"/><circle class="fg" cx="13" cy="13" r="${r}" stroke-dasharray="${c}" stroke-dashoffset="0"/></svg>` });
  const svg = el.firstChild, fg = svg.querySelector(".fg");
  let t0 = 0, raf = 0, running = false;
  const tick = () => {
    const e = performance.now() - t0;
    const f = Math.min(1, e / limit);
    fg.setAttribute("stroke-dashoffset", String(c * f));
    if (f >= 1) svg.classList.add("late");
    if (running && f < 1) raf = requestAnimationFrame(tick);
  };
  return {
    el: svg,
    start() { if (running) return; t0 = performance.now(); running = true; raf = requestAnimationFrame(tick); },
    stop() { running = false; cancelAnimationFrame(raf); return performance.now() - t0; },
    elapsed() { return running ? performance.now() - t0 : 0; },
    get started() { return t0 > 0; },
  };
}

// ---------- Multiple choice ----------
function mcq(s, { labels, answer, mono, one, onPick }) {
  const grid = h("div", { class: "opts" + (one || mono ? " one" : "") });
  const btns = labels.map((lab, i) =>
    h("button", { class: "opt" + (mono ? " code" : ""), onclick: () => choose(i) }, lab));
  grid.append(...btns);
  let done = false;
  function choose(i) {
    if (done) return;
    done = true;
    const ok = i === answer;
    btns.forEach((b, j) => b.classList.add(j === answer ? "right" : j === i ? "wrong" : "dim"));
    haptic(ok ? "success" : "error");
    onPick(i, ok);
  }
  return { el: grid, lock() { done = true; }, get done() { return done; }, markAnswer() { btns[answer].classList.add("right"); btns.forEach((b, j) => j !== answer && b.classList.add("dim")); } };
}

function verdict(ok, text, meta) {
  return h("div", { class: "verdict " + (ok ? "ok" : "no") },
    h("span", { class: "ic" }, ok ? "✓" : "✕"), h("span", null, text), meta ? h("span", { class: "meta", html: meta }) : null);
}
const box = (label, content, cls = "") => h("div", { class: "rv-box " + cls }, h("span", { class: "lbl" }, label), content);
const swipeHint = () => h("div", { class: "swipe-hint" }, "Swipe up for the next one ↑");

function metaLine(res) {
  if (!res || res.ms == null) return "";
  let s = fmtMs(Math.round(res.ms));
  if (res.fluent) s = `<span class="fluent">⚡ ${s}</span>`;
  if (res.xp) s += ` · +${res.xp} XP`;
  return s;
}

function hookBlock(q, { md } = {}) {
  const wrap = h("div");
  const full = h("div", { class: "fulltext hidden" }, q.body);
  const more = h("button", { class: "more-btn", onclick: () => { full.classList.toggle("hidden"); more.textContent = full.classList.contains("hidden") ? "Read full problem ▾" : "Hide ▴"; } }, "Read full problem ▾");
  wrap.append(h("div", { class: "kicker" }, DIFF[q.diff]), h("p", { class: "hook" + (md ? " md" : "") }, q.hook), more, full);
  return wrap;
}

// After answering: let the card scroll, align content to the top.
function settle(s) {
  s.body.classList.add("top", "settled");
  if (s.card._rail && !s.card._rail.classList.contains("row-mode")) {
    s.card._rail.classList.add("row-mode");
    s.inner.append(s.card._rail);
  }
  const hook = s.body.querySelector(".hook");
  if (hook) hook.classList.add("md");
}

// Think-first panel: options appear after a short pause (or a tap).
function thinkFirst(foot, delayMs, label, onReveal) {
  if (!delayMs) { onReveal(); return { start() {}, stop() {} }; }
  const bar = h("div", { class: "bar" });
  const panel = h("button", { class: "think", onclick: () => reveal() },
    h("div", null, label, h("small", null, "Name it in your head first · tap to show options")), bar);
  foot.append(panel);
  let t = null, done = false;
  function reveal() {
    if (done) return;
    done = true;
    clearTimeout(t);
    panel.remove();
    onReveal();
  }
  return {
    start() {
      if (done) return;
      bar.animate([{ transform: "scaleX(1)" }, { transform: "scaleX(0)" }], { duration: delayMs, fill: "forwards" });
      t = setTimeout(reveal, delayMs);
    },
    stop() { clearTimeout(t); },
  };
}

// "Explain" button shown on a wrong answer when the AI coach is set up.
function explainBtn(q, picked) {
  if (!hasKey() || !picked || picked === q.pat) return null;
  const right = C.pat[q.pat], wrong = C.pat[picked];
  return h("button", { class: "btn sm block ai-cta", style: { marginTop: "8px" }, onclick: (e) => {
    e.stopPropagation();
    openCoach({
      title: "✦ Why " + right.short + "?",
      context: `Problem: ${q.lc}. ${q.title}\nStatement: ${q.body}\nCorrect pattern: ${right.name}\nKey insight: ${q.ins}\nSignals: ${q.sig.join("; ")}`,
      prompt: `In a pattern-recognition drill I guessed "${wrong.name}" but the answer is "${right.name}". In under 90 words: what in the problem statement should have tipped me off, and why doesn't ${wrong.name} fit here? End with a one-line rule of thumb.`,
      promptLabel: `Why ${right.short}, not ${wrong.short}?`,
      effort: "low",
      fallback: () => h("div", null, right.when),
    });
  } }, `✦ Why ${right.short}, not ${wrong.short}?`);
}

// ---------- Card: which pattern? ----------
function cardId(model, api) {
  const q = C.prob[model.pid];
  const s = shell(model, api, { badge: "Which pattern?", color: patColor(q.pat) });
  s.body.prepend(hookBlock(q));
  const ring = timerRing(fluentMs("id"));
  s.head.append(ring.el);
  const opts = patternOptions(q.pat, q.trap && q.trap[0]);
  const ctl = { el: s.card, gradeable: true, answered: false };
  let choice;
  const think = thinkFirst(s.foot, store.s.settings.recallDelay * 1000, "Which pattern?", () => {
    choice = mcq(s, {
      labels: opts.map((p) => C.pat[p].short), answer: opts.indexOf(q.pat),
      onPick: (i, ok) => finish(ok, opts[i]),
    });
    s.foot.append(choice.el);
  });
  function finish(ok, picked, skipped) {
    ctl.answered = true;
    const ms = ring.stop();
    const res = api.grade(model, { correct: ok, ms, skipped });
    s.setColor(q.pat ? C.pat[q.pat].color : NEUTRAL);
    setTimeout(() => {
      settle(s);
      s.foot.innerHTML = "";
      const p = C.pat[q.pat];
      const parts = [
        verdict(ok, skipped ? "Skipped" : ok ? p.name : "It's " + p.name, skipped ? "" : metaLine(res)),
        h("div", { class: "kicker", style: { marginTop: "-2px" } }, `#${q.lc} ${q.title}`),
        box("Signal", q.sig.join(" · ")),
        box("Key insight", q.ins),
      ];
      if (!ok && picked && q.trap && picked === q.trap[0]) parts.push(box("Why not " + C.pat[picked].short, q.trap[1], "why"));
      else if (!ok && picked && C.pat[picked]) parts.push(box("You picked " + C.pat[picked].short, C.pat[picked].when, "why"));
      if (!ok && !skipped) parts.push(explainBtn(q, picked));
      parts.push(swipeHint());
      s.foot.append(h("div", { class: "reveal", "--pc": p.color }, parts));
    }, skipped ? 0 : 380);
  }
  ctl.onActive = () => { ring.start(); think.start(); };
  ctl.onInactive = () => think.stop();
  ctl.skip = () => { if (!ctl.answered) { think.stop(); if (choice) choice.lock(); finish(false, null, true); } };
  return ctl;
}

// ---------- Card: signal → pattern ----------
function cardSignal(model, api) {
  const p = C.pat[model.pat];
  const sig = p.signals[model.card.i];
  const s = shell(model, api, { badge: "Signal", color: p.color });
  s.body.prepend(h("div", null, h("div", { class: "kicker" }, "You notice…"), h("div", { class: "quote" }, sig)));
  const ring = timerRing(fluentMs("sg"));
  s.head.append(ring.el);
  const opts = patternOptions(p.id, null);
  const ctl = { el: s.card, gradeable: true, answered: false };
  let choice;
  const think = thinkFirst(s.foot, store.s.settings.recallDelay * 1000, "Which pattern does this point to?", () => {
    choice = mcq(s, { labels: opts.map((x) => C.pat[x].short), answer: opts.indexOf(p.id), onPick: (i, ok) => finish(ok) });
    s.foot.append(choice.el);
  });
  function finish(ok, skipped) {
    ctl.answered = true;
    const res = api.grade(model, { correct: ok, ms: ring.stop(), skipped });
    s.setColor(p.color);
    setTimeout(() => {
      settle(s);
      s.foot.innerHTML = "";
      s.foot.append(h("div", { class: "reveal", "--pc": p.color },
        verdict(ok, skipped ? "Skipped" : ok ? p.name : "It's " + p.name, skipped ? "" : metaLine(res)),
        box("When to use it", p.when), swipeHint()));
    }, skipped ? 0 : 380);
  }
  ctl.onActive = () => { ring.start(); think.start(); };
  ctl.onInactive = () => think.stop();
  ctl.skip = () => { if (!ctl.answered) { think.stop(); choice && choice.lock(); finish(false, true); } };
  return ctl;
}

// ---------- Card: near miss ----------
function cardNear(model, api) {
  const q = C.prob[model.pid];
  const [trap, why] = q.trap;
  const s = shell(model, api, { badge: "Near miss", color: patColor(q.pat) });
  s.body.prepend(hookBlock(q));
  const ring = timerRing(fluentMs("nm"));
  s.head.append(ring.el);
  const opts = shuffle([q.pat, trap]);
  const ctl = { el: s.card, gradeable: true, answered: false };
  s.foot.append(h("div", { class: "kicker", style: { textAlign: "center" } }, `${C.pat[opts[0]].short} or ${C.pat[opts[1]].short}?`));
  const choice = mcq(s, { labels: opts.map((x) => C.pat[x].name), answer: opts.indexOf(q.pat), onPick: (i, ok) => finish(ok, false, opts[i]) });
  s.foot.append(choice.el);
  function finish(ok, skipped, picked) {
    ctl.answered = true;
    const res = api.grade(model, { correct: ok, ms: ring.stop(), skipped });
    s.setColor(C.pat[q.pat].color);
    setTimeout(() => {
      settle(s);
      s.foot.innerHTML = "";
      s.foot.append(h("div", { class: "reveal", "--pc": C.pat[q.pat].color },
        verdict(ok, skipped ? "Skipped" : C.pat[q.pat].name, skipped ? "" : metaLine(res)),
        h("div", { class: "kicker" }, `#${q.lc} ${q.title}`),
        box("Why not " + C.pat[trap].short, why, "why"), box("Key insight", q.ins),
        !ok && !skipped ? explainBtn(q, picked) : null, swipeHint()));
    }, skipped ? 0 : 380);
  }
  ctl.onActive = () => ring.start();
  ctl.skip = () => { if (!ctl.answered) { choice.lock(); finish(false, true); } };
  return ctl;
}

// ---------- Card: complexity ----------
function cardCx(model, api) {
  const q = C.prob[model.pid];
  const s = shell(model, api, { badge: "Big-O", color: patColor(q.pat), colored: true });
  s.body.prepend(h("div", null,
    h("div", { class: "kicker" }, `#${q.lc} ${q.title}`),
    h("p", { class: "hook md" }, q.hook),
    h("div", { class: "context" }, h("b", null, C.pat[q.pat].short + ": "), q.ins)));
  const ring = timerRing(fluentMs("cx"));
  s.head.append(ring.el);
  const wrong = shuffle(COMPLEXITIES.filter((c) => c !== q.tc && !q.tc.includes(c))).slice(0, 3);
  const opts = shuffle([q.tc, ...wrong]);
  const ctl = { el: s.card, gradeable: true, answered: false };
  s.foot.append(h("div", { class: "kicker", style: { textAlign: "center" } }, "Time complexity of this approach?"));
  const choice = mcq(s, { labels: opts, answer: opts.indexOf(q.tc), onPick: (i, ok) => finish(ok) });
  s.foot.append(choice.el);
  function finish(ok, skipped) {
    ctl.answered = true;
    const res = api.grade(model, { correct: ok, ms: ring.stop(), skipped });
    setTimeout(() => {
      settle(s);
      s.foot.innerHTML = "";
      s.foot.append(h("div", { class: "reveal" },
        verdict(ok, skipped ? "Skipped" : "Time " + q.tc, skipped ? "" : metaLine(res)),
        box("Time · Space", `${q.tc} time · ${q.sc} space`), swipeHint()));
    }, skipped ? 0 : 380);
  }
  ctl.onActive = () => ring.start();
  ctl.skip = () => { if (!ctl.answered) { choice.lock(); finish(false, true); } };
  return ctl;
}

// ---------- Card: key insight (self-graded) ----------
function cardInsight(model, api) {
  const q = C.prob[model.pid];
  const s = shell(model, api, { badge: "Key insight", color: patColor(q.pat), colored: true });
  s.body.prepend(h("div", null, h("div", { class: "kicker" }, `#${q.lc} ${q.title} · ${C.pat[q.pat].short}`), h("p", { class: "hook" }, q.hook)));
  const ctl = { el: s.card, gradeable: true, answered: false };
  const t0 = { v: 0 };
  const revealBtn = h("button", { class: "think", onclick: () => reveal() },
    h("div", null, "What's the trick that makes it efficient?", h("small", null, "Say it in one sentence, then tap to check")));
  s.foot.append(revealBtn);
  let revealed = false;
  function reveal() {
    if (revealed) return;
    revealed = true;
    haptic();
    settle(s);
    s.foot.innerHTML = "";
    const g3 = h("div", { class: "grade3" },
      h("button", { class: "opt g1", onclick: () => done(1) }, "Missed it"),
      h("button", { class: "opt g2", onclick: () => done(2) }, "Partly"),
      h("button", { class: "opt g3", onclick: () => done(3) }, "Nailed it"));
    s.foot.append(h("div", { class: "reveal" }, box("Key insight", q.ins), box("Complexity", `${q.tc} time · ${q.sc} space`), g3));
  }
  function done(g, skipped) {
    if (ctl.answered) return;
    ctl.answered = true;
    const res = api.grade(model, { correct: g >= 2, g, ms: performance.now() - t0.v, skipped, selfGraded: true });
    if (!revealed) { revealed = true; settle(s); s.foot.innerHTML = ""; s.foot.append(h("div", { class: "reveal" }, box("Key insight", q.ins))); }
    const g3 = s.foot.querySelector(".grade3");
    if (g3) g3.replaceWith(verdict(g >= 2, skipped ? "Skipped" : g === 3 ? "Nice." : g === 2 ? "Getting there" : "It'll come back soon", skipped ? "" : (res && res.xp ? `+${res.xp} XP` : "")));
    s.foot.querySelector(".reveal")?.append(swipeHint());
  }
  ctl.onActive = () => { t0.v = performance.now(); };
  ctl.skip = () => { if (!ctl.answered) done(1, true); };
  return ctl;
}

// ---------- Card: Parsons (rebuild the solution) ----------
function cardParsons(model, api) {
  const q = C.prob[model.pid];
  const s = shell(model, api, { badge: "Rebuild it", color: patColor(q.pat), colored: true });
  const lines = q.sol.split("\n").filter((l) => l.trim());
  const fixed = q.design ? 1 : 2; // class + def lines are given
  const target = lines.slice(fixed);
  s.body.classList.add("top");
  s.inner.style.overflowY = "auto";
  s.body.append(h("div", null,
    h("div", { class: "kicker" }, `#${q.lc} ${q.title} · ${C.pat[q.pat].short}`),
    h("p", { class: "hook md" }, q.hook),
    h("div", { class: "kicker", style: { marginTop: "10px" } }, "Tap the lines in order")));
  const placedEl = h("div", { class: "pz-area" });
  const poolEl = h("div", { class: "pz-area", style: { marginTop: "12px" } });
  lines.slice(0, fixed).forEach((l) => placedEl.append(h("div", { class: "pz-line" }, l)));
  const pool = shuffle(target.map((t, i) => ({ t, i })));
  const placed = [];
  const ctl = { el: s.card, gradeable: true, answered: false };
  const t0 = { v: 0 };
  function render() {
    placedEl.querySelectorAll(".placed").forEach((n) => n.remove());
    placed.forEach((it, k) => placedEl.append(h("button", { class: "pz-line placed", onclick: () => { if (ctl.answered) return; placed.splice(k, 1); pool.push(it); render(); } }, it.t)));
    poolEl.innerHTML = "";
    pool.forEach((it, k) => poolEl.append(h("button", { class: "pz-line", onclick: () => { pool.splice(k, 1); placed.push(it); haptic(); render(); if (!pool.length) check(); } }, it.t.trimStart())));
  }
  function check(skipped) {
    ctl.answered = true;
    const ok = !skipped && placed.every((it, k) => it.t === target[k]);
    const res = api.grade(model, { correct: ok, ms: performance.now() - t0.v, skipped, g: ok ? 3 : 1 });
    placedEl.querySelectorAll(".placed").forEach((n, k) => n.classList.add(placed[k] && placed[k].t === target[k] ? "right" : "wrong"));
    poolEl.innerHTML = "";
    s.foot.innerHTML = "";
    s.foot.append(h("div", { class: "reveal" },
      verdict(ok, skipped ? "Skipped" : ok ? "Perfect order" : "Not quite", skipped ? "" : metaLine(res)),
      ok ? null : box("Correct solution", codeBlock(q.sol)),
      box("Key insight", q.ins), swipeHint()));
  }
  render();
  s.body.append(placedEl, poolEl);
  ctl.onActive = () => { t0.v = performance.now(); };
  ctl.skip = () => { if (!ctl.answered) check(true); };
  return ctl;
}

// ---------- Template cards: fill-in and bug spot ----------
function cardFill(model, api) {
  const p = C.pat[model.pat];
  const kl = p.keylines[model.card.k];
  const s = shell(model, api, { badge: "Fill the gap", color: p.color, colored: true });
  const lines = p.template.split("\n");
  const idx = lines.findIndex((l) => l.trim() === kl.line.trim());
  const indent = lines[idx].match(/^\s*/)[0];
  const blk = codeBlock(p.template);
  const lnEl = blk.children[idx];
  lnEl.classList.add("blank");
  lnEl.innerHTML = indent.replace(/ /g, "&nbsp;") + "<span style='opacity:.6'>▢▢▢▢▢▢</span>";
  s.body.classList.add("top");
  s.inner.style.overflowY = "auto";
  s.body.append(h("div", null, h("div", { class: "kicker" }, p.name + " template"), blk));
  const ring = timerRing(fluentMs("fl"));
  s.head.append(ring.el);
  const opts = shuffle([kl.line, ...kl.wrong]);
  const ctl = { el: s.card, gradeable: true, answered: false };
  const choice = mcq(s, { labels: opts, answer: opts.indexOf(kl.line), mono: true, onPick: (i, ok) => finish(ok) });
  s.foot.append(choice.el);
  function finish(ok, skipped) {
    ctl.answered = true;
    const res = api.grade(model, { correct: ok, ms: ring.stop(), skipped });
    lnEl.innerHTML = indent.replace(/ /g, "&nbsp;") + highlight(kl.line);
    lnEl.classList.remove("blank");
    lnEl.classList.add("right");
    setTimeout(() => {
      s.foot.innerHTML = "";
      s.foot.append(h("div", { class: "reveal" }, verdict(ok, skipped ? "Skipped" : ok ? "Exactly" : "Not that one", skipped ? "" : metaLine(res)), box("Why", kl.why), swipeHint()));
    }, skipped ? 0 : 380);
  }
  ctl.onActive = () => ring.start();
  ctl.skip = () => { if (!ctl.answered) { choice.lock(); finish(false, true); } };
  return ctl;
}

function cardBug(model, api) {
  const p = C.pat[model.pat];
  const kl = p.keylines[model.card.k];
  const s = shell(model, api, { badge: "Spot the bug", color: p.color, colored: true });
  const lines = p.template.split("\n");
  const idx = lines.findIndex((l) => l.trim() === kl.line.trim());
  const indent = lines[idx].match(/^\s*/)[0];
  const bad = pick(kl.wrong);
  const buggy = lines.slice();
  buggy[idx] = indent + bad;
  const blk = codeBlock(buggy.join("\n"), { tap: true });
  s.body.classList.add("top");
  s.inner.style.overflowY = "auto";
  s.body.append(h("div", null, h("div", { class: "kicker" }, p.name + " · one line is wrong. Tap it."), blk));
  const ring = timerRing(fluentMs("bg"));
  s.head.append(ring.el);
  const ctl = { el: s.card, gradeable: true, answered: false };
  [...blk.children].forEach((ln, i) => {
    if (!lines[i].trim()) return;
    ln.addEventListener("click", () => {
      if (ctl.answered) return;
      const ok = i === idx;
      if (!ok) ln.classList.add("wrong");
      haptic(ok ? "success" : "error");
      finish(ok);
    });
  });
  function finish(ok, skipped) {
    ctl.answered = true;
    const res = api.grade(model, { correct: ok, ms: ring.stop(), skipped });
    blk.children[idx].classList.add(ok ? "right" : "wrong");
    s.foot.innerHTML = "";
    s.foot.append(h("div", { class: "reveal" },
      verdict(ok, skipped ? "Skipped" : ok ? "Found it" : "The bug was line " + (idx + 1), skipped ? "" : metaLine(res)),
      box("Should be", h("code", { style: { fontFamily: "var(--mono)", fontSize: "13px" }, html: highlight(kl.line) })),
      box("Why", kl.why), swipeHint()));
  }
  ctl.onActive = () => ring.start();
  ctl.skip = () => { if (!ctl.answered) finish(false, true); };
  return ctl;
}

// ---------- Generated drill ----------
function cardGen(model, api) {
  const d = model.drill;
  const color = patColor(d.pat);
  const s = shell(model, api, { badge: d.badge, color, colored: true, rail: false });
  s.body.classList.add("top");
  const parts = [h("p", { class: "hook md" }, d.prompt)];
  if (d.viz) parts.push(d.viz());
  if (d.code) parts.push(h("div", { style: { marginTop: "12px" } }, codeBlock(d.code)));
  s.body.append(h("div", null, ...parts));
  const ring = timerRing(fluentMs("gen"));
  s.head.append(ring.el);
  const ctl = { el: s.card, gradeable: false, answered: false };
  const choice = mcq(s, { labels: d.options, answer: d.answer, mono: d.mono, onPick: (i, ok) => finish(ok) });
  s.foot.append(choice.el);
  function finish(ok) {
    ctl.answered = true;
    const res = api.grade(model, { correct: ok, ms: ring.stop() });
    setTimeout(() => {
      s.inner.style.overflowY = "auto";
      const keep = s.foot.querySelector(".opts");
      s.foot.innerHTML = "";
      if (keep) { keep.querySelectorAll(".dim").forEach((b) => b.remove()); s.foot.append(keep); }
      s.foot.append(h("div", { class: "reveal", style: { marginTop: "10px" } }, verdict(ok, ok ? "Correct" : "Not quite", metaLine(res)), box("How", d.explain), swipeHint()));
    }, 380);
  }
  ctl.onActive = () => ring.start();
  ctl.skip = () => { if (!ctl.answered) { choice.lock(); ctl.answered = true; } };
  return ctl;
}

// ---------- Speed round ----------
function cardSpeed(model, api) {
  const s = shell(model, api, { badge: "⚡ Speed round", color: "#f59e0b", colored: true, rail: false });
  const qs = speedRoundQuestions();
  const ctl = { el: s.card, gradeable: false, answered: false };
  const intro = h("div", null,
    h("p", { class: "hook" }, `${qs.length} problems. 5 seconds each.`),
    h("p", { class: "muted" }, "Name the pattern as fast as you can. Bonus XP for every hit."));
  s.body.append(intro);
  const start = h("button", { class: "btn primary block", style: { minHeight: "58px", fontSize: "18px" }, onclick: () => run() }, "Start");
  s.foot.append(start);
  let score = 0, totalMs = 0;
  function run() {
    haptic();
    let i = 0;
    const next = () => {
      if (i >= qs.length) return end();
      const q = qs[i++];
      s.body.innerHTML = "";
      s.foot.innerHTML = "";
      s.body.append(h("div", null, h("div", { class: "kicker" }, `${i} / ${qs.length}`), h("p", { class: "hook" }, q.hook)));
      const bar = h("div", { class: "goalbar", style: { margin: "0 0 12px" } }, h("i", { style: { width: "100%", transition: "width 5s linear" } }));
      const opts = patternOptions(q.pat, q.trap && q.trap[0]);
      const t0 = performance.now();
      let to;
      const m = mcq(s, { labels: opts.map((p) => C.pat[p].short), answer: opts.indexOf(q.pat), onPick: (j, ok) => {
        clearTimeout(to);
        if (ok) { score++; totalMs += performance.now() - t0; }
        setTimeout(next, ok ? 350 : 900);
      } });
      s.foot.append(bar, m.el);
      requestAnimationFrame(() => requestAnimationFrame(() => { bar.firstChild.style.width = "0%"; }));
      to = setTimeout(() => { m.lock(); m.markAnswer(); haptic("error"); setTimeout(next, 900); }, 5000);
    };
    next();
  }
  function end() {
    ctl.answered = true;
    const res = api.grade(model, { correct: score >= 3, ms: totalMs, speed: score });
    s.body.innerHTML = "";
    s.foot.innerHTML = "";
    if (score >= 4) confetti();
    s.body.append(h("div", null, h("p", { class: "hook" }, `${score} / ${qs.length}`),
      h("p", { class: "muted" }, score ? `Average ${fmtMs(Math.round(totalMs / Math.max(1, score)))} per correct answer · +${res.xp} XP` : "Tough round. These will keep coming back.")));
    s.foot.append(swipeHint());
  }
  ctl.onActive = () => {};
  ctl.skip = () => {};
  return ctl;
}

// ---------- Intro + goal ----------
function cardIntro(model, api) {
  const s = shell(model, api, { badge: "Welcome", color: "#8b6cff", colored: true, rail: false });
  const row = (icon, title, sub) => h("div", { class: "row", style: { alignItems: "flex-start", margin: "14px 0" } },
    h("div", { style: { fontSize: "26px", width: "36px", textAlign: "center" } }, icon),
    h("div", null, h("div", { style: { fontWeight: 700 } }, title), h("div", { class: "muted small" }, sub)));
  s.body.classList.add("top");
  s.inner.style.overflowY = "auto";
  s.body.append(h("div", null,
    h("p", { class: "hook" }, "Train your eye for interview patterns."),
    h("p", { class: "muted" }, "Short cards, spaced so they come back right before you'd forget. Works fully offline."),
    row("👆", "Think, then tap", "Name the pattern in your head before the options appear."),
    row("⬆️", "Swipe up for the next card", "Skipping counts as \"didn't know\", so it comes back sooner."),
    row("❤️", "Double-tap to save", "Saved problems land in your Code queue to solve later."),
    row("✋", "Hold for the full answer", "Problem, insight, complexity and solution code."),
  ));
  s.foot.append(swipeHint());
  const ctl = { el: s.card, gradeable: false, answered: true };
  ctl.onActive = () => {};
  ctl.onInactive = () => { store.s.seenIntro = true; store.save(); };
  ctl.skip = () => {};
  return ctl;
}

function cardGoal(model, api) {
  const s = shell(model, api, { badge: "Daily goal", color: "#34d399", colored: true, rail: false });
  const d = today();
  const acc = d.n ? Math.round((100 * d.ok) / d.n) : 0;
  s.body.append(h("div", null,
    h("div", { style: { fontSize: "64px" } }, "🎯"),
    h("p", { class: "hook" }, "Daily goal cleared."),
    h("p", { class: "muted" }, `${d.n} cards · ${acc}% correct · ${d.xp} XP · 🔥 ${streak()} day streak`),
    h("p", { class: "muted" }, "Everything due today is done. Keep swiping for bonus practice, or call it a day.")));
  s.foot.append(swipeHint());
  const ctl = { el: s.card, gradeable: false, answered: true };
  ctl.onActive = () => { confetti(); haptic("success"); };
  ctl.skip = () => {};
  return ctl;
}

const RENDER = {
  id: cardId, sg: cardSignal, nm: cardNear, cx: cardCx, in: cardInsight, pz: cardParsons,
  fl: cardFill, bg: cardBug, gen: cardGen, speed: cardSpeed, intro: cardIntro, goal: cardGoal,
};

export function renderCard(model, api) {
  const fn = RENDER[model.kind];
  const ctl = fn(model, api);
  ctl.model = model;
  ctl.onInactive = ctl.onInactive || (() => {});
  return ctl;
}
