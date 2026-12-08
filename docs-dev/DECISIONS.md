# Decisions

These are product and design decisions, each with its date and reason, so a later session does not undo them. Add new decisions at the top of their section.

Each decision is tagged by who made it:
- **Harry**: Harry decided it himself.
- **Default**: Claude chose it and Harry has not objected. Ask before changing it.
- **Pending**: still open.

Dates come from the commit log. A decision without a date was made before the history was clear enough to tell.

## Name and brand
- **2026-12-04 · Harry.** The platform will be called **Fledgeway**: a fledgling's way from first lesson to licence.
  - **Why:** Harry wanted an invented word that feels modern and professional, in plain aviation language (ForeFlight style), with no puns or acronyms. It also has to stay right when the app grows beyond the PPL (night rating, IR, CPL).
  - **Audience in mind:** UK student pilots, flying schools and qualified pilots. UK CAA first, EASA later. Working adults who study in short sessions.
  - **Checks done (2026-12-03, web search only):** nothing found using "Fledgeway", "Fledge Way" or "FledgeWay", and no UK company of that name.
    - Several unrelated businesses are called just "Fledge" (a startup accelerator, children's wellbeing, business networking, a dating app), none in aviation or training.
  - **Still to check (Harry):**
    - domains: fledgeway.com, .co.uk, .app
    - social handles
    - UK IPO and EUIPO registers, classes 9 and 41, for "Fledgeway" and "Fledge"
    - Companies House and the app stores
  - **Not renamed yet.** The app still says "PPL Study Hub". The rename (title, install name, icon text) is separate work on its own branch and PR, after Harry's checks.
  - **Rejected because they were already in use:**
    - Navora, Ailera, Aerlo, Navlo, Climbiq
    - Altivo, Strativo, Vectrel, Vecturo, Trimora
  - **Other shortlisted names:** Vocair, Alulix, Fledgair.

## Radio calls (CAP 413)
- **Harry.** On first contact the full callsign is required. Once the station has used the abbreviated callsign, the pilot may use it too. After first contact the station name is optional.
- **Harry.** A circuit call is callsign + position + intention. The runway is optional. A position report does not include QFE.
- **2026-12-04 · Default.** The phonetic alphabet is spelt the ICAO way everywhere, including "Juliett" in the random flights' callsigns.
- **Harry.** An overhead join needs "overhead" and "deadside descending", in either order.
- **Harry.** The aircraft type goes in:
  - the details call to a new unit
  - transit and joining requests
  - emergencies

  It does not go in taxi, line-up or circuit calls.
- **2026-11-30 · Harry.** The Ground taxi request and the Circuits line-up call keep requiring the aircraft type for now.
  - The app's own drills include the type in the taxi request; neither the drills nor the CAP 413 and Safety Sense 22 topics put it in line-up or "ready for departure" calls.
  - Not yet checked against CAP 413 itself: `www.caa.co.uk` is blocked from the cloud environment. Revisit once CAP 413 can be read (site allowed, or the PDF put in Drive).

## Voices and speech
- **Harry.** ATC voices are natural UK voices only, varied per station.
  - Default: Piper VCTK (about 95 MB, downloaded once).
  - Optional: Kokoro ("Richer").
  - Fallback: the tablet's en-GB voice.
- **Default.** Speech recognition runs Moonshine base on the device and records the whole call. The call ends after the quiet time (`FS.hold`) or when Done is pressed. If that is unavailable, Chrome's recogniser is used.
- **Harry.** Every flight ends with a transcript of every radio exchange, for feedback.

## Content
- **2026-11-26 · Harry.** The pressure rule of thumb is **30 ft per hPa** everywhere, with "(27 ft more precisely)" in brackets where it helps. Calculations use 30.
- **2026-11-28 · Default.** Content is stored as one JSON file per topic and checked by a lint on every build. A known wrong fact is added to `errata.json` so the lint catches it if it comes back. `lint_baseline.json` is now empty, so the content has no old lint debt.
- **2026-11-28 · Harry.** Every card and question has a `ref`. After each answer the app shows "From your note NN: ... / Show the note".
- **2026-11-06 · Harry.** A subject page lists topics from his notes first, in note-number order ("Your notes"). The CAA-guidance topics come after.
- **Harry.** Randomised scenarios stay inside their original lab, not in separate "random" entries.
- **Harry.** Quiz questions are written in the style of his textbooks' practice questions, but never copied word for word, because the repo is public.

- **2026-12-08 · Harry.** rtk 1.3.0 installed project-scoped by hand (its `rtk init -g` writes only to `~/.claude`, lost in cloud sessions): guarded Bash PreToolUse hook `rtk hook claude`, `.claude/RTK.md` imported from `.claude/CLAUDE.md`. Its hook auto-approves some read-only commands (e.g. `git status`) and leaves settings-denied commands alone (checked: pushes to `main`). Telemetry is off by default and stays off.
- **2026-12-08 · Harry.** Graphify (`graphifyy` on PyPI) installed project-scoped: skill in `.claude/skills/graphify/`, rules in `CLAUDE.md` and `.claude/CLAUDE.md`, three hooks in `.claude/settings.json` that nudge towards graph queries. The hooks are guarded (`command -v graphify ... || true`) so a fresh cloud session without the CLI isn't broken. The graph (`graphify-out/`, ~3.6 MB, rebuilt in seconds) is gitignored, not committed. It is code-only (AST); topic JSON and docs need `/graphify` with a model pass.
- **2026-12-07 · Harry.** Ground signals from older textbooks that are not in SERA App 1 or the Rules of the Air 2015 stay in the app, marked "older textbook signal" (the exam may still use them). Practice instrument approaches: no "competent observer" rule; the old wording is kept only as an "older textbooks" aside.
- **2026-12-07 · Harry.** Facts are checked against primary UK sources, now downloadable from cloud sessions (environment allows caa.co.uk, legislation.gov.uk and the UK AIP). Where sources disagree, the law and the UK AIP win over guidance (Skyway Code, Safety Sense), and guidance figures are labelled as guidance: the 10/30/45 min fuel reserves are the CAA's AMC to NCO.OP.125, the 10,000 ft oxygen limit is Safety Sense advice (the rule is NCO.OP.190). Every corrected fact gets an `errata.json` entry.
- **2026-12-07 · Harry.** Lessons for every topic ("Do the rest of the topics"). One lesson per topic, from its note sections only; a big topic may have more parts (Aerodromes has two). Each quick check comes from its own section's notes, so it never tests what hasn't been taught. Lessons go through the aviation-reviewer before shipping.
- **2026-12-07 · Harry.** Two facts from note 01 corrected ("fix them"): the **ANO 2016 is an Order in Council made under the Civil Aviation Act 1982**, not an Act of Parliament; **UK SERA and the UK Rules of the Air Regulations 2015 are separate** and both apply. Notes 01 and 02 and lesson 1 now say so, and `errata.json` blocks the old wording. Harry updates his Obsidian notes to match.
- **2026-12-07 · Harry.** A half-done lesson **reopens where he left off** (the section reached, or the lesson-check question, with earlier answers shown). Saved in progress (`S.lpos`), so it syncs; cleared when the lesson is finished.
- **2026-12-06 · Harry.** The lesson wrap-up has **no "Ask Claude" prompt** (removed at his request, after trying it on the tablet).
- **2026-12-06 · Harry.** On Today, a **lesson** replaces "read the note". Lessons are written ahead of time with Matt Pocock's `teach` skill (installed in `.claude/skills/teach`, because plugins don't install in cloud sessions) from a topic's notes and diagrams, and follow the lessons guide he gave (one section at a time with quick checks, a lesson check, a wrap-up with score, Next, Retake, primary source, reference and an Ask Claude prompt). (Defaults, stated to Harry:) one lesson per topic (more parts for big ones) in `src/lessons/`; Today shows the next unfinished lesson in course order and falls back to Today's reading when none is left; the topic step "Read the note" becomes "Take the lesson" where a lesson exists; reading the whole note stays on the topic page. Lesson questions have options with the same number of words. The guide's spaced-review "memory strength" is replaced by the topic's existing flashcard stats; finishing a lesson puts that topic's new cards first in daily review from the next day.
- **2026-12-06 · Default.** Lessons teach only what is in Harry's note. Where the aviation-reviewer says the note is wrong, the lesson leaves the claim out and it goes to BACKLOG "Waiting for Harry"; the note is changed only on his say-so.

## Design
- **2026-12-05 · Harry.** **Today's top area** (mock-up "After v2"): sync status and theme button sit at the top right of the brand row (sync as a compact "● Synced 4 Dec 23:27 ⟳" button, full wording in its label); a mini 7-bar week chart sits beside "Today"; the week's figures (answers + change on last week, days studied, cards secure, streak, quiz average when there is one) are one row between hairlines. No "Your week" card or streak pill on Today; Progress keeps its "Your week" card.
  - **Why:** the old header was cluttered on the phone; the new one is about 40% shorter, so the route starts higher.
  - **Default (5 Dec, later):** the app name is never cut. On phones the sync status goes on two short lines ("Tap to sync" / time); under 420 px the logo and name are a little smaller and the small sync icon is hidden.
  - **Default:** today's bar is marked in the accent blue, not magenta (magenta is only for the route and the 75% tick).
- **2026-12-05 · Harry.** **Labs areas are drop-downs**: Radio drills, Fly and talk, Look and decide, Plan and calculate, Games and challenges, each a collapsible header with a count. **All closed** when the app opens; **several can be open** at once. Open/closed is remembered only while the app is open (`ui.labOpen`), so coming back from a lab keeps your area open. Same `details.how` pattern as "How this hub teaches" on Today.
  - **Why:** the long Labs page made each area slow to reach.
- **2026-12-05 · Harry.** **Radio is merged into Labs**: five tabs (Today, Subjects, Practice, Labs, Progress). Labs is laid out by skill: Radio drills (listening toggle, warm up, say it right, build the call, quick questions, reference sheet), then Fly and talk (the radio flights *and* the radio scenarios together), then Look and decide, Plan and calculate, Games. Nothing removed.
  - **Why:** fewer tabs, and radio practice and flights belong together.
- **2026-12-05 · Harry.** **"Your week" sits at the top of Today**, above the route, so the week can be checked at a glance. "Closest to the pass mark" now takes the full width below the reading. Progress keeps its own copy of "Your week".
- **2026-12-04 · Harry.** Notes are read on **Today**, not in drop-downs. Today has a "Today's reading" leg and block: about **10 minutes** of notes a day, in **course order** (subject 1→9; within a subject his notes by number, then CAA-guidance topics; sections top to bottom), carrying on from the first unread section, with "Read more" to carry on. Subjects → topic → Read shows the same plain reader (every section open, read ones ticked). Diagrams sit under their section.
  - **Why:** reading one section at a time from a drop-down was hard going; a daily, ordered read fits short sessions on the tablet.
  - **How:** the build only generates the order (`RSEQ`); the text is rendered straight from the topic files, so nothing is rewritten. Reading progress is `S.rd` keyed on stable section ids and syncs; finishing every section of a topic ticks its "Read the note" step.
  - **Validation (Harry):** automated checks on every build plus an independent fact check of the first ~14 days (Air Law). Results in `docs-dev/READING_CHECK.md`; flagged facts are not changed until Harry confirms.
- **2026-12-04 · Default.** **Back (Android swipe, tablet gesture, browser button) moves back inside the app**, and leaves the app only from Today with nothing open.
  - Order: kneeboard open in a flight → closes it; a session (quiz, cards, lab, flight) → leaves it (a mock exam asks first); otherwise the previous screen, at its old scroll position.
  - Main tabs work like Android bottom tabs: switching tab doesn't build a trail, so back from any tab goes to Today. Screens under a tab (subject, topic, notes, cheat sheet, radio reference) stack, and an in-app Back button counts as a step back.
  - **Why:** Harry: the back swipe closed the app. Ask before changing the tab rule (the other option is retracing every tab visited).
- **2026-12-04 · Harry.** Keep the current app layout, structure and content; improve the look only. Rejected the Taxiway redesign (mock-up D). Refinements live in the "Refinement pass" CSS block at the end of `hub.html`: radii 16/12/round, one panel shadow, small text at 14 and 13.8 px only, switches as one pill with options 8 px apart, hover and press on every button.
- **2026-12-01 · Harry.** The bottom tab bar (tablet and phone) is a floating liquid-glass pill:
  - frosted, with a lens edge that bends what scrolls under its rim (Chrome only, `glassBar()`); other browsers get plain frost, and "reduce transparency" makes it solid
  - the current tab sits in a soft highlighted pill instead of the blue marker line
  - nothing else gets glass for now: page background, side rail, toasts and the kneeboard button stay as they were (Harry tried them on a trial page and chose only the bar)
- **2026-11-26 · Harry.** The app design is "Plotted route":
  - chart-paper greys, logo navy, airspace-blue accent
  - route magenta only for Today's route and the 75% pass mark
  - Barlow Semi Condensed headings with Barlow body text
  - Mock-up: `mockups/route/`.
- **2026-11-27 · Harry.** Diagrams use style B:
  - plain card, nothing overlapping
  - labels 11 px or more
  - aircraft facing the way they travel
  - puffy grey clouds
  - the circuit drawn like the overhead join

  Every diagram was converted to style B by 2026-11-27. How to draw one: the `ppl-diagram` skill.
- **Harry.** Spacing between buttons and tiles is generous (8 px or more), and nothing may overflow its card. A decision that is not a radio call uses option tiles, not the speech box.
- **Harry.** The app's branding uses no real aircraft brands.
- **Harry.** The logo is a GA aircraft in plan view: cream on navy `#16284A`, with a cobalt windscreen.

## Practice and progress
- **2026-12-08 · Harry.** **Today's route: "Quiz what you know" replaces the topic leg** (the first topic's "next step", which mostly offered "Recall the cards" for a whole deck). The leg is **10 untimed multiple-choice questions** from note sections that have a card **in review or secure**, never from new-only sections, mixed across topics, on the normal quiz screen (confidence rating, "From your note", wrong answers into Fix mistakes). Route: Daily review → Today's lesson / reading → Quiz what you know → Fix mistakes or a weak topic. The topic page keeps its four steps.
  - **Why:** "Recall the cards" was only done when every card was secure, so the leg stuck on one topic; finishing a lesson already feeds its cards into the daily review.
  - **Defaults (in the design Harry approved):** questions in Fix mistakes are left out; never or least recently answered first (`S.qa`, synced, later day wins); the leg shows from 5 eligible questions; done for the day only when a quiz is finished (ending part way doesn't count), back the next day; no Practice-tab button yet. These quizzes don't count as a topic's "Test yourself" or in subject readiness. Design: `docs-dev/specs/2026-12-08-quiz-what-you-know-design.md`.
- **Harry.** Mock exams use numbered question tiles. "Show right or wrong" (as I go / at the end) is a setting on the Practice page.
- **Default.** Progress is stored in browser storage per site. Progress → Save backup file / Restore from file. A restore *merges* progress and *replaces* settings.
- **2026-12-01 · Harry.** Progress is keyed on stable ids (`topicId/itemId`), not text. Ids are frozen; deleted items' ids are retired, never reused. Item ids = prefix + hash of the old text key (FNV-1a, low-order 6 base-36 digits), so the app computes the migration itself from a frozen 39-entry topic map instead of shipping a 50–80 KB table (Harry asked for this to be evaluated; chosen for size and because it stays correct for a device updated months later).
- **2026-12-01 · Harry.** Migration merges an old and a new copy of the same record without adding them up: cards with more reviews win, mistakes and cloze take the higher count, quiz/blurt histories keep each record max(count in either copy) times (records carry only a day, so a genuine same-day repeat looks identical). New quiz/blurt records carry `t` (ms) and match by `t`. Untouched progress is kept once in `ppl-hub-v1-premig` (not synced).
- **(until 2026-12-01) Default.** Progress was keyed on topic name + question text, so renaming or rewording reset progress.
- **2026-12-04 · Default (ask before changing).** One mock exam is one record in `S.mock` (`sub` = subject, or −1 for all subjects). All-subjects mocks no longer count towards a single subject's mock best or readiness. Older split records stay as they are.
- **2026-12-04 · Default (ask before changing).** A session (quiz, mock, review, lab) gets its own browser history entry, so the Android back gesture ends the session rather than closing the app. During an unfinished mock it asks first.

## Sync between devices
- **Harry.** Sync uses a Google Drive `appDataFolder` file, `ppl-hub-sync.json`, through the Google Identity Services token flow. There is no backend, so a token lasts 1 hour; "Tap to sync" reconnects.
  - Only progress (`ppl-hub-v1`) syncs. Device settings don't.
  - The merge is three-way, against the last synced copy:
    - counters add
    - histories are combined
    - for a card, the version with the most reviews wins
    - deletions carry over
  - `SYNC_CID` is the OAuth web client ID in Harry's Google Cloud project "PPL Study Hub". The project is in Testing mode, with origin `https://harrysharpbsc.github.io` and Harry as the test user. Test: `t_sync.py`.

## Process
- **2026-12-04 · Harry ("implement step 1 fixes").** The installed app opens from its saved copy (cache-first `sw.js`). It fetches the page in the background and, if it changed, shows "Update ready: tap to reload"; otherwise a new version shows on the next launch. Before this, every launch downloaded the whole page when online.
- **2026-12-04 · Harry.** The `logo-design` plugin (marketplace `kaankiziltug/logo-design-skill`) is enabled in `.claude/settings.json` for every cloud session. It is installed as a plugin, not copied into `.claude/skills/`, because it carries 1,432 trademarked third-party logos (12 MB) that shouldn't sit in this public repo. (Default, ask before changing:) any logo or app icon made with it follows house rules: no real aircraft brands, colours from the `:root` tokens; library logos are for study only, never copied.
- **2026-12-04 · Harry.** The `ponytail` plugin (marketplace `DietrichGebert/ponytail`) is enabled in `.claude/settings.json` for every cloud session. (Default, ask before changing:) house rules (CLAUDE.md, GUIDELINES, the skills) win where its "smallest change" advice disagrees; say "stop ponytail" to turn it off for a session.
- **2026-12-02 · Harry.** `main` is protected by the GitHub ruleset "protect main" (Settings → Rules → Rulesets): changes only through a pull request (0 approvals, since PRs show as Harry's own), the **`check`** status (Check workflow) must pass, branches needn't be up to date, no force pushes or deletion, no bypass for anyone. Claude can read but not change repo settings from cloud sessions (the session proxy refuses), so Harry edits the ruleset.
- **2026-12-02 · Harry.** The `ui-ux-pro-max` plugin (UI/UX design guidance; marketplace `nextlevelbuilder/ui-ux-pro-max-skill`) is enabled in the project's `.claude/settings.json`, so every cloud session has it. (Default, ask before changing:) it is advice only; house rules (GUIDELINES, style B diagrams, `:root` colour tokens) win where it disagrees.
- **2026-12-04 · Harry.** Matt Pocock's skills (`mattpocock-skills`, marketplace `mattpocock/skills` on GitHub) are enabled in the project's `.claude/settings.json`, so every cloud session has them (e.g. `/setup-matt-pocock-skills`, `grill-me`, `tdd`). (Default:) the `ppl-*` skills and house rules win where they disagree; shipping stays `ppl-ship`.
- **2026-12-02 · Harry.** `radio.js` is linted but has no `ref`s for now. Structural problems and known wrong facts are build errors; a guessable RT facts question (right option clearly longest) and a thin `why` are warnings until a content review fixes them. Length isn't checked on read-backs, calls or scenarios, where the complete answer is longer by design.
- **2026-12-02 · Harry.** Print-only tests stay as they are for now; `tests/run.py` labels them NO SIGNAL instead of PASS, and converting them is in BACKLOG "Next". The tests CI runs all fail properly.
- **2026-12-02 · Default.** CI (`.github/workflows/check.yml`) runs on every PR and push to `main`: build, `docs/index.html` must match the source, then `run.py ci` with the model CDNs blocked. A red Check is fixed before merging.
- **2026-12-02 · Default.** Uncaught errors are logged on the device only (`ppl-errlog`, last 20, never synced), with a toast at most once a minute and an Error log card on Progress (5 newest, Copy, Clear) that appears only when there is something to show.
- **2026-12-01 · Harry.** Shipping is a pull request to `main`, merged on Harry's say-so. Claude never pushes to `main` directly; `.claude/settings.json` denies it. (Before this, pushing to `main` was shipping.) Suggested: protect `main` on GitHub too.
- **2026-12-01 · Harry.** The project memory lives only in committed files: `SESSION_LOG.md` (last 10 entries in full, older ones summarised in `SESSION_LOG_ARCHIVE.md`) and `DECISIONS.md`. No reliance on `~/.claude`, `CLAUDE.local.md` or auto-memory, because cloud sessions start from a fresh clone. A SessionStart hook prints a brief (branch, unmerged `claude/*` branches, last log entries, BACKLOG "Now", coverage, skills); a session checks unmerged `claude/*` branches before new work.
- **2026-12-01 · Harry.** Development docs stay in `docs-dev/`, never `docs/` (Pages publishes `docs/`). New: `AUDIT.md`, `ARCHITECTURE.md`, `CONTENT_SCHEMA.md` (replaces the detail in `src/content/README.md`), `QUESTION_WRITING_GUIDE.md`, `SYLLABUS.md`. The roadmap is folded into `BACKLOG.md` as Now / Next / Later; there is no `ROADMAP.md`.
- **2026-12-01 · Harry.** BACKLOG "Now" order: quiz-format doc fix, `settings.json`, stable item IDs with a progress-preserving migration (scheme shown to Harry first, plus a test), CI, global error handler, `tests/run.py`, `radio.js` under the lint. Search, per-subject mocks and accessibility are "Next".
- **2026-12-01 · Harry.** The CAA syllabus list and the per-subject mock exam figures stay "TBC — needs CAA source" until Harry supplies the CAA material. Claude doesn't fill them from memory.
- **2026-12-01 · Harry.** Skills: existing ones are extended rather than duplicated (`ppl-scans` covers adding a topic by hand; `ppl-content-review` covers `radio.js` and calls the `aviation-reviewer` agent). New: `ppl-questions`, `ppl-rt-scenario`, `ppl-ship`.
- **2026-12-01 · Harry.** Google Drive folder IDs are not kept in the repo (it is public). Skills look folders up by title each session and keep IDs in the scratchpad.
- **Harry (until 2026-12-01).** Pushing to `main` was shipping; replaced by pull requests (above). Changes he hasn't approved go on a branch. A new or changed diagram always goes through a review page on a branch first.
- **Harry.** Monetisation is shelved until the notes are finished.
- **Harry.** The older claude.ai artifact "PPL(A) Revision" must not be overwritten. The claude.ai artifact of this hub has been replaced by the Pages site.
- **2026-11-30 · Harry.** Development notes live in `docs-dev/`: this file, `SESSION_LOG.md`, `CODEMAP.md`, `GUIDELINES.md`, `TESTING.md` and `BACKLOG.md`. Each session reads and updates them, as `CLAUDE.md` says.
