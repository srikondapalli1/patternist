// AI coach: optional, online-only. Calls Claude directly from the phone with the
// user's own API key (kept in this device's localStorage, never in backups).
// Every AI entry point takes a `fallback` that is shown when there is no
// connection, so the app never depends on AI.
import { h, sheet, toast, codeBlock, esc } from "./ui.js";
import { C } from "./content.js";

const CFG_KEY = "patternist-ai";

export const MODELS = [
  { id: "claude-opus-5-5", name: "Opus 5.5", note: "Best explanations (default)" },
  { id: "claude-sonnet-5-5", name: "Sonnet 5.5", note: "Faster, about half the cost" },
  { id: "claude-haiku-5-5", name: "Haiku 5.5", note: "Fastest and cheapest" },
];

export function aiCfg() {
  try { return { model: MODELS[0].id, ...JSON.parse(localStorage.getItem(CFG_KEY) || "{}") }; }
  catch (_) { return { model: MODELS[0].id }; }
}
export function setAiCfg(patch) {
  const next = { ...aiCfg(), ...patch };
  Object.keys(next).forEach((k) => next[k] == null && delete next[k]);
  localStorage.setItem(CFG_KEY, JSON.stringify(next));
}
export const hasKey = () => !!aiCfg().key;

let sdkPromise = null;
const loadSdk = () => (sdkPromise ||= import("../vendor/anthropic-sdk.mjs"));

const SYSTEM = `You are a concise DSA interview coach inside a phone app. The learner practices LeetCode-style problems in Python on their phone.

Write for a small screen: short paragraphs or bullets, about 150 words unless they ask for more. Use markdown code fences for code, and keep code snippets to the few lines that matter.

Coach, don't hand over answers: point at the specific idea or line that matters and let them make the fix. Only give a full solution if they explicitly ask for it. A reference solution may be included so your feedback is accurate; it is hidden from the learner, so don't paste it unless asked.`;

// ---------- Context builders ----------
const fence = (code) => "```python\n" + code.trim() + "\n```";

export function problemContext(q, { code, out, cases, mock } = {}) {
  const p = C.pat[q.pat];
  const parts = [
    `Problem: ${q.lc}. ${q.title} (${{ E: "Easy", M: "Medium", H: "Hard" }[q.diff]})`,
    `Statement: ${q.body}`,
  ];
  if (!mock) parts.push(`Pattern: ${p.name}`, `Key insight: ${q.ins}`, `Optimal complexity: ${q.tc} time, ${q.sc} space`);
  parts.push(`Reference solution (hidden from the learner):\n${fence(q.sol)}`);
  if (code != null) parts.push(`Learner's current code:\n${fence(code)}`);
  if (out) parts.push("Last run: " + summarizeRun(q, out, cases));
  return parts.join("\n\n");
}

function summarizeRun(q, out, cases) {
  if (out.timeout) return "Time limit exceeded (ran over 6 seconds).";
  if (out.compileError) return "Error before any test ran:\n" + out.compileError;
  const res = out.results || [];
  const n = res.filter((r) => r.ok).length;
  const lines = [`${n}/${res.length} tests passed.`];
  const i = res.findIndex((r) => !r.ok);
  if (i >= 0) {
    const t = cases[i];
    lines.push(`First failing case: input ${JSON.stringify(t.in ?? { ops: t.ops, args: t.args })}, expected ${JSON.stringify(t.out)}` +
      (res[i].error ? `, error: ${res[i].error}` : `, got ${JSON.stringify(res[i].got)}`));
  }
  return lines.join("\n");
}

// ---------- Tiny, safe markdown (escape first, then format) ----------
function md(text) {
  const out = [];
  const chunks = text.split(/```(\w*)\n?([\s\S]*?)(?:```|$)/g);
  for (let i = 0; i < chunks.length; i += 3) {
    const prose = chunks[i];
    if (prose && prose.trim()) out.push(proseHtml(prose));
    if (i + 2 < chunks.length) out.push(codeBlock(chunks[i + 2].replace(/\n$/, "")));
  }
  return out;
}
function inline(s) {
  return esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<i>$2</i>");
}
function proseHtml(s) {
  const el = h("div", { class: "ai-md" });
  let html = "", list = null;
  for (const raw of s.split("\n")) {
    const line = raw.trimEnd();
    const li = line.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)$/);
    if (li) {
      const tag = /^\s*\d/.test(line) ? "ol" : "ul";
      if (list !== tag) { if (list) html += `</${list}>`; html += `<${tag}>`; list = tag; }
      html += `<li>${inline(li[1])}</li>`;
      continue;
    }
    if (list) { html += `</${list}>`; list = null; }
    const hd = line.match(/^#{1,4}\s+(.*)$/);
    if (hd) html += `<p class="ai-h">${inline(hd[1])}</p>`;
    else if (line.trim()) html += `<p>${inline(line)}</p>`;
  }
  if (list) html += `</${list}>`;
  el.innerHTML = html;
  return el;
}

// ---------- Streaming call ----------
function friendlyError(e, sdk) {
  if (e instanceof sdk.AuthenticationError) return { msg: "Your API key was rejected. Check it in Progress → AI coach.", key: true };
  if (e instanceof sdk.PermissionDeniedError) return { msg: "This key doesn't have access to that model. Try another model in Progress → AI coach.", key: true };
  if (e instanceof sdk.RateLimitError) return { msg: "Rate limited. Wait a moment and try again." };
  if (e instanceof sdk.APIConnectionError) return { msg: "Couldn't reach Claude. Check your connection.", offline: true };
  if (e instanceof sdk.APIError && e.status === 400 && /credit|billing/i.test(e.message)) return { msg: "Your API account is out of credits. Top up in the Anthropic Console." };
  return { msg: (e && e.message) || "Something went wrong." };
}

async function streamReply(messages, { effort, onText, signal }) {
  const sdk = await loadSdk();
  const cfg = aiCfg();
  const client = new sdk.default({ apiKey: cfg.key, dangerouslyAllowBrowser: true, maxRetries: 1 });
  const params = {
    model: cfg.model,
    max_tokens: 8000,
    system: SYSTEM,
    output_config: { effort },
    messages,
  };
  // Opus and Sonnet can decline a borderline request; let the server retry on a
  // fallback model instead of failing.
  if (cfg.model !== "claude-haiku-5-5") { params.betas = ["server-side-fallback-2026-07-01"]; params.fallbacks = "default"; }
  const stream = client.beta.messages.stream(params, { signal });
  stream.on("text", (_d, snapshot) => onText(snapshot));
  return { msg: await stream.finalMessage(), sdk };
}

// ---------- The coach sheet ----------
// opts: { title, context, prompt, quick: [{label, prompt}], effort, fallback: () => Node|Node[] }
export function openCoach(opts) {
  const thread = h("div", { class: "ai-thread" });
  const input = h("textarea", { class: "input ai-input", rows: 1, placeholder: "Ask a follow-up…", enterkeyhint: "send" });
  const sendBtn = h("button", { class: "btn primary sm", onclick: () => ask(input.value) }, "Send");
  const quick = h("div", { class: "ai-quick" });
  const composer = h("div", { class: "ai-composer" }, input, sendBtn);
  const foot = h("div", { class: "faint small", style: { marginTop: "10px" } }, "");
  const sh = sheet(opts.title || "✦ AI coach", [quick, thread, composer, foot], { onClose: () => ctrl && ctrl.abort() });
  sh.el.classList.add("ai-sheet");
  const messages = [];
  let ctrl = null, busy = false;

  input.addEventListener("input", () => { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 120) + "px"; });
  input.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(input.value); } });

  const drawQuick = () => {
    quick.innerHTML = "";
    (opts.quick || []).forEach((qk) => quick.append(h("button", { class: "chip", onclick: () => ask(qk.prompt, qk.label) }, qk.label)));
  };
  drawQuick();
  foot.textContent = modelLabel();

  if (!hasKey()) { thread.append(keySetup(() => { thread.innerHTML = ""; foot.textContent = modelLabel(); start(); })); composer.hidden = true; quick.hidden = true; }
  else start();

  function start() {
    composer.hidden = false; quick.hidden = false;
    if (opts.prompt) ask(opts.prompt, opts.promptLabel);
  }

  function showFallback(note) {
    const fb = opts.fallback && opts.fallback();
    thread.append(h("div", { class: "ai-msg ai-note" }, note), ...(fb ? [h("div", { class: "ai-fallback" }, h("span", { class: "lbl" }, "Built-in help (works offline)"), fb)] : []));
  }

  async function ask(text, label) {
    text = (text || "").trim();
    if (!text || busy) return;
    input.value = ""; input.style.height = "";
    const isFirst = messages.length === 0;
    const content = isFirst && opts.context ? `${opts.context}\n\n---\n\n${text}` : text;
    thread.append(h("div", { class: "ai-msg me" }, label || text));
    if (!navigator.onLine) { showFallback("You're offline, so the AI coach is unavailable."); return; }
    messages.push({ role: "user", content });
    const bubble = h("div", { class: "ai-msg bot" }, h("span", { class: "ai-dots" }, h("i"), h("i"), h("i")));
    thread.append(bubble);
    bubble.scrollIntoView({ block: "nearest" });
    busy = true; sendBtn.disabled = true;
    ctrl = new AbortController();
    let lastDraw = 0;
    try {
      const { msg } = await streamReply(messages, {
        effort: opts.effort || "low",
        signal: ctrl.signal,
        onText: (snap) => {
          const now = performance.now();
          if (now - lastDraw < 60) return;
          lastDraw = now;
          bubble.replaceChildren(...md(snap));
        },
      });
      if (msg.stop_reason === "refusal") {
        bubble.replaceChildren(h("p", { class: "muted" }, "Claude declined to answer this one."));
        messages.pop();
      } else {
        const text = msg.content.filter((b) => b.type === "text").map((b) => b.text).join("");
        bubble.replaceChildren(...md(text || "(no answer)"));
        // Pass the whole content back unchanged so follow-ups keep context.
        messages.push({ role: "assistant", content: msg.content });
        if (msg.stop_reason === "max_tokens") bubble.append(h("p", { class: "faint small" }, "(cut off)"));
      }
    } catch (e) {
      messages.pop();
      const sdk = await loadSdk().catch(() => null);
      if (e && e.name === "AbortError") return;
      if (sdk && e instanceof sdk.APIUserAbortError) return;
      const fe = sdk ? friendlyError(e, sdk) : { msg: "Couldn't load the AI module.", offline: true };
      bubble.remove();
      if (fe.offline) showFallback(fe.msg);
      else thread.append(h("div", { class: "ai-msg ai-note" }, fe.msg, fe.key ? h("button", { class: "btn sm", style: { marginTop: "8px" }, onclick: () => { sh.close(); openAiSettings(); } }, "Open AI settings") : null));
    } finally {
      busy = false; sendBtn.disabled = false; ctrl = null;
    }
  }
  return sh;
}

function modelLabel() {
  const m = MODELS.find((x) => x.id === aiCfg().model) || MODELS[0];
  return hasKey() ? `Claude ${m.name} · uses your API key · needs a connection` : "";
}

// ---------- Key setup (inline + settings) ----------
function keySetup(onSaved) {
  const inp = h("input", { class: "input", type: "password", autocomplete: "off", autocapitalize: "off", spellcheck: "false", placeholder: "sk-ant-…" });
  const err = h("div", { class: "small", style: { color: "var(--bad)", minHeight: "18px", marginTop: "6px" } });
  const btn = h("button", { class: "btn primary block", style: { marginTop: "6px" }, onclick: save }, "Save key");
  async function save() {
    const key = inp.value.trim();
    if (!/^sk-ant-/.test(key)) { err.textContent = "That doesn't look like an Anthropic API key (it starts with sk-ant-)."; return; }
    setAiCfg({ key });
    err.textContent = "";
    toast("Key saved on this phone");
    onSaved && onSaved();
  }
  return h("div", { class: "ai-setup" },
    h("p", { class: "prose" }, "The AI coach uses Claude with your own Anthropic API key. It's stored only on this phone and isn't included in backups."),
    h("ol", { class: "ai-steps" },
      h("li", null, "Create a key at ", h("a", { href: "https://console.anthropic.com/settings/keys", target: "_blank", rel: "noopener" }, "console.anthropic.com"), "."),
      h("li", null, "Set a monthly spend limit there (Settings → Limits) as a safety net."),
      h("li", null, "Paste the key below.")),
    inp, err, btn);
}

export function openAiSettings(onChange) {
  const body = h("div");
  const draw = () => {
    body.innerHTML = "";
    const cfg = aiCfg();
    if (!cfg.key) {
      body.append(keySetup(() => { draw(); onChange && onChange(); }));
      return;
    }
    const masked = cfg.key.slice(0, 10) + "…" + cfg.key.slice(-4);
    body.append(
      h("div", { class: "setting" }, h("div", { class: "t" }, h("div", null, "API key"), h("div", null, masked)),
        h("button", { class: "btn sm ghost", onclick: () => { setAiCfg({ key: null }); toast("Key removed"); draw(); onChange && onChange(); } }, "Remove")),
      h("div", { class: "kicker", style: { margin: "14px 0 6px" } }, "Model"),
      ...MODELS.map((m) => h("button", { class: "ai-model" + (cfg.model === m.id ? " on" : ""), onclick: () => { setAiCfg({ model: m.id }); draw(); onChange && onChange(); } },
        h("b", null, m.name), h("span", null, m.note))),
      h("button", { class: "btn block", style: { marginTop: "14px" }, onclick: test }, "Test connection"),
      h("div", { class: "small muted", style: { marginTop: "8px", minHeight: "18px" }, id: "ai-test" }));
  };
  async function test() {
    const out = body.querySelector("#ai-test");
    out.textContent = "Testing…";
    try {
      const { msg } = await streamReply([{ role: "user", content: "Reply with just: ready" }], { effort: "low", onText: () => {} });
      out.textContent = "✓ Connected: " + msg.model;
    } catch (e) {
      const sdk = await loadSdk().catch(() => null);
      out.textContent = "✕ " + (sdk ? friendlyError(e, sdk).msg : "Couldn't load the AI module.");
    }
  }
  draw();
  return sheet("✦ AI coach", body);
}
