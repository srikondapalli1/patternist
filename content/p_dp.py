from _lib import P

DP1 = [
P("climbing-stairs", "Climbing Stairs", 70, "E",
  "1 or 2 steps at a time: how many ways to climb n stairs?",
  """You climb a staircase of n steps, taking 1 or 2 steps at a time. Return the number of distinct ways to reach the top.""",
  ["count the ways", "ways(n) = ways(n-1) + ways(n-2)"],
  "The last move is 1 or 2 steps, so ways(n) = ways(n-1) + ways(n-2): Fibonacci with two rolling variables.",
  "O(n)", "O(1)",
  """
  class Solution:
      def climbStairs(self, n):
          a, b = 1, 1
          for _ in range(n):
              a, b = b, a + b
          return a
  """,
  [((2,), 2), ((3,), 3), ((5,), 8), ((1,), 1)],
  fn="climbStairs", args="n: int", ret="int",
  trap=("backtrack", "Enumerating every path is exponential; you only need the COUNT.")),

P("min-cost-climbing-stairs", "Min Cost Climbing Stairs", 746, "E",
  "Each step has a cost; climb 1 or 2 at a time. Cheapest way to the top?",
  """cost[i] is paid when you step on stair i. You can start at stair 0 or 1 and climb 1 or 2 steps. Return the minimum cost to reach the top (past the last stair).""",
  ["min cost", "choice of 1 or 2 steps"],
  "dp[i] = cost[i] + min(dp[i-1], dp[i-2]); the answer is min of the last two.",
  "O(n)", "O(1)",
  """
  class Solution:
      def minCostClimbingStairs(self, cost):
          a, b = 0, 0
          for i in range(2, len(cost) + 1):
              a, b = b, min(b + cost[i - 1], a + cost[i - 2])
          return b
  """,
  [(([10, 15, 20],), 15), (([1, 100, 1, 1, 1, 100, 1, 1, 100, 1],), 6)],
  fn="minCostClimbingStairs", args="cost: List[int]", ret="int",
  trap=("greedy", "Always stepping onto the cheaper next stair can lead into expensive stairs later.")),

P("house-robber", "House Robber", 198, "M",
  "Rob houses for max money, never two neighbours.",
  """Given money in each house along a street, return the maximum you can rob without robbing two adjacent houses.""",
  ["pick or skip each item", "can't take adjacent"],
  "best(i) = max(best(i-1), best(i-2) + nums[i]): skip this house or rob it.",
  "O(n)", "O(1)",
  """
  class Solution:
      def rob(self, nums):
          prev2 = prev1 = 0
          for x in nums:
              prev2, prev1 = prev1, max(prev1, prev2 + x)
          return prev1
  """,
  [(([1, 2, 3, 1],), 4), (([2, 7, 9, 3, 1],), 12), (([2, 1, 1, 2],), 4)],
  fn="rob", args="nums: List[int]", ret="int",
  trap=("greedy", "Taking every other house, or the largest first, fails on [2,1,1,2].")),

P("house-robber-ii", "House Robber II", 213, "M",
  "House Robber, but the street is a circle.",
  """Same as House Robber, but houses are arranged in a circle, so the first and last are adjacent. Return the maximum you can rob.""",
  ["no-adjacent picking", "circle → first and last conflict"],
  "Run linear House Robber twice: on nums[1:] and on nums[:-1]. Take the max (handle n = 1).",
  "O(n)", "O(1)",
  """
  class Solution:
      def rob(self, nums):
          def line(arr):
              a = b = 0
              for x in arr:
                  a, b = b, max(b, a + x)
              return b
          if len(nums) == 1:
              return nums[0]
          return max(line(nums[1:]), line(nums[:-1]))
  """,
  [(([2, 3, 2],), 3), (([1, 2, 3, 1],), 4), (([1, 2, 3],), 3), (([5],), 5)],
  fn="rob", args="nums: List[int]", ret="int"),

P("longest-palindromic-substring", "Longest Palindromic Substring", 5, "M",
  "Longest contiguous palindrome inside a string.",
  """Given a string s, return the longest substring of s that is a palindrome.""",
  ["palindrome = grows outward from a center"],
  "Expand around each of the 2n-1 centers (characters and gaps) while ends match; track the longest. (A DP table also works in O(n²).)",
  "O(n²)", "O(1)",
  """
  class Solution:
      def longestPalindrome(self, s):
          best = ""
          for c in range(len(s)):
              for l, r in ((c, c), (c, c + 1)):
                  while l >= 0 and r < len(s) and s[l] == s[r]:
                      l -= 1
                      r += 1
                  if r - l - 1 > len(best):
                      best = s[l + 1:r]
          return best
  """,
  [(("babad",), ["bab", "aba"]), (("cbbd",), ["bb"]), (("a",), ["a"]), (("forgeeksskeegfor",), ["geeksskeeg"])],
  fn="longestPalindrome", args="s: str", ret="str", cmp="anyof",
  trap=("window", "Palindromes aren't monotonic (shrinking can break or fix them), so no window rule applies.")),

P("palindromic-substrings", "Palindromic Substrings", 647, "M",
  "Count every palindromic substring.",
  """Given a string s, return the number of substrings that are palindromes (substrings at different positions count separately).""",
  ["count palindromes", "expand from centers"],
  "For each center, expand while ends match, adding 1 per successful expansion.",
  "O(n²)", "O(1)",
  """
  class Solution:
      def countSubstrings(self, s):
          count = 0
          for c in range(len(s)):
              for l, r in ((c, c), (c, c + 1)):
                  while l >= 0 and r < len(s) and s[l] == s[r]:
                      count += 1
                      l -= 1
                      r += 1
          return count
  """,
  [(("abc",), 3), (("aaa",), 6)],
  fn="countSubstrings", args="s: str", ret="int"),

P("decode-ways", "Decode Ways", 91, "M",
  "A=1 … Z=26: how many ways to decode a digit string?",
  """A message of letters was encoded as numbers (A→1 … Z→26). Given a digit string, return the number of ways to decode it. '0' can't stand alone and '06' isn't valid.""",
  ["count the ways", "take 1 digit or 2 digits"],
  "ways(i) = ways(i-1) if s[i-1] != '0', plus ways(i-2) if s[i-2:i] is 10..26.",
  "O(n)", "O(1)",
  """
  class Solution:
      def numDecodings(self, s):
          a, b = 1, 1
          for i in range(1, len(s) + 1):
              cur = b if s[i - 1] != "0" else 0
              if i >= 2 and 10 <= int(s[i - 2:i]) <= 26:
                  cur += a
              a, b = b, cur
          return b
  """,
  [(("12",), 2), (("226",), 3), (("06",), 0), (("11106",), 2)],
  fn="numDecodings", args="s: str", ret="int"),

P("coin-change", "Coin Change", 322, "M",
  "Fewest coins to make an amount.",
  """Given coin denominations (unlimited supply) and an amount, return the fewest coins needed to make it, or -1 if impossible.""",
  ["minimum number of items to reach a total", "unlimited reuse"],
  "dp[a] = 1 + min(dp[a - c]) over coins c ≤ a; dp[0] = 0. Fill a from 1 to amount.",
  "O(amount · coins)", "O(amount)",
  """
  class Solution:
      def coinChange(self, coins, amount):
          dp = [0] + [float("inf")] * amount
          for a in range(1, amount + 1):
              for c in coins:
                  if c <= a:
                      dp[a] = min(dp[a], dp[a - c] + 1)
          return dp[amount] if dp[amount] != float("inf") else -1
  """,
  [(([1, 2, 5], 11), 3), (([2], 3), -1), (([1], 0), 0), (([1, 3, 4], 6), 2)],
  fn="coinChange", args="coins: List[int], amount: int", ret="int",
  trap=("greedy", "Largest-coin-first fails: coins [1,3,4], amount 6 → greedy 4+1+1, best 3+3.")),

P("maximum-product-subarray", "Maximum Product Subarray", 152, "M",
  "Contiguous subarray with the largest product (negatives flip signs!).",
  """Given an integer array nums, return the largest product of a contiguous non-empty subarray.""",
  ["negatives flip max/min", "track both"],
  "Track the max AND min product ending here: a negative number turns the min into the max.",
  "O(n)", "O(1)",
  """
  class Solution:
      def maxProduct(self, nums):
          best = hi = lo = nums[0]
          for x in nums[1:]:
              hi, lo = max(x, hi * x, lo * x), min(x, hi * x, lo * x)
              best = max(best, hi)
          return best
  """,
  [(([2, 3, -2, 4],), 6), (([-2, 0, -1],), 0), (([-2, 3, -4],), 24)],
  fn="maxProduct", args="nums: List[int]", ret="int",
  trap=("window", "Product isn't monotonic with negatives, so there's no valid shrink rule.")),

P("word-break", "Word Break", 139, "M",
  "Can a string be split into dictionary words?",
  """Given a string s and a dictionary of words, return true if s can be segmented into a sequence of one or more dictionary words (words may be reused).""",
  ["can the prefix be split?", "overlapping subproblems"],
  "dp[i] = True if some word w ends at i with dp[i - len(w)] True. dp[0] = True.",
  "O(n · m · k)", "O(n)",
  """
  class Solution:
      def wordBreak(self, s, wordDict):
          dp = [True] + [False] * len(s)
          for i in range(1, len(s) + 1):
              for w in wordDict:
                  if i >= len(w) and dp[i - len(w)] and s[i - len(w):i] == w:
                      dp[i] = True
                      break
          return dp[-1]
  """,
  [(("leetcode", ["leet", "code"]), True), (("applepenapple", ["apple", "pen"]), True), (("catsandog", ["cats", "dog", "sand", "and", "cat"]), False)],
  fn="wordBreak", args="s: str, wordDict: List[str]", ret="bool",
  trap=("trie", "A trie helps matching, but without memoization you re-solve the same suffixes exponentially.")),

P("longest-increasing-subsequence", "Longest Increasing Subsequence", 300, "M",
  "Longest strictly increasing subsequence (not necessarily contiguous).",
  """Given an integer array nums, return the length of the longest strictly increasing subsequence.""",
  ["subsequence (skip allowed)", "best ending at i depends on earlier j"],
  "O(n²): dp[i] = 1 + max(dp[j]) for j < i with nums[j] < nums[i]. O(n log n): patience sorting with bisect_left on tails.",
  "O(n log n)", "O(n)",
  """
  class Solution:
      def lengthOfLIS(self, nums):
          tails = []
          for x in nums:
              i = bisect.bisect_left(tails, x)
              if i == len(tails):
                  tails.append(x)
              else:
                  tails[i] = x
          return len(tails)
  """,
  [(([10, 9, 2, 5, 3, 7, 101, 18],), 4), (([0, 1, 0, 3, 2, 3],), 4), (([7, 7, 7, 7],), 1)],
  fn="lengthOfLIS", args="nums: List[int]", ret="int",
  trap=("window", "Subsequence ≠ subarray: elements can be skipped, so a contiguous window doesn't apply.")),

P("partition-equal-subset-sum", "Partition Equal Subset Sum", 416, "M",
  "Can the array be split into two groups with equal sums?",
  """Given an array of positive integers, return true if it can be partitioned into two subsets with equal sums.""",
  ["subset reaching sum/2", "0/1 knapsack"],
  "Target = total / 2 (odd total → false). Track the set (or boolean array) of reachable sums, adding each number once.",
  "O(n · sum)", "O(sum)",
  """
  class Solution:
      def canPartition(self, nums):
          total = sum(nums)
          if total % 2:
              return False
          target = total // 2
          reach = {0}
          for x in nums:
              reach |= {s + x for s in reach if s + x <= target}
          return target in reach
  """,
  [(([1, 5, 11, 5],), True), (([1, 2, 3, 5],), False), (([2, 2],), True)],
  fn="canPartition", args="nums: List[int]", ret="bool",
  trap=("greedy", "Sorting and filling the smaller side greedily fails on many inputs.")),
]

DP2 = [
P("unique-paths", "Unique Paths", 62, "M",
  "Robot moves only right/down on an m×n grid: how many paths?",
  """A robot starts at the top-left of an m×n grid and can only move right or down. Return the number of unique paths to the bottom-right.""",
  ["grid", "count paths", "paths(r,c) = from top + from left"],
  "dp[r][c] = dp[r-1][c] + dp[r][c-1], with the first row/column = 1. One rolling row suffices.",
  "O(m·n)", "O(n)",
  """
  class Solution:
      def uniquePaths(self, m, n):
          row = [1] * n
          for _ in range(1, m):
              for c in range(1, n):
                  row[c] += row[c - 1]
          return row[-1]
  """,
  [((3, 7), 28), ((3, 2), 3), ((1, 1), 1)],
  fn="uniquePaths", args="m: int, n: int", ret="int",
  trap=("graph", "BFS/DFS enumerating paths is exponential; DP counts them in O(m·n).")),

P("longest-common-subsequence", "Longest Common Subsequence", 1143, "M",
  "Longest subsequence shared by two strings.",
  """Given two strings, return the length of their longest common subsequence (characters in order, not necessarily contiguous).""",
  ["two strings", "compare prefixes"],
  "dp[i][j] = dp[i-1][j-1] + 1 if a[i-1] == b[j-1] else max(dp[i-1][j], dp[i][j-1]).",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def longestCommonSubsequence(self, text1, text2):
          m, n = len(text1), len(text2)
          dp = [[0] * (n + 1) for _ in range(m + 1)]
          for i in range(1, m + 1):
              for j in range(1, n + 1):
                  if text1[i - 1] == text2[j - 1]:
                      dp[i][j] = dp[i - 1][j - 1] + 1
                  else:
                      dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
          return dp[m][n]
  """,
  [(("abcde", "ace"), 3), (("abc", "abc"), 3), (("abc", "def"), 0)],
  fn="longestCommonSubsequence", args="text1: str, text2: str", ret="int",
  trap=("two", "Greedy matching with two pointers can lock in a bad early match.")),

P("best-time-to-buy-and-sell-stock-with-cooldown", "Best Time to Buy and Sell Stock with Cooldown", 309, "M",
  "Unlimited trades, but after selling you must rest a day.",
  """Given daily prices, you may complete as many transactions as you like, but after selling you can't buy on the next day, and you can't hold more than one share. Return the maximum profit.""",
  ["states: holding / just sold / resting", "state machine DP"],
  "Track three states per day: hold = max(hold, rest - p); sold = hold + p; rest = max(rest, prev sold).",
  "O(n)", "O(1)",
  """
  class Solution:
      def maxProfit(self, prices):
          hold, sold, rest = float("-inf"), 0, 0
          for p in prices:
              hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
          return max(sold, rest)
  """,
  [(([1, 2, 3, 0, 2],), 3), (([1],), 0), (([2, 1],), 0)],
  fn="maxProfit", args="prices: List[int]", ret="int",
  trap=("greedy", "Grabbing every rise (stock II) ignores the cooldown, which can block a better trade.")),

P("coin-change-ii", "Coin Change II", 518, "M",
  "Number of coin COMBINATIONS that make an amount.",
  """Given coin denominations (unlimited supply) and an amount, return the number of combinations that make up the amount (order doesn't matter).""",
  ["count combinations", "unbounded knapsack"],
  "dp[a] += dp[a - c] with coins in the OUTER loop, so each combination is counted once (coins in the inner loop would count permutations).",
  "O(amount · coins)", "O(amount)",
  """
  class Solution:
      def change(self, amount, coins):
          dp = [1] + [0] * amount
          for c in coins:
              for a in range(c, amount + 1):
                  dp[a] += dp[a - c]
          return dp[amount]
  """,
  [((5, [1, 2, 5]), 4), ((3, [2]), 0), ((10, [10]), 1)],
  fn="change", args="amount: int, coins: List[int]", ret="int",
  trap=("backtrack", "Listing combinations is exponential; you only need the count.")),

P("target-sum", "Target Sum", 494, "M",
  "Put + or - before each number: how many ways to hit the target?",
  """Given nums and a target, assign + or - to each number and count the expressions that evaluate to target.""",
  ["count ways", "each item has 2 choices", "sum stays in a small range"],
  "dp over (index, running sum) using a dict of sum → ways. (Or convert to subset-sum: P = (total + target) / 2.)",
  "O(n · sum)", "O(sum)",
  """
  class Solution:
      def findTargetSumWays(self, nums, target):
          ways = {0: 1}
          for x in nums:
              nxt = defaultdict(int)
              for s, c in ways.items():
                  nxt[s + x] += c
                  nxt[s - x] += c
              ways = nxt
          return ways.get(target, 0)
  """,
  [(([1, 1, 1, 1, 1], 3), 5), (([1], 1), 1), (([1, 0], 1), 2)],
  fn="findTargetSumWays", args="nums: List[int], target: int", ret="int",
  trap=("backtrack", "Brute force is 2ⁿ; many branches share the same (index, sum) state.")),

P("interleaving-string", "Interleaving String", 97, "M",
  "Is s3 a shuffle of s1 and s2 that keeps each one's order?",
  """Return true if s3 can be formed by interleaving s1 and s2 (keeping the relative order of characters within each).""",
  ["two strings consumed at independent speeds", "state (i, j)"],
  "dp[i][j] = s3[i+j-1] came from s1 (dp[i-1][j] and s1[i-1] matches) or from s2 (dp[i][j-1] and s2[j-1] matches).",
  "O(m·n)", "O(n)",
  """
  class Solution:
      def isInterleave(self, s1, s2, s3):
          m, n = len(s1), len(s2)
          if m + n != len(s3):
              return False
          dp = [[False] * (n + 1) for _ in range(m + 1)]
          dp[0][0] = True
          for i in range(m + 1):
              for j in range(n + 1):
                  if i and s1[i - 1] == s3[i + j - 1] and dp[i - 1][j]:
                      dp[i][j] = True
                  if j and s2[j - 1] == s3[i + j - 1] and dp[i][j - 1]:
                      dp[i][j] = True
          return dp[m][n]
  """,
  [(("aabcc", "dbbca", "aadbbcbcac"), True), (("aabcc", "dbbca", "aadbbbaccc"), False), (("", "", ""), True)],
  fn="isInterleave", args="s1: str, s2: str, s3: str", ret="bool",
  trap=("two", "Greedy pointer matching breaks when both strings offer the same next character.")),

P("edit-distance", "Edit Distance", 72, "M",
  "Minimum inserts/deletes/replaces to turn one word into another.",
  """Given two words, return the minimum number of single-character insertions, deletions, or replacements to convert word1 into word2.""",
  ["two strings", "min operations"],
  "dp[i][j] = dp[i-1][j-1] if chars match, else 1 + min(insert dp[i][j-1], delete dp[i-1][j], replace dp[i-1][j-1]).",
  "O(m·n)", "O(m·n)",
  """
  class Solution:
      def minDistance(self, word1, word2):
          m, n = len(word1), len(word2)
          dp = [[0] * (n + 1) for _ in range(m + 1)]
          for i in range(m + 1):
              dp[i][0] = i
          for j in range(n + 1):
              dp[0][j] = j
          for i in range(1, m + 1):
              for j in range(1, n + 1):
                  if word1[i - 1] == word2[j - 1]:
                      dp[i][j] = dp[i - 1][j - 1]
                  else:
                      dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
          return dp[m][n]
  """,
  [(("horse", "ros"), 3), (("intention", "execution"), 5), (("", "a"), 1)],
  fn="minDistance", args="word1: str, word2: str", ret="int"),

P("minimum-path-sum", "Minimum Path Sum", 64, "M",
  "Cheapest top-left → bottom-right path moving only right/down.",
  """Given a grid of non-negative numbers, find a path from top-left to bottom-right (moving only right or down) minimising the sum of numbers along it.""",
  ["grid", "only right/down → DAG", "min cost"],
  "dp[r][c] = grid[r][c] + min(dp[r-1][c], dp[r][c-1]); edges of the grid have only one option.",
  "O(m·n)", "O(n)",
  """
  class Solution:
      def minPathSum(self, grid):
          m, n = len(grid), len(grid[0])
          row = [float("inf")] * n
          row[0] = 0
          for r in range(m):
              row[0] += grid[r][0]
              for c in range(1, n):
                  row[c] = grid[r][c] + min(row[c], row[c - 1])
          return row[-1]
  """,
  [(([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), 7), (([[1, 2, 3], [4, 5, 6]],), 12)],
  fn="minPathSum", args="grid: List[List[int]]", ret="int",
  trap=("wgraph", "Dijkstra works but is overkill: right/down moves give a natural DP order.")),

P("maximal-square", "Maximal Square", 221, "M",
  "Largest all-'1' square in a binary matrix.",
  """Given a binary matrix of '0'/'1', return the area of the largest square containing only 1s.""",
  ["square ending at (r, c) depends on 3 neighbours"],
  "dp[r][c] = 1 + min(top, left, top-left) when the cell is '1'. Answer = (max side)².",
  "O(m·n)", "O(n)",
  """
  class Solution:
      def maximalSquare(self, matrix):
          m, n = len(matrix), len(matrix[0])
          dp = [[0] * (n + 1) for _ in range(m + 1)]
          side = 0
          for r in range(1, m + 1):
              for c in range(1, n + 1):
                  if matrix[r - 1][c - 1] == "1":
                      dp[r][c] = 1 + min(dp[r - 1][c], dp[r][c - 1], dp[r - 1][c - 1])
                      side = max(side, dp[r][c])
          return side * side
  """,
  [(([["1", "0", "1", "0", "0"], ["1", "0", "1", "1", "1"], ["1", "1", "1", "1", "1"], ["1", "0", "0", "1", "0"]],), 4),
   (([["0", "1"], ["1", "0"]],), 1), (([["0"]],), 0)],
  fn="maximalSquare", args="matrix: List[List[str]]", ret="int",
  trap=("graph", "Flood-filling regions finds blobs, not squares.")),

P("distinct-subsequences", "Distinct Subsequences", 115, "H",
  "How many ways does t appear as a subsequence of s?",
  """Given strings s and t, return the number of distinct subsequences of s that equal t.""",
  ["count ways", "two strings"],
  "dp[i][j] = dp[i-1][j] (skip s[i-1]) + (dp[i-1][j-1] if s[i-1] == t[j-1]). dp[i][0] = 1.",
  "O(m·n)", "O(n)",
  """
  class Solution:
      def numDistinct(self, s, t):
          n = len(t)
          dp = [1] + [0] * n
          for ch in s:
              for j in range(n, 0, -1):
                  if t[j - 1] == ch:
                      dp[j] += dp[j - 1]
          return dp[n]
  """,
  [(("rabbbit", "rabbit"), 3), (("babgbag", "bag"), 5), (("a", "b"), 0)],
  fn="numDistinct", args="s: str, t: str", ret="int"),

P("burst-balloons", "Burst Balloons", 312, "H",
  "Pop balloons in the best order to maximise coins.",
  """Bursting balloon i gives nums[left] * nums[i] * nums[right] coins, where left/right are its current neighbours (out of bounds counts as 1). Return the max coins from bursting all balloons.""",
  ["order matters", "interval DP: think of the LAST balloon popped in a range"],
  "Pad with 1s. dp[l][r] = max over k in (l, r) of dp[l][k] + dp[k][r] + v[l]·v[k]·v[r], where k is the last balloon popped between l and r.",
  "O(n³)", "O(n²)",
  """
  class Solution:
      def maxCoins(self, nums):
          v = [1] + nums + [1]
          n = len(v)
          dp = [[0] * n for _ in range(n)]
          for length in range(2, n):
              for l in range(0, n - length):
                  r = l + length
                  dp[l][r] = max(dp[l][k] + dp[k][r] + v[l] * v[k] * v[r] for k in range(l + 1, r))
          return dp[0][n - 1]
  """,
  [(([3, 1, 5, 8],), 167), (([1, 5],), 10)],
  fn="maxCoins", args="nums: List[int]", ret="int",
  trap=("greedy", "Popping the smallest balloon first isn't optimal; the answer depends on the whole order.")),
]
