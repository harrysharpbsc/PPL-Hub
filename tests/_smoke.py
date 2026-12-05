"""Shared walk-through for t_smoke.py / t_min.py: open a build, visit every tab, a topic in every subject and every
lab, and fail (exit 1) on any page or console error, except blocked voice/speech model downloads (the sandbox
can't reach cdn.jsdelivr.net or huggingface.co). PPL_BLOCK_CDN=1 blocks those hosts on purpose, so a machine
that can reach them (CI) behaves the same. Also fails if the app's own error log (ppl-errlog) caught anything."""
import os, re, sys
from playwright.sync_api import sync_playwright

EXPECTED = re.compile(r'jsdelivr|huggingface|importScripts|net::|ERR_|onnx|ort\.wasm', re.I)


def run(f='hub_download.html'):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1280, 'height': 900}); errs = []
        if os.environ.get('PPL_BLOCK_CDN'):
            for host in ('cdn.jsdelivr.net', 'huggingface.co'): pg.route('**/%s/**' % host, lambda r: r.abort())
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto('file://' + os.getcwd() + '/' + f); pg.wait_for_timeout(500)
        def nav(t):
            l = pg.locator('button.nv:visible:has-text("%s")' % t)
            if l.count(): l.first.click(); pg.evaluate("document.querySelectorAll('#main details.lgrp').forEach(function(d){d.open=true})"); pg.wait_for_timeout(150)
        def end():
            l = pg.locator('button:has-text("End")')
            if l.count(): l.first.click(); pg.wait_for_timeout(150)
        for t in ['Today', 'Practice', 'Labs', 'Progress', 'Subjects']: nav(t)
        nav('Subjects'); n = pg.locator('button.sc[data-a="sub"]').count()
        for i in range(n):
            nav('Subjects'); pg.locator('button.sc[data-a="sub"]').nth(i).click(); pg.wait_for_timeout(100)
            pg.locator('button.sc[data-a="topic"]').first.click(); pg.wait_for_timeout(150)
            pg.locator('[data-a="step"]').first.click(); pg.wait_for_timeout(150); end()
        nav('Labs'); ids = pg.evaluate("[].map.call(document.querySelectorAll('[data-a=lab]'),function(b){return b.dataset.id})")
        for lid in ids:
            nav('Labs'); pg.locator('[data-id="%s"]' % lid).click(); pg.wait_for_timeout(150)
            g = pg.locator('[data-k="go"]')
            if g.count():
                g.first.click(); pg.wait_for_timeout(700)
                if pg.locator('.lev .opt').count(): pg.locator('.lev .opt').first.click(); pg.wait_for_timeout(100)
            end()
        logged = pg.evaluate("localStorage.getItem('ppl-errlog')")
        b.close()
    real = [e for e in errs if not EXPECTED.search(e)]
    print(f, len(ids), 'labs', n, 'subjects; blocked model downloads (expected):', len(errs) - len(real))
    if n < 9 or len(ids) < 20: real.append('only %d subjects / %d labs found' % (n, len(ids)))
    if logged and logged != '[]': real.append('app error log: ' + logged[:300])
    if real:
        print('FAIL errors:'); [print('  ', e[:300]) for e in real[:10]]
        sys.exit(1)
    print('PASS no page errors')
