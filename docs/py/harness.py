"""Test harness shared by the build script (CPython) and the in-app runner (Pyodide).

A problem's metadata says how to turn JSON test inputs into Python objects
(linked lists, trees, ...) and how to compare the result with the expected value.
"""
import copy
import io
import json
import math
import traceback
import contextlib

PRELUDE = """
from typing import *
import collections, heapq, bisect, math, functools, itertools, string, re, random, operator
from collections import defaultdict, Counter, deque, OrderedDict
from heapq import heappush, heappop, heapify, heappushpop, nlargest, nsmallest
from functools import lru_cache, cache, reduce
from itertools import accumulate, permutations, combinations, product
from math import inf
"""


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return "ListNode(%r)" % (self.val,)


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return "TreeNode(%r)" % (self.val,)


def to_linked(vals, pos=-1):
    dummy = ListNode()
    cur = dummy
    nodes = []
    for v in vals:
        cur.next = ListNode(v)
        cur = cur.next
        nodes.append(cur)
    if pos is not None and pos >= 0 and nodes:
        nodes[-1].next = nodes[pos]
    return dummy.next


def from_linked(node, limit=10000):
    out = []
    while node is not None and len(out) < limit:
        out.append(node.val)
        node = node.next
    if node is not None:
        raise ValueError("linked list looks like it has a cycle (over %d nodes)" % limit)
    return out


def to_tree(vals):
    # LeetCode level-order deserialization
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = [root]
    qi = 0
    i = 1
    while i < len(vals) and qi < len(q):
        node = q[qi]
        qi += 1
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root



def from_tree(root):
    if root is None:
        return []
    out = []
    q = [root]
    i = 0
    while i < len(q):
        node = q[i]
        i += 1
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        q.append(node.left)
        q.append(node.right)
        if len(q) > 100000:
            raise ValueError("tree too large (cycle?)")
    while out and out[-1] is None:
        out.pop()
    return out


def find_node(root, val):
    stack = [root]
    while stack:
        n = stack.pop()
        if n is None:
            continue
        if n.val == val:
            return n
        stack.append(n.left)
        stack.append(n.right)
    return None


def convert_args(raw_args, kinds):
    args = copy.deepcopy(raw_args)
    kinds = kinds or []
    out = list(args)
    for i, k in enumerate(kinds):
        if not k:
            continue
        if k == "list":
            out[i] = to_linked(args[i])
        elif k == "cyclelist":
            vals, pos = args[i]
            out[i] = to_linked(vals, pos)
        elif k == "lists":
            out[i] = [to_linked(v) for v in args[i]]
        elif k == "tree":
            out[i] = to_tree(args[i])
        elif k.startswith("node:"):
            src = int(k.split(":")[1])
            out[i] = find_node(out[src], args[i])
    return out


def convert_ret(value, kind, args):
    if not kind:
        return value
    if kind == "list":
        return from_linked(value)
    if kind == "tree":
        return from_tree(value)
    if kind == "nodeval":
        return None if value is None else value.val
    if kind.startswith("inplace:"):
        parts = kind.split(":")
        idx = int(parts[1])
        sub = parts[2] if len(parts) > 2 else ""
        target = args[idx]
        if sub == "list":
            return from_linked(target)
        if sub == "tree":
            return from_tree(target)
        return target
    if kind.startswith("prefix:"):
        # function returns k; compare the first k items of arg idx
        idx = int(kind.split(":")[1])
        return args[idx][:value]
    return value


def _key(x):
    return json.dumps(x, sort_keys=True)


def _norm(x):
    if isinstance(x, tuple):
        return [_norm(v) for v in x]
    if isinstance(x, list):
        return [_norm(v) for v in x]
    return x


def compare(got, expected, cmp, case_input=None):
    got = _norm(got)
    if cmp in (None, "", "exact"):
        return got == expected
    if cmp == "float":
        try:
            return abs(float(got) - float(expected)) < 1e-5
        except Exception:
            return False
    if cmp == "unordered":
        if not isinstance(got, list):
            return False
        return sorted(map(_key, got)) == sorted(map(_key, expected))
    if cmp == "nested":
        if not isinstance(got, list) or not all(isinstance(g, list) for g in got):
            return False
        a = sorted(_key(sorted(g, key=_key)) for g in got)
        b = sorted(_key(sorted(e, key=_key)) for e in expected)
        return a == b
    if cmp == "anyof":
        return any(got == e for e in expected)
    if cmp == "topo":
        # expected is [] when impossible, otherwise any valid ordering
        n, prereqs = case_input[0], case_input[1]
        if expected == []:
            return got == []
        if not isinstance(got, list) or sorted(got) != list(range(n)):
            return False
        pos = {c: i for i, c in enumerate(got)}
        return all(pos[b] < pos[a] for a, b in prereqs)
    if cmp == "kclosest":
        return compare(got, expected, "unordered")
    raise ValueError("unknown comparator " + str(cmp))


def _short(v, n=300):
    try:
        s = json.dumps(v)
    except Exception:
        s = repr(v)
    return s if len(s) <= n else s[: n - 3] + "..."


def run_case(ns, meta, case):
    """Run one test case. Returns a dict with ok/got/error/stdout."""
    buf = io.StringIO()
    res = {"ok": False, "got": None, "error": None, "stdout": ""}
    try:
        with contextlib.redirect_stdout(buf):
            if meta.get("design"):
                res_list = []
                ops, op_args = case["ops"], case["args"]
                cls = ns.get(ops[0])
                if cls is None:
                    raise NameError("class %s is not defined" % ops[0])
                obj = cls(*copy.deepcopy(op_args[0]))
                res_list.append(None)
                for op, a in zip(ops[1:], op_args[1:]):
                    r = getattr(obj, op)(*copy.deepcopy(a))
                    res_list.append(_norm(r))
                got = res_list
                exp = case["out"]
                if meta.get("cmp") == "float":
                    ok = len(got) == len(exp) and all(
                        (g is None and e is None) or (g is not None and e is not None and abs(g - e) < 1e-5)
                        for g, e in zip(got, exp)
                    )
                else:
                    ok = got == exp
            else:
                sol_cls = ns.get("Solution")
                if sol_cls is None:
                    raise NameError("class Solution is not defined")
                fn = getattr(sol_cls(), meta["fn"], None)
                if fn is None:
                    raise NameError("Solution has no method %s" % meta["fn"])
                args = convert_args(case["in"], meta.get("argk"))
                value = fn(*args)
                got = convert_ret(value, meta.get("retk"), args)
                ok = compare(got, case["out"], meta.get("cmp"), case["in"])
        res["ok"] = bool(ok)
        res["got"] = _norm(got)
    except Exception as e:  # noqa
        tb = traceback.format_exc().strip().splitlines()
        # Keep the user-relevant tail of the traceback
        tail = [ln for ln in tb if "harness.py" not in ln]
        res["error"] = "\n".join(tail[-6:]) or repr(e)
    out = buf.getvalue()
    res["stdout"] = out if len(out) < 4000 else out[:4000] + "\n... (output truncated)"
    return res


def make_namespace(code):
    ns = {"ListNode": ListNode, "TreeNode": TreeNode, "__name__": "__solution__"}
    exec(PRELUDE, ns)
    exec(compile(code, "solution.py", "exec"), ns)
    return ns


def run_all(code, meta_json, cases_json):
    """Entry point used by the app worker. Returns JSON string."""
    meta = json.loads(meta_json)
    cases = json.loads(cases_json)
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ns = make_namespace(code)
    except SyntaxError as e:
        msg = "SyntaxError: %s (line %s)" % (e.msg, e.lineno)
        if e.text:
            msg += "\n    " + e.text.rstrip()
        return json.dumps({"compileError": msg})
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        return json.dumps({"compileError": "\n".join(ln for ln in tb[-4:] if "harness.py" not in ln)})
    results = [run_case(ns, meta, c) for c in cases]
    return json.dumps({"results": results})
