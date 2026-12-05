# Architecture

How the app fits together. File-by-file detail, function names, storage keys and lab ids: `CODEMAP.md`.

## Shape
- **One self-contained HTML page.** No framework, no backend, no runtime dependencies except optional CDN
  voice/speech models. Plain ES5-style JavaScript in one IIFE, CSS in the same file.
- **Build-time assembly.** Sources in `src/` are stitched into one file by `src/build.py`, minified by
  `src/mini.js` (terser + csso), and written to `docs/index.html`, which GitHub Pages serves.
- **Offline-first PWA.** `docs/sw.js` (cache-first: opens from the saved copy, fetches the page in the background and shows an "Update ready" button when it changed),
  `docs/manifest.webmanifest`, icons. Installed on Harry's tablet from Chrome.

## Build pipeline
```
src/hub.html ──────────────────────────────────────────────┐
src/data.js (SUBJECTS) ─┐                                   │
src/content/**/*.json ──┼─ content.py: load → check → lint ─┤ /*DATA*/  marker
   (gate fails build)   │   → to_js(): NOTES, SUM, MN      │
src/radio.js (RB) ──────┘                                   │
src/labs*.js (sorted by filename; labs50data packed) ───────┤ /*LABS*/  marker
                                                            ▼
                                       hub_built.html ─ mini.js ─┬─ docs/index.html (+ PWA head, SW register)
                                                                 ├─ hub_download.html (single-file download)
                                       hub_test.html (exposes window.__T for tests)
```
- **Load order matters.** Labs are concatenated in filename order, so a file may only use globals from
  files sorting before it (`labs1.js` framework → `labs80b.js` diagram library → `labs84*` figures →
  `labs85sky.js` → `labs86al.js`). Name new files accordingly.
- `docs/index.html` is generated. Never edit it, and never put other dev files in `docs/` (it is public).

## Runtime model (`src/hub.html`)
- **State:**
  - `S`: all progress (`freshS()`): `cards`, `quiz`, `miss`, `days`, `mock`, `sec`, `radio`, `lab`, ...
    Saved to localStorage `ppl-hub-v1`.
  - `ui`: the current view (`view`, `sub`, `topic`).
  - `ses`: the running session (quiz, mock, flashcards, lab, flight), or `null`.
- **Content:** `NOTES` (topics, built from JSON), `SUM` (section summaries), `MN` (memory aids), `RB` (radio bank).
  Each topic has `tid` (its stable id); cards are `[q, a, ref, id]`, MCQs `[q, o, a, why, ref, id]`, sections
  `[heading, bullets, sid]`. Progress keys are `tid/id` (`n.cl` holds each card's key).
- **Stable-id migration:** `idMigrate()` turns old text keys into id keys on load, on backup restore and on
  every sync copy (local, remote, base). New ids come from `idH(old key)` (same hash as `content.py` `H`) and the
  frozen `IDTMAP` (old topic name → id), so a device updated months later still migrates. Safety copy:
  localStorage `ppl-hub-v1-premig`.
- **Rendering:** `render()` rebuilds the main view as an HTML string from `ui`/`ses` (`vToday`, `vSubjects`,
  `vTopic`, `vPractice`, `radioBlocks` (radio drills, shown in Labs), `vProgress`, `vMock`, ...). `go(view, opts)` navigates.
- **Events:** one delegated click listener: any element with `data-a` calls `act(action, dataset)`. Labs use
  `data-a="lx" data-k=... data-v=...` and their own `on` handler.
- **Spaced repetition:** Leitner boxes 0–5 (`nextBox`, `isDue`, `INT` intervals), daily new-card quota
  (`dailyNew`), mistakes list for the mistake quiz.
- **Quiz and mock:** `mkQ` shuffles a quiz item's options; `startQuiz`/`startMock`; `logQuiz` records results.
  Mock exams today: 20 random questions × 90 s, whatever the subject.
- **Labs:** `addLab({id, name, sub, grp, init, on, view})` registers a lab (`labs1.js`). `flightLab` runs
  fly-and-talk flights along a route with timed events; `quizLab` runs visual quizzes.
- **Diagrams:** style B figures register per topic in `DSEC[topic] = [[sectionPrefix, svg], ...]`;
  `secFigs` places them inside the matching note section. The diagram files queue their builders in `DSECQ`;
  `dsecAll()` runs them the first time a diagram is needed (`secFigs`, `__T.DSEC`), which keeps startup quick.
- **Today's reading (Dec 2026):** the notes are read on Today, about 10 minutes a day, in course order.
  ```
  content/*.json ──content.reading_seq()──▶ RSEQ [[note, section, words], ...]   (build time; positions only)
  S.rd {"topicId/sectionId": time read} ──▶ rdQueue() → rdChunk() (~10 min) ──▶ vReading() on Today
                                                                         └──▶ vRead() (one topic, Subjects)
  noteHTML() renders sections straight from NOTES; rdFill() adds DSEC diagrams after paint.
  ```
  Course order = subject 1→9, own notes by number then CAA topics by `order`, sections top to bottom. Chunks are
  cut on words (150 a minute), never open a new topic in the last 2 minutes and don't leave a tail under 2 minutes.
  Today's budget counts sections read today (also via Subjects). "Start again" sets `S.rdr`; only reads after it count.
  `S.rd` syncs (`max` per key, so it is a union).
- **Voices and speech:** `NTTS` (Piper VCTK / Kokoro in a blob worker, models cached in IndexedDB
  `ppl-tts`, falling back to the tablet's en-GB voice); `ASR` (Moonshine on device, falling back to
  Chrome's recogniser). Both download from the CDN and must fail gracefully.

## Data, backup and sync
- Progress lives only in the browser (localStorage, per site). Settings have their own keys (`ppl-fs`,
  `ppl-voice`, `ppl-hub-theme`, `ppl-kb`) and never sync.
- **Backup:** Progress → save / restore a JSON file. Restore merges progress and replaces settings.
- **Sync:** Google Drive `appDataFolder` file through the Google Identity Services token flow (no backend;
  token lasts 1 hour). Three-way merge against the last synced copy (`pplsync-base`): counters add,
  histories combine, a card's most-reviewed version wins, deletions carry over. `syMerge`, `syncNow`.

## Content pipeline (outside the app)
```
Textbook scans (Drive "PPL book scans") ─ ppl-scans ─► Obsidian note (Drive "PPL/NN Subject/")
Obsidian note ─ md2sec.py ─► sections ─ Claude writes cards/MCQs + refs ─► topic JSON
topic JSON ─ lint ─ ppl-content-review ─ review page ─ Harry ─► PR ─► main ─► Pages
Obsidian edits ─ ppl-notes-sync (drift.py) ─► diff ─► re-import on Harry's say-so
```
Claude reads Drive through the Google Drive connector; folder IDs are looked up by title each session
and never stored in the repo.

## Testing
70 Python + Playwright scripts in `tests/`, run from `src/` after a build; most open `hub_test.html` and
use `window.__T`. Content lint and code map checks need no browser. No CI yet (BACKLOG "Now"). Which test
for which change: `TESTING.md`.

## Errors on the device
A global handler (`errLog`, top of the IIFE) catches uncaught errors and rejected promises, ignores blocked
model downloads and cross-origin noise, keeps the last 20 in localStorage `ppl-errlog` (device only, never
synced), toasts at most once a minute, and shows them under Progress → Error log (5 newest; Copy / Clear).

## CI
`.github/workflows/check.yml`: build, `docs/index.html` up to date, `tests/run.py ci`. See `TESTING.md`.

## Known weak points (from `AUDIT.md`)
- About 50 tests only print, so they can't fail (BACKLOG "Next").
- Lab content is outside the lint (radio is linted since Dec 2026).
