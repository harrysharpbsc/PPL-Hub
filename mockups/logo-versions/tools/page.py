import json, os, sys, html as H
D = sys.argv[1]
V = json.load(open(os.path.join(D, "versions.json")))
BG = {"05-mono-reversed.svg": "#16284A", "11-horizontal-reversed.svg": "#16284A", "03-dark.svg": "#15233B"}
cards = []
for i, v in enumerate(V):
    f = v["file"]
    bg = BG.get(f, "#FFFFFF")
    lock = "horizontal" in f or "stacked" in f
    sizes = "" if lock else "".join(
        f'<img src="{f}" width="{s}" height="{s}" alt="">' for s in (64, 32, 16))
    cards.append(f'''<figure class="v{' wide' if lock else ''}">
<div class="art" style="background:{bg}"><img src="{f}" alt="{H.escape(v["title"])}" class="big"><div class="sz">{sizes}</div></div>
<figcaption><b>{f[:2]} · {H.escape(v["title"])}</b><span>{H.escape(v["note"])}</span><code>{f}</code></figcaption></figure>''')
html = f'''<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PPL Study Hub logo: versions</title><style>
:root{{--bg:#F5F7F3;--surface:#fff;--ink:#16284A;--ink-2:#4F5D7A;--line:#D9DED6}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:20px 16px 40px}}
h1{{font-size:1.4rem;margin:0 0 6px}} p{{color:var(--ink-2);margin:0 0 18px;max-width:70ch}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}}
.v{{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}}
.v.wide{{grid-column:1/-1}}
.art{{display:flex;align-items:center;justify-content:center;gap:16px;padding:20px;flex-wrap:wrap;min-height:180px}}
.big{{width:150px;height:150px}} .wide .big{{width:auto;height:110px;max-width:100%}}
.sz{{display:flex;align-items:flex-end;gap:10px}}
figcaption{{padding:10px 14px 14px;display:flex;flex-direction:column;gap:4px;border-top:1px solid var(--line)}}
figcaption span{{color:var(--ink-2);font-size:.9rem}} code{{font-size:.78rem;color:var(--ink-2)}}
</style></head><body><main>
<h1>Logo versions</h1>
<p>Source: <code>docs/icon.svg</code> (the in-app logo, same drawing as <code>LOGO</code> in <code>src/hub.html</code>). Every version is generated from its exact geometry; each note says the one thing that changes. The original file is untouched.</p>
<div class="grid">{"".join(cards)}</div></main></body></html>
'''
open(os.path.join(D, "index.html"), "w").write(html)
