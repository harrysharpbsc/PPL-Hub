# Session log

This is memory between Claude sessions.
- **At the start of a session,** read "Current state" and the latest entry.
- **Before the final push,** add an entry at the top of "Entries" and update "Current state".
- **When there are more than about 30 entries,** move the oldest to `SESSION_LOG_ARCHIVE.md`.

An entry has: date · branch · what was done (commits) · left to do · questions for Harry.

## Current state (updated 2026-12-01)
- **Live on `main`:**
  - Air Law notes 01–16 with style B diagrams
  - "From your note" source lines after answers
  - one JSON file per topic, with a content lint (no old lint debt)
  - the "Plotted route" design
  - Drive sync
  - Piper/Kokoro voices and Moonshine speech recognition
  - floating liquid-glass tab bar (1 Dec)
- **On a branch, waiting for review:** nothing.
- **Blocked:** CAP 413 can't be fetched (`www.caa.co.uk` is blocked from the environment).
- **Next likely work:** the leg-based redesign (written design next, see `BACKLOG.md`), or new scans for the other subjects (`ppl-scans`).

## Entries

### 2026-12-01 · `claude/nifty-bohr-jdwbqg` → `main`
- **Done:**
  - Redesign brainstorm with Harry: leg-based learning (read, questions, cards; unlock on learning) and a liquid-glass look. Mock-ups and a clickable prototype published as claude.ai artifacts (not in the repo). Harry chose "Daylight chart" by day, "dusk cockpit" at night.
  - Trial pages of the live app with glass added; Harry chose only the bottom tab bar.
  - Shipped the floating glass tab bar in `src/hub.html` (CSS plus `glassBar()`).
- **Tests:** `t_smoke`, `t_codemap`, `t_scan`, `t_scan2`, `t_sp`, `t_mock`, `t_dark` run. Only errors: the blocked jsdelivr voice-model downloads (sandbox). `t_sp`'s "Tapping/Speaking 6 px" note was already there before this change.
- **Left:** written design and plan for the leg-based redesign (see `BACKLOG.md`).
- **Questions:** none.

### 2026-11-30 (later) · `main`
- **Done:**
  - Summarised the app's latest changes for Harry.
  - Merged the `docs-dev/` notes to `main`.
  - Checked the study material on the aircraft type in taxi and line-up calls: the drills include it in the taxi request but not in line-up calls.
- **Decided:** keep the type required in both calls for now (Harry).
- **Blocked:** CAP 413 couldn't be read, because `www.caa.co.uk` is blocked from the environment.
- **Left:** check CAP 413 once it is readable (see `BACKLOG.md`).

### 2026-11-30 · `claude/amazing-franklin-j6aqv4`
- **Done:**
  - Added `docs-dev/` with `SESSION_LOG`, `DECISIONS`, `CODEMAP`, `GUIDELINES`, `TESTING` and `BACKLOG`, plus `tests/t_codemap.py` (checks the code map lists every file).
  - Slimmed `CLAUDE.md` to point at these files.
  - Updated `README.md`.
- **Left:** nothing. Harry approved, and it was merged to `main` the same day.
- **Questions:** none left (see the later entry).

### Before this log (summary of the git history)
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
