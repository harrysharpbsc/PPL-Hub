"""Today's route: "Quiz what you know" (8 Dec 2026). Run from src/ after build.py.
The pool takes only MCQs whose note section has a card in review or secure (never new-only sections), leaves out
questions already in Fix mistakes, puts never/least-recently answered first, and records S.qa[key] = day (merged on
sync by the later day). The Today leg shows from 5 eligible questions, replaces the old topic leg, is done for the
day only when a quiz is finished, and comes back the next day. Phone 430 px, tablet 800 px, desktop 1280 px."""
import os, json
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:400]))
    if not ok: fails.append(name)

URL = 'file://' + os.getcwd() + '/hub_test.html'
LAYOUT = """(function(){var out=[],m=document.getElementById('main');
  [].forEach.call(m.querySelectorAll('.route .leg'),function(p){var r=p.getBoundingClientRect();
    [].forEach.call(p.querySelectorAll('*'),function(e){var q=e.getBoundingClientRect();if(q.width&&(q.right>r.right+0.5||q.left<r.left-0.5))out.push('overflow '+e.tagName+'.'+e.className)})});
  if(document.documentElement.scrollWidth>innerWidth+1)out.push('page scrolls sideways');
  var bs=[].filter.call(m.querySelectorAll('.route button'),function(b){return b.offsetParent});
  for(var i=0;i<bs.length;i++)for(var j=i+1;j<bs.length;j++){var a=bs[i].getBoundingClientRect(),c=bs[j].getBoundingClientRect();
    var gx=Math.max(c.left-a.right,a.left-c.right),gy=Math.max(c.top-a.bottom,a.top-c.bottom);if(Math.max(gx,gy)<8)out.push('buttons closer than 8px')}
  return out})()"""
TODAY = "(function(){var d=new Date();return Math.floor((d.getTime()-d.getTimezoneOffset()*60000)/864e5)})()"
# card keys whose section (by ref.sec prefix) is in the first `k` sections of topics `tops`; every card of those sections
SEED = """(function(tops,k,b){var t=%s,cards={};tops.forEach(function(ti){var n=__T.NOTES[ti];
  n.cl.forEach(function(c){if(!c.ref)return;var si=-1;n.sections.some(function(x,i){if(x[0].indexOf(c.ref.sec)===0){si=i;return true}});
    if(si>=0&&si<k)cards[c.key]={b:b,d:t+5,n:1}})});return cards})""" % TODAY
SECOK = """(function(pool){var bad=[];pool.forEach(function(p){var n=__T.NOTES[p.n],S=__T.S,si=-1;
  n.sections.some(function(x,i){if(x[0].indexOf(p.q[4].sec)===0){si=i;return true}});
  var ok=si>=0&&n.cl.some(function(c){var cj=-1;if(!c.ref)return false;n.sections.some(function(x,i){if(x[0].indexOf(c.ref.sec)===0){cj=i;return true}});return cj===si&&S.cards[c.key]&&S.cards[c.key].b>0});
  if(!ok)bad.push(n.tid+'/'+p.q[5])});return bad})"""

def seed(pg, st):
    pg.evaluate("localStorage.clear()")
    pg.evaluate("s=>localStorage.setItem('ppl-hub-v1',s)", json.dumps(st))
    pg.reload(); pg.wait_for_timeout(400)

def answer(pg):
    pg.locator('[data-a="opt"]').first.click(); pg.locator('[data-a="conf"][data-c="1"]').click()
    pg.locator('[data-a="nq"]').click(); pg.wait_for_timeout(50)

with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={'width': 430, 'height': 900}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(400)
    t = pg.evaluate(TODAY)
    check('pool empty with only new cards', pg.evaluate("__T.known.pool().length") == 0)
    few = pg.evaluate(SEED + "([0],1,1)")
    seed(pg, {'cards': few})
    pool = pg.evaluate("__T.known.pool()")
    check('pool only learned sections', len(pool) > 0 and not pg.evaluate(SECOK + "(__T.known.pool())"), (len(pool), pg.evaluate(SECOK + "(__T.known.pool())")))
    seed(pg, {'cards': few, 'miss': {pg.evaluate("__T.NOTES[%d].tid" % q['n']) + '/' + q['q'][5]: {'n': 1} for q in pool}})
    check('pool skips mistakes', pg.evaluate("__T.known.pool().length") == 0)
    allc = pg.evaluate(SEED + "(__T.NOTES.map(function(_,i){return i}),999,3)")
    seed(pg, {'cards': allc})
    n_all = pg.evaluate("__T.known.pool().length")
    check('whole bank no errors', 1 <= n_all <= 461 and not errs, (n_all, errs))
    many = pg.evaluate(SEED + "([0,1,2],999,2)")
    seed(pg, {'cards': many})
    keys = pg.evaluate("__T.known.pool().map(function(p){return __T.NOTES[p.n].tid+'/'+p.q[5]})")
    seen = {k: t for k in keys[:5]}
    seed(pg, {'cards': many, 'qa': seen})
    pg.evaluate("__T.known.start()"); pg.wait_for_timeout(200)
    qk = pg.evaluate("__T.ses.qs.map(function(q){return q.key})")
    check('picker prefers unanswered', len(keys) > 15 and len(qk) == 10 and pg.evaluate("__T.ses.mode") == 'known' and not set(qk) & set(seen), (len(keys), qk))
    seed(pg, {'cards': many})   # progress saved before this change: no qa key
    pg.evaluate("(function(){var s=JSON.parse(localStorage.getItem('ppl-hub-v1'));delete s.qa;localStorage.setItem('ppl-hub-v1',JSON.stringify(s))})()")
    pg.reload(); pg.wait_for_timeout(300)
    pg.evaluate("delete __T.S.qa"); pg.evaluate("__T.known.start()"); pg.wait_for_timeout(200)
    k0 = pg.evaluate("__T.ses.qs[0].key"); answer(pg)
    check('old progress without qa', pg.evaluate("__T.S.qa") == {k0: t}, pg.evaluate("__T.S.qa"))
    # a known quiz must not tick a topic's "Test yourself" step (spec: topic page unchanged)
    seed(pg, {'cards': many}); pg.evaluate("__T.known.start()"); pg.wait_for_timeout(200)
    n0 = pg.evaluate("__T.ses.qs[0].n"); s0 = pg.evaluate("__T.NOTES[%d].s" % n0)
    for i in range(10): answer(pg)
    pg.locator('[data-a="back"]:has-text("Done")').first.click(); pg.wait_for_timeout(200)
    pg.locator('button.nv:visible:has-text("Subjects")').first.click(); pg.locator('button.sc[data-a="sub"][data-i="%d"]' % s0).click()
    pg.locator('button.sc[data-a="topic"][data-i="%d"]' % n0).click(); pg.wait_for_timeout(200)
    check('known quiz leaves Test yourself alone', pg.locator('.step:has([data-k="test"])').count() == 1 and pg.locator('.step.done:has([data-k="test"])').count() == 0, pg.locator('.step:has([data-k="test"])').inner_text()[:200])
    # all 10 answered, then End without "Next": counts as finished
    seed(pg, {'cards': many}); pg.evaluate("__T.known.start()"); pg.wait_for_timeout(200)
    for i in range(10):
        pg.locator('[data-a="opt"]').first.click(); pg.locator('[data-a="conf"][data-c="1"]').click()
        if i < 9: pg.locator('[data-a="nq"]').click()
    pg.locator('[data-a="end"]').first.click(); pg.wait_for_timeout(200)
    if pg.locator('.route').count() == 0: pg.locator('button.nv:visible:has-text("Today")').first.click(); pg.wait_for_timeout(200)
    check('all answered then End counts as done', pg.locator('.route .leg.done:has-text("Quiz done")').count() == 1)
    m = pg.evaluate("__T.sync.merge({qa:{'a/q1':5}},{qa:{'a/q1':7}},{qa:{'a/q1':9,'b/q2':3}},true,[])")
    check('sync qa takes later day', m.get('qa') == {'a/q1': 9, 'b/q2': 3}, m.get('qa'))
    check('no page errors (pool)', not errs, errs)
    ctx.close()
    # the leg on Today's route, at three widths
    for w, h, theme in [(430, 900, 'light'), (800, 1200, 'dark'), (1280, 900, 'light')]:
        ctx = br.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.evaluate("localStorage.setItem('ppl-hub-theme',%r)" % theme)
        pg.reload(); pg.wait_for_timeout(400); tag = '%d %s: ' % (w, theme)
        leg = '.route .leg:has-text("Quiz what you know")'
        # add learned cards one at a time until 1-4 questions qualify
        n = pg.evaluate("""(function(){var t=%s;for(var i=0;i<__T.NOTES.length;i++){var cl=__T.NOTES[i].cl;for(var j=0;j<cl.length;j++){
            __T.S.cards[cl[j].key]={b:1,d:t+5,n:1};var k=__T.known.pool().length;if(k>=1&&k<=4){__T.render();return k}if(k>4){delete __T.S.cards[cl[j].key]}}}return -1})()""" % TODAY)
        pg.wait_for_timeout(200)
        check(tag + 'leg hidden below 5', 1 <= n <= 4 and pg.locator(leg).count() == 0, n)
        seed(pg, {'cards': pg.evaluate(SEED + "([0,1,2],999,2)")})
        txt = pg.locator(leg).inner_text() if pg.locator(leg).count() else ''
        check(tag + 'leg shows', '10 questions' in txt and pg.locator(leg + ' button:has-text("Start quiz")').count() + pg.locator('.route button.lg' + ':has-text("Quiz what you know")').count() >= 1
              and pg.locator('.route .leg:has-text("next step")').count() == 0, txt)
        check(tag + 'layout', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT)[:5])
        pg.locator('.route [data-a="known"]').first.click(); pg.wait_for_timeout(200)
        answer(pg); pg.locator('[data-a="end"]').first.click(); pg.wait_for_timeout(200)
        if pg.locator('.route').count() == 0: pg.locator('button.nv:visible:has-text("Today")').first.click(); pg.wait_for_timeout(200)
        check(tag + 'quit part way', pg.locator(leg).count() == 1 and pg.locator('.route .leg.done' + ':has-text("Quiz")').count() == 0 and len(pg.evaluate("__T.S.qa")) == 1, pg.evaluate("__T.S.qa"))
        pg.locator('.route [data-a="known"]').first.click(); pg.wait_for_timeout(200)
        for i in range(10): answer(pg)
        pg.locator('[data-a="back"]:has-text("Done")').first.click(); pg.wait_for_timeout(200)
        if pg.locator('.route').count() == 0: pg.locator('button.nv:visible:has-text("Today")').first.click(); pg.wait_for_timeout(200)
        done = pg.locator('.route .leg.done:has-text("Quiz done")')
        check(tag + 'finish marks done', done.count() == 1 and ' of 10' in done.inner_text(), pg.locator('.route').inner_text()[:300])
        check(tag + 'layout when done', not pg.evaluate(LAYOUT), pg.evaluate(LAYOUT)[:5])
        seed(pg, {'cards': pg.evaluate(SEED + "([0,1,2],999,2)"), 'quiz': {'x': [{'d': t - 1, 'm': 'known', 's': 7, 'n': 10, 't': 1, 'f': 1}]}})
        check(tag + "yesterday's quiz", pg.locator(leg).count() == 1 and pg.locator('.route .leg.done:has-text("Quiz done")').count() == 0)
        check(tag + 'no page errors', not errs, errs)
        ctx.close()
    br.close()
assert not fails, fails
print('PASS')
