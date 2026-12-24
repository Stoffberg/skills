---
name: verify
description: Review a code change with the Verifier for correctness and code quality - one review, one fix pass; proven bugs block and structural code-quality flaws get fixed. Runs automatically inside develop and before calling any code change done or filing/updating a PR; also when the user says "verify".
---

# Verify

Have the Verifier review your change once for correctness and code quality
before a PR is filed or updated. One review, one fix pass: fix proven bugs and
structural code-quality flaws, cut what the intent does not need, and list the
rest for the user. Correct is not the same as needed.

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

- `blocker`: the intended behaviour is proven wrong, or the change breaks a
  release rule in the workspace's or repo's instruction file, such as a new
  user-facing feature with no feature flag. It needs evidence the
  Lead can run: a failing test, a command with its output, or a named check
  that is violated. "This could happen" cannot block. Low-probability or
  contrived edge cases outside the real workflow are not blockers even if
  technically reproducible; classify those as `later`.
- `quality`: a structural code-quality flaw in the diff: tangled control flow,
  unclear naming, leaky or premature abstraction, or a mismatch with the
  codebase's patterns. Needs a concrete fix or rewrite (no failing test
  required). Not formatting or style nits the linter catches.
- `remove`: code, tests, guards, options or abstractions the intent does not
  need. Apply these; they shrink the change. Never a feature flag or release
  gate that an instruction file requires.
- `later`: everything else. Low-probability or contrived edge cases, rare
  cases, speculative performance, extra compatibility, defensive guards,
  hardening, anything outside the intent. Never fixed in this change; listed
  in the report.

Not reported at all: issues that existed before the change, formatting or style
nits, anything the linter, type checker or tests already catch, and cases that
depend on inputs or state the intent does not mention.

## 1. Scope

The change is the diff from its base to the working tree, untracked files
included. The base is the merge base with the PR's base branch, or with the
default branch when there is no PR. Use the same diff command throughout.

Do not stash, discard or include unrelated changes. Limit the review to this
change's paths; if they don't separate cleanly, stop and ask. State the
intent and what is out of scope in a sentence or two. For a user-facing
change, also state who will see it once released, what limits that, and the
release rule it has to follow. Run the covering checks
first, and do not send code this change breaks.

Subtract before review: read the diff once and delete dead code, unused
guards, speculative options and leftovers the intent does not need. Re-run
the checks after.

Record the size: `git add -N` this change's untracked files, then
`git diff --shortstat <base>`. Its insertions are the baseline for the cap.
Write down the proof you already have: what you ran and what you observed.

## 2. Start the Verifier

Use the Verifier from the Roles section of the global instructions, unless the
user named a model, with a fresh delegate for the review and for the check.
Pass the exact options from the Roles table (high effort, never fast mode).
If nothing can run the Verifier, report the blocker; do not substitute
another role's model.

Do not edit the scoped files while a review runs. A timeout, an error or no
reply is not approval: cancel it and restart with the ledger.

Brief (the delegate gets no history):

```
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path> Base: <sha> Intent: <intent> Out of scope: <scope> Checks: <results>
Evidence: <what was run> -> <what was observed>
Audience: <who sees it once released, the flag or gate, the release rule and its file; "not user-facing" if so>
See: git diff <base> [-- <paths>]; git status --short (read untracked).
First: does the evidence prove the intent, and does the diff limit the
audience the way the release rule requires? Then read the diff and
surrounding code for bugs, broken callers, mismatch with intent, and
structural code quality (readability, control flow, naming, codebase fit).
Separate proven defects in the intended workflow and real structural
code-quality flaws from low-probability or defensive edge cases (always mark
edge cases `later`, never `blocker`).
blocker = intent proven wrong in the real workflow. Attach a failing test, a command and its
output, or the named check violated, that I can run. No evidence, no blocker.
A broken release rule is also a blocker: quote the rule and the ungated line.
quality = structural code-quality flaw (control flow, naming, abstraction, codebase fit). Attach a concrete fix; no failing test needed.
remove = code, tests, guards, options, abstractions the intent does not need.
later = rest: low-probability or contrived edge cases, rare cases, perf, compat, guards, hardening, outside intent.
Do not report: pre-existing issues, formatting or style nits, what
lint/types/tests catch, inputs or state the intent does not mention.
Reply:
VERDICT: APPROVE or CHANGES
S1 [blocker|quality|remove|later] <file>:<line> <claim>. Evidence: <how to run or concrete fix>. Fix: <suggestion> (stable ids)
```

## 3. Answer findings once

Not every recommended fix should be implemented. Fix proven bugs
in the intended path and clear structural code-quality flaws, and decline
low-probability or defensive edge cases to the `later` list rather than
hardening for them.

Check each finding and its severity yourself. A `blocker` without runnable
evidence is `later`.

- `blocker`: reproduce it first; if it does not reproduce, decline it with
  what you ran. Otherwise make the smallest fix. Prefer deleting or narrowing
  over a new lock, cache, helper or option. Add no tests unless the user
  asked.
- `quality`: apply the cleanup when it clearly improves readability or
  codebase fit inside the growth cap; decline with a reason if it is a style
  preference or out of scope.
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
