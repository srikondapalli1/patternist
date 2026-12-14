from _lib import P

TWO = [
P("valid-palindrome", "Valid Palindrome", 125, "E",
  "Ignoring case and punctuation, does the sentence read the same backwards?",
  """Given a string s, return true if it is a palindrome after lowercasing and removing every non-alphanumeric character.""",
  ["palindrome check", "compare characters from both ends"],
  "Pointers at both ends; skip non-alphanumerics, compare lowercase characters, move inward.",
  "O(n)", "O(1)",
  """
  class Solution:
      def isPalindrome(self, s):
          l, r = 0, len(s) - 1
          while l < r:
              if not s[l].isalnum():
                  l += 1
              elif not s[r].isalnum():
                  r -= 1
              elif s[l].lower() != s[r].lower():
                  return False
              else:
                  l += 1
                  r -= 1
          return True
  """,
  [(("A man, a plan, a canal: Panama",), True), (("race a car",), False), ((" ",), True), (("0P",), False)],
  fn="isPalindrome", args="s: str", ret="bool"),

P("two-sum-ii-input-array-is-sorted", "Two Sum II - Input Array Is Sorted", 167, "M",
  "SORTED array: find two numbers that add to a target using O(1) extra space.",
  """Given a 1-indexed array numbers sorted in non-decreasing order, find two numbers that add up to target and return their indices [i, j] (1-indexed, i < j). Exactly one answer exists. Use only constant extra space.""",
  ["sorted input", "pair with target sum", "O(1) space"],
  "l at start, r at end. Sum too small → l += 1; too big → r -= 1. Sortedness guarantees you never skip the answer.",
  "O(n)", "O(1)",
  """
  class Solution:
      def twoSum(self, numbers, target):
          l, r = 0, len(numbers) - 1
          while l < r:
              s = numbers[l] + numbers[r]
              if s == target:
                  return [l + 1, r + 1]
              if s < target:
                  l += 1
              else:
                  r -= 1
  """,
  [(([2, 7, 11, 15], 9), [1, 2]), (([2, 3, 4], 6), [1, 3]), (([-1, 0], -1), [1, 2])],
  fn="twoSum", args="numbers: List[int], target: int", ret="List[int]",
  trap=("hash", "A hashmap works but uses O(n) space; sorted input lets two pointers do it in O(1).")),

P("3sum", "3Sum", 15, "M",
  "All unique triplets that sum to zero.",
  """Given an integer array nums, return all unique triplets [a, b, c] (from different indices) with a + b + c == 0. The result must not contain duplicate triplets.""",
  ["triplets summing to 0", "unique results → sort and skip duplicates"],
  "Sort. Fix nums[i], then run two-pointer pair-sum for -nums[i] on the rest. Skip equal values for i and after each found pair to avoid duplicates.",
  "O(n²)", "O(1) extra (besides output)",
  """
  class Solution:
      def threeSum(self, nums):
          nums.sort()
          res = []
          for i in range(len(nums) - 2):
              if i > 0 and nums[i] == nums[i - 1]:
                  continue
              l, r = i + 1, len(nums) - 1
              while l < r:
                  s = nums[i] + nums[l] + nums[r]
                  if s < 0:
                      l += 1
                  elif s > 0:
                      r -= 1
                  else:
                      res.append([nums[i], nums[l], nums[r]])
                      l += 1
                      while l < r and nums[l] == nums[l - 1]:
                          l += 1
          return res
  """,
  [(([-1, 0, 1, 2, -1, -4],), [[-1, -1, 2], [-1, 0, 1]]), (([0, 1, 1],), []), (([0, 0, 0],), [[0, 0, 0]]),
   (([-2, 0, 1, 1, 2],), [[-2, 0, 2], [-2, 1, 1]])],
  fn="threeSum", args="nums: List[int]", ret="List[List[int]]", cmp="nested",
  trap=("backtrack", "Enumerating all triples is O(n³); sorting + two pointers makes it O(n²).")),

P("container-with-most-water", "Container With Most Water", 11, "M",
  "Pick two vertical lines that hold the most water between them.",
  """Given heights height[i] of n vertical lines at x = i, choose two lines that together with the x-axis form a container holding the most water. Return that maximum area.""",
  ["maximize width × min(height)", "two boundaries"],
  "Start with the widest pair. The shorter line limits the area, so moving the taller one can never help: always move the shorter pointer inward.",
  "O(n)", "O(1)",
  """
  class Solution:
      def maxArea(self, height):
          l, r = 0, len(height) - 1
          best = 0
          while l < r:
              best = max(best, (r - l) * min(height[l], height[r]))
              if height[l] < height[r]:
                  l += 1
              else:
                  r -= 1
          return best
  """,
  [(([1, 8, 6, 2, 5, 4, 8, 3, 7],), 49), (([1, 1],), 1), (([4, 3, 2, 1, 4],), 16)],
  fn="maxArea", args="height: List[int]", ret="int",
  trap=("mono", "This is not 'trapping rain' between bars. Only the two chosen walls matter, so no stack is needed.")),

P("trapping-rain-water", "Trapping Rain Water", 42, "H",
  "Elevation map of bars: how much rain gets trapped?",
  """Given n non-negative integers representing an elevation map where each bar has width 1, compute how much water it can trap after raining.""",
  ["water above i = min(max left, max right) - height[i]"],
  "Two pointers with running leftMax/rightMax. Process the side with the smaller max: its water level is already decided by that max.",
  "O(n)", "O(1)",
  """
  class Solution:
      def trap(self, height):
          l, r = 0, len(height) - 1
          lmax = rmax = water = 0
          while l < r:
              if height[l] < height[r]:
                  lmax = max(lmax, height[l])
                  water += lmax - height[l]
                  l += 1
              else:
                  rmax = max(rmax, height[r])
                  water += rmax - height[r]
                  r -= 1
          return water
  """,
  [(([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],), 6), (([4, 2, 0, 3, 2, 5],), 9), (([2],), 0)],
  fn="trap", args="height: List[int]", ret="int"),

P("move-zeroes", "Move Zeroes", 283, "E",
  "Shove every 0 to the end in place, keeping the other numbers in order.",
  """Given an integer array nums, move all 0s to the end while keeping the relative order of the non-zero elements. Do it in place.""",
  ["in-place compaction", "keep relative order"],
  "A write pointer w: for each non-zero x, swap it into nums[w] and advance w. Zeros naturally end up at the back.",
  "O(n)", "O(1)",
  """
  class Solution:
      def moveZeroes(self, nums):
          w = 0
          for i in range(len(nums)):
              if nums[i] != 0:
                  nums[w], nums[i] = nums[i], nums[w]
                  w += 1
  """,
  [(([0, 1, 0, 3, 12],), [1, 3, 12, 0, 0]), (([0],), [0]), (([1, 0, 1],), [1, 1, 0])],
  fn="moveZeroes", args="nums: List[int]", ret="None", retk="inplace:0"),

P("squares-of-a-sorted-array", "Squares of a Sorted Array", 977, "E",
  "Sorted array with negatives: return the squares, sorted, in O(n).",
  """Given an integer array nums sorted in non-decreasing order, return an array of the squares of each number, also sorted in non-decreasing order, in O(n).""",
  ["sorted with negatives", "largest squares are at the ENDS"],
  "The biggest square is at one of the two ends. Compare |nums[l]| and |nums[r]|, write the larger square at the back of the result, move that pointer.",
  "O(n)", "O(n) output",
  """
  class Solution:
      def sortedSquares(self, nums):
          n = len(nums)
          res = [0] * n
          l, r = 0, n - 1
          for k in range(n - 1, -1, -1):
              if abs(nums[l]) > abs(nums[r]):
                  res[k] = nums[l] ** 2
                  l += 1
              else:
                  res[k] = nums[r] ** 2
                  r -= 1
          return res
  """,
  [(([-4, -1, 0, 3, 10],), [0, 1, 9, 16, 100]), (([-7, -3, 2, 3, 11],), [4, 9, 9, 49, 121])],
  fn="sortedSquares", args="nums: List[int]", ret="List[int]",
  trap=("heap", "A heap gives O(n log n); the sorted input already tells you the order from both ends.")),

P("sort-colors", "Sort Colors", 75, "M",
  "Array of 0s, 1s and 2s: sort it in one pass, in place.",
  """Given an array nums of n objects colored 0, 1, or 2, sort them in place so equal colors are adjacent, in the order 0, 1, 2. Don't use the library sort; aim for one pass.""",
  ["only 3 distinct values", "in place, one pass → three regions"],
  "Dutch national flag: lo, mid, hi. 0 → swap to lo (lo++, mid++); 1 → mid++; 2 → swap to hi (hi--, don't advance mid).",
  "O(n)", "O(1)",
  """
  class Solution:
      def sortColors(self, nums):
          lo, mid, hi = 0, 0, len(nums) - 1
          while mid <= hi:
              if nums[mid] == 0:
                  nums[lo], nums[mid] = nums[mid], nums[lo]
                  lo += 1
                  mid += 1
              elif nums[mid] == 1:
                  mid += 1
              else:
                  nums[mid], nums[hi] = nums[hi], nums[mid]
                  hi -= 1
  """,
  [(([2, 0, 2, 1, 1, 0],), [0, 0, 1, 1, 2, 2]), (([2, 0, 1],), [0, 1, 2]), (([1],), [1])],
  fn="sortColors", args="nums: List[int]", ret="None", retk="inplace:0"),
]

WINDOW = [
P("best-time-to-buy-and-sell-stock", "Best Time to Buy and Sell Stock", 121, "E",
  "Daily prices: one buy, one later sell. Max profit?",
  """Given prices[i] = the stock price on day i, choose one day to buy and a later day to sell. Return the maximum profit, or 0 if no profit is possible.""",
  ["buy before sell", "track the best left edge (cheapest so far)"],
  "Track the minimum price so far (the window's left edge); at each day the best sale is price - minSoFar.",
  "O(n)", "O(1)",
  """
  class Solution:
      def maxProfit(self, prices):
          lo, best = float("inf"), 0
          for p in prices:
              lo = min(lo, p)
              best = max(best, p - lo)
          return best
  """,
  [(([7, 1, 5, 3, 6, 4],), 5), (([7, 6, 4, 3, 1],), 0), (([1, 2],), 1)],
  fn="maxProfit", args="prices: List[int]", ret="int",
  trap=("dp2", "There's only one transaction, so a running minimum is enough; no state table needed.")),

P("longest-substring-without-repeating-characters", "Longest Substring Without Repeating Characters", 3, "M",
  "Longest stretch of a string where no character repeats.",
  """Given a string s, return the length of the longest substring (contiguous) that contains no repeated characters.""",
  ["longest CONTIGUOUS substring", "condition: all unique"],
  "Expand r; when s[r] is already in the window, move l past its previous occurrence. Track last index of each char.",
  "O(n)", "O(min(n, alphabet))",
  """
  class Solution:
      def lengthOfLongestSubstring(self, s):
          last = {}
          l = best = 0
          for r, ch in enumerate(s):
              if ch in last and last[ch] >= l:
                  l = last[ch] + 1
              last[ch] = r
              best = max(best, r - l + 1)
          return best
  """,
  [(("abcabcbb",), 3), (("bbbbb",), 1), (("pwwkew",), 3), (("",), 0), (("abba",), 2)],
  fn="lengthOfLongestSubstring", args="s: str", ret="int",
  trap=("dp1", "No overlapping subproblems to combine: a window that only moves forward does it in O(n).")),

P("longest-repeating-character-replacement", "Longest Repeating Character Replacement", 424, "M",
  "Change at most k letters: longest block of one repeated letter you can make?",
  """Given an uppercase string s and an integer k, you may replace at most k characters with any letter. Return the length of the longest substring containing a single repeated letter you can get.""",
  ["at most k changes", "longest contiguous block"],
  "Window is valid while (length - count of its most frequent letter) ≤ k. Grow r; shrink l when invalid. maxFreq never needs to decrease.",
  "O(n)", "O(26)",
  """
  class Solution:
      def characterReplacement(self, s, k):
          count = {}
          l = maxf = best = 0
          for r, ch in enumerate(s):
              count[ch] = count.get(ch, 0) + 1
              maxf = max(maxf, count[ch])
              while (r - l + 1) - maxf > k:
                  count[s[l]] -= 1
                  l += 1
              best = max(best, r - l + 1)
          return best
  """,
  [(("ABAB", 2), 4), (("AABABBA", 1), 4), (("A", 0), 1)],
  fn="characterReplacement", args="s: str, k: int", ret="int"),

P("permutation-in-string", "Permutation in String", 567, "M",
  "Does s2 contain some rearrangement of s1 as a contiguous chunk?",
  """Given strings s1 and s2, return true if s2 contains a permutation of s1 as a substring.""",
  ["fixed window of length len(s1)", "compare letter counts"],
  "Slide a fixed-size window of len(s1) across s2, updating counts as one char enters and one leaves; compare with s1's counts.",
  "O(n)", "O(26)",
  """
  class Solution:
      def checkInclusion(self, s1, s2):
          k = len(s1)
          need = Counter(s1)
          win = Counter(s2[:k])
          if win == need:
              return True
          for i in range(k, len(s2)):
              win[s2[i]] += 1
              win[s2[i - k]] -= 1
              if win[s2[i - k]] == 0:
                  del win[s2[i - k]]
              if win == need:
                  return True
          return False
  """,
  [(("ab", "eidbaooo"), True), (("ab", "eidboaoo"), False), (("abc", "ab"), False)],
  fn="checkInclusion", args="s1: str, s2: str", ret="bool",
  trap=("backtrack", "Generating permutations of s1 is factorial; counts in a fixed window are O(n).")),

P("minimum-window-substring", "Minimum Window Substring", 76, "H",
  "Shortest chunk of s that contains every letter of t (with multiplicity).",
  """Given strings s and t, return the shortest substring of s that contains every character of t, including duplicates. Return "" if none exists. The answer is unique.""",
  ["SHORTEST contiguous substring covering a requirement"],
  "Expand r until the window covers t (track 'formed' counts), then shrink l while still covering, recording the best. Repeat.",
  "O(|s| + |t|)", "O(alphabet)",
  """
  class Solution:
      def minWindow(self, s, t):
          need = Counter(t)
          missing = len(t)
          l = 0
          best = (0, float("inf"))
          for r, ch in enumerate(s):
              if need[ch] > 0:
                  missing -= 1
              need[ch] -= 1
              while missing == 0:
                  if r - l < best[1] - best[0]:
                      best = (l, r)
                  need[s[l]] += 1
                  if need[s[l]] > 0:
                      missing += 1
                  l += 1
          return "" if best[1] == float("inf") else s[best[0]:best[1] + 1]
  """,
  [(("ADOBECODEBANC", "ABC"), "BANC"), (("a", "a"), "a"), (("a", "aa"), "")],
  fn="minWindow", args="s: str, t: str", ret="str"),

P("sliding-window-maximum", "Sliding Window Maximum", 239, "H",
  "Max of every length-k window, in O(n) total.",
  """Given an array nums and a window size k that slides from left to right one step at a time, return the maximum of each window.""",
  ["fixed window", "max of each window", "O(n) → monotonic deque"],
  "Keep a deque of indices with decreasing values. Pop smaller values from the back before pushing; pop the front when it leaves the window. Front = max.",
  "O(n)", "O(k)",
  """
  class Solution:
      def maxSlidingWindow(self, nums, k):
          dq = deque()
          res = []
          for i, x in enumerate(nums):
              while dq and nums[dq[-1]] <= x:
                  dq.pop()
              dq.append(i)
              if dq[0] <= i - k:
                  dq.popleft()
              if i >= k - 1:
                  res.append(nums[dq[0]])
          return res
  """,
  [(([1, 3, -1, -3, 5, 3, 6, 7], 3), [3, 3, 5, 5, 6, 7]), (([1], 1), [1]), (([9, 8, 7, 6], 2), [9, 8, 7])],
  fn="maxSlidingWindow", args="nums: List[int], k: int", ret="List[int]",
  trap=("heap", "A heap works in O(n log n) with lazy deletion; the monotonic deque is O(n).")),

P("minimum-size-subarray-sum", "Minimum Size Subarray Sum", 209, "M",
  "Positive numbers: shortest contiguous run whose sum reaches the target.",
  """Given an array of positive integers nums and a positive integer target, return the minimal length of a contiguous subarray whose sum is ≥ target, or 0 if none.""",
  ["all POSITIVE", "shortest subarray with sum ≥ target"],
  "Grow r adding to the sum; while sum ≥ target, record length and shrink from l. Positivity makes shrinking safe.",
  "O(n)", "O(1)",
  """
  class Solution:
      def minSubArrayLen(self, target, nums):
          l = total = 0
          best = float("inf")
          for r, x in enumerate(nums):
              total += x
              while total >= target:
                  best = min(best, r - l + 1)
                  total -= nums[l]
                  l += 1
          return 0 if best == float("inf") else best
  """,
  [((7, [2, 3, 1, 2, 4, 3]), 2), ((4, [1, 4, 4]), 1), ((11, [1, 1, 1, 1, 1, 1, 1, 1]), 0)],
  fn="minSubArrayLen", args="target: int, nums: List[int]", ret="int",
  trap=("prefix", "Prefix sums + binary search is O(n log n); positive values make the window O(n).")),

P("max-consecutive-ones-iii", "Max Consecutive Ones III", 1004, "M",
  "Flip at most k zeros: longest run of 1s?",
  """Given a binary array nums and an integer k, return the maximum number of consecutive 1s if you can flip at most k 0s.""",
  ["at most k zeros in the window", "longest contiguous run"],
  "Window may contain at most k zeros. Expand r, count zeros; while zeros > k, move l forward.",
  "O(n)", "O(1)",
  """
  class Solution:
      def longestOnes(self, nums, k):
          l = zeros = best = 0
          for r, x in enumerate(nums):
              if x == 0:
                  zeros += 1
              while zeros > k:
                  if nums[l] == 0:
                      zeros -= 1
                  l += 1
              best = max(best, r - l + 1)
          return best
  """,
  [(([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2), 6), (([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3), 10),
   (([0, 0], 0), 0)],
  fn="longestOnes", args="nums: List[int], k: int", ret="int",
  trap=("greedy", "Flipping the 'best' zeros greedily is ambiguous; the window tries every left edge efficiently.")),
]
