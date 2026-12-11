<div align="center">

<img src="docs/icon.png" width="72" height="72" alt="skills">

# skills

**Take a ticket to a merged pull request with nobody watching.**

[![Runs in T3 Code](https://img.shields.io/badge/runs%20in-T3%20Code-111)](https://t3.codes)
[![Builds with Antigravity](https://img.shields.io/badge/builds%20with-Antigravity-111)](#requirements)
[![Reviews with Claude Code](https://img.shields.io/badge/reviews%20with-Claude%20Code-111?logo=claude&logoColor=white)](#roles)
[![macOS and Linux](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-111)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-111)](./LICENSE)

[Requirements](#requirements) · [Roles](#roles) · [Skills](#skills) · [How it works](#how-it-works) · [Install](#install)

</div>

---

Say `develop` with a ticket link and walk away. The Lead makes the smallest change, proves it in the real workflow, has the Verifier review it for correctness and code quality, opens the PR, babysits the checks and merges. You come back to a report. Skills name these roles; the [Roles](global/AGENTS.md#roles) section maps each to a model.

```text
> develop https://github.com/org/repo/issues/350

https://github.com/org/repo/pull/351  merged (4f2a91c)

Changed   Order sync no longer retries a payment that already went through
Proof     Reproduced the double charge on main, then watched the same checkout pass
Review    verify: 1 blocker fixed, 1 guard removed, 2 later
```

This is my live setup: the skills, global instructions and scripts I run my agents with.

## Requirements

- **T3 Code.** It is important to run this in [T3 Code](https://t3.codes). The skills start reviewers and wait on pull requests through T3's tools.
- **Access to every model in the [Roles](global/AGENTS.md#roles) section.** The Lead builds, the Verifier reviews. No role's model is swapped for another role's.
- **macOS or Linux**, with `gh`, `jq` and `python3`.

`ws` appears in a few skills and is not included. It is a private wrapper that picks the right account for the folder I am in. Plain `gh` and `git` do the same job with one account.

## Roles

Skills name a role, never a model. [`global/AGENTS.md`](global/AGENTS.md#roles) maps each role to a model.

| Role | Does |
| --- | --- |
| Lead | The agent you talk to. Scopes, builds, proves, runs `verify`, files and merges |
| Advisor | Second opinions on direction, design and security. Never writes the change |
| Verifier | Reviews a change it did not build for correctness and code quality |

## Skills

| Say this | Skill | What happens |
| --- | --- | --- |
| `develop` and a ticket | [develop](skills/develop/SKILL.md) | The work goes to a merged PR. `develop stop` stops at the merge and walks you through the PR |
| `verify` | [verify](skills/verify/SKILL.md) | One Verifier review for correctness and code quality, one fix pass; proven bugs block and quality flaws get fixed. Runs on every code change |
| `advise` | [advise](skills/advise/SKILL.md) | The Advisor checks the direction. Never gates anything |
| `correct` | [correct](skills/correct/SKILL.md) | Makes a repeated mistake impossible: architecture, then types or lint, then tests, then a rule |
| `proof harness` | [proof-harness](skills/proof-harness/SKILL.md) | Writes or refreshes a repo's guide to launching, driving and proving the app |
| `trim` | [trim](skills/trim/SKILL.md) | Cuts a diff to what the behaviour needs, behaviour unchanged |
| `explain` | [explain](skills/explain/SKILL.md) | Calibrates to your gaps and goal, then teaches with real annotated screenshots |
| `viz` | [viz](skills/viz/SKILL.md) | A chart, PR map, diagram or spike page in black, gray and white |
| `draft a message to` | [writing](skills/writing/SKILL.md) | Plain text in the right register, waiting for your approval |
| `catchup` | [catchup](skills/catchup/SKILL.md) | A ranked, read-only briefing of what needs you |
| `keep`, `site`, `beam`, `hook`, `reach` | [tools](skills/tools/SKILL.md) | Teaches an agent my tools of the same names |

`develop`, `verify`, `advise` and `catchup` need T3 Code and the role models. The Lead runs `verify` inside `develop` and may start `advise` and `correct` on its own when the work calls for it.

## pr-wait

[`bin/pr-wait`](bin/pr-wait) waits until a pull request changes in a way you asked about, then prints what changed. It covers the pull requests T3 can't read, such as Azure DevOps.

```console
$ pr-wait https://github.com/org/repo/pull/351 --on checks-done
CHANGED https://github.com/org/repo/pull/351
was: check CI / test: IN_PROGRESS
now: check CI / test: SUCCESS
```

`pr-wait --help` lists the events. It calls `ws gh` and `ws az`; swap those for `gh` and `az`.

## Hooks

Rules a script can check live in [`hooks/`](hooks), not in the instructions. For Claude Code, in [`hooks/claude/`](hooks/claude):

| Hook | Runs before | Does |
| --- | --- | --- |
| [check-pr-watch.sh](hooks/claude/check-pr-watch.sh) | `watch_pull_request` | Sends PRs T3 cannot read to `pr-wait` |
| [refuse-bulk-delete.sh](hooks/claude/refuse-bulk-delete.sh) | `Bash` | Refuses deleting branches, tags or worktrees by pattern or loop |
| [wait-for-room.sh](hooks/claude/wait-for-room.sh) | `Bash` | Holds an install, build or test run until a shared Linux machine has room |

[`hooks/codex/enforce_long_wait.py`](hooks/codex/enforce_long_wait.py) turns Codex's short polling waits into one long wait.

Wire the Claude Code ones in `~/.claude/settings.json`:

```json
"PreToolUse": [
  { "matcher": "mcp__t3-code__watch_pull_request", "hooks": [{ "type": "command", "command": "~/skills/hooks/claude/check-pr-watch.sh" }] },
  { "matcher": "Bash", "hooks": [
    { "type": "command", "command": "~/skills/hooks/claude/refuse-bulk-delete.sh" },
    { "type": "command", "command": "~/skills/hooks/claude/wait-for-room.sh", "timeout": 600 }
  ] }
]
```

## How it works

<img src="docs/how-a-change-lands.png" alt="You say develop and leave. The Lead scopes, builds, proves, reviews, files, babysits and merges. Through T3 Code, the Advisor is optional on forks or risk, the Verifier reviews bugs and code quality, and a watcher wakes the Lead when the pull request changes. You come back to a report." width="100%">

The Lead works in a T3 Code thread. T3 starts the Verifier and wakes the thread when the PR changes, so nothing polls. [`global/AGENTS.md`](global/AGENTS.md) is the one file every agent reads on every thread, and its [Roles](global/AGENTS.md#roles) section names the model behind each role.

## Install

Each skill is a folder under `skills/` with a `SKILL.md`. [`sync.sh`](sync.sh) copies them, and `global/AGENTS.md`, into every agent on the machine:

```sh
git clone https://github.com/Stoffberg/skills ~/skills
~/skills/sync.sh --dry-run
~/skills/sync.sh
```

It copies `global/AGENTS.md` to `CLAUDE.md` in every `~/.claude` and `~/.claude_*` profile, and to `AGENTS.md` in `~/.gemini`, `~/.codex`, and each T3 Antigravity provider directory when they exist. Each skill is copied into those profiles' `skills/` folders, `~/.gemini/config/skills`, and each T3 Antigravity provider's `config/skills/`. It tracks managed copies under `~/.local/state/skills-sync/managed`, removes managed skills that no longer exist in this repo, and leaves unrelated skills and local files alone. Run it again after every pull; a second run changes nothing.

## License

[MIT](./LICENSE) © Dirk Beukes. Use anything here.

`writing` and `correct` started from the unslop and correct skills in [cursor/plugins](https://github.com/cursor/plugins).
