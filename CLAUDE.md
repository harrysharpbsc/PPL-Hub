# PPL Study Hub — instructions for Claude

UK CAA PPL(A) revision app for Harry (student pilot): notes, flashcards, quizzes, mock exams, radio practice
with spoken ATC, labs and diagrams, for all 9 theory subjects. One self-contained web page, served by GitHub
Pages at **https://harrysharpbsc.github.io/PPL-Hub/** and installed on his Samsung Galaxy Tab (Chrome).

## Memory: the repo is the only memory
- Cloud sessions start from a fresh clone. **Don't rely on `~/.claude`, `CLAUDE.local.md` or auto-memory**:
  anything a later session needs goes in a committed file.
- Project memory = `docs-dev/SESSION_LOG.md` (what happened, what's left) + `docs-dev/DECISIONS.md` (what was decided and why).
- The SessionStart hook (`.claude/hooks/session_start.py`) prints a brief: branch, unmerged `claude/*`
  branches, the last 3 log entries, BACKLOG "Now", coverage, skills.

## Start and end of every session
- **Start:**
  - read the brief, then "Current state" and the latest entry in `docs-dev/SESSION_LOG.md`
  - **check for unmerged `claude/*` branches before starting new work**: one may be unfinished work
    waiting for Harry. Ask him rather than redoing or overwriting it.
  - skim BACKLOG "Now"; read `DECISIONS.md` before changing behaviour
- **End:** follow the **`ppl-ship`** skill. It writes the session log entry (keeping the last 10 entries,
  older ones summarised into `SESSION_LOG_ARCHIVE.md`), records decisions, moves BACKLOG items, updates
  CODEMAP, runs the tests and opens the PR.

## Working with Harry
- British English, plain language, short reports: what changed and what he should look at.
- He works on the tablet in portrait (~800 px), sometimes a phone (~430 px), sometimes desktop. Check all three.
- **Shipping is a pull request to `main`.** Work on a branch, push it, open a PR; Harry reviews and it
  merges on his say-so (Pages redeploys in a minute or two). Never push to `main` directly
  (`.claude/settings.json` denies it).
- "Just check" or "don't apply" = investigate and report only.
- **Never invent aviation facts.** If unsure, flag it ("TBC — needs source") rather than guess. Where he
  has promised material (CAA syllabus, mock exam figures), wait for it.
- "Is this right?" → cite the source: CAP 413 / Safety Sense 22 (radio), UK ANO, SERA, ICAO (air law).
  Point out UK vs ICAO differences.

## Key decisions (all of them, with dates and reasons: [docs-dev/DECISIONS.md](docs-dev/DECISIONS.md))
1. **Progress is keyed on stable ids** (`topicId/itemId`, Dec 2026). Topics, sections, questions and card
   fronts can be renamed, reworded and reordered freely. **Never edit or reuse an `id`**; new items get one
   from `python3 content.py --assign-ids`; a deleted item's id goes in `retired_ids.json`.
2. **Radio calls (CAP 413):** full callsign on first contact; circuit calls = callsign + position +
   intention; aircraft type only in the details call to a new unit, transit/joining requests and
   emergencies. Exception for now: the Ground taxi request and Circuits line-up keep the type (Harry,
   30 Nov, until checked against CAP 413).
3. **Pressure:** 30 ft per hPa everywhere, "(27 ft more precisely)" in brackets where it helps. Calculations use 30.
4. **Every card and question has a `ref`** (note section + rule); the app shows "From your note NN" after each answer.
5. **Diagrams: style B only** (signed off 27 Nov), drawn with the `ppl-diagram` skill, reviewed on a branch first.
6. **Spacing:** 8 px or more between buttons and tiles; nothing overflows its card. Decisions that are not
   radio calls use option tiles, not the speech box.
7. **Never copy textbook text or practice questions word for word** (the repo is public). Write your own in the same style.
8. **Voices:** natural UK voices only, varied per station. Every flight ends with a transcript.
9. **Sync:** only progress (`ppl-hub-v1`) syncs, via Google Drive `appDataFolder`. Settings don't.
10. **Don'ts:** no real aircraft brands in the app's branding; monetisation is shelved; randomised scenarios
    stay inside their lab entry; never overwrite the old claude.ai artifact "PPL(A) Revision".

## Rules for every change (imported)
@docs-dev/GUIDELINES.md

## Content format (imported)
@docs-dev/CONTENT_SCHEMA.md

Quiz items in the JSON source are objects: `{"q", "o": [4 options], "a": index, "why", "ref"}`. (The
generated JS turns them into `[q, o, a, why, ref]` arrays; never edit the generated arrays.) Options are
shuffled at run time, so never write "all of the above". How to write good ones:
[docs-dev/QUESTION_WRITING_GUIDE.md](docs-dev/QUESTION_WRITING_GUIDE.md).

## Skills (`.claude/skills/`) and when to use them
| Skill | Use when |
|---|---|
| `ppl-scans` | Harry adds textbook scans to Drive ("PPL book scans"): notes, topics, diagrams, review. Also adding a topic by hand. |
| `ppl-notes-sync` | Harry says he edited his Obsidian notes, or before a scans batch. |
| `ppl-questions` | Writing new cards or MCQs for an existing topic or section. |
| `ppl-content-review` | After any card/question change, or when Harry says a question is wrong, unfair or guessable. |
| `ppl-diagram` | Any diagram work. |
| `ppl-rt-scenario` | Adding or changing a radio drill, fly-and-talk flight or `radio.js` item. |
| `ppl-ship` | End of every session: tests, docs, session log, PR. |
| `teach` | Writing a lesson (`src/lessons/`) from a topic's notes and diagrams. Workspace and how it maps to the app: `docs-dev/teach/README.md`. |

Agent `.claude/agents/aviation-reviewer.md`: independent, read-only fact check of cards and questions
against UK sources (used by `ppl-content-review`).

## Where things are (details: [CODEMAP](docs-dev/CODEMAP.md), [ARCHITECTURE](docs-dev/ARCHITECTURE.md))
- `src/hub.html`: shell, all CSS, core app (Today, Subjects, Practice, Labs (radio drills included), Progress), quiz/mock
  engine, backup and sync, in one IIFE.
- `src/content/<NN-subject>/<seq>-<slug>.json`: one topic per file; linted on every build.
- `src/labs*.js`: labs and diagrams, concatenated in filename order (a file can only use earlier files' globals).
- `src/lessons/<NN>-<lessonId>.json`: lessons (Today's lesson), written with `teach`; linted on every build.
- `src/radio.js`: radio drill bank (`RB`). `src/syllabus.py`: coverage report.
- `docs/` = **the published site**. `docs/index.html` is generated: never edit it. **Never put dev docs in
  `docs/`**: they would be public. Dev docs live in `docs-dev/`.
- `tests/`: Playwright and lint scripts, run from `src/` via `tests/run.py`. Which to run: [TESTING](docs-dev/TESTING.md).
- `.github/workflows/check.yml`: CI on every PR (build, `docs/index.html` up to date, `run.py ci`). Must be green before merging.
- Errors on Harry's devices are logged to `ppl-errlog` and shown under Progress → Error log; ask him to copy it when something breaks.
- Coverage and gaps: [SYLLABUS](docs-dev/SYLLABUS.md). Roadmap: [BACKLOG](docs-dev/BACKLOG.md).
  Audit (1 Dec 2026): [AUDIT](docs-dev/AUDIT.md).

## Build and test
```
npm install                       # terser + csso
cd src && python3 build.py        # ../docs/index.html + hub_built/hub_download/hub_test.html
python3 ../tests/run.py quick     # build + content lint, codemap, ids, sections, error log, smoke
python3 ../tests/run.py --list    # other groups (flights, layout, voices...); TESTING.md says which
python3 syllabus.py               # coverage per subject
```
If `from playwright.sync_api import ...` fails: `pip install playwright==1.63.0` (match the pre-installed
Node Playwright) and `export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`.

## Sandbox limits
`cdn.jsdelivr.net`, `huggingface.co`, font sites, `github.io` and `www.caa.co.uk` are blocked from cloud
sessions. Voice/speech models can't be heard here: test the plumbing with Playwright route mocks and say
so. CAP 413 can't be read until the CAA site is allowed or the PDF is in Drive.

## rtk and graphify setup

The PPL-Hub cloud environment's setup script installs both, builds the graph, and runs `npm install` and `pip install playwright==1.63.0` (so the build and tests work straight away). If either is missing, use the commands below.

## rtk

rtk (github.com/rtk-ai/rtk) rewrites shell commands (`git`, `ls`, `grep`...) to `rtk <cmd>` so their output is shorter. Hook in `.claude/settings.json`, guarded: it does nothing unless rtk is installed. Setup in a fresh session: download `https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh`, read it, then run it with `RTK_VERSION=v1.3.0` (the GitHub API is blocked here, so the version must be pinned). Commands denied in settings (pushes to `main`) are left untouched. If output looks wrong, re-run with `rtk bypass <cmd>`.

## graphify

Setup in a fresh session (not installed by default; the hooks do nothing without it): `uv tool install graphifyy && graphify update .`. `graphify-out/` is gitignored. `graphify update .` maps code only; a full `/graphify` run also maps the docs (skills, `docs-dev/`, `hub.html`). Content lives in JSON either way, so for facts still read the topic files.

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- `graphify-out/` is gitignored, so the graph is never committed: each session rebuilds it locally. Do not suggest skipping the graph rebuild or its hooks.
