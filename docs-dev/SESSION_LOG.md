# Session log

This is memory between Claude sessions.
- **At the start of a session,** read "Current state" and the latest entry.
- **Before the final push,** add an entry at the top of "Entries" and update "Current state".
- **Keep the last 10 entries in full.** Summarise older ones into `SESSION_LOG_ARCHIVE.md` (newest first). The `ppl-ship` skill does this.
- This file and `DECISIONS.md` are the project memory: cloud sessions start fresh, so nothing else carries over.

An entry has: date · branch · what was done (commits) · left to do · questions for Harry.

## Current state (updated 2026-12-08, evening)
- **Live on `main`:**
  - Air Law notes 01–16 with style B diagrams; "From your note" source lines; one JSON file per topic with a content lint
  - the "Plotted route" design, Drive sync, Piper/Kokoro voices, Moonshine speech recognition, glass tab bar
  - Claude context, docs and skills (PR 1); stable ids (PR 2a); CI, error log, `tests/run.py`, `radio.js` lint (PR 2b)
  - `main` protected: PR + green `check` required (ruleset "protect main")
  - the design refinement pass and mock-up E, `mockups/refined/` (PR #6)
  - plugins for Claude sessions: ponytail (PR #8), Matt Pocock's skills (PR #9)
  - 10 code-review fixes and startup speed (PR #10)
- **Blocked:** CAP 413 can't be fetched (`www.caa.co.uk` blocked). Syllabus list and per-subject mock figures wait for Harry's CAA material.
- **Name:** the platform will be called **Fledgeway** (DECISIONS, 2026-12-04). It isn't renamed yet: Harry's domain and trademark checks come first.
- **Also live:** back gesture inside the app (PR #11), logo-design plugin (PR #12).
- **Also live:** Radio merged into Labs (5 tabs); "Your week" at the top of Today (PR #15).
- **Also live:** Labs areas as drop-downs (PR #16).
- **Also live:** cleaner Today top area (PR #17).
- **Also live:** the app name kept in full beside "Tap to sync" (PR #18).
- **Branches:** Harry deleted every old `claude/*` branch on 4 Dec (logo and design mock-ups included; PR #13 closed).
- **Also live:** Today's reading (notes on Today in course order; Subjects → Read). Its fact check, `docs-dev/READING_CHECK.md`, may still hold provisionally wrong bullets for Harry.
- **Also live:** lessons on Today (lesson page, lesson 1 Operations of Aircraft, `teach` skill installed) (PR #19).
- **Also live:** lesson page centred (PR #20).
- **Also live:** Ask Claude section removed from lessons (PR #21).
- **Also live:** lessons for every topic (40), half-done lessons resume (PR #22).
- **Also live:** source check of notes, cards, quizzes and lessons (PR #25); graphify and rtk (PR #24); CODEMAP and graphify notes (PR #26).
- **On a branch, waiting for review:** `claude/ecstatic-keller-1v6zcp`: Today's route "Quiz what you know" replaces the topic leg (8 Dec, PR: see the latest entry).
- **Next likely work:** a new subject from scans; radio facts review; converting print-only tests.

## Entries

### 2026-12-08 (route quiz) · `claude/ecstatic-keller-1v6zcp` → PR (see Current state)
- **Done:** Harry: rework the route legs with the teach skill's ideas; keep the daily review and the lessons; replace the "Recall the cards" step (it offered a whole topic's deck and stuck on one topic). Brainstormed (design `docs-dev/specs/2026-12-08-quiz-what-you-know-design.md`, plan `docs-dev/plans/2026-12-08-quiz-what-you-know.md`). The topic leg is replaced by **"Quiz what you know"**: 10 untimed MCQs from note sections with a card in review or secure, not in Fix mistakes, least recently answered first (`S.qa`, syncs, later day wins). Shown from 5 eligible questions; done for the day when finished (entries `m:'known'`, `f:1`), back the next day. `knownPool`, `knownQuiz`, `knownDone`, `secIdx` in `hub.html`. Final review fixes: known quizzes no longer tick a topic's "Test yourself" step or move readiness (`lastQuiz`, `subQuizPct`); answering all 10 then tapping End counts as finished.
- **Tests:** new `t_known.py` (in `ci`; 430/800/1280 px); `run.py ci` 19 PASS. Playwright walk-through at 800 px with screenshots sent to Harry.
- **Left:** Harry tries it on the tablet once he has cards in review. Fix mistakes runs still tick a topic's "Test yourself" step (older behaviour, BACKLOG).
- **Questions:** none.

### 2026-12-08 (context graph) · `claude/loving-lovelace-0z1voc` → PR (see Current state)
- **Done:** Harry: "map the app and update the context map". Ran the full `/graphify` pipeline: code by AST plus 44 docs (`hub.html`, skills, agent, `docs-dev/`, mock-up designs, note fixtures) read by 5 subagents. Graph: 1,408 nodes, 2,844 edges, 89 labelled communities (`graphify-out/`, gitignored, so it lives only in the session). Screenshots, icons, licences and the generated `docs/index.html` were skipped.
- **Also:** `CODEMAP.md` brought up to date: `makeXC` → `makeXC2`/`makeCirc`/`makeCtl`; `settings.json` hooks (graphify, rtk) and four plugin marketplaces; added `mockups/refined/`, `READING_CHECK.md`, `docs-dev/teach/`, the graphify skill, `.claude/CLAUDE.md`/`RTK.md`, `graphify-out/`. Root `CLAUDE.md`: the graph is gitignored and rebuilt per session (not committed); `graphify update .` maps code only, a full `/graphify` run maps docs too.
- **Tests:** `run.py quick`: 6 PASS (content, codemap, ids, sec3, err, smoke).
- **Left:** nothing. Docs-only change.
- **Questions:** none.

### 2026-12-08 · `claude/confident-thompson-ny7639`
- **Done:** Harry: "Install the graphify plug". Installed the CLI (`uv tool install graphifyy`, v0.9.128) and ran `graphify install --project`: skill, CLAUDE.md rules, hooks. Guarded the hooks so they no-op without the CLI; gitignored `graphify-out/`. Built the code graph (1,120 nodes, 84 communities).
- **Also:** Harry: "install rtk plugin". rtk 1.3.0 installed (install script read first, release pinned because the GitHub API is blocked); project-scoped hook and `.claude/RTK.md` added by hand, guarded like graphify's.
- **Also:** the PPL-Hub cloud environment now has a setup script that installs graphify and rtk (v1.3.0, install script pinned to its tag), builds the graph, and installs the build/test tools (`npm install`, Python Playwright 1.63.0). Tested here; unproven until a fresh session starts.
- **Left:** Harry decides whether to open a PR for `claude/confident-thompson-ny7639`.

### 2026-12-07 (source check) · `claude/stoic-dijkstra-cq9wlk` → PR #23
- **Done:** Harry: "Fix any errors. Then review all notes and lessons against these CAA sources." The environment now allows caa.co.uk, legislation.gov.uk and the UK AIP, so the sources were downloaded (UK AIP AIRAC 26 Nov 2026, ANO 2016, Rules of the Air 2015, UK SERA, Part-FCL/MED/NCO, CAP 413 ed. 24, Skyway Code v4, Safety Sense 3/5/9/14/22/24/30/33, CAA AMC to NCO.OP.125). Aviation-reviewer agents checked every topic and lesson; each finding was checked against the source text before changing it.
- **Fixed (cards, quizzes, notes and lessons):** exam window from first attempt; ANO Sch 5 = equipment; gyroplanes ≤600 kg; late-arrival rule; airway crossing; SAFETYCOM per CAP 413; AICs every 28 days; Rule 10/12 refs; "land after" (permission, own separation); light failure at night; marshalling and aerodrome signals per SERA App 1; head-on taxiing; airspace class services, CTA classes, CAS-T, RLLC; must-file flight plan list (ENR 1.10), LARS services; night VFR minima (ENR 1.2); 40 h PPL, SEP revalidation, medicals "revalidated", NPPL/LAPL; national CofA and tech log; towing, balloons, extinguisher (not ELA1), life jackets; distress signals, MAYDAY FUEL; SAR ground signals 2.5 m; accident reporting (reg. 20) and 90-day replies; fuel reserves now AMC guidance (10 min = local flight in sight); oxygen (NCO.OP.190 is the law, 10,000 ft is advice); stall recovery order per SS30; 5 km VMC only below FL100; SVFR needs 1,500 m **and** 600 ft; class G 1,500 m only at or below 3,000 ft; transponder switch-off; FL35 can be higher; IFR refs (SERA.4001/8015/5015(c)/8025) and levels above FL410. Ten new `errata.json` entries.
- **Follow-up (Harry: "mark them", "reword"):** six open points checked against sources (tailwind ×1.2, squawk 2000 and logbook 2 years were already right). Old ground signals tagged "older textbook signal"; dumb-bell and crosses per SERA App 1; white H and runway numerals added; practice-approach "competent observer" reworded (SERA.3220 observer is for simulated IF). Two more errata entries.
- **Obsidian notes (Harry: "update my notes to match"):** 91 bullet changes applied to notes 01–15. Notes 04–15 (made by an earlier session) replaced in Drive, old ones binned; 01–03 are Harry's own and read-only to the connector, so Harry swapped in corrected copies himself (8 Dec). Practice-question answers that relied on old rules annotated. Note dates recorded in the topic files (`drift.py --record`).
- **ASR count:** note 05's 20 is right (AIP ENR 6: codes to 21, 06 unused); the Skyway Code topic now says 20.
- **Tests:** build + lint clean; `run.py ci`.
- **Also (8 Dec):** Harry tidied the vault root: stray drafts, templates and broken files deleted; pictures moved to a new `Attachments` folder. Main (graphify/rtk, PR #24) merged into this branch; only the log and decisions conflicted (both sides kept). Later: the exam bank's 45 h PPL(A) figure checked: it is FCL.210.A before SI 2025/878 (1 Oct 2025); the app's 40 h (35 h at an ATO) is current. Errata entry added.
- **Left:** the open points in BACKLOG "Waiting for Harry".
- **Questions:** BACKLOG "Waiting for Harry" (tailwind factor, squawk 2000, old ground signals, logbook retention, competent observer, 45 h in exam bank).

### 2026-12-07 (later) · `claude/stoic-dijkstra-cq9wlk` → PR #22
- **Done:** Harry: "Do the rest of the topics". Wrote a lesson for every remaining topic: 40 lessons now cover all 39 topics (Aerodromes in two parts: using an aerodrome; signals). Each is built from its topic's note sections and diagrams only, 3–6 sections with a quick check each and at least 3 lesson-check questions (four same-length options). Files `src/lessons/NNN-<topicId>.json`, numbered by topic `seq` + 1.
- **Fact check:** three aviation-reviewer passes. Fixed: quick checks that tested a later section (21 lessons; every check now comes from its own section's notes, 7 new questions written); carb heat power-check wording; SAFETYCOM limits (below 2,000 ft aal or 1,000 ft above circuit height, within 10 NM); fuel reserve question (Skyway Code 30 min is the non-Part-21 recommendation); taxiing head-on ("each stops or turns right", SERA.3210); beacon on whenever the engine runs; Class D exception "in sight of the surface"; tailwind ×1.2 limited to take-off; unfair options (PAN PAN, stubble). Air Law pass: 18-month exam window from the first attempt; abbreviated flight plan for VFR in a CTR; Procedural Service gives deconfliction; VFR see-and-avoid (ATC separates VFR from IFR only in Class C); flight levels above the TA for IFR and in controlled airspace only; airway wording softened; three ambiguous questions fixed. Note-level issues listed in BACKLOG "Waiting for Harry".
- **Tests:** `t_content` (lesson lint), `t_lesson`, `t_today_read`, `t_back`, `t_ids`, `t_ref`, `t_smoke`, `t_codemap` pass. Every lesson's markup rendered and checked; tables fit at 430 px.
- **Left:** Harry reviews the lessons on the tablet. Big topics (Rules of the Air, Air Traffic Services, Operation of Aircraft, ICAO terminology) could take a second part.
- **Questions:** items in BACKLOG "Waiting for Harry" (note facts the reviewers flagged).

### 2026-12-07 · `claude/stoic-dijkstra-cq9wlk` → PR (see Current state)
- **Done:** PR #21 merged; branch restarted from `main`. Harry: half-done lessons should reopen where left off. `hub.html`: `S.lpos[lessonId]` saves the section reached or the lesson-check question, score and answered cards on every answer and Continue; `lesState` restores it (`lesPos` ignores a place out of range or older than the last completion) and jumps to it; finishing clears it; sync keeps the newest. Today's lesson leg says "Carry on from part N of M"; the topic step says "Continue".
- **Tests:** `t_lesson` covers resume after a reload, at a section and in the lesson check, clearing on finish, a stale place ignored, and the sync rule. `t_lesson`, `t_sync`, `t_idsync`, `t_back`, `t_smoke`, `t_today_read`, `t_content`, `t_codemap` pass.
- **Also:** Harry said "fix them": the two note 01 facts. Note 01: ANO 2016 is an Order in Council made under the Civil Aviation Act 1982 (not enacted by Parliament); UK SERA plus the UK Rules of the Air Regulations 2015, both apply. Note 02: the same ANO fix in two bullets and the section summary. Lesson 1 section 4 now teaches both, with a new question "How was the ANO 2016 made?". Two `errata.json` entries block the old wording. `t_content`, `t_ref`, `t_lesson`, `t_ids`, `t_smoke` pass.
- **Left:** Harry updates the two bullets in his Obsidian notes 01 and 02; the other two reviewer points (ANO Schedule 5, gyroplane mass limit) wait for him; more lessons.
- **Questions:** ANO Schedule 5 and the gyroplane limit (BACKLOG "Waiting for Harry").

### 2026-12-06 (late) · `claude/stoic-dijkstra-cq9wlk` → PR #21
- **Done:** PR #20 merged; branch restarted from `main`. Harry tried a lesson on the tablet and asked to remove the "Still unsure? Ask Claude" section: removed from `lesWrap` with `lesPrompt`, `lesCopy`, its action and CSS. Decision recorded.
- **Harry asked:** is there a Next lesson button? Yes, "Next: <title>"; he saw "Go to Practice" only because lesson 1 is the only lesson. Is progress saved? A finished lesson (score, first completion) and every answer are saved and synced; a half-done lesson is not: it starts again at section 1 (page state is in memory only).
- **Tests:** `t_lesson` now checks the section is gone; `t_lesson`, `t_codemap`, `t_content` pass.
- **Left:** Harry to say whether a half-done lesson should resume where he left off (BACKLOG "Waiting for Harry"); more lessons.
- **Questions:** resume half-done lessons? The two note 01 facts.

### 2026-12-06 (later) · `claude/stoic-dijkstra-cq9wlk` → PR #20
- **Done:** PR #19 merged; branch restarted from `main`. Harry asked for the lesson page to be centred: `hub.html` wraps the lesson view in `.les-page` (max 72ch, `margin-inline:auto`), so the Back link, header, sections and wrap-up sit in one centred column in the main area.
- **Tests:** `t_lesson` now checks the column is centred (430/800/1280 px); `t_lesson`, `t_content`, `t_codemap`, `t_smoke`, `t_back` pass. Screenshot at 1280 px checked.
- **Left:** Harry reviews the lesson format; then lessons for the other topics.
- **Questions:** the two note 01 facts (BACKLOG "Waiting for Harry").

### 2026-12-06 · `claude/stoic-dijkstra-cq9wlk` → PR #19
- **Done:** Harry asked for a **lesson** in place of "read note" on Today, made with the `/teach` skill from the subject's notes and diagrams, following a lessons guide from his other app.
  - `teach` (Matt Pocock's skills) wasn't loaded: the plugin enabled in PR #9 doesn't install in cloud sessions. Copied it unchanged into `.claude/skills/teach` (MIT, `SOURCE.md`); its workspace is `docs-dev/teach/` (README says how it maps to the app, plus MISSION, RESOURCES, NOTES).
  - Lessons are JSON in `src/lessons/`; `content.py` loads, lints (same-word-count options, quick checks, refs, note sections) and gives them stable ids (`l…`, locked as `lesson/<id>/<qid>`), and writes `LESSONS` in course order.
  - `hub.html`: lesson page (`vLesson`): one section at a time with diagrams, quick checks (keys 1–4, Enter), lesson check, wrap-up (score vs 75%, topic's flashcards, Next/Retake, primary source, reference, Ask Claude prompt with Copy). Today: "Today's lesson" leg replaces Today's reading (which returns once every lesson is done); topic step "Take the lesson"; "Read the whole note" card on the topic page; a finished lesson's new cards come first in review from the next day. `S.les`, `S.lans` sync (first completion kept, answers add).
  - Lesson 1, Operations of Aircraft. The aviation-reviewer flagged two claims from note 01 itself (ANO "enacted by parliament"; UK SERA = Rules of the Air Regulations 2015): left out of the lesson, listed in BACKLOG "Waiting for Harry". Fixed the unfair options it found; one question replaced (id retired).
- **Tests:** new `t_lesson.py` (in `ci`, `reading`); `t_back` and `t_today_read` updated for lessons. `run.py ci layout`: all asserting tests PASS (after fixing `t_ids`, which overwrote `retired_ids.json`, and `t_scan2`, which clicked answered options; Playwright treats `aria-disabled` as disabled); print-only logs read (no overflow, only the blocked voice-model download). Screenshots at 430 and 800 (dark) px checked.
- **Left:** Harry reviews the lesson format; then lessons for the other topics. The "new cards first" test is weak (Operations of Aircraft is first in course order anyway).
- **Questions:** the two note 01 facts (BACKLOG "Waiting for Harry").

### 2026-12-05 (late afternoon) · `claude/tender-goldberg-adjt3e` → PR (see Current state)
- **Done:** PR #17 merged. "PPL Study Hub" was cut off beside "Tap to sync" on the phone. `hub.html`: the name no longer shrinks (`.tbar .mbrand{flex:none}`, no ellipsis); `syShort()` now returns two parts and `syChip()` shows them on two short lines under 600 px ("Tap to sync" / "4 Dec 23:46"), one line with " · " above; under 420 px the logo is 32 px, the name 1.1rem and the small sync icon hidden (the dot stays). Same words; full wording still in the aria-label.
- **Tests:** `t_todaytop` now also 360 and 390 px, checks the name is never cut and the label lines, plus a real "Tap to sync" state (stubbed sign-in refusal). `run.py quick`, `t_sync`: pass. Below 360 px the sync lines (not the name) get an ellipsis.
- **Left:** check on the phone after merging.
- **Questions:** none.
