from _lib import P

_T = ["tree"]

TREE = [
P("invert-binary-tree", "Invert Binary Tree", 226, "E",
  "Mirror a binary tree left-to-right.",
  """Given the root of a binary tree, swap every node's left and right children and return the root.""",
  ["same operation at every node", "recursive structure"],
  "Swap children at the node, then invert both subtrees (or the reverse order). Base case: None.",
  "O(n)", "O(h)",
  """
  class Solution:
      def invertTree(self, root):
          if root:
              root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
          return root
  """,
  [(([4, 2, 7, 1, 3, 6, 9],), [4, 7, 2, 9, 6, 3, 1]), (([2, 1, 3],), [2, 3, 1]), (([],), [])],
  fn="invertTree", args="root: Optional[TreeNode]", ret="Optional[TreeNode]", argk=_T, retk="tree"),

P("maximum-depth-of-binary-tree", "Maximum Depth of Binary Tree", 104, "E",
  "How many levels deep is this tree?",
  """Given the root of a binary tree, return its maximum depth: the number of nodes on the longest root-to-leaf path.""",
  ["node's answer = 1 + max(children's answers)"],
  "depth(node) = 0 if None else 1 + max(depth(left), depth(right)).",
  "O(n)", "O(h)",
  """
  class Solution:
      def maxDepth(self, root):
          if not root:
              return 0
          return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))
  """,
  [(([3, 9, 20, None, None, 15, 7],), 3), (([1, None, 2],), 2), (([],), 0)],
  fn="maxDepth", args="root: Optional[TreeNode]", ret="int", argk=_T),

P("diameter-of-binary-tree", "Diameter of Binary Tree", 543, "E",
  "Longest path (in edges) between any two nodes.",
  """Return the length (number of edges) of the longest path between any two nodes in a binary tree. The path may or may not pass through the root.""",
  ["path can bend through any node", "return one thing, track another"],
  "DFS returns height; at each node update best with leftHeight + rightHeight. Return 1 + max(left, right) upward.",
  "O(n)", "O(h)",
  """
  class Solution:
      def diameterOfBinaryTree(self, root):
          best = 0
          def height(node):
              nonlocal best
              if not node:
                  return 0
              l, r = height(node.left), height(node.right)
              best = max(best, l + r)
              return 1 + max(l, r)
          height(root)
          return best
  """,
  [(([1, 2, 3, 4, 5],), 3), (([1, 2],), 1), (([1],), 0)],
  fn="diameterOfBinaryTree", args="root: Optional[TreeNode]", ret="int", argk=_T,
  trap=("bfs", "Level order can't see paths that bend through a node; you need subtree heights.")),

P("balanced-binary-tree", "Balanced Binary Tree", 110, "E",
  "Do the two subtrees of every node differ in height by at most 1?",
  """Return true if the binary tree is height-balanced: for every node, the heights of its left and right subtrees differ by at most one.""",
  ["needs heights of both children at every node"],
  "Post-order DFS returning height, or -1 as an 'unbalanced' signal that propagates up. One pass, O(n).",
  "O(n)", "O(h)",
  """
  class Solution:
      def isBalanced(self, root):
          def h(node):
              if not node:
                  return 0
              l, r = h(node.left), h(node.right)
              if l < 0 or r < 0 or abs(l - r) > 1:
                  return -1
              return 1 + max(l, r)
          return h(root) >= 0
  """,
  [(([3, 9, 20, None, None, 15, 7],), True), (([1, 2, 2, 3, 3, None, None, 4, 4],), False), (([],), True)],
  fn="isBalanced", args="root: Optional[TreeNode]", ret="bool", argk=_T),

P("same-tree", "Same Tree", 100, "E",
  "Are two binary trees identical?",
  """Given the roots of two binary trees p and q, return true if they have the same structure and node values.""",
  ["compare two trees in lockstep"],
  "Both None → true; one None or values differ → false; else recurse on left pairs and right pairs.",
  "O(n)", "O(h)",
  """
  class Solution:
      def isSameTree(self, p, q):
          if not p or not q:
              return p is q
          return p.val == q.val and self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)
  """,
  [(([1, 2, 3], [1, 2, 3]), True), (([1, 2], [1, None, 2]), False), (([1, 2, 1], [1, 1, 2]), False)],
  fn="isSameTree", args="p: Optional[TreeNode], q: Optional[TreeNode]", ret="bool", argk=["tree", "tree"]),

P("subtree-of-another-tree", "Subtree of Another Tree", 572, "E",
  "Does a copy of tree B appear somewhere inside tree A?",
  """Given roots root and subRoot, return true if some node of root has a subtree identical to subRoot (same structure and values, all the way down).""",
  ["check 'same tree' at every node"],
  "For each node of root, test sameTree(node, subRoot). O(m·n) is fine; serialization + string search is the O(m+n) trick.",
  "O(m·n)", "O(h)",
  """
  class Solution:
      def isSubtree(self, root, subRoot):
          def same(a, b):
              if not a or not b:
                  return a is b
              return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)
          if not root:
              return False
          return same(root, subRoot) or self.isSubtree(root.left, subRoot) or self.isSubtree(root.right, subRoot)
  """,
  [(([3, 4, 5, 1, 2], [4, 1, 2]), True), (([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]), False)],
  fn="isSubtree", args="root: Optional[TreeNode], subRoot: Optional[TreeNode]", ret="bool", argk=["tree", "tree"]),

P("lowest-common-ancestor-of-a-binary-search-tree", "Lowest Common Ancestor of a BST", 235, "M",
  "In a BST, find the deepest node that has both p and q below it.",
  """Given a binary search tree and two of its nodes p and q, return their lowest common ancestor. (Tests pass p and q by value.)""",
  ["BST ordering tells you which side to go"],
  "Walk from the root: if both values are smaller go left, both larger go right; otherwise this node splits them, and it's the LCA.",
  "O(h)", "O(1)",
  """
  class Solution:
      def lowestCommonAncestor(self, root, p, q):
          node = root
          while node:
              if p.val < node.val and q.val < node.val:
                  node = node.left
              elif p.val > node.val and q.val > node.val:
                  node = node.right
              else:
                  return node
  """,
  [(([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8), 6), (([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4), 2), (([2, 1], 2, 1), 2)],
  fn="lowestCommonAncestor", args="root: TreeNode, p: TreeNode, q: TreeNode", ret="TreeNode",
  argk=["tree", "node:0", "node:0"], retk="nodeval"),

P("validate-binary-search-tree", "Validate Binary Search Tree", 98, "M",
  "Is this a valid BST (strictly smaller left, strictly larger right, all the way down)?",
  """Return true if the binary tree is a valid BST: every node's left subtree holds only smaller values, the right subtree only larger values, and both subtrees are BSTs.""",
  ["constraint comes from ALL ancestors, not just the parent"],
  "DFS passing (low, high) bounds: going left sets high = node.val, going right sets low = node.val. (Or check in-order is strictly increasing.)",
  "O(n)", "O(h)",
  """
  class Solution:
      def isValidBST(self, root):
          def ok(node, lo, hi):
              if not node:
                  return True
              if not (lo < node.val < hi):
                  return False
              return ok(node.left, lo, node.val) and ok(node.right, node.val, hi)
          return ok(root, float("-inf"), float("inf"))
  """,
  [(([2, 1, 3],), True), (([5, 1, 4, None, None, 3, 6],), False), (([5, 4, 6, None, None, 3, 7],), False), (([2, 2, 2],), False)],
  fn="isValidBST", args="root: Optional[TreeNode]", ret="bool", argk=_T),

P("kth-smallest-element-in-a-bst", "Kth Smallest Element in a BST", 230, "M",
  "k-th smallest value stored in a BST.",
  """Given the root of a BST and an integer k, return the k-th smallest value (1-indexed).""",
  ["BST in-order traversal is sorted"],
  "Iterative in-order traversal with a stack; the k-th node popped is the answer.",
  "O(h + k)", "O(h)",
  """
  class Solution:
      def kthSmallest(self, root, k):
          st, node = [], root
          while True:
              while node:
                  st.append(node)
                  node = node.left
              node = st.pop()
              k -= 1
              if k == 0:
                  return node.val
              node = node.right
  """,
  [(([3, 1, 4, None, 2], 1), 1), (([5, 3, 6, 2, 4, None, None, 1], 3), 3)],
  fn="kthSmallest", args="root: Optional[TreeNode], k: int", ret="int", argk=_T,
  trap=("heap", "A heap ignores the BST's ordering; in-order traversal already yields values sorted.")),

P("construct-binary-tree-from-preorder-and-inorder-traversal", "Construct Binary Tree from Preorder and Inorder", 105, "M",
  "Rebuild a tree from its preorder and inorder lists.",
  """Given the preorder and inorder traversals of a binary tree with unique values, construct and return the tree.""",
  ["preorder's first element is the root", "root splits inorder into left | right"],
  "Take the next preorder value as root; its index in inorder (via a hashmap) tells how many nodes go left. Recurse on index ranges.",
  "O(n)", "O(n)",
  """
  class Solution:
      def buildTree(self, preorder, inorder):
          idx = {v: i for i, v in enumerate(inorder)}
          it = iter(preorder)
          def build(lo, hi):
              if lo > hi:
                  return None
              root = TreeNode(next(it))
              mid = idx[root.val]
              root.left = build(lo, mid - 1)
              root.right = build(mid + 1, hi)
              return root
          return build(0, len(inorder) - 1)
  """,
  [(([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), [3, 9, 20, None, None, 15, 7]), (([-1], [-1]), [-1]),
   (([1, 2, 3], [3, 2, 1]), [1, 2, None, 3])],
  fn="buildTree", args="preorder: List[int], inorder: List[int]", ret="Optional[TreeNode]", retk="tree"),

P("binary-tree-maximum-path-sum", "Binary Tree Maximum Path Sum", 124, "H",
  "Max-sum path anywhere in a tree with negative values.",
  """A path is any sequence of connected nodes (each used at most once); it needn't pass through the root. Return the maximum path sum. Values can be negative.""",
  ["path bends through a node", "drop negative branches"],
  "gain(node) = node.val + max(0, gain(left), gain(right)). At each node update best with node.val + max(0,L) + max(0,R).",
  "O(n)", "O(h)",
  """
  class Solution:
      def maxPathSum(self, root):
          best = float("-inf")
          def gain(node):
              nonlocal best
              if not node:
                  return 0
              l = max(0, gain(node.left))
              r = max(0, gain(node.right))
              best = max(best, node.val + l + r)
              return node.val + max(l, r)
          gain(root)
          return best
  """,
  [(([1, 2, 3],), 6), (([-10, 9, 20, None, None, 15, 7],), 42), (([-3],), -3)],
  fn="maxPathSum", args="root: Optional[TreeNode]", ret="int", argk=_T,
  trap=("dp1", "There's no linear order to DP over; the 'DP' happens bottom-up on the tree via DFS.")),

P("path-sum", "Path Sum", 112, "E",
  "Is there a root-to-leaf path adding to a target?",
  """Given a binary tree and targetSum, return true if some root-to-leaf path's values add up to targetSum.""",
  ["root-to-leaf", "carry remaining sum downward"],
  "Subtract node.val going down; at a leaf, check the remainder is 0.",
  "O(n)", "O(h)",
  """
  class Solution:
      def hasPathSum(self, root, targetSum):
          if not root:
              return False
          targetSum -= root.val
          if not root.left and not root.right:
              return targetSum == 0
          return self.hasPathSum(root.left, targetSum) or self.hasPathSum(root.right, targetSum)
  """,
  [(([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], 22), True), (([1, 2, 3], 5), False), (([], 0), False)],
  fn="hasPathSum", args="root: Optional[TreeNode], targetSum: int", ret="bool", argk=_T),

P("lowest-common-ancestor-of-a-binary-tree", "Lowest Common Ancestor of a Binary Tree", 236, "M",
  "Deepest node that has both p and q as descendants (not a BST).",
  """Given a binary tree (no ordering) and two of its nodes p and q, return their lowest common ancestor. (Tests pass p and q by value.)""",
  ["no ordering → search both subtrees", "combine answers from children"],
  "DFS returns p/q if found, else None. If both children return something, this node is the LCA; otherwise pass up whichever is non-None.",
  "O(n)", "O(h)",
  """
  class Solution:
      def lowestCommonAncestor(self, root, p, q):
          if not root or root is p or root is q:
              return root
          l = self.lowestCommonAncestor(root.left, p, q)
          r = self.lowestCommonAncestor(root.right, p, q)
          if l and r:
              return root
          return l or r
  """,
  [(([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1), 3), (([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4), 5), (([1, 2], 1, 2), 1)],
  fn="lowestCommonAncestor", args="root: TreeNode, p: TreeNode, q: TreeNode", ret="TreeNode",
  argk=["tree", "node:0", "node:0"], retk="nodeval"),

P("count-good-nodes-in-binary-tree", "Count Good Nodes in Binary Tree", 1448, "M",
  "Count nodes that are ≥ every node on the path from the root to them.",
  """A node X is good if no node on the path from the root to X has a value greater than X. Return the number of good nodes.""",
  ["carry the max-so-far down the path"],
  "DFS passing the maximum seen on the path; node is good if val ≥ that max.",
  "O(n)", "O(h)",
  """
  class Solution:
      def goodNodes(self, root):
          def dfs(node, hi):
              if not node:
                  return 0
              good = 1 if node.val >= hi else 0
              hi = max(hi, node.val)
              return good + dfs(node.left, hi) + dfs(node.right, hi)
          return dfs(root, root.val)
  """,
  [(([3, 1, 4, 3, None, 1, 5],), 4), (([3, 3, None, 4, 2],), 3), (([1],), 1)],
  fn="goodNodes", args="root: TreeNode", ret="int", argk=_T),
]

BFS = [
P("binary-tree-level-order-traversal", "Binary Tree Level Order Traversal", 102, "M",
  "List a tree's values level by level.",
  """Given the root of a binary tree, return its values level by level, left to right (a list per level).""",
  ["'level by level'"],
  "Queue; for each level process exactly len(queue) nodes, collecting their values and enqueueing children.",
  "O(n)", "O(n)",
  """
  class Solution:
      def levelOrder(self, root):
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
          return res
  """,
  [(([3, 9, 20, None, None, 15, 7],), [[3], [9, 20], [15, 7]]), (([1],), [[1]]), (([],), [])],
  fn="levelOrder", args="root: Optional[TreeNode]", ret="List[List[int]]", argk=_T),

P("binary-tree-right-side-view", "Binary Tree Right Side View", 199, "M",
  "Standing on the right of the tree, which values do you see top to bottom?",
  """Given the root of a binary tree, return the values of the nodes visible from the right side, ordered from top to bottom.""",
  ["one answer per level: the last node"],
  "Level-order BFS; record the last node of each level.",
  "O(n)", "O(n)",
  """
  class Solution:
      def rightSideView(self, root):
          res, q = [], deque([root] if root else [])
          while q:
              for i in range(len(q)):
                  node = q.popleft()
                  if node.left:
                      q.append(node.left)
                  if node.right:
                      q.append(node.right)
              res.append(node.val)
          return res
  """,
  [(([1, 2, 3, None, 5, None, 4],), [1, 3, 4]), (([1, None, 3],), [1, 3]), (([],), []), (([1, 2],), [1, 2])],
  fn="rightSideView", args="root: Optional[TreeNode]", ret="List[int]", argk=_T,
  trap=("tree", "Just following right children misses left nodes that stick out deeper.")),

P("binary-tree-zigzag-level-order-traversal", "Binary Tree Zigzag Level Order Traversal", 103, "M",
  "Level order, but alternate left→right and right→left.",
  """Return the zigzag level order of a binary tree's values: first level left to right, next right to left, and so on.""",
  ["per level", "alternate direction"],
  "Normal BFS per level; reverse every other level's list before appending.",
  "O(n)", "O(n)",
  """
  class Solution:
      def zigzagLevelOrder(self, root):
          res, q = [], deque([root] if root else [])
          while q:
              level = []
              for _ in range(len(q)):
                  node = q.popleft()
                  level.append(node.val)
                  if node.left:
                      q.append(node.left)
                  if node.right:
                      q.append(node.right)
              res.append(level[::-1] if len(res) % 2 else level)
          return res
  """,
  [(([3, 9, 20, None, None, 15, 7],), [[3], [20, 9], [15, 7]]), (([1, 2, 3, 4, None, None, 5],), [[1], [3, 2], [4, 5]]), (([],), [])],
  fn="zigzagLevelOrder", args="root: Optional[TreeNode]", ret="List[List[int]]", argk=_T),

P("find-largest-value-in-each-tree-row", "Find Largest Value in Each Tree Row", 515, "M",
  "Max value on every row of a tree.",
  """Given the root of a binary tree, return an array of the largest value in each row (level).""",
  ["one answer per level"],
  "BFS level by level, tracking the max of each level.",
  "O(n)", "O(n)",
  """
  class Solution:
      def largestValues(self, root):
          res, q = [], deque([root] if root else [])
          while q:
              best = float("-inf")
              for _ in range(len(q)):
                  node = q.popleft()
                  best = max(best, node.val)
                  if node.left:
                      q.append(node.left)
                  if node.right:
                      q.append(node.right)
              res.append(best)
          return res
  """,
  [(([1, 3, 2, 5, 3, None, 9],), [1, 3, 9]), (([1, 2, 3],), [1, 3])],
  fn="largestValues", args="root: Optional[TreeNode]", ret="List[int]", argk=_T),

P("minimum-depth-of-binary-tree", "Minimum Depth of Binary Tree", 111, "E",
  "Shortest distance (in nodes) from the root to any leaf.",
  """Return the minimum depth of a binary tree: the number of nodes along the shortest path from the root down to the nearest leaf.""",
  ["NEAREST leaf → BFS stops at the first leaf"],
  "BFS by levels and return the depth of the first leaf you meet. It never explores deeper than needed.",
  "O(n)", "O(n)",
  """
  class Solution:
      def minDepth(self, root):
          if not root:
              return 0
          q = deque([(root, 1)])
          while q:
              node, d = q.popleft()
              if not node.left and not node.right:
                  return d
              if node.left:
                  q.append((node.left, d + 1))
              if node.right:
                  q.append((node.right, d + 1))
  """,
  [(([3, 9, 20, None, None, 15, 7],), 2), (([2, None, 3, None, 4, None, 5, None, 6],), 5), (([],), 0)],
  fn="minDepth", args="root: Optional[TreeNode]", ret="int", argk=_T,
  trap=("tree", "Naive 1 + min(left, right) is wrong when one child is missing: a missing child isn't a leaf.")),
]
