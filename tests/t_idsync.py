"""Mixed-version sync (stable ids, Dec 2026). Run from src/ after python3 build.py.
Device A runs this version (migrates to topicId/itemId keys); device B runs the previous version (origin/main,
text keys), built in a temp folder. Both sync through a mocked Google Drive, in this order:
  B connects with old-format progress -> A connects (migrates) and studies -> B (old) studies and syncs ->
  A syncs again.
Checks: nothing lost or doubled (cards, mistakes, quiz history incl. a genuine same-day repeat); A's new
records with the `t` field pass through the old device unchanged and are counted once; no record ends up under
both an old and a new key on A.
Set PPL_OLD_REF to build another ref as the old version (default 24b2600, the last main before stable ids)."""
import json, re, os, sys, itertools
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content
from _variant import variant, serve_dir
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:700]))
    if not ok: fails.append(name)

OLD = variant('old', ref=os.environ.get('PPL_OLD_REF', '24b2600'))
serve_dir(8781, os.path.join(OLD, 'src')); serve_dir(8782, os.getcwd())
URL_B, URL_A = 'http://localhost:8781/hub_test.html', 'http://localhost:8782/hub_test.html'

DRIVE = {}; ids = itertools.count(1)
GIS = """window.google={accounts:{oauth2:{initTokenClient:function(c){return{requestAccessToken:function(o){
  setTimeout(function(){c.callback({access_token:'tok',expires_in:3600})},10)}}},
  hasGrantedAllScopes:function(){return true},revoke:function(t,cb){cb&&cb()}}}};"""
def gis(route): route.fulfill(status=200, content_type='text/javascript', body=GIS)
def drive(route):     # same mock as t_sync.py
    rq = route.request; u = rq.url
    if not (rq.headers.get('authorization') or '').startswith('Bearer '): return route.fulfill(status=401, body='{}')
    if '/drive/v3/files?' in u and rq.method == 'GET':
        return route.fulfill(status=200, content_type='application/json',
                             body=json.dumps({'files': [{'id': i} for i, f in DRIVE.items() if f['name'] == 'ppl-hub-sync.json']}))
    m = re.search(r'/drive/v3/files/([^?]+)\?alt=media', u)
    if m and rq.method == 'GET':
        f = DRIVE.get(m.group(1)); return route.fulfill(status=200 if f else 404, content_type='application/json', body=f['body'] if f else '{}')
    m = re.search(r'/upload/drive/v3/files/([^?]+)\?uploadType=media', u)
    if m and rq.method == 'PATCH':
        DRIVE[m.group(1)]['body'] = rq.post_data; return route.fulfill(status=200, content_type='application/json', body='{}')
    if '/upload/drive/v3/files?uploadType=multipart' in u and rq.method == 'POST':
        parts = rq.post_data.split('--ppl-hub-sync-part')
        meta = json.loads(parts[1].split('\r\n\r\n', 1)[1].strip()); body = parts[2].split('\r\n\r\n', 1)[1].rstrip('\r\n')
        i = 'f%d' % next(ids); DRIVE[i] = {'name': meta['name'], 'body': body}
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'id': i}))
    route.fulfill(status=400, body='unexpected')
def remote(): return json.loads(list(DRIVE.values())[0]['body'])['data']['ppl-hub-v1']

ts = content.load(); L = content.lock()
T = [t for t in ts if t['topic'] == 'Rules of the Air'][0]; TID = T['id']
cX, cY, qM = T['cards'][0], T['cards'][1], T['quiz'][0]
oX, oY, oM = 'Rules of the Air|' + cX['q'], 'Rules of the Air|' + cY['q'], 'Rules of the Air|' + qM['q']
nX, nY, nM = TID + '/' + cX['id'], TID + '/' + cY['id'], TID + '/' + qM['id']

with sync_playwright() as p:
    br = p.chromium.launch()
    def device(url, P):
        ctx = br.new_context(); ctx.route('https://accounts.google.com/**', gis); ctx.route('https://www.googleapis.com/**', drive)
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("if(!localStorage.getItem('ppl-hub-v1'))localStorage.setItem('ppl-hub-v1',%s)" % json.dumps(json.dumps(P)))
        pg.goto(url); pg.wait_for_timeout(400); pg.evaluate("__T.sync.cid('test-client')")
        return pg, errs
    def connect(pg):
        pg.locator('button.nv:visible:has-text("Progress")').first.click(); pg.wait_for_timeout(200)
        pg.locator('#sy-card [data-a="sync"]').click(); pg.wait_for_timeout(500)
        if pg.locator('#sy-card .systat').count() == 0: pg.locator('#sy-card [data-a="sync"]').click()
        pg.wait_for_timeout(700)
    def sync(pg): pg.evaluate("__T.sync.now(true)"); pg.wait_for_timeout(700)
    def S(pg): return pg.evaluate("JSON.parse(JSON.stringify(__T.S))")

    today = 20000
    r1 = {'d': today - 2, 's': 7, 'n': 10, 'm': 'quiz'}
    P = {'cards': {oX: {'b': 2, 'd': today, 'n': 3}, oY: {'b': 1, 'd': today, 'n': 1}}, 'miss': {oM: {'n': 2}},
         'quiz': {'Rules of the Air': [r1, dict(r1)]}, 'days': {str(today): 4}}   # r1 twice: a genuine repeat

    B, eb = device(URL_B, P); connect(B)
    check('old device B uploaded old-format progress', oX in remote()['cards'] and 'v' not in remote(), list(remote()['cards'])[:3])
    A, ea = device(URL_A, P); connect(A)
    sa = S(A)
    check('A migrated and joined: no doubling', sa['cards'].get(nX) == P['cards'][oX] and sa['miss'].get(nM) == {'n': 2}
          and len(sa['quiz'].get(TID, [])) == 2 and sa['days'] == {str(today): 4}, (sa['cards'].get(nX), sa['quiz'].get(TID), sa['days']))
    # A studies after the update: reviews card Y and takes a quiz (record carries t)
    rA = A.evaluate("tid=>{var r={d:%d,s:9,n:10,m:'quiz',t:1764633600123};__T.S.quiz[tid].push(r);return r}" % (today - 1), TID)
    A.evaluate("k=>{__T.S.cards[k]={b:2,d:%d,n:2}}" % (today + 1), nY)
    sync(A)
    # B (old version) studies: reviews card X, misses M again, takes a quiz; then syncs
    B.evaluate("([kx,km])=>{__T.S.cards[kx]={b:3,d:%d,n:4};__T.S.miss[km]={n:3};__T.S.quiz['Rules of the Air'].push({d:%d,s:5,n:10,m:'quiz'})}"
               % (today + 3, today), [oX, oM])
    sync(B)
    sb, rm = S(B), remote()
    recs = lambda l: [x for x in (l or []) if x.get('t') == rA['t']]
    check('old device keeps A\'s t-stamped record unchanged', recs(sb['quiz'].get(TID)) == [rA], sb['quiz'].get(TID))
    check('old device re-syncs it once, unchanged', recs(rm['quiz'].get(TID)) == [rA], rm['quiz'].get(TID))
    check('old device keeps its own work under old keys', rm['cards'].get(oX) == {'b': 3, 'd': today + 3, 'n': 4}, rm['cards'].get(oX))
    # A syncs again: migrates B's old keys and merges
    sync(A); sa = S(A)
    check('card X: B\'s newer review wins (not added up)', sa['cards'].get(nX) == {'b': 3, 'd': today + 3, 'n': 4}, sa['cards'].get(nX))
    check('card Y: A\'s review kept', sa['cards'].get(nY) == {'b': 2, 'd': today + 1, 'n': 2}, sa['cards'].get(nY))
    check('mistake count: 3, not 2+3', sa['miss'].get(nM) == {'n': 3}, sa['miss'].get(nM))
    qh = sa['quiz'].get(TID, [])
    want = sorted([json.dumps(x, sort_keys=True) for x in [r1, r1, {'d': today, 's': 5, 'n': 10, 'm': 'quiz'}, rA]])
    check('quiz history: repeat kept, B\'s and A\'s attempts once each (4)', sorted(json.dumps(x, sort_keys=True) for x in qh) == want, qh)
    both = [k for k in sa['cards'] if '|' in k] + [k for k in sa['miss'] if '|' in k] + [k for k in sa['quiz'] if '|' in k or k == 'Rules of the Air']
    check('nothing left under old keys on A', not both, both)
    sync(A); sync(B); sync(A)
    sa2 = S(A)
    check('further syncs change nothing on A', {k: sa2[k] for k in ('cards', 'miss', 'quiz')} == {k: sa[k] for k in ('cards', 'miss', 'quiz')},
          (sa2['quiz'].get(TID), sa['quiz'].get(TID)))
    check('no page errors', not ea and not eb, ea + eb)
    br.close()
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
