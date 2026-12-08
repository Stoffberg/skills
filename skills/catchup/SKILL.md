---
name: catchup
description: Trigger this if the user says 'catchup' or 'catch up' as a command. A read-only, ranked briefing of what needs the user across the current workspace's mail, messages, calendar, tickets and PRs.
---

# Catch up

Read-only. This skill authorizes reading the current workspace's records,
including live and production records. It does not authorize sending
messages, changing tickets, editing code, merging, deploying, running
migrations, or changing records.

The Lead runs it directly. Hand a slice to a delegate only when a source has
no local cache or CLI, such as a closed desktop app that needs computer use.

## 1. Scope

1. Run `date '+%Y-%m-%dT%H:%M:%S%z %Z'` and `pwd`. Compute every age against
   this time.
2. Run `ws context --pretty`. Work only within that workspace. Read its
   AGENTS.md for identities, accounts and its source inventory. Never use
   another workspace's credentials, accounts or data to fill a gap.
3. The window is what the user stated, else since their last meaningful
   activity. An open obligation has no age cutoff.

## 2. Gather

Start with `ws catchup --json` and read its failures and gaps; it is a
starting inventory, not full coverage. Then read each source in the
inventory directly, read-only. When many sources need scanning, fan out
read-only subagents in parallel, one per source, each returning items with a
link or record reference and an absolute last-evidence time.

- Mail: the local Apple Mail store in `~/Library/Mail` (Envelope Index and
  message files). Verify the workspace identity first. Recent incoming,
  unanswered or flagged threads, and sent commitments.
- Messages: `~/Library/Messages/chat.db`. WhatsApp: its local sqlite store
  under `~/Library/Group Containers`. Copy a database before querying it.
- Calendar, Notes and Reminders: their local stores or CLIs. Past and
  upcoming meetings, deadlines and open reminders.
- Tickets and PRs: `ws` for Jira, GitHub, Azure Boards and the rest. Current
  sprint, assigned work, review requests, open PR comments, and recent merges
  linked to live work.
- Teams or Slack, when the workspace uses them: direct requests, mentions and
  commitments.

If macOS denies access to a store, or an identity can't be verified, record
the gap and ask; never silently skip mail or calendar.

## 3. Reconcile and rank

Trace each live item back to its origin and current handoff. Check for
mismatches: merged but ticket open, merged without a release, released
without a deploy, deployed without acceptance, an investigation without its
promised reply. For each item settle origin, verified state, owner, expected
next step and recommended next step, with a source link and the time of the
last evidence.

Rank explicit deadlines first, then where the user blocks someone or owes a
reply, then current sprint and release handoffs, then follow-ups waiting on
others. A handed-off external blocker is a scheduled follow-up, not an urgent
fix. Noise and recency are not importance.

## 4. Brief the user

- Lead with the recommendation: what takes priority and why, and what the
  user was busy with.
- One sentence of coverage: sources checked and records reviewed, as of the
  time from step 1.
- Ranked points, no tables. Bold short name, then origin and current state
  with a primary source link, then the next move. Name the expected step and
  your recommended step when they differ. Include owner, deadline and
  follow-up date when the evidence supports them.
- Absolute timestamps with the user's timezone, plus the age.
- Keep distinct: merged vs deployed vs verified, findings vs fix, workaround
  vs permanent fix, reported vs verified.
- A short list of other things to clear from the user's head. Label
  uncertain items as uncertain.
- Close with material coverage gaps and their effect on confidence, and any
  open questions for the user.
- State that no actions were taken. Wait for direction.
