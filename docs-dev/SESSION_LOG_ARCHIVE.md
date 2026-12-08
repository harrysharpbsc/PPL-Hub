# Session log archive

Summaries of session log entries older than the last 10, newest first. `SESSION_LOG.md` keeps the last 10
in full; the `ppl-ship` skill moves older ones here as 1–3 line summaries (date · branch · what was done,
any decision).

## Summaries

### 2026-12-05 (afternoon) · `claude/tender-goldberg-adjt3e` → PR (see Current state)
- **Done:** cleaner Today header (mock-up "After v2"): brand row with sync chip and theme, mini week chart beside the title, week figures row; `weekCard` only on Progress; new `t_todaytop.py`.

### 2026-12-05 (later) · `claude/tender-goldberg-adjt3e` → PR #16
- **Done:** each Labs area became a drop-down (all closed on open, several open at once); new `t_labacc.py`; Labs-clicking tests open the areas first.

### 2026-12-05 · `claude/tender-goldberg-adjt3e` → PR (see Current state)
- **Done:** Radio tab merged into Labs (laid out by skill); "Your week" moved above Today's route. `t_back` and tab lists updated; layout checked at 430/800/1280.

### 2026-12-04 (late night) · `claude/epic-dirac-bzjmxw` → PR (see Current state)
- **Done:** Harry deleted all outstanding branches (the session proxy refused my deletes, so he did it on GitHub). Then: notes moved onto Today (Harry chose course order, ~10 min a day, same reader under Subjects, fact check of the first fortnight).

### 2026-12-04 (night) · `claude/trusting-johnson-jh04d1` → PR #12
- Installed the logo-design skill as a plugin in `.claude/settings.json` (not copied in: it ships trademarked logos that shouldn't be in this public repo).

### 2026-12-04 (night) · `claude/brave-curie-s89t5h` → PR #11
- The back swipe closed the app: added an in-app back stack (`navStack`, `navPush`, `hsSync`), so back goes to the previous screen and leaves the app only from Today.

### 2026-12-04 (late) · `claude/trusting-feynman-tqer5c` → PR #10
- Reviewed PR #8 and merged `main` into it; measured startup on a simulated slow tablet (first screen 0.8–1.05 s) and made startup faster (diagrams built when first shown, among others), with code-review fixes.

### 2026-12-04 (evening) · `claude/stoic-meitner-gajzqm` → PR #8
- Added the `ponytail` plugin ("smallest complete change" mode, marketplace `DietrichGebert/ponytail`) to `.claude/settings.json`. (Plugins don't install in cloud sessions, found 6 Dec.)

### 2026-12-04 (evening) · `claude/lucid-albattani-n6uahv` → PR #9
- Enabled Matt Pocock's skills plugin (`mattpocock-skills@mattpocock`) in `.claude/settings.json`. (On 6 Dec it turned out plugins don't install in cloud sessions; `teach` was copied into `.claude/skills`.)

### 2026-12-04 · `claude/keen-bardeen-27hvr7` → PR (see below)
- …

### 2026-12-04 (later) · `claude/affectionate-rubin-jd4rnz` → branch only
- Refinement pass at the end of the CSS in `hub.html` (one radius scale, one panel shadow, two small-text sizes, focus rings, `--ink-3` darkened for contrast); later shipped in PR #6.

### 2026-12-04 · `claude/affectionate-rubin-jd4rnz` → branch only
- Design mock-up D "Taxiway" (`mockups/taxiway/`): aerodrome signage as wayfinding; not adopted (branch later deleted by Harry).

### 2026-12-02 (evening) · `claude/magical-cray-h55fj3` → PR
- PR 2b merged; Harry created the "protect main" ruleset (PR + green `check`) after the session proxy refused the API call; read back and corrected with him.

### 2026-12-02 · `claude/magical-cray-h55fj3` → PR 2b
- `radio.js` lint, error log (`ppl-errlog`, Progress → Error log), `tests/run.py` with PASS / FAIL / NO SIGNAL, CI workflow `check.yml`; `t_smoke`/`t_min` now fail on real errors.

### 2026-12-02 · `claude/elegant-mayer-ryi9qv` → PR #3
- Added the `ui-ux-pro-max` plugin (marketplace `nextlevelbuilder/ui-ux-pro-max-skill`) to `.claude/settings.json`; advice only, house rules win.

### 2026-12-01 (late) · `claude/magical-cray-h55fj3` → PR 2a
- Stable ids: every topic, section, card and MCQ got a frozen id; progress keyed on `topicId/itemId` (`content.py` `H`/`assign_ids`/`check_ids`, `idMigrate` in `hub.html`). Tests `t_ids`, `t_idsync`, `t_sec3`. Checked against Harry's real tablet backup: nothing lost.

### 2026-12-01 · `claude/magical-cray-h55fj3` → PR 1
- Repo audit (`docs-dev/AUDIT.md`); `CLAUDE.md` rewritten (repo-only memory, PR shipping, key decisions); skills and the aviation-reviewer agent set up.

### 2026-12-01 · `claude/nifty-bohr-jdwbqg`
- Redesign brainstorm (leg-based learning, liquid glass); shipped only the floating glass tab bar. Leg-based redesign plan left in BACKLOG.

### 2026-11-30 (later) · `main`
- Merged `docs-dev/` to `main`. Decided (Harry): keep the aircraft type in the taxi and line-up calls until checked against CAP 413 (blocked: `www.caa.co.uk`).

### 2026-11-30 · `claude/amazing-franklin-j6aqv4`
- Added `docs-dev/` (SESSION_LOG, DECISIONS, CODEMAP, GUIDELINES, TESTING, BACKLOG) and `tests/t_codemap.py`; slimmed `CLAUDE.md`; updated `README.md`. Merged the same day.

### Before the session log (summary of the git history)
- **2026-11-28:**
  - Content moved to one JSON file per topic, checked by a lint.
  - Every card and question got a source `ref` and a "From your note" line.
  - Notes converter and vault drift check.
  - `ppl-content-review` skill.
- **2026-11-27:**
  - Every diagram converted to style B and signed off by Harry.
  - Air Law notes 08–16 imported.
  - `ppl-scans` skill.
- **2026-11-26:**
  - "Plotted route" design applied.
  - 30 ft per hPa rule.
  - Test suite fixed to run from `src/`.
- **2026-11-24:** Air Law 05 Altimeter Setting Procedures, 06 Airspace and 07 ATS added; Aerodromes and altimeter figures redrawn.
- **2026-11-06 to 2026-11-07:**
  - Aerodromes topic added.
  - Diagrams placed inside their note sections.
  - Topics ordered by note number.
