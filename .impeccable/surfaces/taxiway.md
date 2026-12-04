# Surface brief: app shell redesign draft "Taxiway" (mockups/taxiway/)

Scope: the whole app shell, drafted on Today, a quiz question with feedback, a subject page and a topic's notes.
Mode: Operate. Audience: Harry, student pilot, tablet portrait (~800 px), phone (~430 px), sometimes desktop.
Job: start today's revision in one tap; answer questions; read notes; see distance to the 75% pass mark.
Constraints: everything in CLAUDE.md and docs-dev/GUIDELINES.md (8 px spacing, tokens with dark versions, option
tiles, no aircraft brands, logo kept). Draft only: src/, docs/ and main untouched.

## Direction contract
THESIS: The app is an aerodrome you find your way around by its signs. Refuses the category's gamified study
dashboard (streak flames, hero metric, card grid) and the incumbent chart-paper route.
OWN-WORLD: Apron-concrete grey ground (asphalt in dark), sign black, signal yellow, mandatory red, taxiway
centreline green for right, edge-light blue for links and focus. Archivo, wide and heavy for sign lettering,
normal width for reading. Small square-cornered signs; everything else standard panels and controls.
STORY: Harry sees where he is (location sign), what's next (direction signs with arrows), answers, learns why
with the source note, and sees each subject against the 75% mark.
FIRST VIEWPORT: Today: location sign + date, then a sign array of the day's legs as rows (sign leader, line of
detail); first leg expanded with the yellow primary button. Stats row, then subjects vs 75% mark. Tab bar at
bottom; current tab drawn as a location sign.
FORM: aerodrome signage system, position 1 of 7; seed: none (pinned) — Harry chose "Taxiway signs" (4 Dec 2026).
Signature move: location / direction / mandatory signs as wayfinding; holding-point marking before a mock exam.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Unresolved
- 75% tick colour (decision: magenta) and the glass tab bar (decision 1 Dec): this draft proposes alternatives; Harry to choose.
