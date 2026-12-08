---
name: verify
description: Review a code change with the Verifier - one review, one fix pass, and only proven findings block. Runs automatically inside develop and before calling any code change done or filing/updating a PR; also when the user says "verify".
---

# Verify

Have the Verifier review your change once before a PR is filed or updated.
The goal is less code: fix what is proven wrong, cut what the intent does not
need, and list the rest for the user. Correct is not the same as needed.

## Budget

- One review, one fix pass. The Verifier then checks only the fixed findings
  and raises nothing new.
- One extra review only when the change touches auth, permissions, data loss
  or concurrency and a blocker is still open with evidence.
- Growth cap: fixes made in answer to the review may add at most 20% of the
  change's added lines, and never more than 100. Removals do not count.
- One reviewer. The Verifier starts no subagents.
- Keep a ledger: id, severity, outcome.

## Severities

- `blocker`: the intended behaviour is proven wrong. It needs evidence the
  Lead can run: a failing test, a command with its output, or a named check
  that is violated. "This could happen" cannot block.
- `remove`: code, tests, guards, options or abstractions the intent does not
  need. Apply these; they shrink the change.
- `later`: everything else. Rare cases, speculative performance, extra
  compatibility, defensive guards, hardening, anything outside the intent.
  Never fixed in this change; listed in the report.

Not reported at all: issues that existed before the change, style, anything
the linter, type checker or tests already catch, and cases that depend on
inputs or state the intent does not mention.

## 1. Scope

The change is the diff from its base to the working tree, untracked files
included. The base is the merge base with the PR's base branch, or with the
default branch when there is no PR. Use the same diff command throughout.

Do not stash, discard or include unrelated changes. Limit the review to this
change's paths; if they don't separate cleanly, stop and ask. State the
intent and what is out of scope in a sentence or two. Run the covering checks
first, and do not send code this change breaks.

Subtract before review: read the diff once and delete dead code, unused
guards, speculative options and leftovers the intent does not need. Re-run
the checks after.

Record the size: `git add -N` this change's untracked files, then
`git diff --shortstat <base>`. Its insertions are the baseline for the cap.
Write down the proof you already have: what you ran and what you observed.

## 2. Start the Verifier

Use the Verifier from the Roles table in `global/AGENTS.md`, unless the
user named a model, with a fresh delegate for the review and for the check.
If nothing can run the Verifier, report the blocker; do not substitute
another role's model.

Do not edit the scoped files while a review runs. A timeout, an error or no
reply is not approval: cancel it and restart with the ledger.

Brief (the delegate gets no history):

```
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path> Base: <sha> Intent: <intent> Out of scope: <scope> Checks: <results>
Evidence: <what was run> -> <what was observed>
See: git diff <base> [-- <paths>]; git status --short (read untracked).
First: does the evidence prove the intent? Then read the diff and
surrounding code for bugs, broken callers, mismatch with intent.
blocker = intent proven wrong. Attach a failing test, a command and its
output, or the named check violated, that I can run. No evidence, no blocker.
remove = code, tests, guards, options, abstractions the intent does not need.
later = rest: rare cases, perf, compat, guards, hardening, outside intent.
Do not report: pre-existing issues, style, what lint/types/tests catch,
inputs or state the intent does not mention.
Reply:
VERDICT: APPROVE or CHANGES
S1 [blocker|remove|later] <file>:<line> <claim>. Evidence: <how to run>. Fix: <suggestion> (stable ids)
```

## 3. Answer findings once

Check each finding and its severity yourself. Without runnable evidence it is
`later`, whatever label it came with.

- `blocker`: reproduce it first; if it does not reproduce, decline it with
  what you ran. Otherwise make the smallest fix. Prefer deleting or narrowing
  over a new lock, cache, helper or option. Add no tests unless the user
  asked.
- `remove`: apply it.
- `later`: do not fix it. Put it on the report's list.

Update the ledger and re-run the checks. Measure again with the same
`git diff --shortstat <base>`. If a real blocker cannot be fixed inside the
cap, stop and ask the user: the change probably needs splitting or a
different design. Do not agree just to end the review.

## 4. Check the fixes, then stop

If anything changed since the review, send the brief, the ledger (`fixed:` /
`declined:` with evidence) and the change since. Tell the Verifier: check
only the fixed ids, mark each `resolved` or `still open: <reason>`, and raise
nothing new.

Done: no blocker open and no concern of your own. Anything still open goes to
the user with both sides in two or three lines each.

Do not push during the review. Never mention the review, the Verifier or any
model in commits, PR descriptions or comments.

Report: model, findings fixed and declined with reasons, added lines before
the review and after it, the `later` list, and whether you pushed.
