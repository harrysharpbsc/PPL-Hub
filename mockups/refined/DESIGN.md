# Mock-up E: "Plotted route", refined (4 Dec 2026)

The current app with a visual refinement pass: same layout, screens, navigation, wording and behaviour.
Harry chose this over mock-up D ("Taxiway", removed). The change itself is the "Refinement pass" CSS block at
the end of `src/hub.html` (see DECISIONS, Design, 4 Dec 2026).

- **Clickable version:** this branch's `docs/index.html` (or `src/hub_download.html` after `python3 build.py`). It is
  the real app, so every screen works. It goes live on Pages once the PR merges.
- **Screens:** `shots/`: every tab plus a subject, a topic and a flashcard, at 430 and 800 px, light and dark.
- **Before and after:** `compare/`: left is `main`, right is this version. (The flashcard is drawn at random, so the
  two sides show different cards.)

## What changed and why
| Change | Principle |
|---|---|
| Radii: panels 16, inside panels 12, chips round (was 8/12/14/16/18/26) | Consistency |
| One faint shadow on every panel | Consistency, figure and ground |
| Small text on two sizes (14 and 13.8 px), never under 12 px | Type scale, readability |
| Card, row, step and accordion titles share one face and weight | Hierarchy |
| `--ink-3` #6E7A90 → #5E6A80 (4.2:1 → 5.3:1 on the page); tab labels and chevrons one step darker | Contrast |
| 18 px padding in panels, 14–16 px in options and tiles | Spacing rhythm |
| Tabular figures for scores, counts and timers | Alignment |
| Hover and press on every button kind | Feedback |
| Focus rings drawn inside list rows and accordions | Accessibility |
| Every two-way switch is one pill, options 8 px apart | Consistency, the 8 px rule |
| Again / Hard / Good / Easy get a faint fill in their colour | Grouping |
