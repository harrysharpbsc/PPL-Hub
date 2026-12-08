# Backlog

This is the roadmap and the inbox: ideas and unfinished work, kept so they are not lost between sessions.
- **Now / Next / Later** is the agreed order (Harry, 1 Dec 2026). Work from the top of "Now".
- When an item ships, remove it and mention it in `SESSION_LOG.md`. Each item says who raised it.
- The `ppl-ship` skill updates this file at the end of a session; the SessionStart hook prints "Now".

## Now
- **Harry reviews the 40 lessons** (7 Dec 2026, PR #22). Every topic has a lesson now; Today's reading returns once all are done.

## Next
- **Note facts flagged by the reading check (4 Dec):** 21 provisionally wrong and ~53 possibly wrong bullets in Air Law notes 01–16 and Skyway Code 29–30 (`docs-dev/READING_CHECK.md`). Harry rules on each; fix via `ppl-content-review` plus `errata.json`. Needs legislation.gov.uk / CAA regulatory library reachable for a definitive check. (Reading check)
- **Fact-check the rest of the notes** (Today's reading days 15+: subjects 2–9, ~120 sections), same method. (Harry's plan, 4 Dec)
- **Give the ~50 print-only tests a real pass/fail** (`run.py` shows them as NO SIGNAL). Start with the ones in TESTING.md's "Anything" and "Layout" rows. (Harry, 2 Dec: later)
- **Radio facts flagged by the new lint:** 9 RT facts questions with the right option clearly the longest, 7 with a `why` under 40 characters (`python3 ../tests/t_content.py --all | grep radio-`). Fix through `ppl-content-review` (CAP 413 checks). (Lint, 2 Dec)
- **Recover 14 orphaned cards' progress?** Harry's Aviation Law "Article N?" cards (and a few others) were reworded on 28 Nov, so their progress no longer matches a card. The data is kept; a one-off old→new wording table, each pair confirmed by Harry, could restore it. (Found 1 Dec, waiting for Harry.)
- **Search** across notes, cards and questions. (Audit)
- **Per-subject mock exams** (question count, time, pass mark per CAA exam). **TBC — needs CAA source**: Harry will supply the CAA material; don't fill the figures from memory. (Audit / Harry)
- **Accessibility pass:** focus order, labels, contrast in light and dark. (Audit)
- **Syllabus topic lists** per subject in `SYLLABUS.md`. **TBC — needs CAA source** (Harry will supply).
- **Thin explanations:** 52 `why`s are under 40 characters and don't say why the trap is wrong (e.g. "7600 is radio failure."). Run `ppl-content-review` over them. Rewording `why` doesn't reset progress. (Audit)

- **Fix mistakes runs tick a topic's "Test yourself" step** (entries `m:'mistakes'` count in `lastQuiz`/`subQuizPct`). Found in the 8 Dec review; left as it was. Harry decides. (Review, 8 Dec)
- **"Quiz what you know" off the route** (a Practice-tab button). Not built; add if Harry wants it. (Design default, 8 Dec)

## Later
- **Second lesson parts for the biggest topics** (Rules of the Air, Air Traffic Services, Operation of Aircraft, ICAO terminology): one lesson covers the core; the rest is in the note.
- **Rename the app to Fledgeway (Harry, 4 Dec 2026), after his name checks.** App title, install name, manifest and icon text; branding only, so stable ids and progress are unaffected. On its own branch and PR.
- **Redesign (Harry, 30 Nov 2026), waiting for his go-ahead.**
  - **Leg-based learning:** one leg per note section: read, then questions (75% to pass), then the section's new cards; the next section unlocks when every new card has had a "Good". Daily review stays first; a new leg waits only if more than 40 cards are due; a mixed checkpoint quiz ends each topic. Extra activity types (cloze, diagrams, labs) are out for now (Harry). Sections with no questions (e.g. "Radio in the ATZ") need merging with the next section or new questions.
  - **Look:** "Daylight chart" by day with the "dusk cockpit" as night mode; liquid glass on floating controls only. Clickable prototype: claude.ai artifact "PPL Hub legs prototype" (Rules of the Air legs 1–6). Next step: a written design, then a plan, then build on a branch.
- **Drop or use the `status`/`conf` topic fields** (all 39 are `draft`/`weak`). (Audit)
- **`ref.rule` on more items:** 625 items have no regulation reference (lint warning). Fill as topics are reviewed. (Audit)
- **Radiotelephony (CAP 413) topic has no diagrams.** (Audit)

## Waiting for Harry
- **Source check of all notes and lessons (7 Dec, against UK AIP, ANO 2016, SERA, Part-FCL/NCO, CAP 413, Skyway Code, Safety Sense).** About 25 topics corrected in the app (see SESSION_LOG). Obsidian notes updated 7 Dec: notes 04–15 replaced in Drive (old copies in the Drive bin for 30 days). Notes 01–03: Harry swapped in the corrected copies himself (8 Dec). An old copy of note 02 is still at the vault's top level (outside "01 Air Law"): Harry to delete it. Checked points:
  Checked against sources on 7 Dec:
  - Tailwind ×1.2: **app right.** Safety Sense 9 (Aug 2024) table gives ×1.2 for both take-off and landing. The ×1.4 was from an older leaflet.
  - Squawk 2000 "IFR conspicuity": **app right** (UK AIP ENR 1.6 2.2.2.3.3). ENR 1.6 also uses 2000 when entering UK airspace from a region without transponder rules, and for Mode S aircraft on the ground under tow or parked.
  - Old ground signals: **done** (Harry, 7 Dec: mark them). Tagged "older textbook signal" in the aerodromes topic, its cards, quizzes and signals lesson; dumb-bell and crosses corrected to SERA App 1; white H and runway numerals added.
  - Logbook: **app right.** ANO art. 235(5): produce it for two years from the last entry. (No 12/36-month rule found.)
  - Practice approaches with a "competent observer": **done** (Harry, 7 Dec: reword). Note 02 bullet, card and quiz now say there is no general rule (aerodrome arrangements, often PPR); the quiz tests SERA.3220's observer instead.
  - 45 h in the exam bank: **app right; the bank is out of date.** FCL.210.A was amended on 1 Oct 2025 (SI 2025/878 reg. 6(4)(b)): "45" hours of flight *instruction* became 40 h of flight *time*, 25 h dual became "dual as needed to pass the skill test", and the ATO reduction to 35 h was added. Questions written before then expect 45 h. `errata.json` blocks the old figure for the PPL(A).
- **Name checks for "Fledgeway"** (chosen 2026-12-04, see DECISIONS "Name and brand").
  - Domains: .com, .co.uk and .app. Domain lookups are blocked from cloud sessions.
  - Social handles.
  - UK IPO and EUIPO registers, classes 9 and 41, for "Fledgeway" and "Fledge".
  - Companies House and the app stores.
  - Then the rename can go ahead (see "Later").
- **Check CAP 413 on the aircraft type in taxi and line-up calls.** Harry chose to keep the type required for now (2026-11-30). To check, CAP 413 must be readable: allow `www.caa.co.uk` in the environment, or put the PDF in Drive. Then quote its example calls to Harry.
- **CAA material for the syllabus list and per-subject mock exam figures.** (Harry will supply.)
- **Two old branches on GitHub:** `claude/determined-dijkstra-gvweuk` and `claude/fervent-hopper-q965dd` (4 Nov 2026). They have no history in common with `main` (the repo was restarted) and their features (Drive sync, logo, Chicago articles lab) are already live; `fervent-hopper` also holds a shelved "commercial web product" plan prompt. Delete them, or keep? (Found 1 Dec)
- **Protect `main` on GitHub** (Settings → Branches: require a pull request). `.claude/settings.json` stops Claude pushing to `main` directly, but only GitHub can enforce it for every tool. (Audit)

## Content
- **Topics from Harry's own notes exist only for Air Law** (16 of its 19 topics). The other eight subjects have only CAA-guidance topics, so most of the content will come from new scans or notes. Live numbers: `cd src && python3 syllabus.py` (also in `SYLLABUS.md`). These grow through the `ppl-scans` skill.
- **Diagrams for new topics:** every new topic needs style B diagrams through the `ppl-diagram` skill.

## Shelved
- **Monetisation**, until the notes are finished. (Harry)

## Ideas (not yet asked for)
- _Add ideas here with a date and who raised them. Don't start one without Harry's go-ahead._
