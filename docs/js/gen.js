// Generated drills: fresh random questions every time, answers computed here.
// Each returns { pat, badge, prompt, viz?(): Element, code?, options: [str], answer: idx, explain, mono? }
import { h, shuffle, pick } from "./ui.js";

const rint = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const fmt = (a) => "[" + a.join(", ") + "]";

function finish(q, correct, distractors, fill) {
  const opts = [correct];
  for (const d of distractors) if (d != null && !opts.includes(d) && opts.length < 4) opts.push(d);
  let guard = 0;
  while (opts.length < 4 && fill && guard++ < 50) {
    const d = fill();
    if (d != null && !opts.includes(d)) opts.push(d);
  }
  const shuffled = shuffle(opts);
  return { ...q, options: shuffled, answer: shuffled.indexOf(correct) };
}

function arrViz(arr, showIdx = true) {
  return () => h("div", { class: "arr" + (showIdx ? " idx" : "") },
    arr.map((v, i) => h("span", null, String(v), showIdx ? h("small", null, String(i)) : null)));
}

function sortedDistinct(n, lo, hi) {
  const s = new Set();
  while (s.size < n) s.add(rint(lo, hi));
  return [...s].sort((a, b) => a - b);
}

// ---------- Binary search ----------
function bsMids(a, t, upper) {
  let lo = 0, hi = a.length - 1;
  const mids = [];
  while (lo <= hi) {
    const mid = upper ? Math.ceil((lo + hi) / 2) : Math.floor((lo + hi) / 2);
    mids.push(mid);
    if (a[mid] === t) break;
    if (a[mid] < t) lo = mid + 1; else hi = mid - 1;
  }
  return mids;
}
function genBinarySearch() {
  const a = sortedDistinct(rint(8, 11), 1, 60);
  const t = Math.random() < 0.65 ? pick(a) : rint(1, 60);
  const correct = bsMids(a, t, false);
  const up = bsMids(a, t, true);
  const tweak = correct.slice(0, -1).concat([Math.min(a.length - 1, correct[correct.length - 1] + 1)]);
  const linear = [0, 1, 2].slice(0, Math.min(3, correct.length + 1));
  return finish({
    pat: "bsearch", badge: "Trace it",
    prompt: `Binary search for ${t} with lo, hi = 0, n-1 and mid = (lo+hi)//2. Which indices does mid visit?`,
    viz: arrViz(a),
    explain: `mid visits ${correct.join(" → ")}. ${a.includes(t) ? "Found at index " + a.indexOf(t) + "." : "Not found: lo passes hi."} Each step halves the range.`,
    mono: true,
  }, correct.join(" → "), [up.join(" → "), tweak.join(" → "), linear.join(" → ")], () => {
    const x = correct.slice(); x[rint(0, x.length - 1)] = rint(0, a.length - 1); return x.join(" → ");
  });
}

// ---------- Heap ----------
function heapPush(arr, x, sift = true) {
  arr.push(x);
  let i = arr.length - 1;
  while (sift && i > 0) {
    const p = (i - 1) >> 1;
    if (arr[p] <= arr[i]) break;
    [arr[p], arr[i]] = [arr[i], arr[p]];
    i = p;
  }
}
function genHeap() {
  const xs = Array.from({ length: rint(5, 6) }, () => rint(1, 30));
  const good = []; xs.forEach((x) => heapPush(good, x));
  const oneLevel = [];
  xs.forEach((x) => { oneLevel.push(x); const i = oneLevel.length - 1; const p = (i - 1) >> 1; if (i > 0 && oneLevel[p] > oneLevel[i]) [oneLevel[p], oneLevel[i]] = [oneLevel[i], oneLevel[p]]; });
  const sorted = xs.slice().sort((a, b) => a - b);
  return finish({
    pat: "heap", badge: "Trace it",
    prompt: `Push these into an empty min-heap (heapq.heappush) in order: ${xs.join(", ")}. What's the underlying list?`,
    explain: `Each push appends at the end and sifts UP while smaller than its parent (index (i-1)//2). Result: ${fmt(good)}. A heap is not fully sorted: only heap[0] is guaranteed smallest.`,
    mono: true,
  }, fmt(good), [fmt(sorted), fmt(xs), fmt(oneLevel)], () => fmt(shuffle(good)));
}

// ---------- Graph BFS / DFS ----------
function randomGraph(n) {
  const adj = Array.from({ length: n }, () => new Set());
  for (let i = 1; i < n; i++) { const j = rint(0, i - 1); adj[i].add(j); adj[j].add(i); }
  for (let k = 0; k < rint(1, 3); k++) {
    const a = rint(0, n - 1), b = rint(0, n - 1);
    if (a !== b) { adj[a].add(b); adj[b].add(a); }
  }
  return adj.map((s) => [...s].sort((a, b) => a - b));
}
function bfsOrder(adj, rev) {
  const seen = new Set([0]); const q = [0]; const out = [];
  while (q.length) {
    const u = q.shift(); out.push(u);
    const ns = rev ? adj[u].slice().reverse() : adj[u];
    for (const v of ns) if (!seen.has(v)) { seen.add(v); q.push(v); }
  }
  return out;
}
function dfsOrder(adj) {
  const seen = new Set(); const out = [];
  const go = (u) => { seen.add(u); out.push(u); for (const v of adj[u]) if (!seen.has(v)) go(v); };
  go(0);
  return out;
}
function genGraphOrder() {
  let adj, b, d;
  for (let tries = 0; tries < 20; tries++) {
    adj = randomGraph(6);
    b = bfsOrder(adj); d = dfsOrder(adj);
    if (b.join() !== d.join()) break;
  }
  const askBfs = Math.random() < 0.6;
  const correct = (askBfs ? b : d).join(", ");
  const other = (askBfs ? d : b).join(", ");
  const viz = () => h("div", { class: "edges" }, adj.map((ns, u) => h("div", null, `${u}: ${ns.join(", ")}`)));
  return finish({
    pat: askBfs ? "graph" : "graph", badge: "Trace it",
    prompt: `${askBfs ? "BFS" : "DFS (recursive)"} from node 0, visiting neighbours in the listed order. Visit order?`,
    viz,
    explain: askBfs
      ? `BFS uses a queue: all of 0's neighbours before any of theirs → ${correct}. (DFS would give ${other}.)`
      : `DFS dives into the first unvisited neighbour before backtracking → ${correct}. (BFS would give ${other}.)`,
    mono: true,
  }, correct, [other, bfsOrder(adj, true).join(", ")], () => [0, ...shuffle(b.slice(1))].join(", "));
}

// ---------- Tree traversals ----------
function buildBST(vals) {
  let root = null;
  const ins = (node, v) => {
    if (!node) return { v, l: null, r: null };
    if (v < node.v) node.l = ins(node.l, v); else node.r = ins(node.r, v);
    return node;
  };
  for (const v of vals) root = ins(root, v);
  return root;
}
function trav(root, kind) {
  const out = [];
  if (kind === "level") {
    const q = [root];
    while (q.length) { const n = q.shift(); out.push(n.v); if (n.l) q.push(n.l); if (n.r) q.push(n.r); }
    return out;
  }
  const go = (n) => {
    if (!n) return;
    if (kind === "pre") out.push(n.v);
    go(n.l);
    if (kind === "in") out.push(n.v);
    go(n.r);
    if (kind === "post") out.push(n.v);
  };
  go(root);
  return out;
}
function treeViz(root) {
  return () => {
    const nodes = [];
    let idx = 0, maxD = 0;
    const walk = (n, d) => { if (!n) return; walk(n.l, d + 1); nodes.push({ n, x: idx++, d }); maxD = Math.max(maxD, d); walk(n.r, d + 1); };
    walk(root, 0);
    const W = 320, H = 46 * (maxD + 1) + 20;
    const pos = new Map(nodes.map((o) => [o.n, { x: 20 + (o.x + 0.5) * ((W - 40) / nodes.length), y: 22 + o.d * 46 }]));
    let s = `<svg class="tree-svg" viewBox="0 0 ${W} ${H}">`;
    for (const { n } of nodes) for (const c of [n.l, n.r]) if (c) {
      const a = pos.get(n), b = pos.get(c);
      s += `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}"/>`;
    }
    for (const { n } of nodes) { const p = pos.get(n); s += `<circle cx="${p.x}" cy="${p.y}" r="15"/><text x="${p.x}" y="${p.y}">${n.v}</text>`; }
    const el = h("div", { "--pc": "#4ade80" });
    el.innerHTML = s + "</svg>";
    return el;
  };
}
function genTreeTraversal() {
  const vals = shuffle(sortedDistinct(rint(6, 7), 1, 40));
  const root = buildBST(vals);
  const kinds = { pre: "preorder", in: "inorder", post: "postorder", level: "level order" };
  const ask = pick(Object.keys(kinds));
  const seqs = Object.fromEntries(Object.keys(kinds).map((k) => [k, trav(root, k).join(", ")]));
  const why = {
    pre: "Preorder = node, left, right.", in: "Inorder = left, node, right (sorted for a BST).",
    post: "Postorder = left, right, node.", level: "Level order = BFS, top to bottom, left to right.",
  };
  return finish({
    pat: ask === "level" ? "bfs" : "tree", badge: "Trace it",
    prompt: `What's the ${kinds[ask]} traversal of this tree?`,
    viz: treeViz(root),
    explain: `${why[ask]} → ${seqs[ask]}`,
    mono: true,
  }, seqs[ask], Object.keys(kinds).filter((k) => k !== ask).map((k) => seqs[k]), null);
}

// ---------- Monotonic stack ----------
function nextGreater(a, cmp) {
  const res = a.map(() => -1); const st = [];
  a.forEach((x, i) => { while (st.length && cmp(a[st[st.length - 1]], x)) res[st.pop()] = x; st.push(i); });
  return res;
}
function genNextGreater() {
  const a = Array.from({ length: rint(6, 7) }, () => rint(1, 9));
  const good = nextGreater(a, (p, x) => p < x);
  const smaller = nextGreater(a, (p, x) => p > x);
  const geq = nextGreater(a, (p, x) => p <= x);
  const naive = a.map((x, i) => (i + 1 < a.length && a[i + 1] > x ? a[i + 1] : -1));
  return finish({
    pat: "mono", badge: "Trace it",
    prompt: `Next GREATER element to the right for each index (-1 if none):`,
    viz: arrViz(a, false),
    explain: `A decreasing stack of waiting indices gets popped when a bigger value arrives → ${fmt(good)}. Note it's the first greater value anywhere to the right, not just the neighbour.`,
    mono: true,
  }, fmt(good), [fmt(smaller), fmt(naive), fmt(geq)], () => { const x = good.slice(); x[rint(0, x.length - 1)] = rint(1, 9); return fmt(x); });
}

// ---------- Sliding window ----------
function genWindow() {
  const a = Array.from({ length: 8 }, () => rint(1, 9));
  const k = rint(2, 4);
  const sums = [];
  for (let i = 0; i + k <= a.length; i++) sums.push(a.slice(i, i + k).reduce((s, x) => s + x, 0));
  const best = Math.max(...sums);
  const others = [...new Set(sums.filter((s) => s !== best))].sort((x, y) => y - x);
  return finish({
    pat: "window", badge: "Trace it",
    prompt: `Max sum of any ${k} consecutive elements?`,
    viz: arrViz(a),
    explain: `Slide a window of ${k}: add the entering element, subtract the leaving one. Window sums: ${sums.join(", ")} → max ${best}.`,
  }, String(best), others.slice(0, 3).map(String).concat([String(best + 1), String(best - 1)]), () => String(best + rint(-4, 4)));
}

// ---------- Prefix sums ----------
function genPrefix() {
  const a = Array.from({ length: 7 }, () => rint(-3, 9));
  const pre = [0]; a.forEach((x) => pre.push(pre[pre.length - 1] + x));
  let i = rint(1, 3), j = rint(i + 1, 6);
  const ans = pre[j + 1] - pre[i];
  return finish({
    pat: "prefix", badge: "Off-by-one",
    prompt: `pre = ${fmt(pre)} where pre[k] = sum(nums[:k]). Which expression gives sum(nums[${i}..${j}]) inclusive?`,
    explain: `nums[${i}..${j}] = pre[${j + 1}] - pre[${i}] = ${pre[j + 1]} - ${pre[i]} = ${ans}. pre[k] covers indices < k, so the inclusive end needs +1.`,
    mono: true,
  }, `pre[${j + 1}] - pre[${i}]`, [`pre[${j}] - pre[${i}]`, `pre[${j + 1}] - pre[${i + 1}]`, `pre[${j}] - pre[${i - 1}]`], null);
}

// ---------- Topological order ----------
function genTopo() {
  const n = 5;
  const perm = shuffle([0, 1, 2, 3, 4]);
  const edges = [];
  for (let t = 0; t < 6; t++) {
    const a = rint(0, n - 2), b = rint(a + 1, n - 1);
    const e = [perm[a], perm[b]];
    if (!edges.some((x) => x[0] === e[0] && x[1] === e[1])) edges.push(e);
  }
  const valid = (order) => { const pos = {}; order.forEach((v, i) => (pos[v] = i)); return edges.every(([a, b]) => pos[a] < pos[b]); };
  // Kahn's with smallest-first
  const indeg = Array(n).fill(0); edges.forEach(([, b]) => indeg[b]++);
  const order = []; const avail = [...Array(n).keys()].filter((i) => !indeg[i]);
  while (avail.length) {
    avail.sort((a, b) => a - b); const u = avail.shift(); order.push(u);
    edges.filter((e) => e[0] === u).forEach(([, v]) => { if (--indeg[v] === 0) avail.push(v); });
  }
  const bad = [];
  for (let t = 0; t < 200 && bad.length < 3; t++) {
    const o = shuffle([0, 1, 2, 3, 4]);
    const s = o.join(" → ");
    if (!valid(o) && !bad.includes(s)) bad.push(s);
  }
  return finish({
    pat: "topo", badge: "Trace it",
    prompt: `Edges a → b mean a must come before b. Which order is a valid topological order?`,
    viz: () => h("div", { class: "edges" }, edges.map(([a, b]) => `${a} → ${b}`).join("    ")),
    explain: `Repeatedly take a node with no remaining incoming edges (Kahn's). One valid order: ${order.join(" → ")}. The others put some b before its a.`,
    mono: true,
  }, order.join(" → "), bad, null);
}

// ---------- Union-Find ----------
function genUnionFind() {
  const n = rint(6, 8);
  const parent = [...Array(n).keys()];
  const find = (x) => (parent[x] === x ? x : (parent[x] = find(parent[x])));
  const ops = [];
  for (let t = 0; t < rint(3, 5); t++) {
    const a = rint(0, n - 1), b = rint(0, n - 1);
    if (a !== b) { ops.push(`union(${a}, ${b})`); parent[find(a)] = find(b); }
  }
  const comps = new Set([...Array(n).keys()].map(find)).size;
  return finish({
    pat: "uf", badge: "Trace it",
    prompt: `Nodes 0..${n - 1} start separate. After ${ops.join(", ")}, how many connected components?`,
    explain: `Each union of two DIFFERENT components reduces the count by one; unions inside a component change nothing. ${n} nodes → ${comps} components.`,
  }, String(comps), [String(n - ops.length), String(comps + 1), String(comps - 1)], () => String(rint(1, n)));
}

// ---------- DP: LIS / coin change ----------
function lis(a) {
  const tails = [];
  for (const x of a) { let lo = 0, hi = tails.length; while (lo < hi) { const m = (lo + hi) >> 1; if (tails[m] < x) lo = m + 1; else hi = m; } tails[lo] = x; }
  return tails.length;
}
function genLIS() {
  const a = Array.from({ length: 8 }, () => rint(1, 20));
  const L = lis(a);
  let run = 1, best = 1;
  for (let i = 1; i < a.length; i++) { run = a[i] > a[i - 1] ? run + 1 : 1; best = Math.max(best, run); }
  return finish({
    pat: "dp1", badge: "Compute",
    prompt: `Length of the longest strictly increasing SUBSEQUENCE (elements can be skipped)?`,
    viz: arrViz(a, false),
    explain: `dp[i] = 1 + max(dp[j]) for j < i with a[j] < a[i]. Answer ${L}. The longest increasing contiguous run is only ${best}: subsequences may skip.`,
  }, String(L), [String(best), String(L + 1), String(L - 1)], () => String(rint(1, 8)));
}
function genCoins() {
  const sets = [[1, 3, 4], [1, 5, 6], [1, 4, 5], [1, 2, 5], [1, 7, 10]];
  const coins = pick(sets);
  const amt = rint(6, 15);
  const dp = [0].concat(Array(amt).fill(Infinity));
  for (let a = 1; a <= amt; a++) for (const c of coins) if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);
  let g = 0, rem = amt;
  for (const c of coins.slice().sort((x, y) => y - x)) { g += Math.floor(rem / c); rem %= c; }
  return finish({
    pat: "dp1", badge: "Compute",
    prompt: `Coins ${fmt(coins)} (unlimited). Fewest coins to make ${amt}?`,
    explain: `dp[a] = 1 + min(dp[a - c]). Answer ${dp[amt]}. Greedy (largest coin first) gives ${g}${g !== dp[amt] ? ", so greedy fails here" : ", which happens to match here"}.`,
  }, String(dp[amt]), [String(g), String(dp[amt] + 1), String(Math.max(1, dp[amt] - 1))], () => String(rint(1, 8)));
}

// ---------- Big-O snippets ----------
const BIGO = [
  ["for i in range(n):\n    j = 1\n    while j < n:\n        j *= 2", "O(n log n)", ["O(n²)", "O(n)", "O(log n)"], "The inner loop doubles j, so it runs log n times for each of n outer iterations."],
  ["i = n\nwhile i > 0:\n    i //= 2", "O(log n)", ["O(n)", "O(√n)", "O(1)"], "Halving each step reaches 0 after about log₂ n steps."],
  ["for i in range(n):\n    for j in range(i, n):\n        total += 1", "O(n²)", ["O(n log n)", "O(n)", "O(n³)"], "n + (n-1) + … + 1 = n(n+1)/2 → O(n²)."],
  ["l = 0\nfor r in range(n):\n    add(nums[r])\n    while invalid():\n        remove(nums[l])\n        l += 1", "O(n)", ["O(n²)", "O(n log n)", "O(log n)"], "Amortized: l only moves forward, at most n times in TOTAL across all iterations."],
  ["def f(n):\n    if n <= 1:\n        return 1\n    return f(n - 1) + f(n - 1)", "O(2ⁿ)", ["O(n²)", "O(n)", "O(n log n)"], "Each call spawns two calls on n-1: the call tree doubles every level."],
  ["def f(n):\n    if n <= 1:\n        return 1\n    return f(n // 2) + f(n // 2)", "O(n)", ["O(log n)", "O(n log n)", "O(2ⁿ)"], "2^(log n) = n leaves, constant work each."],
  ["@cache\ndef fib(n):\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)", "O(n)", ["O(2ⁿ)", "O(n²)", "O(log n)"], "Memoization computes each fib(k) once."],
  ["h = []\nfor x in nums:\n    heapq.heappush(h, x)\n    if len(h) > k:\n        heapq.heappop(h)", "O(n log k)", ["O(n log n)", "O(k log n)", "O(n)"], "The heap never exceeds k+1 items, so each push/pop is O(log k)."],
  ["seen = []\nfor x in nums:\n    if x in seen:\n        return True\n    seen.append(x)", "O(n²)", ["O(n)", "O(n log n)", "O(1)"], "`x in list` is a linear scan. With a set it would be O(n)."],
  ["nums.sort()\nfor i in range(n):\n    l, r = i + 1, n - 1\n    while l < r:\n        ...  # move l or r", "O(n²)", ["O(n log n)", "O(n³)", "O(n)"], "Sort is O(n log n); the two-pointer scan is O(n) per i → O(n²) dominates (3Sum)."],
  ["for r in range(rows):\n    for c in range(cols):\n        if grid[r][c] == 1 and (r, c) not in seen:\n            bfs(r, c)  # marks cells seen", "O(rows · cols)", ["O((rows · cols)²)", "O(rows + cols)", "O(rows · cols · log)"], "Each cell is enqueued at most once across ALL BFS calls."],
  ["def perms(path, rest):\n    if not rest:\n        out.append(path)\n    for i in range(len(rest)):\n        perms(path + [rest[i]], rest[:i] + rest[i+1:])", "O(n · n!)", ["O(2ⁿ)", "O(n²)", "O(n!)"], "n! permutations, each costing O(n) to build/copy."],
  ["lo, hi = 1, max(piles)\nwhile lo < hi:\n    mid = (lo + hi) // 2\n    if hours(mid) <= h:  # O(n)\n        hi = mid\n    else:\n        lo = mid + 1", "O(n log M)", ["O(log M)", "O(n log n)", "O(n · M)"], "log M binary-search steps × an O(n) feasibility check (M = max pile)."],
  ["for i in range(1, n + 1):\n    for c in coins:\n        if c <= i:\n            dp[i] = min(dp[i], dp[i - c] + 1)", "O(n · k)", ["O(n²)", "O(n)", "O(kⁿ)"], "n amounts × k coins, constant work each."],
];
function genBigO() {
  const [code, ans, wrong, why] = pick(BIGO);
  return finish({ pat: null, badge: "Big-O", prompt: "Time complexity?", code, explain: why }, ans, wrong, null);
}

const GENS = [
  [genBinarySearch, "bsearch"], [genHeap, "heap"], [genGraphOrder, "graph"], [genTreeTraversal, "tree"],
  [genNextGreater, "mono"], [genWindow, "window"], [genPrefix, "prefix"], [genTopo, "topo"],
  [genUnionFind, "uf"], [genLIS, "dp1"], [genCoins, "dp1"], [genBigO, null], [genBigO, null],
];

export function generateDrill(preferPats) {
  let pool = GENS;
  if (preferPats && preferPats.length) {
    const p = GENS.filter(([, pat]) => preferPats.includes(pat));
    if (p.length && Math.random() < 0.7) pool = p;
  }
  const [fn] = pick(pool);
  return fn();
}

export function drillPatterns() { return [...new Set(GENS.map((g) => g[1]).filter(Boolean))]; }
