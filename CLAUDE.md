# PPL Study Hub — instructions for Claude

UK CAA PPL(A) revision app for Harry (student pilot). One self-contained web page, served by GitHub Pages at
**https://harrysharpbsc.github.io/PPL-Hub/** and installed on his Samsung Galaxy Tab (Chrome) as a home-screen app.

## Start and end of every session
- **Start:** read "Current state" and the latest entry in `docs-dev/SESSION_LOG.md`, and skim `docs-dev/BACKLOG.md`.
- **End (before the final push):**
  - add an entry to `SESSION_LOG.md` and update its "Current state"
  - record new decisions in `docs-dev/DECISIONS.md`
  - update `docs-dev/CODEMAP.md` if files were added, renamed or removed (`t_codemap.py` checks)
  - move finished or new items in `BACKLOG.md`

## Development notes (`docs-dev/`, not published)
- `SESSION_LOG.md`: memory between sessions. What was done, what is left, open questions.
- `DECISIONS.md`: every product and design decision, with date, reason and who made it. **Read it before changing behaviour.**
- `CODEMAP.md`: every file, key function, global, storage key, lab id and test.
- `GUIDELINES.md`: the full rules for UI, content, diagrams, code and shipping.
- `TESTING.md`: which tests to run for which change, and how to write tests.
- `BACKLOG.md`: things waiting for Harry, unfinished work, shelved items.

## Working with Harry
- British English, plain language. He usually works on the tablet in portrait, sometimes with a Book Cover keyboard; check layouts at ~800 px and ~430 px wide as well as desktop.
- Make the change, test it, push it, then say briefly what changed. He reviews on the live site, so pushing to `main` = shipping.
- If he says "just check" or "don't apply", investigate and report only. Changes not yet approved go on a branch, not `main`.
- Aviation content must match UK practice: check radio phraseology against **CAP 413** and the CAA's guidance (Safety Sense 22, the CAP 413 supplement), air law against the UK ANO / SERA / ICAO. Cite sources when he asks "is this right?".
- Keep generous spacing between all buttons and tiles; nothing may overflow its card. Decisions that are not radio calls use option tiles, not the speech box.
- Randomised scenarios stay inside their original lab entry (no separate "random" entries).
- Don't put real brands (Piper, Cessna names/logos) in the app's branding.
- Monetisation is shelved until the notes are finished.

## New scans
When Harry adds textbook scans to Drive ("PPL book scans"), follow the `ppl-scans` skill: find chapters without a note, write Obsidian notes in his format, add app topics and style B diagrams, review page, then ship on his say-so.

## Notes changed in Obsidian
When Harry says he has edited his notes, or before a scans batch, follow the `ppl-notes-sync` skill: list the vault, run `drift.py`, diff the changed notes, re-import on his say-so. After writing or changing any cards or questions, follow `ppl-content-review` (rule check, refs, distractors, review page).

## Writing quiz questions
Harry's Obsidian notes (synced to Google Drive, folder `PPL`, one folder per subject) may end with a **Practice Questions** section copied from his textbooks, with an answer key. Use them as the model for exam-style questions, but don't paste them into the app word for word (the repo is public): write your own in the same style.
- Check the textbook answer key before relying on it (the Rules of the Air key said ATC for "ultimately responsible for avoiding collisions"; it is the pilot in command).
- Copy the exam's habits: distractors that differ by one element ("heading and speed" vs "heading and height"), the right rule with and without its caveat ("lower aircraft has priority" vs "... but must not cut in on final"), metric/imperial pairs ("300 m (1,000 ft) within 600 m"), and scenarios (relative bearing plus which light you can see).
- Every explanation says why the answer is right and, where there is an obvious trap, why the tempting option is wrong.
- Quiz items are `[question, [4 options], correctIndex, why]`; options are shuffled at run time, so don't write "all of the above".

## Layout in brief (full map: `docs-dev/CODEMAP.md`)
- `src/hub.html`:
  - the shell: all CSS, plus the core app (Today, Subjects, Practice, Radio, Labs, Progress), the quiz/mock engine, backup/restore and sync, all inside one IIFE
  - design "Plotted route": mock-up in `mockups/route/`
- `src/content/<NN-subject>/<seq>-<slug>.json`:
  - one file per topic; format in `src/content/README.md`
  - `src/content.py` loads and lints them and writes `NOTES`/`SUM`/`MN` at `/*DATA*/`
  - topics from Harry's notes carry `num` and `note`
  - every card and question carries `ref` = `{sec, rule?, p?}`
  - **Progress is keyed on topic name + question text** (and section index): never rename a topic, reword an existing question or reorder sections without saying progress resets
  - the build fails on any lint error not in `src/content/lint_baseline.json` (now empty), and on the known wrong facts in `src/content/errata.json`
- `src/labs*.js`:
  - the interactive labs, concatenated in sorted filename order at `/*LABS*/`
  - each calls `addLab({id,name,sub,grp,init,on,view})`; buttons use `data-a="lx" data-k=... data-v=...`
  - diagrams are style B: library `labs80b.js`, figures in `labs84*.js`, `labs85sky.js` and `labs86al.js`; each sets `DSEC[topic]`; how to draw: skill `ppl-diagram`
- `docs/`: the published site (Pages serves `main` → `/docs`). `docs/index.html` is generated: never edit it by hand.
- `index.html` at the root only redirects to `docs/`.
- `tests/`: Playwright scripts (run from `src/`).

## Build, test, publish
```
npm install                 # terser + csso
cd src && python3 build.py  # writes ../docs/index.html (minified) + hub_built/hub_download/hub_test.html in src/
python3 ../tests/t_smoke.py # opens every subject and lab, reports page errors
python3 ../tests/t_content.py   # content lint (--all lists everything, --rebaseline after fixing old debt)
python3 ../tests/t_codemap.py   # docs-dev/CODEMAP.md lists every file
```
- If `from playwright.sync_api import ...` fails:
  - `pip install playwright==<the version of the pre-installed node playwright>` (1.63.0 in Nov 2026)
  - `export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`
- Which tests to run for a change, and how to write tests (`window.__T`, shuffled options): `docs-dev/TESTING.md`.
- Then commit and `git push origin main`; Pages redeploys in a minute or two.

Sandbox note: cdn.jsdelivr.net, huggingface.co, fonts and github.io are blocked from the workspace, so real voice/speech models can't be heard or tested here. Test the plumbing with Playwright route mocks and say so honestly.

## Key product decisions (full list with dates and reasons: `docs-dev/DECISIONS.md`)
- **Radio calls (CAP 413):**
  - full callsign on first contact
  - circuit calls = callsign + position + intention
  - aircraft type only in the details call to a new unit, transit/joining requests and emergencies
  - the Ground taxi request and Circuits line-up still require type (Harry: keep for now, until checked against CAP 413)
- **Pressure:** **30 ft per hPa** everywhere, with 27 ft in brackets where it helps. Calculations use 30.
- **Diagrams:** style B only (signed off 27 Nov 2026), through the `ppl-diagram` skill and a review page on a branch before `main`.
- **Voices:** natural UK voices only, varied per station.
- **Transcripts:** every flight ends with a transcript of its radio exchanges.
- **Sync:** only progress (`ppl-hub-v1`) syncs, via Google Drive `appDataFolder`. Settings don't.
- The older claude.ai artifact "PPL(A) Revision" must not be overwritten.
