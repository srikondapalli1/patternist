// Chooses what the feed shows next: due reviews, new cards, generated drills, and specials.
import { C, isUnlocked, weakestPatterns, patternSeen } from "./content.js";
import { store, today } from "./store.js";
import { retrievability } from "./fsrs.js";
import { generateDrill } from "./gen.js";
import { shuffle, pick } from "./ui.js";

export function dueCards(now = Date.now(), focus = null) {
  const out = [];
  for (const [id, st] of Object.entries(store.s.cards)) {
    if (!st.due || st.due > now) continue;
    const c = C.card[id];
    if (!c) continue;
    if (focus && c.pat !== focus) continue;
    if (!isUnlocked(c)) continue;
    out.push(c);
  }
  out.sort((a, b) => store.s.cards[a.id].due - store.s.cards[b.id].due);
  return out;
}

export function dueCount(now = Date.now()) { return dueCards(now).length; }

function nextNew(focus, exclude) {
  for (const id of C.curriculum) {
    if (store.s.cards[id]) continue;
    const c = C.card[id];
    if (focus && c.pat !== focus) continue;
    if (exclude(c)) continue;
    return c;
  }
  return null;
}

export function newLeftToday() {
  return Math.max(0, store.s.settings.newPerDay - today().fresh);
}

export function seenProblemIds() {
  return C.problems.filter((q) => store.s.cards["id:" + q.id]?.reps).map((q) => q.id);
}

// Daily goal = what was due when the day started + today's new-card quota.
export function ensureGoal() {
  const d = today();
  if (!d.goal) d.goal = Math.min(120, dueCount() + store.s.settings.newPerDay);
  return d;
}

export class Session {
  constructor() {
    this.history = []; // recent models
    this.count = 0;
    this.sinceDrill = 0;
    this.sinceSpecial = 0;
    this.nextSpecialAt = 16 + Math.floor(Math.random() * 6);
    this.combo = 0;
  }

  recentProblem(pid, depth = 3) {
    return this.history.slice(-depth).some((m) => m.pid && m.pid === pid);
  }
  recentCard(id, depth = 10) {
    return this.history.slice(-depth).some((m) => m.cardId === id);
  }

  next() {
    const m = this._pick();
    this.history.push(m);
    if (this.history.length > 40) this.history.shift();
    this.count++;
    if (m.kind === "gen") this.sinceDrill = 0; else this.sinceDrill++;
    if (m.special) this.sinceSpecial = 0; else this.sinceSpecial++;
    return m;
  }

  _pick() {
    const s = store.s;
    const focus = s.focus;
    // Preview a specific card: #card=<cardId> or #card=speed|goal|gen (handy for checking content)
    const forced = this.count === 0 && decodeURIComponent(location.hash).match(/^#card=(.+)$/);
    if (forced) {
      const id = forced[1];
      if (id === "speed" || id === "goal") return { kind: id, special: true };
      if (id === "gen") { const d = generateDrill(); return { kind: "gen", drill: d, pat: d.pat }; }
      if (C.card[id]) return this._model(C.card[id], {});
    }
    if (!s.seenIntro && this.count === 0) return { kind: "intro" };

    const day = ensureGoal();
    if (!day.celebrated && day.n >= day.goal && day.goal > 0 && this.count > 0) {
      day.celebrated = true;
      store.save();
      return { kind: "goal", special: true };
    }

    const seen = seenProblemIds();

    // Specials: boss card or speed round every ~20 cards
    if (this.sinceSpecial >= this.nextSpecialAt && seen.length >= 6) {
      this.nextSpecialAt = 16 + Math.floor(Math.random() * 8);
      if (Math.random() < 0.4 && seen.length >= 8) return { kind: "speed", special: true };
      const boss = this._boss(seen, focus);
      if (boss) return boss;
    }

    // Generated drill roughly every 4-7 cards
    if (this.sinceDrill >= 4 && (Math.random() < 0.3 || this.sinceDrill >= 7)) {
      const prefer = focus ? [focus] : weakestPatterns(3);
      const d = generateDrill(prefer);
      return { kind: "gen", drill: d, pat: d.pat };
    }

    const exclude = (c) => (c.pid && this.recentProblem(c.pid)) || this.recentCard(c.id);
    const due = dueCards(Date.now(), focus).filter((c) => !exclude(c));
    const quota = focus ? 999 : newLeftToday();
    const fresh = quota > 0 ? nextNew(focus, exclude) : null;

    let card = null;
    if (due.length && fresh) {
      const pNew = Math.max(0.2, Math.min(0.6, quota / (quota + due.length)));
      card = Math.random() < pNew ? fresh : due[0];
    } else card = due[0] || fresh;

    if (card) {
      const st = s.cards[card.id];
      const flashback = st && st.lapses > 0 && st.reps > 1 && Date.now() - st.last > 3 * 86400000;
      return this._model(card, { isNew: !st || !st.reps, flashback });
    }

    // Nothing due and no new cards left: extra practice on your weakest seen cards.
    const seenCards = Object.entries(s.cards)
      .filter(([id, st]) => st.reps && C.card[id] && (!focus || C.card[id].pat === focus) && !exclude(C.card[id]))
      .map(([id, st]) => [C.card[id], retrievability(st)])
      .sort((a, b) => a[1] - b[1]);
    if (seenCards.length && Math.random() < 0.75) {
      const pool = seenCards.slice(0, 12);
      return this._model(pick(pool)[0], { practice: true });
    }
    // Last resort (or a nice change of pace)
    if (focus || !seenCards.length) {
      // In focus mode with everything seen, keep drilling this pattern's cards
      const all = (focus ? C.byPattern[focus] : C.cards).filter((c) => isUnlocked(c) && !exclude(c));
      if (all.length && Math.random() < 0.6) return this._model(pick(all), { practice: true });
    }
    const d = generateDrill(focus ? [focus] : weakestPatterns(3));
    return { kind: "gen", drill: d, pat: d.pat };
  }

  _boss(seen, focus) {
    const weak = focus ? [focus] : weakestPatterns(2);
    const pool = seen.map((id) => C.prob[id]).filter((q) => q.diff !== "E" && (!weak.length || weak.includes(q.pat)));
    const q = pool.length ? pick(pool) : null;
    if (!q) return null;
    const type = q.trap && Math.random() < 0.5 ? "nm" : "id";
    const card = C.card[type + ":" + q.id];
    if (!card || !isUnlocked(card)) return this._model(C.card["id:" + q.id], { boss: true, special: true });
    return this._model(card, { boss: true, special: true });
  }

  _model(card, extra = {}) {
    return { kind: card.type, cardId: card.id, pid: card.pid, pat: card.pat, card, ...extra };
  }
}

// Five quick "which pattern?" questions from problems you've already seen.
export function speedRoundQuestions() {
  const seen = shuffle(seenProblemIds()).slice(0, 5);
  return seen.map((id) => C.prob[id]);
}
