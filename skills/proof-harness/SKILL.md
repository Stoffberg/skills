---
name: proof-harness
description: Create or maintain a repo's proof harness - the instructions an agent follows to launch the app, drive its critical user flows and capture evidence. Use when the user says "proof harness", "create a proof harness" or "maintain the proof harness".
disable-model-invocation: true
---

# Proof harness

A proof harness lets the next agent prove a change in the real app without
working out from scratch how to run it. `develop` looks for one before it
improvises proof.

## Where it lives

Decide this first; it is the rule most likely to cause harm.

- **My own repos** (personal products and tools): commit it at
  `.agents/skills/verify-<app>/`.
- **Client repos**: nothing that mentions agents, AI or a model may enter
  their git history, commits or PRs. Store the harness outside git at
  `~/.local/share/verify-harnesses/<repo>/`, which every worktree of the repo
  shares. Plain Playwright or smoke scripts with no agent wording may still
  be committed as ordinary repo tests.

When unsure whose repo it is, check the remote's owner and the workspace's
AGENTS.md, and ask if it is still unclear.

## Create

1. **Interview the repo.** Read its README, AGENTS.md, package scripts,
   env examples, CI and recent PRs. Answer:
   - Surface: what the user touches (web app, CLI, API, desktop app).
   - Run: how to install, configure and start it locally, ports included.
   - Drive: how to act as the user (browser, HTTP calls, CLI, simulator).
   - Observe: where results show (UI, responses, logs, database rows).
   - Isolate: how to run without touching shared or production data, and
     how two worktrees run side by side.
2. **Write the harness:**
   - `SKILL.md` with sections Launch, Doctor (one command that says the app
     is ready, or what is missing), Drive, Evidence (what to capture and
     where it goes), Cleanup, and Helpers (scripts in the folder).
   - `features/README.md` listing the mapped flows.
   - `features/<flow>.md` for the 3 to 5 critical user flows only, the ones
     where the product is broken if they break. Each has Sub-features, How to
     get to it, Driving it, and Gotchas.
3. **Prove it once, end to end:** launch, run doctor, drive one mapped flow,
   capture its evidence, clean up, and confirm the evidence still exists
   after cleanup. Fix the harness until this passes unaided.

## Maintain

1. Run the harness as written: launch, doctor, and each mapped flow.
2. Where routes, commands, ports, env vars or flows drifted, update the
   harness to match the code. Add a newly critical flow; remove one that no
   longer exists.
3. Prove it again end to end, the same way as Create.

## Report

Where the harness lives, the flows it maps, and the end-to-end proof run:
what you ran and the evidence path. For an owned repo, commit it on a branch
and file it through the usual PR flow.
