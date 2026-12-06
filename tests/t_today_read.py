"""Today's reading on the Today page and the reader under Subjects. Run from src/ after build.py.
Phone 430 px, tablet 800 px (portrait) and desktop 1280 px, light and dark: the reading block shows about 10 minutes
of notes with diagrams, nothing overflows its panel, buttons keep 8 px apart; "Done: mark as read" finishes today
(route leg ticked, next section named), "Read more" shows the next part, a reload keeps the place; Subjects -> topic ->
Read shows every section as plain reading (no drop-downs) with read ones ticked; S.rd merges as a union when syncing."""
import os, sys
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:400]))
    if not ok: fails.append(name)

URL = 'file://' + os.getcwd() + '/hub_test.html'
LAYOUT = """(function(){var out=[],m=document.getElementById('main');
  [].forEach.call(m.querySelectorAll('.rd-topic'),function(p){var r=p.getBoundingClientRect();
    [].forEach.call(p.querySelectorAll('*'),function(e){var q=e.getBoundingClientRect();if(q.width&&(q.right>r.right+0.5||q.left<r.left-0.5))out.push('overflow '+e.tagName+'.'+e.className)})});
  if(document.documentElement.scrollWidth>innerWidth+1)out.push('page scrolls sideways');
  var bs=[].filter.call(m.querySelectorAll('.rd button,.route button'),function(b){return b.offsetParent});
  for(var i=0;i<bs.length;i++)for(var j=i+1;j<bs.length;j++){var a=bs[i].getBoundingClientRect(),c=bs[j].getBoundingClientRect();
    var gx=Math.max(c.left-a.right,a.left-c.right),gy=Math.max(c.top-a.bottom,a.top-c.bottom);if(Math.max(gx,gy)<8)out.push('buttons closer than 8px')}
  return out})()"""

with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, theme in [(430, 900, 'light'), (800, 1200, 'dark'), (1280, 900, 'light')]:
        ctx = br.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.evaluate("localStorage.setItem('ppl-hub-theme',%r)" % theme)
        # Today's reading shows once every lesson is done (lessons replace it until then): mark them done long ago
        pg.evaluate("localStorage.setItem('ppl-hub-v1',JSON.stringify({les:__T.les.L.reduce(function(o,l){o[l.id]={c:1,d:1,t:1,s:1,n:1};return o},{})}))")
        pg.reload(); pg.wait_for_timeout(500)
        tag = '%d %s: ' % (w, theme)
        n = pg.locator('#main .rd-sec').count(); figs = pg.locator('#main .rd-sec .rd-figs figure').count()
        check(tag + 'Today shows the reading with diagrams', n >= 5 and figs >= 1 and pg.locator('.leg:has-text("Today\'s reading")').count() == 1, (n, figs))
        check(tag + 'no drop-downs', pg.locator('#main .acc, #main .acc-h').count() == 0)
        check(tag + 'layout', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT)[:5])
        first = pg.locator('#main .rd-sec .rd-h').first.inner_text()
        pg.locator('[data-a="rddone"]').click(); pg.wait_for_timeout(200)
        check(tag + 'mark as read finishes today', pg.locator('#main h3:has-text("reading is done")').count() == 1 and pg.locator('.leg.done:has-text("reading done")').count() == 1)
        pg.locator('[data-a="rdmore"]').click(); pg.wait_for_timeout(200)
        nxt = pg.locator('#main .rd-sec .rd-h').first.inner_text()
        check(tag + 'read more shows the next part', nxt != first and pg.locator('#main .rd-sec').count() >= 1, (first, nxt))
        check(tag + 'layout after read more', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT)[:5])
        pg.reload(); pg.wait_for_timeout(400)
        check(tag + 'reload keeps the place', pg.locator('#main h3:has-text("reading is done")').count() == 1)
        pg.locator('button.nv:visible:has-text("Subjects")').first.click(); pg.locator('button.sc[data-a="sub"]').first.click()
        pg.locator('button.sc[data-a="topic"]').first.click(); pg.locator('[data-a="step"][data-k="readnote"]').first.click(); pg.wait_for_timeout(300)
        tot = pg.evaluate("__T.NOTES[%s].sections.length" % pg.evaluate("__T.rd.RSEQ[0][0]"))
        check(tag + 'Subjects reader: every section, read ones ticked', pg.locator('#main .rd-sec').count() == tot and pg.locator('#main .rd-sec .rd-ok').count() == tot)
        check(tag + 'Subjects reader layout', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT)[:5])
        check(tag + 'no page errors', not errs, errs)
        if w == 430:
            m = pg.evaluate("""__T.sync.merge({rd:{'a/s1':5}},{rd:{'a/s1':5,'a/s2':7},rdr:0},{rd:{'a/s1':9,'b/s3':8},rdr:3},true,[])""")
            check('sync: S.rd is a union, newest time wins', m['rd'] == {'a/s1': 9, 'a/s2': 7, 'b/s3': 8} and m['rdr'] == 3, m)
        ctx.close()
    br.close()
assert not fails, fails
print('PASS')
