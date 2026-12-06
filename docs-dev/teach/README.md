# Teach workspace (lessons)

The app's lessons are written with the `teach` skill (`.claude/skills/teach`, from Matt Pocock's skills). This
folder is its workspace. `teach` was made for standalone HTML lessons, so here it is adapted to the app:

| `teach` expects | In this repo |
|---|---|
| `MISSION.md`, `RESOURCES.md`, `NOTES.md` | this folder |
| `./lessons/*.html` | `src/lessons/<NN>-<lessonId>.json`, rendered by the app's lesson page (format: `CONTENT_SCHEMA.md` → Lessons) |
| `./assets/*` (shared components) | the app itself: the lesson page, answer card, text renderer and style B diagrams in `hub.html` |
| `./reference/*.html` | the existing cheat sheets (Subjects → One-page cheat sheet) and Labs → Reference |
| `./learning-records/*.md` | not used: Harry's progress lives in the app (`S.les`, cards, quizzes) |

How to write a lesson (one per topic, more parts for big topics):
1. Read `MISSION.md`, `NOTES.md` and the topic's note sections and diagrams (`src/content/...json`, `src/labs84*.js`).
2. Pick one tangible win the learner can do afterwards. Keep it short: 4–6 sections, about 5–10 minutes.
3. Knowledge first, in plain words, **only facts that are in Harry's note** (or the CAA guidance the topic cites).
   Never add facts from memory. If a fact you need is missing, flag it "TBC: needs source" and leave it out.
4. Each section lists the note sections it comes from (`notes`: section ids), so their diagrams show with it.
5. Retrieval practice: at least one quick check after a section, and at least 3 more questions in the lesson check.
   All four options have the same number of words; vary the right answer's position; the `why` says why the
   tempting wrong option is wrong. Every question has a `ref` to its note section.
6. `cd src && python3 content.py --assign-ids`, build, then follow `ppl-content-review` (the aviation-reviewer
   checks every fact against UK sources). Harry reviews on a branch before it ships.
