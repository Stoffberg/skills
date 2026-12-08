---
name: writing
description: Use before writing or rewording any text the user will send or post as themselves - a Slack, Teams, WhatsApp or email message, a reply, a ticket or PR comment, a PR description, a ticket update or a handoff. Triggers include "draft a message to", "reply to", "text", "tell", "let them know", "write a comment", "reword", "make it shorter", "make it friendlier" and "format it nicely"; load it again for every revision of a draft. Load it once the facts the text depends on are gathered, immediately before presenting the wording. Not for coding, investigation or your own replies in chat.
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
- Messages and comments to people: follow the section below.

## Messages and comments to people

This covers Teams, Slack, WhatsApp, email, and ticket or PR comments the user will post.

- **Only what they need.** Work out what this reader needs from their side: what changed for them and what, if anything, they have to do. Leave out details they won't care about, even true ones that took work to find. Name a cause in a few words, never the whole story.
- **Pick the register for the moment:**
  - *Quick ping* (Slack, Teams, WhatsApp): a line or two, like the user typing. A greeting or a light touch of warmth is fine when it fits the relationship.
  - *Async context* (email, handoffs, PR or ticket comments): a short paragraph or two the reader can act on without a call. A list only for real items such as steps or names.
  - *Pushback or trade-off* (peers): say what you think and why, name the cost of each option, and end with the question or the ask.
- **Between two rules, never in a code block.** Return the draft as rendered Markdown in chat so it copies formatted, with a `---` line above it and a `---` line below it. Nothing else goes between the two lines.
- **Links, always and inline.** Find every link the reader might open (PR, ticket, doc, dashboard, page) before drafting, and embed each on the words it belongs to. Never paste bare URLs, and never make the user ask for a link.
- **For the reader, not the engineer.** Assume a non-technical reader unless told otherwise. No backticks, code names, file paths, PR or ticket numbers, or jargon. Say what is broken or what they need to do, not how it works.
- **Follow the workspace's language rules**, such as writing to Afrikaans colleagues in mengels.
- **"Shorter" means at least half the length.** Rewrite rather than trimming a few words. "Formatted" means line breaks and links, not more words.

Bad:

```
Hi Sam, hope you're well! Just a quick update: I fixed the issue in `sync-worker` (PR #351) where the `retry.enabled` flag caused retries. No engineering work is needed on your side. The PR is here: https://github.com/org/repo/pull/351
```

Good:

---

Hey Sam, the order sync is fixed and live in dev. You can try it on the [orders page](https://example.com/orders).

---

Draft, then remove stock phrasing and unnecessary detail. Compare the final claims against the evidence. Return the ready-to-use text without a writing analysis unless asked. Drafting never grants permission to publish.
