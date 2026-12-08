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
    m = pg.evaluate("__T.sync.merge({qa:{'a/q1':5}},{qa:{'a/q1':7}},{qa:{'a/q1':9,'b/q2':3}},true,[])")
    check('sync qa takes later day', m.get('qa') == {'a/q1': 9, 'b/q2': 3}, m.get('qa'))
    check('no page errors (pool)', not errs, errs)
    ctx.close()
    br.close()
assert not fails, fails
print('PASS')
