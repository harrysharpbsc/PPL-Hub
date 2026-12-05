# Session log

This is memory between Claude sessions.
- **At the start of a session,** read "Current state" and the latest entry.
- **Before the final push,** add an entry at the top of "Entries" and update "Current state".
- **Keep the last 10 entries in full.** Summarise older ones into `SESSION_LOG_ARCHIVE.md` (newest first). The `ppl-ship` skill does this.
- This file and `DECISIONS.md` are the project memory: cloud sessions start fresh, so nothing else carries over.

An entry has: date · branch · what was done (commits) · left to do · questions for Harry.

## Current state (updated 2026-12-04, late night)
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
- **On a branch, waiting for review:** `claude/tender-goldberg-adjt3e` (restarted from `main`): Labs areas as drop-downs.
- **Branches:** Harry deleted every old `claude/*` branch on 4 Dec (logo and design mock-ups included; PR #13 closed).
- **On a branch, waiting for review:** `claude/epic-dirac-bzjmxw`: notes on Today ("Today's reading", ~10 min a day in course order; Subjects → Read without drop-downs). Fact check of the first fortnight in `docs-dev/READING_CHECK.md`: 21 provisionally wrong bullets waiting for Harry.
- **Next likely work:** a new subject from scans; radio facts review; converting print-only tests.

## Entries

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

### 2026-12-04 (evening) · `claude/lucid-albattani-n6uahv` → PR #9
- **Done:** Harry asked for Matt Pocock's skills. `/setup-matt-pocock-skills` wasn't installed; added the GitHub repo `mattpocock/skills` as marketplace `mattpocock` and enabled `mattpocock-skills@mattpocock` in `.claude/settings.json` (next to `ui-ux-pro-max`), so new sessions load it. Decision recorded.
- **Tests:** none needed (settings only; JSON checked).
- **Left:** Harry merges PR #9; then try `/setup-matt-pocock-skills` in a new session.
- **Questions:** none.

### 2026-12-04 · `claude/keen-bardeen-27hvr7` → PR (see below)
- **Done:**
  - Naming session for the platform: interviewed Harry (product, audience, tone, constraints), then went through several rounds of invented names.
  - Each name was checked by web search. The quick checks missed several names that turned out to be taken, so every name was then given an extended search.
  - Harry chose **Fledgeway**. Recorded in DECISIONS ("Name and brand", new section), with the reasons, the checks done, what is still unchecked, and the rejected names.
  - BACKLOG: name checks (Waiting for Harry); rename the app (Later).
- **Tests:** `run.py quick`: 6 PASS (content, codemap, ids, sections, error log, smoke). Docs-only change.
- **Left:** the app is not renamed yet. First Harry checks:
  - domains (blocked from cloud sessions)
  - social handles
  - UK IPO and EUIPO, classes 9 and 41
  - Companies House and the app stores
- **Questions:** none new. Older open questions are unchanged (PR #3, the old 4 Nov branches, the 14 orphaned cards).

### 2026-12-04 (later) · `claude/affectionate-rubin-jd4rnz` → branch only (no PR yet)
- **Done:** Harry didn't like mock-up D; he asked for the current app to look better with layout, structure and content unchanged. Added a "Refinement pass" block at the end of the CSS in `src/hub.html` (plus `--ink-3` darkened to #5E6A80 for contrast): one radius scale (panels 16, inner 12, chips round), one panel shadow, small text on two sizes (14/13.8 px), shared heading face and weight, tabular numbers, 18 px panel padding, hover/press states on every button kind, focus rings that aren't clipped inside panels, one pill style for every right/wrong-style switch (options 8 px apart), faint colour fills on Again/Hard/Good/Easy, tab bar labels in `--ink-2`. No markup or JS changed. Also published a clickable Taxiway canvas (claude.ai artifact) before that; superseded.
- **Tests:** `run.py ci` 12 PASS; `layout` group: `t_sp` now reports no tight buttons (the old Tapping/Speaking gap is fixed); diagrams group 3 PASS. Screens checked at 430 and 800 px, light and dark.
- **Then:** at Harry's request, removed the Taxiway mock-up (`mockups/taxiway/`, its surface brief, and the claude.ai canvas) and added mock-up E, `mockups/refined/` (screens and before/after of this version; the clickable version is the built app).
- **Left:** open the PR when Harry says.
- **Questions:** none.
