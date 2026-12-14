// Small DOM + UI helpers shared by every view.

export function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === "class") el.className = v;
      else if (k === "style" && typeof v === "object") Object.assign(el.style, v);
      else if (k === "html") el.innerHTML = v;
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
      else if (k === "dataset") Object.assign(el.dataset, v);
      else if (k.startsWith("--")) el.style.setProperty(k, v);
      else el.setAttribute(k, v === true ? "" : v);
    }
  }
  append(el, children);
  return el;
}

function append(el, children) {
  for (const c of children) {
    if (c == null || c === false) continue;
    if (Array.isArray(c)) append(el, c);
    else el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
}

export const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

export const svgIcon = (paths, cls = "") =>
  h("span", { class: cls, html: `<svg viewBox="0 0 24 24">${paths}</svg>` });

export const ICONS = {
  heart: '<path d="M12 20s-7.5-4.6-9.2-9.4C1.6 7 4 4 7.2 4c2 0 3.6 1.1 4.8 2.8C13.2 5.1 14.8 4 16.8 4 20 4 22.4 7 21.2 10.6 19.5 15.4 12 20 12 20z"/>',
  bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/>',
  code: '<path d="M8.5 7 3.5 12l5 5M15.5 7l5 5-5 5"/>',
  back: '<path d="M15 5l-7 7 7 7"/>',
  flag: '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
};

// ---------- Toasts ----------
export function toast(msg, opts = {}) {
  const box = document.getElementById("toasts");
  const t = h("div", { class: "toast" }, msg);
  if (opts.action) {
    t.append(h("button", { onclick: () => { opts.action.fn(); t.remove(); } }, opts.action.label));
  }
  box.append(t);
  setTimeout(() => t.remove(), opts.ms || 2200);
  return t;
}

// ---------- Haptics ----------
// navigator.vibrate on Android; on iOS 18+ toggling a hidden <input switch> gives a light tap.
let hapticsOn = true;
export function setHaptics(on) { hapticsOn = on; }
export function haptic(kind = "light") {
  if (!hapticsOn) return;
  try {
    if (navigator.vibrate) {
      navigator.vibrate(kind === "error" ? [30, 40, 30] : kind === "success" ? 18 : 10);
      return;
    }
    const label = document.getElementById("haptic-label");
    if (label) {
      label.click();
      if (kind === "error") setTimeout(() => label.click(), 90);
    }
  } catch (_) { /* ignore */ }
}

// ---------- Bottom sheet ----------
export function sheet(title, body, opts = {}) {
  const layer = document.getElementById("layer");
  const back = h("div", { class: "backdrop" });
  const box = h("div", { class: "sheet", role: "dialog", "aria-label": title },
    h("div", { class: "grab" }),
    h("div", { class: "sh-head" }, h("h3", null, title), h("button", { class: "x-btn", "aria-label": "Close", onclick: () => close() }, "✕")),
    h("div", { class: "sh-body" }, body));
  let closed = false;
  function close() {
    if (closed) return;
    closed = true;
    back.remove();
    box.remove();
    opts.onClose && opts.onClose();
  }
  back.addEventListener("click", close);
  // swipe-down to close on the grab area / header
  let y0 = null;
  box.querySelector(".grab").parentElement.addEventListener("touchstart", (e) => {
    if (e.target.closest(".sh-body")) return;
    y0 = e.touches[0].clientY;
  }, { passive: true });
  box.addEventListener("touchmove", (e) => {
    if (y0 == null) return;
    const dy = e.touches[0].clientY - y0;
    if (dy > 0) box.style.transform = `translateY(${dy}px)`;
  }, { passive: true });
  box.addEventListener("touchend", (e) => {
    if (y0 == null) return;
    const dy = e.changedTouches[0].clientY - y0;
    y0 = null;
    if (dy > 90) close(); else box.style.transform = "";
  });
  layer.append(back, box);
  return { close, el: box };
}

export function confirmSheet(title, text, okLabel, onOk, danger) {
  const s = sheet(title, [
    h("p", { class: "prose" }, text),
    h("div", { class: "row", style: { marginTop: "12px" } },
      h("button", { class: "btn block", onclick: () => s.close() }, "Cancel"),
      h("button", { class: "btn block " + (danger ? "" : "primary"), style: danger ? { background: "var(--bad)", color: "#3b0712" } : null,
        onclick: () => { s.close(); onOk(); } }, okLabel)),
  ]);
  return s;
}

// ---------- Pages (pushed full-screen views) ----------
const pageStack = [];
export function pushPage({ title, body, right, cls, onClose, headExtra }) {
  const layer = document.getElementById("layer");
  const page = h("div", { class: "page " + (cls || "") });
  const head = h("div", { class: "page-head" },
    h("button", { class: "back", "aria-label": "Back", onclick: () => close(), html: `<svg viewBox="0 0 24 24">${ICONS.back}</svg>` }),
    h("div", { class: "title" }, title), right || null);
  page.append(head);
  if (headExtra) page.append(headExtra);
  const bodyEl = h("div", { class: "page-body" });
  if (body) bodyEl.append(body);
  page.append(bodyEl);
  layer.append(page);
  const entry = { page, close, bodyEl, head };
  pageStack.push(entry);
  // Edge-swipe back
  let x0 = null, y0 = null;
  page.addEventListener("touchstart", (e) => {
    const t = e.touches[0];
    if (t.clientX < 24) { x0 = t.clientX; y0 = t.clientY; }
  }, { passive: true });
  page.addEventListener("touchend", (e) => {
    if (x0 == null) return;
    const t = e.changedTouches[0];
    if (t.clientX - x0 > 80 && Math.abs(t.clientY - y0) < 60) close();
    x0 = null;
  });
  let closed = false;
  function close() {
    if (closed) return;
    closed = true;
    page.classList.add("closing");
    setTimeout(() => page.remove(), 190);
    const i = pageStack.indexOf(entry);
    if (i >= 0) pageStack.splice(i, 1);
    onClose && onClose();
  }
  return entry;
}
export function closeAllPages() { [...pageStack].reverse().forEach((p) => p.close()); }

// ---------- Python syntax highlighting ----------
const KW = new Set("False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield".split(" "));
const BI = new Set("len range enumerate zip min max sum sorted list dict set tuple int str float abs any all map filter print reversed heapq deque defaultdict Counter bisect self inf isinstance super ListNode TreeNode Optional List divmod ord chr iter next".split(" "));
const TOK = /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)/g;

export function highlight(code) {
  let out = "";
  let last = 0;
  let prev = "";
  TOK.lastIndex = 0;
  let m;
  while ((m = TOK.exec(code))) {
    out += esc(code.slice(last, m.index));
    const [tok, com, str, num, word] = m;
    if (com) out += `<span class="tok-c">${esc(tok)}</span>`;
    else if (str) out += `<span class="tok-s">${esc(tok)}</span>`;
    else if (num) out += `<span class="tok-n">${tok}</span>`;
    else if (word) {
      if (KW.has(word)) out += `<span class="tok-k">${word}</span>`;
      else if (prev === "def" || prev === "class") out += `<span class="tok-f">${word}</span>`;
      else if (BI.has(word)) out += `<span class="tok-b">${word}</span>`;
      else out += word;
      prev = word;
    }
    last = m.index + tok.length;
    if (!word) prev = "";
  }
  out += esc(code.slice(last));
  return out;
}

export function codeBlock(code, opts = {}) {
  const el = h("div", { class: "codeblk" + (opts.tap ? " tap" : "") });
  const lines = code.split("\n");
  lines.forEach((ln, i) => {
    const span = h("span", { class: "ln", dataset: { i } });
    span.innerHTML = highlight(ln) || " ";
    el.append(span);
  });
  return el;
}

// ---------- Misc ----------
export function fmtMs(ms) {
  if (ms < 1000) return ms + "ms";
  const s = ms / 1000;
  if (s < 60) return s.toFixed(1) + "s";
  const m = Math.floor(s / 60);
  return m + "m " + String(Math.round(s % 60)).padStart(2, "0") + "s";
}
export function fmtClock(ms) {
  const s = Math.max(0, Math.round(ms / 1000));
  return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
}
export const shuffle = (a) => {
  a = a.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
export const pick = (a) => a[Math.floor(Math.random() * a.length)];
export const DIFF = { E: "Easy", M: "Medium", H: "Hard" };

export function confetti() {
  const box = h("div", { class: "confetti" });
  const colors = ["#8b6cff", "#34d399", "#fbbf24", "#fb7185", "#38bdf8", "#e879f9"];
  for (let i = 0; i < 70; i++) {
    box.append(h("i", { style: {
      left: Math.random() * 100 + "vw", background: pick(colors),
      animationDelay: Math.random() * 0.4 + "s", animationDuration: 1.2 + Math.random() * 1 + "s",
    } }));
  }
  document.body.append(box);
  setTimeout(() => box.remove(), 2800);
}

export function ring(pct, color) {
  const r = 18, c = 2 * Math.PI * r;
  const el = h("div", { class: "mring", "--pc": color || "var(--accent)" });
  el.innerHTML = `<svg viewBox="0 0 44 44"><circle class="bg" cx="22" cy="22" r="${r}"/><circle class="fg" cx="22" cy="22" r="${r}" stroke-dasharray="${c}" stroke-dashoffset="${c * (1 - pct)}"/></svg><b>${Math.round(pct * 100)}%</b>`;
  return el;
}
