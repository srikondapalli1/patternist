from _lib import P

HEAP = [
P("kth-largest-element-in-a-stream", "Kth Largest Element in a Stream", 703, "E",
  "Numbers keep arriving: report the k-th largest after each one.",
  """Design KthLargest(k, nums) with add(val), which adds val to the stream and returns the current k-th largest element.""",
  ["k-th largest", "stream of additions"],
  "Keep a min-heap of the k largest values. After each add, pop while size > k; heap[0] is the answer.",
  "O(log k) per add", "O(k)",
  """
  class KthLargest:
      def __init__(self, k, nums):
          self.k = k
          self.h = []
          for x in nums:
              self.add(x)

      def add(self, val):
          heapq.heappush(self.h, val)
          if len(self.h) > self.k:
              heapq.heappop(self.h)
          return self.h[0]
  """,
  [(["KthLargest", "add", "add", "add", "add", "add"], [[3, [4, 5, 8, 2]], [3], [5], [10], [9], [4]], [None, 4, 5, 5, 8, 8]),
   (["KthLargest", "add", "add"], [[1, []], [-3], [-2]], [None, -3, -2])],
  design=True,
  starter="class KthLargest:\n    def __init__(self, k: int, nums: List[int]):\n        \n\n    def add(self, val: int) -> int:\n        ",
  trap=("bsearch", "Inserting into a sorted list is O(n) per add; a size-k heap is O(log k).")),

P("last-stone-weight", "Last Stone Weight", 1046, "E",
  "Smash the two heaviest stones together until at most one is left.",
  """Each turn, take the two heaviest stones x ≤ y. If equal, both are destroyed; otherwise a stone of weight y - x remains. Return the last stone's weight or 0.""",
  ["repeatedly take the two largest"],
  "Max-heap (negate values in Python). Pop two, push the difference if non-zero.",
  "O(n log n)", "O(n)",
  """
  class Solution:
      def lastStoneWeight(self, stones):
          h = [-s for s in stones]
          heapq.heapify(h)
          while len(h) > 1:
              y, x = -heapq.heappop(h), -heapq.heappop(h)
              if y != x:
                  heapq.heappush(h, -(y - x))
          return -h[0] if h else 0
  """,
  [(([2, 7, 4, 1, 8, 1],), 1), (([1],), 1), (([2, 2],), 0)],
  fn="lastStoneWeight", args="stones: List[int]", ret="int",
  trap=("greedy", "It IS greedy, but you need a heap to keep finding the two largest efficiently.")),

P("k-closest-points-to-origin", "K Closest Points to Origin", 973, "M",
  "The k points nearest (0, 0).",
  """Given points [x, y] and an integer k, return the k points closest to the origin (Euclidean distance), in any order.""",
  ["k closest", "top-k by a key"],
  "Max-heap of size k keyed by -(x²+y²), or heapq.nsmallest(k, points, key=dist). No need for sqrt.",
  "O(n log k)", "O(k)",
  """
  class Solution:
      def kClosest(self, points, k):
          h = []
          for x, y in points:
              heapq.heappush(h, (-(x * x + y * y), x, y))
              if len(h) > k:
                  heapq.heappop(h)
          return [[x, y] for _, x, y in h]
  """,
  [(([[1, 3], [-2, 2]], 1), [[-2, 2]]), (([[3, 3], [5, -1], [-2, 4]], 2), [[3, 3], [-2, 4]]), (([[0, 1], [1, 0]], 2), [[0, 1], [1, 0]])],
  fn="kClosest", args="points: List[List[int]], k: int", ret="List[List[int]]", cmp="unordered"),

P("kth-largest-element-in-an-array", "Kth Largest Element in an Array", 215, "M",
  "k-th largest value in an unsorted array, without fully sorting.",
  """Given an integer array nums and an integer k, return the k-th largest element (in sorted order, not distinct).""",
  ["k-th largest"],
  "Min-heap of size k (O(n log k)), or Quickselect for average O(n).",
  "O(n log k)", "O(k)",
  """
  class Solution:
      def findKthLargest(self, nums, k):
          h = []
          for x in nums:
              heapq.heappush(h, x)
              if len(h) > k:
                  heapq.heappop(h)
          return h[0]
  """,
  [(([3, 2, 1, 5, 6, 4], 2), 5), (([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), 4), (([1], 1), 1)],
  fn="findKthLargest", args="nums: List[int], k: int", ret="int"),

P("top-k-frequent-elements", "Top K Frequent Elements", 347, "M",
  "The k values that appear most often.",
  """Given an integer array nums and an integer k, return the k most frequent elements in any order. The answer is unique.""",
  ["top k by frequency"],
  "Count with a hashmap, then a size-k heap by count, or bucket sort by frequency (index = count) for O(n).",
  "O(n log k) or O(n)", "O(n)",
  """
  class Solution:
      def topKFrequent(self, nums, k):
          count = Counter(nums)
          return heapq.nlargest(k, count.keys(), key=count.get)
  """,
  [(([1, 1, 1, 2, 2, 3], 2), [1, 2]), (([1], 1), [1]), (([4, 4, 5, 5, 5, 6], 2), [5, 4])],
  fn="topKFrequent", args="nums: List[int], k: int", ret="List[int]", cmp="unordered"),

P("task-scheduler", "Task Scheduler", 621, "M",
  "CPU tasks with a cooldown between identical ones: minimum total time?",
  """Given tasks labelled by letters and a cooldown n, the same task must be separated by at least n intervals (idle allowed). Return the minimum number of intervals to finish all tasks.""",
  ["always run the most frequent available task", "cooldown queue"],
  "Formula: (maxCount - 1) * (n + 1) + (#tasks with maxCount), at least len(tasks). (Simulation with a max-heap + cooldown queue also works.)",
  "O(n)", "O(26)",
  """
  class Solution:
      def leastInterval(self, tasks, n):
          count = Counter(tasks)
          m = max(count.values())
          tied = sum(1 for v in count.values() if v == m)
          return max(len(tasks), (m - 1) * (n + 1) + tied)
  """,
  [((["A", "A", "A", "B", "B", "B"], 2), 8), ((["A", "C", "A", "B", "D", "B"], 1), 6), ((["A", "A", "A", "B", "B", "B"], 0), 6)],
  fn="leastInterval", args="tasks: List[str], n: int", ret="int",
  trap=("dp1", "Order only matters through the most frequent task; no DP over sequences needed.")),

P("find-median-from-data-stream", "Find Median from Data Stream", 295, "H",
  "Numbers stream in: report the median at any time.",
  """Design MedianFinder with addNum(num) and findMedian(), which returns the median of all numbers added so far.""",
  ["running median", "need the middle of a changing set"],
  "Two heaps: a max-heap for the lower half, a min-heap for the upper half, balanced so sizes differ by ≤ 1. Median comes from the tops.",
  "O(log n) add, O(1) median", "O(n)",
  """
  class MedianFinder:
      def __init__(self):
          self.lo = []
          self.hi = []

      def addNum(self, num):
          heapq.heappush(self.lo, -num)
          heapq.heappush(self.hi, -heapq.heappop(self.lo))
          if len(self.hi) > len(self.lo):
              heapq.heappush(self.lo, -heapq.heappop(self.hi))

      def findMedian(self):
          if len(self.lo) > len(self.hi):
              return float(-self.lo[0])
          return (-self.lo[0] + self.hi[0]) / 2
  """,
  [(["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], [[], [1], [2], [], [3], []], [None, None, None, 1.5, None, 2.0]),
   (["MedianFinder", "addNum", "findMedian", "addNum", "findMedian"], [[], [-1], [], [-2], []], [None, None, -1.0, None, -1.5])],
  design=True, cmp="float",
  starter="class MedianFinder:\n    def __init__(self):\n        \n\n    def addNum(self, num: int) -> None:\n        \n\n    def findMedian(self) -> float:\n        ",
  trap=("bsearch", "Keeping a sorted list costs O(n) per insert; two heaps make adds O(log n).")),

P("merge-k-sorted-lists", "Merge k Sorted Lists", 23, "H",
  "Merge k sorted linked lists into one.",
  """Given an array of k sorted linked lists, merge them into one sorted linked list and return its head.""",
  ["k sorted streams", "repeatedly take the global minimum"],
  "Min-heap of (value, list index, node) for each list's head. Pop the min, append it, push its next.",
  "O(N log k)", "O(k)",
  """
  class Solution:
      def mergeKLists(self, lists):
          h = [(node.val, i, node) for i, node in enumerate(lists) if node]
          heapq.heapify(h)
          dummy = tail = ListNode()
          while h:
              _, i, node = heapq.heappop(h)
              tail.next = tail = node
              if node.next:
                  heapq.heappush(h, (node.next.val, i, node.next))
          return dummy.next
  """,
  [(([[1, 4, 5], [1, 3, 4], [2, 6]],), [1, 1, 2, 3, 4, 4, 5, 6]), (([],), []), (([[]],), [])],
  fn="mergeKLists", args="lists: List[Optional[ListNode]]", ret="Optional[ListNode]", argk=["lists"], retk="list"),
]

BACKTRACK = [
P("subsets", "Subsets", 78, "M",
  "Every possible subset of distinct numbers.",
  """Given an array of distinct integers, return all possible subsets (the power set) in any order.""",
  ["ALL subsets", "each element: take it or skip it"],
  "DFS over index i with two branches, include nums[i] or not; record path at i == n. 2ⁿ results.",
  "O(n · 2ⁿ)", "O(n)",
  """
  class Solution:
      def subsets(self, nums):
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
          return res
  """,
  [(([1, 2, 3],), [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]), (([0],), [[], [0]])],
  fn="subsets", args="nums: List[int]", ret="List[List[int]]", cmp="nested",
  trap=("dp1", "You must LIST every subset, not count them, so the output itself is exponential.")),

P("combination-sum", "Combination Sum", 39, "M",
  "All combinations (with reuse) of candidates that add to a target.",
  """Given distinct positive candidates and a target, return all unique combinations that sum to target. A number may be used unlimited times. Order within/among combinations doesn't matter.""",
  ["all combinations", "reuse allowed → stay on index i"],
  "DFS(i, remaining): either use candidates[i] again (stay at i) or move to i+1. Stop when remaining ≤ 0.",
  "O(2^(t/min))", "O(t/min)",
  """
  class Solution:
      def combinationSum(self, candidates, target):
          res, path = [], []
          def dfs(i, rem):
              if rem == 0:
                  res.append(path[:])
                  return
              if i == len(candidates) or rem < 0:
                  return
              path.append(candidates[i])
              dfs(i, rem - candidates[i])
              path.pop()
              dfs(i + 1, rem)
          dfs(0, target)
          return res
  """,
  [(([2, 3, 6, 7], 7), [[2, 2, 3], [7]]), (([2, 3, 5], 8), [[2, 2, 2, 2], [2, 3, 3], [3, 5]]), (([2], 1), [])],
  fn="combinationSum", args="candidates: List[int], target: int", ret="List[List[int]]", cmp="nested",
  trap=("dp2", "Coin-change DP COUNTS combinations; listing them all needs backtracking.")),

P("permutations", "Permutations", 46, "M",
  "Every ordering of distinct numbers.",
  """Given an array of distinct integers, return all possible permutations in any order.""",
  ["ALL orderings"],
  "DFS building a path; at each step try every unused number (track with a used[] array), then undo.",
  "O(n · n!)", "O(n)",
  """
  class Solution:
      def permute(self, nums):
          res, path, used = [], [], [False] * len(nums)
          def dfs():
              if len(path) == len(nums):
                  res.append(path[:])
                  return
              for i, x in enumerate(nums):
                  if not used[i]:
                      used[i] = True
                      path.append(x)
                      dfs()
                      path.pop()
                      used[i] = False
          dfs()
          return res
  """,
  [(([1, 2, 3],), [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]), (([0, 1],), [[0, 1], [1, 0]]), (([1],), [[1]])],
  fn="permute", args="nums: List[int]", ret="List[List[int]]", cmp="unordered"),

P("subsets-ii", "Subsets II", 90, "M",
  "All subsets when the input has duplicates, with no repeated subsets.",
  """Given an integer array that may contain duplicates, return all possible subsets without duplicate subsets, in any order.""",
  ["all subsets", "duplicates in input → sort + skip"],
  "Sort. In the loop-style DFS, skip nums[j] if j > start and nums[j] == nums[j-1] (same choice at the same depth).",
  "O(n · 2ⁿ)", "O(n)",
  """
  class Solution:
      def subsetsWithDup(self, nums):
          nums.sort()
          res, path = [], []
          def dfs(start):
              res.append(path[:])
              for j in range(start, len(nums)):
                  if j > start and nums[j] == nums[j - 1]:
                      continue
                  path.append(nums[j])
                  dfs(j + 1)
                  path.pop()
          dfs(0)
          return res
  """,
  [(([1, 2, 2],), [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]), (([0],), [[], [0]])],
  fn="subsetsWithDup", args="nums: List[int]", ret="List[List[int]]", cmp="nested"),

P("combination-sum-ii", "Combination Sum II", 40, "M",
  "Combinations that hit a target, each number used once, input has duplicates.",
  """Given candidates (may contain duplicates) and a target, return all unique combinations summing to target where each candidate is used at most once.""",
  ["all combinations", "use once", "duplicates → sort + skip"],
  "Sort; DFS from start with a loop; skip equal neighbours at the same depth; recurse with j + 1; break when candidate > remaining.",
  "O(2ⁿ)", "O(n)",
  """
  class Solution:
      def combinationSum2(self, candidates, target):
          candidates.sort()
          res, path = [], []
          def dfs(start, rem):
              if rem == 0:
                  res.append(path[:])
                  return
              for j in range(start, len(candidates)):
                  if j > start and candidates[j] == candidates[j - 1]:
                      continue
                  if candidates[j] > rem:
                      break
                  path.append(candidates[j])
                  dfs(j + 1, rem - candidates[j])
                  path.pop()
          dfs(0, target)
          return res
  """,
  [(([10, 1, 2, 7, 6, 1, 5], 8), [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]), (([2, 5, 2, 1, 2], 5), [[1, 2, 2], [5]])],
  fn="combinationSum2", args="candidates: List[int], target: int", ret="List[List[int]]", cmp="nested"),

P("word-search", "Word Search", 79, "M",
  "Can you trace a word through adjacent grid letters without reusing a cell?",
  """Given an m×n grid of letters and a word, return true if the word can be formed by sequentially adjacent cells (up/down/left/right), using each cell at most once.""",
  ["path through grid", "can't reuse a cell → mark and UNMARK"],
  "From each cell, DFS matching word[k]; temporarily mark the cell visited, recurse to 4 neighbours, then restore it.",
  "O(m·n·4^L)", "O(L)",
  """
  class Solution:
      def exist(self, board, word):
          R, C = len(board), len(board[0])
          def dfs(r, c, k):
              if k == len(word):
                  return True
              if r < 0 or c < 0 or r >= R or c >= C or board[r][c] != word[k]:
                  return False
              ch, board[r][c] = board[r][c], "#"
              found = any(dfs(r + dr, c + dc, k + 1) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
              board[r][c] = ch
              return found
          return any(dfs(r, c, 0) for r in range(R) for c in range(C))
  """,
  [(([["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCCED"), True),
   (([["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "SEE"), True),
   (([["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], "ABCB"), False)],
  fn="exist", args="board: List[List[str]], word: str", ret="bool",
  trap=("graph", "Plain BFS/DFS with a permanent visited set fails: a cell may be needed by a different path later.")),

P("palindrome-partitioning", "Palindrome Partitioning", 131, "M",
  "All ways to cut a string so every piece is a palindrome.",
  """Given a string s, return all ways to partition it such that every substring in the partition is a palindrome.""",
  ["ALL partitions", "choose the next cut"],
  "DFS(start): try every end; if s[start:end] is a palindrome, add it and recurse from end; undo.",
  "O(n · 2ⁿ)", "O(n)",
  """
  class Solution:
      def partition(self, s):
          res, path = [], []
          def dfs(i):
              if i == len(s):
                  res.append(path[:])
                  return
              for j in range(i + 1, len(s) + 1):
                  piece = s[i:j]
                  if piece == piece[::-1]:
                      path.append(piece)
                      dfs(j)
                      path.pop()
          dfs(0)
          return res
  """,
  [(("aab",), [["a", "a", "b"], ["aa", "b"]]), (("a",), [["a"]])],
  fn="partition", args="s: str", ret="List[List[str]]", cmp="unordered"),

P("letter-combinations-of-a-phone-number", "Letter Combinations of a Phone Number", 17, "M",
  "All letter strings a phone digit sequence could spell.",
  """Given a string of digits 2-9, return all letter combinations the number could represent on a phone keypad (2 = abc, 3 = def, …, 9 = wxyz), in any order. Empty input → empty list.""",
  ["all combinations", "one choice per position"],
  "DFS over digit index, appending each letter for that digit. Product of choices.",
  "O(4ⁿ · n)", "O(n)",
  """
  class Solution:
      def letterCombinations(self, digits):
          if not digits:
              return []
          keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
          res = []
          def dfs(i, cur):
              if i == len(digits):
                  res.append(cur)
                  return
              for ch in keys[digits[i]]:
                  dfs(i + 1, cur + ch)
          dfs(0, "")
          return res
  """,
  [(("23",), ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]), (("",), []), (("2",), ["a", "b", "c"])],
  fn="letterCombinations", args="digits: str", ret="List[str]", cmp="unordered"),

P("n-queens-ii", "N-Queens II", 52, "H",
  "How many ways to place n queens so none attack each other?",
  """Return the number of distinct ways to place n queens on an n×n chessboard so that no two queens share a row, column, or diagonal.""",
  ["constraint puzzle", "one choice per row + pruning"],
  "Place one queen per row. Track used columns, diagonals (r - c) and anti-diagonals (r + c) in sets; skip conflicts; undo after recursing.",
  "O(n!)", "O(n)",
  """
  class Solution:
      def totalNQueens(self, n):
          cols, d1, d2 = set(), set(), set()
          def dfs(r):
              if r == n:
                  return 1
              count = 0
              for c in range(n):
                  if c in cols or r - c in d1 or r + c in d2:
                      continue
                  cols.add(c); d1.add(r - c); d2.add(r + c)
                  count += dfs(r + 1)
                  cols.remove(c); d1.remove(r - c); d2.remove(r + c)
              return count
          return dfs(0)
  """,
  [((4,), 2), ((1,), 1), ((5,), 10), ((6,), 4)],
  fn="totalNQueens", args="n: int", ret="int"),

P("generate-parentheses", "Generate Parentheses", 22, "M",
  "Every well-formed string of n pairs of parentheses.",
  """Given n, generate all combinations of n pairs of well-formed parentheses.""",
  ["generate ALL valid strings", "prune with counts"],
  "DFS with open/close counts: add '(' if open < n, add ')' if close < open.",
  "O(4ⁿ/√n)", "O(n)",
  """
  class Solution:
      def generateParenthesis(self, n):
          res = []
          def dfs(cur, o, c):
              if len(cur) == 2 * n:
                  res.append(cur)
                  return
              if o < n:
                  dfs(cur + "(", o + 1, c)
              if c < o:
                  dfs(cur + ")", o, c + 1)
          dfs("", 0, 0)
          return res
  """,
  [((3,), ["((()))", "(()())", "(())()", "()(())", "()()()"]), ((1,), ["()"])],
  fn="generateParenthesis", args="n: int", ret="List[str]", cmp="unordered",
  trap=("stack", "A stack VALIDATES one string; generating all of them is backtracking.")),
]
