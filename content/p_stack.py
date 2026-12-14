from _lib import P

STACK = [
P("valid-parentheses", "Valid Parentheses", 20, "E",
  "Are the brackets ()[]{} properly opened and closed?",
  """Given a string s of the characters ()[]{}, return true if every opener is closed by the same type in the correct order.""",
  ["matching nested pairs", "most recent opener must close first"],
  "Push openers; on a closer, the top of the stack must be its matching opener. Valid iff the stack ends empty.",
  "O(n)", "O(n)",
  """
  class Solution:
      def isValid(self, s):
          pairs = {")": "(", "]": "[", "}": "{"}
          stack = []
          for ch in s:
              if ch in pairs:
                  if not stack or stack[-1] != pairs[ch]:
                      return False
                  stack.pop()
              else:
                  stack.append(ch)
          return not stack
  """,
  [(("()",), True), (("()[]{}",), True), (("(]",), False), (("([)]",), False), (("{[]}",), True), (("(",), False), ((")",), False)],
  fn="isValid", args="s: str", ret="bool",
  trap=("hash", "Counting brackets misses order: '([)]' has balanced counts but is invalid.")),

P("min-stack", "Min Stack", 155, "M",
  "A stack that also reports its minimum in O(1).",
  """Design a stack supporting push(val), pop(), top(), and getMin(), all in O(1) time. getMin returns the smallest element currently in the stack.""",
  ["O(1) min of a changing stack"],
  "Store pairs (value, min so far). The min at each level never changes while that element sits there.",
  "O(1) per op", "O(n)",
  """
  class MinStack:
      def __init__(self):
          self.st = []

      def push(self, val):
          m = min(val, self.st[-1][1]) if self.st else val
          self.st.append((val, m))

      def pop(self):
          self.st.pop()

      def top(self):
          return self.st[-1][0]

      def getMin(self):
          return self.st[-1][1]
  """,
  [(["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"], [[], [-2], [0], [-3], [], [], [], []],
    [None, None, None, None, -3, None, 0, -2]),
   (["MinStack", "push", "push", "getMin", "pop", "getMin"], [[], [1], [1], [], [], []], [None, None, None, 1, None, 1])],
  design=True,
  starter="class MinStack:\n    def __init__(self):\n        \n\n    def push(self, val: int) -> None:\n        \n\n    def pop(self) -> None:\n        \n\n    def top(self) -> int:\n        \n\n    def getMin(self) -> int:\n        ",
  trap=("heap", "A heap can't remove the popped element cheaply; per-level minimums are simpler and O(1).")),

P("evaluate-reverse-polish-notation", "Evaluate Reverse Polish Notation", 150, "M",
  "Evaluate a postfix expression like 2 1 + 3 *.",
  """Given tokens of an arithmetic expression in Reverse Polish Notation (operators come after their operands), evaluate it. Division truncates toward zero.""",
  ["operator applies to the two most recent values"],
  "Push numbers; on an operator pop b then a, push a op b. Use int(a / b) for truncation toward zero.",
  "O(n)", "O(n)",
  """
  class Solution:
      def evalRPN(self, tokens):
          st = []
          for t in tokens:
              if t in "+-*/":
                  b, a = st.pop(), st.pop()
                  if t == "+":
                      st.append(a + b)
                  elif t == "-":
                      st.append(a - b)
                  elif t == "*":
                      st.append(a * b)
                  else:
                      st.append(int(a / b))
              else:
                  st.append(int(t))
          return st[0]
  """,
  [((["2", "1", "+", "3", "*"],), 9), ((["4", "13", "5", "/", "+"],), 6),
   ((["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"],), 22)],
  fn="evalRPN", args="tokens: List[str]", ret="int"),

P("decode-string", "Decode String", 394, "M",
  "Expand encodings like 3[a2[c]] into accaccacc.",
  """Given an encoded string where k[encoded] means 'encoded repeated k times' (possibly nested), return the decoded string.""",
  ["nested brackets", "inner result feeds the outer one"],
  "On '[' push (current string, current count) and reset; on ']' pop and set cur = prev + cur * count.",
  "O(output)", "O(output)",
  """
  class Solution:
      def decodeString(self, s):
          st = []
          cur, num = "", 0
          for ch in s:
              if ch.isdigit():
                  num = num * 10 + int(ch)
              elif ch == "[":
                  st.append((cur, num))
                  cur, num = "", 0
              elif ch == "]":
                  prev, k = st.pop()
                  cur = prev + cur * k
              else:
                  cur += ch
          return cur
  """,
  [(("3[a]2[bc]",), "aaabcbc"), (("3[a2[c]]",), "accaccacc"), (("2[abc]3[cd]ef",), "abcabccdcdcdef"), (("10[a]",), "aaaaaaaaaa")],
  fn="decodeString", args="s: str", ret="str"),

P("simplify-path", "Simplify Path", 71, "M",
  "Clean up a Unix path containing //, . and ..",
  """Given an absolute Unix-style path, return its simplified canonical path: single slashes, no trailing slash, '.' means current directory and '..' goes up one level (staying at root if already there).""",
  ["'..' undoes the most recent directory"],
  "Split on '/', push names, pop on '..', ignore '' and '.'. Join with '/'.",
  "O(n)", "O(n)",
  """
  class Solution:
      def simplifyPath(self, path):
          st = []
          for part in path.split("/"):
              if part == "..":
                  if st:
                      st.pop()
              elif part and part != ".":
                  st.append(part)
          return "/" + "/".join(st)
  """,
  [(("/home/",), "/home"), (("/../",), "/"), (("/home//foo/",), "/home/foo"), (("/a/./b/../../c/",), "/c")],
  fn="simplifyPath", args="path: str", ret="str"),
]

MONO = [
P("daily-temperatures", "Daily Temperatures", 739, "M",
  "For each day, how many days until a warmer one?",
  """Given daily temperatures, return an array where answer[i] is the number of days after day i until a warmer temperature, or 0 if none comes.""",
  ["'next warmer day' for every index", "distance to next greater"],
  "Stack of indices with decreasing temperatures. A warmer day pops every cooler waiting day and fills answer = i - j.",
  "O(n)", "O(n)",
  """
  class Solution:
      def dailyTemperatures(self, temperatures):
          res = [0] * len(temperatures)
          st = []
          for i, t in enumerate(temperatures):
              while st and temperatures[st[-1]] < t:
                  j = st.pop()
                  res[j] = i - j
              st.append(i)
          return res
  """,
  [(([73, 74, 75, 71, 69, 72, 76, 73],), [1, 1, 4, 2, 1, 1, 0, 0]), (([30, 40, 50, 60],), [1, 1, 1, 0]), (([30, 60, 90],), [1, 1, 0])],
  fn="dailyTemperatures", args="temperatures: List[int]", ret="List[int]",
  trap=("two", "No pair of moving pointers captures 'first bigger to the right' for every index at once.")),

P("next-greater-element-i", "Next Greater Element I", 496, "E",
  "For some values of an array, find the first bigger value to their right.",
  """nums1 is a subset of nums2 (distinct values). For each x in nums1, find the first element to the right of x in nums2 that is greater than x, or -1.""",
  ["next greater element", "answer queries via a map"],
  "One monotonic-stack pass over nums2 builds map value → next greater; then look up each nums1 value.",
  "O(n + m)", "O(n)",
  """
  class Solution:
      def nextGreaterElement(self, nums1, nums2):
          nxt = {}
          st = []
          for x in nums2:
              while st and st[-1] < x:
                  nxt[st.pop()] = x
              st.append(x)
          return [nxt.get(x, -1) for x in nums1]
  """,
  [(([4, 1, 2], [1, 3, 4, 2]), [-1, 3, -1]), (([2, 4], [1, 2, 3, 4]), [3, -1])],
  fn="nextGreaterElement", args="nums1: List[int], nums2: List[int]", ret="List[int]"),

P("largest-rectangle-in-histogram", "Largest Rectangle in Histogram", 84, "H",
  "Biggest rectangle you can draw inside a bar chart.",
  """Given bar heights of a histogram (each bar width 1), return the area of the largest rectangle that fits inside it.""",
  ["each bar extends until a SMALLER bar on each side"],
  "Keep an increasing stack. When a shorter bar arrives, pop: the popped bar's rectangle spans from the new stack top + 1 to i - 1. Add a 0 sentinel at the end.",
  "O(n)", "O(n)",
  """
  class Solution:
      def largestRectangleArea(self, heights):
          st = []
          best = 0
          for i, h in enumerate(heights + [0]):
              while st and heights[st[-1]] >= h:
                  height = heights[st.pop()]
                  left = st[-1] + 1 if st else 0
                  best = max(best, height * (i - left))
              st.append(i)
          return best
  """,
  [(([2, 1, 5, 6, 2, 3],), 10), (([2, 4],), 4), (([1, 1],), 2)],
  fn="largestRectangleArea", args="heights: List[int]", ret="int",
  trap=("two", "Unlike container-with-water, every bar between the walls limits the height.")),

P("car-fleet", "Car Fleet", 853, "M",
  "Cars on a one-lane road can't pass; how many groups reach the target?",
  """n cars drive toward target on a single lane. Car i starts at position[i] with speed[i]. A faster car that catches a slower one joins it and moves at the slower speed, forming a fleet. Return the number of fleets that arrive at the target.""",
  ["process from closest to target", "a car merges if it would arrive no later than the fleet ahead"],
  "Sort by position descending, compute arrival times. Keep a stack of fleet times: a car whose time ≤ top joins that fleet; otherwise it forms a new one.",
  "O(n log n)", "O(n)",
  """
  class Solution:
      def carFleet(self, target, position, speed):
          cars = sorted(zip(position, speed), reverse=True)
          st = []
          for p, s in cars:
              t = (target - p) / s
              if not st or t > st[-1]:
                  st.append(t)
          return len(st)
  """,
  [((12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]), 3), ((10, [3], [3]), 1), ((100, [0, 2, 4], [4, 2, 1]), 1)],
  fn="carFleet", args="target: int, position: List[int], speed: List[int]", ret="int"),

P("next-greater-element-ii", "Next Greater Element II", 503, "M",
  "Next bigger number for each index, but the array wraps around.",
  """Given a circular array nums, return the next greater number for every element (searching forward and wrapping around), or -1 if none.""",
  ["next greater", "CIRCULAR → loop twice"],
  "Run the monotonic stack over indices 0..2n-1 using i % n; only push during the first pass.",
  "O(n)", "O(n)",
  """
  class Solution:
      def nextGreaterElements(self, nums):
          n = len(nums)
          res = [-1] * n
          st = []
          for i in range(2 * n):
              x = nums[i % n]
              while st and nums[st[-1]] < x:
                  res[st.pop()] = x
              if i < n:
                  st.append(i)
          return res
  """,
  [(([1, 2, 1],), [2, -1, 2]), (([1, 2, 3, 4, 3],), [2, 3, 4, -1, 4])],
  fn="nextGreaterElements", args="nums: List[int]", ret="List[int]"),

P("online-stock-span", "Online Stock Span", 901, "M",
  "Each day: how many consecutive days (including today) had price ≤ today's?",
  """Design StockSpanner with next(price), which returns the span: the number of consecutive days up to and including today with price ≤ today's price.""",
  ["count of consecutive previous smaller-or-equal values", "streaming"],
  "Keep a decreasing stack of (price, span). Pop every entry with price ≤ today and absorb its span.",
  "O(1) amortized", "O(n)",
  """
  class StockSpanner:
      def __init__(self):
          self.st = []

      def next(self, price):
          span = 1
          while self.st and self.st[-1][0] <= price:
              span += self.st.pop()[1]
          self.st.append((price, span))
          return span
  """,
  [(["StockSpanner", "next", "next", "next", "next", "next", "next", "next"], [[], [100], [80], [60], [70], [60], [75], [85]],
    [None, 1, 1, 1, 2, 1, 4, 6]),
   (["StockSpanner", "next", "next"], [[], [5], [5]], [None, 1, 2])],
  design=True,
  starter="class StockSpanner:\n    def __init__(self):\n        \n\n    def next(self, price: int) -> int:\n        "),
]
