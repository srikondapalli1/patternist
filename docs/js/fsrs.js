// FSRS-5 spaced-repetition scheduler (the algorithm modern Anki uses), trimmed to what we need.
// Grades: 1 Again, 2 Hard, 3 Good, 4 Easy.
const W = [0.40255, 1.18385, 3.173, 15.69105, 7.1949, 0.5345, 1.4604, 0.0046, 1.54575, 0.1192, 1.01925,
  1.9395, 0.11, 0.29605, 2.2698, 0.2315, 2.9898, 0.51655, 0.6621];
const DECAY = -0.5;
const FACTOR = 19 / 81;
const DAY = 86400000;
const MIN = 60000;
export const RETENTION = 0.9;
const MAX_IVL = 365;

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

export function retrievability(card, now = Date.now()) {
  if (!card || !card.reps) return 0;
  const t = Math.max(0, (now - card.last) / DAY);
  return Math.pow(1 + FACTOR * t / card.s, DECAY);
}

const initD = (g) => clamp(W[4] - Math.exp(W[5] * (g - 1)) + 1, 1, 10);

function nextD(d, g) {
  const delta = -W[6] * (g - 3);
  const dp = d + delta * (10 - d) / 9;
  return clamp(W[7] * initD(4) + (1 - W[7]) * dp, 1, 10);
}

function recallS(d, s, r, g) {
  const hard = g === 2 ? W[15] : 1;
  const easy = g === 4 ? W[16] : 1;
  return s * (1 + Math.exp(W[8]) * (11 - d) * Math.pow(s, -W[9]) * (Math.exp(W[10] * (1 - r)) - 1) * hard * easy);
}

function forgetS(d, s, r) {
  return Math.min(s, W[11] * Math.pow(d, -W[12]) * (Math.pow(s + 1, W[13]) - 1) * Math.exp(W[14] * (1 - r)));
}

function intervalDays(s) {
  const ivl = (s / FACTOR) * (Math.pow(RETENTION, 1 / DECAY) - 1);
  return clamp(ivl, 1, MAX_IVL);
}

// Returns a new card state. `card` may be undefined or a queued card with reps 0.
export function review(card, g, now = Date.now()) {
  const c = card && card.reps ? { ...card } : { reps: 0, lapses: 0 };
  if (!c.reps) {
    c.s = W[g - 1];
    c.d = initD(g);
  } else {
    const elapsed = (now - c.last) / DAY;
    if (elapsed < 1) {
      // same-day review (short-term stability)
      c.s = Math.max(0.1, c.s * Math.exp(W[17] * (g - 3 + W[18])));
    } else {
      const r = retrievability(c, now);
      c.s = g === 1 ? forgetS(c.d, c.s, r) : recallS(c.d, c.s, r, g);
    }
    c.d = nextD(c.d, g);
  }
  c.reps += 1;
  if (g === 1) c.lapses = (c.lapses || 0) + 1;
  c.last = now;
  if (g === 1) {
    c.due = now + 2 * MIN; // see it again soon, in this session
  } else {
    const fuzz = 0.95 + Math.random() * 0.1;
    c.due = now + Math.round(intervalDays(c.s) * fuzz * DAY);
  }
  c.g = g;
  return c;
}

export function describeDue(card, now = Date.now()) {
  if (!card || !card.due) return "new";
  const d = card.due - now;
  if (d <= 0) return "due now";
  if (d < 3600000) return "in " + Math.round(d / MIN) + " min";
  if (d < DAY) return "in " + Math.round(d / 3600000) + " h";
  return "in " + Math.round(d / DAY) + " d";
}
