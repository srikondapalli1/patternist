from _lib import P

GREEDY = [
P("maximum-subarray", "Maximum Subarray", 53, "M",
  "Contiguous subarray with the biggest sum.",
  """Given an integer array nums, return the largest sum of a contiguous non-empty subarray.""",
  ["max contiguous sum", "a negative running sum only hurts"],
  "Kadane: cur = max(x, cur + x); best = max(best, cur). Drop the prefix as soon as it's negative.",
  "O(n)", "O(1)",
  """
  class Solution:
      def maxSubArray(self, nums):
          best = cur = nums[0]
          for x in nums[1:]:
              cur = max(x, cur + x)
              best = max(best, cur)
          return best
  """,
  [(([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6), (([1],), 1), (([5, 4, -1, 7, 8],), 23), (([-3, -1, -2],), -1)],
  fn="maxSubArray", args="nums: List[int]", ret="int",
  trap=("window", "With negatives, there's no clear rule for when to shrink a window.")),

P("jump-game", "Jump Game", 55, "M",
  "nums[i] = max jump length from i. Can you reach the last index?",
  """You start at index 0 of nums, where nums[i] is the maximum jump length from i. Return true if you can reach the last index.""",
  ["can you reach the end", "farthest reach"],
  "Track the farthest reachable index; if i ever exceeds it, you're stuck.",
  "O(n)", "O(1)",
  """
  class Solution:
      def canJump(self, nums):
          reach = 0
          for i, x in enumerate(nums):
              if i > reach:
                  return False
              reach = max(reach, i + x)
          return True
  """,
  [(([2, 3, 1, 1, 4],), True), (([3, 2, 1, 0, 4],), False), (([0],), True)],
  fn="canJump", args="nums: List[int]", ret="bool",
  trap=("dp1", "DP over every jump is O(n²); one 'farthest reach' variable suffices.")),

P("jump-game-ii", "Jump Game II", 45, "M",
  "Minimum number of jumps to reach the end.",
  """Given nums where nums[i] is the max jump length from i (the end is always reachable), return the minimum number of jumps to reach the last index.""",
  ["minimum jumps", "BFS-like levels of reach"],
  "Treat ranges as BFS levels: within the current range, track the farthest next reach; when you hit the range end, jump (count += 1).",
  "O(n)", "O(1)",
  """
  class Solution:
      def jump(self, nums):
          jumps = end = far = 0
          for i in range(len(nums) - 1):
              far = max(far, i + nums[i])
              if i == end:
                  jumps += 1
                  end = far
          return jumps
  """,
  [(([2, 3, 1, 1, 4],), 2), (([2, 3, 0, 1, 4],), 2), (([0],), 0)],
  fn="jump", args="nums: List[int]", ret="int"),

P("gas-station", "Gas Station", 134, "M",
  "Circular route of gas stations: where can you start and make a full lap?",
  """gas[i] fuel at station i, cost[i] to drive to station i+1 (circular). Return the starting index to complete the circuit once, or -1. The answer is unique if it exists.""",
  ["circular", "running balance goes negative → restart after it"],
  "If total gas < total cost, return -1. Otherwise scan; whenever the tank drops below 0, the start must be after this station.",
  "O(n)", "O(1)",
  """
  class Solution:
      def canCompleteCircuit(self, gas, cost):
          if sum(gas) < sum(cost):
              return -1
          start = tank = 0
          for i in range(len(gas)):
              tank += gas[i] - cost[i]
              if tank < 0:
                  start = i + 1
                  tank = 0
          return start
  """,
  [(([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]), 3), (([2, 3, 4], [3, 4, 3]), -1), (([5], [4]), 0)],
  fn="canCompleteCircuit", args="gas: List[int], cost: List[int]", ret="int",
  trap=("prefix", "Trying every start with prefix sums is O(n²); the restart rule makes it O(n).")),

P("hand-of-straights", "Hand of Straights", 846, "M",
  "Split cards into groups of k consecutive values?",
  """Given card values and groupSize, return true if the cards can be rearranged into groups of groupSize consecutive values.""",
  ["smallest card must start a group"],
  "Count cards. Repeatedly take the smallest remaining value x; it must start a group x..x+k-1, so decrement those counts or fail.",
  "O(n log n)", "O(n)",
  """
  class Solution:
      def isNStraightHand(self, hand, groupSize):
          count = Counter(hand)
          for x in sorted(count):
              c = count[x]
              if c:
                  for y in range(x, x + groupSize):
                      if count[y] < c:
                          return False
                      count[y] -= c
          return True
  """,
  [(([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), True), (([1, 2, 3, 4, 5], 4), False), (([1, 1, 2, 2, 3, 3], 3), True)],
  fn="isNStraightHand", args="hand: List[int], groupSize: int", ret="bool",
  trap=("backtrack", "Trying all groupings is exponential; the smallest card has only one possible group.")),

P("partition-labels", "Partition Labels", 763, "M",
  "Cut a string into as many pieces as possible, each letter living in one piece.",
  """Partition string s into as many parts as possible so each letter appears in at most one part. Return the sizes of the parts.""",
  ["each letter's LAST occurrence bounds the piece"],
  "Record each letter's last index. Extend the current piece's end to the max last index seen; cut when i == end.",
  "O(n)", "O(26)",
  """
  class Solution:
      def partitionLabels(self, s):
          last = {c: i for i, c in enumerate(s)}
          res = []
          start = end = 0
          for i, c in enumerate(s):
              end = max(end, last[c])
              if i == end:
                  res.append(end - start + 1)
                  start = i + 1
          return res
  """,
  [(("ababcbacadefegdehijhklij",), [9, 7, 8]), (("eccbbbbdec",), [10]), (("abc",), [1, 1, 1])],
  fn="partitionLabels", args="s: str", ret="List[int]",
  trap=("intervals", "It IS interval merging in disguise, but you don't need to build intervals: track the reach.")),

P("valid-parenthesis-string", "Valid Parenthesis String", 678, "M",
  "Parentheses with '*' wildcards ('(' , ')' or empty). Valid?",
  """Given a string of '(', ')' and '*', where '*' can be '(' or ')' or empty, return true if it can be made valid.""",
  ["range of possible open counts"],
  "Track the min and max possible open count. '(' → both +1; ')' → both -1; '*' → lo-1, hi+1. If hi < 0 fail; clamp lo at 0; valid iff lo == 0 at the end.",
  "O(n)", "O(1)",
  """
  class Solution:
      def checkValidString(self, s):
          lo = hi = 0
          for ch in s:
              if ch == "(":
                  lo, hi = lo + 1, hi + 1
              elif ch == ")":
                  lo, hi = lo - 1, hi - 1
              else:
                  lo, hi = lo - 1, hi + 1
              if hi < 0:
                  return False
              lo = max(lo, 0)
          return lo == 0
  """,
  [(("()",), True), (("(*)",), True), (("(*))",), True), (("((*",), False)],
  fn="checkValidString", args="s: str", ret="bool",
  trap=("stack", "A single stack can't decide what each '*' should be; tracking a range of counts can.")),

P("best-time-to-buy-and-sell-stock-ii", "Best Time to Buy and Sell Stock II", 122, "M",
  "Trade as often as you like (one share at a time). Max profit?",
  """Given daily prices, you can buy and sell multiple times but hold at most one share. Return the maximum profit.""",
  ["unlimited transactions", "every upward step is profit"],
  "Sum every positive day-to-day difference: capturing all rises equals the best set of trades.",
  "O(n)", "O(1)",
  """
  class Solution:
      def maxProfit(self, prices):
          return sum(max(0, prices[i] - prices[i - 1]) for i in range(1, len(prices)))
  """,
  [(([7, 1, 5, 3, 6, 4],), 7), (([1, 2, 3, 4, 5],), 4), (([7, 6, 4, 3, 1],), 0)],
  fn="maxProfit", args="prices: List[int]", ret="int",
  trap=("dp2", "A state DP works, but with no fees or cooldown the greedy sum is exact and simpler.")),
]

INTERVALS = [
P("merge-intervals", "Merge Intervals", 56, "M",
  "Combine all overlapping ranges.",
  """Given an array of intervals [start, end], merge all overlapping intervals (touching ones like [1,4],[4,5] count) and return the result.""",
  ["overlapping ranges", "merge"],
  "Sort by start; if the next start ≤ last end, extend the end with max; otherwise start a new interval.",
  "O(n log n)", "O(n)",
  """
  class Solution:
      def merge(self, intervals):
          intervals.sort(key=lambda iv: iv[0])
          res = []
          for s, e in intervals:
              if res and s <= res[-1][1]:
                  res[-1][1] = max(res[-1][1], e)
              else:
                  res.append([s, e])
          return res
  """,
  [(([[1, 3], [2, 6], [8, 10], [15, 18]],), [[1, 6], [8, 10], [15, 18]]), (([[1, 4], [4, 5]],), [[1, 5]]), (([[1, 4], [2, 3]],), [[1, 4]])],
  fn="merge", args="intervals: List[List[int]]", ret="List[List[int]]"),

P("insert-interval", "Insert Interval", 57, "M",
  "Insert a new range into a sorted list of disjoint ranges, merging as needed.",
  """Given sorted, non-overlapping intervals and a newInterval, insert it so the list stays sorted and non-overlapping (merge where necessary).""",
  ["already sorted intervals", "three phases: before, overlap, after"],
  "Add intervals ending before the new one; merge every interval overlapping it (min start, max end); add the rest.",
  "O(n)", "O(n)",
  """
  class Solution:
      def insert(self, intervals, newInterval):
          res = []
          s, e = newInterval
          i = 0
          while i < len(intervals) and intervals[i][1] < s:
              res.append(intervals[i])
              i += 1
          while i < len(intervals) and intervals[i][0] <= e:
              s = min(s, intervals[i][0])
              e = max(e, intervals[i][1])
              i += 1
          res.append([s, e])
          return res + intervals[i:]
  """,
  [(([[1, 3], [6, 9]], [2, 5]), [[1, 5], [6, 9]]), (([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]), [[1, 2], [3, 10], [12, 16]]),
   (([], [5, 7]), [[5, 7]])],
  fn="insert", args="intervals: List[List[int]], newInterval: List[int]", ret="List[List[int]]"),

P("non-overlapping-intervals", "Non-overlapping Intervals", 435, "M",
  "Fewest intervals to delete so the rest don't overlap.",
  """Given intervals, return the minimum number to remove so the remaining intervals don't overlap (touching at an endpoint is fine).""",
  ["max non-overlapping set = activity selection", "sort by END"],
  "Sort by end. Keep an interval if it starts at/after the last kept end; otherwise remove it. Earliest end leaves the most room.",
  "O(n log n)", "O(1)",
  """
  class Solution:
      def eraseOverlapIntervals(self, intervals):
          intervals.sort(key=lambda iv: iv[1])
          removed, end = 0, float("-inf")
          for s, e in intervals:
              if s >= end:
                  end = e
              else:
                  removed += 1
          return removed
  """,
  [(([[1, 2], [2, 3], [3, 4], [1, 3]],), 1), (([[1, 2], [1, 2], [1, 2]],), 2), (([[1, 2], [2, 3]],), 0)],
  fn="eraseOverlapIntervals", args="intervals: List[List[int]]", ret="int",
  trap=("dp1", "DP over intervals works in O(n²) but sorting by end + greedy is optimal and O(n log n).")),

P("minimum-number-of-arrows-to-burst-balloons", "Minimum Number of Arrows to Burst Balloons", 452, "M",
  "Fewest vertical arrows to pop horizontal balloons [start, end].",
  """Balloons span x-ranges [start, end]. An arrow shot at x bursts every balloon with start ≤ x ≤ end. Return the minimum arrows to burst all balloons.""",
  ["cover all intervals with fewest points", "sort by END"],
  "Sort by end; shoot at the first end; skip balloons that start ≤ that point; shoot again at the next uncovered balloon's end.",
  "O(n log n)", "O(1)",
  """
  class Solution:
      def findMinArrowShots(self, points):
          points.sort(key=lambda p: p[1])
          arrows, x = 0, float("-inf")
          for s, e in points:
              if s > x:
                  arrows += 1
                  x = e
          return arrows
  """,
  [(([[10, 16], [2, 8], [1, 6], [7, 12]],), 2), (([[1, 2], [3, 4], [5, 6], [7, 8]],), 4), (([[1, 2], [2, 3], [3, 4], [4, 5]],), 2)],
  fn="findMinArrowShots", args="points: List[List[int]]", ret="int"),

P("interval-list-intersections", "Interval List Intersections", 986, "M",
  "Intersections of two sorted lists of disjoint ranges.",
  """Given two lists of closed intervals, each sorted and pairwise disjoint, return their intersection.""",
  ["two sorted lists", "advance the one that ends first"],
  "Two pointers: overlap = [max(starts), min(ends)] if valid. Advance the interval with the smaller end.",
  "O(m + n)", "O(1) extra",
  """
  class Solution:
      def intervalIntersection(self, firstList, secondList):
          i = j = 0
          res = []
          while i < len(firstList) and j < len(secondList):
              lo = max(firstList[i][0], secondList[j][0])
              hi = min(firstList[i][1], secondList[j][1])
              if lo <= hi:
                  res.append([lo, hi])
              if firstList[i][1] < secondList[j][1]:
                  i += 1
              else:
                  j += 1
          return res
  """,
  [(([[0, 2], [5, 10], [13, 23], [24, 25]], [[1, 5], [8, 12], [15, 24], [25, 26]]), [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]),
   (([[1, 3], [5, 9]], []), [])],
  fn="intervalIntersection", args="firstList: List[List[int]], secondList: List[List[int]]", ret="List[List[int]]"),
]

TRIE = [
P("implement-trie-prefix-tree", "Implement Trie (Prefix Tree)", 208, "M",
  "Build a structure with insert, search and startsWith for words.",
  """Implement Trie with insert(word), search(word) → bool (exact word inserted?), and startsWith(prefix) → bool (any inserted word has this prefix?).""",
  ["prefix queries"],
  "Nested dicts per character; mark word ends with a sentinel key. Walk character by character for both search and prefix.",
  "O(L) per op", "O(total chars)",
  """
  class Trie:
      def __init__(self):
          self.root = {}

      def insert(self, word):
          node = self.root
          for ch in word:
              node = node.setdefault(ch, {})
          node["$"] = True

      def _walk(self, s):
          node = self.root
          for ch in s:
              if ch not in node:
                  return None
              node = node[ch]
          return node

      def search(self, word):
          node = self._walk(word)
          return node is not None and "$" in node

      def startsWith(self, prefix):
          return self._walk(prefix) is not None
  """,
  [(["Trie", "insert", "search", "search", "startsWith", "insert", "search"], [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]],
    [None, None, True, False, True, None, True]),
   (["Trie", "startsWith", "insert", "search"], [[], ["a"], ["ab"], ["a"]], [None, False, None, False])],
  design=True,
  starter="class Trie:\n    def __init__(self):\n        \n\n    def insert(self, word: str) -> None:\n        \n\n    def search(self, word: str) -> bool:\n        \n\n    def startsWith(self, prefix: str) -> bool:\n        ",
  trap=("hash", "A set answers exact search, but startsWith would scan every word.")),

P("design-add-and-search-words-data-structure", "Design Add and Search Words Data Structure", 211, "M",
  "Word dictionary where '.' in a search matches any letter.",
  """Implement WordDictionary with addWord(word) and search(word) → bool, where search words may contain '.' matching any single letter.""",
  ["prefix structure", "wildcard → branch over all children"],
  "Trie; search with DFS: on '.', try every child; on a letter, follow that child.",
  "O(L) add, up to O(26^dots · L) search", "O(total chars)",
  """
  class WordDictionary:
      def __init__(self):
          self.root = {}

      def addWord(self, word):
          node = self.root
          for ch in word:
              node = node.setdefault(ch, {})
          node["$"] = True

      def search(self, word):
          def dfs(node, i):
              if i == len(word):
                  return "$" in node
              ch = word[i]
              if ch == ".":
                  return any(dfs(child, i + 1) for k, child in node.items() if k != "$")
              return ch in node and dfs(node[ch], i + 1)
          return dfs(self.root, 0)
  """,
  [(["WordDictionary", "addWord", "addWord", "addWord", "search", "search", "search", "search"],
    [[], ["bad"], ["dad"], ["mad"], ["pad"], ["bad"], [".ad"], ["b.."]], [None, None, None, None, False, True, True, True]),
   (["WordDictionary", "addWord", "search", "search"], [[], ["a"], ["."], [".."]], [None, None, True, False])],
  design=True,
  starter="class WordDictionary:\n    def __init__(self):\n        \n\n    def addWord(self, word: str) -> None:\n        \n\n    def search(self, word: str) -> bool:\n        "),

P("word-search-ii", "Word Search II", 212, "H",
  "Find every dictionary word that can be traced on a letter grid.",
  """Given a letter grid and a list of words, return all words that can be formed by adjacent cells (4 directions), each cell used at most once per word.""",
  ["MANY words on one grid", "shared prefixes"],
  "Insert all words into a trie, then DFS from every cell walking the trie; stop when the prefix isn't in the trie. Remove found words to avoid repeats.",
  "O(m·n·4^L)", "O(total chars)",
  """
  class Solution:
      def findWords(self, board, words):
          root = {}
          for w in words:
              node = root
              for ch in w:
                  node = node.setdefault(ch, {})
              node["$"] = w
          R, C = len(board), len(board[0])
          found = []
          def dfs(r, c, node):
              ch = board[r][c]
              nxt = node.get(ch)
              if not nxt:
                  return
              if "$" in nxt:
                  found.append(nxt.pop("$"))
              board[r][c] = "#"
              for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                  if 0 <= nr < R and 0 <= nc < C and board[nr][nc] != "#":
                      dfs(nr, nc, nxt)
              board[r][c] = ch
          for r in range(R):
              for c in range(C):
                  dfs(r, c, root)
          return found
  """,
  [(([["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]], ["oath", "pea", "eat", "rain"]), ["eat", "oath"]),
   (([["a", "b"], ["c", "d"]], ["abcb"]), [])],
  fn="findWords", args="board: List[List[str]], words: List[str]", ret="List[str]", cmp="unordered",
  trap=("backtrack", "Running Word Search once per word repeats the same board walks; a trie searches all words at once.")),
]

BITS = [
P("single-number", "Single Number", 136, "E",
  "Every number appears twice except one. Find it in O(1) space.",
  """Given a non-empty integer array where every element appears twice except one, find that single one in linear time and constant space.""",
  ["pairs cancel", "O(1) space"],
  "XOR everything: a ^ a = 0 and a ^ 0 = a, so pairs vanish.",
  "O(n)", "O(1)",
  """
  class Solution:
      def singleNumber(self, nums):
          x = 0
          for n in nums:
              x ^= n
          return x
  """,
  [(([2, 2, 1],), 1), (([4, 1, 2, 1, 2],), 4), (([1],), 1)],
  fn="singleNumber", args="nums: List[int]", ret="int",
  trap=("hash", "A set/counter works but uses O(n) space.")),

P("number-of-1-bits", "Number of 1 Bits", 191, "E",
  "How many 1s in an integer's binary form?",
  """Given a positive integer n, return the number of set bits in its binary representation.""",
  ["count set bits"],
  "n &= n - 1 clears the lowest set bit; count how many times until n is 0.",
  "O(set bits)", "O(1)",
  """
  class Solution:
      def hammingWeight(self, n):
          count = 0
          while n:
              n &= n - 1
              count += 1
          return count
  """,
  [((11,), 3), ((128,), 1), ((2147483645,), 30)],
  fn="hammingWeight", args="n: int", ret="int"),

P("counting-bits", "Counting Bits", 338, "E",
  "Number of 1 bits for every integer from 0 to n.",
  """Given n, return an array ans of length n + 1 where ans[i] is the number of 1s in the binary representation of i.""",
  ["answers for ALL numbers 0..n", "reuse smaller answers"],
  "ans[i] = ans[i >> 1] + (i & 1): i has the same bits as i // 2 plus its last bit.",
  "O(n)", "O(n)",
  """
  class Solution:
      def countBits(self, n):
          ans = [0] * (n + 1)
          for i in range(1, n + 1):
              ans[i] = ans[i >> 1] + (i & 1)
          return ans
  """,
  [((2,), [0, 1, 1]), ((5,), [0, 1, 1, 2, 1, 2])],
  fn="countBits", args="n: int", ret="List[int]"),

P("missing-number", "Missing Number", 268, "E",
  "Numbers 0..n with one missing. Which?",
  """Given an array nums of n distinct numbers in the range [0, n], return the only number in the range missing from the array.""",
  ["0..n with one gap", "O(1) space"],
  "XOR all indices 0..n with all values; everything pairs off except the missing number. (Or n(n+1)/2 - sum.)",
  "O(n)", "O(1)",
  """
  class Solution:
      def missingNumber(self, nums):
          x = len(nums)
          for i, v in enumerate(nums):
              x ^= i ^ v
          return x
  """,
  [(([3, 0, 1],), 2), (([0, 1],), 2), (([9, 6, 4, 2, 3, 5, 7, 0, 1],), 8)],
  fn="missingNumber", args="nums: List[int]", ret="int"),

P("reverse-bits", "Reverse Bits", 190, "E",
  "Reverse the 32 bits of an unsigned integer.",
  """Reverse the bits of a 32-bit unsigned integer and return the result.""",
  ["fixed 32-bit width", "shift in, shift out"],
  "Loop 32 times: res = (res << 1) | (n & 1); n >>= 1.",
  "O(32)", "O(1)",
  """
  class Solution:
      def reverseBits(self, n):
          res = 0
          for _ in range(32):
              res = (res << 1) | (n & 1)
              n >>= 1
          return res
  """,
  [((43261596,), 964176192), ((4294967293,), 3221225471), ((0,), 0)],
  fn="reverseBits", args="n: int", ret="int"),

P("sum-of-two-integers", "Sum of Two Integers", 371, "M",
  "Add two integers without using + or -.",
  """Given two integers a and b, return their sum without using the operators + and -.""",
  ["XOR = sum without carry", "AND << 1 = carry"],
  "Repeat: sum = a ^ b, carry = (a & b) << 1, until carry is 0. In Python, mask to 32 bits and convert back for negatives.",
  "O(32)", "O(1)",
  """
  class Solution:
      def getSum(self, a, b):
          mask = 0xFFFFFFFF
          while b & mask:
              a, b = (a ^ b) & mask, ((a & b) << 1) & mask
          a &= mask
          return a if a <= 0x7FFFFFFF else ~(a ^ mask)
  """,
  [((1, 2), 3), ((2, 3), 5), ((-2, 3), 1), ((-5, -7), -12)],
  fn="getSum", args="a: int, b: int", ret="int"),
]
