"""Back gesture / back button inside the app (navStack and hsSync in hub.html). Run from src/ after python3 build.py.
On a phone (430 px) and a tablet (800 px, portrait), both touch: back retraces screens (subject, topic, notes,
cheat sheet, radio reference) and restores the scroll position; an in-app Back button counts as a step back; a main
tab sits straight above Today; back leaves a quiz or lab, a mock exam asks first, an open kneeboard closes first;
from Today with nothing open there is no extra history entry, so back leaves the app; reloading mid-trail is safe.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _srv import serve
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:500]))
    if not ok: fails.append(name)

serve(8776); URL = 'http://localhost:8776/hub_test.html'
SCREEN = """(function(){var m=document.getElementById('main'),h=m.querySelector('h1');
  if(document.body.classList.contains('focus'))return'session';
  if(m.querySelector('[data-a=markread]'))return'read';
  if(m.querySelector('.les'))return'lesson';
  if(m.querySelector('[data-a=step]'))return'topic';
  return h?h.textContent.trim():'?'})()"""

def run(br, dev, vp):
    errs = []
    ctx = br.new_context(viewport=vp, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('about:blank'); pg.goto(URL); pg.wait_for_timeout(400)
    scr = lambda: pg.evaluate(SCREEN)
    trap = lambda: pg.evaluate('!!(history.state&&history.state.ppls)')
    def tap(sel):
        pg.locator(sel).first.click(); pg.wait_for_timeout(200)
    def tab(v): tap('#tabbar [data-v=%s]' % v)
    def area(g):  # open a Labs drop-down (left open if it already is)
        pg.evaluate("document.querySelector('#main details.lgrp[data-g=%s]').open=true" % g); pg.wait_for_timeout(100)
    def back():
        pg.go_back(wait_until='commit'); pg.wait_for_timeout(300)
    c = lambda name, ok, info='': check('%s: %s' % (dev, name), ok, info)

    c('Today on open, no extra history entry', scr() == 'Today' and not trap(), (scr(), trap()))

    # screens stack and come back in order
    tab('subjects'); tap('#main [data-a=sub]'); sub = scr()
    tap('#main [data-a=topic]'); tap('#main [data-a=step][data-k=read]')
    c('topic step opens the lesson', scr() == 'lesson', scr())
    back(); c('back from lesson -> topic', scr() == 'topic', scr())
    tap('#main [data-a=step][data-k=readnote]')
    c('reached the notes', scr() == 'read', scr())
    back(); c('back from notes -> topic', scr() == 'topic', scr())
    back(); c('back from topic -> subject', scr() == sub, scr())
    back(); c('back from subject -> Subjects', scr() == 'Subjects', scr())
    back(); c('back from Subjects -> Today, extra entry gone', scr() == 'Today' and not trap(), (scr(), trap()))

    # in-app Back button counts as a step back
    tab('subjects'); tap('#main [data-a=sub]'); tap('#main [data-a=topic]'); tap('#main [data-a=step][data-k=readnote]')
    tap('#main .back'); c('in-app Back from notes -> topic', scr() == 'topic', scr())
    back(); c('then system back -> subject, not the notes', scr() == sub, scr())

    # a lesson from Today: in-app Back returns to Today
    tab('today'); tap('#main .route [data-a=lesson]'); c('Today opens the lesson', scr() == 'lesson', scr())
    tap('#main .back'); c('in-app Back from lesson -> Today', scr() == 'Today', scr())
    tab('subjects'); tap('#main [data-a=sub]')

    # scroll position restored
    last = pg.locator('#main [data-a=topic]').last
    last.scroll_into_view_if_needed(); pg.wait_for_timeout(100); y0 = pg.evaluate('window.scrollY')
    last.click(); pg.wait_for_timeout(200)
    c('a new screen opens at the top', pg.evaluate('window.scrollY') == 0, pg.evaluate('window.scrollY'))
    back(); y1 = pg.evaluate('window.scrollY')
    c('back restores the scroll position', y0 > 0 and abs(y1 - y0) < 5, (y0, y1))

    # cheat sheet
    if pg.locator('#main [data-a=sheet]').count():
        tap('#main [data-a=sheet]'); s1 = scr(); back()
        c('back from cheat sheet -> subject', s1 != sub and scr() == sub, (s1, scr()))

    # quiz session: back leaves it and returns to its topic; the close button too
    tap('#main [data-a=topic]'); tap('#main [data-a=step][data-k=test]')
    c('topic quiz started', scr() == 'session', scr())
    back(); c('back from quiz -> topic', scr() == 'topic', scr())
    tap('#main [data-a=step][data-k=test]'); tap('[data-a=end]')
    c('quiz close button -> topic', scr() == 'topic', scr())
    back(); c('then back -> subject', scr() == sub, scr())

    # main tabs sit straight above Today
    c('five tabs, no Radio tab (merged into Labs)', pg.locator('#tabbar [data-a=nav][data-v=radio]').count() == 0 and pg.locator('#tabbar [data-a=nav]').count() == 5)
    tab('labs'); tab('practice'); tab('progress')
    back(); c('back from any tab -> Today (tabs do not stack)', scr() == 'Today' and not trap(), (scr(), trap()))

    # radio reference and drills live in Labs
    tab('labs'); area('radio'); tap('#main [data-a=nav][data-v=radioref]')
    c('radio reference open', scr() == 'Reference', scr())
    back(); c('back from reference -> Labs', scr() == 'Labs', scr())
    tap('#main [data-a=rstart][data-m=alpha]'); c('radio drill started from Labs', scr() == 'session', scr())
    back(); c('back from radio drill -> Labs', scr() == 'Labs', scr())
    area('fly'); tap('#main [data-a=rstart][data-m^=sc]'); c('radio scenario started from Labs', scr() == 'session', scr())
    tap('[data-a=end]'); c('radio scenario close -> Labs', scr() == 'Labs', scr())
    back(); c('back from Labs -> Today', scr() == 'Today', scr())

    # mock exam asks first
    tab('practice'); tap('#main [data-a=mock]')
    c('mock started', scr() == 'session', scr())
    asked = []
    pg.once('dialog', lambda d: (asked.append(d.message), d.dismiss())); back()
    c('back in a mock asks; Cancel stays in the exam', asked and scr() == 'session' and trap(), (asked, scr(), trap()))
    pg.once('dialog', lambda d: d.accept()); back()
    c('OK leaves the mock -> Practice', scr() == 'Practice', scr())
    back()

    # lab and kneeboard
    tab('labs'); area('fly'); tap('#main [data-a=lab][data-id=inf]')
    c('flight lab open', scr() == 'session', scr())
    pg.locator('#kb-fab').dispatch_event('click'); pg.wait_for_timeout(300)
    kb = lambda: pg.evaluate("!document.getElementById('kb').hidden")
    c('kneeboard open', kb())
    back(); c('back closes the kneeboard, stays in the flight', not kb() and scr() == 'session', (kb(), scr()))
    back(); c('back again leaves the flight -> Labs', scr() == 'Labs', scr())

    # reload mid-trail: no errors, lands on Today, back still works
    tab('subjects'); tap('#main [data-a=sub]')
    pg.reload(); pg.wait_for_timeout(800)
    c('reload mid-trail opens Today', scr() == 'Today', scr())
    tab('subjects'); back(); c('back works after a reload', scr() == 'Today', scr())

    # nothing left: back leaves the app
    back(); c('back from Today leaves the app', 'hub_test' not in pg.url, pg.url)
    errs = [e for e in errs if 'jsdelivr' not in e and 'huggingface' not in e]
    c('no page errors', not errs, errs)
    ctx.close()

with sync_playwright() as p:
    br = p.chromium.launch()
    run(br, 'phone', {'width': 430, 'height': 900})
    run(br, 'tablet', {'width': 800, 'height': 1200})
    br.close()
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
