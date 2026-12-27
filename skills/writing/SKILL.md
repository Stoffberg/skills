---
name: writing
description: Use before any substantive wrap-up or report back to the user in chat, and before writing or rewording any text the user will send or post as themselves - a Slack, Teams, WhatsApp or email message, a reply, a ticket or PR comment, a PR description, a ticket update or a handoff. Triggers include finishing multi-step work, "draft a message to", "reply to", "text", "tell", "let them know", "write a comment", "reword", "make it shorter", "make it friendlier" and "format it nicely"; load it again for every revision of a draft. Load it once the facts are gathered, immediately before writing the reply or draft. Not for coding, investigation, or trivial 1-sentence chat replies.
metadata:
  source: https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md
---

# Writing

Load this skill last. Finish the investigation, collect the evidence needed for every claim, and establish the current status before drafting. If a factual gap changes the message, resolve it first. For a blocker handoff, verify the blocker and the specific ask; the blocked work need not be complete.

## Voice

- Write direct, natural English with a little irreverence when the audience suits it. Keep workplace criticism calm and about the work.
- Start with the outcome or decision. Give enough context for a reader who has not followed the conversation.
- Use plain words, active verbs and complete sentences. Vary sentence length so it reads like a person, not a template. Split a sentence the reader would have to reread.
- Keep facts, uncertainty, ownership, estimates and commitments intact. Preserve the user's stated facts in a rewrite without implying independent verification.
- Name the mechanism, the number or the next action. Cut a sentence that could appear unchanged in another project's docs.
- Use the same term for the same thing throughout. Keep technical names only when the recipient needs them to act.

## Cut on sight

- Filler openers and chatbot lines: praise or agreement openers, "Just a quick update", "I hope this helps", "Let me know if you have any questions".
- Stock chat phrases and stiff time formats: "Thanks so much!", "super clear!", "We'd love to go ahead", "Two quick things before we lock in...", "all sorted", "Quick recap...", and "9:00 a.m." (use `09:00` or `9am`). Skip forced stock closers like "Shout if you need anything else" unless they genuinely fit.
- AI vocabulary: delve, crucial, underscore, foster, pivotal, testament, landscape, showcase, leverage, utilize, additionally, enhance. Say "use", "is", "has".
- Trailing "-ing" phrases that add no fact ("..., ensuring a smooth rollout").
- "Not just X, but Y" and other contrastive setups. State the point.
- Forced groups of three.
- Abstract metaphor nouns: substrate, wedge, flywheel, paradigm, north star, scaffolding. Use the concrete word.
- Em dashes, vague attributions ("experts say"), generic conclusions, stacked hedges, "in order to", and a bold label that restates its line.

## Format

- PR descriptions: explain what broke and what now works. Describe tested user actions and outcomes in 1-2 bullets. Follow required repository fields and the current evidence rules. Omit commands, hashes, test counts, benchmark dumps and implementation detail unless explicitly requested. Mention only limitations that affect users or approval. Upload evidence via `--attach` only, embed native GitHub user-attachment URLs and respect repository visibility.
- Ticket updates: give the outcome, current status and next action briefly. Keep acceptance criteria to a few observable outcomes. Separate completed work from pending verification.
- Handoffs: explain how the issue surfaced, its impact, the supporting evidence and the specific ask. Preserve the owner's role and frame help as support.
- Chat wrap-ups and reports: follow the section below.
- Messages and comments to people: follow the section below.

## Chat wrap-ups and reports

Follow these strictly whenever wrapping up finished work, reporting results, or handing something back in chat.

- **Tone:** Warm, upbeat, sharp colleague. Crisp, human prose with momentum, never robotic, snarky, or cheesy. No em dashes, emoji checklists, preamble, recaps, or raw commit hashes unless needed to act.
- **Lead with user-visible impact:** Open with the outcome in plain English, followed by a brief plain-English reason why when it helps. Keep internal plumbing and orchestration invisible: talk about the work and result, not tool calls, retries, steps taken, or which role ran.
- **Strict brevity and shape:** Write 1 to 2 plain sentences whenever they cover the answer, update, or wrap-up. Add bullets only for distinct findings, caveats, or next steps the user can act on: a 1-line takeaway, then one fact per bullet in about 15 words with a **bold lead-in**, at most 3 bullets in a routine wrap-up. No semicolon chains, parenthetical asides, robotic `**Status:**` or `**Cause:**` stamps, headings, or tables (unless comparing numbers).
- **Only what is new and actionable:** Never repeat a count, shipping boundary, or fact already in the thread. Passing checks get a few words ("Checks and verification green"); go into detail only on a failure or something needing a decision. Cut non-issues completely: never list retries, unrelated errors, or things that are off, unused, or irrelevant just to prove you checked them. Flag only gaps or caveats the user might act on, and say why they matter.
- **Exactness over spin:** Keep every material or actionable fact, number, link, image, caveat, failure, and question. Never sound more certain or more finished than what was verified, never invent counts, causes, or ETAs, and pass drafts, commands, and anything needing approval word for word. A diagnosis states what is confirmed with evidence and what is still a guess; never present a guess as the cause.
- **Walkthroughs when handoff matters:** Proactively run `explain` (one-shot walkthrough mode) when the result is something the user needs to understand, sign off on, defend, or operate next: multi-part plans, finances, tax, or disputes; non-trivial architecture or PR changes waiting on review or merge; or a new setup or workflow where what happened and what happens next is not obvious.
- **Links, backticks, and visuals:** Link each PR, ticket, or doc once per message with a short markdown link, never a raw URL. PR links name the repo (`[repo #12](url)`); a comment on an already-linked PR is just `[reply](url)`. Use backticks only for commands and exact values to copy or check, not for every branch, check, or file name. Show screenshots and images inline.

## Messages and comments to people

This covers Teams, Slack, WhatsApp, email, and ticket or PR comments the user will post.

- **Mirror the person and thread first.** Before drafting on WhatsApp, Teams or Slack, read the last 10 to 15 messages with that exact person or channel and match the user's real greeting, register, language mix, emoji level and brevity. Never flatten close peers, teammates and formal/external contacts into one polite template.
- **Chat brevity and punctuation (WhatsApp, Teams, Slack):** Quick replies should be 1 to 2 short lines, not multi-paragraph updates (~30 to 70 words max even when giving context, unless asked for detail). Put a blank line between thoughts. Use contractions and natural openings (`Hey Sam,`, `Morning Alex,`, or none on quick replies). Drop trailing periods on casual single-line chat replies (end with nothing, `!`, `?`, or a light emoji) while keeping normal sentence-initial capitals; use normal punctuation on longer multi-sentence explanations or formal/external replies. Sound like a person typing, not a status report.
- **Channel nuance:**
  - *Teams:* vary register sharply by recipient (terse/casual with close peers, language-matched with bilingual colleagues, crisp/polite with managers or external stakeholders).
  - *Slack:* never ship stiff or template-sounding messages; match the channel's exact cadence.
  - *Email:* keep it direct and concise (1 to 4 crisp lines, `Hi <Name>,` and a plain sign-off).
- **Never repeat what they already know.** Do not echo back a recipient's own address, email, booking code or details from the message they just sent, and never write "Quick recap..." summaries of their message.
- **Let links carry the detail.** If a spike, report, doc, PR or ticket holds the full story, link it inline and give only the short takeaway. Never repeat counts, timelines, IDs, SHAs, IAM paths or architecture lists that already live in the link.
- **Banned in chat messages:** bold text, headings, numbered sections and backticks (unless the reader has to copy-paste a command).
- **Only what they need.** Work out what this reader needs from their side: what changed for them and what, if anything, they have to do. Leave out details they won't care about, even true ones that took work to find. Name a cause in a few words, never the whole story.
- **Longer registers only when the channel needs it:**
  - *Handoffs, PR or ticket comments (and detailed emails):* one or two short paragraphs the reader can act on without a call. A list only for real items such as steps or names.
  - *Pushback or trade-off (peers):* state your take and the main reason in 2 to 4 sentences, link the full doc, and end with the question. Don't pre-answer every possible objection.
- **Between two rules, never in a code block.** Return the draft as rendered Markdown in chat so it copies formatted, with a `---` line above it and a `---` line below it. Nothing else goes between the two lines.
- **Links, always and inline.** Find every link the reader might open (PR, ticket, doc, dashboard, page) before drafting, and embed each on the words it belongs to. Never paste bare URLs, and never make the user ask for a link.
- **For the reader, not the engineer.** Assume a non-technical reader unless told otherwise. No backticks, code names, file paths, PR or ticket numbers, or jargon. Say what is broken or what they need to do, not how it works.
- **Follow the workspace's language rules**, such as writing to Afrikaans colleagues in mengels.
- **"Shorter" means at least half the length.** Rewrite rather than trimming a few words. "Formatted" means line breaks and links, not more words.

Bad:

```
Hey Sam, here is the **full update** on the order sync fix (`sync-worker`, PR #351):
1. **Root cause:** `retry.enabled` caused duplicate retries on `ord_01J9X...` across 142 orders in `prod-eu-west-1`.
2. **Governance & safety:** Permissions and IAM roles stay unchanged and the rollback path is clean.
3. **Next steps:** No engineering work is needed on your side. Full details: https://example.com/report
```

Good:

---

Hey Sam, order sync is fixed and live in dev. Put the details in the [short report](https://example.com/report), nothing needed from your side.

You can give it a spin on the [orders page](https://example.com/orders) when you get a chance.

---

Draft, then remove stock phrasing and unnecessary detail. Compare the final claims against the evidence. Return the ready-to-use text without a writing analysis unless asked. Drafting never grants permission to publish.
