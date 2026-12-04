# Session log

This is memory between Claude sessions.
- **At the start of a session,** read "Current state" and the latest entry.
- **Before the final push,** add an entry at the top of "Entries" and update "Current state".
- **Keep the last 10 entries in full.** Summarise older ones into `SESSION_LOG_ARCHIVE.md` (newest first). The `ppl-ship` skill does this.
- This file and `DECISIONS.md` are the project memory: cloud sessions start fresh, so nothing else carries over.

An entry has: date · branch · what was done (commits) · left to do · questions for Harry.

## Current state (updated 2026-12-04)
- **Live on `main`:**
  - Air Law notes 01–16 with style B diagrams; "From your note" source lines; one JSON file per topic with a content lint
  - the "Plotted route" design, Drive sync, Piper/Kokoro voices, Moonshine speech recognition, glass tab bar
  - Claude context, docs and skills (PR 1); stable ids (PR 2a); CI, error log, `tests/run.py`, `radio.js` lint (PR 2b)
  - `main` protected: PR + green `check` required (ruleset "protect main")
  - the design refinement pass and mock-up E, `mockups/refined/` (PR #6)
- **On a branch, waiting for review:** `claude/elegant-mayer-ryi9qv` = PR #3 (another session): `ui-ux-pro-max` plugin. Opened before CI, so it has no `check` result: needs `main` merged in (or closing) before it can merge.
- **Blocked:** CAP 413 can't be fetched (`www.caa.co.uk` blocked). Syllabus list and per-subject mock figures wait for Harry's CAA material.
- **Name:** the platform will be called **Fledgeway** (DECISIONS, 2026-12-04). It isn't renamed yet: Harry's domain and trademark checks come first.
- **Next likely work:** a new subject from scans; radio facts review; converting print-only tests.

## Entries

### 2026-12-04 (late) · `claude/trusting-feynman-tqer5c` → branch (PR when Harry says)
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
- **Questions:** open a PR for this branch?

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

### 2026-12-04 · `claude/affectionate-rubin-jd4rnz` → branch only (no PR yet)
- **Done:** new design draft, mock-up D "Taxiway" (`mockups/taxiway/`): aerodrome signage as the app's wayfinding (location / direction / mandatory signs, holding-point marking before mock exams), Archivo font, concrete/asphalt themes. Today, quiz with feedback, Air Law subject page and the Rules of the Air note, built from real content; progress is sample data. Harry picked the direction from three (Taxiway signs, Circular, Logbook). Direction notes in `.impeccable/surfaces/taxiway.md`.
- **Tests:** screenshots at 430, 800 (light and dark) and 1280 px; no console errors; no overflow. Live app untouched, so no app tests run.
- **Left:** Radio, Labs, Progress screens if he likes it. The design tool's launcher wouldn't run in this session, so its automated checks and reviewer weren't used.
- **Questions:** drop magenta and the glass bar? Keep or recolour the logo? Open a PR for the mock-up? The two older mock-up branches (`brave-sagan`, `nice-hopper`) are still unmerged.

### 2026-12-02 (evening) · `claude/magical-cray-h55fj3` (reset to `main` after PR 2b merged) → PR
- **Done:** PR 2b merged; its first Check runs (PR and push to `main`) were green in under 3 minutes. Branch protection: the API call to create the ruleset was refused by the session proxy (twice, also after Harry reconnected GitHub), so Harry created "protect main" in GitHub settings; read back and corrected with him (it was saved disabled, without the `check` status, and with "extra approval for unattributed changes" on). Now active and correct. Recorded in DECISIONS; BACKLOG "Now" cleared.
- **Tests:** none needed (docs only); this PR's own Check run proves the ruleset requires `check`.
- **Left:** PR #3 needs `main` merged in or closing (Harry's call). Next work from BACKLOG "Next".
- **Questions:** the two old 4 Nov branches; recovering the 14 orphaned Aviation Law cards.

### 2026-12-02 · `claude/magical-cray-h55fj3` (reset to `main` after PR 2a merged) → PR 2b
- **Done:**
  - `radio.js` lint in `content.py` (`load_radio` via node, `lint_radio`), run by every build; `t_content` self-tests every radio rule. Today: 0 errors, 9 guessable RT facts + 7 thin `why`s as warnings (Harry: lint only, warnings for now).
  - Error log: global `error` / `unhandledrejection` handler, `ppl-errlog` (last 20, device only), toast once a minute, Progress → Error log card (5 newest, Copy, Clear).
  - `tests/run.py` (groups, PASS / FAIL / NO SIGNAL, logs); `t_smoke`/`t_min` share `_smoke.py` and now fail on real errors (`PPL_BLOCK_CDN=1` blocks model hosts); `t_ids`, `t_idsync`, `t_sec3`, `t_sync` exit 1 on failure; `t_idsync`'s old version pinned to `24b2600`.
  - CI: `.github/workflows/check.yml` (build, `docs/index.html` up to date, `run.py ci`, logs as artifact).
  - Docs: CLAUDE, GUIDELINES, TESTING (runner, CI), CONTENT_SCHEMA (radio lint), ARCHITECTURE, CODEMAP, DECISIONS, BACKLOG, `ppl-ship`.
- **Tests:** `run.py ci` locally: all 12 PASS (after CODEMAP). `t_err` ALL PASS (430/800/1280, light and dark). `t_smoke` proven to fail on an injected error (exit 1, also caught by the app's error log). CI's first run: see the PR.
- **Found:** `t_smoke.py` and `t_min.py` were identical copies; about 50 tests only print (now NO SIGNAL).
- **Left:** branch protection (Harry, in GitHub settings); radio facts review; converting print-only tests.
- **Questions:** PR #3 (ui-ux-pro-max plugin) is open from another session: Harry to review it. Whichever of #3 and PR 2b merges second needs `main` merged in.

### 2026-12-02 · `claude/elegant-mayer-ryi9qv` → PR (see below)
- **Done:** at Harry's request, added the `ui-ux-pro-max` plugin (UI/UX design guidance) and its marketplace (`nextlevelbuilder/ui-ux-pro-max-skill`) to `.claude/settings.json` (`extraKnownMarketplaces`, `enabledPlugins`), so future sessions load it. No app code changed.
- **Tests:** `t_content` PASS, `t_codemap` PASS, settings JSON valid. Build and `t_smoke` not run (no source change). Plugin installed by hand in this session; that it loads from project settings in a fresh session is not yet seen.
- **Left:** check the plugin's skills appear in the next session's skill list. PR 2a / 2b as before.
- **Questions:** none.

### 2026-12-01 (late) · `claude/magical-cray-h55fj3` (restarted from `main` after PR 1 merged) → PR 2a (draft)
- **Done:**
  - Stable ids: every topic (`id`), section (`[heading, bullets, sid]`), card and MCQ (`id`) has a frozen id; progress keys are now `topicId/itemId`. No text changed in any topic file.
  - `content.py`: `H` (FNV-1a → 6 base-36 chars), `assign_ids` (`--assign-ids`, one-off `--migrate-ids`), `check_ids` (missing/duplicate/retired/lock). Files: `ids_lock.json`, `topic_map.json` (frozen), `retired_ids.json`, `id_exceptions.json` (empty: no collisions).
  - `hub.html`: `idMigrate` on load, backup restore and every sync copy; safety copy `ppl-hub-v1-premig`; new quiz/blurt records carry `t`; own cards get `u`+timestamp+random ids (migrated ones a deterministic id so two devices agree); mistakes list looks questions up by id.
  - Tools: `drift.py` no longer unpacks sections as pairs (would have broken), `assemble.py` assigns ids, `content.load()` honours a changed `ROOT`.
  - Tests: `t_ids.py`, `t_idsync.py` (old version from `origin/main` vs this one), `t_sec3.py`; helpers `_variant.py`, `check_backup.py`.
  - Docs: CLAUDE decision 1, GUIDELINES, CONTENT_SCHEMA (stable ids section), ARCHITECTURE, CODEMAP, TESTING, DECISIONS, skills.
- **Tests:** `t_ids` ALL PASS (1,505 old keys hash the same in Python and JS; every old key migrates; stats identical for all 39 topics; renamed topic; old backup), `t_idsync` ALL PASS, `t_sec3` ALL PASS (156 views × 3 shapes), `t_content`, `t_codemap`, `t_assemble`, `t_drift`, `t_md2sec`, `t_sync`, `t_backup`, `t_prog`, `t_ref`, `t_mock`, `t_caa`, `t_stb`, `t_secdg`, `t_kb`, `t_wx`, `t_scan`, `t_dark`: pass. `t_smoke`/`t_min`/`t_labs1`: only the blocked CDN errors. `t_sp`: the old 6 px Tapping/Speaking note.
- **Real-data check:** Harry's tablet backup (synced first, so it includes the phone): cards 101→101, mistakes 4→4, quiz records 24→24, steps 8→8; per-topic stats identical for all 5 studied topics; same-day repeats kept. 14 orphaned cards (Aviation Law "Article N?" cards etc.), orphaned since the 28 Nov rewording (`2841dde`), not by this change; kept untouched. File read from the upload only, never stored or committed.
- **Left:** PR 2b. Optional: recover the 14 orphaned cards' progress with a confirmed old→new wording table.
- **Questions:** Harry: reopen the app on tablet and phone after merge; recover the 14 orphaned cards?

### 2026-12-01 · `claude/magical-cray-h55fj3` → PR 1
- **Done:**
  - Read-only audit of the repo: `docs-dev/AUDIT.md` (features, coverage, data consistency, quality, workflow, tech debt, priorities).
  - Claude context: `CLAUDE.md` rewritten (repo-only memory, PR shipping, 10 key decisions inline, skill index, correct quiz format); `.claude/settings.json` (SessionStart brief, allowlist, no direct pushes to `main`); `.claude/hooks/session_start.py`.
  - New docs: `ARCHITECTURE`, `CONTENT_SCHEMA`, `QUESTION_WRITING_GUIDE`, `SYLLABUS` (+ `src/syllabus.py`), `SESSION_LOG_ARCHIVE`; roadmap folded into `BACKLOG` (Now / Next / Later).
  - Skills: new `ppl-questions`, `ppl-rt-scenario`, `ppl-ship`; `ppl-scans` (hand-added topics, PR shipping) and `ppl-content-review` (`radio.js`, reviewer agent) extended. Agent: `aviation-reviewer`.
  - Drive folder IDs removed from the public skills (still in git history).
- **Tests:** `build.py` (output unchanged), `t_content` PASS, `t_codemap` PASS, `t_smoke` (only the known blocked jsdelivr errors). Hook run by hand: 1.5 s with fetch, 0.1 s in a clean clone, exit 0 with missing files and outside git. New skills: their commands were dry-run; they were not pressure-tested with subagents.
- **Left:** PR 2 (stable IDs + migration, CI, error handler, `tests/run.py`, `radio.js` lint).
- **Questions:** delete the two old 4 Nov branches (`claude/determined-dijkstra-gvweuk`, `claude/fervent-hopper-q965dd`)? Protect `main` on GitHub? CAA material for the syllabus and mock figures.

Older history: `SESSION_LOG_ARCHIVE.md`.
