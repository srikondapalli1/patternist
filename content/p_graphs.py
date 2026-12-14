from _lib import P

GRAPH = [
P("number-of-islands", "Number of Islands", 200, "M",
  "Count the separate blobs of land ('1') in a grid of water ('0').",
  """Given an m×n grid of '1' (land) and '0' (water), return the number of islands. An island is land connected horizontally or vertically.""",
  ["grid", "count connected regions"],
  "Scan cells; each unvisited land cell starts a new island: flood-fill it (DFS/BFS) to mark the whole island visited.",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def numIslands(self, grid):
          R, C = len(grid), len(grid[0])
          def sink(r, c):
              if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != "1":
                  return
              grid[r][c] = "0"
              sink(r + 1, c); sink(r - 1, c); sink(r, c + 1); sink(r, c - 1)
          count = 0
          for r in range(R):
              for c in range(C):
                  if grid[r][c] == "1":
                      sink(r, c)
                      count += 1
          return count
  """,
  [(([["1", "1", "1", "1", "0"], ["1", "1", "0", "1", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "0", "0", "0"]],), 1),
   (([["1", "1", "0", "0", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "1", "0", "0"], ["0", "0", "0", "1", "1"]],), 3),
   (([["0"]],), 0)],
  fn="numIslands", args="grid: List[List[str]]", ret="int",
  trap=("dp2", "Cells don't build on each other in a fixed order; connectivity needs graph traversal.")),

P("max-area-of-island", "Max Area of Island", 695, "M",
  "Size of the biggest island in a 0/1 grid.",
  """Given a binary grid (1 = land), return the area (number of cells) of the largest island, or 0 if there is none. Islands connect 4-directionally.""",
  ["grid", "size of each connected region"],
  "Flood-fill each new island and return its cell count from the DFS; keep the max.",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def maxAreaOfIsland(self, grid):
          R, C = len(grid), len(grid[0])
          def area(r, c):
              if r < 0 or c < 0 or r >= R or c >= C or grid[r][c] != 1:
                  return 0
              grid[r][c] = 0
              return 1 + area(r + 1, c) + area(r - 1, c) + area(r, c + 1) + area(r, c - 1)
          return max(area(r, c) for r in range(R) for c in range(C))
  """,
  [(([[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1], [0, 1, 1, 1]],), 6), (([[0, 0, 0]],), 0),
   (([[0, 0, 1, 0, 0], [0, 1, 1, 0, 0], [0, 0, 0, 1, 1], [1, 0, 0, 1, 0]],), 3)],
  fn="maxAreaOfIsland", args="grid: List[List[int]]", ret="int"),

P("rotting-oranges", "Rotting Oranges", 994, "M",
  "Rot spreads to neighbours each minute. When is every orange rotten?",
  """In a grid, 0 = empty, 1 = fresh orange, 2 = rotten orange. Each minute, fresh oranges next to a rotten one rot. Return the minutes until no fresh orange remains, or -1 if impossible.""",
  ["spreads simultaneously from MANY sources", "minimum minutes → BFS layers"],
  "Multi-source BFS: queue all rotten oranges at time 0, spread level by level, count fresh ones left.",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def orangesRotting(self, grid):
          R, C = len(grid), len(grid[0])
          q = deque()
          fresh = 0
          for r in range(R):
              for c in range(C):
                  if grid[r][c] == 2:
                      q.append((r, c))
                  elif grid[r][c] == 1:
                      fresh += 1
          minutes = 0
          while q and fresh:
              minutes += 1
              for _ in range(len(q)):
                  r, c = q.popleft()
                  for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1:
                          grid[nr][nc] = 2
                          fresh -= 1
                          q.append((nr, nc))
          return -1 if fresh else minutes
  """,
  [(([[2, 1, 1], [1, 1, 0], [0, 1, 1]],), 4), (([[2, 1, 1], [0, 1, 1], [1, 0, 1]],), -1), (([[0, 2]],), 0)],
  fn="orangesRotting", args="grid: List[List[int]]", ret="int",
  trap=("tree", "DFS from each rotten orange doesn't give simultaneous minute-by-minute spread; BFS layers do.")),

P("pacific-atlantic-water-flow", "Pacific Atlantic Water Flow", 417, "M",
  "Which cells can drain to BOTH the top/left ocean and the bottom/right ocean?",
  """Given a height grid bordered by the Pacific (top/left) and Atlantic (bottom/right), water flows to neighbours with height ≤ current. Return all cells from which water can reach both oceans.""",
  ["many starts, shared goals → search BACKWARDS from the oceans"],
  "DFS/BFS from each ocean's border going UPHILL (neighbour height ≥ current). Answer = cells reached from both.",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def pacificAtlantic(self, heights):
          R, C = len(heights), len(heights[0])
          def reach(starts):
              seen = set(starts)
              stack = list(starts)
              while stack:
                  r, c = stack.pop()
                  for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                      if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen and heights[nr][nc] >= heights[r][c]:
                          seen.add((nr, nc))
                          stack.append((nr, nc))
              return seen
          pac = reach([(0, c) for c in range(C)] + [(r, 0) for r in range(R)])
          atl = reach([(R - 1, c) for c in range(C)] + [(r, C - 1) for r in range(R)])
          return [[r, c] for r, c in pac & atl]
  """,
  [(([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]],),
    [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]), (([[1]],), [[0, 0]])],
  fn="pacificAtlantic", args="heights: List[List[int]]", ret="List[List[int]]", cmp="unordered"),

P("surrounded-regions", "Surrounded Regions", 130, "M",
  "Flip every 'O' region that's completely enclosed by 'X'.",
  """Given a board of 'X' and 'O', capture every region of 'O's that is fully surrounded by 'X' (not connected to the border) by flipping it to 'X'. Modify in place.""",
  ["regions touching the BORDER survive → start from the border"],
  "Mark every 'O' connected to the border as safe (DFS from border cells). Then flip remaining 'O' → 'X' and safe → 'O'.",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def solve(self, board):
          R, C = len(board), len(board[0])
          def mark(r, c):
              if r < 0 or c < 0 or r >= R or c >= C or board[r][c] != "O":
                  return
              board[r][c] = "S"
              mark(r + 1, c); mark(r - 1, c); mark(r, c + 1); mark(r, c - 1)
          for r in range(R):
              mark(r, 0); mark(r, C - 1)
          for c in range(C):
              mark(0, c); mark(R - 1, c)
          for r in range(R):
              for c in range(C):
                  board[r][c] = "O" if board[r][c] == "S" else "X"
  """,
  [(([["X", "X", "X", "X"], ["X", "O", "O", "X"], ["X", "X", "O", "X"], ["X", "O", "X", "X"]],),
    [["X", "X", "X", "X"], ["X", "X", "X", "X"], ["X", "X", "X", "X"], ["X", "O", "X", "X"]]),
   (([["X"]],), [["X"]])],
  fn="solve", args="board: List[List[str]]", ret="None", retk="inplace:0"),

P("word-ladder", "Word Ladder", 127, "H",
  "Fewest one-letter changes to turn one word into another via a dictionary.",
  """Transform beginWord into endWord by changing one letter at a time, where every intermediate word must be in wordList. Return the number of words in the shortest sequence (including both ends), or 0 if impossible.""",
  ["SHORTEST sequence of steps", "unweighted graph of words"],
  "BFS from beginWord. Neighbours: for each position try a–z (or use wildcard buckets like h*t). First time you reach endWord is shortest.",
  "O(N · L · 26)", "O(N · L)",
  """
  class Solution:
      def ladderLength(self, beginWord, endWord, wordList):
          words = set(wordList)
          if endWord not in words:
              return 0
          q = deque([(beginWord, 1)])
          seen = {beginWord}
          while q:
              w, d = q.popleft()
              if w == endWord:
                  return d
              for i in range(len(w)):
                  for ch in "abcdefghijklmnopqrstuvwxyz":
                      nw = w[:i] + ch + w[i + 1:]
                      if nw in words and nw not in seen:
                          seen.add(nw)
                          q.append((nw, d + 1))
          return 0
  """,
  [(("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), 5), (("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), 0),
   (("a", "c", ["a", "b", "c"]), 2)],
  fn="ladderLength", args="beginWord: str, endWord: str, wordList: List[str]", ret="int",
  trap=("backtrack", "DFS/backtracking explores every path; BFS finds the shortest one first.")),

P("shortest-path-in-binary-matrix", "Shortest Path in Binary Matrix", 1091, "M",
  "Fewest cells from top-left to bottom-right through 0s, moving in 8 directions.",
  """Given an n×n binary grid, return the length (in cells) of the shortest clear path from top-left to bottom-right, moving 8-directionally through 0 cells only. Return -1 if none.""",
  ["shortest path", "unweighted grid → BFS"],
  "BFS from (0,0) over the 8 neighbours, marking cells visited when enqueued; the first arrival at the corner is shortest.",
  "O(n²)", "O(n²)",
  """
  class Solution:
      def shortestPathBinaryMatrix(self, grid):
          n = len(grid)
          if grid[0][0] or grid[n - 1][n - 1]:
              return -1
          q = deque([(0, 0, 1)])
          grid[0][0] = 1
          while q:
              r, c, d = q.popleft()
              if r == n - 1 and c == n - 1:
                  return d
              for dr in (-1, 0, 1):
                  for dc in (-1, 0, 1):
                      nr, nc = r + dr, c + dc
                      if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                          grid[nr][nc] = 1
                          q.append((nr, nc, d + 1))
          return -1
  """,
  [(([[0, 1], [1, 0]],), 2), (([[0, 0, 0], [1, 1, 0], [1, 1, 0]],), 4), (([[1, 0, 0], [1, 1, 0], [1, 1, 0]],), -1)],
  fn="shortestPathBinaryMatrix", args="grid: List[List[int]]", ret="int",
  trap=("wgraph", "All steps cost 1, so plain BFS already gives shortest paths; Dijkstra is overkill.")),
]

TOPO = [
P("course-schedule", "Course Schedule", 207, "M",
  "Given prerequisites, can you finish every course?",
  """There are numCourses courses labelled 0..n-1. prerequisites[i] = [a, b] means you must take b before a. Return true if you can finish all courses.""",
  ["prerequisites", "possible iff NO cycle in a directed graph"],
  "Kahn's algorithm: count in-degrees, repeatedly take courses with in-degree 0. If all n come out, there's no cycle.",
  "O(V + E)", "O(V + E)",
  """
  class Solution:
      def canFinish(self, numCourses, prerequisites):
          g = defaultdict(list)
          indeg = [0] * numCourses
          for a, b in prerequisites:
              g[b].append(a)
              indeg[a] += 1
          q = deque(i for i in range(numCourses) if indeg[i] == 0)
          done = 0
          while q:
              u = q.popleft()
              done += 1
              for v in g[u]:
                  indeg[v] -= 1
                  if indeg[v] == 0:
                      q.append(v)
          return done == numCourses
  """,
  [((2, [[1, 0]]), True), ((2, [[1, 0], [0, 1]]), False), ((3, [[1, 0], [2, 1]]), True)],
  fn="canFinish", args="numCourses: int, prerequisites: List[List[int]]", ret="bool",
  trap=("uf", "Union-Find detects cycles in UNDIRECTED graphs; prerequisites are directed.")),

P("course-schedule-ii", "Course Schedule II", 210, "M",
  "Return a valid order to take all courses, or [] if impossible.",
  """Same setup as Course Schedule ([a, b] means b before a). Return any valid ordering of all courses, or an empty list if it's impossible.""",
  ["dependency ordering"],
  "Kahn's algorithm, appending nodes as they reach in-degree 0. If the order is shorter than n, return [].",
  "O(V + E)", "O(V + E)",
  """
  class Solution:
      def findOrder(self, numCourses, prerequisites):
          g = defaultdict(list)
          indeg = [0] * numCourses
          for a, b in prerequisites:
              g[b].append(a)
              indeg[a] += 1
          q = deque(i for i in range(numCourses) if indeg[i] == 0)
          order = []
          while q:
              u = q.popleft()
              order.append(u)
              for v in g[u]:
                  indeg[v] -= 1
                  if indeg[v] == 0:
                      q.append(v)
          return order if len(order) == numCourses else []
  """,
  [((2, [[1, 0]]), [0, 1]), ((4, [[1, 0], [2, 0], [3, 1], [3, 2]]), [0, 1, 2, 3]), ((2, [[0, 1], [1, 0]]), []), ((1, []), [0])],
  fn="findOrder", args="numCourses: int, prerequisites: List[List[int]]", ret="List[int]", cmp="topo"),

P("minimum-height-trees", "Minimum Height Trees", 310, "M",
  "Which root(s) make an undirected tree as short as possible?",
  """Given a tree of n nodes (undirected edges), return all nodes that, when chosen as root, give the minimum tree height.""",
  ["center of a tree", "peel leaves layer by layer"],
  "Repeatedly remove all current leaves (degree 1), like topological sort from the outside in. The last 1–2 nodes are the centers.",
  "O(n)", "O(n)",
  """
  class Solution:
      def findMinHeightTrees(self, n, edges):
          if n <= 2:
              return list(range(n))
          g = defaultdict(set)
          for a, b in edges:
              g[a].add(b)
              g[b].add(a)
          leaves = [i for i in range(n) if len(g[i]) == 1]
          remaining = n
          while remaining > 2:
              remaining -= len(leaves)
              nxt = []
              for leaf in leaves:
                  nb = g[leaf].pop()
                  g[nb].discard(leaf)
                  if len(g[nb]) == 1:
                      nxt.append(nb)
              leaves = nxt
          return leaves
  """,
  [((4, [[1, 0], [1, 2], [1, 3]]), [1]), ((6, [[3, 0], [3, 1], [3, 2], [3, 4], [5, 4]]), [3, 4]), ((1, []), [0])],
  fn="findMinHeightTrees", args="n: int, edges: List[List[int]]", ret="List[int]", cmp="unordered",
  trap=("bfs", "BFS from every node is O(n²); trimming leaves finds the center in O(n).")),

P("find-eventual-safe-states", "Find Eventual Safe States", 802, "M",
  "Which nodes of a directed graph can never end up in a cycle?",
  """A node is safe if every path from it leads to a terminal node (no outgoing edges). Given graph[i] = list of i's neighbours, return all safe nodes in ascending order.""",
  ["directed graph", "nodes that can't reach a cycle"],
  "Reverse the edges and run Kahn's from terminal nodes (out-degree 0). Everything that gets removed is safe.",
  "O(V + E)", "O(V + E)",
  """
  class Solution:
      def eventualSafeNodes(self, graph):
          n = len(graph)
          rev = defaultdict(list)
          out = [len(g) for g in graph]
          for u, vs in enumerate(graph):
              for v in vs:
                  rev[v].append(u)
          q = deque(i for i in range(n) if out[i] == 0)
          safe = []
          while q:
              v = q.popleft()
              safe.append(v)
              for u in rev[v]:
                  out[u] -= 1
                  if out[u] == 0:
                      q.append(u)
          return sorted(safe)
  """,
  [(([[1, 2], [2, 3], [5], [0], [5], [], []],), [2, 4, 5, 6]), (([[1, 2, 3, 4], [1, 2], [3, 4], [0, 4], []],), [4])],
  fn="eventualSafeNodes", args="graph: List[List[int]]", ret="List[int]"),
]

UF = [
P("redundant-connection", "Redundant Connection", 684, "M",
  "A tree got one extra edge. Which edge closes the cycle?",
  """A tree with nodes 1..n had one extra edge added. Given the edges in order, return the edge that can be removed so the graph is a tree again. If several answers exist, return the last one in the input.""",
  ["undirected", "first edge whose endpoints are already connected"],
  "Union-Find: process edges in order; the first edge whose endpoints already share a root creates the cycle.",
  "O(n α(n))", "O(n)",
  """
  class Solution:
      def findRedundantConnection(self, edges):
          parent = list(range(len(edges) + 1))
          def find(x):
              while parent[x] != x:
                  parent[x] = parent[parent[x]]
                  x = parent[x]
              return x
          for a, b in edges:
              ra, rb = find(a), find(b)
              if ra == rb:
                  return [a, b]
              parent[ra] = rb
  """,
  [(([[1, 2], [1, 3], [2, 3]],), [2, 3]), (([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]],), [1, 4])],
  fn="findRedundantConnection", args="edges: List[List[int]]", ret="List[int]",
  trap=("topo", "Topological sort is for directed graphs; this one is undirected.")),

P("number-of-provinces", "Number of Provinces", 547, "M",
  "Count groups of cities connected directly or indirectly.",
  """isConnected[i][j] = 1 means city i and j are directly connected. A province is a group of cities connected directly or indirectly. Return the number of provinces.""",
  ["count connected components"],
  "Union every connected pair; count distinct roots. (DFS from each unvisited city works too.)",
  "O(n² α(n))", "O(n)",
  """
  class Solution:
      def findCircleNum(self, isConnected):
          n = len(isConnected)
          parent = list(range(n))
          def find(x):
              while parent[x] != x:
                  parent[x] = parent[parent[x]]
                  x = parent[x]
              return x
          groups = n
          for i in range(n):
              for j in range(i + 1, n):
                  if isConnected[i][j]:
                      ri, rj = find(i), find(j)
                      if ri != rj:
                          parent[ri] = rj
                          groups -= 1
          return groups
  """,
  [(([[1, 1, 0], [1, 1, 0], [0, 0, 1]],), 2), (([[1, 0, 0], [0, 1, 0], [0, 0, 1]],), 3)],
  fn="findCircleNum", args="isConnected: List[List[int]]", ret="int"),

P("satisfiability-of-equality-equations", "Satisfiability of Equality Equations", 990, "M",
  "Can variables satisfy all the 'a==b' and 'a!=b' statements at once?",
  """Given equations like "a==b" or "b!=c" over lowercase variables, return true if you can assign integers to variables so all equations hold.""",
  ["equality is transitive → groups", "check != against groups"],
  "First union all '==' pairs, then check that no '!=' pair shares a root.",
  "O(n)", "O(26)",
  """
  class Solution:
      def equationsPossible(self, equations):
          parent = {c: c for c in "abcdefghijklmnopqrstuvwxyz"}
          def find(x):
              while parent[x] != x:
                  parent[x] = parent[parent[x]]
                  x = parent[x]
              return x
          for e in equations:
              if e[1] == "=":
                  parent[find(e[0])] = find(e[3])
          return all(find(e[0]) != find(e[3]) for e in equations if e[1] == "!")
  """,
  [((["a==b", "b!=a"],), False), ((["b==a", "a==b"],), True), ((["a==b", "b==c", "a==c"],), True), ((["a==b", "b!=c", "c==a"],), False)],
  fn="equationsPossible", args="equations: List[str]", ret="bool"),

P("number-of-operations-to-make-network-connected", "Number of Operations to Make Network Connected", 1319, "M",
  "Move cables so every computer is connected: minimum moves?",
  """n computers, connections[i] = [a, b] cables. You may unplug a cable and reconnect it elsewhere. Return the minimum number of moves to connect all computers, or -1 if impossible.""",
  ["count components", "extra (redundant) edges are free cables"],
  "Need at least n-1 cables (else -1). Answer = (number of components) - 1, found with Union-Find.",
  "O(E α(n))", "O(n)",
  """
  class Solution:
      def makeConnected(self, n, connections):
          if len(connections) < n - 1:
              return -1
          parent = list(range(n))
          def find(x):
              while parent[x] != x:
                  parent[x] = parent[parent[x]]
                  x = parent[x]
              return x
          comps = n
          for a, b in connections:
              ra, rb = find(a), find(b)
              if ra != rb:
                  parent[ra] = rb
                  comps -= 1
          return comps - 1
  """,
  [((4, [[0, 1], [0, 2], [1, 2]]), 1), ((6, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3]]), 2), ((6, [[0, 1], [0, 2], [0, 3], [1, 2]]), -1)],
  fn="makeConnected", args="n: int, connections: List[List[int]]", ret="int"),

P("accounts-merge", "Accounts Merge", 721, "M",
  "Merge user accounts that share any email.",
  """Each account is [name, email1, email2, ...]. Two accounts belong to the same person if they share an email. Merge them and return each person as [name, sorted emails...], in any order.""",
  ["transitive 'shares an email' grouping"],
  "Union each account's emails together; group emails by root; output name + sorted emails per group.",
  "O(N log N)", "O(N)",
  """
  class Solution:
      def accountsMerge(self, accounts):
          parent = {}
          def find(x):
              parent.setdefault(x, x)
              while parent[x] != x:
                  parent[x] = parent[parent[x]]
                  x = parent[x]
              return x
          owner = {}
          for acc in accounts:
              for e in acc[1:]:
                  owner[e] = acc[0]
                  parent[find(e)] = find(acc[1])
          groups = defaultdict(list)
          for e in owner:
              groups[find(e)].append(e)
          return [[owner[root]] + sorted(es) for root, es in groups.items()]
  """,
  [(([["John", "johnsmith@mail.com", "john_newyork@mail.com"], ["John", "johnsmith@mail.com", "john00@mail.com"],
      ["Mary", "mary@mail.com"], ["John", "johnnybravo@mail.com"]],),
    [["John", "john00@mail.com", "john_newyork@mail.com", "johnsmith@mail.com"], ["Mary", "mary@mail.com"], ["John", "johnnybravo@mail.com"]]),
   (([["A", "a@x"], ["A", "b@x"], ["A", "a@x", "b@x"]],), [["A", "a@x", "b@x"]])],
  fn="accountsMerge", args="accounts: List[List[str]]", ret="List[List[str]]", cmp="unordered"),
]

WGRAPH = [
P("network-delay-time", "Network Delay Time", 743, "M",
  "Signal starts at node k along weighted directed edges: when has everyone got it?",
  """times[i] = [u, v, w] is a directed edge taking w time. A signal is sent from node k. Return the time for all n nodes (labelled 1..n) to receive it, or -1 if some never do.""",
  ["weighted directed edges", "shortest time from one source"],
  "Dijkstra from k; the answer is the maximum shortest distance (or -1 if any node is unreachable).",
  "O(E log V)", "O(V + E)",
  """
  class Solution:
      def networkDelayTime(self, times, n, k):
          g = defaultdict(list)
          for u, v, w in times:
              g[u].append((v, w))
          dist = {}
          pq = [(0, k)]
          while pq:
              d, u = heapq.heappop(pq)
              if u in dist:
                  continue
              dist[u] = d
              for v, w in g[u]:
                  if v not in dist:
                      heapq.heappush(pq, (d + w, v))
          return max(dist.values()) if len(dist) == n else -1
  """,
  [(([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2), 2), (([[1, 2, 1]], 2, 1), 1), (([[1, 2, 1]], 2, 2), -1)],
  fn="networkDelayTime", args="times: List[List[int]], n: int, k: int", ret="int",
  trap=("graph", "Plain BFS assumes every edge costs the same; weights need Dijkstra.")),

P("path-with-minimum-effort", "Path With Minimum Effort", 1631, "M",
  "Hike across a height grid minimising the biggest single climb.",
  """Given a grid of heights, travel from top-left to bottom-right (4 directions). A route's effort is the maximum absolute height difference between consecutive cells. Return the minimum effort.""",
  ["minimise the MAXIMUM edge on a path"],
  "Dijkstra where a path's cost is max(edge) instead of sum. (Binary search on effort + BFS also works.)",
  "O(mn log mn)", "O(mn)",
  """
  class Solution:
      def minimumEffortPath(self, heights):
          R, C = len(heights), len(heights[0])
          best = [[float("inf")] * C for _ in range(R)]
          best[0][0] = 0
          pq = [(0, 0, 0)]
          while pq:
              e, r, c = heapq.heappop(pq)
              if (r, c) == (R - 1, C - 1):
                  return e
              if e > best[r][c]:
                  continue
              for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if 0 <= nr < R and 0 <= nc < C:
                      ne = max(e, abs(heights[nr][nc] - heights[r][c]))
                      if ne < best[nr][nc]:
                          best[nr][nc] = ne
                          heapq.heappush(pq, (ne, nr, nc))
  """,
  [(([[1, 2, 2], [3, 8, 2], [5, 3, 5]],), 2), (([[1, 2, 3], [3, 8, 4], [5, 3, 5]],), 1),
   (([[1, 2, 1, 1, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 1, 1, 2, 1]],), 0)],
  fn="minimumEffortPath", args="heights: List[List[int]]", ret="int",
  trap=("dp2", "You can move in all 4 directions, so there's no acyclic order for DP.")),

P("cheapest-flights-within-k-stops", "Cheapest Flights Within K Stops", 787, "M",
  "Cheapest flight route from src to dst using at most k stops.",
  """Given flights [from, to, price], return the cheapest price from src to dst using at most k stops (k + 1 flights), or -1.""",
  ["shortest path with a LIMIT on edges"],
  "Bellman-Ford for k + 1 rounds, relaxing from a COPY of last round's prices so each round adds at most one edge.",
  "O(k · E)", "O(n)",
  """
  class Solution:
      def findCheapestPrice(self, n, flights, src, dst, k):
          price = [float("inf")] * n
          price[src] = 0
          for _ in range(k + 1):
              nxt = price[:]
              for u, v, w in flights:
                  if price[u] + w < nxt[v]:
                      nxt[v] = price[u] + w
              price = nxt
          return -1 if price[dst] == float("inf") else price[dst]
  """,
  [((4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1), 700),
   ((3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1), 200), ((3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0), 500)],
  fn="findCheapestPrice", args="n: int, flights: List[List[int]], src: int, dst: int, k: int", ret="int"),

P("min-cost-to-connect-all-points", "Min Cost to Connect All Points", 1584, "M",
  "Connect every point with Manhattan-distance cables at minimum total cost.",
  """Given points on a plane, the cost to connect two points is their Manhattan distance. Return the minimum cost to connect all points (any path between any two).""",
  ["connect ALL nodes, minimum total weight → MST"],
  "Prim's: grow a tree from point 0, always adding the cheapest edge to an unvisited point (O(n²) array version is ideal for dense graphs).",
  "O(n²)", "O(n)",
  """
  class Solution:
      def minCostConnectPoints(self, points):
          n = len(points)
          dist = [float("inf")] * n
          dist[0] = 0
          used = [False] * n
          total = 0
          for _ in range(n):
              u = min((d, i) for i, d in enumerate(dist) if not used[i])[1]
              used[u] = True
              total += dist[u]
              for v in range(n):
                  if not used[v]:
                      d = abs(points[u][0] - points[v][0]) + abs(points[u][1] - points[v][1])
                      dist[v] = min(dist[v], d)
          return total
  """,
  [(([[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]],), 20), (([[3, 12], [-2, 5], [-4, 1]],), 18), (([[0, 0]],), 0)],
  fn="minCostConnectPoints", args="points: List[List[int]]", ret="int",
  trap=("greedy", "Connecting each point to its nearest neighbour can leave separate clusters; MST guarantees one tree.")),

P("swim-in-rising-water", "Swim in Rising Water", 778, "H",
  "Water rises over time: earliest moment you can swim corner to corner?",
  """In an n×n grid of elevations, at time t you can swim between adjacent cells if both have elevation ≤ t. Return the least time to go from top-left to bottom-right.""",
  ["minimise the MAXIMUM elevation on the path"],
  "Dijkstra with cost = max elevation so far, popping the smallest from a heap.",
  "O(n² log n)", "O(n²)",
  """
  class Solution:
      def swimInWater(self, grid):
          n = len(grid)
          seen = {(0, 0)}
          pq = [(grid[0][0], 0, 0)]
          while pq:
              t, r, c = heapq.heappop(pq)
              if r == n - 1 and c == n - 1:
                  return t
              for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                      seen.add((nr, nc))
                      heapq.heappush(pq, (max(t, grid[nr][nc]), nr, nc))
  """,
  [(([[0, 2], [1, 3]],), 3), (([[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]],), 16)],
  fn="swimInWater", args="grid: List[List[int]]", ret="int"),

P("path-with-maximum-probability", "Path with Maximum Probability", 1514, "M",
  "Most reliable route: maximise the product of edge success probabilities.",
  """Given an undirected graph with edge success probabilities, return the maximum probability of reaching end_node from start_node (product along the path), or 0 if unreachable.""",
  ["best path where weights MULTIPLY (all ≤ 1)"],
  "Dijkstra with a MAX-heap on probability (push negatives); multiplying by ≤ 1 never improves, so it's safe.",
  "O(E log V)", "O(V + E)",
  """
  class Solution:
      def maxProbability(self, n, edges, succProb, start_node, end_node):
          g = defaultdict(list)
          for (a, b), p in zip(edges, succProb):
              g[a].append((b, p))
              g[b].append((a, p))
          best = [0.0] * n
          best[start_node] = 1.0
          pq = [(-1.0, start_node)]
          while pq:
              p, u = heapq.heappop(pq)
              p = -p
              if u == end_node:
                  return p
              if p < best[u]:
                  continue
              for v, w in g[u]:
                  if p * w > best[v]:
                      best[v] = p * w
                      heapq.heappush(pq, (-best[v], v))
          return 0.0
  """,
  [((3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.2], 0, 2), 0.25), ((3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.3], 0, 2), 0.3),
   ((3, [[0, 1]], [0.5], 0, 2), 0.0)],
  fn="maxProbability", args="n: int, edges: List[List[int]], succProb: List[float], start_node: int, end_node: int", ret="float", cmp="float"),
]
