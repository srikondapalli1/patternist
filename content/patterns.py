# Pattern definitions: what the pattern is, the cues that point to it,
# a template, and the "key lines" used for fill-in and bug-spot cards.
# keylines: line = exact (stripped) template line, wrong = buggy variants, why = explanation.

PATTERNS = [
dict(
    id="hash", name="Arrays & Hashing", short="Hashing", color="#4f9cff",
    when="Trade memory for speed: remember what you've seen (value → index/count) so each lookup is O(1) instead of re-scanning.",
    signals=[
        "Find a pair/complement in an UNSORTED array in O(n)",
        "Count frequencies, detect duplicates, or group things that are 'the same' (anagrams)",
        "Need O(1) 'have I seen this before?' checks",
        "Longest run of consecutive values without sorting",
    ],
    gotchas=[
        "Check the map BEFORE inserting the current element, or an element can pair with itself.",
        "Use a canonical key to group items (sorted string or a 26-count tuple).",
        "Lists aren't hashable: convert to tuple for dict keys.",
    ],
    template='''def pair_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        seen[x] = i
    return []''',
    keylines=[
        dict(line="if need in seen:", wrong=["if x in seen:", "if need in nums:"],
             why="We look up the complement (target - x), and in the map, not the list (O(n) scan)."),
        dict(line="seen[x] = i", wrong=["seen[need] = i", "seen[i] = x"],
             why="Map each value to its index so a later complement lookup can return the index."),
    ],
),
dict(
    id="prefix", name="Prefix Sum", short="Prefix Sum", color="#22c3a6",
    when="Precompute running totals so any subarray sum is prefix[r] - prefix[l]. Pair with a hashmap to count subarrays hitting a target.",
    signals=[
        "Count subarrays whose sum equals k (with negatives allowed)",
        "Many range-sum queries on a fixed array",
        "Product/sum of everything except index i",
        "Equal number of 0s and 1s → map to -1/+1 and look for repeated prefix",
    ],
    gotchas=[
        "Seed the map with {0: 1} so subarrays starting at index 0 count.",
        "With negative numbers a sliding window fails; prefix sums + hashmap still work.",
        "Look up prefix - k BEFORE recording the current prefix.",
    ],
    template='''def count_subarrays(nums, k):
    count = 0
    prefix = 0
    seen = {0: 1}
    for x in nums:
        prefix += x
        count += seen.get(prefix - k, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return count''',
    keylines=[
        dict(line="seen = {0: 1}", wrong=["seen = {}", "seen = {0: 0}"],
             why="The empty prefix (sum 0) has been seen once, so a subarray starting at index 0 is counted."),
        dict(line="count += seen.get(prefix - k, 0)", wrong=["count += seen.get(k - prefix, 0)", "count += seen.get(prefix + k, 0)"],
             why="sum(l..r) = prefix_r - prefix_l = k  ⇒  we need an earlier prefix equal to prefix - k."),
    ],
),
dict(
    id="two", name="Two Pointers", short="Two Pointers", color="#ff8a3d",
    when="Two indices move toward each other (or in the same direction) over a SORTED array or string, discarding impossible options each step.",
    signals=[
        "Sorted array + find a pair/triplet with a target sum",
        "Palindrome check or reversing in place",
        "Maximize area/width between two boundaries",
        "Partition or compact an array in place (move zeroes, Dutch flag)",
    ],
    gotchas=[
        "Sort first if order doesn't matter, and skip duplicates for unique triplets.",
        "Use l < r so an element isn't paired with itself.",
        "Always move the pointer that can possibly improve the answer.",
    ],
    template='''def pair_sorted(nums, target):
    l, r = 0, len(nums) - 1
    while l < r:
        s = nums[l] + nums[r]
        if s == target:
            return [l, r]
        if s < target:
            l += 1
        else:
            r -= 1
    return []''',
    keylines=[
        dict(line="while l < r:", wrong=["while l <= r:", "while l != r + 1:"],
             why="When l == r we'd pair an element with itself."),
        dict(line="if s < target:", wrong=["if s > target:", "if nums[l] < target:"],
             why="Sum too small → move the LEFT pointer right to get a bigger number."),
    ],
),
dict(
    id="window", name="Sliding Window", short="Window", color="#ffcc33",
    when="A contiguous subarray/substring that grows on the right and shrinks on the left while maintaining a condition. O(n) instead of O(n²).",
    signals=[
        "Longest/shortest CONTIGUOUS substring or subarray with some property",
        "'At most k' replacements/distinct/zeros in a window",
        "Fixed-size window of k elements (max/average/anagram of length k)",
        "All non-negative numbers + subarray sum ≥ target",
    ],
    gotchas=[
        "Shrink with WHILE, not if: one step may not restore validity.",
        "Window length is r - l + 1.",
        "Fails when values can be negative (sum isn't monotonic) → use prefix sums.",
    ],
    template='''def longest_unique(s):
    count = {}
    l = best = 0
    for r, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1
        while count[ch] > 1:
            count[s[l]] -= 1
            l += 1
        best = max(best, r - l + 1)
    return best''',
    keylines=[
        dict(line="while count[ch] > 1:", wrong=["if count[ch] > 1:", "while count[ch] > 0:"],
             why="Keep shrinking until the window is valid again: a single step may not remove the duplicate."),
        dict(line="count[s[l]] -= 1", wrong=["count[ch] -= 1", "count[s[r]] -= 1"],
             why="We remove the LEFT character as the left edge moves."),
        dict(line="best = max(best, r - l + 1)", wrong=["best = max(best, r - l)", "best = max(best, l - r + 1)"],
             why="Inclusive window [l, r] has r - l + 1 elements."),
    ],
),
dict(
    id="stack", name="Stack", short="Stack", color="#a78bfa",
    when="Last-in-first-out: the most recent unmatched thing matters (brackets, nested structures, evaluating expressions).",
    signals=[
        "Matching/validating nested brackets",
        "Evaluate an expression or decode nested encodings like 3[a2[c]]",
        "Undo/'go back' behaviour (path simplification, backspace)",
        "Need the min/max of a stack in O(1)",
    ],
    gotchas=[
        "Check for an empty stack before peeking/popping.",
        "At the end, leftover items usually mean invalid input.",
        "For nested decoding push (previous string, count) when you see '['.",
    ],
    template='''def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
        else:
            stack.append(ch)
    return not stack''',
    keylines=[
        dict(line="if not stack or stack[-1] != pairs[ch]:", wrong=["if stack[-1] != pairs[ch]:", "if stack and stack[-1] != pairs[ch]:"],
             why="A closer with an empty stack is invalid, and peeking an empty list crashes."),
        dict(line="return not stack", wrong=["return True", "return len(stack) > 0"],
             why="Unclosed openers left on the stack make the string invalid."),
    ],
),
dict(
    id="mono", name="Monotonic Stack", short="Mono Stack", color="#c084fc",
    when="Keep a stack of indices whose values are increasing/decreasing. When a new value breaks the order, pop and resolve 'next greater/smaller' answers.",
    signals=[
        "'Next greater/warmer/smaller element' for every index",
        "How many days/steps until something bigger arrives",
        "Largest rectangle / span bounded by smaller elements",
        "Stock span: count of consecutive previous days ≤ today",
    ],
    gotchas=[
        "Store INDICES, not values, so you can write answers and compute distances.",
        "Pop with WHILE: one new element can resolve many waiting ones.",
        "For circular arrays loop twice (i in range(2n), use i % n).",
    ],
    template='''def next_greater(nums):
    res = [-1] * len(nums)
    stack = []
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            res[stack.pop()] = x
        stack.append(i)
    return res''',
    keylines=[
        dict(line="while stack and nums[stack[-1]] < x:", wrong=["if stack and nums[stack[-1]] < x:", "while stack and nums[stack[-1]] > x:"],
             why="x is the next greater element for EVERY smaller value waiting on the stack, so pop in a loop."),
        dict(line="stack.append(i)", wrong=["stack.append(x)", "stack.append(nums[i])"],
             why="Push the index so res[index] can be filled when the answer shows up."),
    ],
),
dict(
    id="bsearch", name="Binary Search", short="Binary Search", color="#38bdf8",
    when="Halve the search space each step. Works on sorted arrays AND on any monotonic yes/no question ('can we finish with speed k?').",
    signals=[
        "Sorted (or rotated sorted) array + O(log n) required",
        "'Minimum k such that ___ is possible': feasibility is monotonic in k",
        "Find a boundary: first/last position, insertion point",
        "Search a matrix whose rows are sorted and chained",
    ],
    gotchas=[
        "Pick one convention ([lo, hi) with lo < hi) and stick to it.",
        "lo = mid + 1 / hi = mid avoids infinite loops in lower-bound searches.",
        "For 'binary search on answer', the search space is the answer range, not the array.",
    ],
    template='''def lower_bound(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo''',
    keylines=[
        dict(line="lo, hi = 0, len(nums)", wrong=["lo, hi = 0, len(nums) - 1", "lo, hi = 1, len(nums)"],
             why="The insertion point can be len(nums) (every element is smaller)."),
        dict(line="lo = mid + 1", wrong=["lo = mid", "lo = mid - 1"],
             why="nums[mid] < target, so mid can't be the answer; lo = mid would loop forever."),
        dict(line="hi = mid", wrong=["hi = mid - 1", "hi = mid + 1"],
             why="mid might BE the first index ≥ target, so keep it in range."),
    ],
),
dict(
    id="linked", name="Linked List", short="Linked List", color="#f472b6",
    when="Pointer manipulation: reverse with prev/cur, find middle or cycles with slow/fast pointers, use a dummy head to simplify edge cases.",
    signals=[
        "Reverse all or part of a linked list",
        "Detect a cycle or find the middle in O(1) space",
        "Remove the n-th node from the end in one pass",
        "Merge sorted lists / reorder nodes",
    ],
    gotchas=[
        "Save cur.next BEFORE overwriting it.",
        "A dummy head avoids special-casing removal of the first node.",
        "Check fast and fast.next before jumping two steps.",
    ],
    template='''def reverse(head):
    prev, cur = None, head
    while cur:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev

def middle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow''',
    keylines=[
        dict(line="cur.next = prev", wrong=["prev.next = cur", "cur.next = nxt"],
             why="Reversal points the CURRENT node back at the previous one."),
        dict(line="return prev", wrong=["return cur", "return head"],
             why="When cur falls off the end, prev is the old tail = the new head."),
        dict(line="while fast and fast.next:", wrong=["while fast.next:", "while slow and fast:"],
             why="fast.next.next needs both fast and fast.next to exist."),
    ],
),
dict(
    id="tree", name="Trees: DFS", short="Tree DFS", color="#4ade80",
    when="Recursion: each node combines answers from its left and right subtrees. Track a global best when the answer can bend through a node.",
    signals=[
        "Height/depth, balance, diameter, path sums",
        "Answer at a node depends on answers from both children",
        "Validate or search a BST (in-order is sorted)",
        "Lowest common ancestor, build tree from traversals",
    ],
    gotchas=[
        "Return what the PARENT needs (one branch), update the global with both branches.",
        "BST validation needs (low, high) bounds, not just parent comparison.",
        "Base case: return for None first.",
    ],
    template='''def diameter(root):
    best = 0
    def height(node):
        nonlocal best
        if not node:
            return 0
        l, r = height(node.left), height(node.right)
        best = max(best, l + r)
        return 1 + max(l, r)
    height(root)
    return best''',
    keylines=[
        dict(line="best = max(best, l + r)", wrong=["best = max(best, 1 + max(l, r))", "best = max(l, r)"],
             why="A path can bend through this node: left height + right height edges."),
        dict(line="return 1 + max(l, r)", wrong=["return l + r", "return 1 + l + r"],
             why="The parent can only extend ONE branch, so return the taller height."),
    ],
),
dict(
    id="bfs", name="Trees: BFS", short="Tree BFS", color="#86efac",
    when="Process the tree level by level with a queue. Snapshot len(queue) to know where each level ends.",
    signals=[
        "Anything 'per level': level order, zigzag, right side view, row max",
        "Minimum depth / nearest something in a tree",
        "Width of a level",
    ],
    gotchas=[
        "Loop for _ in range(len(q)) to separate levels.",
        "popleft() from a deque: pop() would make it DFS.",
        "Handle the empty tree first.",
    ],
    template='''def level_order(root):
    if not root:
        return []
    res, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        res.append(level)
    return res''',
    keylines=[
        dict(line="for _ in range(len(q)):", wrong=["while q:", "for _ in range(len(res)):"],
             why="Freeze the current level's size so children land in the next level."),
        dict(line="node = q.popleft()", wrong=["node = q.pop()", "node = q[0]"],
             why="FIFO order is what makes it breadth-first."),
    ],
),
dict(
    id="heap", name="Heap / Top-K", short="Heap", color="#fb7185",
    when="Need repeated access to the smallest/largest item while items keep arriving. A size-k heap keeps the top k in O(n log k).",
    signals=[
        "k-th largest/smallest, top k frequent, k closest",
        "Repeatedly take the two biggest/smallest and combine",
        "Merge k sorted lists/streams",
        "Running median of a stream (two heaps)",
    ],
    gotchas=[
        "Python's heapq is a MIN-heap: push negatives for a max-heap.",
        "Top-k LARGEST → keep a MIN-heap of size k and evict the smallest.",
        "Push tuples (priority, tiebreak, item) when items aren't comparable.",
    ],
    template='''def kth_largest(nums, k):
    heap = []
    for x in nums:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)
    return heap[0]''',
    keylines=[
        dict(line="if len(heap) > k:", wrong=["if len(heap) >= k:", "if len(heap) < k:"],
             why="Allow exactly k items; pop only once we exceed k."),
        dict(line="heapq.heappush(heap, x)", wrong=["heapq.heappush(heap, -x)", "heap.append(x)"],
             why="A min-heap of the k largest exposes the k-th largest at heap[0]."),
    ],
),
dict(
    id="backtrack", name="Backtracking", short="Backtracking", color="#f97316",
    when="Build candidates step by step (choose → explore → un-choose) and prune when a partial choice can't work. Enumerates all combinations/permutations.",
    signals=[
        "Return ALL subsets / permutations / combinations",
        "Constraint puzzles: N-Queens, word search on a grid",
        "Generate all valid strings (parentheses, phone letters)",
        "Small n (≤ ~20) with exponential output",
    ],
    gotchas=[
        "Append a COPY of the path (path[:]).",
        "Undo every choice after recursing.",
        "Sort + skip equal neighbours to avoid duplicate results.",
    ],
    template='''def subsets(nums):
    res, path = [], []
    def dfs(i):
        if i == len(nums):
            res.append(path[:])
            return
        path.append(nums[i])
        dfs(i + 1)
        path.pop()
        dfs(i + 1)
    dfs(0)
    return res''',
    keylines=[
        dict(line="res.append(path[:])", wrong=["res.append(path)", "res += path"],
             why="path keeps changing; without a copy every saved result ends up as the same (empty) list."),
        dict(line="path.pop()", wrong=["path.pop(0)", "path.clear()"],
             why="Undo exactly the choice just made before exploring the 'skip it' branch."),
    ],
),
dict(
    id="graph", name="Graph BFS/DFS", short="Graph", color="#2dd4bf",
    when="Explore connected cells/nodes with BFS or DFS and a visited set. BFS gives shortest paths in unweighted graphs; multi-source BFS spreads from many starts at once.",
    signals=[
        "Grid of cells: count islands/regions, flood fill",
        "Shortest number of steps in an unweighted grid/graph",
        "Something spreads minute by minute from several sources",
        "Which cells can reach a border/ocean",
    ],
    gotchas=[
        "Mark visited when you ENQUEUE, not when you pop.",
        "Bounds-check before indexing the grid.",
        "Reverse the question (start from the border/target) when many starts share one goal.",
    ],
    template='''def bfs(grid, start):
    rows, cols = len(grid), len(grid[0])
    q = deque([start])
    seen = {start}
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if (nr, nc) in seen or grid[nr][nc] == 0:
                continue
            seen.add((nr, nc))
            q.append((nr, nc))
    return seen''',
    keylines=[
        dict(line="seen.add((nr, nc))", wrong=["seen.add((r, c))", "grid[r][c] = 0"],
             why="Mark the NEIGHBOR as seen when it's queued, or the same cell gets queued many times."),
        dict(line="seen = {start}", wrong=["seen = set()", "seen = []"],
             why="The start cell is visited from the beginning; otherwise a neighbor can re-queue it."),
    ],
),
dict(
    id="topo", name="Topological Sort", short="Topo Sort", color="#60a5fa",
    when="Order tasks with dependencies. Kahn's algorithm: repeatedly take nodes with in-degree 0. If not all nodes come out, there's a cycle.",
    signals=[
        "Prerequisites / dependencies / build order",
        "Detect a cycle in a DIRECTED graph",
        "Peel a graph from its leaves inward",
    ],
    gotchas=[
        "Edge direction: prerequisite → course.",
        "If the order has fewer than n nodes, there's a cycle.",
        "Decrement in-degree; enqueue when it hits exactly 0.",
    ],
    template='''def topo_order(n, edges):
    graph = defaultdict(list)
    indeg = [0] * n
    for a, b in edges:
        graph[a].append(b)
        indeg[b] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []''',
    keylines=[
        dict(line="indeg[b] += 1", wrong=["indeg[a] += 1", "indeg[b] = 1"],
             why="For edge a → b, b gains an incoming edge."),
        dict(line="if indeg[v] == 0:", wrong=["if indeg[v] <= 1:", "if indeg[v] != 0:"],
             why="A node is ready only when ALL its dependencies are done."),
        dict(line="return order if len(order) == n else []", wrong=["return order", "return order if order else []"],
             why="Nodes stuck in a cycle never reach in-degree 0, so a short order means a cycle."),
    ],
),
dict(
    id="uf", name="Union-Find", short="Union-Find", color="#818cf8",
    when="Track which items are connected as edges arrive. Near-O(1) union and find with path compression + union by rank.",
    signals=[
        "Number of connected components as edges are added",
        "Find the edge that creates a cycle in an undirected graph",
        "Group items by transitive equality (accounts, equations)",
    ],
    gotchas=[
        "Always union the ROOTS, not the raw nodes.",
        "Path compression in find() keeps trees flat.",
        "union() returning False means the two were already connected (a cycle).",
    ],
    template='''class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True''',
    keylines=[
        dict(line="ra, rb = self.find(a), self.find(b)", wrong=["ra, rb = self.parent[a], self.parent[b]", "ra, rb = a, b"],
             why="Compare and link ROOTS; a parent pointer may not be the root."),
        dict(line="self.parent[rb] = ra", wrong=["self.parent[b] = a", "self.parent[ra] = rb"],
             why="Attach the shorter tree's root under the taller tree's root (we swapped so ra is taller)."),
    ],
),
dict(
    id="wgraph", name="Shortest Path & MST", short="Dijkstra/MST", color="#e879f9",
    when="Weighted graphs: Dijkstra (min-heap by distance) for shortest paths with non-negative weights; Prim/Kruskal for minimum spanning trees; Bellman-Ford for 'at most k edges'.",
    signals=[
        "Weighted edges + minimum total cost/time between nodes",
        "Minimize the maximum edge along a path (effort, water level)",
        "Connect all points with minimum total cost (MST)",
        "Cheapest path with at most k stops",
    ],
    gotchas=[
        "Skip stale heap entries: if d > dist[u]: continue.",
        "Heap entries are (distance, node): distance first.",
        "Dijkstra breaks with negative weights.",
    ],
    template='''def dijkstra(n, adj, src):
    dist = [inf] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist''',
    keylines=[
        dict(line="if d > dist[u]:", wrong=["if d < dist[u]:", "if u in dist:"],
             why="An older, longer entry for u is stale; skip it."),
        dict(line="pq = [(0, src)]", wrong=["pq = [(src, 0)]", "pq = [src]"],
             why="heapq orders tuples by the first element, so distance must come first."),
        dict(line="heapq.heappush(pq, (nd, v))", wrong=["heapq.heappush(pq, (w, v))", "heapq.heappush(pq, (v, nd))"],
             why="Push the TOTAL distance to v. Pushing only the edge weight is Prim's MST."),
    ],
),
dict(
    id="dp1", name="1-D Dynamic Programming", short="1-D DP", color="#facc15",
    when="The answer for i depends on a few earlier answers. Define dp[i], write the recurrence, fill in order (often with O(1) rolling variables).",
    signals=[
        "Count the ways / min cost to reach step n",
        "Choose or skip each element with a constraint (no two adjacent)",
        "Can a string be split into dictionary words?",
        "Longest increasing subsequence, coin change",
    ],
    gotchas=[
        "Write the state in words first: 'dp[i] = best answer using the first i items'.",
        "Base cases decide everything: dp[0] for the empty prefix.",
        "Greedy fails when a locally best choice blocks a better future, which is why we use DP.",
    ],
    template='''def rob(nums):
    prev2, prev1 = 0, 0
    for x in nums:
        cur = max(prev1, prev2 + x)
        prev2, prev1 = prev1, cur
    return prev1''',
    keylines=[
        dict(line="cur = max(prev1, prev2 + x)", wrong=["cur = max(prev1, prev1 + x)", "cur = prev2 + x"],
             why="Either skip this house (prev1) or rob it and add the best from two houses back."),
        dict(line="prev2, prev1 = prev1, cur", wrong=["prev2, prev1 = cur, prev1", "prev1 = cur"],
             why="Slide the window: old prev1 becomes prev2, the new value becomes prev1."),
    ],
),
dict(
    id="dp2", name="2-D Dynamic Programming", short="2-D DP", color="#fbbf24",
    when="State needs two indices: positions in two strings, grid coordinates, or (item, capacity). Fill a table where each cell uses its neighbours.",
    signals=[
        "Compare two strings: LCS, edit distance, interleaving",
        "Count paths in a grid",
        "Knapsack: items × capacity, count ways to make an amount",
        "Interval DP: best answer for range [i, j]",
    ],
    gotchas=[
        "Use an (m+1) × (n+1) table so row/col 0 represent empty prefixes.",
        "Build rows with a comprehension, not [[0]*n]*m (aliasing!).",
        "Coin change II: loop coins OUTSIDE to count combinations, not permutations.",
    ],
    template='''def lcs(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]''',
    keylines=[
        dict(line="dp = [[0] * (n + 1) for _ in range(m + 1)]", wrong=["dp = [[0] * (n + 1)] * (m + 1)", "dp = [0] * (n + 1) * (m + 1)"],
             why="Multiplying a list of lists makes every row the SAME object."),
        dict(line="if a[i - 1] == b[j - 1]:", wrong=["if a[i] == b[j]:", "if a[i - 1] == b[j]:"],
             why="dp row i covers a[:i], so the newest character is a[i - 1]."),
        dict(line="dp[i][j] = dp[i - 1][j - 1] + 1", wrong=["dp[i][j] = dp[i - 1][j] + 1", "dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]) + 1"],
             why="A match extends the LCS of both prefixes without these characters (diagonal)."),
    ],
),
dict(
    id="greedy", name="Greedy", short="Greedy", color="#a3e635",
    when="Make the locally best choice and never revisit it. Works when you can argue no better future is lost (exchange argument).",
    signals=[
        "Can you reach the end / minimum jumps",
        "Max subarray sum (Kadane: drop a negative running sum)",
        "Partition a string so each letter is in one part",
        "Circular route with gas/cost: where to start",
    ],
    gotchas=[
        "Test the greedy idea on a small counterexample before trusting it.",
        "Track the farthest reach / running best in one pass.",
        "If greedy fails on an example, it's probably DP.",
    ],
    template='''def can_jump(nums):
    reach = 0
    for i, x in enumerate(nums):
        if i > reach:
            return False
        reach = max(reach, i + x)
    return True''',
    keylines=[
        dict(line="if i > reach:", wrong=["if i >= reach:", "if x == 0:"],
             why="Index reach itself is reachable; we're stuck only if i is BEYOND it."),
        dict(line="reach = max(reach, i + x)", wrong=["reach = i + x", "reach = max(reach, x)"],
             why="Keep the farthest index reachable from ANY earlier position."),
    ],
),
dict(
    id="intervals", name="Intervals", short="Intervals", color="#f59e0b",
    when="Sort intervals by start (or end) and sweep, merging or counting overlaps as you go.",
    signals=[
        "Merge overlapping ranges / insert a new range",
        "Minimum removals so nothing overlaps (sort by END)",
        "Minimum arrows/rooms covering intervals",
        "Intersections of two sorted interval lists",
    ],
    gotchas=[
        "Merging: sort by start. Max non-overlapping: sort by end.",
        "Extend with max(end, ...): a later interval can be fully contained.",
        "Decide whether touching endpoints count as overlap.",
    ],
    template='''def merge(intervals):
    intervals.sort(key=lambda iv: iv[0])
    res = []
    for start, end in intervals:
        if res and start <= res[-1][1]:
            res[-1][1] = max(res[-1][1], end)
        else:
            res.append([start, end])
    return res''',
    keylines=[
        dict(line="res[-1][1] = max(res[-1][1], end)", wrong=["res[-1][1] = end", "res[-1][1] = min(res[-1][1], end)"],
             why="The new interval may sit entirely inside the previous one."),
        dict(line="intervals.sort(key=lambda iv: iv[0])", wrong=["intervals.sort(key=lambda iv: iv[1])", "intervals.sort(key=lambda iv: iv[1] - iv[0])"],
             why="Merging needs start order so each interval only overlaps the last merged one."),
    ],
),
dict(
    id="trie", name="Trie", short="Trie", color="#67e8f9",
    when="A prefix tree of characters. Insert/search words in O(length) and share prefixes, which is great with backtracking over a board.",
    signals=[
        "Prefix search / autocomplete / startsWith",
        "Many words searched at once on a grid",
        "Wildcard character search ('.' matches anything)",
    ],
    gotchas=[
        "Mark word ends explicitly (a flag or '$' key).",
        "Don't overwrite an existing child when inserting.",
        "Prune trie nodes during board search to avoid re-finding words.",
    ],
    template='''class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def starts_with(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return False
            node = node[ch]
        return True''',
    keylines=[
        dict(line="node = node.setdefault(ch, {})", wrong=["node[ch] = {}", "node = {ch: {}}"],
             why="setdefault reuses an existing child; assigning {} would wipe previously inserted words."),
        dict(line="node = node[ch]", wrong=["node = self.root[ch]", "node = node.get(ch, {})"],
             why="Walk DOWN from the current node, one character at a time."),
    ],
),
dict(
    id="bits", name="Bit Manipulation", short="Bits", color="#94a3b8",
    when="Use XOR, AND, and shifts for O(1)-space tricks: XOR cancels pairs, n & (n-1) drops the lowest set bit.",
    signals=[
        "Every element appears twice except one",
        "Count set bits / bit patterns for 0..n",
        "Find the missing number with O(1) space",
        "Reverse or inspect bits of a 32-bit integer",
    ],
    gotchas=[
        "x ^ x = 0 and x ^ 0 = x.",
        "n & (n - 1) clears the lowest set bit.",
        "Python ints are unbounded: mask with 0xFFFFFFFF for 32-bit behaviour.",
    ],
    template='''def single_number(nums):
    x = 0
    for n in nums:
        x ^= n
    return x

def count_ones(n):
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count''',
    keylines=[
        dict(line="x ^= n", wrong=["x |= n", "x &= n"],
             why="XOR cancels each pair (a ^ a = 0), leaving the single number."),
        dict(line="n &= n - 1", wrong=["n &= n + 1", "n >>= 2"],
             why="n & (n - 1) removes exactly the lowest set bit, so the loop runs once per 1-bit."),
    ],
),
]

# Patterns that are easy to confuse with each other: used to pick hard distractors.
CONFUSERS = {
    "hash": ["prefix", "two", "window", "heap"],
    "prefix": ["window", "hash", "two", "dp1"],
    "two": ["window", "bsearch", "hash", "greedy"],
    "window": ["two", "prefix", "hash", "dp1"],
    "stack": ["mono", "backtrack", "hash"],
    "mono": ["stack", "heap", "two", "window"],
    "bsearch": ["two", "heap", "greedy", "dp1"],
    "linked": ["two", "stack", "heap"],
    "tree": ["bfs", "graph", "dp1", "backtrack"],
    "bfs": ["tree", "graph", "heap"],
    "heap": ["bsearch", "greedy", "intervals", "hash"],
    "backtrack": ["dp1", "dp2", "graph", "tree"],
    "graph": ["bfs", "uf", "topo", "backtrack", "dp2"],
    "topo": ["graph", "uf", "tree"],
    "uf": ["graph", "topo", "hash"],
    "wgraph": ["graph", "heap", "dp2", "uf"],
    "dp1": ["greedy", "dp2", "backtrack", "window"],
    "dp2": ["dp1", "backtrack", "greedy", "graph"],
    "greedy": ["dp1", "heap", "intervals", "two"],
    "intervals": ["greedy", "heap", "two"],
    "trie": ["backtrack", "hash", "graph"],
    "bits": ["hash", "two", "dp1"],
}
