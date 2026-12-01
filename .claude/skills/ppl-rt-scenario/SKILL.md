---
name: ppl-rt-scenario
description: Add or change radiotelephony practice in Harry's PPL Study Hub (UK PPL(A) revision app) - a fly-and-talk flight (cross-country, circuit, Class D arrival/departure, joining), a step in one, a read-back or call-building drill, an emergency call or an RT fact question in radio.js - with UK CAP 413 phraseology and the app's agreed call formats (full callsign first, circuit calls = callsign + position + intention, aircraft type only where agreed), randomised callsigns/frequencies inside the existing lab, option tiles for non-radio decisions, a transcript at the end, and the flight tests. Use when Harry asks for a new radio scenario or flight, says a call, read-back or ATC line is wrong or marked unfairly, wants more radio drills, a new airfield type, a new emergency, or asks "is this call right?" - even if he doesn't name this skill.
---

# Radio practice: drills and fly-and-talk flights

Formats are in `docs-dev/CONTENT_SCHEMA.md` ("Radio drill bank", "Fly-and-talk flights"). Radio decisions
(with dates and reasons) are in `docs-dev/DECISIONS.md` → "Radio calls". Work on the session branch.

## Where things live
| What | File |
|---|---|
| RT facts MCQs, standard words, read-backs, call building, MAYDAY/PAN, branching scenarios | `src/radio.js` (`RB`) |
| Random flight generators (`makeXC2`, `makeCirc`, `makeCtl`) and helpers (`mcq`, `bld`, `csign`, `freq`, `AIRF`, `TYPES`) | `src/labs62.js` |
| Flight runner, call marking (`vGradeBuild`), voice answering | `src/labs1.js` (`flightLab`) |
| Joining and Class D labs | `src/labs60.js` |
| ATC voices / speech recognition | `src/labs64tts.js`, `src/labs65asr.js` |

## Rules for every call
1. **Phraseology from CAP 413** (and Safety Sense 22 for GA practice). If you can't check a call against
   CAP 413 (the CAA site is blocked from cloud sessions), say so and ask Harry for the PDF; don't guess.
2. **The app's agreed formats** (DECISIONS.md):
   - full callsign on first contact; abbreviated only after the station has used it
   - circuit calls = callsign + position + intention (runway optional, no QFE in position reports)
   - overhead join: "overhead" and "deadside descending", either order
   - aircraft type only in: the details call to a new unit, transit/joining requests, emergencies;
     **plus, for now, the Ground taxi request and the Circuits line-up call** (Harry, 30 Nov)
   - emergencies in CAP 413 order: prefix ×3, station, callsign, type, nature, intentions, position/level/heading, pilot qualifications, other info
3. **Decisions that are not radio calls are option tiles** (`mcq`), never the speech box.
4. **Randomise inside the existing lab** (new airfield, runway, circuit side, hazard via the generator).
   Never add a separate "random" lab entry.
5. **Fictional places and callsigns only** (existing `AIRF`, `csign`); no real brands in the app's branding.
6. Every flight ends with a **transcript** of its exchanges (the runner does this: keep `atc`/`who` on events).
7. Voices are natural UK voices, varied per station: set `who` to the station name so the voice differs.

## Writing a flight event
- `mcq(at, {cap, who, atc, q, opts: [right, wrong, wrong, wrong], why})`: right option first (the app
  shuffles); distractors differ by one element (wrong runway, missing callsign, "Roger" instead of a read-back).
- `bld(at, {cap, q, ans: [required pieces in order], opt: [optional pieces], bank: [distractors], why})`:
  required pieces are what the marker insists on, so they must match the agreed formats above; put
  genuinely optional items (station name after first contact, runway in circuit calls) in `opt`.
- `at` is the distance along the route; events must be in increasing `at`.
- `why` says what CAP 413 wants and why the tempting alternative is wrong.

## Tests (from `src/`, after `python3 build.py`)
| Changed | Run |
|---|---|
| Any flight / generator | `t_rnd.py`, `t_rnd2.py`, `t_ops2.py`, `t_circ.py`, `t_xc2.py`, `t_tf.py`, `t_rmap.py` |
| Call marking or `bld` pieces | `t_grade.py`, `t_fl.py`, `t_ta.py`, `t_ts.py` |
| `radio.js` | `t_smoke.py` (opens every drill), `t_grade.py` |
| Voices / listening | `t_listen.py`, `t_voice.py`, `t_ntts*.py` (mocked CDN: say the real models weren't heard) |
Always `t_smoke.py` and `t_scan.py`/`t_sp.py` (spacing) last. Check the flight at ~430 px and ~800 px.

## Hand over
Tell Harry, per changed call: the old and new wording and the CAP 413 point it rests on (or "not checked
against CAP 413 yet"). Record any new call-format decision in `DECISIONS.md`. Ship through **`ppl-ship`**.

## Common mistakes
| Mistake | Instead |
|---|---|
| Type in a circuit call | Only where the decisions list says |
| Abbreviated callsign on first contact | Full callsign until the station abbreviates |
| A non-radio choice in the speech box | `mcq` option tiles |
| A new "Random circuits" lab | Randomise inside the existing lab's generator |
| Station name required in every call | Optional after first contact (`opt`) |
| "Over" / "Out" in normal VHF calls | Not normally used on VHF (CAP 413; in `errata.json`) |
