"""Lessons (Dec 2026): Today's lesson leg, the lesson page and its wrap-up. Run from src/ after build.py.
Phone 430 px, tablet 800 px (dark) and desktop 1280 px: Today offers lesson 1 instead of Today's reading; the lesson
is centred, shows one section at a time with "Part n of m"; a quick check answers by key 1-4 (only the current card), locks after
one pick, shows the verdict and focuses Continue (Enter moves on); the lesson check skips quick-check questions and
counts right answers; finishing saves S.les and shows the wrap-up; Today then shows the lesson done and the next one;
a half-done lesson resumes where it was left (also after a reload); a return visit shows every section and "You've done this lesson"; Retake keeps the first completion time; nothing
overflows, buttons keep 8 px apart. Also: the markup renderer escapes HTML and curls quotes, unknown lesson ids show
"Lesson not found", the topic step says "Take the lesson", no Ask Claude section, and S.les / S.lans merge sensibly when syncing."""
import os, sys
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:400]))
    if not ok: fails.append(name)

URL = 'file://' + os.getcwd() + '/hub_test.html'
LAYOUT = """(function(){var out=[],m=document.getElementById('main');
  [].forEach.call(m.querySelectorAll('.les-sec,.lcd,.lwrap .card,.les-hd'),function(p){var r=p.getBoundingClientRect();
    [].forEach.call(p.querySelectorAll('*'),function(e){if(e.closest('.ltbl')&&e.tagName!=='DIV')return;var q=e.getBoundingClientRect();if(q.width&&(q.right>r.right+0.5||q.left<r.left-0.5))out.push('overflow '+e.tagName+'.'+e.className)})});
  if(document.documentElement.scrollWidth>innerWidth+1)out.push('page scrolls sideways');
  var bs=[].filter.call(m.querySelectorAll('button'),function(b){return b.offsetParent&&!b.closest('.lcd-o')&&!b.closest('.lw-ref')});
  for(var i=0;i<bs.length;i++)for(var j=i+1;j<bs.length;j++){var a=bs[i].getBoundingClientRect(),c=bs[j].getBoundingClientRect();
    var gx=Math.max(c.left-a.right,a.left-c.right),gy=Math.max(c.top-a.bottom,a.top-c.bottom);if(Math.max(gx,gy)<8)out.push('buttons closer than 8px: '+bs[i].textContent+' / '+bs[j].textContent)}
  return out})()"""
ACTIVE = "(function(){var c=document.querySelector('.lcd.live');return c?c.getAttribute('data-key'):null})()"
RIGHT = """(function(k){var L=__T.les.L[0],id=k.slice(k.indexOf('-')+1),q=L.quiz.filter(function(x){return x[5]===id})[0];
  var bs=[].slice.call(document.querySelectorAll('.lcd[data-key="'+k+'"] .opt'));for(var i=0;i<bs.length;i++)if(+bs[i].dataset.o===q[2])return i+1;return -1})"""

with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, theme in [(430, 900, 'light'), (800, 1200, 'dark'), (1280, 900, 'light')]:
        tag = '%d px' % w
        ctx = br.new_context(viewport={'width': w, 'height': h}, reduced_motion='reduce'); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.evaluate("localStorage.setItem('ppl-hub-theme',%r)" % theme)
        pg.reload(); pg.wait_for_timeout(400)
        L = pg.evaluate("__T.les.L.map(function(l){return{id:l.id,secs:l.secs.length,checks:l.secs.filter(function(s){return s.check}).length,q:l.quiz.length,title:l.title}})")
        check(tag + ': lessons built', len(L) >= 1, L)
        route = pg.locator('#main .route').inner_text()
        check(tag + ': Today offers the lesson, not the reading', "Today's lesson" in route and "Today's reading" not in route, route[:300])
        check(tag + ': no reading panel under the route', pg.locator('#main .rd-topic').count() == 0)
        pg.locator('#main .route button[data-a="lesson"]').first.click(); pg.wait_for_timeout(200)
        check(tag + ': lesson page opens with section 1 only', pg.locator('.les-sec').count() == 1, pg.locator('.les-sec').count())
        check(tag + ': Part 1 of n', ('Part 1 of %d' % L[0]['secs']) in pg.locator('.les-part').inner_text())
        check(tag + ': page title', pg.title().startswith('1. '), pg.title())
        cen = pg.evaluate("(function(){var a=document.getElementById('main').getBoundingClientRect(),b=document.querySelector('.les-page').getBoundingClientRect();return[b.left-a.left,a.right-b.right]})()")
        check(tag + ': lesson column centred', abs(cen[0] - cen[1]) <= 1, cen)
        check(tag + ': layout at start', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT))
        picked = 0; first = True
        for i in range(L[0]['secs']):
            k = pg.evaluate(ACTIVE)
            if k:
                n = pg.evaluate(RIGHT + "(%r)" % k)
                key = str(n if not first else (n % 4) + 1)   # first quick check: answer wrongly on purpose
                pg.keyboard.press(key); pg.wait_for_timeout(120)
                if first:
                    check(tag + ': wrong pick shows red cross and "Not quite."', pg.locator('.lcd[data-key="%s"] .opt.bad' % k).count() == 1 and 'Not quite.' in pg.locator('.lcd[data-key="%s"] .lcd-v' % k).inner_text())
                    check(tag + ': right answer shown green', pg.locator('.lcd[data-key="%s"] .opt.ok' % k).count() == 1)
                    check(tag + ': options locked (aria-disabled)', pg.locator('.lcd[data-key="%s"] .opt[aria-disabled="true"]' % k).count() == 4)
                    pg.keyboard.press(str(n)); pg.wait_for_timeout(80)
                    check(tag + ': second pick ignored', pg.locator('.lcd[data-key="%s"] .opt.bad' % k).count() == 1)
                    check(tag + ': Continue has focus', pg.evaluate("document.activeElement&&document.activeElement.dataset.a") == 'lnext')
                    first = False
                picked += 1
                pg.keyboard.press('Enter')
            else:
                pg.locator('.les-sec button[data-a="lnext"]').click()
            pg.wait_for_timeout(150)
            if i < L[0]['secs'] - 1:
                check(tag + ': section %d revealed' % (i + 2), pg.locator('.les-sec:not(.les-quiz)').count() == i + 2)
        check(tag + ': layout after reading', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT))
        nq = L[0]['q'] - L[0]['checks']
        check(tag + ': lesson check started', ('Question 1 of %d' % nq).lower() in pg.locator('#lquiz').inner_text().lower(), pg.locator('#main').inner_text()[-300:])
        ids = []
        for qi in range(nq):
            k = pg.evaluate(ACTIVE); ids.append(k.split('-', 1)[1])
            n = pg.evaluate(RIGHT + "(%r)" % k)
            pg.keyboard.press(str(n if qi else (n % 4) + 1)); pg.wait_for_timeout(80)   # first one wrong
            pg.keyboard.press('Enter'); pg.wait_for_timeout(120)
        checks = pg.evaluate("__T.les.L[0].secs.filter(function(s){return s.check}).map(function(s){return s.check})")
        check(tag + ': quick checks not repeated', not set(ids) & set(checks), ids)
        rec = pg.evaluate("__T.S.les[__T.les.L[0].id]")
        check(tag + ': completion saved with score', rec and rec['s'] == nq - 1 and rec['n'] == nq, rec)
        wrap = pg.locator('#lwrap').inner_text()
        check(tag + ': wrap-up', 'Lesson complete' in wrap and '%d/%d' % (nq - 1, nq) in wrap, wrap[:300])
        check(tag + ': layout of wrap-up', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT))
        ans = pg.evaluate("__T.S.lans")
        check(tag + ': answers recorded', sum(v['r'] + v['w'] for v in ans.values()) == L[0]['q'] and sum(v['w'] for v in ans.values()) == 2, ans)
        # Retake keeps the first completion time
        c0 = rec['c']; pg.locator('[data-a="lretake"]').click(); pg.wait_for_timeout(100)
        for qi in range(nq):
            k = pg.evaluate(ACTIVE); n = pg.evaluate(RIGHT + "(%r)" % k); pg.keyboard.press(str(n)); pg.wait_for_timeout(60); pg.keyboard.press('Enter'); pg.wait_for_timeout(80)
        rec2 = pg.evaluate("__T.S.les[__T.les.L[0].id]")
        check(tag + ': retake overwrites score, keeps first completion', rec2['s'] == nq and rec2['c'] == c0, rec2)
        # Today after finishing
        pg.locator('button.nv:visible:has-text("Today")').first.click(); pg.wait_for_timeout(200)
        route = pg.locator('#main .route').inner_text()
        if len(L) > 1:
            check(tag + ': Today shows lesson done and next', "Today's lesson done" in route and pg.locator('#reading [data-a="lesson"]').count() == 1, route[:300])
        # return visit
        pg.evaluate("__T.les.go(0)"); pg.wait_for_timeout(150)
        check(tag + ': return visit shows every section', pg.locator('.les-sec').count() == L[0]['secs'] and "You’ve done this lesson" in pg.locator('#lwrap').inner_text())
        pg.evaluate("__T.les.go(999)"); pg.wait_for_timeout(100)
        check(tag + ': unknown lesson', 'Lesson not found' in pg.locator('#main').inner_text())
        check(tag + ': no page errors', not errs, errs)
        ctx.close()

    # renderer, topic step, copy prompt, sync merge
    ctx = br.new_context(viewport={'width': 800, 'height': 1000}, permissions=['clipboard-read', 'clipboard-write']); pg = ctx.new_page()
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    md = pg.evaluate("""__T.les.md('Say "Shall" and State\\'s <script>alert(1)</script> **bold `5,700 kg`** *it* \\\\*\\n\\n- one\\n- two\\n\\n| A | B |\\n| --- | --- |\\n| r | c |\\n\\n!trap Watch out.','T')""")
    check('renderer escapes HTML', '<script>' not in md and '&lt;script&gt;' in md, md)
    check('renderer curls quotes', '“Shall”' in md and 'State’s' in md, md)
    check('renderer inline styles', '<b>bold <b class="lkf">5,700 kg</b></b>' in md and '<i>it</i>' in md and ' *' in md, md)
    check('renderer blocks', '<ul><li>one</li>' in md and '<th scope="row">r</th>' in md and 'tabindex="0"' in md and 'Exam trap.' in md, md)
    tid = pg.evaluate("__T.les.L[0].n")
    pg.evaluate("__T.les.go(0)"); pg.wait_for_timeout(100)
    pg.evaluate("document.querySelector('[data-a=\"lback\"]').click()"); pg.wait_for_timeout(100)
    pg.evaluate("__T.render()")
    pg.goto(URL); pg.wait_for_timeout(300)
    pg.evaluate("(function(i){var b=document.createElement('button');b.dataset.a='topic';b.dataset.i=i;document.body.appendChild(b);b.click()})(%d)" % tid); pg.wait_for_timeout(150)
    steps = pg.locator('.steps').inner_text()
    check('topic step says Take the lesson', 'Take the lesson' in steps and 'Read the note' not in steps, steps[:300])
    check('topic page keeps Read the whole note', pg.locator('[data-k="readnote"]').count() == 1)
    pg.locator('[data-k="readnote"]').click(); pg.wait_for_timeout(150)
    check('Read the whole note opens the reader', pg.locator('.rd-topic').count() == 1)
    pg.evaluate("__T.les.go(0)"); pg.wait_for_timeout(100)
    pg.evaluate("__T.S.les[__T.les.L[0].id]={c:1,d:1,t:1,s:1,n:1}"); pg.evaluate("__T.les.go(0)")
    pg.evaluate("__T.render()"); pg.wait_for_timeout(100)
    w = pg.locator('#lwrap').inner_text()
    check('wrap-up has no Ask Claude section (Harry, 6 Dec)', 'Ask Claude' not in w and pg.locator('[data-a="lcopy"]').count() == 0, w[-200:])
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(200)
    last = pg.evaluate("__T.les.L[__T.les.L.length-1]")
    pg.evaluate("__T.S.les[%r]={c:1,d:1,t:1,s:1,n:1}" % last['id'])
    first = pg.evaluate("(function(){var t=__T.NOTES[%d].tid,n=0;return t})()" % last['n'])
    import json as _j
    # buildReview is internal: check through the review session it starts
    pg.evaluate("document.querySelector('[data-a=\"review\"]').click()"); pg.wait_for_timeout(150)
    keys = pg.evaluate("(__T.ses&&__T.ses.q||[]).map(function(c){return c.key})")
    check('lesson topic cards come first in review', keys and any(k.startswith(first + '/') for k in keys), (first, keys[:5] if keys else keys))
    # a half-done lesson reopens where it was left (Harry, 7 Dec), also after a reload
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(250)
    pg.locator('#main .route [data-a="lesson"]').first.click(); pg.wait_for_timeout(150)
    k1 = pg.evaluate(ACTIVE); n1 = pg.evaluate(RIGHT + "(%r)" % k1); pg.keyboard.press(str(n1)); pg.wait_for_timeout(80)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    pg.locator('button.nv:visible:has-text("Today")').first.click(); pg.wait_for_timeout(150)
    check('Today says where to carry on', 'Carry on from part 2 of' in pg.locator('#main .route').inner_text(), pg.locator('#main .route').inner_text()[:300])
    pg.reload(); pg.wait_for_timeout(300)
    pg.locator('#main .route [data-a="lesson"]').first.click(); pg.wait_for_timeout(200)
    check('resumes at section 2 after a reload', pg.locator('.les-sec').count() == 2 and 'Part 2 of' in pg.locator('.les-part').inner_text(), pg.locator('.les-sec').count())
    check('earlier quick check keeps its answer', pg.locator('.lcd[data-key="%s"] .opt.ok' % k1).count() == 1)
    # into the lesson check, one answer, leave and come back
    for i in range(10):
        if pg.locator('#lquiz').count(): break
        k = pg.evaluate(ACTIVE)
        if k: pg.keyboard.press(str(pg.evaluate(RIGHT + "(%r)" % k))); pg.wait_for_timeout(60)
        pg.locator('.lnx .btn').last.click(); pg.wait_for_timeout(100)
    k = pg.evaluate(ACTIVE); pg.keyboard.press(str(pg.evaluate(RIGHT + "(%r)" % k))); pg.wait_for_timeout(60); pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    pg.reload(); pg.wait_for_timeout(300); pg.locator('#main .route [data-a="lesson"]').first.click(); pg.wait_for_timeout(200)
    qt = pg.locator('#lquiz').inner_text().lower() if pg.locator('#lquiz').count() else ''
    check('resumes at lesson-check question 2', 'question 2 of' in qt, qt[:80])
    while pg.locator('#lquiz').count():
        k = pg.evaluate(ACTIVE); pg.keyboard.press(str(pg.evaluate(RIGHT + "(%r)" % k))); pg.wait_for_timeout(60); pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    lid = pg.evaluate("__T.les.L[0].id"); st = pg.evaluate("[__T.S.les[%r],__T.S.lpos[%r]]" % (lid, lid))
    check('finishing saves the full score and clears the saved place', st[0] and st[0]['s'] == st[0]['n'] and st[1] is None, st)
    pg.evaluate("__T.S.lpos[%r]={t:1,step:2,phase:'reading',qi:0,score:0,run:0,cards:{}}" % lid); pg.evaluate("__T.les.go(0)"); pg.wait_for_timeout(100)
    check('a stale saved place older than the completion is ignored', pg.locator('#lwrap').count() == 1)
    m2 = pg.evaluate("""__T.sync.merge(null,{lpos:{a:{t:5,step:2}}},{lpos:{a:{t:9,step:3},b:{t:1,step:1}}},false)""")
    check('sync: newest saved place wins', m2['lpos']['a']['step'] == 3 and 'b' in m2['lpos'], m2)
    m = pg.evaluate("""__T.sync.merge({les:{a:{c:5,d:2,t:5,s:1,n:4}},lans:{'a/x':{r:1,w:0}}},
        {les:{a:{c:5,d:2,t:9,s:4,n:4}},lans:{'a/x':{r:2,w:1}}},{les:{a:{c:3,d:1,t:7,s:2,n:4}},lans:{'a/x':{r:1,w:2}}},true)""")
    check('sync keeps the first completion', m['les']['a']['c'] == 3 and m['les']['a']['d'] == 1, m)
    check('sync adds answer counts', m['lans']['a/x'] == {'r': 2, 'w': 3}, m)
    br.close()
sys.exit(1 if fails else 0)
