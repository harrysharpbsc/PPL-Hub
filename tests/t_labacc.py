"""Labs tab drop-downs (vLabs in labs1.js, details.how.lgrp). Run from src/ after python3 build.py.
At 430, 800 and 1280 px: five areas, all closed when the app opens; tapping a header opens it and leaves another open
one open; Enter and Space on a focused header toggle it; an area stays open after a radio drill and after the
listening toggle (ui.labOpen); nothing overflows its card and headers are at least 8 px apart; no page errors.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _srv import serve
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:500]))
    if not ok: fails.append(name)

serve(8777); URL = 'http://localhost:8777/hub_test.html'
STATE = "[].map.call(document.querySelectorAll('#main details.lgrp'),function(d){return d.dataset.g+':'+(d.open?1:0)}).join(' ')"
LAYOUT = """(function(){var bad=[],ds=[].slice.call(document.querySelectorAll('#main details.lgrp'));
  document.querySelectorAll('#main details.lgrp .card, #main details.lgrp .pick, #main details.lgrp .btn').forEach(function(e){
    var c=e.parentElement.closest('.card,details.lgrp'),a=e.getBoundingClientRect(),q=c.getBoundingClientRect();
    if(a.width&&(a.right>q.right+1||a.left<q.left-1))bad.push(e.className+': '+e.textContent.slice(0,30))});
  var gaps=[];for(var i=1;i<ds.length;i++)gaps.push(Math.round(ds[i].getBoundingClientRect().top-ds[i-1].getBoundingClientRect().bottom));
  return{bad:bad,gaps:gaps,over:document.documentElement.scrollWidth>innerWidth+1}})()"""
OPEN_ALL = "document.querySelectorAll('#main details.lgrp').forEach(function(d){d.open=true})"

def run(br, w):
    errs = []
    pg = br.new_page(viewport={'width': w, 'height': 900}); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(400)
    sel = '#rail [data-v=labs]' if w >= 900 else '#tabbar [data-v=labs]'
    labs = lambda: (pg.locator(sel).first.click(), pg.wait_for_timeout(200))
    st = lambda: pg.evaluate(STATE)
    c = lambda name, ok, info='': check('%d: %s' % (w, name), ok, info)
    hdr = lambda g: pg.locator('#main details.lgrp[data-g=%s] > summary' % g)

    labs()
    s = st()
    c('five areas, all closed when the app opens', s == 'radio:0 fly:0 look:0 calc:0 game:0', s)
    c('headers have a title and a count line', pg.locator('#main details.lgrp summary .lr-t').count() == 5
      and pg.locator('#main details.lgrp summary .lr-s').count() == 5)
    c('no lab buttons showing while closed', pg.locator('#main [data-a=lab]:visible, #main [data-a=rstart]:visible').count() == 0)

    hdr('radio').click(); pg.wait_for_timeout(100); hdr('look').click(); pg.wait_for_timeout(100)
    s = st(); c('tapping opens; several can be open', s == 'radio:1 fly:0 look:1 calc:0 game:0', s)
    c('open area shows its content', pg.locator('#main [data-a=rstart][data-m=alpha]').is_visible())
    hdr('look').click(); pg.wait_for_timeout(100)
    s = st(); c('tapping again closes only that one', s == 'radio:1 fly:0 look:0 calc:0 game:0', s)

    hdr('calc').focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    c('Enter on a focused header opens it', 'calc:1' in st(), st())
    pg.keyboard.press('Space'); pg.wait_for_timeout(100)
    c('Space on a focused header closes it', 'calc:0' in st(), st())
    ring = pg.evaluate("getComputedStyle(document.activeElement).outlineStyle")
    c('focused header shows a focus ring', ring not in ('none', ''), ring)

    pg.locator('#main [data-a=rstart][data-m=alpha]').click(); pg.wait_for_timeout(200)
    c('radio drill starts from its area', pg.evaluate("document.body.classList.contains('focus')"))
    pg.locator('[data-a=end]').first.click(); pg.wait_for_timeout(200)
    s = st(); c('back on Labs, the area is still open', s.startswith('radio:1'), s)
    if pg.locator('#main [data-a=rlisten]').count():
        pg.locator('#main [data-a=rlisten]').click(); pg.wait_for_timeout(150)
        s = st(); c('listening toggle keeps the area open', s.startswith('radio:1'), s)
        pg.locator('#main [data-a=rlisten]').click(); pg.wait_for_timeout(150)

    pg.evaluate(OPEN_ALL); pg.wait_for_timeout(150)
    for dark in (0, 1):
        pg.emulate_media(color_scheme='dark' if dark else 'light'); pg.wait_for_timeout(100)
        L = pg.evaluate(LAYOUT)
        c('%s: nothing overflows, headers >= 8 px apart' % ('dark' if dark else 'light'),
          not L['bad'] and not L['over'] and all(g >= 8 for g in L['gaps']), L)
    pg.screenshot(path='labacc_%d.png' % w, full_page=True)

    errs = [e for e in errs if 'jsdelivr' not in e and 'huggingface' not in e]
    c('no page errors', not errs, errs)
    pg.close()

with sync_playwright() as p:
    br = p.chromium.launch()
    for w in (430, 800, 1280): run(br, w)
    br.close()
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
