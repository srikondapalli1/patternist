#!/usr/bin/env python3
"""Build docs/data/content.json and docs/sw.js.

Every problem's reference solution is run against its test cases with the same
harness the app uses, so a wrong expected value or a broken solution fails the build.

    python3 tools/build.py
"""
import sys
sys.dont_write_bytecode = True
import glob
import hashlib
import importlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, os.path.join(ROOT, "content"))
sys.path.insert(0, os.path.join(DOCS, "py"))

import harness  # noqa: E402
from patterns import PATTERNS, CONFUSERS  # noqa: E402


def load_problems():
    pat_ids = {p["id"] for p in PATTERNS}
    problems = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "p_*.py"))):
        mod = importlib.import_module(os.path.basename(path)[:-3])
        for name, value in vars(mod).items():
            if name.isupper() and not name.startswith("_") and isinstance(value, list):
                pid = name.lower()
                assert pid in pat_ids, "unknown pattern list %s in %s" % (name, path)
                for p in value:
                    p["pat"] = pid
                    problems.append(p)
    return problems


def starter_for(p):
    if p.get("starter"):
        return p["starter"]
    args = (", " + p["args"]) if p["args"] else ""
    ret = (" -> " + p["ret"]) if p["ret"] else ""
    return "class Solution:\n    def %s(self%s)%s:\n        " % (p["fn"], args, ret)


def check(problems):
    errors = []
    ids = set()
    for p in problems:
        if p["id"] in ids:
            errors.append("duplicate id " + p["id"])
        ids.add(p["id"])
        if p["trap"] and p["trap"][0] not in CONFUSERS:
            errors.append("%s: unknown trap pattern %s" % (p["id"], p["trap"][0]))
        if p["trap"] and p["trap"][0] == p["pat"]:
            errors.append("%s: trap equals own pattern" % p["id"])
        meta = {k: p[k] for k in ("fn", "argk", "retk", "cmp", "design")}
        try:
            ns = harness.make_namespace(p["sol"])
        except Exception as e:  # noqa
            errors.append("%s: solution does not compile: %r" % (p["id"], e))
            continue
        for i, case in enumerate(p["tests"]):
            r = harness.run_case(ns, meta, case)
            if not r["ok"]:
                errors.append("%s test %d: expected %s got %s %s" % (
                    p["id"], i, json.dumps(case.get("out")), json.dumps(r["got"]), r["error"] or ""))
        if len(p["tests"]) < 2:
            errors.append("%s: needs at least 2 tests" % p["id"])
    for pat in PATTERNS:
        lines = [ln.strip() for ln in pat["template"].splitlines()]
        for kl in pat["keylines"]:
            if lines.count(kl["line"].strip()) != 1:
                errors.append("pattern %s: key line not found exactly once: %s" % (pat["id"], kl["line"]))
        if pat["id"] not in CONFUSERS:
            errors.append("pattern %s missing confusers" % pat["id"])
    return errors


def build():
    problems = load_problems()
    errors = check(problems)
    if errors:
        print("\n".join(errors))
        print("\nBUILD FAILED: %d problem(s)" % len(errors))
        sys.exit(1)

    out_problems = []
    for p in problems:
        q = dict(p)
        q["starter"] = starter_for(p)
        body_lines = [ln for ln in p["sol"].splitlines() if ln.strip()]
        q["parsons"] = 4 <= len(body_lines) <= 13
        out_problems.append(q)

    content = dict(patterns=PATTERNS, confusers=CONFUSERS, problems=out_problems)
    os.makedirs(os.path.join(DOCS, "data"), exist_ok=True)
    with open(os.path.join(DOCS, "data", "content.json"), "w") as f:
        json.dump(content, f, separators=(",", ":"))

    # Service worker with a precache list and a content hash as the version.
    files = []
    for dirpath, dirs, names in os.walk(DOCS):
        dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
        for n in names:
            if n.endswith(".pyc") or n.startswith(".") or n == "version.json":
                continue
            rel = os.path.relpath(os.path.join(dirpath, n), DOCS).replace(os.sep, "/")
            if rel in ("sw.js",) or rel.startswith(".") or rel.endswith(".map") or rel.endswith(".md"):
                continue
            files.append(rel)
    files.sort()
    h = hashlib.sha256()
    for rel in files:
        with open(os.path.join(DOCS, rel), "rb") as f:
            h.update(rel.encode())
            h.update(f.read())
    version = h.hexdigest()[:12]
    with open(os.path.join(ROOT, "tools", "sw.template.js")) as f:
        sw = f.read()
    sw = sw.replace("__VERSION__", version).replace("__FILES__", json.dumps(["./"] + files, indent=1))
    with open(os.path.join(DOCS, "sw.js"), "w") as f:
        f.write(sw)
    with open(os.path.join(DOCS, "version.json"), "w") as f:
        json.dump({"version": version}, f)

    counts = {}
    for p in problems:
        counts[p["pat"]] = counts.get(p["pat"], 0) + 1
    print("OK: %d problems across %d patterns, %d test cases, version %s" % (
        len(problems), len(counts), sum(len(p["tests"]) for p in problems), version))


if __name__ == "__main__":
    build()
