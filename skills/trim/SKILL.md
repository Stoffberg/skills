---
name: trim
description: Cut a diff or files down to what the behaviour needs, keeping behaviour identical. Use when the user says "trim", "simplify", "cut bloat" or "clean up this diff".
disable-model-invocation: true
---

# Trim

Make the targeted code smaller and easier to read. Behaviour stays exactly
the same: run the covering tests and checks before you start and again at the
end, and show both results.

## Scope

The target is the diff or files the user named; with none named, the current
branch's diff from its base. Touch nothing outside it.

## Rules

1. **Start from the critical path.** Trace the path the real input takes
   through the code. Cut what is not on it: speculative guards, error
   handling for states that cannot happen, dead branches, and options or
   configurability nobody asked for.
2. **Flatten control flow.** Guard clauses and early returns at the top.
   Replace nested `if`/`else` pyramids and nested ternaries so the main path
   reads straight down.
3. **Lower reader load.** Inline wrappers with one caller, pass-through
   adapters and premature abstractions. Shrink the scope of mutable state.
   Derive values instead of keeping copies in sync. Test: a fresh reader can
   answer "where does X come from and what changes it?" in under 30 seconds.
4. **Stay surgical.** Only the targeted code changes. Remove imports and
   helpers your cut orphaned. Before finishing, ask: would a senior engineer
   call what is left overcomplicated?

## Report

Lines before and after (`git diff --shortstat`), what you cut and why in a
few bullets, and the test and check results before and after.
