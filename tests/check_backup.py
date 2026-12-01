"""Check the stable-id migration on real backup files (Progress -> Save backup file) without changing anything.
Run from src/ after python3 build.py:  python3 ../tests/check_backup.py BACKUP.json [BACKUP2.json ...]
Keep backups out of the repo (use the scratchpad). For each file it loads the progress into a fresh browser
page, lets the app migrate it, and reports:
- entries per store before and after (cards, mistakes, quiz/blurt histories, steps, cloze, own cards)
- per-topic stats before (computed from the old keys) and after (the app's own tStats): must be identical
- keys that did not migrate (orphans: progress for questions or topics that were already renamed before)
Exit code 1 if any stat differs or any entry is lost.
"""
import json, os, sys
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content
from _srv import serve
from playwright.sync_api import sync_playwright

ts = content.load()
serve(8774); URL = 'http://localhost:8774/hub_test.html'


def before_stats(P, today):
    out = {}
    for t in ts:
        keys = [t['topic'] + '|' + c['q'] for c in t['cards']]
        keys += [c['t'] + '|' + c['q'] for c in P.get('custom', []) if isinstance(c, dict) and c.get('t') == t['topic']]
        a = {'new': 0, 'learning': 0, 'secure': 0, 'total': len(keys), 'due': 0}
        for k in keys:
            c = P.get('cards', {}).get(k) or {'b': 0, 'd': 0}
            b = c.get('b', 0)
            a['new' if b == 0 else 'secure' if b >= 3 else 'learning'] += 1
            if b > 0 and c.get('d', 0) <= today: a['due'] += 1
        a['pct'] = int(100 * a['secure'] / a['total'] + 0.5) if a['total'] else 0
        out[t['topic']] = a
    return out


def counts(P):
    c = {k: len(P.get(k) or {}) for k in ('cards', 'miss', 'quiz', 'blurt', 'steps', 'cloze')}
    c['custom'] = len(P.get('custom') or [])
    c['quiz records'] = sum(len(v) for v in (P.get('quiz') or {}).values())
    c['blurt records'] = sum(len(v) for v in (P.get('blurt') or {}).values())
    return c


bad = 0
with sync_playwright() as p:
    br = p.chromium.launch()
    for f in sys.argv[1:]:
        j = json.load(open(f, encoding='utf-8'))
        raw = j['data']['ppl-hub-v1'] if 'data' in j else json.dumps(j)
        P = json.loads(raw)
        ctx = br.new_context(); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.clear();"
                           "localStorage.setItem('ppl-hub-v1',%s)}" % json.dumps(raw))
        pg.goto(URL); pg.wait_for_timeout(500)
        today = pg.evaluate("Math.floor((Date.now()-new Date().getTimezoneOffset()*60000)/864e5)")
        S = pg.evaluate("JSON.parse(JSON.stringify(__T.S))")
        after = pg.evaluate("__T.tstats()")
        before = before_stats(P, today)
        cb, ca = counts(P), counts(S)
        print('=== %s' % os.path.basename(f))
        print('schema version: before %s, after %s' % (P.get('v', 1), S.get('v')))
        for k in cb: print('  %-14s before %5d   after %5d' % (k, cb[k], ca[k]))
        studied = [t for t in before if before[t]['new'] < before[t]['total']]
        diff = [(t, before[t], after.get(t)) for t in before if before[t] != after.get(t)]
        print('topics with progress: %d; per-topic stats identical: %s' % (len(studied), 'yes' if not diff else 'NO'))
        for d in diff: print('  DIFF', d)
        orph = [('cards', k) for k in S.get('cards', {}) if '|' in k] + [('miss', k) for k in S.get('miss', {}) if '|' in k]
        orph += [('blurt', k) for k in S.get('blurt', {}) if '|' in k]
        tids = {t['id'] for t in ts}
        orph += [(st, k) for st in ('quiz', 'steps', 'cloze') for k in (S.get(st) or {}) if k not in tids]
        print('orphaned keys (kept as they were): %d' % len(orph))
        for o in orph[:20]: print('  ', o[0], o[1][:100])
        lost = [k for k in ('quiz records', 'blurt records', 'custom') if ca[k] < cb[k]]
        if lost: print('  LOST entries in:', lost)
        if errs: print('  page errors:', errs[:3])
        bad += bool(diff or lost or errs)
        ctx.close()
    br.close()
sys.exit(1 if bad else 0)
