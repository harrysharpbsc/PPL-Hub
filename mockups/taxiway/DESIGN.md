# Design mock-up D: "Taxiway" (4 Dec 2026, draft)

A proposal only. It does not touch the live app (`src/`, `docs/`, `main`).
Open `mockups/taxiway/index.html` (built by `python3 mockups/taxiway/build.py`). Screenshots: `shots/`
(430 px phone, 800 px tablet, light and dark; 1280 px desktop, light). The page works: tabs switch screens,
the quiz answers, Subjects opens the note, and the moon button switches the theme. `?theme=dark` and `#today`,
`#quiz`, `#subject`, `#notes` open a screen directly.

Real content comes from `src/content` at build time: subject and topic counts, the Air Law topic list, the whole
Rules of the Air note, and quiz item `qj6e1h4`. **Progress figures (58%, topic percentages, the week) are sample data.**

## The idea
The app is an aerodrome you find your way around by its signs. Harry chose this direction on 4 Dec 2026 over
"Circular" (AIC/NOTAM papers) and "Logbook".
- **Location sign** (yellow text and border on black) = where you are: the current tab, Today, the subject, the
  note number, the current question, and the section you're reading in the sticky strip above the notes.
- **Direction signs** (black on yellow, with an arrow) = what to do next: the day's legs on Today and every main button.
- **Mandatory signs** (white on red) = stop or wrong: a wrong answer, and the "Hold" before mock exams.
- **Holding-point marking** (two solid and two dashed yellow lines) separates practice from the mock exam on Today:
  the mock is "on the runway side".
Everything else is a standard panel, list, button or tab, so the signs stay rare enough to mean something.

## Tokens
| Name | Light | Dark | Use |
|---|---|---|---|
| Ground (apron concrete / asphalt) | `#E8E7E1` | `#121315` | page |
| Panel | `#FAF9F6` | `#1C1E21` | grouped lists |
| Ink | `#141516` | `#ECEBE6` | text, progress fill |
| Ink 2 | `#4B4D51` | `#ABADB2` | secondary text |
| Sign black / sign yellow | `#121212` / `#F2C200` | same | signs, primary buttons |
| Mandatory red | `#BF1530` | `#E2405A` | wrong answer, hold |
| Centreline green | `#17733F` | `#52C47F` | right answer, subject over 75% |
| Edge-light blue | `#1F59C9` | `#86ABFF` | links, focus ring |

Type: **Archivo** (variable, OFL, self-hosted from `fonts/`). Wide and heavy (`font-stretch` 116–118%, capitals)
for sign lettering; normal width for reading. Notes body 16.5 px, under about 68 characters a line. Tabular figures throughout.
Radii: panels 10, buttons 6, signs 3 (signs are rectangles). Every tap target 44 px or more, gaps 8 px or more.

## Layout
- Phone and tablet: the same six tabs at the bottom, solid (not glass). Desktop (≥ 1100 px): a left rail.
- Today: the day's legs as a list with a sign at the start of each row; the first one is open, with its button.
  Then a plain stats row, the subjects against the pass mark, and the week.
- Every progress bar carries the 75% pass mark as a tick, and a word ("17 to go", "Ready", "Not started").
- One piece of motion: the feedback panel rises in after an answer (off under reduced motion).

## Breaks with earlier decisions: Harry to decide
- **Magenta** is gone (it was for Today's route and the 75% tick). The tick is now an ink tick on every bar.
- **The glass tab bar** (1 Dec) is replaced by a solid bar with the current tab as a location sign.
- The logo is kept as it is (navy), which sits a little apart from the black and yellow. A logo version in sign colours would need his sign-off.

## Not drawn yet
Radio, Labs and Progress screens, flashcards, mock exam set-up, diagrams (style B would stay as it is).
