# Spike page

A spike is one page a team reads to agree a decision before anything is
built. Draw one when the user asks for a spike, a decision record, or
options laid out for review. Copy `assets/spike/` next to the spike's notes,
replace the data in `gen.py` (the sample content is made up) and run
`python3 gen.py`. It writes `spike.html` to preview and `artifact.html` to
publish, and prints duplicate ids, dead links and the word count.

Sections, in this order. Cut any that doesn't change or justify a decision,
or tell someone what to do:

1. **What this is.** A mono line with the ticket link. A heading that
   states the question as "How X does Y". Two or three sentences: what the
   thing is, what the spike settles, the answer, and what the reader must
   do. Then a tally: how many decisions and pieces of evidence, with their
   number ranges, and links to the records it continues.
2. **How it works.** One diagram per option, with the same parts in the
   same places, picked with a row of buttons. The recommended option comes
   first and is the only solid one. The takeaway follows the choice.
3. **Scores.** A table of options against needs. Each cell is a state dot
   and `good`, `partly` or `poor`; its reason and evidence numbers are in
   the tooltip. The recommended column is first and shaded. The last row
   counts each option's `good`.
4. **Decisions.** A list on the left, one pane on the right. A pane holds:
   the D-number and what it settles or changes, the name, the pick in one
   or two sentences, then `Problem`, `Turned down` (each rejected option in
   bold with why), `Limit` if there is one, `Proof` (links to the evidence)
   and `Needs` (the ticket or person it waits on).
5. **Proof.** One line saying what each state means and what was and
   wasn't touched. A grid of cells, one per piece: E-number, state dot and
   headline number, with planned checks in one dashed cell. Under it, one
   piece at a time, picked from a menu or stepped with Previous and Next.
   A piece is a block: title, takeaway, bars or the raw output, two to four
   sentences, and `Decisions that rest on it`.
6. **Changes.** The tickets that come out of it, in dependency order, in
   the same list and pane. A new ticket is a draft with `What`, `Why` and
   `Done when`. An existing one gets `What changes`, `Why` and
   `Acceptance criteria to add`. Points and owner are set big above them.

Rules:

- Write for a reader with no context. Say what the system and the ticket
  are. Define a term where it is first used, as a dotted-underlined word
  with the definition in its tooltip (`term()`). No glossary.
- Keep to about 600 words outside the panes. Detail lives in panes and
  tooltips. A wall of text gets rejected.
- No open questions. Settle each one with evidence, or write it as a
  decision or a named dependency under `Needs`. Questions of taste go to
  the user in chat, never on the page.
- Evidence states: green is confirmed, amber is confirmed with a limit,
  red failed, outlined is documented by a vendor, dashed is planned. Each
  piece says how it was got and what was not exercised.
- D and E numbers continue across a project's spikes. Add new ones at the
  end so no number shifts. Every decision cites its evidence, every piece
  lists the decisions that rest on it, and a piece nothing rests on is cut.
- Never say how the page was made: no sessions, threads, drafts,
  prototypes "from this morning" or reviewers.
- The left nav lists the sections under an Explore / Read all switch. Read
  all prints every pane in full, for searching and printing.
- Panes share one grid cell, so the page is as tall as the tallest and
  nothing moves on select. A link to a pane, from anywhere, selects it.
- On a spike page only, a block has a mono kicker above its heading and
  may have one gray line under the hairline saying how to read the
  drawing.
- A diagram too wide to read at 390 gets a second, tall drawing swapped in
  by a media query, not a sideways scroll.
- The page stands alone, so it sets its own black background.

Publish `artifact.html` as a new Artifact, or the folder with `site`. Never
publish over someone else's page, and ask before sharing it. Check it at
1200 and 390 wide first, in both Explore and Read all.
