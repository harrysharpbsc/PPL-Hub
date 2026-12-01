# Session log

This is memory between Claude sessions.
- **At the start of a session,** read "Current state" and the latest entry.
- **Before the final push,** add an entry at the top of "Entries" and update "Current state".
- **Keep the last 10 entries in full.** Summarise older ones into `SESSION_LOG_ARCHIVE.md` (newest first). The `ppl-ship` skill does this.
- This file and `DECISIONS.md` are the project memory: cloud sessions start fresh, so nothing else carries over.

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
- **On a branch, waiting for review:** `claude/magical-cray-h55fj3` (PR 1: audit, Claude context, docs, skills, session brief hook; no app code changed).
- **Shipping is now a PR to `main`**, merged on Harry's say-so (decided 1 Dec).
- **Blocked:** CAP 413 can't be fetched (`www.caa.co.uk` is blocked from the environment). Syllabus list and per-subject mock figures wait for Harry's CAA material.
- **Next likely work:** PR 2 (BACKLOG "Now" 3–7): show Harry the stable-ID scheme and migration plan first.

## Entries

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

Older history: `SESSION_LOG_ARCHIVE.md`.
