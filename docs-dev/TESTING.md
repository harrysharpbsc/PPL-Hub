# Testing

## Setup
```
npm install
cd src && python3 build.py
```
If `from playwright.sync_api import ...` fails:
```
pip install playwright==1.63.0
export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
```
The version must match the pre-installed Node Playwright.

Run tests from `src/` through the runner:
```
python3 ../tests/run.py quick              # builds first; --no-build to skip
python3 ../tests/run.py flights layout     # any groups (run.py --list)
python3 ../tests/run.py t_grade            # or single tests by name
```
It prints **PASS**, **FAIL** or **NO SIGNAL** per test and exits 1 on any FAIL. About 50 tests only print
their results and always exit 0 (NO SIGNAL): read their log (path shown) before calling them fine.
Converting them is in BACKLOG "Next". `ASSERTING` in `run.py` lists the tests that really fail.

`PPL_BLOCK_CDN=1` blocks the voice/speech model hosts so a machine that can reach them behaves like the
sandbox; `PPL_TEST_LOGS` and `PPL_VARIANT_DIR` say where logs and variant builds go.

## CI
`.github/workflows/check.yml` runs on every pull request and every push to `main`: build, fail if
`docs/index.html` is out of date, then `run.py ci` (quick + `t_idsync`, `t_sync`, `t_ref`, notes tools, `t_back`, `t_rseq`, `t_today_read`, `t_labacc`, `t_todaytop`, `t_lesson`, `t_known`).
Logs are kept as the run's `test-logs` artifact. A red Check must be fixed before Harry merges.

## Which tests to run
| You changed | Run |
|---|---|
| Anything | `run.py quick` (content, codemap, ids, sections, error log, smoke) |
| Topic content (cards, questions, sections) | `python3 content.py --assign-ids` for new items, then `t_content.py`, `t_ref.py`; then `python3 syllabus.py --write` |
| Progress keys, ids, migration, sync or backup | `t_ids.py`, `t_idsync.py`, `t_sec3.py`, `t_sync.py`, `t_backup.py`, `t_prog.py` |
| Notes import / scans scripts | `t_md2sec.py`, `t_drift.py`, `t_assemble.py` |
| A diagram | `t_dgsize.py`, `t_dgtext.py`, `t_secdg.py` |
| Today's reading, the note reader, reading order | `run.py reading` (`t_rseq.py`, `t_today_read.py`, `t_secdg.py`, `t_lesson.py`) |
| Today's route, "Quiz what you know" | `t_known.py`, `t_todaytop.py` |
| Lessons (`src/lessons/`, the lesson page) | `python3 content.py --assign-ids`, then `t_content.py`, `t_lesson.py` |
| Layout, buttons, cards | `t_scan.py`, `t_scan2.py`, `t_sp.py`, `t_mock.py`, `t_dark.py` |
| Radio call marking | `t_grade.py` |
| Fly-and-talk flights | `t_rnd.py`, `t_rnd2.py`, `t_ops2.py`, `t_circ.py`, `t_xc2.py`, `t_tf.py` |
| Listening / speaking | `t_listen.py`, `t_voice.py`, `t_voice_asr.py`, `t_ta.py`, `t_ts.py` |
| Voices (TTS) | `t_ntts.py`, `t_ntts2.py`, `t_ntts3.py`, `t_piper.py`, `t_wk.py`, `t_wk2.py` |
| Speech recognition | `t_asr.py`, `t_asr2.py` |
| Kneeboard | `t_kb.py`, `t_kbc.py`, `t_kbd.py`, `t_kbp.py` |
| Mock exams, Practice | `t_mock.py`, `t_wx.py`, `t_wx2.py` |
| Progress, backup, sync | `t_prog.py`, `t_backup.py`, `t_sync.py` |
| UK airspace map | `t_uk.py`, `t_ukc.py`, `t_tiles.py` |
| Build / minifier | `t_min.py` |
| Error handler, Progress error log | `t_err.py` |
| Navigation, back gesture | `t_back.py` |
| Labs tab layout (drop-downs) | `t_labacc.py` |
| Today's top area (header, week chart, figures, sync chip) | `t_todaytop.py`, `t_sync.py` |
| `radio.js` | `t_content.py` (radio lint), then `ppl-rt-scenario`'s tests |
| `.claude/hooks/session_start.py` | Run it by hand from the repo root (`python3 .claude/hooks/session_start.py`): under 3 s, exit 0, and in a fresh `git clone` |

What each test checks: `CODEMAP.md`.

## Writing tests
- Open `hub_test.html`. It exposes `window.__T`: `ses`, `S`, `KB`, `NTTS`, `ASR`, `grade(e,text)`, `speak`, `render`, `sync`, `DIAG`, `DSEC`, `NOTES`.
- To answer a flight, pick the option with `__T.ses.ord.indexOf(__T.ses.cur.a)`. Options are shuffled and can start with the same words. Handle option tiles as well as the speech box.
- For tests that need a server, start one with `tests/_srv.py`.

## Sandbox limits
The workspace cannot reach these sites:
- cdn.jsdelivr.net
- huggingface.co
- the font sites
- github.io

So real voice and speech models can't be heard or tested here. Test the plumbing with Playwright route mocks, as `t_piper.py`, `t_ntts*.py` and `t_asr*.py` do, and tell Harry the models themselves were not exercised.
