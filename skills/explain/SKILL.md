---
name: explain
description: Explain how or why code, a system, a spike or a change works by finding the reader's actual gaps and goal with tiered questions first, teaching from the lowest missing layer up in plain words, and walking one real example through live annotated screenshots in numbered chat sections. Use when the user says "explain", "walk me through", "how does X work", "why is X like this", "help me understand" or "I don't get...", and for the zero-context PR walkthrough at the end of develop stop.
---

# Explain

## 1. Calibrate first

Read the subject (ticket, spike, PR, thread or code) before asking anything so
your questions name the real layers and concepts, never generic boilerplate.

Skip calibration for one-shot walkthroughs (`develop` stop mode, or an explicit
"full walkthrough"), tiny single-concept questions, or when the user already
stated their context and goal.

- **Tier 1 (one short turn; use your question UI if available):**
  1. **What do you need this for?**
     - Just understand how it works
     - Review or sign off on it
     - Explain or defend it to others
     - Change or debug it
  2. **Which parts of this are you already solid on?** (multi-select naming
     this topic's actual layers, e.g. domain/business rules, product and
     screens, system and data, what this ticket or change asks for, plus "None
     of it, start from zero". Never ask a vague "none / partial / high" rating.)
- **Tier 2 (conditional, at most one short follow-up):**
  Skip if Tier 1 is "None of it, start from zero" (teach every layer) or
  everything except the specific change (jump straight to the delta). Otherwise
  pull the 3 to 5 load-bearing concepts, acronyms or screens from the gap and
  borderline layers and ask one multi-select: **"Which of these could you
  already explain to someone else?"** Teach everything left unchecked from
  scratch.

## 2. Teach from the lowest gap up

Keep **what they know** separate from **what they need it for**. Needing to
review or defend a decision never skips teaching the missing foundation first.

Start at the lowest missing layer and build upward in order, introducing
internal terms only where they first appear and anchoring each to plain words:

1. **Domain / real-world setup:** The actual person, request or system event at
   hand in plain English with zero internal jargon.
2. **Product and screens:** What the user or operator actually sees and clicks,
   walked through with annotated screenshots.
3. **System and data:** Where the data lives, which service does what, and what
   breaks or changes as that real input moves through.

Once the missing foundation is solid, land on their goal:

- **Just understand:** Stop once the mental model clicks; let the user steer
  where to go deeper.
- **Review or sign off:** What changed or is proposed, what is verified vs
  still open, and the specific judgment calls or risks that need their eyes.
- **Explain or defend to others:** Plain-English framing they can say out loud,
  each fork considered with verified numbers and why this option won, plus
  likely pushback and how to answer it.
- **Change or debug:** Trace that same real input all the way to the exact
  files, schemas, state transitions and edit points.

**When they interrupt with "what is X?" (or say they are lost):** Assume they
stopped reading right where X first appeared. Do not drop a one-line glossary
note or restart from the beginning:

1. Explain X from baseline in plain words (assume zero knowledge of X or
   neighboring jargon).
2. Show how X fits into this exact system.
3. Continue the walkthrough from that exact point onward so the rest of the flow
   makes sense with X in place.

## 3. Annotated screenshots and numbered sections in chat

Whenever the subject touches a real UI, portal, admin tool, design or uploaded
screen you can capture (dev, uat, local or Figma), capture or annotate **real
screenshots** of one concrete example moving through the workflow instead of
drawing one abstract diagram or standalone HTML visual.

- **Annotate each screenshot cleanly:** Draw 1 to 4 numbered, color-coded boxes
  around the exact fields that matter, with short high-contrast label pills
  next to them (e.g. blue for context, amber for caveat or mismatch, red for
  broken or missing, green for working or target). Inspect every rendered PNG
  before posting so boxes align and labels never cover key text.
- **Walk through them inline in numbered chat sections:** One sequential
  section per screen (`**1. What the user sees**`, `**2. Behind the scenes**`,
  `**3. Where they collide**`), embedding each annotated image directly in
  chat. Put 2 to 4 tight lines (or short bullets keyed to **Box 1**, **Box 2**,
  **Box 3**) under each image tying what is on screen to the concept, bug or
  ticket. Close with a 2-sentence synthesis connecting the screens together.
- **When there is no UI:** Keep the same numbered progressive-section rhythm in
  chat using real minimal payloads, logs or diffs. Use `viz` only when a data
  chart or interactive visual genuinely beats screenshots or prose.

## 4. Core rules

- **Stay in the real scenario. No toy analogies.** Never invent unrelated
  scenarios ("imagine you run a cookie shop", "think of it like a post office")
  to dumb something down. Explain the actual thing at hand in plain, direct
  words.
- **Trace, don't translate.** Follow one concrete input or state step by step:
  what goes in, what each step does to it, what comes out. Never dump a
  reference list of functions or turn syntax into English line by line.
- **Separate how from why.** How is the runtime code. Why comes from commits,
  PRs, tickets and trade-offs. Mark each claim as verified (with its file,
  commit, PR or live check) or inferred.
- **No theater.** No "TL;DR", "At its core", "Here's where it gets
  interesting", no school quizzes, and no unsolicited menus of next topics.

## 5. One-shot walkthrough

For `develop` stop mode, or when asked for a full zero-context walkthrough with
no follow-ups: skip calibration questions and cover, in order: what broke or
was needed; the critical path traced with one real input (using annotated
screenshots inline when UI changes are involved); what changed in each area;
the proof; and what specifically deserves the reader's attention, such as a
risky line, a judgment call or something untested. Link every file and PR.
