# PPL Study Hub

UK CAA PPL(A) revision app: notes, quizzes, labs, radio practice with spoken ATC, maps and a kneeboard.

**Live site:** https://harrysharpbsc.github.io/PPL-Hub/

## Layout
- `src/`: the source.
  - `hub.html`: the shell, styles and core app.
  - `content/`: study content, one JSON file per topic.
  - `data.js`, `radio.js`: subjects and radio data.
  - `labs*.js`: the interactive labs and topic diagrams.
- `docs/`: the published site (GitHub Pages serves this folder). `index.html` is generated; don't edit it by hand.
- `tests/`: Playwright checks, run from `src/`.
- `docs-dev/`: development notes (not published):
  - [architecture](docs-dev/ARCHITECTURE.md)
  - [code map](docs-dev/CODEMAP.md)
  - [content schema](docs-dev/CONTENT_SCHEMA.md)
  - [question writing guide](docs-dev/QUESTION_WRITING_GUIDE.md)
  - [syllabus coverage](docs-dev/SYLLABUS.md)
  - [decisions](docs-dev/DECISIONS.md)
  - [guidelines](docs-dev/GUIDELINES.md)
  - [testing](docs-dev/TESTING.md)
  - [backlog and roadmap](docs-dev/BACKLOG.md)
  - [audit, 1 Dec 2026](docs-dev/AUDIT.md)
  - [session log](docs-dev/SESSION_LOG.md)
- `mockups/`: design mock-ups.
- `.claude/`: Claude Code settings, the session-start hook, skills and the fact-check agent.

## Build
```
npm install
cd src && python3 build.py
```
This writes `docs/index.html` (minified, installable, works offline) plus local preview and test builds in `src/`.
