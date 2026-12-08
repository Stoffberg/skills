---
name: explain
description: Explain how or why code, a system or a change works, starting from the smallest complete answer and tracing one real input along the critical path. Use when the user says "explain", "walk me through", "how does X work", "why is X like this", "help me understand" or "I don't get...", and for the zero-context PR walkthrough at the end of develop stop.
---

# Explain

## Rules

1. **Smallest complete answer first.** Two or three plain spoken sentences:
   what it is and what problem it solves here. Then trace one concrete user
   action or input along the critical path. Never dump a reference list of
   functions or constants.
2. **Trace, don't translate.** For tricky logic or a bug, follow a concrete
   input or state step by step: what value goes in, what each step does to
   it, what comes out. Never turn syntax into English line by line.
3. **Separate how from why.** How is the runtime code. Why comes from
   commits, PRs, tickets and trade-offs. Mark each claim as verified (with
   its file, commit or PR link) or inferred.
4. **Small pictures, in steps.** Draw only when a picture beats words, and
   only for three or more moving parts. Draw two or three small steps, each
   adding one piece: at most 6 boxes and 8 words per box. Never one large
   architecture poster. Use `viz` only when a rendered visual really helps;
   a small text diagram is usually enough.
5. **No theater.** No "TL;DR", "At its core", "Here's where it gets
   interesting", no quizzes, and no forced section headers.

## Modes

- **Conversation** (default): give the core layer and stop, so the user
  steers where to go deeper. Offer no menu of next topics.
- **One-shot walkthrough** (from `develop` stop mode, or when asked for a
  full walkthrough): the reader has no context and will not ask follow-ups.
  Cover, in this order and in prose: what broke or was needed; the critical
  path of the change, traced with one real input; what changed in each area;
  the proof; and what specifically deserves the reader's attention, such as
  a risky line, a judgment call or something untested. Link every file and
  PR.
