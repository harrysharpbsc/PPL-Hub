# Code map

This is where things live in the code. Update it when you add, rename or remove a file in `src/` or `tests/`; `tests/t_codemap.py` fails if a file is missing from this page.

## Build pipeline
`src/build.py` builds the app in this order:
1. **Shell.** Reads `hub.html`.
2. **Content.** Loads `content/**/*.json` via `content.py`. `content.gate()` fails the build on new lint errors.
3. **Data.** Puts `data.js` + the generated `NOTES`/`SUM`/`MN` + `radio.js` at the `/*DATA*/` marker.
4. **Labs.** Puts every `labs*.js`, in sorted filename order, at `/*LABS*/`. `labs50data.js` is compressed first by `packdata.py`.
5. **Output.**
   - `hub_built.html` (unminified, then minified by `mini.js`: terser + csso)
   - `hub_download.html` (single file to download)
   - `hub_test.html` (exposes `window.__T`)
   - `../docs/index.html` (the Pages site, with the service worker registered)

Because labs load in filename order, a file can only use globals from files before it. For example, `labs80b.js` comes before `labs84*.js`, which come before `labs85sky.js` and then `labs86al.js`.

## src/
| File | What it holds |
|---|---|
| `hub.html` | The shell: all CSS (light/dark tokens on `:root`) and the core app in one IIFE. See "Core app" below. |
| `data.js` | `SUBJECTS` (the nine subject names). |
| `radio.js` | `RB`: radio phraseology data (facts, read-backs, numbers, spelling). |
| `content.py` | Loads, checks and lints `content/` and `radio.js` (`load_radio`, `lint_radio`). Writes `NOTES`/`SUM`/`MN`, `RSEQ` (reading order, `reading_seq()`) and `IDTMAP`/`IDEXC`. `load()`, `gate()`, `to_js()`; stable ids: `H()`, `assign_ids()` (`--assign-ids`), `check_ids()`, `write_topic()`. |
| `lessons/` | One JSON per lesson, `<NN>-<lessonId>.json`, written with the `teach` skill. Format: `CONTENT_SCHEMA.md` → Lessons. `content.py` `load_lessons()`, `lint_lessons()`, `lessons_js()` (→ `LESSONS`, in course order). |
| `content/` | One JSON per topic, `<NN-subject>/<seq>-<slug>.json`. Format: `docs-dev/CONTENT_SCHEMA.md` (`content/README.md` is a short pointer). Also `errata.json` (known wrong facts), `lint_baseline.json` (old lint debt, now empty) and the stable-id files `ids_lock.json`, `topic_map.json` (frozen), `retired_ids.json`, `id_exceptions.json` (see `CONTENT_SCHEMA.md`). |
| `build.py` | The build (see above). |
| `syllabus.py` | Coverage report per subject/topic: topics, sections, cards, MCQs, topics with diagrams. `--topics`, `--md`, `--write` (refreshes `docs-dev/SYLLABUS.md`). Stdlib only; also used by the SessionStart hook. |
| `mini.js` | Minifier (terser + csso), run by `build.py`. |
| `packdata.py` | Packs the airspace coordinates in `labs50data.js`. |
| `labs1.js` | Lab framework: `addLab`, `startLab`, `labOn`, `RND`/`LABS`/`LABLIST`/`QGEN`. Flight framework `flightLab`. Voice marking (`vnorm`, `vGradeBuild`, `vGradeMcq`). Flight settings `FS` (localStorage `ppl-fs`). Map/chart drawing (`mapBase`, `chartPaper`, `airShape`). Labs `xc`, `circ` (their scenarios come from `labs62.js`) and `inf`. |
| `labs2.js` | Visual quiz engine `quizLab`. Labs `row`, `chart`, `alt`, `inst`, `wind`. |
| `labs3.js` | Weight and balance (`wb`), load factor (`ls`), branching scenarios (`scen`), weather go/no-go (`goNo`), emergency checklist order (`chk`). |
| `labs4.js` | Matching game (`match`), sorting drill (`sort`), diagram labelling (`diag`), daily challenge (`daily`). |
| `labs50data.js` | UK airspace `UKA` (YAIXM, CC0), coastline `UKC` and chart layer `UKX` (Natural Earth), decoded on first use by `ukLoad()`. |
| `labs51.js` | UK airspace map (`ukmap`) and quiz (`ukquiz`). |
| `labs60.js` | Circuit joining (`join`), Class D arrival/departure (`ctlarr`, `ctldep`). |
| `labs61.js` | Aerodrome signs, markings and lights (`signs`), diversion drill (`divert`). |
| `labs62.js` | Random scenario generators for the fly-and-talk flights, stored in `RND`: `RND.xc` = `makeXC2`, `RND.circ` = `makeCirc`, `RND.ctlarr`/`RND.ctldep` = `makeCtl`. Also call signs, frequencies, squawks. |
| `labs63kb.js` | Kneeboard `KB` (`kb*` functions; localStorage `ppl-kb`). |
| `labs64tts.js` | ATC voices `NTTS`: Piper VCTK (default) or Kokoro. Runs in a blob worker; models are cached in IndexedDB `ppl-tts`. |
| `labs65asr.js` | Speech recognition `ASR`: Moonshine base on the device, with Chrome's recogniser as a fallback. |
| `labs66art.js` | Chicago Convention articles (`articles`). |
| `labs70.js` | One-page cheat sheets (`KEYS`, `vSheet`). |
| `labs80.js` | Older shared diagram helpers: `dz*` functions, `dzPie`, `ACPATH`. |
| `labs80b.js` | Style B diagram library: `dbFig`, `dbT`, `dbL`, `dbAR`, `dbPlane`, `dbSide`, `dbArc`, `dbSector`, `dbCloud`, `dbMist`. |
| `labs84ad.js` | Aerodromes diagrams. |
| `labs84air.js` | Rules of the Air diagrams. |
| `labs84alt.js` | Altimeter Setting Procedures diagrams. |
| `labs84as.js` | Airspace and ATS diagrams. |
| `labs84law.js` | Aviation Law and Operations of Aircraft diagrams. |
| `labs84ss.js` | Safety Sense topic diagrams (including the UK VMC figure). |
| `labs85sky.js` | Skyway Code diagrams. |
| `labs86al.js` | Air Law chapters 08–16 diagrams. Reuses earlier figures by title. |

Every `labs84*`/`85`/`86` file sets `DSEC[topic] = [section heading prefix, figure]`, inside a builder queued with `DSECQ.push(function(){...})` and run on first use by `dsecAll()`.

## Core app (`src/hub.html`)
- **Views:**
  - `vToday` (top area: `weekMini`, `weekStatsRow`; compact sync chip `syShort`), `vSubjects`, `vSubject`, `vTopic`, `vRead`, `vPractice`, `radioBlocks` (radio drills + scenarios for `vLabs`), `vRadioRef`, `vProgress`, `vMock`, `vCalc`, `vSession`
  - `render()` draws the current view; `go()` navigates.
- **Study and spacing:** `isDue`, `nextBox`, `ivl`, `buildReview`, `streak`, `readiness`, `heatmap`, `weekStats`.
- **Quiz and mock:**
  - `mkQ`, `startQuiz`, `topicQuiz`, `mistakeQuiz`, `logQuiz`
  - Today's "Quiz what you know" leg: `secIdx` (ref → section index), `knownPool` (MCQs from sections with a card in review or secure, not in `S.miss`), `knownQuiz` (10, least recently answered first, mode `known`), `knownDone` (today's finished quiz, entries with `f:1`)
  - `startMock`, `finishMock`, `recordMock`, `mockGrid`
  - `refLine` (the "From your note 03" line), `secFigs` (diagrams in sections)
- **Reading (Today's reading and Subjects → Read):** `RSEQ` (generated by `content.reading_seq`), `rdQueue`,
  `rdChunk` (~10 min, `RWPM` 150 words a minute), `rdMark`, `rdDone`, `noteHTML` (the one note renderer),
  `rdFill` (puts section diagrams in after paint), `vReading` (the block on Today, only once every lesson is done), `vRead`.
- **Lessons:** `LESSONS` (from `content.lessons_js`), `LBYTOP`, `lesNext`, `lesRec`; markup renderer `lmd`/`lmIn`/`lmQ`;
  page `vLesson` with state `LP` (in memory; the place in a half-done lesson is saved in `S.lpos`), `lesCard` (answer card), `lesPick`, `lesAdvance`, `lesRetake`, `lesWrap`, `lesAfter`
  (reveal animation, focus, jump to the resumed place), `lesPos`/`lesSave` (half-done lessons resume), `vLessonToday` (Today panel once today's lesson is done). Keys 1-4 in the `keydown` handler.
- **Radio drills and weather:**
  - `startRadio`, `startRq`, `startRb`, `mk*` generators
  - METAR/TAF: `mkMetar*`, `mkTaf*`
- **Sync:** the `sy*` functions (`syMerge`, `syncNow`, `syAuth`, `syFetch`, `syWrite`) and `SYNC_CID`.
- **Backup:** `backupSave`, `backupLoad`.
- **Stable ids:** `idH` (same hash as `content.py` `H`), `idMigrate` (old text keys → `topicId/itemId`; run on load, restore and sync), `idKey`, `idJoin`, `idMulti`, `missWhat`.
- **Error log:** `errLog`, `errList`, `errIgnore`, `errCard`, `errText`; handlers on `error` / `unhandledrejection` (top of the IIFE).
- **Theme:** `curTheme`, `setTheme`.
- **Glass tab bar:** `glassBar()` adds the lens-edge SVG filter to `#tabbar` (Chromium only), redrawn on resize; it runs once the first screen is up (idle callback).

## Storage keys
| Key | Kind | What |
|---|---|---|
| `ppl-hub-v1` | localStorage | All progress (`v: 2` = keyed on stable ids). This is the only key that syncs. Includes `rd` (`topicId/sectionId` → time read), `rdr` (time of "Start again"), `les` (lesson id → `{c, d, t, s, n}`: first completed, its day, last completed, score) `lans` (`lessonId/questionId` → `{r, w}`) and `lpos` (lesson id → the place in a half-done lesson `{t, step, phase, qi, score, run, cards}`; newest wins when syncing; cleared on finishing), `qa` (`topicId/questionId` → day last answered in "Quiz what you know"; later day wins when syncing). |
| `ppl-hub-v1-premig` | localStorage | Untouched copy of the progress from before the stable-id migration (written once, never synced or restored). |
| `pplsync-*` | localStorage | Sync state, including `pplsync-base` (the last synced copy). |
| `ppl-hub-sync-part` | Drive | Sync file part. |
| `ppl-hub-backup-*` | file name | Backup file name. |
| `ppl-hub-theme` | localStorage | Light/dark. |
| `ppl-fs` | localStorage | Flight settings `FS`. |
| `ppl-voice`, `ppl-voice-kb` | localStorage | Voice settings. |
| `ppl-kb` | localStorage | Kneeboard. |
| `ppl-errlog` | localStorage | Last 20 uncaught errors on this device (Progress → Error log). Never synced. |
| `ppl-tts` | IndexedDB | Cached voice models. |

## Lab ids
| Id | Lab |
|---|---|
| `alt` | Altimeter lab |
| `articles` | Chicago Convention articles |
| `chart` | Chart and airspace reading |
| `chk` | Emergency checklist order |
| `circ` | Circuit and radio calls |
| `ctlarr` | Class D arrival radio |
| `ctldep` | Class D departure radio |
| `daily` | Daily challenge |
| `diag` | Diagram labelling |
| `divert` | Diversion and 1-in-60 drill |
| `goNo` | Weather go or no-go |
| `inf` | Airspace infringement trainer |
| `inst` | Instrument failures |
| `join` | Circuit joining |
| `ls` | Load factor and stall speed |
| `match` | Matching game |
| `row` | Right of way and collision avoidance |
| `scen` | Branching scenarios |
| `signs` | Aerodrome signs, markings and lights |
| `sort` | Sorting drill |
| `ukmap` | UK airspace map |
| `ukquiz` | UK airspace quiz |
| `wb` | Weight and balance loader |
| `wind` | Wind triangle planner |
| `xc` | Cross-country radio flight |

## Other folders
- **`docs/`:** the published site.
  - `index.html` is generated. Don't edit it.
  - Also here: `sw.js` (cache-first offline cache with an "Update ready" button, added by `build.py`), `manifest.webmanifest` and the icons.
- **`index.html` (root):** redirects to `docs/`.
- **`.github/workflows/check.yml`:** CI on every PR and push to `main` (build, `docs/index.html` up to date, `run.py ci`).
- **`mockups/route/`:** the "Plotted route" design mock-up (`DESIGN.md`, `src.html`, `build.py`, fonts, shots).
- **`mockups/refined/`:** mock-up E, the chosen refinement pass of the real app (`DESIGN.md`, `shots/`, before/after `compare/`); the change itself is the "Refinement pass" CSS block at the end of `hub.html`.
- **`.claude/`:**
  - `CLAUDE.md` (graphify pointer) and `RTK.md` (how to read rtk-condensed output), both imported by the root `CLAUDE.md`
  - `settings.json`: hooks (SessionStart brief; graphify `hook-guard` on compact, search and read; rtk command rewrite on Bash; all guarded, so they do nothing unless the tool is installed), command allowlist, deny rules for direct pushes to `main`, plugins from four marketplaces (`ui-ux-pro-max`, `mattpocock/skills`, `ponytail`, `logo-design-skill`)
  - `hooks/session_start.py`: the session brief (branch, unmerged `claude/*` branches, last 3 log entries, BACKLOG "Now", coverage, skills); stdlib, < 3 s, always exits 0
  - `agents/aviation-reviewer.md`: read-only fact-check agent (CONFIRMED / UNSURE / WRONG per item)
  - `skills/ppl-scans`: scripts `md2sec.py`, `assemble.py`, `review.py`, `figs.js`
  - `skills/ppl-notes-sync`: `drift.py`
  - `skills/ppl-content-review`: `review_quiz.py`, `suggest_refs.py`
  - `skills/ppl-diagram`, `skills/ppl-questions`, `skills/ppl-rt-scenario`, `skills/ppl-ship`
  - `skills/graphify`: builds and queries the code knowledge graph (`references/` holds the extraction prompt and the update, query, export and hook flows)
  - `skills/teach`: Matt Pocock's `teach` skill, copied unchanged (MIT; `SOURCE.md`), for writing lessons; its workspace is `docs-dev/teach/`
- **`docs-dev/`:** these development notes (not published): `SESSION_LOG.md` (+ `SESSION_LOG_ARCHIVE.md`), `DECISIONS.md`, `CODEMAP.md`, `ARCHITECTURE.md`, `CONTENT_SCHEMA.md`, `QUESTION_WRITING_GUIDE.md`, `GUIDELINES.md`, `TESTING.md`, `SYLLABUS.md`, `BACKLOG.md` (roadmap), `AUDIT.md`, `READING_CHECK.md` (fact check of the first fortnight of Today's reading), and `teach/` (the `teach` skill's workspace: `MISSION.md`, `RESOURCES.md`, `NOTES.md`, `README.md`).
- **`graphify-out/`** (gitignored, rebuilt per session with `graphify update .`): the knowledge graph `graph.json`, `GRAPH_REPORT.md` and `graph.html`. Code is mapped by AST; docs by the `/graphify` skill.

## tests/
Run every test from `src/`, after `python3 build.py`. Most tests open `hub_test.html`. `_srv.py` starts a local server for the tests that need one. Which test to run for which change: see `TESTING.md`.

| Test | Checks |
|---|---|
| `t_smoke.py` | Opens every tab, subject and lab in the minified build; **fails** on any page error except blocked model downloads (shared code `_smoke.py`). |
| `t_min.py` | Same walk (kept for the build/minifier row in TESTING). |
| `t_err.py` | Error handler and Progress → Error log: logging, toast once a minute, ignored noise, cap of 20, Copy/Clear, layout at 430/800/1280 light and dark. |
| `t_back.py` | Back gesture/button at 430 and 800 px (touch): screens retrace with scroll restored, in-app Back counts as a step, tabs sit above Today, sessions, mock exam prompt, kneeboard, reload, leaving the app from Today. |
| `t_codemap.py` | This page names every file in `src/` and `tests/` (no browser). |
| `t_content.py` | Content lint, `radio.js` lint and id checks, with a self-test of every rule (no browser). |
| `t_ids.py` | Stable ids: lint self-tests, Python/JS hash agree, every old key migrates with identical stats, renamed topic, old backup restore. |
| `t_idsync.py` | Mixed-version sync: this version and the previous one (`origin/main`, built in a temp folder) syncing through mocked Drive. |
| `t_sec3.py` | Sections with a third element (id): no code reads a section's length; same rendered text with 2, 3 or 4 elements. |
| `t_ref.py` | Source line after answers in mock and review. |
| `t_md2sec.py` | Note → sections converter. |
| `t_drift.py` | Vault drift check. |
| `t_assemble.py` | New topic files. |
| `t_caa.py` | CAA-guidance topics open from Subjects. |
| `t_sheet.py` | Cheat sheets. |
| `t_stb.py` | Subject page. |
| `t_mock.py` | Mock exam tiles; every button inside its card. |
| `t_prog.py` | Progress page (including the empty state). |
| `t_wx.py`, `t_wx2.py` | METAR/TAF practice. |
| `t_backup.py` | Backup and restore. |
| `t_todaytop.py` | Today's top area at 430, 800 and 1280 px, light and dark: sync chip and theme button top right (44 px, 8 px apart), mini week chart beside the title, figures row values, empty week, sync off, no overflow. |
| `t_labacc.py` | Labs tab drop-downs at 430, 800 and 1280 px: five areas closed on open, several open at once, Enter/Space, focus ring, area stays open after a drill and the listening toggle, no overflow, 8 px gaps. |
| `t_sync.py` | Sync merge rules, plus two "devices" syncing through a mocked Drive. |
| `t_dark.py` | Dark theme in labs. |
| `t_scan.py`, `t_scan2.py`, `t_sp.py` | Button spacing (8 px apart; grouped rows may touch). |
| `t_tiles.py` | Map tile layers. |
| `t_dg.py` | Topic diagrams. |
| `t_dgsize.py` | Style B labels ≥ 11 px at 430/800/1100 px. |
| `t_dgtext.py` | Labels stay inside their boxes (real Barlow fonts). |
| `t_secdg.py` | Diagrams sit in their note sections (in the reader). |
| `t_rseq.py` | Today's reading: `RSEQ` covers every section once in course order; the reader shows every heading, summary and bullet exactly as in the topic files; every section diagram under one section; the daily chunk is ~10 min and moves on in order. |
| `t_lesson.py` | Lessons at 430/800/1280 px: Today's lesson leg, one section at a time, quick checks by keys 1-4 (lock, verdict, focus, Enter), lesson check skips quick checks, completion and wrap-up, retake keeps first completion, half-done lesson resumes (also after reload, stale place ignored), return visit, not found, renderer escaping and quotes, topic step, no Ask Claude section, `S.les`/`S.lans` sync merge. |
| `t_known.py` | "Quiz what you know": pool only from sections with learned cards, skips mistakes, least recently answered first, `S.qa` (old progress, sync); the Today leg at 430/800/1280 px: hidden below 5, layout, quit part way, done for the day, back the next day. |
| `t_today_read.py` | Today's reading at 430/800/1280 px (light and dark): no overflow, buttons 8 px apart, mark as read, read more, reload, Subjects → Read with ticks, `S.rd` sync merge. |
| `t_labs1.py`–`t_labs4.py` | Basic runs of the labs in `labs1.js`–`labs4.js`. |
| `t_inf.py` | Infringement trainer. |
| `t_inst.py` | Instrument and dial labs. |
| `t_paper.py` | Chart-paper figures. |
| `t_chs.py` | Right-of-way, joining and diagram labs. |
| `t_pitot.py` | Pitot/static diagram questions. |
| `t_art.py` | Chicago Convention articles. |
| `t_sg.py` | Aerodrome signs. |
| `t_uk.py`, `t_ukc.py` | UK airspace map. |
| `t_ops.py`, `t_ops2.py` | Joining, Class D, signs and diversion labs at two widths; full flights. |
| `t_rnd.py`, `t_rnd2.py` | Random scenarios (flights complete; no duplicates). |
| `t_rmap.py` | Route maps in the flight labs. |
| `t_circ.py`, `t_ta.py`, `t_ts.py` | Circuit flight with speaking/typed answers. |
| `t_xc2.py`, `t_tf.py`, `t_tf2.py` | Cross-country and Class D flights, repeated runs. |
| `t_fl.py` | Building a call by tapping pieces. |
| `t_shot.py` | Screenshots of flight labs. |
| `t_grade.py` | Radio call marking (`vGradeBuild`). |
| `t_listen.py` | Pause handling while listening. |
| `t_voice.py`, `t_voice_asr.py` | Voice answering. |
| `t_kb.py`, `t_kbc.py`, `t_kbd.py`, `t_kbp.py` | Kneeboard: drawing, clearing, the button on wide/narrow screens, per-page notes. |
| `t_ntts.py`, `t_ntts2.py`, `t_ntts3.py` | Voice engine selection and download, with mocked CDN. |
| `t_piper.py` | Piper plumbing with stand-ins. |
| `t_asr.py`, `t_asr2.py` | Speech recognition with mocked models. |
| `t_wk.py`, `t_wk2.py` | Blob workers can import from the CDN (mocked). |

Runner: `run.py` (groups, PASS/FAIL/NO SIGNAL; see TESTING.md). Helpers: `_srv.py` (local server), `_smoke.py` (shared smoke walk), `_variant.py` (build another version or an edited copy in a temp folder; `PPL_VARIANT_DIR` sets where). `check_backup.py BACKUP.json ...` runs the id migration on real backup files and reports counts, stats and orphans (keep backups out of the repo).

`fixtures/notes/` holds sample notes in Harry's old and new styles. `fonts/` holds the Barlow fonts for `t_dgtext.py`.
