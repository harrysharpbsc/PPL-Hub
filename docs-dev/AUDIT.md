# Repository audit — 1 December 2026

Read-only audit of PPL-Hub to make ongoing Claude Code work efficient: what is built, what is missing, and
what to fix first. Numbers come from `src/syllabus.py` and the content lint on 1 Dec 2026. Nothing in this
audit asserts aviation facts; where accuracy is uncertain it is flagged.

## Summary
- **A mature single-page app**, not a prototype: notes, spaced-repetition flashcards, quizzes, mock exams,
  25 labs, radio practice with spoken ATC and speech recognition, METAR/TAF practice, Drive sync, offline
  PWA. Built from `src/` by a Python build into `docs/index.html`, served by GitHub Pages.
- **Claude context already existed and was good:** `CLAUDE.md`, six dev notes in `docs-dev/`, four project
  skills with scripts. Gaps were: no `.claude/settings.json`, no hooks, no agents, a stale quiz format in
  `CLAUDE.md`/`GUIDELINES.md`, and Drive folder IDs in a public skill.
- **Content is lopsided:** Air Law has 19 topics (16 from Harry's notes), 460 cards and 335 MCQs. The other
  eight subjects together have 20 short CAA-guidance topics, 265 cards and 126 MCQs.
- **Content data is clean:** one consistent JSON format, a `ref` on every item, a `why` on every MCQ, lint at
  0 errors. Radio and lab content sits outside that format and the lint.
- **Main risks:** progress keyed on question text (rewording resets progress), no CI, no global error
  handler, no search.
- **`docs/` is the live site.** Dev docs must stay in `docs-dev/`, or they get published.

## 1. Stack, structure, build and deploy
| Area | Finding |
|---|---|
| Stack | Vanilla JS (one IIFE) + CSS in `src/hub.html` (~184 KB); 26 `src/labs*.js` (~870 KB, of which 351 KB is airspace data). No framework. |
| Content | `src/content/NN-subject/<seq>-<slug>.json`, 39 topics; also `src/radio.js`, `labs62.js` flights, `labs70.js` cheat sheets, lab data. |
| Build | `cd src && python3 build.py`: content lint gate → stitch at `/*DATA*/` and `/*LABS*/` → terser + csso (`mini.js`) → `docs/index.html`, `hub_download.html`, `hub_test.html`. |
| Dependencies | npm dev deps only: `terser`, `csso`. Python 3 stdlib. Playwright (pre-installed) for tests. Runtime CDN: Piper/Kokoro voices, Moonshine ASR (optional, fail gracefully). |
| Deploy | Pages serves `main` → `/docs`. Until 1 Dec: push to `main` = ship. Now: PR to `main`. |
| PWA | `docs/sw.js` (cache-first since 4 Dec, cache `ppl-hub-v4`), manifest, icons incl. maskable. |
| Tests | 70 scripts in `tests/`, run by hand from `src/`. No runner, no CI. |

## 2. Claude context (before this audit)
| Item | State | Notes |
|---|---|---|
| `CLAUDE.md` | Good | 91 lines; clear rules and session ritual. Stale: quiz items described as arrays; the JSON uses objects. |
| `docs-dev/` | Good | SESSION_LOG, DECISIONS (dated, attributed), CODEMAP (checked by `t_codemap.py`), GUIDELINES, TESTING, BACKLOG. |
| Skills | Good | `ppl-scans`, `ppl-notes-sync`, `ppl-content-review`, `ppl-diagram`, with scripts. Drive folder IDs hard-coded in a public repo. |
| `.claude/settings.json` | Missing | No allowlist, no hooks. |
| `.claude/agents/` | Missing | |
| `README.md`, `src/content/README.md` | Good | The content README was the de-facto schema doc. |

## 3. Features
### Implemented (working)
| Feature | Where | Tested by |
|---|---|---|
| Notes viewer, sections with diagrams, "From your note" source line | `vTopic`, `vRead`, `secFigs`, `refLine` | `t_caa`, `t_secdg`, `t_ref` |
| Flashcards, Leitner spaced repetition (boxes 0–5, 1/3/7/14/30 days), own cards | `nextBox`, `isDue`, `vNewCard` | `t_smoke`, `t_prog` |
| Topic quiz, mistake quiz | `startQuiz`, `mistakeQuiz` | `t_smoke` |
| Mock exams with numbered tiles, marking setting | `startMock`, `vMock` | `t_mock` |
| Progress: streak, heatmap, readiness, week stats | `vProgress` | `t_prog` |
| Backup / restore file | `backupSave`, `backupLoad` | `t_backup` |
| Google Drive sync, three-way merge | `sy*` | `t_sync` (mocked Drive) |
| Radio drills: facts, words, read-backs, call building, emergencies, scenarios | `radioBlocks` (in the Labs tab since 5 Dec), `vRq`, `vRb`, `radio.js` | `t_grade`, `t_fl` |
| Fly-and-talk flights (cross-country, circuit, Class D in/out, joining) with transcripts | `flightLab`, `labs60`, `labs62` | `t_rnd*`, `t_ops*`, `t_circ`, `t_xc2`, `t_tf*` |
| Spoken ATC (Piper/Kokoro) and speech recognition (Moonshine / Chrome) | `labs64tts`, `labs65asr` | `t_ntts*`, `t_asr*` (mocked; models can't be reached from the sandbox) |
| 25 labs (W&B, wind triangle, altimeter, airspace map/quiz, signs, diversion, infringement, ...) | `labs*.js` | `t_labs1–4` and per-lab tests |
| METAR/TAF practice, calculators | `mkMetar*`, `mkTaf*`, `vCalc` | `t_wx`, `t_wx2` |
| Cheat sheets, kneeboard, daily challenge | `labs70`, `labs63kb`, `labs4` | `t_sheet`, `t_kb*` |
| Light/dark theme, glass tab bar | `setTheme`, `glassBar` | `t_dark` |
| Offline / installable | `docs/sw.js`, manifest | — |

### Partial or broken
| Feature | State |
|---|---|
| Mock exams | Always 20 random questions × 90 s whatever the subject. Doesn't mirror each CAA exam's length, time or pass mark. **The real figures are TBC — needs CAA source** (Harry will supply). |
| Radio content | Works, but `radio.js` has no `ref`s and isn't linted (errata can't catch a wrong fact there). |
| Topic `status` / `conf` | Present on every topic, always `draft` / `weak`; nothing uses a different value. |
| CAP 413 checks | Taxi / line-up aircraft-type rule kept "for now"; CAP 413 unreadable from the sandbox (`www.caa.co.uk` blocked). |
| Voice / speech | Only the plumbing is tested; the real models can't be downloaded in the sandbox. |

### Missing
- Search across notes, cards and questions.
- Content for 8 of 9 subjects from Harry's own notes.
- CI (GitHub Actions); a test runner.
- Global error handler (`window.onerror` / `unhandledrejection`).
- Stable item IDs (progress survives rewording).
- Accessibility pass (only 16 `aria-label`, 11 `role`, 3 `alt` in the shell).

## 4. Content coverage
Every topic has notes (sections), a summary per section, cards and MCQs.

| # | Subject | Topics (from notes / all) | Sections | Cards | MCQs | Topics with diagrams |
|---|---|---|---|---|---|---|
| 1 | Air Law | 16 / 19 | 204 | 460 | 335 | 19 |
| 2 | Aircraft General Knowledge | 0 / 1 | 6 | 10 | 6 | 1 |
| 3 | Flight Performance and Planning | 0 / 3 | 17 | 36 | 17 | 3 |
| 4 | Human Performance and Limitations | 0 / 2 | 12 | 26 | 12 | 2 |
| 5 | Meteorology | 0 / 2 | 12 | 26 | 13 | 2 |
| 6 | Navigation | 0 / 4 | 17 | 48 | 20 | 4 |
| 7 | Operational Procedures | 0 / 5 | 26 | 63 | 28 | 5 |
| 8 | Principles of Flight | 0 / 1 | 6 | 10 | 6 | 1 |
| 9 | Communications | 0 / 2 | 14 | 46 | 24 | 1 |
| | **Total** | **16 / 39** | **314** | **725** | **461** | **38** |

Plus, outside the topic files: `radio.js` (26 RT facts MCQs, 22 standard words, 12 read-back drills, 8
call-building items, 2 emergency calls, 2 branching scenarios), four random flight generators, cheat sheets
and lab question banks. Per-topic numbers: `SYLLABUS.md`. The CAA syllabus breakdown is **TBC — needs CAA
source**, so gaps against the syllabus can't be listed yet; by inspection, the eight non-Air-Law subjects
are each covered by only one to five short guidance leaflets.

## 5. Data consistency
- **Topic JSON: consistent.** 39/39 topics have every required key. 725/725 cards and 461/461 MCQs have a
  `ref`. Every MCQ has 4 options and a `why`. Lint: 0 errors, baseline empty, no duplicates.
- **Lint warnings:** 625 items without `ref.rule`; 39 sections no item points at; 3 subject-level "right
  answer is the shortest" warnings.
- **Thin explanations:** 52 `why`s under 40 characters (e.g. "7600 is radio failure.") don't explain the trap.
- **Two formats:** topic JSON (objects, linted) vs `radio.js` and lab data (arrays/objects in JS, no `ref`,
  not linted).
- **No stable IDs:** progress keys are `topic + "|" + question text` and section indexes.
- **Docs disagreed** on the quiz format (fixed in this PR).
- **Unused fields:** `status`, `conf`.

## 6. Quality and robustness
| Area | Finding |
|---|---|
| Tests | Broad (70 scripts: layout spacing at 430/800 px, diagram label sizes, sync merge, flights, voices with mocks). No runner, no CI. |
| Lint / validation | Strong content lint + `errata.json` known-wrong facts; build fails on new errors. No JS lint. |
| CI | None. Nothing runs on push except the build's content gate, and only if someone builds. |
| Error handling | `try` around storage, graceful CDN fallbacks. No global error handler: errors on the tablet are silent. |
| Accessibility | Light: some `aria-label`s and roles; keyboard handlers for quizzes; reduced-transparency respected by the glass bar. No contrast/focus audit. |
| Tablet / mobile | Good: layouts tested at 430 and 800 px; 8 px spacing enforced by tests; Harry uses it daily on the tablet. |
| Security / privacy | No secrets in the repo. OAuth client ID is public by design. Drive folder IDs were in a public skill (removed in this PR; still in git history). |

## 7. Workflow: Obsidian → site
1. Harry writes notes in Obsidian (vault synced to Google Drive, folder `PPL`, one folder per subject), or adds textbook scans to Drive (`PPL book scans`).
2. A Claude session with the Drive connector runs `ppl-scans` (scan → note → topic) or `ppl-notes-sync` (drift check → diff → re-import).
3. `md2sec.py` turns a note into sections; Claude writes summaries, cards and MCQs with `ref`s; `assemble.py` writes the topic JSON.
4. Lint → `ppl-content-review` → review page → Harry's verdicts → fixes → ship.

**Manual or fragile points:**
- Only runs inside a Claude session with Drive access; nothing notices drift unless asked.
- Section index is a progress key, so restructuring a note can reset progress.
- Review is by eye; facts are checked against UK rules by the same session that wrote them (an independent reviewer agent is added in this PR).
- Textbook answer keys can be wrong; `errata.json` only catches errors already found.
- No automatic build/test before code reaches `main` (CI planned).

## Tech debt
| Item | Cost if left | Fix |
|---|---|---|
| Text-based progress keys | Every wording fix risks progress | Stable IDs + migration (PR 2, scheme to Harry first) |
| No CI | Broken build can reach the live site | GitHub Action (PR 2) |
| Silent JS errors | Bugs on the tablet go unnoticed | Global handler + toast (PR 2) |
| `radio.js` outside the lint | Wrong RT facts can't be caught | Lint it (PR 2) |
| No test runner | Sessions pick tests by hand | `tests/run.py` (PR 2) |
| `status`/`conf` unused | Noise in every topic | Drop or use (Later) |
| 625 items without `ref.rule` | Weaker "is this right?" answers | Fill during reviews |
| Mock exam ignores subject format | Less exam-like practice | Per-subject mocks once CAA figures arrive |
| Two old unmerged branches | Confusion at session start | Harry to decide (BACKLOG) |

## Recommendations (quick wins first)
Agreed order is in `BACKLOG.md` ("Now / Next / Later"). In short:
1. Fix the stale quiz format in `CLAUDE.md` and `GUIDELINES.md`. **(PR 1)**
2. `.claude/settings.json`: SessionStart brief, allowlist, deny direct pushes to `main`. **(PR 1)**
3. Stable IDs for cards and MCQs with a progress-preserving migration and a test. **(PR 2; scheme first)**
4. GitHub Action: build + `t_content` + `t_codemap` (+ `t_smoke`). **(PR 2)**
5. Global error handler. **(PR 2)**
6. `tests/run.py`. **(PR 2)**
7. `radio.js` under the lint. **(PR 2)**
8. Next: search; per-subject mocks (after CAA figures); accessibility pass; thin `why`s.
9. Ask Harry to protect `main` on GitHub (require PRs), and decide on the two old branches.
