# Session log

This is memory between Claude sessions.
- **At the start of a session,** read "Current state" and the latest entry.
- **Before the final push,** add an entry at the top of "Entries" and update "Current state".
- **Keep the last 10 entries in full.** Summarise older ones into `SESSION_LOG_ARCHIVE.md` (newest first). The `ppl-ship` skill does this.
- This file and `DECISIONS.md` are the project memory: cloud sessions start fresh, so nothing else carries over.

An entry has: date · branch · what was done (commits) · left to do · questions for Harry.

## Current state (updated 2026-12-06)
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
- **On a branch, waiting for review:** `claude/stoic-dijkstra-cq9wlk`: lessons on Today (lesson page, lesson 1 Operations of Aircraft, `teach` skill installed).
- **Next likely work:** a new subject from scans; radio facts review; converting print-only tests.

## Entries

### 2026-12-06 · `claude/stoic-dijkstra-cq9wlk` → PR (see Current state)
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

### 2026-12-05 (afternoon) · `claude/tender-goldberg-adjt3e` → PR (see Current state)
- **Done:** PR #16 merged. Harry's screenshot showed a cluttered Today header; mock-ups on a design canvas (https://claude.ai/artifact/AASC5eStL9zpVz29PzZCMM: Before, After, After v2). He chose v2; built it in `hub.html`: `.tbar` (brand + sync chip + theme top right), `weekMini()` beside the title, `weekStatsRow()` figures row; `syChip` shows a short label (`syShort`) with a sync icon (`IC.sync`), full text stays in its aria-label. `weekCard` now only on Progress; `.syrow` CSS removed.
- **Tests:** new `t_todaytop.py` (in `ci`); `run.py ci layout`: 17 PASS, 5 print-only (logs read: no overflow, only blocked model downloads); `t_sync` passes with the short label.
- **Left:** check it on the tablet and phone after merging.
- **Questions:** none.

### 2026-12-05 (later) · `claude/tender-goldberg-adjt3e` → PR (see Current state)
- **Done:** PR #15 merged; branch restarted from `main`. Harry asked for each Labs area to be a drop-down; he chose all closed on open, several open at once.
  - `labs1.js` `vLabs`: five `details.how.lgrp` areas (title + count line), content unchanged inside. `hub.html`: `.lgrp` CSS, focus ring on `details.how summary`, `ui.labOpen` + a `toggle` listener so re-renders keep open areas; `radioBlocks` drills no longer carry their own heading.
- **Tests:** new `t_labacc.py` (in `ci`). 47 test lines that click the Labs tab now open every area first (they click lab buttons inside); `t_back` opens the area it needs (its first run failed: the radio scenario sat in the closed Fly and talk area; test fixed). `run.py ci layout flights`: all asserting tests PASS, print-only logs read (no overflow, only blocked model downloads).
- **Left:** try it on the tablet and phone after merging.
- **Questions:** none.

### 2026-12-05 · `claude/tender-goldberg-adjt3e` → PR (see Current state)
- **Done:** Harry asked to merge Radio and Labs and to put weekly progress at the top of Today. He chose: keep the name **Labs**, lay it out **by skill**, "Your week" **above the route**.
  - `hub.html`: Radio tab removed (`TABS`, `navHtml`, view map, `exitSession`, tab bar 6→5 columns, unused `IC.radio` removed); `vRadio` → `radioBlocks()` returns the drills block and the scenario buttons; reference sheet's Back goes to Labs; new `.sub-t` sub-heading style; `vToday` puts `weekCard()` first.
  - `labs1.js` `vLabs`: Radio drills, then Fly and talk (flight labs + radio scenarios), Look and decide, Plan and calculate, Games.
- **Tests:** `t_back` updated (5 tabs, no Radio tab; reference, drill and scenario from Labs return to Labs) and tab lists in `_smoke`, `t_scan`, `t_scan2`, `t_sp`. `run.py ci layout`: 15 PASS, 5 print-only (logs read: no overflow, only the blocked model downloads). Screenshots at 430/800 (light, dark)/1280: no overflow, tab labels fit.
- **Left:** look at it on the tablet and phone after merging.
- **Questions:** none.

### 2026-12-04 (late night) · `claude/epic-dirac-bzjmxw` → PR (see Current state)
- **Done:** Harry deleted all outstanding branches (the session proxy refused my deletes, so he did it on GitHub). Then: notes moved onto Today (Harry chose course order, ~10 min a day, same reader under Subjects, fact check of the first fortnight).
  - `content.py` `reading_seq()` writes `RSEQ` (section positions + word counts in course order; no text).
  - `hub.html`: "Today's reading" leg and block after the route (`vReading`, `rdChunk`, `rdMark`, `noteHTML`, `rdFill`); "Read more", "Start again"; `S.rd`/`S.rdr` (sync: max per key); Subjects → Read uses the same reader, accordion and its handlers removed; finishing a topic ticks "Read the note".
  - Diagrams: every existing style B figure shows under its section; no new diagrams drawn.
  - Five `aviation-reviewer` checks of Air Law notes 01–16 + Skyway Code 29–30 → `docs-dev/READING_CHECK.md`. No source page could be fetched (DNS-blocked), so all verdicts are provisional; notes not changed.
  - Preview artifact (private): https://claude.ai/artifact/FZZTCxqH1WnNvrKcgfhUda
- **Tests:** new `t_rseq.py` (order, exact text of 1,662 bullets, diagram placement, chunking) and `t_today_read.py` (430/800/1280, light/dark, layout, mark read, read more, reload, Subjects reader, sync merge), both in `ci` and new `reading` group; `t_secdg`/`t_dgsize` moved to the reader. `run.py ci diagrams layout`: 18 PASS, 5 print-only (layout logs read: no overflow; only the blocked voice-model downloads). `t_dgsize` first failed (a diagram label at 10.1 px on the tablet, because text width also squeezed diagrams); fixed by limiting only the text to 68 characters.
- **Left:** Harry rules on the READING_CHECK flags; a definitive re-check once legislation.gov.uk / the CAA library are reachable; fact-check the rest of the notes (days 15+).
- **Questions:** the 21 provisionally wrong bullets (marshalling signals, Part-NCO fuel reserve, LAPL/NPPL changes, Deconfliction Service IFR-only and more): fix them?

### 2026-12-04 (night) · `claude/trusting-johnson-jh04d1` → PR (see Current state)
- **Done:** Harry asked to install the logo-design skill (`kaankiziltug/logo-design-skill`, MIT). Added it as a plugin in `.claude/settings.json` (marketplace + `logo-design@logo-design-skill`), like ponytail and ui-ux-pro-max, rather than copying it into `.claude/skills/`: it ships 1,432 trademarked third-party logos (12 MB) that shouldn't go in this public repo. Read its SKILL.md and scripts first: local Python only, no network calls. Decision recorded (Process). No app code changed.
- **Tests:** `run.py quick` 6 PASS (content, codemap, ids, sec3, err, smoke).
- **Left:** check `logo-design` appears in the skill list of the next session after merging.
- **Questions:** none.

### 2026-12-04 (night) · `claude/brave-curie-s89t5h` → PR (see Current state)
- **Done:** Harry: the back swipe closed the app. Only sessions had a history entry (PR #10), so back on any other screen left the app. Now `hub.html` keeps a back stack (`navStack`, `navPush` in `go()`; `hsSync` keeps one history entry while there is anywhere to go back to). Back closes an open kneeboard, leaves a session (a mock exam asks first), or returns to the previous screen with its scroll position; main tabs sit straight above Today; an in-app Back button counts as a step back; from Today with nothing open, back leaves the app. `history.scrollRestoration='manual'` (Chrome's own scroll restore undid ours). Decision recorded (Default).
- **Tests:** new `t_back.py` (asserting, in the `ci` group): phone 430 px and tablet 800 px with touch, every back case, reload mid-trail, no page errors. It caught the scroll bug. `run.py ci` 13 PASS.
- **Left:** try the real swipe on the tablet and phone after merging (Playwright drives the browser back button, which fires the same event, not the gesture).
- **Questions:** tabs: back from any tab goes to Today (Android style). Keep, or retrace every tab visited?

### 2026-12-04 (late) · `claude/trusting-feynman-tqer5c` → PR #10
- **Done:** reviewed PR #8 (ponytail): merged `main` into it, so it can merge. Measured app speed on a simulated tablet (4× slower CPU): first screen after 0.8–1.05 s, with ~0.6–0.95 s of startup work before it; tabs switch in 65–200 ms. Biggest startup costs: the glass tab bar lens (~120 ms), every diagram drawn at startup (~150 ms), the airspace map data (~35 ms), and the Google Fonts stylesheet holding up the first screen. Not fixed yet. Then a code review of `hub.html`, `labs1.js` and `labs62.js`, and fixed all 10 findings:
  - random cross-country: a zone is moved further along the route when its transit request would come before the previous unit's last call (was 1 flight in 60; 0 in 5,000 now)
  - one mock exam = one record (`sub` −1 for all subjects), shown as "All subjects" in the history
  - a sync put off during a session now runs when the session ends, and also on a finished session's summary screen
  - "Show options instead" no longer carries over into the next flight
  - custom cards are rebuilt when progress is replaced (erase, sync)
  - Android back gesture leaves the session instead of the app; during a mock it asks first
  - circuit final call: the explanation now says callsign, position, intention (it asked for the runway, which isn't marked)
  - flights spell J as "Juliett", as the alphabet drill does
  - `esc()` escapes double quotes (a `"` typed in an answer box was lost on Hint)
  - removed the unused `makeXC` and unused variables in `labs62.js`
- **Tests:** `run.py ci` 12 PASS; `flights` group: `t_rnd` PASS, print-only logs read (all 100%, no wrong or duplicate options; only the blocked voice model downloads). Browser check of the back gesture, mock record and quote handling.
- **Then (speed, Harry: "implement step 1 fixes"):** diagrams are built the first time one is shown (`DSECQ`/`dsecAll`); airspace map data decoded when the map or airspace quiz opens (`ukLoad`, `ukPrep`); the glass tab bar lens is built after the first screen, and only for its rim (same pixels, checked); Google Fonts no longer hold up the first screen; `sw.js` now opens from the saved copy and fetches the page in the background, showing an "Update ready: tap to reload" button when it changed. On a simulated tablet (4× slower CPU): first screen 0.5–0.6 s (was 0.8–1.05 s), the startup block 228 ms (was 947 ms). Opening the first topic with diagrams after launch now takes ~150 ms longer, once.
- **Tests (speed):** `run.py ci` 12 PASS; diagrams, uk and build groups; browser checks: 12 diagrams on Altimeter, 38 topics with diagrams, map lab 740 airspace shapes, airspace quiz, lens applied. Service worker on a local server: opens offline, button appears after the page changes (430/800/1280 px), tapping it loads the new version.
- **Left:** check the update button on the real site after merging (the sandbox can't reach github.io); `/simplify` pass.
- **Questions:** none (Harry asked for the PR).

### 2026-12-04 (evening) · `claude/stoic-meitner-gajzqm` → PR #8
- **Done:** at Harry's request, added the `ponytail` plugin ("lazy senior dev" mode: smallest complete change, no unrequested extras; marketplace `DietrichGebert/ponytail`, MIT) to `.claude/settings.json`, alongside `ui-ux-pro-max`. Read its hooks before adding: it runs Node scripts at session start, on each prompt and when helper agents start; it writes a local task board CSV under `~/.config/ponytail/`; its webhook is off (empty) by default, so nothing leaves the machine.
- **Tests:** `run.py quick`: 6 PASS (needed `npm install` and `pip install playwright==1.63.0` first). No app code changed.
- **Left:** the plugin loads from the next session after merge; check its "smallest change" style doesn't skip house steps (refs, ids, tests, ppl-ship).
- **Then:** after PR #9 merged, `main` merged into this branch: conflicts in `settings.json` (all three plugins kept) and the session log resolved.
- **Questions:** none.
