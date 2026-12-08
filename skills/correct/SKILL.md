---
name: correct
description: Find the mistakes agents keep repeating in a repo and make each one impossible - architecture first, then a type or lint whose error names the fix, then a behavioural test, and prose rules last. Use when the user says "correct" or "ratchet", and unasked when the user corrects a mistake that happened before, or verify or develop surfaces a repeating anti-pattern.
metadata:
  source: https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md
---

# Correct

The user keeps correcting agents in this repo for the same mistakes. Change
the repo so the next agent can't make them.

Assume every contributor is an agent that sees only the files it opened,
copies the nearest example, and takes the shortest path that compiles. A
change that looks right from one file should be right for the whole repo.

## Find the mistake classes

Read recent commits, reverts, review comments, comments that explain
workarounds, and the repo's agent instruction files. Group the mistakes into
classes. A class counts once it has happened twice.

## Fix each class at the highest level that works

Try these in order and stop at the first that holds:

1. **Architecture.** Give each piece of state one owner and each task one
   supported way. Hide internals so the wrong import fails. Replace
   hand-synced lists with one source of truth. Delete legacy paths and dead
   code an agent would copy.
2. **Types, lint or a CI check.** Make the bad state impossible to write. If
   bad code still compiles, add a check whose error message names the exact
   file, type or function to use instead. If the pattern is already common,
   fail only on newly added violations.
3. **A behavioural test.** Test what the user sees, not mocked internals. Fix
   or delete any test that still passes when its behaviour breaks, or fails
   when only internals change.
4. **A prose rule** in the repo's instruction file, last, and only for
   judgment calls. Nothing fails when an agent skips it.

## Fix and prove

Fix the most frequent classes now, one commit each. Prove each new check
fails on a real past mistake: check out or reapply that mistake and show the
error. Run the same command locally and in CI. An exception goes on the
offending line with a reason and an expiry date, approved by the user.

## Keep the rule table

Keep a short table in the repo's instruction file pairing each rule with what
enforces it. When the user corrects you, fix the mistake and add the rule. If
the rule was already there and nothing enforces it, that is a repeat: fix it
at the highest level in the same change. Drop a prose rule once its mistake
is mechanically impossible.

## Report

Each class with its evidence, the level you picked, why a higher level didn't
work, and the command that proves the check fails on the past mistake.
