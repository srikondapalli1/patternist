from _lib import P

HASH = [
P("contains-duplicate", "Contains Duplicate", 217, "E",
  "Does any value show up more than once?",
  """Given an integer array nums, return true if some value appears at least twice, and false if every element is distinct.""",
  ["'appears at least twice' → have I seen this before?"],
  "Walk the array keeping a set; the moment a value is already in the set, you've found a duplicate.",
  "O(n)", "O(n)",
  """
  class Solution:
      def containsDuplicate(self, nums):
          seen = set()
          for x in nums:
              if x in seen:
                  return True
              seen.add(x)
          return False
  """,
  [(([1, 2, 3, 1],), True), (([1, 2, 3, 4],), False), (([],), False), (([5],), False), (([1, 1],), True)],
  fn="containsDuplicate", args="nums: List[int]", ret="bool",
  trap=("two", "Sorting + adjacent compare works but costs O(n log n); a set gives O(n).")),

P("valid-anagram", "Valid Anagram", 242, "E",
  "Can one word's letters be rearranged into the other?",
  """Given two strings s and t, return true if t is an anagram of s (same letters with the same counts, any order).""",
  ["same characters, same counts, order doesn't matter"],
  "Compare character counts: Counter(s) == Counter(t) (or a 26-slot array). Different lengths fail immediately.",
  "O(n)", "O(1) (26 letters)",
  """
  class Solution:
      def isAnagram(self, s, t):
          if len(s) != len(t):
              return False
          count = {}
          for a, b in zip(s, t):
              count[a] = count.get(a, 0) + 1
              count[b] = count.get(b, 0) - 1
          return all(v == 0 for v in count.values())
  """,
  [(("anagram", "nagaram"), True), (("rat", "car"), False), (("a", "ab"), False), (("", ""), True)],
  fn="isAnagram", args="s: str, t: str", ret="bool"),

P("two-sum", "Two Sum", 1, "E",
  "Unsorted array: find the two indices whose values add up to a target.",
  """Given an array of integers nums and an integer target, return the indices of the two numbers that add up to target. Exactly one answer exists and you may not use the same element twice. Return the indices in any order.""",
  ["pair adds to target", "UNSORTED + need original indices"],
  "For each x, the partner must be target - x. Keep a map value → index of everything seen so far and check it before inserting x.",
  "O(n)", "O(n)",
  """
  class Solution:
      def twoSum(self, nums, target):
          seen = {}
          for i, x in enumerate(nums):
              if target - x in seen:
                  return [seen[target - x], i]
              seen[x] = i
  """,
  [(([2, 7, 11, 15], 9), [0, 1]), (([3, 2, 4], 6), [1, 2]), (([3, 3], 6), [0, 1]), (([-1, -2, -3, -4, -5], -8), [2, 4])],
  fn="twoSum", args="nums: List[int], target: int", ret="List[int]", cmp="unordered",
  trap=("two", "Two pointers needs sorted input, and sorting scrambles the original indices.")),

P("group-anagrams", "Group Anagrams", 49, "M",
  "Bucket a list of words so that words made of the same letters land together.",
  """Given an array of strings strs, group the anagrams together. Return the groups in any order.""",
  ["group items that are 'equivalent'", "need a canonical key per word"],
  "Give every word a canonical key (its sorted letters, or a 26-count tuple) and append it to dict[key].",
  "O(n · k log k)", "O(n · k)",
  """
  class Solution:
      def groupAnagrams(self, strs):
          groups = defaultdict(list)
          for w in strs:
              groups["".join(sorted(w))].append(w)
          return list(groups.values())
  """,
  [((["eat", "tea", "tan", "ate", "nat", "bat"],), [["bat"], ["nat", "tan"], ["ate", "eat", "tea"]]),
   (([""],), [[""]]), ((["a"],), [["a"]]),
   ((["ab", "ba", "abc", "cab", "x"],), [["ab", "ba"], ["abc", "cab"], ["x"]])],
  fn="groupAnagrams", args="strs: List[str]", ret="List[List[str]]", cmp="nested"),

P("longest-consecutive-sequence", "Longest Consecutive Sequence", 128, "M",
  "Longest run of consecutive integers hiding in an unsorted array, in O(n).",
  """Given an unsorted array of integers nums, return the length of the longest sequence of consecutive values (like 4, 5, 6, 7). Elements can appear in any order in the array. Aim for O(n) time.""",
  ["'consecutive values' but O(n), so no sorting", "fast membership checks"],
  "Put everything in a set. Only start counting from x when x - 1 is NOT in the set (x starts a run), then walk x+1, x+2, … Each number is visited O(1) times.",
  "O(n)", "O(n)",
  """
  class Solution:
      def longestConsecutive(self, nums):
          s = set(nums)
          best = 0
          for x in s:
              if x - 1 not in s:
                  y = x
                  while y + 1 in s:
                      y += 1
                  best = max(best, y - x + 1)
          return best
  """,
  [(([100, 4, 200, 1, 3, 2],), 4), (([0, 3, 7, 2, 5, 8, 4, 6, 0, 1],), 9), (([],), 0), (([1, 2, 0, 1],), 3),
   (([9, 1, -3, 2, 4, 8, 3, -1, 6, -2, -4, 7],), 4)],
  fn="longestConsecutive", args="nums: List[int]", ret="int",
  trap=("window", "The run isn't contiguous in the array: values are scattered, so there's no window to slide.")),

P("majority-element", "Majority Element", 169, "E",
  "One value fills more than half the array. Which?",
  """Given an array nums of size n, return the element that appears more than n / 2 times. It always exists.""",
  ["more than half the elements", "count occurrences"],
  "Count with a hashmap, or use Boyer-Moore voting: keep a candidate and a counter; equal → +1, different → -1, at 0 switch candidate. The majority survives.",
  "O(n)", "O(1) with voting",
  """
  class Solution:
      def majorityElement(self, nums):
          cand, count = None, 0
          for x in nums:
              if count == 0:
                  cand = x
              count += 1 if x == cand else -1
          return cand
  """,
  [(([3, 2, 3],), 3), (([2, 2, 1, 1, 1, 2, 2],), 2), (([1],), 1)],
  fn="majorityElement", args="nums: List[int]", ret="int"),

P("first-missing-positive", "First Missing Positive", 41, "H",
  "Smallest positive integer missing from the array: O(n) time, O(1) extra space.",
  """Given an unsorted integer array nums, return the smallest positive integer that does not appear in it. You must run in O(n) time and use O(1) auxiliary space.""",
  ["answer is in 1..n+1", "O(1) space → use the array itself as the hash table"],
  "The answer is in 1..n+1. Swap each value v in 1..n into slot v-1 (cyclic placement). Then the first index i with nums[i] != i+1 gives i+1.",
  "O(n)", "O(1)",
  """
  class Solution:
      def firstMissingPositive(self, nums):
          n = len(nums)
          for i in range(n):
              while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
                  j = nums[i] - 1
                  nums[i], nums[j] = nums[j], nums[i]
          for i in range(n):
              if nums[i] != i + 1:
                  return i + 1
          return n + 1
  """,
  [(([1, 2, 0],), 3), (([3, 4, -1, 1],), 2), (([7, 8, 9, 11, 12],), 1), (([1],), 2), (([2, 1],), 3)],
  fn="firstMissingPositive", args="nums: List[int]", ret="int",
  trap=("bsearch", "The array isn't sorted and sorting costs O(n log n); index-as-hash is O(n).")),
]

PREFIX = [
P("product-of-array-except-self", "Product of Array Except Self", 238, "M",
  "For each index, the product of every OTHER element, with no division.",
  """Given an integer array nums, return an array answer where answer[i] is the product of all elements except nums[i]. Do it in O(n) without using division.""",
  ["'everything except i' = everything left of i × everything right of i"],
  "answer[i] = (product of prefix before i) × (product of suffix after i). Fill prefixes left→right, then multiply suffixes right→left in the same array.",
  "O(n)", "O(1) extra (output excluded)",
  """
  class Solution:
      def productExceptSelf(self, nums):
          n = len(nums)
          res = [1] * n
          pre = 1
          for i in range(n):
              res[i] = pre
              pre *= nums[i]
          suf = 1
          for i in range(n - 1, -1, -1):
              res[i] *= suf
              suf *= nums[i]
          return res
  """,
  [(([1, 2, 3, 4],), [24, 12, 8, 6]), (([-1, 1, 0, -3, 3],), [0, 0, 9, 0, 0]), (([2, 3],), [3, 2])],
  fn="productExceptSelf", args="nums: List[int]", ret="List[int]",
  trap=("two", "Nothing to pair up: each index needs the full product on both sides.")),

P("subarray-sum-equals-k", "Subarray Sum Equals K", 560, "M",
  "Count contiguous subarrays summing to k, and values can be negative.",
  """Given an integer array nums (values may be negative) and an integer k, return the number of contiguous non-empty subarrays whose sum equals k.""",
  ["count subarrays with sum k", "NEGATIVE numbers allowed"],
  "sum(l..r) = prefix[r] - prefix[l-1]. Walk once, and for each prefix add how many earlier prefixes equal prefix - k (hashmap seeded with {0: 1}).",
  "O(n)", "O(n)",
  """
  class Solution:
      def subarraySum(self, nums, k):
          seen = {0: 1}
          prefix = count = 0
          for x in nums:
              prefix += x
              count += seen.get(prefix - k, 0)
              seen[prefix] = seen.get(prefix, 0) + 1
          return count
  """,
  [(([1, 1, 1], 2), 2), (([1, 2, 3], 3), 2), (([1, -1, 0], 0), 3), (([3], 3), 1)],
  fn="subarraySum", args="nums: List[int], k: int", ret="int",
  trap=("window", "Negative values break the window's 'grow increases the sum' rule, so you can't know when to shrink.")),

P("range-sum-query-immutable", "Range Sum Query - Immutable", 303, "E",
  "Answer lots of 'sum from i to j' questions on an array that never changes.",
  """Design a class NumArray(nums) with a method sumRange(left, right) that returns the sum of nums[left..right] inclusive. sumRange will be called many times.""",
  ["many range-sum queries", "array never changes"],
  "Precompute pre[i+1] = pre[i] + nums[i] once. Then sumRange(l, r) = pre[r+1] - pre[l] in O(1).",
  "O(n) build, O(1) query", "O(n)",
  """
  class NumArray:
      def __init__(self, nums):
          self.pre = [0]
          for x in nums:
              self.pre.append(self.pre[-1] + x)

      def sumRange(self, left, right):
          return self.pre[right + 1] - self.pre[left]
  """,
  [(["NumArray", "sumRange", "sumRange", "sumRange"], [[[-2, 0, 3, -5, 2, -1]], [0, 2], [2, 5], [0, 5]], [None, 1, -1, -3]),
   (["NumArray", "sumRange", "sumRange"], [[[5]], [0, 0], [0, 0]], [None, 5, 5])],
  design=True,
  starter="class NumArray:\n    def __init__(self, nums: List[int]):\n        \n\n    def sumRange(self, left: int, right: int) -> int:\n        "),

P("find-pivot-index", "Find Pivot Index", 724, "E",
  "Index where everything on the left sums to everything on the right.",
  """Given an array nums, return the leftmost index where the sum of elements strictly to its left equals the sum of elements strictly to its right. Return -1 if none exists.""",
  ["left sum vs right sum at every index"],
  "right = total - left - nums[i]. Keep a running left sum and compare in one pass.",
  "O(n)", "O(1)",
  """
  class Solution:
      def pivotIndex(self, nums):
          total, left = sum(nums), 0
          for i, x in enumerate(nums):
              if left == total - left - x:
                  return i
              left += x
          return -1
  """,
  [(([1, 7, 3, 6, 5, 6],), 3), (([1, 2, 3],), -1), (([2, 1, -1],), 0)],
  fn="pivotIndex", args="nums: List[int]", ret="int"),

P("contiguous-array", "Contiguous Array", 525, "M",
  "Longest contiguous run of a 0/1 array with equally many 0s and 1s.",
  """Given a binary array nums, return the maximum length of a contiguous subarray containing an equal number of 0s and 1s.""",
  ["'equal number of 0s and 1s' → treat 0 as -1 and look for sum 0", "longest subarray"],
  "Map 0 → -1. A balanced subarray has sum 0, i.e. the same prefix sum appears twice. Store the FIRST index of each prefix; length = i - first[prefix].",
  "O(n)", "O(n)",
  """
  class Solution:
      def findMaxLength(self, nums):
          first = {0: -1}
          prefix = best = 0
          for i, x in enumerate(nums):
              prefix += 1 if x == 1 else -1
              if prefix in first:
                  best = max(best, i - first[prefix])
              else:
                  first[prefix] = i
          return best
  """,
  [(([0, 1],), 2), (([0, 1, 0],), 2), (([0, 1, 1, 1, 1, 1, 0, 0, 0],), 6), (([0, 0, 0],), 0)],
  fn="findMaxLength", args="nums: List[int]", ret="int",
  trap=("window", "Validity isn't monotonic: shrinking or growing can flip balance either way, so no window rule.")),

P("subarray-sums-divisible-by-k", "Subarray Sums Divisible by K", 974, "M",
  "How many contiguous subarrays have a sum that's a multiple of k?",
  """Given an integer array nums and an integer k, return the number of non-empty contiguous subarrays whose sum is divisible by k.""",
  ["count subarrays", "divisible by k → equal remainders"],
  "Two prefixes with the same remainder mod k bound a subarray divisible by k. Count remainders in a map seeded with {0: 1}. (Python's % is already non-negative.)",
  "O(n)", "O(k)",
  """
  class Solution:
      def subarraysDivByK(self, nums, k):
          count = {0: 1}
          prefix = res = 0
          for x in nums:
              prefix = (prefix + x) % k
              res += count.get(prefix, 0)
              count[prefix] = count.get(prefix, 0) + 1
          return res
  """,
  [(([4, 5, 0, -2, -3, 1], 5), 7), (([5], 9), 0), (([5, 5], 5), 3)],
  fn="subarraysDivByK", args="nums: List[int], k: int", ret="int"),
]
