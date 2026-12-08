# Today's route: "Quiz what you know" replaces the topic leg (design, 8 Dec 2026)

## Intent
Harry: the route's third leg ("next step" of the first unfinished topic) mostly lands on "Recall the cards",
which offers the whole deck of the next topic. He wants that leg to be a **10-question, untimed,
multiple-choice quiz on what he has already learned**: questions from material whose cards are **in review
or secure**, never from new cards. Daily review and Today's lesson stay as they are.

Why the old leg goes: "Recall the cards" is only done when every card is secure (weeks of spacing), so the
leg sticks on one topic; since 6 Dec, finishing a lesson already feeds that topic's new cards into the daily
review; the pre-test and lesson steps duplicate the lesson leg.

## Goals
- Exam-style retrieval of learned material, interleaved across subjects, once a day.
- Only material Harry has met through his cards.

## Non-goals
- No change to the topic page's four steps, the mock exams, the daily review or the lessons.
- No content changes.

## Anti-goals
- Questions on sections he hasn't started (new cards only) - the thing he asked to avoid.
- A timer.

## Approaches (Harry picked the first)
1. **MCQs from "learned" sections (picked).** An MCQ is eligible when its `ref.sec` section has at least one
   card that has left "new" (`getc(key).b > 0`, i.e. learning or secure). 453 of 461 MCQs share a section
   with cards. Reuses the normal quiz screen, like Fix mistakes.
2. Ask the cards again as questions - rejected: repeats the daily review.
3. Eligibility by finished lesson - rejected: brings in sections whose cards are still new.
4. The mock-exam screen - rejected: timed, no confidence rating.

## Design
- **Eligible pool:** every MCQ whose `ref.sec` resolves (same heading-prefix match the app uses for
  "From your note") to a section of its topic that has at least one card, by its own `ref.sec`, with `b > 0`.
  *(My call)* Questions currently in `S.miss` are left out: they are already in Fix mistakes.
- **Pick:** 10 questions (fewer if fewer are eligible). Questions never answered in this quiz first, then the
  ones answered longest ago; random within ties. Needs a per-question "last answered" day:
  *(my call)* new progress field `S.qa[key] = day`, written when this quiz records an answer, merged on sync
  by taking the later day, like the other progress maps.
- **Run:** `startQuiz(qs, 'known', null)`: the existing quiz screen, untimed, with the confidence rating, the
  "From your note" line, wrong answers into `S.miss`, results logged per topic in `S.quiz` with `m:'known'`.
- **Today's route** (in order): Daily review; Today's lesson / reading; **Quiz what you know**; Fix mistakes
  or a weak topic (unchanged). The old topic leg (`pick`) is removed; the weak-topic leg no longer needs to
  skip it.
  - Leg text: "Quiz what you know", `10 questions`, "Multiple choice on sections you have started cards
    for, mixed across N topics." CTA "Start quiz".
  - *(My call)* Shown when at least **5** questions are eligible; before that it is not shown.
  - *(My call)* **Done for the day** when a `known` quiz was finished today (found from `S.quiz` entries with
    `m:'known'` and `d === today()`): shown ticked, "Quiz done: S of N. Another tomorrow." No new field needed.
- **Practice tab** *(my call)*: no new button for now; can be added later if Harry wants it off-route.

## Tests
- New Playwright test (`tests/t_known.py`): seed cards and progress; check the leg is hidden below 5 eligible
  questions; only eligible questions are asked (never a section with only new cards, never a question in
  `S.miss`); not-recently-answered first; finishing marks the leg done for today; `S.qa` merges on sync.
- Then `t_todaytop`, `t_smoke`, the layout check at 430 / 800 px / desktop, and `run.py quick`.

## Docs
`DECISIONS.md` entry; `CODEMAP.md` (new function and test); `TESTING.md` row for the test; session log.

## Left to the builder
Function names, the exact section-resolution helper to reuse, wording tweaks that keep the meaning.
