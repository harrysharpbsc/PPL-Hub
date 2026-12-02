"""Global error handler and the Progress "Error log" card. Run from src/ after python3 build.py.
Checks: an uncaught error and a rejected promise are logged to localStorage ppl-errlog; the toast shows once a
minute, not for every error; blocked voice/speech model downloads are ignored; the log keeps the last 20; the
card shows only when there are entries, its Copy button copies the log and Clear empties it; the card fits
(nothing overflows, buttons 8 px apart) at 430 and 800 px, light and dark; the log is not part of synced progress.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _srv import serve
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:500]))
    if not ok: fails.append(name)

serve(8775); URL = 'http://localhost:8775/hub_test.html'
def log(pg): return pg.evaluate("JSON.parse(localStorage.getItem('ppl-errlog')||'[]')")
def toast(pg): return pg.evaluate("(function(){var t=document.getElementById('toast');return t&&!t.hidden?t.textContent:''})()")
def hide_toast(pg): pg.evaluate("document.getElementById('toast').hidden=true")
def progress(pg): pg.locator('button.nv:visible:has-text("Progress")').first.click(); pg.wait_for_timeout(200)

with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(); ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(300)
    progress(pg)
    check('no error card when the log is empty', pg.locator('#err-card').count() == 0)

    pg.evaluate("setTimeout(function(){throw new Error('test boom one')},0)"); pg.wait_for_timeout(150)
    L = log(pg)
    check('uncaught error logged', len(L) == 1 and L[0]['m'].endswith('test boom one') and L[0]['v'] == 'progress', L)
    check('toast tells Harry where to look', 'Error log' in toast(pg), toast(pg))
    hide_toast(pg)
    pg.evaluate("()=>{Promise.reject(new Error('test rejection two'))}"); pg.wait_for_timeout(150)
    L = log(pg)
    check('rejected promise logged', len(L) == 2 and L[1]['m'] == 'test rejection two' and L[1]['w'] == 'promise', L)
    check('toast not repeated within a minute', toast(pg) == '', toast(pg))
    pg.evaluate("""window.dispatchEvent(new ErrorEvent('error',{message:"Failed to execute 'importScripts' on 'WorkerGlobalScope': The script at 'https://cdn.jsdelivr.net/npm/x.js' failed to load."}));
                   window.dispatchEvent(new ErrorEvent('error',{message:'Script error.'}));
                   window.dispatchEvent(new ErrorEvent('error',{message:'Load failed',filename:'https://huggingface.co/model.onnx'}))""")
    pg.wait_for_timeout(100)
    check('blocked model downloads and cross-origin noise ignored', len(log(pg)) == 2, log(pg))
    check('error log is not in synced progress', 'ppl-errlog' not in json.dumps(pg.evaluate("__T.S")) and 'errlog' not in pg.evaluate("Object.keys(__T.S).join()"))

    for i in range(25): pg.evaluate("i=>setTimeout(function(){throw new Error('cap test '+i)},0)", i)
    pg.wait_for_timeout(300)
    L = log(pg)
    check('log keeps the last 20', len(L) == 20 and L[-1]['m'].endswith('cap test 24'), [x['m'] for x in L[-3:]])

    progress(pg)
    check('error card shows its count, the 5 newest and a note about the rest', pg.locator('#err-card').count() == 1 and 'Error log (20)' in pg.locator('h2:has-text("Error log")').inner_text() and pg.locator('#err-card li').count() == 5 and '15 older entries' in pg.locator('#err-card').inner_text())
    pg.locator('[data-a="errcopy"]').click(); pg.wait_for_timeout(200)
    clip = pg.evaluate("navigator.clipboard.readText()")
    check('Copy puts the log on the clipboard', 'cap test 24' in clip and clip.count('\n') >= 19, clip[:200])

    def fits(w, theme):
        pg.set_viewport_size({'width': w, 'height': 900})
        pg.evaluate("t=>{document.documentElement.setAttribute('data-theme',t)}", theme); progress(pg)
        return pg.evaluate("""()=>{var c=document.getElementById('err-card').getBoundingClientRect(),bad=[];
          document.querySelectorAll('#err-card *').forEach(function(e){var r=e.getBoundingClientRect();if(r.width&&(r.right>c.right+0.5||r.left<c.left-0.5))bad.push(e.tagName+':'+e.textContent.slice(0,30))});
          var b=[].map.call(document.querySelectorAll('#err-card .acts .btn'),function(e){return e.getBoundingClientRect()});
          var gap=b.length==2?Math.max(b[1].left-b[0].right,b[1].top-b[0].bottom):99;
          return {bad:bad.slice(0,3),gap:gap,page:document.documentElement.scrollWidth<=innerWidth}}""")
    for w in (430, 800, 1280):
        for th in ('light', 'dark'):
            r = fits(w, th)
            check('card fits at %d px, %s (nothing overflows, buttons %.0f px apart)' % (w, th, r['gap']),
                  not r['bad'] and r['gap'] >= 8 and r['page'], r)
    pg.screenshot(path=os.path.join(os.environ.get('PPL_SHOTS', '/tmp'), 'err_card_1280_dark.png'))
    pg.set_viewport_size({'width': 430, 'height': 900}); pg.evaluate("document.documentElement.setAttribute('data-theme','light')"); progress(pg)
    pg.locator('#err-card').scroll_into_view_if_needed()
    pg.screenshot(path=os.path.join(os.environ.get('PPL_SHOTS', '/tmp'), 'err_card_430.png'))

    pg.locator('[data-a="errclear"]').click(); pg.wait_for_timeout(200)
    check('Clear empties the log and hides the card', log(pg) == [] and pg.locator('#err-card').count() == 0)
    br.close()
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
