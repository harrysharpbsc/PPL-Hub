# Backlog

This is the roadmap and the inbox: ideas and unfinished work, kept so they are not lost between sessions.
- **Now / Next / Later** is the agreed order (Harry, 1 Dec 2026). Work from the top of "Now".
- When an item ships, remove it and mention it in `SESSION_LOG.md`. Each item says who raised it.
- The `ppl-ship` skill updates this file at the end of a session; the SessionStart hook prints "Now".

## Now
1. **Fix the stale quiz format in `CLAUDE.md` and `GUIDELINES.md`.** (Audit, 1 Dec) Done in PR 1; remove once merged.
2. **`.claude/settings.json`.** (Audit) Done in PR 1: SessionStart brief, allowlist, no direct pushes to `main`. Remove once merged.
3. **Stable IDs for cards and questions, with a migration that keeps all existing progress.** (Audit; Harry: show the ID scheme and migration plan before building, plus a test proving progress survives.) PR 2.
4. **GitHub Action:** build + `t_content` + `t_codemap` (+ `t_smoke` if feasible) on push and PR. (Audit) PR 2.
5. **Global error handler** (`window.onerror` / `unhandledrejection`): toast + a short log in localStorage, so tablet errors are visible. (Audit) PR 2.
6. **`tests/run.py`:** run the test groups from `TESTING.md` (`--quick`, `--content`, `--all`). (Audit) PR 2.
7. **Bring `radio.js` under the content lint** (refs, errata, duplicates). (Audit) PR 2.

## Next
- **Search** across notes, cards and questions. (Audit)
- **Per-subject mock exams** (question count, time, pass mark per CAA exam). **TBC — needs CAA source**: Harry will supply the CAA material; don't fill the figures from memory. (Audit / Harry)
- **Accessibility pass:** focus order, labels, contrast in light and dark. (Audit)
- **Syllabus topic lists** per subject in `SYLLABUS.md`. **TBC — needs CAA source** (Harry will supply).
- **Thin explanations:** 52 `why`s are under 40 characters and don't say why the trap is wrong (e.g. "7600 is radio failure."). Run `ppl-content-review` over them. Rewording `why` doesn't reset progress. (Audit)

## Later
- **Redesign (Harry, 30 Nov 2026), waiting for his go-ahead.**
  - **Leg-based learning:** one leg per note section: read, then questions (75% to pass), then the section's new cards; the next section unlocks when every new card has had a "Good". Daily review stays first; a new leg waits only if more than 40 cards are due; a mixed checkpoint quiz ends each topic. Extra activity types (cloze, diagrams, labs) are out for now (Harry). Sections with no questions (e.g. "Radio in the ATZ") need merging with the next section or new questions.
  - **Look:** "Daylight chart" by day with the "dusk cockpit" as night mode; liquid glass on floating controls only. Clickable prototype: claude.ai artifact "PPL Hub legs prototype" (Rules of the Air legs 1–6). Next step: a written design, then a plan, then build on a branch.
- **Drop or use the `status`/`conf` topic fields** (all 39 are `draft`/`weak`). (Audit)
- **`ref.rule` on more items:** 625 items have no regulation reference (lint warning). Fill as topics are reviewed. (Audit)
- **Radiotelephony (CAP 413) topic has no diagrams.** (Audit)

## Waiting for Harry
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
