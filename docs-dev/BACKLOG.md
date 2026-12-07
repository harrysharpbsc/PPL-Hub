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
- **Note facts the lesson fact check flagged (7 Dec)** (lessons already avoid or correct them; the notes, cards and quizzes still say them):
  - Note 11 (Pilots' licences): the 18-month exam window runs from the end of the month of the **first attempt**, not the first pass (FCL.025; CAA theory exams page). Fix the note and add an `errata.json` entry.
  - Note 06 (Airspace): "cross the base of an airway at right angles" may be an old rule; check UK AIP ENR 1.1/1.4.
  - Note 04 says tell an expected destination if 45 min or more late; note 14 says 30 min. Check the UK Rules of the Air Regulations 2015.
  - SS22 topic (and its card and question): SAFETYCOM up to 1,000 ft above circuit height; CAP 413 also gives "below 2,000 ft aal" (as note 07 says). Check CAP 413.
  - SS09 and crosswind topics: tailwind ×1.2 "for both"; the reviewer recalls ×1.4 for landing (SS07/SS09 factor table).
  - Skyway Code topics: squawk 2000 described as "IFR conspicuity"; UK AIP ENR 1.6 to confirm.
  - Note 05 lists 20 Altimeter Setting Regions; the Skyway Code topic (28) says 21. Check UK AIP ENR 6.
- **Two more points from the aviation-reviewer on note 01 (6 Dec)** (from memory: legislation.gov.uk is blocked here). The ANO 2016 and SERA facts were fixed on 7 Dec.
  - ANO Schedule 5 is equipment (Part 5 is operations); gyroplanes are non-Part-21 only up to a mass limit (Basic Regulation Annex I, to confirm). Fix the note and add `errata.json` entries once Harry confirms.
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
