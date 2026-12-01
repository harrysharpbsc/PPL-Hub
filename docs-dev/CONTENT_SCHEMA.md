# Content schema

Every format the app's study content uses, as it is today (1 Dec 2026). `src/content.py` enforces the topic
format; the radio and lab formats are not linted yet (BACKLOG "Now" item 7).

## Where content lives
| Content | File | Linted? |
|---|---|---|
| Topics: notes (sections), summaries, cards, MCQs | `src/content/<NN-subject>/<seq>-<slug>.json` | Yes, on every build |
| Known wrong facts and house rules | `src/content/errata.json` | Used by the lint |
| Radio drill bank (`RB`) | `src/radio.js` | No |
| Fly-and-talk flights (random scenarios) | `src/labs62.js` (`RND.*`), run by `flightLab` in `labs1.js` | No (tests: `t_rnd*`, `t_grade`) |
| Cheat sheets (`KEYS`) | `src/labs70.js` | No |
| Lab questions, scenarios, checklists | `src/labs2.js`–`labs4.js`, `labs6*.js` | No |
| Diagrams | `src/labs84*.js`, `labs85sky.js`, `labs86al.js` (`DSEC[topic]`) | `t_dgsize`, `t_dgtext`, `t_secdg` |

## Topic file (`src/content/NN-subject/<seq>-<slug>.json`)
| Key | Required | Meaning |
|---|---|---|
| `seq` | yes | Position in `NOTES`. **Never renumber** existing topics. New topics take the next free number. |
| `s` | yes | Subject index in `SUBJECTS` (`src/data.js`): 0 Air Law, 1 AGK, 2 FPP, 3 HPL, 4 Met, 5 Nav, 6 Ops, 7 PoF, 8 Comms. |
| `topic` | yes | Display name. **Part of every progress key: never rename.** |
| `num` | from notes | Number of Harry's Obsidian note (`03 Rules of the Air.md` → 3). Absent for CAA-guidance topics. |
| `order` | yes | Sort order on the subject page (`num*10` for note topics). |
| `conf`, `status` | yes | Legacy metadata; every topic is `weak` / `draft` and nothing varies them (BACKLOG "Later"). |
| `summary` | yes | 3–5 sentences: the rules to know, with the numbers. |
| `src` | CAA topics | `[[title, url], ...]` for topics paraphrased from CAA guidance. |
| `note` | from notes | `{file, modified, sha}` of the Obsidian note it came from (used by `ppl-notes-sync`). |
| `sections` | yes | `[[heading, [bullet, ...]], ...]`. **Keep the order**: per-section progress uses the index. |
| `sum` | yes | `{heading: one-line summary}` for every heading. Headings must be unique across all topics (`SUM` is global). |
| `cards` | yes | List of cards (below). |
| `quiz` | yes | List of MCQs (below). |

### Card
```json
{"q": "Which ICAO Annex covers the rules of the air?", "a": "Annex 2.", "m": "optional memory aid",
 "ref": {"sec": "SERA and the UK rules of the air", "rule": "ICAO Annex 2"}}
```
- `q` is the progress key (`topic + "|" + q`): **don't reword an existing one** without warning Harry.
- `a`: one fact, under about 160 characters (lint warns above that, or with 3+ `;` clauses).

### MCQ
```json
{"q": "Which code do you set after radio failure?",
 "o": ["7000", "7500", "7600", "7700"], "a": 2,
 "why": "7600 is radio failure. 7700 is emergency, 7500 unlawful interference, 7000 the UK conspicuity code.",
 "ref": {"sec": "Radio failure and lost procedures"}}
```
- Exactly 4 options; `a` is the index of the right one. Options are shuffled at run time.
- `q` is the progress key; options, `a`, `why` and `ref` can be reworded freely.
- Writing standards: `QUESTION_WRITING_GUIDE.md`.
- The generated JS (`content.to_js`) turns cards into `[q, a, ref]` and MCQs into `[q, o, a, why, ref]`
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

## Radio drill bank (`src/radio.js`, `var RB = {...}`)
Not linted and no `ref` yet. Formats:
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

## What resets progress
| Change | Resets |
|---|---|
| Rename a topic | All its cards and quiz history |
| Reword a card `q` or MCQ `q` | That item |
| Reorder, insert before or delete sections | Per-section progress for that topic |
| Reword `a`, options, `why`, `ref`, summaries, bullets | Nothing |
| Append new sections, cards or MCQs | Nothing |
Warn Harry before any change in the first three rows. Stable item IDs (BACKLOG "Now") will remove this.
