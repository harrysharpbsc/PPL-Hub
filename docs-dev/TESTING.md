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

Run every test from `src/`, for example `python3 ../tests/t_smoke.py`. A test prints PASS, or stops with an assertion.

## Which tests to run
| You changed | Run |
|---|---|
| Anything | `t_smoke.py` (every subject and lab, page errors), `t_codemap.py` |
| Topic content (cards, questions, sections) | `python3 content.py --assign-ids` for new items, then `t_content.py`, `t_ref.py`; then `python3 syllabus.py --write` |
| Progress keys, ids, migration, sync or backup | `t_ids.py`, `t_idsync.py`, `t_sec3.py`, `t_sync.py`, `t_backup.py`, `t_prog.py` |
| Notes import / scans scripts | `t_md2sec.py`, `t_drift.py`, `t_assemble.py` |
| A diagram | `t_dgsize.py`, `t_dgtext.py`, `t_secdg.py` |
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
