# Patternist

An offline-first DSA trainer for iPhone, built to train pattern recognition in
short sessions. It is a PWA: open it once in Safari, add it to the Home Screen,
and it works with no network at all, including running your Python solutions.

## Install on iPhone

1. Open **https://srikondapalli1.github.io/patternist/** in Safari.
2. Wait for the "Saved for offline use ✓" toast (about 15 MB, Python included).
3. Tap **Share → Add to Home Screen**.
4. Open it from the Home Screen icon. It now works in airplane mode.

## What's inside

- **Feed**: a vertical swipe feed of short cards. Each card must be answered
  before you swipe on. Card types:
  - pattern recognition ("which pattern?")
  - near-miss traps
  - complexity
  - key insight
  - Parsons (reorder the lines)
  - fill in the template line
  - spot the bug
  - generated trace drills (binary search mids, heap arrays, BFS order, and more)
  - speed rounds
  - boss cards

  Scheduling uses FSRS spaced repetition, so you see a card again just before
  you would forget it.
- **Code**: 164 problems across 22 patterns. You write the solution on your
  phone and it runs locally against the tests, with Python running in the
  browser via Pyodide. There is also a timed mock-interview mode.
- **Patterns**: a cheat sheet for each pattern (signals, template, gotchas,
  confusable patterns) with mastery rings.
- **Progress**: streaks, heatmap, recognition speed, settings, and
  backup/restore.

Progress lives only in this device's browser storage. Use **Progress →
Export backup** now and then.

## Editing content

Problems live in `content/p_*.py` and patterns in `content/patterns.py`. After
editing, run:

```
python3 tools/build.py
```

This runs every reference solution against its tests (the build fails on any
mismatch). It then writes `docs/data/content.json` and a new service worker
version, so installed copies pick up the update the next time they are online.

Problem statements are short paraphrases written for practice. LeetCode
numbers are given for reference only.

## Credits

Python runtime: [Pyodide](https://pyodide.org) (MPL-2.0), vendored in
`docs/pyodide/`.
