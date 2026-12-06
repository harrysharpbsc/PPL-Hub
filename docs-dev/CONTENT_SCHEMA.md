# Content schema

Every format the app's study content uses, as it is today (1 Dec 2026). `src/content.py` enforces the topic
format and lints `radio.js`; the lab formats are not linted yet.

## Where content lives
| Content | File | Linted? |
|---|---|---|
| Topics: notes (sections), summaries, cards, MCQs | `src/content/<NN-subject>/<seq>-<slug>.json` | Yes, on every build |
| Lessons (written with the `teach` skill) | `src/lessons/<NN>-<lessonId>.json` | Yes, on every build |
| Known wrong facts and house rules | `src/content/errata.json` | Used by the lint |
| Radio drill bank (`RB`) | `src/radio.js` | Yes (no refs; see below) |
| Fly-and-talk flights (random scenarios) | `src/labs62.js` (`RND.*`), run by `flightLab` in `labs1.js` | No (tests: `t_rnd*`, `t_grade`) |
| Cheat sheets (`KEYS`) | `src/labs70.js` | No |
| Lab questions, scenarios, checklists | `src/labs2.js`–`labs4.js`, `labs6*.js` | No |
| Diagrams | `src/labs84*.js`, `labs85sky.js`, `labs86al.js` (`DSEC[topic]`) | `t_dgsize`, `t_dgtext`, `t_secdg` |

## Topic file (`src/content/NN-subject/<seq>-<slug>.json`)
| Key | Required | Meaning |
|---|---|---|
| `seq` | yes | Position in `NOTES`. **Never renumber** existing topics. New topics take the next free number. |
| `id` | yes | Stable topic id (lowercase slug). Part of every progress key. **Never edit or reuse.** |
| `s` | yes | Subject index in `SUBJECTS` (`src/data.js`): 0 Air Law, 1 AGK, 2 FPP, 3 HPL, 4 Met, 5 Nav, 6 Ops, 7 PoF, 8 Comms. |
| `topic` | yes | Display name. Can be renamed (progress is keyed on `id`). |
| `num` | from notes | Number of Harry's Obsidian note (`03 Rules of the Air.md` → 3). Absent for CAA-guidance topics. |
| `order` | yes | Sort order on the subject page (`num*10` for note topics). |
| `conf`, `status` | yes | Legacy metadata; every topic is `weak` / `draft` and nothing varies them (BACKLOG "Later"). |
| `summary` | yes | 3–5 sentences: the rules to know, with the numbers. |
| `src` | CAA topics | `[[title, url], ...]` for topics paraphrased from CAA guidance. |
| `note` | from notes | `{file, modified, sha}` of the Obsidian note it came from (used by `ppl-notes-sync`). |
| `sections` | yes | `[[heading, [bullet, ...], sid], ...]`; `sid` is the section's stable id (`s` + 6 chars). Sections can be reordered. |
| `sum` | yes | `{heading: one-line summary}` for every heading. Headings must be unique across all topics (`SUM` is global). |
| `cards` | yes | List of cards (below). |
| `quiz` | yes | List of MCQs (below). |

### Card
```json
{"id": "c1x9k2a", "q": "Which ICAO Annex covers the rules of the air?", "a": "Annex 2.", "m": "optional memory aid",
 "ref": {"sec": "SERA and the UK rules of the air", "rule": "ICAO Annex 2"}}
```
- `id` (`c` + 6 chars) is the progress key with the topic id; `q` can be reworded freely.
- `a`: one fact, under about 160 characters (lint warns above that, or with 3+ `;` clauses).

### MCQ
```json
{"id": "q0m4zt7", "q": "Which code do you set after radio failure?",
 "o": ["7000", "7500", "7600", "7700"], "a": 2,
 "why": "7600 is radio failure. 7700 is emergency, 7500 unlawful interference, 7000 the UK conspicuity code.",
 "ref": {"sec": "Radio failure and lost procedures"}}
```
- Exactly 4 options; `a` is the index of the right one. Options are shuffled at run time.
- `id` (`q` + 6 chars) is the progress key; everything else can be reworded freely.
- Writing standards: `QUESTION_WRITING_GUIDE.md`.
- The generated JS (`content.to_js`) turns cards into `[q, a, ref, id]` and MCQs into `[q, o, a, why, ref, id]`
  arrays inside `NOTES`. That is build output: never edit it.

### `ref`
`{sec, rule?, p?}`:
- `sec` (required): the start of a section heading **in the same topic**; the fact must be in that section.
- `rule`: the regulation it rests on, e.g. `SERA.3210`, `ANO art. 249`, `Part-FCL.040`, `Part-NCO.GEN.105`, `CAP 413 4.1`.
- `p`: a page in the topic's `src` document.

### Lint (`python3 ../tests/t_content.py`, also run by every build)
- **Errors (build fails):** duplicate topic / heading / question; section without summary; malformed quiz
  item; "all/none of the above"; missing or dangling `ref`; right option clearly the longest (≥ 1.3× the
  average wrong one); a subject where over 35% of right answers are the longest; anything matching
  `errata.json`.
- **Warnings:** long card answers; items with no `ref.rule` (625 today); sections no item points at (39).
- `lint_baseline.json` holds old accepted errors. It is empty and should stay that way.

### `errata.json`
`[{"re": regex, "unless"?: regex, "msg": why it's wrong}]`. Add an entry whenever a wrong fact is found
(e.g. a textbook answer key error), so it can't come back.

## Lessons (`src/lessons/<NN>-<lessonId>.json`, Dec 2026)
A short lesson built from one topic's note sections and diagrams, written with the `teach` skill
(`docs-dev/teach/README.md` says how). Shown on Today ("Today's lesson") and as a topic's "Take the lesson" step.
```json
{"id": "operations-of-aircraft", "topic": "operations-of-aircraft", "part": 1,
 "title": "...", "win": "the one thing you can do afterwards", "why": "why it matters", "minutes": 6,
 "sections": [{"h": "heading", "md": "lesson markup", "notes": ["s3d4kk2"], "check": "lthahkk"}],
 "quiz": [{"id": "lthahkk", "q": "...", "o": ["4 options, same number of words"], "a": 1, "why": "...", "ref": {"sec": "..."}}],
 "primary": {"title": "The Air Navigation Order 2016", "url": "optional https://...", "note": "what to read there"}}
```
- `id`: stable lesson id (progress key, `S.les[id]`). `topic`: the topic id. `part`: order within the topic (default 1).
  Lessons are numbered in course order (as Today's reading) by `content.py`, so numbers are never stored.
- `notes`: section ids of the topic whose diagrams show with this lesson section. `check`: a quick-check question
  asked after the section (write the question's index until `--assign-ids` swaps in its id).
- Questions: ids `l` + 6 chars, from `python3 content.py --assign-ids` (locked as `lesson/<lessonId>/<id>`; retire
  deleted ones in `retired_ids.json`). Questions not used as quick checks make the lesson check (at least 3).
- Markup: blocks split by a blank line: paragraph; list (`- `); table (`|` rows, second row `---`); callout
  (`!trap `, `!tip `, `!note `). Inline: `**bold**`, `*italic*`, `` `key figure` ``, `\*`. No HTML (lint error).
  Straight quotes are curled when shown.
- Lint errors: shape; unknown topic, note section or `ref.sec`; quick check missing or used twice; no quick check;
  fewer than 3 lesson-check questions; options not 4 distinct or not the same number of words; "all of the above";
  `errata.json` hits. Warning: the right answer always in the same position.

## Radio drill bank (`src/radio.js`, `var RB = {...}`)
Linted on every build (Dec 2026, `content.lint_radio`); no `ref`s (Harry: lint only for now).
- **Errors:** bad shape; duplicate RT facts questions, standard words, read-back ATC lines or scenario ids;
  "all/none of the above"; the correct read-back repeated among the wrong ones; a call piece in both `ans`
  and `dis`; a scenario step with a bad answer index or a repeated option; `errata.json` hits.
- **Warnings:** an RT facts question whose right option is clearly the longest; a `why` under 40 characters.
  (9 and 7 today: BACKLOG "Next".)
- **Not checked:** option length on read-backs, calls and scenarios: a complete read-back or call is longer
  than the incomplete wrong ones by design.

Formats:
| Key | Shape | Used for |
|---|---|---|
| `facts` | `[question, [4 options], correctIndex, why]` | RT facts quiz |
| `prow` | `[word, meaning]` | Standard words and phrases |
| `rbk` | `{atc, ok, bad: [3], why}` | Read-back drill: pick the correct read-back of `atc` |
| `calls` | `{ctx, ans: [pieces in order], dis: [distractor pieces], why}` | Build a call from pieces |
| `emerg` | same as `calls` | MAYDAY / PAN calls |
| `scen` | `{id, title, desc, steps: [{ctx, q, opts, a, why}]}` | Branching radio scenarios |

## Fly-and-talk flights (`src/labs62.js`)
`RND.xc`, `RND.circ`, `RND.ctlarr`, `RND.ctldep` each return a fresh random flight:
`{brief, route, bg, alt, speed, intro, cap(d), events}`. Events are made with:
- `mcq(at, {cap, who?, atc?, q, opts: [right, wrong, wrong, wrong], why})`: an option-tile question at
  distance `at` along the route. The right option is first (`a = 0`); the app shuffles.
- `bld(at, {cap, q, ans: [required pieces in order], opt?: [optional pieces], bank: [distractors], why})`:
  a radio call the pilot builds or speaks; marked by `vGradeBuild` (`labs1.js`).
Callsigns, frequencies, squawks and airfields are random (`csign`, `freq`, `AIRF`, `TYPES`). Every flight
ends with a transcript. Rules for writing them: `ppl-rt-scenario` skill.

## Stable ids (Dec 2026)
Progress is keyed on `topicId/itemId`, so renaming a topic, rewording a question or card front, and
reordering sections no longer reset anything.
- **Never edit or reuse an id.** New topics, sections and items get ids from
  `cd src && python3 content.py --assign-ids` (`assemble.py` runs it). The lint fails on missing, malformed or
  duplicate ids.
- **Deleting an item, section or topic:** add its id (`topicId/itemId`, or the bare topic id) to
  `src/content/retired_ids.json`. A retired id is never reused (the lint checks).
- **Files** (all in `src/content/`):
  - `ids_lock.json`: `migrated` = every old text key → id at migration (1 Dec 2026), `added` = ids given
    since. Every locked id must exist or be retired.
  - `topic_map.json`: old topic name → topic id, **frozen at migration**; used only by the app's one-off
    migration of old-format progress. Never regenerate it.
  - `id_exceptions.json`: hash collisions resolved at assignment (empty today).
- **How ids were made:** item id = `c`/`q`/`s` + `H("Topic name|question")` (or `|sectionIndex`), where `H` is
  FNV-1a 32-bit over UTF-8, low-order 6 base-36 digits. Computed once and frozen, so the app can turn any
  old-format key into its id with the same hash (`idH` in `hub.html`).
- **Changing only this item's progress:** none of the above. Ids are permanent; there is no way (and no
  need) to reset one item's progress from the content.
