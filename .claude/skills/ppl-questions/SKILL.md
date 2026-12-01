---
name: ppl-questions
description: Write new flashcards and exam-style multiple-choice questions for an existing topic or note section in Harry's PPL Study Hub (UK CAA PPL(A) revision app) - from the facts in his note section only, in the CAA exam's style (one-element distractors, rule with and without its caveat, unit pairs, scenarios), each with a source ref and an explanation of the trap, without changing existing questions' wording (progress keys). Use when Harry asks for more questions or cards on a topic, says a section has too few questions or none ("Radio in the ATZ has no questions"), wants harder or scenario questions, wants a topic's quiz topped up before a mock, or when the lint warns that a section has no items pointing at it - even if he doesn't name this skill. Not for new topics from scans (ppl-scans) or fixing existing items (ppl-content-review).
---

# Writing new cards and questions for an existing topic

New items go into an existing topic file in `src/content/<NN-subject>/`. Format: `docs-dev/CONTENT_SCHEMA.md`.
Standards and worked examples: **`docs-dev/QUESTION_WRITING_GUIDE.md`** (read it first). Work on the
session branch, in British English.

## 1. Pick the gap
- Sections with no items: `cd src && python3 ../tests/t_content.py --all | grep uncovered`
- Per-topic counts: `python3 syllabus.py --topics`
- Or the section/topic Harry named. Read the topic file's `sections` for it, and Harry's note if the
  section is thin (Drive, via `ppl-notes-sync` step 1 to find it).

## 2. Write from the note, nothing else
- Every fact must be in the section you will put in `ref.sec`. If the exam needs a fact the note lacks,
  tell Harry (he may add it to his note) instead of writing it in.
- **Don't invent aviation facts or numbers.** If you're not sure of the UK rule, leave the item out and list
  it for Harry with the source that would settle it.
- Practice Questions at the end of his note are a style model: never copy their wording (the repo is public),
  and check their answer key (it has been wrong before).
- Aim for: 2–4 cards and 1–3 MCQs per section that has none; scenario questions where the exam uses them.

## 3. Shape each item
- **Card:** `{"q", "a", "ref"}` (+ `"m"` only if a memory aid really helps). One fact; answer under ~160 chars.
- **MCQ:** `{"q", "o": [4], "a": index, "why", "ref"}`. Distractors as long and specific as the right
  answer, differing by one element; the `why` covers the right answer and the main trap.
- **`ref`:** `{"sec": "<start of the section heading>", "rule": "<regulation, when one exists>"}`.
- **Append** new items to `cards` / `quiz`. Never reword an existing `q` (it is the progress key) and
  never reorder `sections`.

## 4. Check and hand over
```
cd src
python3 ../tests/t_content.py      # must PASS
python3 build.py && python3 ../tests/t_ref.py && python3 ../tests/t_smoke.py
```
Then run the **`ppl-content-review`** skill on the new items (fact check, optional `aviation-reviewer`
agent, review page). Ship only through **`ppl-ship`**, on Harry's say-so.

## Common mistakes
| Mistake | Instead |
|---|---|
| Right answer is the longest or the only precise one | Give the wrong options the same detail and caveats |
| "Why" restates the answer | Name the tempting wrong option and why it's wrong |
| Fact from memory, not in the note | Leave it out; tell Harry the note is missing it |
| Rewording an old question to "improve" it | Leave `q`; reword options, answer and `why` only |
| ICAO value where the UK differs | Test the UK rule; mention ICAO in the `why` |
| 27 ft per hPa | 30 ft per hPa (27 ft in brackets) |
