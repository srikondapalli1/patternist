from _lib import P

BSEARCH = [
P("binary-search", "Binary Search", 704, "E",
  "Sorted array: find the target's index in O(log n).",
  """Given a sorted array of distinct integers nums and a target, return its index or -1. Must run in O(log n).""",
  ["sorted", "O(log n)"],
  "Compare with the middle and discard the half that can't contain the target.",
  "O(log n)", "O(1)",
  """
  class Solution:
      def search(self, nums, target):
          lo, hi = 0, len(nums) - 1
          while lo <= hi:
              mid = (lo + hi) // 2
              if nums[mid] == target:
                  return mid
              if nums[mid] < target:
                  lo = mid + 1
              else:
                  hi = mid - 1
          return -1
  """,
  [(([-1, 0, 3, 5, 9, 12], 9), 4), (([-1, 0, 3, 5, 9, 12], 2), -1), (([5], 5), 0)],
  fn="search", args="nums: List[int], target: int", ret="int"),

P("search-insert-position", "Search Insert Position", 35, "E",
  "Where does the target go in a sorted array?",
  """Given a sorted array of distinct integers and a target, return its index if found, otherwise the index where it would be inserted to keep order. O(log n).""",
  ["sorted", "insertion point = first index ≥ target"],
  "Lower bound: lo, hi = 0, n; mid < target → lo = mid + 1 else hi = mid. Return lo.",
  "O(log n)", "O(1)",
  """
  class Solution:
      def searchInsert(self, nums, target):
          lo, hi = 0, len(nums)
          while lo < hi:
              mid = (lo + hi) // 2
              if nums[mid] < target:
                  lo = mid + 1
              else:
                  hi = mid
          return lo
  """,
  [(([1, 3, 5, 6], 5), 2), (([1, 3, 5, 6], 2), 1), (([1, 3, 5, 6], 7), 4), (([1, 3, 5, 6], 0), 0)],
  fn="searchInsert", args="nums: List[int], target: int", ret="int"),

P("search-a-2d-matrix", "Search a 2D Matrix", 74, "M",
  "Rows sorted, and each row starts after the previous ends. Find a value.",
  """Given an m×n matrix where each row is sorted and each row's first value is greater than the previous row's last value, return true if target is in the matrix. O(log(m·n)).""",
  ["matrix is one long sorted array in disguise"],
  "Binary search over 0..m·n-1, mapping index k → matrix[k // n][k % n].",
  "O(log(mn))", "O(1)",
  """
  class Solution:
      def searchMatrix(self, matrix, target):
          m, n = len(matrix), len(matrix[0])
          lo, hi = 0, m * n - 1
          while lo <= hi:
              mid = (lo + hi) // 2
              v = matrix[mid // n][mid % n]
              if v == target:
                  return True
              if v < target:
                  lo = mid + 1
              else:
                  hi = mid - 1
          return False
  """,
  [(([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3), True),
   (([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13), False), (([[1]], 1), True)],
  fn="searchMatrix", args="matrix: List[List[int]], target: int", ret="bool",
  trap=("graph", "No need to explore cells: the sorted layout lets you jump straight to the middle.")),

P("koko-eating-bananas", "Koko Eating Bananas", 875, "M",
  "Slowest eating speed that finishes all banana piles within h hours.",
  """There are piles of bananas. Each hour Koko picks one pile and eats up to k bananas from it. Return the minimum integer k that lets her finish all piles within h hours.""",
  ["minimum k such that it's feasible", "feasibility is monotonic in k"],
  "Binary search k in [1, max(piles)]. Hours needed = Σ ceil(p / k). If hours ≤ h, try smaller k.",
  "O(n log max)", "O(1)",
  """
  class Solution:
      def minEatingSpeed(self, piles, h):
          lo, hi = 1, max(piles)
          while lo < hi:
              k = (lo + hi) // 2
              hours = sum((p + k - 1) // k for p in piles)
              if hours <= h:
                  hi = k
              else:
                  lo = k + 1
          return lo
  """,
  [(([3, 6, 7, 11], 8), 4), (([30, 11, 23, 4, 20], 5), 30), (([30, 11, 23, 4, 20], 6), 23)],
  fn="minEatingSpeed", args="piles: List[int], h: int", ret="int",
  trap=("greedy", "There's no greedy choice of speed; you test candidate speeds, and monotonicity lets you halve.")),

P("find-minimum-in-rotated-sorted-array", "Find Minimum in Rotated Sorted Array", 153, "M",
  "A sorted array was rotated. Find its smallest element in O(log n).",
  """A sorted array of unique values was rotated some number of times (e.g. [3,4,5,1,2]). Return the minimum element in O(log n).""",
  ["rotated sorted", "O(log n)"],
  "Compare nums[mid] with nums[hi]: if mid > hi the minimum is right of mid (lo = mid + 1), else it's at mid or left (hi = mid).",
  "O(log n)", "O(1)",
  """
  class Solution:
      def findMin(self, nums):
          lo, hi = 0, len(nums) - 1
          while lo < hi:
              mid = (lo + hi) // 2
              if nums[mid] > nums[hi]:
                  lo = mid + 1
              else:
                  hi = mid
          return nums[lo]
  """,
  [(([3, 4, 5, 1, 2],), 1), (([4, 5, 6, 7, 0, 1, 2],), 0), (([11, 13, 15, 17],), 11), (([2, 1],), 1)],
  fn="findMin", args="nums: List[int]", ret="int"),

P("search-in-rotated-sorted-array", "Search in Rotated Sorted Array", 33, "M",
  "Find a target in a rotated sorted array in O(log n).",
  """Given a rotated sorted array of distinct values and a target, return the target's index or -1, in O(log n).""",
  ["rotated sorted", "one half is always sorted"],
  "At each mid, one side is sorted. If the target lies within the sorted side's range, search there; otherwise search the other side.",
  "O(log n)", "O(1)",
  """
  class Solution:
      def search(self, nums, target):
          lo, hi = 0, len(nums) - 1
          while lo <= hi:
              mid = (lo + hi) // 2
              if nums[mid] == target:
                  return mid
              if nums[lo] <= nums[mid]:
                  if nums[lo] <= target < nums[mid]:
                      hi = mid - 1
                  else:
                      lo = mid + 1
              else:
                  if nums[mid] < target <= nums[hi]:
                      lo = mid + 1
                  else:
                      hi = mid - 1
          return -1
  """,
  [(([4, 5, 6, 7, 0, 1, 2], 0), 4), (([4, 5, 6, 7, 0, 1, 2], 3), -1), (([1], 0), -1), (([3, 1], 1), 1)],
  fn="search", args="nums: List[int], target: int", ret="int"),

P("find-peak-element", "Find Peak Element", 162, "M",
  "Find any element bigger than its neighbours, in O(log n).",
  """A peak is an element strictly greater than its neighbours (nums[-1] and nums[n] count as -∞). Return the index of any peak in O(log n). Adjacent values are never equal.""",
  ["O(log n) on an UNSORTED array → there must be a monotonic yes/no question"],
  "If nums[mid] < nums[mid+1], a peak exists to the right (we're on an uphill); else at mid or left.",
  "O(log n)", "O(1)",
  """
  class Solution:
      def findPeakElement(self, nums):
          lo, hi = 0, len(nums) - 1
          while lo < hi:
              mid = (lo + hi) // 2
              if nums[mid] < nums[mid + 1]:
                  lo = mid + 1
              else:
                  hi = mid
          return lo
  """,
  [(([1, 2, 3, 1],), [2]), (([1, 2, 1, 3, 5, 6, 4],), [1, 5]), (([1],), [0])],
  fn="findPeakElement", args="nums: List[int]", ret="int", cmp="anyof"),

P("capacity-to-ship-packages-within-d-days", "Capacity To Ship Packages Within D Days", 1011, "M",
  "Smallest ship capacity that ships all packages, in order, within D days.",
  """Packages with weights must be shipped in the given order. Each day the ship is loaded with consecutive packages up to its capacity. Return the least capacity that ships everything within days days.""",
  ["minimum capacity such that it's feasible", "monotonic feasibility"],
  "Binary search capacity in [max(w), sum(w)]. Greedy check: fill each day until the next package doesn't fit.",
  "O(n log sum)", "O(1)",
  """
  class Solution:
      def shipWithinDays(self, weights, days):
          lo, hi = max(weights), sum(weights)
          while lo < hi:
              cap = (lo + hi) // 2
              need, load = 1, 0
              for w in weights:
                  if load + w > cap:
                      need += 1
                      load = 0
                  load += w
              if need <= days:
                  hi = cap
              else:
                  lo = cap + 1
          return lo
  """,
  [(([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5), 15), (([3, 2, 2, 4, 1, 4], 3), 6), (([1, 2, 3, 1, 1], 4), 3)],
  fn="shipWithinDays", args="weights: List[int], days: int", ret="int",
  trap=("dp1", "Partition DP would be O(n² · days); binary search on the answer + greedy check is much faster.")),

P("time-based-key-value-store", "Time Based Key-Value Store", 981, "M",
  "Key-value store where get(key, t) returns the value at the latest time ≤ t.",
  """Design TimeMap with set(key, value, timestamp) and get(key, timestamp), which returns the value set for key at the largest timestamp ≤ the given one, or "" if none. Timestamps for set are strictly increasing.""",
  ["timestamps arrive sorted", "latest ≤ t → upper bound search"],
  "Per key keep parallel sorted lists of times and values; get uses bisect_right(times, t) - 1.",
  "O(log n) get", "O(n)",
  """
  class TimeMap:
      def __init__(self):
          self.times = defaultdict(list)
          self.vals = defaultdict(list)

      def set(self, key, value, timestamp):
          self.times[key].append(timestamp)
          self.vals[key].append(value)

      def get(self, key, timestamp):
          i = bisect.bisect_right(self.times[key], timestamp) - 1
          return self.vals[key][i] if i >= 0 else ""
  """,
  [(["TimeMap", "set", "get", "get", "set", "get", "get"],
    [[], ["foo", "bar", 1], ["foo", 1], ["foo", 3], ["foo", "bar2", 4], ["foo", 4], ["foo", 5]],
    [None, None, "bar", "bar", None, "bar2", "bar2"]),
   (["TimeMap", "get", "set", "get"], [[], ["a", 1], ["a", "x", 5], ["a", 4]], [None, "", None, ""])],
  design=True,
  starter="class TimeMap:\n    def __init__(self):\n        \n\n    def set(self, key: str, value: str, timestamp: int) -> None:\n        \n\n    def get(self, key: str, timestamp: int) -> str:\n        "),

P("median-of-two-sorted-arrays", "Median of Two Sorted Arrays", 4, "H",
  "Median of two sorted arrays in O(log(min(m, n))).",
  """Given two sorted arrays nums1 and nums2, return the median of the combined data in O(log(m + n)).""",
  ["two sorted arrays", "log time → binary search a partition"],
  "Binary search how many elements the smaller array contributes to the left half; valid when maxLeft1 ≤ minRight2 and maxLeft2 ≤ minRight1.",
  "O(log min(m, n))", "O(1)",
  """
  class Solution:
      def findMedianSortedArrays(self, nums1, nums2):
          A, B = nums1, nums2
          if len(A) > len(B):
              A, B = B, A
          m, n = len(A), len(B)
          half = (m + n + 1) // 2
          lo, hi = 0, m
          while lo <= hi:
              i = (lo + hi) // 2
              j = half - i
              aL = A[i - 1] if i > 0 else float("-inf")
              aR = A[i] if i < m else float("inf")
              bL = B[j - 1] if j > 0 else float("-inf")
              bR = B[j] if j < n else float("inf")
              if aL <= bR and bL <= aR:
                  if (m + n) % 2:
                      return float(max(aL, bL))
                  return (max(aL, bL) + min(aR, bR)) / 2
              if aL > bR:
                  hi = i - 1
              else:
                  lo = i + 1
  """,
  [(([1, 3], [2]), 2.0), (([1, 2], [3, 4]), 2.5), (([], [1]), 1.0), (([0, 0], [0, 0]), 0.0)],
  fn="findMedianSortedArrays", args="nums1: List[int], nums2: List[int]", ret="float", cmp="float",
  trap=("heap", "Two heaps are for a STREAM of numbers; with sorted arrays you can binary-search the split.")),
]

LINKED = [
P("reverse-linked-list", "Reverse Linked List", 206, "E",
  "Flip a singly linked list.",
  """Given the head of a singly linked list, reverse it and return the new head.""",
  ["reverse pointers"],
  "prev = None; for each node: save next, point node back to prev, advance. Return prev.",
  "O(n)", "O(1)",
  """
  class Solution:
      def reverseList(self, head):
          prev, cur = None, head
          while cur:
              nxt = cur.next
              cur.next = prev
              prev = cur
              cur = nxt
          return prev
  """,
  [(([1, 2, 3, 4, 5],), [5, 4, 3, 2, 1]), (([1, 2],), [2, 1]), (([],), [])],
  fn="reverseList", args="head: Optional[ListNode]", ret="Optional[ListNode]", argk=["list"], retk="list",
  trap=("stack", "Pushing nodes on a stack works but uses O(n) space; re-pointing in place is O(1).")),

P("merge-two-sorted-lists", "Merge Two Sorted Lists", 21, "E",
  "Splice two sorted linked lists into one sorted list.",
  """Given the heads of two sorted linked lists, merge them into one sorted list by splicing nodes together, and return its head.""",
  ["merge sorted sequences", "dummy head"],
  "Dummy head + tail pointer; repeatedly attach the smaller head; attach the leftover at the end.",
  "O(m + n)", "O(1)",
  """
  class Solution:
      def mergeTwoLists(self, list1, list2):
          dummy = tail = ListNode()
          while list1 and list2:
              if list1.val <= list2.val:
                  tail.next, list1 = list1, list1.next
              else:
                  tail.next, list2 = list2, list2.next
              tail = tail.next
          tail.next = list1 or list2
          return dummy.next
  """,
  [(([1, 2, 4], [1, 3, 4]), [1, 1, 2, 3, 4, 4]), (([], []), []), (([], [0]), [0])],
  fn="mergeTwoLists", args="list1: Optional[ListNode], list2: Optional[ListNode]", ret="Optional[ListNode]",
  argk=["list", "list"], retk="list"),

P("linked-list-cycle", "Linked List Cycle", 141, "E",
  "Does this linked list loop back on itself? O(1) memory.",
  """Given head, return true if the linked list has a cycle (some node's next points back to an earlier node). Try O(1) memory. (Test input: [values, pos] where pos is the index the tail links to, -1 for none.)""",
  ["cycle detection", "O(1) memory → slow/fast pointers"],
  "Floyd: slow moves 1, fast moves 2. If there's a cycle they meet; if fast hits None, there isn't.",
  "O(n)", "O(1)",
  """
  class Solution:
      def hasCycle(self, head):
          slow = fast = head
          while fast and fast.next:
              slow = slow.next
              fast = fast.next.next
              if slow is fast:
                  return True
          return False
  """,
  [(([[3, 2, 0, -4], 1],), True), (([[1, 2], 0],), True), (([[1], -1],), False), (([[], -1],), False)],
  fn="hasCycle", args="head: Optional[ListNode]", ret="bool", argk=["cyclelist"],
  trap=("hash", "A visited set works but costs O(n) memory; two pointers do it in O(1).")),

P("middle-of-the-linked-list", "Middle of the Linked List", 876, "E",
  "Return the middle node (second middle if even length), in one pass.",
  """Given the head of a singly linked list, return the middle node. If there are two middle nodes, return the second one.""",
  ["middle in one pass"],
  "Fast moves two steps for every one step of slow; when fast reaches the end, slow is at the middle.",
  "O(n)", "O(1)",
  """
  class Solution:
      def middleNode(self, head):
          slow = fast = head
          while fast and fast.next:
              slow = slow.next
              fast = fast.next.next
          return slow
  """,
  [(([1, 2, 3, 4, 5],), [3, 4, 5]), (([1, 2, 3, 4, 5, 6],), [4, 5, 6]), (([1],), [1])],
  fn="middleNode", args="head: Optional[ListNode]", ret="Optional[ListNode]", argk=["list"], retk="list"),

P("remove-nth-node-from-end-of-list", "Remove Nth Node From End of List", 19, "M",
  "Delete the n-th node from the END in one pass.",
  """Given the head of a linked list, remove the n-th node from the end and return the head.""",
  ["n-th from the end", "one pass → keep a gap of n"],
  "Dummy head. Move fast n+1 steps ahead, then move both until fast is None; slow.next is the node to delete.",
  "O(n)", "O(1)",
  """
  class Solution:
      def removeNthFromEnd(self, head, n):
          dummy = ListNode(0, head)
          slow = fast = dummy
          for _ in range(n + 1):
              fast = fast.next
          while fast:
              slow, fast = slow.next, fast.next
          slow.next = slow.next.next
          return dummy.next
  """,
  [(([1, 2, 3, 4, 5], 2), [1, 2, 3, 5]), (([1], 1), []), (([1, 2], 1), [1]), (([1, 2], 2), [2])],
  fn="removeNthFromEnd", args="head: Optional[ListNode], n: int", ret="Optional[ListNode]", argk=["list"], retk="list"),

P("reorder-list", "Reorder List", 143, "M",
  "Rearrange L0→L1→…→Ln into L0→Ln→L1→Ln-1→… in place.",
  """Reorder the list L0 → L1 → … → Ln-1 → Ln into L0 → Ln → L1 → Ln-1 → L2 → … in place (change links, not values).""",
  ["alternate from front and back", "in place"],
  "Three steps: find the middle (slow/fast), reverse the second half, then merge the two halves alternately.",
  "O(n)", "O(1)",
  """
  class Solution:
      def reorderList(self, head):
          slow = fast = head
          while fast and fast.next:
              slow, fast = slow.next, fast.next.next
          prev, cur = None, slow.next
          slow.next = None
          while cur:
              cur.next, prev, cur = prev, cur, cur.next
          a, b = head, prev
          while b:
              a.next, a = b, a.next
              b.next, b = a, b.next
  """,
  [(([1, 2, 3, 4],), [1, 4, 2, 3]), (([1, 2, 3, 4, 5],), [1, 5, 2, 4, 3]), (([1],), [1])],
  fn="reorderList", args="head: Optional[ListNode]", ret="None", argk=["list"], retk="inplace:0:list",
  trap=("two", "You can't index from both ends of a singly linked list: reverse the back half instead.")),

P("add-two-numbers", "Add Two Numbers", 2, "M",
  "Two numbers stored as reversed digit lists. Add them.",
  """Two non-negative integers are stored as linked lists with digits in reverse order (ones digit first). Return their sum as a linked list in the same format.""",
  ["digit-by-digit addition with carry", "build a new list"],
  "Walk both lists together, sum digits + carry, append sum % 10, carry = sum // 10. Continue while either list or carry remains.",
  "O(max(m, n))", "O(max(m, n))",
  """
  class Solution:
      def addTwoNumbers(self, l1, l2):
          dummy = tail = ListNode()
          carry = 0
          while l1 or l2 or carry:
              s = carry + (l1.val if l1 else 0) + (l2.val if l2 else 0)
              carry, d = divmod(s, 10)
              tail.next = ListNode(d)
              tail = tail.next
              l1 = l1.next if l1 else None
              l2 = l2.next if l2 else None
          return dummy.next
  """,
  [(([2, 4, 3], [5, 6, 4]), [7, 0, 8]), (([0], [0]), [0]), (([9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9]), [8, 9, 9, 9, 0, 0, 0, 1])],
  fn="addTwoNumbers", args="l1: Optional[ListNode], l2: Optional[ListNode]", ret="Optional[ListNode]",
  argk=["list", "list"], retk="list"),

P("palindrome-linked-list", "Palindrome Linked List", 234, "E",
  "Is a singly linked list a palindrome? O(1) extra space.",
  """Given the head of a singly linked list, return true if its values read the same forwards and backwards. Try O(n) time and O(1) space.""",
  ["palindrome", "O(1) space → reverse the second half"],
  "Find the middle with slow/fast, reverse the second half, then compare it against the first half.",
  "O(n)", "O(1)",
  """
  class Solution:
      def isPalindrome(self, head):
          slow = fast = head
          while fast and fast.next:
              slow, fast = slow.next, fast.next.next
          prev = None
          while slow:
              slow.next, prev, slow = prev, slow, slow.next
          a, b = head, prev
          while b:
              if a.val != b.val:
                  return False
              a, b = a.next, b.next
          return True
  """,
  [(([1, 2, 2, 1],), True), (([1, 2],), False), (([1],), True), (([1, 2, 1],), True)],
  fn="isPalindrome", args="head: Optional[ListNode]", ret="bool", argk=["list"],
  trap=("stack", "A stack/array copy is O(n) space; reversing half in place is O(1).")),

P("find-the-duplicate-number", "Find the Duplicate Number", 287, "M",
  "n+1 numbers in 1..n, one repeated. Find it without modifying the array, O(1) space.",
  """nums has n + 1 integers, each in [1, n]. Exactly one value is repeated (possibly many times). Return it without modifying nums and with O(1) extra space.""",
  ["values are valid indices → treat i → nums[i] as a linked list", "O(1) space, read-only"],
  "Following i → nums[i] forms a linked list with a cycle whose entrance is the duplicate. Floyd: meet inside, then reset one pointer to start; they meet at the entrance.",
  "O(n)", "O(1)",
  """
  class Solution:
      def findDuplicate(self, nums):
          slow = fast = 0
          while True:
              slow = nums[slow]
              fast = nums[nums[fast]]
              if slow == fast:
                  break
          slow = 0
          while slow != fast:
              slow, fast = nums[slow], nums[fast]
          return slow
  """,
  [(([1, 3, 4, 2, 2],), 2), (([3, 1, 3, 4, 2],), 3), (([3, 3, 3, 3, 3],), 3)],
  fn="findDuplicate", args="nums: List[int]", ret="int",
  trap=("hash", "A set finds it instantly but violates the O(1)-space rule.")),

P("reverse-nodes-in-k-group", "Reverse Nodes in k-Group", 25, "H",
  "Reverse the list in chunks of k; leave a short tail as is.",
  """Reverse the nodes of a linked list k at a time and return the new head. If the number of remaining nodes is less than k, leave them in their original order.""",
  ["reverse sublists", "reconnect group boundaries"],
  "For each group: check k nodes exist, reverse them with prev starting at the node after the group, then hook the previous group's tail to the new head.",
  "O(n)", "O(1)",
  """
  class Solution:
      def reverseKGroup(self, head, k):
          dummy = ListNode(0, head)
          group_prev = dummy
          while True:
              kth = group_prev
              for _ in range(k):
                  kth = kth.next
                  if not kth:
                      return dummy.next
              group_next = kth.next
              prev, cur = group_next, group_prev.next
              while cur is not group_next:
                  cur.next, prev, cur = prev, cur, cur.next
              first = group_prev.next
              group_prev.next = kth
              group_prev = first
  """,
  [(([1, 2, 3, 4, 5], 2), [2, 1, 4, 3, 5]), (([1, 2, 3, 4, 5], 3), [3, 2, 1, 4, 5]), (([1], 1), [1])],
  fn="reverseKGroup", args="head: Optional[ListNode], k: int", ret="Optional[ListNode]", argk=["list"], retk="list"),
]
