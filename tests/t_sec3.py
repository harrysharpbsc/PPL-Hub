"""Sections now carry an id as a third element: [heading, bullets, sid] (stable ids, Dec 2026).
Proves nothing reads a section by its length or unpacks it as a pair. Run from src/ after python3 build.py.
1. Static: no JS or Python code measures a section's length or unpacks sections as 2-tuples.
2. Runtime: every topic's page (all sections open), its blurt list, a blurt section and a cloze round render the
   same text with sections as built (3 elements), with a sentinel 4th element, and cut back to 2 elements;
   no page errors in any of them.
"""
import re, os, sys, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _srv import serve
from playwright.sync_api import sync_playwright

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:700]))
    if not ok: fails.append(name)

# ---------- 1. static ----------
ROOT = os.path.abspath('..')
js = ['hub.html'] + sorted(glob.glob('labs*.js'))
py = sorted(glob.glob('*.py')) + sorted(glob.glob(os.path.join(ROOT, '.claude/skills/*/scripts/*.py')))
BAD_JS = [r'sections\[[^\]]+\]\.length', r'\b(sec|s|x)\.length\s*[=!<>]=*\s*[23]\b', r'sections\.map\(function\(\[']
BAD_PY = [r"for\s+\w+\s*,\s*\w+\s+in\s+\w+\[['\"]sections['\"]\]", r'len\((sec|s)\)\s*==\s*2']
hits = []
for f in js:
    for i, ln in enumerate(open(f, encoding='utf-8'), 1):
        for rx in BAD_JS:
            if re.search(rx, ln): hits.append('%s:%d %s' % (f, i, rx))
for f in py:
    for i, ln in enumerate(open(f, encoding='utf-8'), 1):
        if 'len(s) in (2, 3)' in ln: continue          # content.py's schema check, which allows both
        for rx in BAD_PY:
            if re.search(rx, ln): hits.append('%s:%d %s' % (os.path.relpath(f, ROOT), i, rx))
check('static: no code measures or pair-unpacks a section', not hits, hits)

# ---------- 2. runtime ----------
serve(8773)
URL = 'http://localhost:8773/hub_test.html'
SEED = """(function(){var s=1;window.__seed=function(){s=12345};Math.random=function(){s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"""
MODES = {'built': '', 'plus': "__T.NOTES.forEach(function(n){n.sections.forEach(function(x){x.push('SENTINEL-4TH')})})",
         'cut': "__T.NOTES.forEach(function(n){n.sections.forEach(function(x){x.length=2})})"}

def act(pg, a, **d):
    pg.evaluate("""([a,d])=>{var b=document.createElement('button');b.dataset.a=a;for(var k in d)b.dataset[k]=d[k];
      b.style.display='none';document.body.appendChild(b);__seed();b.click();b.remove()}""", [a, d])
    pg.wait_for_timeout(30)

def text(pg): return pg.evaluate("document.body.innerText")

with sync_playwright() as p:
    br = p.chromium.launch()
    out = {}
    for mode, js_ in MODES.items():
        ctx = br.new_context(); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(SEED)
        pg.goto(URL); pg.wait_for_timeout(300)
        n = pg.evaluate("__T.NOTES.length")
        if js_: pg.evaluate(js_)
        snaps = []
        for i in range(n):
            act(pg, 'topic', i=str(i))
            if pg.locator('[data-a="xa"]').count(): pg.locator('[data-a="xa"]').first.click(); pg.wait_for_timeout(30)
            snaps.append(text(pg))
            act(pg, 'blurt'); snaps.append(text(pg))
            act(pg, 'bstart', i='0'); snaps.append(text(pg))
            act(pg, 'topic', i=str(i))
            if pg.locator('[data-a="cloze"]:not([disabled])').count():
                act(pg, 'cloze'); snaps.append(text(pg))
            act(pg, 'end')
        out[mode] = (snaps, errs)
        ctx.close()
    br.close()

b, e0 = out['built']
check('runtime: %d views rendered with 3-element sections, no page errors' % len(b), b and not e0, e0[:3])
for mode in ('plus', 'cut'):
    s, e = out[mode]
    diff = [i for i, (x, y) in enumerate(zip(b, s)) if x != y]
    check('runtime: same text with %s sections (%d views)' % ('4-element' if mode == 'plus' else '2-element', len(s)),
          len(s) == len(b) and not diff, diff[:5])
    check('runtime: no page errors with %s sections' % mode, not e, e[:3])
    check('runtime: sentinel never shown', not any('SENTINEL' in x for x in s))
print('ALL PASS' if not fails else 'FAILED: %s' % fails)
sys.exit(1 if fails else 0)
