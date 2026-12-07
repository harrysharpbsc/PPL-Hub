"""Stable ids (Dec 2026). Run from src/ after python3 build.py.
1. Content: ids present, unique, never retired-and-reused, the lock holds; the lint catches each kind of break.
2. Python H == JS idH for every old key (and some non-ASCII text).
3. Progress survives: old-format progress with an entry under EVERY old key migrates to the new keys,
   per-topic stats are identical, an own card and orphaned keys are kept, a safety copy is made, and a
   second load changes nothing.
4. A topic renamed after migration: old-format progress for it still migrates (frozen topic map).
5. Restoring an old-format backup file migrates it.
"""
import json, os, sys, copy, shutil, tempfile, random
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content
from _variant import variant, serve_dir
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:600]))
    if not ok: fails.append(name)

# ---------- 1. content ids and lint self-test ----------
ts = content.load()
check('ids: no id errors in the content', not content.check_ids(ts), content.check_ids(ts)[:5])
L = content.lock()
check('lock: every item that existed at migration is recorded (39 topics + 314 sections + 725 cards + 461 MCQs)',
      len(L['migrated']) == 1539, len(L['migrated']))

def lint_copy(mut):
    """Copy content/ to a temp dir, apply mut(root, topics) and return check_ids() errors there."""
    d = tempfile.mkdtemp(); root = os.path.join(d, 'content')
    shutil.copytree(content.ROOT, root)
    old = content.ROOT; content.ROOT = root
    try:
        tt = content.load(); mut(root, tt); return content.check_ids(content.load())
    finally:
        content.ROOT = old; shutil.rmtree(d)

def first(tt): return [t for t in tt if t['topic'] == 'Rules of the Air'][0]
def dup(root, tt):
    t = first(tt); t['cards'][1]['id'] = t['cards'][0]['id']; content.write_topic(t)
def delete(root, tt):
    t = first(tt); t['quiz'].pop(0); content.write_topic(t)
def delete_retire(root, tt):
    t = first(tt); gone = t['quiz'].pop(0); content.write_topic(t)
    rf = os.path.join(root, 'retired_ids.json'); json.dump(json.load(open(rf)) + [t['id'] + '/' + gone['id']], open(rf, 'w'))
def reuse(root, tt):
    t = first(tt); rf = os.path.join(root, 'retired_ids.json'); json.dump(json.load(open(rf)) + [t['id'] + '/' + t['cards'][0]['id']], open(rf, 'w'))
def changed(root, tt):
    t = first(tt); t['cards'][0]['id'] = 'czzzzzz'; content.write_topic(t)
def reworded(root, tt):
    t = first(tt); t['cards'][0]['q'] += ' (reworded)'; content.write_topic(t)
def added(root, tt):
    t = first(tt); t['cards'].append({'q': 'A new card added after migration?', 'a': 'Yes.', 'ref': t['cards'][0]['ref']})
    content.write_topic(t); content.assign_ids()

check('lint: duplicate id caught', any('used twice' in e[2] for e in lint_copy(dup)))
check('lint: deleted item without retiring caught', any(e[0] == 'id-lock' for e in lint_copy(delete)))
check('lint: deleted + retired item passes', not lint_copy(delete_retire), lint_copy(delete_retire)[:3])
check('lint: retired id reused caught', any('retired' in e[2] for e in lint_copy(reuse)))
check('lint: changed id caught', any(e[0] == 'id-lock' for e in lint_copy(changed)))
check('lint: rewording a question keeps its id and passes', not lint_copy(reworded), lint_copy(reworded)[:3])
check('lint: item added after migration gets an id and passes', not lint_copy(added), lint_copy(added)[:3])

# ---------- old-format progress covering every old key ----------
rnd = random.Random(7)
TODAY = None  # filled from the page
def old_progress(today):
    P = {'cards': {}, 'miss': {}, 'quiz': {}, 'steps': {}, 'cloze': {}, 'blurt': {}, 'custom': [], 'days': {str(today): 3}}
    for old in L['migrated']:
        kind, rest = old.split('|', 1)
        if kind == 'c':
            b = rnd.randint(0, 5); P['cards'][rest] = {'b': b, 'd': today + rnd.randint(-3, 9), 'n': rnd.randint(1, 9)}
            if rnd.random() < .2: P['cards'][rest]['l'] = rnd.randint(1, 4)
        elif kind == 'q': P['miss'][rest] = {'n': rnd.randint(1, 4)}
        elif kind == 's':
            r = {'d': today - rnd.randint(0, 30), 's': rnd.randint(0, 5), 'n': 6}
            P['blurt'][rest] = [r, dict(r)]                         # a genuine repeat (same day, same score)
        elif kind == 't':
            q = {'d': today - 2, 's': 7, 'n': 10, 'm': 'quiz'}
            P['quiz'][rest] = [q, dict(q), {'d': today - 1, 's': 9, 'n': 10, 'm': 'quiz'}]
            P['steps'][rest] = {'read': True, 'pre': {'s': 2, 'n': 5, 'd': today - 9}}
            P['cloze'][rest] = {'s': 4, 'n': 6}
    P['custom'].append({'t': 'Rules of the Air', 'q': 'My own card: who has right of way?', 'a': 'Mine.', 'm': ''})
    P['cards']['Rules of the Air|My own card: who has right of way?'] = {'b': 2, 'd': today + 1, 'n': 4}
    P['cards']['Rules of the Air|A question reworded long ago'] = {'b': 3, 'd': today + 5, 'n': 6}   # orphan
    P['quiz']['A topic name nobody uses any more'] = [{'d': today - 50, 's': 1, 'n': 2, 'm': 'quiz'}]  # orphan
    return P

def expect(P):
    """Python model of the new keys (from the lock) for every old key in P."""
    X = {'cards': {}, 'miss': {}, 'blurt': {}, 'quiz': {}, 'steps': {}, 'cloze': {}}
    tmap = content.topic_map()
    for st, kind in (('cards', 'c'), ('miss', 'q'), ('blurt', 's')):
        for k, v in P[st].items():
            nk = L['migrated'].get(kind + '|' + k); X[st][nk or k] = v
    for st in ('quiz', 'steps', 'cloze'):
        for k, v in P[st].items(): X[st][tmap.get(k, k)] = v
    return X

def py_tstats(P, today, custom_topic=None):
    """Same counts as tStats() in hub.html, on old-format progress (key = topic|question)."""
    out = {}
    old_of = {v: k[2:] for k, v in L['migrated'].items() if k.startswith('c|')}   # id -> old key (cards reworded since keep it)
    for t in ts:
        keys = [old_of.get(t['id'] + '/' + c['id'], t['topic'] + '|' + c['q']) for c in t['cards']]
        keys += [c['t'] + '|' + c['q'] for c in P['custom'] if c['t'] == t['topic']]
        a = {'new': 0, 'learning': 0, 'secure': 0, 'total': len(keys), 'due': 0}
        for k in keys:
            c = P['cards'].get(k, {'b': 0, 'd': 0})
            a['new' if c['b'] == 0 else 'secure' if c['b'] >= 3 else 'learning'] += 1
            if c['b'] > 0 and c['d'] <= today: a['due'] += 1
        a['pct'] = int(100 * a['secure'] / a['total'] + 0.5) if a['total'] else 0   # JS Math.round
        out[t['topic']] = a
    return out

URL = 'http://localhost:8771/hub_test.html'
serve_dir(8771, os.getcwd())

def run(br, url, P, reload=False):
    ctx = br.new_context(); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');localStorage.clear();"
                       "localStorage.setItem('ppl-hub-v1',%s)}" % json.dumps(json.dumps(P)))
    pg.goto(url); pg.wait_for_timeout(400)
    return ctx, pg, errs

with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(); pg.goto(URL); pg.wait_for_timeout(300)
    TODAY = pg.evaluate("Math.floor((Date.now()-new Date().getTimezoneOffset()*60000)/864e5)")

    # ---------- 2. same hash in Python and JS ----------
    olds = [k.split('|', 1)[1] for k in L['migrated'] if k[0] in 'cqs']
    extra = ['Altimeter|30 ft per hPa (27 ft more precisely)', 'Topic|Wind 270° at 15 kt – gusting 25 kt’s', 'T|日本語 ✈', '', 'x' * 500]
    js = pg.evaluate("ks=>ks.map(k=>__T.idH(k))", olds + extra)
    py = [content.H(k) for k in olds + extra]
    bad = [(k, a, b) for k, a, b in zip(olds + extra, py, js) if a != b]
    check('hash: Python H == JS idH on %d old keys + non-ASCII samples' % len(py), not bad, bad[:3])
    pg.close()

    # ---------- 3. progress survives ----------
    P = old_progress(TODAY)
    before = py_tstats(P, TODAY)
    ctx, pg, errs = run(br, URL, P)
    S = pg.evaluate("JSON.parse(JSON.stringify(__T.S))")
    X = expect(P)
    for st in ('cards', 'miss', 'blurt', 'quiz', 'steps', 'cloze'):
        got = {k: v for k, v in S[st].items()}
        want = dict(X[st])
        if st == 'cards':   # the own card moves to its own id
            want.pop('Rules of the Air|My own card: who has right of way?')
        ok = all(got.get(k) == v for k, v in want.items())
        check('%s: every old entry is under its new key with the same value (%d)' % (st, len(want)), ok,
              [(k, v, got.get(k)) for k, v in want.items() if got.get(k) != v][:3])
    old_left = [k for k in S['cards'] if '|' in k and k != 'Rules of the Air|A question reworded long ago']
    old_left += [k for k in S['miss'] if '|' in k] + [k for k in S['blurt'] if '|' in k]
    check('no old keys left for items that exist', not old_left, old_left[:5])
    check('orphaned card key kept as it was', S['cards'].get('Rules of the Air|A question reworded long ago') == P['cards']['Rules of the Air|A question reworded long ago'])
    check('orphaned topic history kept as it was', S['quiz'].get('A topic name nobody uses any more') == P['quiz']['A topic name nobody uses any more'])
    cu = S['custom'][0]
    check('own card got a stable id and kept its progress', cu.get('id', '').startswith('u') and cu.get('tid') == 'rules-of-the-air'
          and S['cards'].get('rules-of-the-air/' + cu['id']) == {'b': 2, 'd': TODAY + 1, 'n': 4}, cu)
    check('genuine repeats kept in histories', all(len(v) == 2 for k, v in S['blurt'].items() if '/' in k)
          and all(len(v) == 3 for k, v in S['quiz'].items() if k in content.topic_map().values()))
    after = pg.evaluate("__T.tstats()")
    diff = [(t, before[t], after.get(t)) for t in before if before[t] != after.get(t)]
    check('per-topic stats identical before and after (new/learning/secure/due/secure %%), %d topics' % len(before), not diff, diff[:3])
    check('schema version 2', S.get('v') == 2, S.get('v'))
    pre = pg.evaluate("localStorage.getItem('ppl-hub-v1-premig')")
    check('safety copy of the untouched progress saved', pre and json.loads(pre) == P)
    pg.reload(); pg.wait_for_timeout(400)
    S2 = pg.evaluate("JSON.parse(JSON.stringify(__T.S))")
    check('second load changes nothing', S2 == S)
    check('mistakes list shows the question text', pg.evaluate("k=>__T.missWhat(k)", next(k for k in S['miss'] if '/' in k))[1] in
          [q['q'] for t in ts for q in t['quiz']])
    # every screen still opens with migrated progress
    for tab in ('Today', 'Subjects', 'Practice', 'Progress'):
        pg.locator('button.nv:visible:has-text("%s")' % tab).first.click(); pg.wait_for_timeout(150)
    check('no page errors', not errs, errs[:3])
    ctx.close()

    # ---------- 5. old-format backup file ----------
    ctx, pg, errs = run(br, URL, {'days': {}})
    f = os.path.join(tempfile.mkdtemp(), 'old-backup.json')
    json.dump({'app': 'ppl-study-hub', 'v': 1, 'data': {'ppl-hub-v1': json.dumps(P), 'ppl-hub-v1-premig': '{"x":1}'}}, open(f, 'w'))
    pg.locator('button.nv:visible:has-text("Progress")').first.click(); pg.wait_for_timeout(200)
    pg.set_input_files('#restore-file', f); pg.wait_for_timeout(2200)
    S3 = pg.evaluate("JSON.parse(JSON.stringify(__T.S))")
    k0 = next(iter(X['cards']))
    check('old backup restore: progress migrated', S3['cards'].get(k0) == X['cards'][k0] and S3.get('v') == 2, (k0, S3['cards'].get(k0)))
    check('old backup restore: another device\'s safety copy not restored', pg.evaluate("localStorage.getItem('ppl-hub-v1-premig')") != '{"x":1}')
    check('no page errors (restore)', not errs, errs[:3])
    ctx.close()

    # ---------- 4. topic renamed after migration ----------
    def rename(src):
        f = os.path.join(src, 'content', '01-air-law', '02-rules-of-the-air.json')
        t = json.load(open(f)); t['topic'] = 'Rules of the Air (renamed)'
        open(f, 'w').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
    d = variant('renamed', edit=rename)
    serve_dir(8772, os.path.join(d, 'src'))
    ctx, pg, errs = run(br, 'http://localhost:8772/hub_test.html', P)
    S4 = pg.evaluate("JSON.parse(JSON.stringify(__T.S))")
    mine = [k for k in X['cards'] if k.startswith('rules-of-the-air/')]
    check('renamed topic: its old-format card progress still migrates (%d cards)' % len(mine),
          mine and all(S4['cards'].get(k) == X['cards'][k] for k in mine))
    check('renamed topic: quiz history and steps still migrate', S4['quiz'].get('rules-of-the-air') == P['quiz']['Rules of the Air']
          and S4['steps'].get('rules-of-the-air') == P['steps']['Rules of the Air'])
    st4 = pg.evaluate("__T.tstats()")
    check('renamed topic: stats unchanged', st4.get('Rules of the Air (renamed)') == before['Rules of the Air'],
          (st4.get('Rules of the Air (renamed)'), before['Rules of the Air']))
    check('no page errors (renamed)', not errs, errs[:3])
    ctx.close()
    br.close()
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
