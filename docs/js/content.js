// Loads content.json and builds the card catalog.
// Card id formats:
//   id:<pid>   which pattern? (problem → pattern)        intro card
//   in:<pid>   key insight recall (self-graded)          unlocked after id
//   cx:<pid>   time complexity                           unlocked after id
//   nm:<pid>   near miss: pattern A or B?                unlocked after id (needs trap)
//   pz:<pid>   rebuild the solution (Parsons)            unlocked after in
//   sg:<pat>:<i>  signal → pattern                       intro card
//   fl:<pat>:<k>  fill in the template's key line        intro card
//   bg:<pat>:<k>  spot the bug in the template           intro card
import { store } from "./store.js";
import { retrievability } from "./fsrs.js";

export const C = {
  patterns: [], pat: {}, problems: [], prob: {}, confusers: {},
  cards: [], card: {}, byPattern: {}, curriculum: [],
};

export async function loadContent() {
  const res = await fetch("data/content.json");
  const data = await res.json();
  C.patterns = data.patterns;
  C.confusers = data.confusers;
  C.problems = data.problems;
  for (const p of C.patterns) { C.pat[p.id] = p; C.byPattern[p.id] = []; }
  for (const q of C.problems) C.prob[q.id] = q;

  const add = (id, type, pat, extra) => {
    const c = { id, type, pat, ...extra };
    C.cards.push(c);
    C.card[id] = c;
    C.byPattern[pat].push(c);
    return c;
  };
  for (const q of C.problems) {
    add("id:" + q.id, "id", q.pat, { pid: q.id, intro: true });
    add("in:" + q.id, "in", q.pat, { pid: q.id, parent: "id:" + q.id });
    add("cx:" + q.id, "cx", q.pat, { pid: q.id, parent: "id:" + q.id });
    if (q.trap) add("nm:" + q.id, "nm", q.pat, { pid: q.id, parent: "id:" + q.id });
    if (q.parsons) add("pz:" + q.id, "pz", q.pat, { pid: q.id, parent: "in:" + q.id });
  }
  for (const p of C.patterns) {
    p.signals.forEach((_, i) => add(`sg:${p.id}:${i}`, "sg", p.id, { i, intro: true }));
    p.keylines.forEach((_, k) => {
      add(`fl:${p.id}:${k}`, "fl", p.id, { k, intro: true });
      add(`bg:${p.id}:${k}`, "bg", p.id, { k, intro: true });
    });
  }
  buildCurriculum();
}

// New-card order: easy problems first, round-robin across patterns so patterns are mixed from day one.
// Each pattern's signal cards follow its first problems; template cards come after a couple of problems.
function buildCurriculum() {
  const order = [];
  const seenCount = {};
  const sgNext = {}, tplNext = {};
  const pushPatternExtras = (pat) => {
    const n = seenCount[pat];
    const p = C.pat[pat];
    if (n % 2 === 1 && sgNext[pat] < p.signals.length) order.push(`sg:${pat}:${sgNext[pat]++}`);
    if (n >= 2 && tplNext[pat] < p.keylines.length * 2) {
      const k = Math.floor(tplNext[pat] / 2);
      order.push((tplNext[pat] % 2 === 0 ? "fl:" : "bg:") + pat + ":" + k);
      tplNext[pat]++;
    }
  };
  for (const p of C.patterns) { seenCount[p.id] = 0; sgNext[p.id] = 0; tplNext[p.id] = 0; }
  for (const diff of ["E", "M", "H"]) {
    const queues = C.patterns.map((p) => C.problems.filter((q) => q.pat === p.id && q.diff === diff));
    let added = true;
    while (added) {
      added = false;
      for (const qq of queues) {
        const q = qq.shift();
        if (!q) continue;
        added = true;
        order.push("id:" + q.id);
        seenCount[q.pat]++;
        pushPatternExtras(q.pat);
      }
    }
  }
  // any leftover pattern-level cards
  for (const c of C.cards) if (c.intro && !order.includes(c.id)) order.push(c.id);
  C.curriculum = order;
}

export const cardState = (id) => store.s.cards[id];

export function isUnlocked(c) {
  if (c.intro) return true;
  const parent = store.s.cards[c.parent];
  return !!(parent && parent.reps);
}

// When a card is reviewed for the first time, queue its follow-up cards for tomorrow.
export function unlockChildren(cardId, now = Date.now()) {
  const kids = C.cards.filter((c) => c.parent === cardId);
  for (const k of kids) {
    if (!store.s.cards[k.id]) store.s.cards[k.id] = { reps: 0, lapses: 0, due: now + 20 * 3600 * 1000 };
  }
}

export function patternMastery(pat, now = Date.now()) {
  const cards = C.byPattern[pat];
  if (!cards.length) return 0;
  let sum = 0;
  for (const c of cards) {
    const st = store.s.cards[c.id];
    if (st && st.reps) sum += Math.min(1, st.s / 21) * (0.5 + 0.5 * retrievability(st, now));
  }
  return sum / cards.length;
}

export function patternSeen(pat) {
  return C.problems.filter((q) => q.pat === pat && store.s.cards["id:" + q.id]?.reps).length;
}

export function problemCount(pat) {
  return C.problems.filter((q) => q.pat === pat).length;
}

export function weakestPatterns(n = 3) {
  const seen = C.patterns.filter((p) => patternSeen(p.id) > 0);
  return seen.map((p) => [p.id, patternMastery(p.id)]).sort((a, b) => a[1] - b[1]).slice(0, n).map((x) => x[0]);
}

// Parse "nums: List[int], target: int" → ["nums", "target"]
export function argNames(sig) {
  const out = [];
  let depth = 0, cur = "";
  for (const ch of sig || "") {
    if (ch === "[" || ch === "(") depth++;
    if (ch === "]" || ch === ")") depth--;
    if (ch === "," && depth === 0) { out.push(cur); cur = ""; } else cur += ch;
  }
  if (cur.trim()) out.push(cur);
  return out.map((s) => s.split(":")[0].trim()).filter(Boolean);
}

const fmtVal = (v) => JSON.stringify(v).replace(/,/g, ", ").replace(/null/g, "None").replace(/true/g, "True").replace(/false/g, "False");
export { fmtVal };

export function exampleText(q, t) {
  if (q.design) {
    return `ops  = ${fmtVal(t.ops)}\nargs = ${fmtVal(t.args)}\nout  = ${fmtVal(t.out)}`;
  }
  const names = argNames(q.args);
  const ins = t.in.map((v, i) => `${names[i] || "arg" + i} = ${fmtVal(v)}`).join("\n");
  if (q.cmp === "anyof") return `${ins}\n→ ${t.out.map(fmtVal).join(" or ")}`;
  if (q.cmp === "topo" && t.out.length) return `${ins}\n→ ${fmtVal(t.out)} (any valid order)`;
  if (q.cmp === "unordered" || q.cmp === "nested") return `${ins}\n→ ${fmtVal(t.out)} (any order)`;
  return `${ins}\n→ ${fmtVal(t.out)}`;
}
