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
  - [code map](docs-dev/CODEMAP.md)
  - [decisions](docs-dev/DECISIONS.md)
  - [guidelines](docs-dev/GUIDELINES.md)
  - [testing](docs-dev/TESTING.md)
  - [backlog](docs-dev/BACKLOG.md)
  - [session log](docs-dev/SESSION_LOG.md)
- `mockups/`: design mock-ups.

## Build
```
npm install
cd src && python3 build.py
```
This writes `docs/index.html` (minified, installable, works offline) plus local preview and test builds in `src/`.
