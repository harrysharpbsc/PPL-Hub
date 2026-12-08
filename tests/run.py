"""Run groups of tests and say honestly which passed. Run from src/:

  python3 ../tests/run.py quick            # build, then the fast checks (also what CI runs, plus more)
  python3 ../tests/run.py flights layout   # several groups
  python3 ../tests/run.py all --no-build   # every t_*.py, without rebuilding first
  python3 ../tests/run.py --list           # the groups

Status per test:
  PASS       exit 0, and the test really checks (it exits non-zero when something is wrong)
  FAIL       non-zero exit, a Python traceback, or a line starting with FAIL
  NO SIGNAL  ran to the end, but the test only prints: it cannot fail, so read its log (path shown)
Exit code 1 if anything FAILed. Logs go to PPL_TEST_LOGS (default: a temp folder).
The groups follow docs-dev/TESTING.md; keep both in step.
"""
import os, sys, glob, subprocess, tempfile, time, re

HERE = os.path.dirname(os.path.abspath(__file__))

# Tests that exit non-zero on failure. Everything else is print-only for now (BACKLOG "Next": convert them).
ASSERTING = {'t_asr', 't_assemble', 't_back', 't_codemap', 't_content', 't_dgsize', 't_dgtext', 't_drift', 't_err', 't_ids',
             't_idsync', 't_kb', 't_labacc', 't_todaytop', 't_lesson', 't_kbd', 't_md2sec', 't_min', 't_ntts', 't_piper', 't_ref', 't_rnd', 't_sec3',
             't_rseq', 't_secdg', 't_smoke', 't_sync', 't_today_read', 't_voice_asr', 't_known'}

GROUPS = {
    'quick':     ['t_content', 't_codemap', 't_ids', 't_sec3', 't_err', 't_smoke'],
    'ci':        ['t_content', 't_codemap', 't_ids', 't_sec3', 't_err', 't_smoke', 't_idsync', 't_sync', 't_ref',
                  't_md2sec', 't_drift', 't_assemble', 't_back', 't_rseq', 't_today_read', 't_labacc', 't_todaytop', 't_lesson', 't_known'],
    'reading':   ['t_rseq', 't_today_read', 't_secdg', 't_lesson'],
    'content':   ['t_content', 't_ref', 't_ids'],
    'notes':     ['t_md2sec', 't_drift', 't_assemble'],
    'diagrams':  ['t_dgsize', 't_dgtext', 't_secdg'],
    'layout':    ['t_scan', 't_scan2', 't_sp', 't_mock', 't_dark', 't_err'],
    'marking':   ['t_grade'],
    'flights':   ['t_rnd', 't_rnd2', 't_ops2', 't_circ', 't_xc2', 't_tf'],
    'listening': ['t_listen', 't_voice', 't_voice_asr', 't_ta', 't_ts'],
    'voices':    ['t_ntts', 't_ntts2', 't_ntts3', 't_piper', 't_wk', 't_wk2'],
    'asr':       ['t_asr', 't_asr2'],
    'kb':        ['t_kb', 't_kbc', 't_kbd', 't_kbp'],
    'mock':      ['t_mock', 't_wx', 't_wx2'],
    'progress':  ['t_prog', 't_backup', 't_sync', 't_ids', 't_idsync', 't_err'],
    'uk':        ['t_uk', 't_ukc', 't_tiles'],
    'build':     ['t_min'],
}
GROUPS['all'] = sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(HERE, 't_*.py')))


def status(name, code, out):
    if code != 0 or 'Traceback (most recent call last)' in out or re.search(r'^FAIL', out, re.M):
        return 'FAIL'
    return 'PASS' if name in ASSERTING else 'NO SIGNAL'


def main(argv):
    if '--list' in argv or not [a for a in argv if not a.startswith('-')]:
        for g, ts in GROUPS.items(): print('%-10s %s' % (g, ' '.join(ts) if g != 'all' else '(every t_*.py: %d)' % len(ts)))
        return 0
    names = []
    for g in [a for a in argv if not a.startswith('-')]:
        if g not in GROUPS and not os.path.exists(os.path.join(HERE, g + '.py')): sys.exit('unknown group or test: ' + g)
        for t in GROUPS.get(g, [g]):
            if t not in names: names.append(t)
    logs = os.environ.get('PPL_TEST_LOGS') or tempfile.mkdtemp(prefix='ppl-tests-')
    os.makedirs(logs, exist_ok=True)
    if '--no-build' not in argv:
        r = subprocess.run([sys.executable, 'build.py'], capture_output=True, text=True)
        if r.returncode: print('BUILD FAILED\n' + r.stdout[-2000:] + r.stderr[-3000:]); return 1
        print('build ok')
    rows = []
    for n in names:
        t0 = time.time()
        try:
            r = subprocess.run([sys.executable, os.path.join(HERE, n + '.py')], capture_output=True, text=True,
                               timeout=int(os.environ.get('PPL_TEST_TIMEOUT', '900')))
            code, out = r.returncode, r.stdout + r.stderr
        except subprocess.TimeoutExpired as e:
            code, out = 124, (e.stdout or b'').decode(errors='replace') + '\nTIMEOUT'
        log = os.path.join(logs, n + '.log'); open(log, 'w').write(out)
        st = status(n, code, out)
        last = [l for l in out.strip().splitlines() if l.strip()][-1:] or ['']
        rows.append((n, st, time.time() - t0, log, last[0][:110]))
        print('%-10s %-13s %5.0fs  %s' % (st, n, rows[-1][2], last[0][:90]), flush=True)
    fails = [r for r in rows if r[1] == 'FAIL']; ns = [r for r in rows if r[1] == 'NO SIGNAL']
    print('\n%d PASS, %d FAIL, %d NO SIGNAL (print-only: read the log)   logs: %s'
          % (len(rows) - len(fails) - len(ns), len(fails), len(ns), logs))
    for r in fails: print('FAIL %s -> %s' % (r[0], r[3]))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
