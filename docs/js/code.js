// Code tab: problem list, problem page with an offline Python editor, mock interviews, solution sheet.
import { openCoach, problemContext } from "./ai.js";
import { h, toast, sheet, pushPage, highlight, codeBlock, haptic, confetti, fmtMs, fmtClock, DIFF, pick, confirmSheet } from "./ui.js";
import { C, exampleText } from "./content.js";
import { store } from "./store.js";
import { runTests, warmUp, onStatus } from "./runner.js";
import { isSaved, saveToggle } from "./feed.js";
import { nav } from "./nav.js";

const codeState = (pid) => (store.s.code[pid] = store.s.code[pid] || { draft: null, passed: false, attempts: 0 });

const metaOf = (q) => ({ fn: q.fn, argk: q.argk, retk: q.retk, cmp: q.cmp, design: q.design });

// ---------------- List ----------------
let filters = { q: "", status: "all", pat: null };

export function renderCodeTab(container) {
  const view = h("div", { class: "view" });
  view.append(h("h1", null, "Code"));
  view.append(h("button", { class: "hero", onclick: openMockSetup },
    h("b", null, "🎯 Mock interview"), h("span", null, "A problem you haven't seen, a timer, and no pattern hints. The honest test.")));

  const saved = store.s.saved.filter((id) => C.prob[id]);
  if (saved.length) {
    view.append(h("h2", null, `Your queue · ${saved.length}`));
    view.append(h("div", { class: "hscroll" }, saved.map((id) => {
      const q = C.prob[id];
      const st = store.s.code[id];
      return h("button", { class: "qcard", onclick: () => openProblem(id, "code") },
        h("div", null, q.title), h("div", { class: "row small muted", style: { marginTop: "6px" } },
          h("span", { class: "dot", "--pc": C.pat[q.pat].color }), C.pat[q.pat].short, h("span", { class: "spacer" }), st?.passed ? h("span", { class: "check" }, "✓") : DIFF[q.diff]));
    })));
  }

  view.append(h("h2", null, "All problems"));
  const search = h("input", { class: "input", type: "search", placeholder: "Search problems", value: filters.q, autocapitalize: "off", autocorrect: "off",
    oninput: (e) => { filters.q = e.target.value; renderList(); } });
  view.append(search);
  const statusChips = h("div", { class: "chips", style: { marginTop: "10px" } });
  const STAT = [["all", "All"], ["todo", "Unsolved"], ["done", "Solved ✓"], ["saved", "Saved ❤️"], ["E", "Easy"], ["M", "Medium"], ["H", "Hard"]];
  const drawStatus = () => {
    statusChips.innerHTML = "";
    STAT.forEach(([k, label]) => statusChips.append(h("button", { class: "chip" + (filters.status === k ? " on" : ""), onclick: () => { filters.status = k; drawStatus(); renderList(); } }, label)));
  };
  drawStatus();
  const patChips = h("div", { class: "chips", style: { marginTop: "8px" } });
  const drawPat = () => {
    patChips.innerHTML = "";
    patChips.append(h("button", { class: "chip" + (!filters.pat ? " on" : ""), onclick: () => { filters.pat = null; drawPat(); renderList(); } }, "All patterns"));
    C.patterns.forEach((p) => patChips.append(h("button", { class: "chip" + (filters.pat === p.id ? " on" : ""), onclick: () => { filters.pat = p.id; drawPat(); renderList(); } },
      h("span", { class: "dot", "--pc": p.color }), p.short)));
  };
  drawPat();
  view.append(statusChips, patChips);
  const list = h("div", { class: "list", style: { marginTop: "12px" } });
  view.append(list);

  function renderList() {
    list.innerHTML = "";
    const qq = filters.q.trim().toLowerCase();
    const rows = C.problems.filter((q) => {
      const st = store.s.code[q.id];
      if (filters.pat && q.pat !== filters.pat) return false;
      if (qq && !(q.title.toLowerCase().includes(qq) || String(q.lc) === qq)) return false;
      if (filters.status === "todo" && st?.passed) return false;
      if (filters.status === "done" && !st?.passed) return false;
      if (filters.status === "saved" && !isSaved(q.id)) return false;
      if ("EMH".includes(filters.status) && filters.status.length === 1 && q.diff !== filters.status) return false;
      return true;
    });
    if (!rows.length) list.append(h("p", { class: "muted" }, "Nothing matches."));
    rows.forEach((q) => list.append(problemRow(q)));
  }
  renderList();
  container.append(view);
}

function problemRow(q) {
  const st = store.s.code[q.id];
  return h("button", { class: "prow", onclick: () => openProblem(q.id, "problem") },
    h("span", { class: "dot", "--pc": C.pat[q.pat].color }),
    h("div", { class: "t" }, h("div", null, `${q.lc}. ${q.title}`), h("div", null, `${C.pat[q.pat].short} · ${DIFF[q.diff]}`)),
    st?.passed ? h("span", { class: "check" }, "✓") : null);
}

// ---------------- Editor ----------------
const KEYS = ["⇥", "⇤", "(", ")", "[", "]", "{", "}", ":", "=", "==", "!=", "<", ">", "+", "-", "*", "/", "//", "%", "_", ".", ",", "'", '"', "#",
  "self.", "return ", "for ", " in ", "range(", "len(", "if ", "elif ", "else:", "while ", "not ", " and ", " or ", "None", "True", "False",
  ".append(", ".pop()", "heapq.", "deque(", "defaultdict(", "Counter(", "min(", "max(", "enumerate(", "sorted(", 'float("inf")', "↶"];

function createEditor(initial, onChange) {
  const wrap = h("div", { class: "editor" });
  const inner = h("div", { class: "editor-inner" });
  const pre = h("pre", { "aria-hidden": "true" });
  const ta = h("textarea", { spellcheck: "false", autocapitalize: "off", autocorrect: "off", autocomplete: "off", wrap: "soft", "aria-label": "Code editor" });
  ta.value = initial;
  inner.append(pre, ta);
  wrap.append(inner);
  const paint = () => { pre.innerHTML = highlight(ta.value) + "\n"; };
  paint();

  function insert(text, back = 0) {
    ta.focus();
    const ok = document.execCommand && document.execCommand("insertText", false, text);
    if (!ok) {
      const s = ta.selectionStart, e = ta.selectionEnd;
      ta.setRangeText(text, s, e, "end");
      ta.dispatchEvent(new Event("input"));
    }
    if (back) { const p = ta.selectionStart - back; ta.setSelectionRange(p, p); }
  }
  function lineStart() { return ta.value.lastIndexOf("\n", ta.selectionStart - 1) + 1; }
  function indentLine(dir) {
    const ls = lineStart();
    ta.setSelectionRange(ls, ls);
    if (dir > 0) insert("    ");
    else {
      const m = ta.value.slice(ls).match(/^ {1,4}/);
      if (m) { ta.setSelectionRange(ls, ls + m[0].length); insert(""); if (!ta.value.slice(ls, ls + 1)) {} }
    }
  }

  ta.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.isComposing) {
      e.preventDefault();
      const ls = lineStart();
      const before = ta.value.slice(ls, ta.selectionStart);
      let ind = before.match(/^\s*/)[0];
      if (/:\s*(#.*)?$/.test(before)) ind += "    ";
      insert("\n" + ind);
    } else if (e.key === "Tab") {
      e.preventDefault();
      if (e.shiftKey) indentLine(-1); else insert("    ");
    } else if (e.key === "Backspace" && ta.selectionStart === ta.selectionEnd) {
      const ls = lineStart();
      const before = ta.value.slice(ls, ta.selectionStart);
      if (before.length >= 4 && /^ +$/.test(before) && before.length % 4 === 0) {
        e.preventDefault();
        ta.setSelectionRange(ta.selectionStart - 4, ta.selectionStart);
        insert("");
      }
    }
  });
  ta.addEventListener("input", () => {
    // iOS smart punctuation → plain ASCII (same length keeps the caret in place)
    if (/[“”‘’]/.test(ta.value)) {
      const p = ta.selectionStart;
      ta.value = ta.value.replace(/[“”]/g, '"').replace(/[‘’]/g, "'");
      ta.setSelectionRange(p, p);
    }
    paint();
    onChange(ta.value);
  });

  const bar = h("div", { class: "keybar" });
  KEYS.forEach((k) => {
    const b = h("button", { class: (k.length > 2 ? "w" : "") + (k === "⇥" || k === "⇤" || k === "↶" ? " ac" : "") }, k.trim() || k);
    b.addEventListener("pointerdown", (e) => e.preventDefault()); // keep the keyboard open
    b.addEventListener("click", () => {
      haptic();
      if (k === "⇥") return indentLine(1);
      if (k === "⇤") return indentLine(-1);
      if (k === "↶") { ta.focus(); document.execCommand && document.execCommand("undo"); paint(); onChange(ta.value); return; }
      if (k.endsWith("(")) return insert(k + ")", 1);
      if (k === "[" || k === "{") return insert(k + (k === "[" ? "]" : "}"), 1);
      insert(k);
    });
    bar.append(b);
  });

  return {
    el: wrap, bar, ta,
    get value() { return ta.value; },
    set(v) { ta.value = v; paint(); onChange(v); },
  };
}

// Keep a page sized to the visible area when the iOS keyboard is open.
function fitToViewport(page) {
  const vv = window.visualViewport;
  if (!vv) return () => {};
  const fit = () => {
    page.style.height = vv.height + "px";
    page.style.top = vv.offsetTop + "px";
    document.body.classList.toggle("kb", vv.height < window.innerHeight - 120);
  };
  vv.addEventListener("resize", fit);
  vv.addEventListener("scroll", fit);
  fit();
  return () => { vv.removeEventListener("resize", fit); vv.removeEventListener("scroll", fit); document.body.classList.remove("kb"); };
}

// ---------------- Problem page ----------------
export function openProblem(pid, tab = "problem", mock = null) {
  const q = C.prob[pid];
  if (!q) return;
  warmUp();
  const st = codeState(pid);
  const opened = Date.now();
  const segBtns = {};
  const seg = h("div", { class: "seg" });
  const tabs = mock ? ["problem", "code"] : ["problem", "code", "solution"];
  const labels = { problem: "Problem", code: "Code", solution: "Solution" };
  tabs.forEach((t) => { segBtns[t] = h("button", { onclick: () => show(t) }, labels[t]); seg.append(segBtns[t]); });

  const right = mock ? h("span", { class: "mock-timer" }, fmtClock(mock.minutes * 60000)) : h("span", { class: "diff " + q.diff }, DIFF[q.diff]);
  const page = pushPage({
    title: mock ? "Mock interview" : `${q.lc}. ${q.title}`, right, headExtra: seg, cls: "code-page",
    onClose: () => { unfit(); clearInterval(timerInt); store.save(); },
  });
  const unfit = fitToViewport(page.page);
  const bodyEl = page.bodyEl;
  let current = null;
  let timerInt = null;
  let mockFinished = false;

  const editor = createEditor(st.draft ?? q.starter, (v) => { st.draft = v; store.save(); });
  const status = h("span", { class: "small muted" });
  const offStatus = onStatus((s) => { status.textContent = s === "loading" ? "Starting Python…" : s === "error" ? "Python failed to load" : ""; });
  const runBtn = h("button", { class: "btn", onclick: () => run(false) }, "▶ Run");
  const subBtn = h("button", { class: "btn primary", onclick: () => run(true) }, "Submit");
  const resetBtn = h("button", { class: "btn ghost", style: { flex: "0 0 auto" }, onclick: () => confirmSheet("Reset code?", "Replace your code with the starter template.", "Reset", () => editor.set(q.starter), true) }, "↺");
  let lastRun = null; // { out, cases, all }
  const aiBtn = h("button", { class: "btn ai-btn", style: { flex: "0 0 auto" }, "aria-label": "AI coach", onclick: () => coach() }, "✦");
  const runbar = h("div", { class: "runbar" }, mock ? null : resetBtn, mock ? null : aiBtn, runBtn, subBtn);

  // AI coach for this problem. Context always carries the latest code and run.
  function coach(prompt, promptLabel) {
    const failing = lastRun && !(lastRun.out.results && lastRun.out.results.every((r) => r.ok));
    const passed = lastRun && !failing;
    const quick = [
      { label: "Next hint", prompt: "Give me ONE next hint based on where my code is right now. Don't write the fix for me." },
      failing ? { label: "Why is it failing?", prompt: "Explain why my code fails the failing case. Point at the specific line or idea that's wrong, and don't rewrite the whole solution." } : null,
      { label: "Review my code", prompt: "Review my code like an interviewer: is it correct (which edge cases might break it), what are its time and space complexity, and is there a cleaner or more optimal way? Be brief." },
      { label: "Explain the approach", prompt: "Explain the optimal approach and the key insight in plain words, without giving me code." },
    ].filter(Boolean);
    openCoach({
      title: "✦ " + q.title,
      context: problemContext(q, { code: editor.value, out: lastRun && lastRun.out, cases: lastRun && lastRun.cases }),
      prompt, promptLabel, quick,
      effort: "low",
      fallback: () => [
        h("div", null, h("b", null, "Pattern: "), C.pat[q.pat].name, " · ", q.sig.join(" · ")),
        h("div", { style: { marginTop: "6px" } }, h("b", null, "Insight: "), q.ins),
      ],
    });
    return passed;
  }
  const codePane = h("div", { style: { display: "flex", flexDirection: "column", flex: "1", minHeight: "0" } },
    h("div", { class: "row", style: { padding: "6px 12px", minHeight: "26px" } }, status), editor.el, editor.bar, runbar);

  function problemPane() {
    const el = h("div", { class: "page-body", style: { padding: "16px" } });
    if (!mock) el.append(h("div", { class: "row", style: { marginBottom: "10px" } }, h("span", { class: "dot", "--pc": C.pat[q.pat].color }), h("span", { class: "muted small" }, C.pat[q.pat].name)));
    el.append(h("div", { class: "prose" }, q.body));
    q.tests.slice(0, 2).forEach((t, i) => el.append(h("div", { class: "example" }, h("b", null, `Example ${i + 1}\n`), exampleText(q, t))));
    if (mock) {
      const plan = h("textarea", { class: "input", style: { height: "120px", padding: "10px 12px", marginTop: "8px" }, placeholder: "Explain your approach out loud or type it. Tip: tap the 🎤 on the keyboard to dictate.", value: mock.plan || "" });
      plan.addEventListener("input", () => (mock.plan = plan.value));
      el.append(h("h2", { style: { margin: "22px 0 6px", fontSize: "13px", textTransform: "uppercase", letterSpacing: ".08em", color: "var(--muted)" } }, "1 · Plan before coding"), plan,
        h("button", { class: "btn primary block", style: { marginTop: "12px" }, onclick: () => show("code") }, "2 · Start coding →"));
    } else {
      el.append(h("div", { class: "row", style: { marginTop: "16px", flexWrap: "wrap" } },
        h("button", { class: "btn sm", onclick: (e) => { const on = saveToggle(q.id); e.target.textContent = on ? "❤️ Saved" : "♡ Save"; } }, isSaved(q.id) ? "❤️ Saved" : "♡ Save"),
        h("a", { class: "btn sm ghost", href: `https://leetcode.com/problems/${q.id}/`, target: "_blank", rel: "noopener" }, "LeetCode ↗"),
        st.passed ? h("span", { class: "check" }, "✓ Solved") : null));
      el.append(h("p", { class: "faint small", style: { marginTop: "14px" } }, "Problem statements are paraphrased. Python runs on your phone; no connection needed."));
    }
    return el;
  }

  function solutionPane() {
    const el = h("div", { class: "page-body", style: { padding: "16px" } });
    const p = C.pat[q.pat];
    const steps = [
      ["Hint 1 · Pattern", h("div", null, h("span", { class: "pname", "--pc": p.color }, p.name), h("div", { class: "muted small", style: { marginTop: "4px" } }, "Signal: " + q.sig.join(" · ")))],
      ["Hint 2 · Key insight", h("div", null, q.ins)],
      ["Solution", h("div", null, h("div", { class: "small muted", style: { marginBottom: "8px" } }, `${q.tc} time · ${q.sc} space`), codeBlock(q.sol))],
    ];
    let shown = st.passed ? steps.length : 0;
    const draw = () => {
      el.innerHTML = "";
      steps.slice(0, shown).forEach(([lbl, content]) => el.append(h("div", { class: "rv-box", style: { marginBottom: "10px" } }, h("span", { class: "lbl" }, lbl), content)));
      if (shown < steps.length) el.append(h("button", { class: "btn block", onclick: () => { shown++; draw(); } }, "Reveal " + steps[shown][0].split(" · ").pop().toLowerCase()));
      if (shown === steps.length && q.trap) el.append(h("div", { class: "rv-box why" }, h("span", { class: "lbl" }, "Tempting but wrong: " + C.pat[q.trap[0]].short), q.trap[1]));
    };
    draw();
    return el;
  }

  function show(t) {
    Object.entries(segBtns).forEach(([k, b]) => b.classList.toggle("on", k === t));
    bodyEl.innerHTML = "";
    bodyEl.style.padding = "0";
    bodyEl.style.display = "flex";
    bodyEl.style.flexDirection = "column";
    bodyEl.style.overflow = "hidden";
    if (t === "problem") bodyEl.append(problemPane());
    else if (t === "code") bodyEl.append(codePane);
    else bodyEl.append(solutionPane());
    current = t;
  }

  async function run(all) {
    const cases = all ? q.tests : q.tests.slice(0, 2);
    runBtn.disabled = subBtn.disabled = true;
    const label = all ? subBtn : runBtn;
    const old = label.textContent;
    label.textContent = "Running…";
    editor.ta.blur();
    const out = await runTests(editor.value, metaOf(q), cases);
    runBtn.disabled = subBtn.disabled = false;
    label.textContent = old;
    if (all) { st.attempts = (st.attempts || 0) + 1; st.lastAt = Date.now(); }
    const passedAll = out.results && out.results.every((r) => r.ok);
    if (all && passedAll) {
      const ms = Date.now() - opened;
      const firstTime = !st.passed;
      st.passed = true;
      st.bestMs = st.bestMs ? Math.min(st.bestMs, ms) : ms;
      confetti();
      haptic("success");
      if (firstTime && isSaved(q.id)) { saveToggle(q.id); }
    } else haptic(passedAll ? "success" : "error");
    store.save();
    lastRun = { out, cases, all };
    if (mock && all && passedAll) finishMock(true);
    else showResults(q, out, cases, all, passedAll, mock ? null : coach);
  }

  if (mock) {
    const end = opened + mock.minutes * 60000;
    timerInt = setInterval(() => {
      const left = end - Date.now();
      right.textContent = fmtClock(left);
      right.classList.toggle("low", left < 5 * 60000);
      if (left <= 0) { clearInterval(timerInt); toast("Time's up"); finishMock(false); }
    }, 1000);
    page.head.append(h("button", { class: "btn sm", onclick: () => finishMock(null) }, "End"));
  }

  function finishMock(passed) {
    if (mockFinished) return;
    mockFinished = true;
    clearInterval(timerInt);
    const ms = Date.now() - opened;
    if (passed === null) passed = !!st.passed && st.lastAt >= opened;
    const p = C.pat[q.pat];
    const checks = { plan: !!(mock.plan && mock.plan.trim()), complexity: false, edge: false, clean: false };
    const toggle = (k, label) => {
      const b = h("button", { class: "toggle" + (checks[k] ? " on" : ""), onclick: () => { checks[k] = !checks[k]; b.classList.toggle("on", checks[k]); } });
      return h("div", { class: "setting" }, h("div", { class: "t" }, h("div", null, label)), b);
    };
    const sh = sheet(passed ? "Passed ✓" : "Mock complete", [
      h("div", { class: "stats" },
        h("div", { class: "stat" }, h("b", null, passed ? "✓" : "✕"), h("span", null, "All tests")),
        h("div", { class: "stat" }, h("b", null, fmtClock(ms)), h("span", null, "Time used")),
        h("div", { class: "stat" }, h("b", null, DIFF[q.diff]), h("span", null, "Difficulty"))),
      h("div", { class: "rv-box", style: { marginTop: "12px" } }, h("span", { class: "lbl" }, "Problem"), `${q.lc}. ${q.title}`),
      h("div", { class: "rv-box" }, h("span", { class: "lbl" }, "Pattern"), h("span", { class: "pname", "--pc": p.color }, p.name)),
      h("div", { class: "rv-box" }, h("span", { class: "lbl" }, "Key insight"), q.ins),
      mock.plan ? h("div", { class: "rv-box" }, h("span", { class: "lbl" }, "Your plan"), mock.plan) : null,
      h("h2", { style: { fontSize: "13px", textTransform: "uppercase", letterSpacing: ".08em", color: "var(--muted)", margin: "18px 0 4px" } }, "Honest self-check"),
      toggle("plan", "Explained the approach before coding"), toggle("complexity", "Stated time & space complexity"),
      toggle("edge", "Handled edge cases (empty, one item, duplicates)"), toggle("clean", "Code was clean on the first pass"),
      h("button", { class: "btn block ai-cta", style: { marginTop: "14px" }, onclick: () => openCoach({
        title: "✦ Interviewer feedback",
        context: problemContext(q, { code: editor.value, out: lastRun && lastRun.out, cases: lastRun && lastRun.cases, mock: true }) +
          `\n\nThis was a timed mock interview: ${mock.minutes} minutes allowed, ${fmtClock(ms)} used, all tests ${passed ? "passed" : "not passed"}.` +
          `\nThe candidate's spoken/typed plan before coding:\n${mock.plan ? mock.plan : "(none written)"}`,
        prompt: "Act as the interviewer giving me a debrief. Start with a verdict (Strong hire / Hire / Lean no hire / No hire) and one sentence why. Then three short bullets: communication of the approach, correctness and edge cases, complexity. End with the single thing I should practice next.",
        promptLabel: "Debrief my mock interview",
        effort: "medium",
        fallback: () => h("div", null, "Use the honest self-check below; it works offline."),
      }) }, "✦ Interviewer feedback"),
      h("button", { class: "btn primary block", style: { marginTop: "8px" }, onclick: () => {
        store.s.mocks.push({ pid: q.id, at: opened, ms, passed: !!passed, plan: mock.plan || "", checks });
        store.save();
        sh.close();
        page.close();
        toast("Mock saved to Progress");
      } }, "Save result"),
      h("button", { class: "btn ghost block", style: { marginTop: "6px" }, onclick: () => { sh.close(); show("code"); } }, "Keep looking at my code"),
    ]);
  }

  show(tab === "solution" && mock ? "problem" : tab);
  page.page.addEventListener("transitionend", () => {});
  const _close = page.close;
  page.close = () => { offStatus(); _close(); };
}

function showResults(q, out, cases, all, passedAll, coach) {
  const body = h("div", { class: "results" });
  if (out.timeout) {
    body.append(h("div", { class: "status-line err" }, "Time limit exceeded"), h("p", { class: "muted" }, "Your code ran for over 6 seconds. Look for an infinite loop or a missing pointer move."));
  } else if (out.compileError) {
    body.append(h("div", { class: "status-line err" }, "Error"), h("pre", { class: "err" }, out.compileError));
  } else {
    const n = out.results.filter((r) => r.ok).length;
    body.append(h("div", { class: "status-line", style: { color: passedAll ? "var(--good)" : "var(--bad)" } },
      passedAll ? (all ? `Accepted · ${n}/${cases.length}` : `Examples pass · ${n}/${cases.length}`) : `${n}/${cases.length} passed`));
    if (passedAll && !all) body.append(h("p", { class: "muted small" }, "Now hit Submit to run all the hidden tests."));
    out.results.forEach((r, i) => {
      const t = cases[i];
      const lines = [exampleText(q, t).replace(/\n→ .*$/s, ""), `expected: ${JSON.stringify(t.out)}`];
      if (!r.error) lines.push(`got:      ${JSON.stringify(r.got)}`);
      body.append(h("div", { class: "case " + (r.ok ? "ok" : "bad") },
        h("div", { style: { fontWeight: 700 } }, (r.ok ? "✓ " : "✕ ") + "Case " + (i + 1)),
        h("pre", null, lines.join("\n")),
        r.error ? h("pre", { class: "err" }, r.error) : null,
        r.stdout ? h("pre", null, "stdout:\n" + r.stdout) : null));
    });
  }
  let rs;
  if (coach) {
    const ask = passedAll
      ? ["✦ Review my code", "Review my code like an interviewer: is it correct (which edge cases might break it), what are its time and space complexity, and is there a cleaner or more optimal way? Be brief."]
      : ["✦ Why is it failing?", out.timeout
          ? "My code hit the time limit. Explain the likely cause (infinite loop or too slow) and point at the line or idea to fix. Don't rewrite the solution."
          : "Explain why my code fails. Point at the specific line or idea that's wrong, and don't rewrite the whole solution."];
    body.append(h("button", { class: "btn block ai-cta", style: { marginTop: "12px" }, onclick: () => { rs.close(); coach(ask[1], ask[0].slice(2)); } }, ask[0]));
  }
  rs = sheet(all ? "Submission" : "Run", body);
}

// ---------------- Mock interview ----------------
function openMockSetup() {
  let diff = "M", minutes = 25;
  const diffSeg = h("div", { class: "segsm" });
  const minSeg = h("div", { class: "segsm" });
  const draw = () => {
    diffSeg.innerHTML = ""; minSeg.innerHTML = "";
    [["E", "Easy"], ["M", "Medium"], ["H", "Hard"]].forEach(([k, l]) => diffSeg.append(h("button", { class: diff === k ? "on" : "", onclick: () => { diff = k; draw(); } }, l)));
    [15, 25, 40].forEach((m) => minSeg.append(h("button", { class: minutes === m ? "on" : "", onclick: () => { minutes = m; draw(); } }, m + " min")));
  };
  draw();
  const sh = sheet("Mock interview", [
    h("p", { class: "muted" }, "You'll get a problem you haven't coded (and ideally haven't seen in the feed). The pattern is hidden. Plan out loud first, then code, then submit."),
    h("div", { class: "setting" }, h("div", { class: "t" }, h("div", null, "Difficulty")), diffSeg),
    h("div", { class: "setting" }, h("div", { class: "t" }, h("div", null, "Time")), minSeg),
    h("button", { class: "btn primary block", style: { marginTop: "14px" }, onclick: () => {
      const pool = C.problems.filter((q) => q.diff === diff && !store.s.code[q.id]?.attempts);
      const unseen = pool.filter((q) => !store.s.cards["id:" + q.id]?.reps);
      const q = pick(unseen.length ? unseen : pool.length ? pool : C.problems.filter((x) => x.diff === diff));
      sh.close();
      openProblem(q.id, "problem", { minutes, plan: "" });
    } }, "Start"),
  ]);
}

// ---------------- Solution sheet (from the feed) ----------------
export function openSolution(pid, cardId) {
  const q = C.prob[pid];
  const p = C.pat[q.pat];
  const flagged = cardId && store.s.flags[cardId];
  const flagBtn = cardId ? h("button", { class: "btn sm ghost", onclick: () => {
    if (store.s.flags[cardId]) { delete store.s.flags[cardId]; flagBtn.textContent = "⚑ Flag as wrong"; toast("Flag removed"); }
    else { store.s.flags[cardId] = { at: Date.now() }; flagBtn.textContent = "⚑ Flagged"; toast("Flagged. It's included in your backup export."); }
    store.save();
  } }, flagged ? "⚑ Flagged" : "⚑ Flag as wrong") : null;
  const sh = sheet(`${q.lc}. ${q.title}`, [
    h("div", { class: "row", style: { marginBottom: "10px" } }, h("span", { class: "dot", "--pc": p.color }), h("span", { class: "pname", "--pc": p.color }, p.name), h("span", { class: "diff " + q.diff }, DIFF[q.diff])),
    h("div", { class: "prose" }, q.body),
    h("div", { class: "example" }, exampleText(q, q.tests[0])),
    h("div", { class: "rv-box", style: { marginTop: "12px" } }, h("span", { class: "lbl" }, "Signal"), q.sig.join(" · ")),
    h("div", { class: "rv-box" }, h("span", { class: "lbl" }, "Key insight"), q.ins),
    q.trap ? h("div", { class: "rv-box why" }, h("span", { class: "lbl" }, "Why not " + C.pat[q.trap[0]].short), q.trap[1]) : null,
    h("div", { class: "rv-box" }, h("span", { class: "lbl" }, "Complexity"), `${q.tc} time · ${q.sc} space`),
    h("div", { style: { marginTop: "10px" } }, codeBlock(q.sol)),
    h("div", { class: "row", style: { marginTop: "14px", flexWrap: "wrap" } },
      h("button", { class: "btn sm primary", onclick: () => { sh.close(); openProblem(pid, "code"); } }, "</> Code it"),
      h("button", { class: "btn sm", onclick: () => { sh.close(); nav.openPattern(q.pat); } }, "Pattern guide"),
      flagBtn),
  ]);
}
