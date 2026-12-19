---
name: advise
description: Get a second opinion from the Advisor on direction, design, security or quality. Use when the user asks for advice, a sanity check or a second opinion, and unasked (including inside develop) at an architectural fork, a security-sensitive choice, or when it is unclear we are building the right thing. Non-gating - it informs a decision and never blocks or scores a PR.
---

# Advise

Ask the Advisor a high-level question and bring back its view. It looks for
holes in quality, security or design, and says whether the direction is
right. It does not write or review the change line by line; that is `verify`.

## When

- The user asks for advice, a sanity check or a second opinion.
- Unasked, before building: two or more designs with different long-term
  costs, anything touching auth, permissions, secrets or data loss, or a
  premise you doubt ("should this exist at all?").

Skip it for choices the codebase already settles, and for small reversible
calls.

## How

1. Resolve the Advisor from the Roles table in `global/AGENTS.md` with
   `orchestrator_capabilities`, using high reasoning effort and default
   service tier (`serviceTier: "default"`, never fast mode). If it cannot
   run, say so; do not substitute another role's model.
2. Brief it as a peer with no history: the goal, the constraints, what
   exists today (paths it can read), the options you see and the one you
   lean towards, and the specific question. Ask it to name holes in quality,
   security and design, say whether the direction is right, say what it
   would do instead, and separate real architectural, security or
   code-quality flaws from low-probability edge cases so we do not
   over-engineer. Read-only: no edits, commits, comments or subagents.
3. Follow up in the same conversation when a trade-off or risk needs
   exploring. Stop when you can decide; you are not seeking its approval.
4. Weigh its answer against the code yourself. The Advisor is very
   comprehensive and surfaces edge cases alongside real risks: take what
   holds up for the real workflow, and decline speculative edge-case
   hardening with a reason.

## Boundaries

- Non-gating. No scores, no verdicts, no rounds until it is satisfied, and
  never a loop over a PR.
- The decision stays with the Lead, or with the user when it is theirs.
- Never mention the Advisor, the advice or any model in commits, PRs,
  tickets or messages.

## Report

Two to five lines: the question, the Advisor's main points, what you will do
because of them, and anything that needs the user's decision.
