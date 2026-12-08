# Quiz what you know: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** On Today's route, replace the topic leg with "Quiz what you know": 10 untimed MCQs from note sections whose cards are in review or secure.

**Architecture:** Two new functions in `src/hub.html` (`knownPool`, `knownQuiz`) beside `mistakeQuiz`, run through the existing `startQuiz` screen with mode `'known'`; one new progress map `S.qa` (last day each question was answered here) with a `max` sync rule; `vToday` swaps the `pick` leg for the new leg. One new Playwright test.

**Tech Stack:** plain ES5 inside the `hub.html` IIFE; Python Playwright tests run from `src/` against `hub_test.html`.

**Spec:** `docs-dev/specs/2026-12-08-quiz-what-you-know-design.md`

## Global Constraints
- Everything stays inside the `hub.html` IIFE; never edit `docs/index.html` (build it with `cd src && python3 build.py`).
- Colours only from `:root` tokens; buttons and tiles at least 8 px apart; check 430 px, 800 px and desktop.
- British English, plain words. Leg copy: title "Quiz what you know", badge `N questions`, text "Multiple choice on sections you have started cards for, mixed across N topics.", CTA "Start quiz"; done text "Quiz done: S of N. Another tomorrow."
- Leg shown only when at least **5** questions are eligible; quiz length `min(10, eligible)`.
- No content changes; no change to the topic page's four steps.

## Review Focus
1. Progress saved before this change (no `qa` key), on the device or from Drive sync: the app must load, Today must render and the first quiz answer must create `S.qa`. (Test in Task 1.)
2. Quitting the quiz part way: the leg must not show as done; only answered questions get an `S.qa` day. (Test in Task 2.)
3. Yesterday's finished quiz: today the leg must be active again, not done. (Test in Task 2.)
4. An MCQ whose `ref.sec` matches no section, or a card whose `ref` is missing: excluded quietly, no error. (Test in Task 1: whole-bank pool build with every card seeded raises no page error and pool size ≤ 461.)
5. Every eligible question also in `S.miss`: pool falls below 5 and the leg is hidden, not an empty quiz. (Test in Task 1.)

---

### Task 1: The pool, the picker and `S.qa`

**Files:**
- Modify: `src/hub.html`: `freshS()` (~L765) add `qa:{}`; new `knownPool()` and `knownQuiz()` after `mistakeQuiz` (~L1490); answer recording (~L1584) writes `S.qa`; `syRule` (~L1612) adds `qa`; action switch (~L1553) adds `case'known'`.
- Modify: `src/build.py` L16: add `known:{pool:function(){return knownPool()},start:function(){knownQuiz()}}` to `window.__T`.
- Create: `tests/t_known.py` (same layout as `tests/t_today_read.py`: `check()`, `URL`, three viewports).

**Interfaces:**
- Produces: `knownPool() -> [{n, q}]` (`n` = NOTES index, `q` = raw quiz item `[q,o,a,why,ref,id]`), eligible and not in `S.miss`, in no particular order.
- Produces: `knownQuiz()`: picks and calls `startQuiz(qs,'known',null)`; toasts "Nothing to quiz yet" if the pool is empty.
- Produces: `S.qa[tid+'/'+qid] = today()` set when an answer is recorded in mode `'known'`.

- [ ] **Step 1: Write the failing tests** in `tests/t_known.py` (430 px only for these):
  - `pool empty with only new cards`: fresh `localStorage`, `__T.known.pool().length == 0`.
  - `pool only learned sections`: seed `ppl-hub-v1` with `cards` `{key:{b:1,d:<today+5>,n:1}}` for every card of topic `NOTES[0]` whose `ref.sec` is the first section's heading prefix; assert every pooled question's `ref.sec` resolves to a section that has a seeded card, and the pool is non-empty.
  - `pool skips mistakes`: add every pooled key to `miss`; reload; `pool().length == 0`.
  - `whole bank no errors`: seed every card with `b:3`; pool size between 1 and 461; no page errors.
  - `picker prefers unanswered`: seed a pool of more than 10; set `qa` to today for 5 of them; `__T.known.start()`; none of those 5 keys in `__T.ses.qs` (use `.key`), `len == 10`, `ses.mode == 'known'`.
  - `old progress without qa`: seed `ppl-hub-v1` without `qa`, start, answer one question (click option, confidence, check), `__T.S.qa` has that key = today.
  - `sync qa takes later day`: `__T.sync.merge({qa:{'a/q1':5}},{qa:{'a/q1':7}},{qa:{'a/q1':9,'b/q2':3}},true,[])['qa'] == {'a/q1':9,'b/q2':3}`.

- [ ] **Step 2: Run to see them fail**
  Run: `cd src && python3 build.py && python3 ../tests/t_known.py`
  Expected: FAIL (`__T.known` undefined).

- [ ] **Step 3: Implement**
  - Section resolution: same prefix rule as `refLine` (`heading.indexOf(ref.sec)===0`, first match). Build per topic the set of section indexes with a card where `getc(c.key).b>0`, using each card's `ref` (the card's ref is in the `NOTES` card array; follow how `n.cl` exposes it); a question is eligible when its own `ref.sec` resolves into that set.
  - Pick: sort by `S.qa[key]||-1` ascending, random tie-break (shuffle first, then stable sort), take 10, `mkQ` each.
  - `syRule`: `if(n===2&&t==='qa')return'max'`.
  - Guard old progress: read with `(S.qa||{})`, write with `S.qa=S.qa||{}`.

- [ ] **Step 4: Run to see them pass**
  Run: `cd src && python3 build.py && python3 ../tests/t_known.py`
  Expected: every line `PASS`, last line `PASS`.

- [ ] **Step 5: Commit**
  `git add src/hub.html src/build.py tests/t_known.py && git commit -m "Quiz what you know: question pool, picker and last-answered days"`

### Task 2: The leg on Today's route, and docs

**Files:**
- Modify: `src/hub.html` `vToday()` (~L1110–1122): remove the `pick` leg; add the known-quiz leg after the lesson/reading leg; weak-topic leg drops its `n!==pick` filter.
- Modify: `tests/t_known.py`: leg checks at all three viewports (light 430, dark 800, light 1280) with the `LAYOUT` check from `t_today_read.py`.
- Modify: `tests/run.py` (add `t_known` to the `ci` list and `PASS_FAIL`-style set where `t_today_read` is listed), `docs-dev/TESTING.md` (row "Today's route quiz: `t_known.py`"), `docs-dev/CODEMAP.md` (`knownPool`, `knownQuiz`, `S.qa`, `t_known.py`), `docs-dev/DECISIONS.md` (8 Dec entry: Harry, the design's five calls marked as defaults he approved).

**Interfaces:**
- Consumes: `knownPool()`, `knownQuiz()` from Task 1; quiz log entries `S.quiz[tid]` items `{d, s, n, m:'known', t}` written by the existing finish code (~L1494).
- Produces: leg button `data-a="known"`.

- [ ] **Step 1: Write the failing tests** (each viewport):
  - `leg hidden below 5`: seed cards so `pool().length` is 1–4; no `.leg:has-text("Quiz what you know")`.
  - `leg shows`: seed enough for ≥ 10; leg present with "10 questions" and "Start quiz"; no leg contains "next step"; layout clean.
  - `quit part way`: start, answer 1, End; back on Today the leg is not `.done`; `S.qa` has exactly 1 key.
  - `finish marks done`: start, answer all; Today shows `.leg.done:has-text("Quiz done")`.
  - `yesterday's quiz`: seed `quiz` entry `{d:today-1,m:'known',s:7,n:10,t:1}`; leg active.

- [ ] **Step 2: Run to see them fail**
  Run: `cd src && python3 build.py && python3 ../tests/t_known.py`
  Expected: FAIL on the leg checks.

- [ ] **Step 3: Implement the leg** with the copy in Global Constraints; "done" = any `S.quiz[*]` entry with `m==='known'&&d===today()`, score from the latest such entries summed for today's last quiz (`t` equal); topics count = distinct `n` in the pool.

- [ ] **Step 4: Run the tests**
  Run: `cd src && python3 build.py && python3 ../tests/t_known.py && python3 ../tests/run.py ci`
  Expected: `t_known` PASS; `run.py ci` all PASS (watch `t_todaytop`, `t_today_read`, `t_lesson`, `t_smoke`).

- [ ] **Step 5: Screenshot check** at 430, 800 and 1280 px of Today with the leg (deviceScaleFactor 1, looked at, not kept).

- [ ] **Step 6: Commit**
  `git add -A src tests docs-dev docs/index.html && git commit -m "Today: Quiz what you know replaces the topic leg"`
