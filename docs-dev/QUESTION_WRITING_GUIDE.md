# Question writing guide

How to write cards and MCQs for the PPL Study Hub so they test what the CAA exam tests, and can't be
answered by spotting the odd option out. The format is in `CONTENT_SCHEMA.md`; the lint enforces part of
this guide, and the `ppl-content-review` skill checks the rest.

## Sources and honesty
- **Every fact comes from Harry's note section** (`ref.sec`) and, where one exists, the rule it rests on
  (`ref.rule`: SERA, UK ANO, Part-FCL, Part-NCO, CAP 413...). If the fact is not in the note, either add it
  to the note (on his say-so) or drop the item.
- **Never invent aviation facts.** If unsure, mark the item for Harry ("TBC — needs source") and leave it out.
- **UK practice first.** Radio: CAP 413 and Safety Sense 22. Air law: UK ANO, retained SERA, ICAO. Say where
  the UK differs from ICAO, and test the UK rule.
- **House rules:** 30 ft per hPa (27 ft in brackets where precision helps); calculations use 30.
- **Textbook practice questions are a style model only.** Harry's notes may end with a Practice Questions
  section copied from his textbooks. Copy the *habits*, never the wording (the repo is public).
- **Check the textbook answer key before relying on it.** Known error: the Rules of the Air key said ATC is
  "ultimately responsible for avoiding collisions"; it is the pilot in command (SERA.3201). Add any new
  key error to `src/content/errata.json`.

## What a good MCQ looks like
1. **One clear question, one right answer.** No "all/none of the above" (options are shuffled), no double negatives.
2. **Distractors that differ by one element.** "heading and speed" vs "heading and height"; "within 10 NM
   and 1,000 ft" vs "within 5 NM and 500 ft".
3. **The right rule with and without its caveat.** "the lower aircraft has priority" vs "the lower aircraft
   has priority, but must not cut in on one on final".
4. **Unit and number pairs.** Metric/imperial ("300 m (1,000 ft) within 600 m"), and boundary values
   ("5,700 kg" vs "more than 5,700 kg").
5. **Scenarios** where the exam uses them: relative bearing plus which navigation light you can see; a call
   and its correct read-back.
6. **Options alike in length and detail.** The right answer must not be the longest or the only specific
   one. The lint fails a right option ≥ 1.3× the average wrong one, and a subject where over 35% of right
   answers are the longest.
7. **The `why` says why the answer is right and why the tempting option is wrong.** One or two sentences.
   A `why` that only restates the answer is too thin.
8. **One `ref` per item** pointing at the section that holds the fact.

## What a good card looks like
- One fact per card; the answer under about 160 characters.
- The front is a question you could be asked, not a heading ("What does a red Morse group from the ground
  mean?", not "Identification beacons").
- A memory aid (`m`) only when it genuinely helps.

## Worked examples (from the app)

**Good: one-element distractors, a `why` that covers the traps** (Aerodromes):
> At a civil aerodrome, what does the identification beacon show?
> - **A green two-letter Morse group every 12 seconds**
> - A red two-letter Morse group every 12 seconds
> - Alternating white and green flashes
> - A green two-letter Morse group every 10 seconds
>
> *Why:* Green Morse every 12 seconds is civil. Red is military, and alternating white/green is an
> aerodrome beacon, not an identification beacon.

Each wrong option changes exactly one thing (colour, pattern, interval), and the `why` explains two of them.

**Good: boundary value** (Operations of Aircraft):
> Which maximum seating configuration meets the complex threshold?  9 / 12 / 19 / **20**
>
> *Why:* More than 19, so exactly 19 does not qualify.

The trap is the number in the rule itself (19); the `why` names it.

**Good: lists the neighbours** (Rules of the Air):
> Which CAA publication usually binds the ANO with the assimilated rules of the air?
> **CAP 393** / CAP 413 / CAP 637 / CAP 1535
>
> *Why:* CAP 393. CAP 413 is the radiotelephony guide, CAP 637 the visual aids handbook and CAP 1535 the Skyway Code.

**Too thin: fix the `why`** (GA radiotelephony practice):
> Which code do you set after radio failure?  7000 / 7500 / **7600** / 7700
>
> *Why (now):* "7600 is radio failure."
> *Better:* say what each tempting code is for, so the miss teaches something.

52 items have a `why` under 40 characters (audit, 1 Dec). Rewording a `why` doesn't reset progress.

## Checklist before you hand items to `ppl-content-review`
- [ ] Fact is in the referenced note section; `ref.sec` matches a heading start; `ref.rule` where one exists
- [ ] UK rule, UK/ICAO difference noted; 30 ft per hPa
- [ ] 4 options, one right, alike in length and detail; no "all/none of the above"
- [ ] Distractors differ by one element; caveat/no-caveat and unit pairs used where natural
- [ ] `why` covers the right answer and the main trap
- [ ] Own wording, not the textbook's
- [ ] Every new item has an `id` (`python3 content.py --assign-ids`); no existing `id` edited
- [ ] `cd src && python3 ../tests/t_content.py` passes
