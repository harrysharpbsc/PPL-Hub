"""Today's top area (Dec 2026): sync chip and theme button top right, mini week chart beside "Today", the week's
figures in one row. Run from src/ after python3 build.py. At 430, 800 and 1280 px, light and dark, with seeded
progress and sync switched on (paused, last synced yesterday; Google is blocked): layout, values, touch targets,
spacing, no overflow, no page errors. Also an empty week (hint line) and sync off (no chip).
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _srv import serve
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:500]))
    if not ok: fails.append(name)

serve(8778); URL = 'http://localhost:8778/hub_test.html'
T = int((time.time() + time.localtime().tm_gmtoff) // 86400)  # same as today() in hub.html (local day number)
# this week: 3 answers 5 days ago, 1 four days ago, 33 yesterday = 37 (3 of 7 days); last week 5. 9 cards secure.
DAYS = {str(T - 5): 3, str(T - 4): 1, str(T - 1): 33, str(T - 9): 5}
SEC = {str(T - 1): 9}
SEED = json.dumps({'days': DAYS, 'sec': SEC})
LAY = """(function(){var r=function(e){return e?e.getBoundingClientRect():null};
  var h1=r(document.querySelector('#main .thead h1')),wm=r(document.querySelector('#main .wmini')),tb=r(document.querySelector('#main .tbar')),
      ch=document.getElementById('sy-chip'),th=document.querySelector('#main .tbar .thm'),bad=[];
  document.querySelectorAll('#main .tbar *, #main .thead *, #main .tstats *').forEach(function(e){var a=r(e);if(a.width&&(a.right>innerWidth+1||a.left<-1))bad.push(e.className||e.tagName)});
  var thv=th&&getComputedStyle(th).display!=='none';
  return{h1:h1&&[h1.top,h1.bottom,h1.right],wm:wm&&[wm.top,wm.bottom,wm.left,wm.right],bars:document.querySelectorAll('#main .wmini .wc').length,
    now:document.querySelectorAll('#main .wmini .now').length,tb:tb&&[tb.top,tb.bottom],
    chip:ch?[r(ch).top,r(ch).bottom,r(ch).left,r(ch).right,r(ch).height,ch.getAttribute('aria-label'),ch.innerText]:null,
    th:thv?[r(th).left,r(th).height]:null,
    brand:(function(){var b=document.querySelector('#main .tbar .mbrand b');if(!b||!b.offsetWidth)return null;return{cut:b.scrollWidth>b.clientWidth+1,right:r(b).right,text:b.textContent}})(),
    lines:ch?(function(){var t={};[].forEach.call(ch.querySelectorAll('.syl b'),function(b){var q=r(b);if(q.width)t[Math.round(q.top)]=1});return Object.keys(t).length})():0,
    labcut:ch?(function(){var bad=0;[].forEach.call(ch.querySelectorAll('.syl, .syl b'),function(b){if(b.scrollWidth>b.clientWidth+1)bad++});return bad})():0,stats:[].map.call(document.querySelectorAll('#main .tstats>div'),function(d){return d.innerText.replace(/\\s+/g,' ')}),
    none:!!document.querySelector('#main .tstats.none'),week:!!document.querySelector('#main .week'),bad:bad,over:document.documentElement.scrollWidth>innerWidth+1}})()"""

GIS = """window.google={accounts:{oauth2:{initTokenClient:function(c){return{requestAccessToken:function(o){setTimeout(function(){c.callback({error:'interaction_required'})},10)}}},
  hasGrantedAllScopes:function(){return true},revoke:function(t,cb){cb&&cb()}}}};"""  # silent sign-in refused -> 'Tap to sync'

def run(br, w, dark, seed=SEED, sync=True, paused=False):
    errs = []
    ctx = br.new_context(viewport={'width': w, 'height': 900}, color_scheme='dark' if dark else 'light')
    if paused: ctx.route('**/accounts.google.com/gsi/client*', lambda r: r.fulfill(status=200, content_type='text/javascript', body=GIS))
    ctx.route('**/accounts.google.com/**', lambda r: r.abort()); ctx.route('**/*googleapis.com/drive/**', lambda r: r.abort())
    init = "localStorage.setItem('ppl-hub-v1', %s);" % json.dumps(seed)
    if dark: init += "localStorage.setItem('ppl-hub-theme','dark');"
    if sync: init += "localStorage.setItem('pplsync-on','1');localStorage.setItem('pplsync-at',String(Date.now()-86400000));"
    ctx.add_init_script("if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');%s}" % init)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1200 if paused else 600)
    L = pg.evaluate(LAY); tag = '%d %s%s' % (w, 'dark' if dark else 'light', '' if sync else ' no-sync')
    c = lambda n, ok, info=L: check('%s: %s' % (tag, n), ok, info)
    pg.screenshot(path='todaytop_%d_%s%s.png' % (w, 'd' if dark else 'l', '' if sync else '_ns'))
    ctx.close(); errs[:] = [e for e in errs if 'jsdelivr' not in e and 'huggingface' not in e]
    return L, c, errs

with sync_playwright() as p:
    br = p.chromium.launch()
    for w in (360, 390, 430, 800, 1280):
        for dark in (0, 1):
            L, c, errs = run(br, w, dark)
            c('no Your week card or streak pill on Today', not L['week'] and 'pill' not in str(L['bad']))
            c('week chart beside the title, on the right', L['wm'] and L['h1'] and L['wm'][2] > L['h1'][2] and L['wm'][0] < L['h1'][1] and L['wm'][1] > L['h1'][0])
            c('seven bars, today marked', L['bars'] == 7 and L['now'] == 1)
            st = ' | '.join(L['stats'])
            c('figures: 37 answers +32, 3/7 days, 9 secure, 1 day streak',
              len(L['stats']) == 4 and '37' in L['stats'][0] and '+32 on last week' in L['stats'][0] and '3/7' in L['stats'][1]
              and L['stats'][2].startswith('9') and L['stats'][3].startswith('1') and 'streak' in L['stats'][3], st)
            ch = L['chip']
            c('sync chip on the top row, right, 44 px, full label', ch and L['tb'] and ch[0] >= L['tb'][0] - 1 and ch[1] <= L['tb'][1] + 1
              and ch[3] > w * .55 and ch[4] >= 44 and ch[5].startswith('Sync progress: ') and ch[6].strip() and len(ch[6]) < len(ch[5]), ch)
            if w < 900:
                B = L['brand']
                c('app name shown in full, clear of the sync label', B and not B['cut'] and B['text'] == 'PPL Study Hub' and B['right'] + 8 <= ch[2] and not L['labcut'], (B, ch, L['labcut']))
            c('sync label on %s' % ('two lines (phone)' if w < 600 else 'one line'), L['lines'] == (2 if w < 600 else 1), L['lines'])
            if w < 900:
                c('theme button beside the sync chip, 8 px or more apart', L['th'] and L['th'][1] >= 44 and L['th'][0] - ch[3] >= 8, (L['th'], ch))
            else:
                c('desktop: theme button stays in the rail', L['th'] is None, L['th'])
            c('nothing overflows', not L['bad'] and not L['over'], (L['bad'], L['over']))
            c('no page errors', not errs, errs)
        if w <= 430:
            L, c, errs = run(br, w, 0, paused=True)
            ch, B = L['chip'], L['brand']
            c('Tap to sync: name and both label lines shown in full', ch and ch[6].startswith('Tap to sync') and L['lines'] == 2 and not L['labcut']
              and B and not B['cut'] and B['right'] + 8 <= ch[2], (ch, B, L['labcut']))
            c('no page errors', not errs, errs)
        L, c, errs = run(br, w, 0, seed=json.dumps({}), sync=False)
        c('empty week: hint line, no figures', L['none'] and not L['stats'])
        c('sync off: no chip', L['chip'] is None)
        c('no page errors', not errs, errs)
    br.close()
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
