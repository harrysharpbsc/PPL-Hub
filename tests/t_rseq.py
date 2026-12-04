"""Today's reading order (content.reading_seq -> RSEQ) and the reader's fidelity. Run from src/ after build.py.
No browser part: every section once, in course order (subject, own notes by number, then CAA topics by order,
sections top to bottom), word counts right.
Browser part: the reader (noteHTML) shows every bullet's text exactly as in the topic file (no word, number or
unit changed or dropped), every heading and one-line summary, and every section diagram (DSEC) under exactly one
section. Then the daily chunk: about 10 minutes (1,200-1,800 words), ends on a section, and marking it read moves
on to the next section in order."""
import os, sys, re, html
sys.path.insert(0, os.getcwd())
import content
from playwright.sync_api import sync_playwright

ts = content.load()
R = content.reading_seq(ts)
want = sorted(((ts[i]['s'], 0 if ts[i].get('num') else 1, ts[i].get('num') or 0, ts[i]['order'], i, si)
               for i in range(len(ts)) for si in range(len(ts[i]['sections']))))
assert [(x[4], x[5]) for x in want] == [(e[0], e[1]) for e in R], 'RSEQ is not in course order'
assert len({(e[0], e[1]) for e in R}) == len(R) == sum(len(t['sections']) for t in ts), 'a section is missing or repeated'
for i, si, w in R:
    s = ts[i]['sections'][si]
    assert w == len(re.sub(r'<[^>]+>', ' ', s[0] + ' ' + ' '.join(s[1])).split()), (ts[i]['id'], si)
print('PASS order: %d sections, %d words, in course order' % (len(R), sum(e[2] for e in R)))

def plain(h):  # same as the browser's textContent, whitespace squeezed
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()

fails = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.getcwd() + '/hub_test.html'); pg.wait_for_timeout(300)
    got = pg.evaluate("""(function(){var T=__T,out=[];T.NOTES.forEach(function(n){var d=document.createElement('div');
        d.innerHTML=T.rd.html(n,n.sections.map(function(x,i){return i}),{});
        [].forEach.call(d.querySelectorAll('.rd-sec'),function(sec){out.push({tid:n.tid,h:sec.querySelector('.rd-h').textContent,
          lead:(sec.querySelector('.rd-lead')||{}).textContent||'',b:[].map.call(sec.querySelectorAll('.rd-b li'),function(li){return li.textContent})})})});return out})()""")
    k = 0
    for t in ts:
        for s in t['sections']:
            g = got[k]; k += 1
            sq = lambda x: re.sub(r'\s+', ' ', x).strip()
            if g['tid'] != t['id'] or sq(g['h']) != plain(s[0]): fails.append(('heading', t['id'], s[0][:40]))
            if sq(g['lead']) != plain(t['sum'].get(s[0], '')): fails.append(('summary', t['id'], s[0][:40]))
            src = [plain(x[2:] if x.startswith('– ') else x) for x in s[1]]
            if [sq(x) for x in g['b']] != src: fails.append(('bullets', t['id'], s[0][:40]))
    assert k == len(got), (k, len(got))
    print(('PASS' if not fails else 'FAIL') + ' text: %d sections, %d bullets shown exactly as in the topic files' % (k, sum(len(s[1]) for t in ts for s in t['sections'])), fails[:5])
    dg = pg.evaluate("""(function(){var T=__T,D=T.DSEC,out=[];Object.keys(D).forEach(function(t){var n=T.NOTES.filter(function(x){return x.topic===t})[0];
        D[t].forEach(function(e){var c=n.sections.filter(function(s){return s[0].indexOf(e[0])===0}).length;if(c!==1)out.push(t+': '+e[0]+' x'+c)})});return out})()""")
    if dg: fails.append(('diagrams', dg[:5]))
    print(('PASS' if not dg else 'FAIL') + ' diagrams: every section diagram sits under exactly one section', dg[:5])
    ch = pg.evaluate("__T.rd.chunk()")
    words = sum(e[2] for e in ch)
    ok = ch and ch[0][:2] == R[0][:2] and 1200 <= words <= 1800 and [e[:2] for e in ch] == [e[:2] for e in R[:len(ch)]]
    pg.evaluate("__T.rd.mark(__T.rd.chunk())")
    nxt = pg.evaluate("__T.rd.chunk(1)")
    ok = ok and nxt and nxt[0][:2] == R[len(ch)][:2] and pg.evaluate("__T.rd.chunk().length") == 0
    if not ok: fails.append(('chunk', words, ch[:2], nxt[:2]))
    print(('PASS' if ok else 'FAIL') + ' chunk: first day %d sections, %d words; marking it read moves on in order' % (len(ch), words))
    if errs: fails.append(('page errors', errs))
    b.close()
assert not fails, fails
print('PASS')
