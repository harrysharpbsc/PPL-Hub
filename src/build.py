import sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
h=open('hub.html').read()
import content
ts=content.load();content.gate(ts)  # schema + lint: fails on new problems
d='\n'.join([open('data.js').read(),content.to_js(ts),open('radio.js').read()])
import os
from packdata import pack
labs='\n'.join((pack(open(f).read()) if f=='labs50data.js' else open(f).read()) for f in sorted(os.listdir('.')) if f.startswith('labs') and f.endswith('.js'))
o=h.replace('/*DATA*/',d).replace('/*LABS*/',labs)
open('hub_built.html','w').write(o)
import subprocess
subprocess.run(['node','mini.js','hub_built.html','hub_built.html'],check=True)
m=open('hub_built.html').read()
open('hub_download.html','w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>'+m+'</body></html>')
t=o.replace("'use strict';","'use strict';window.__T={get ses(){return ses},get S(){return S},get KB(){return KB},get NTTS(){return NTTS},get ASR(){return ASR},grade:function(e,t){return vGradeBuild(e,t)},speak:function(t,w){speakAtc(t,w)},render:function(){render()},sync:{merge:syMerge,now:syncNow,get SY(){return SY},cid:function(v){SYNC_CID=v}},get DIAG(){return DIAG},get DSEC(){dsecAll();return DSEC},get NOTES(){return NOTES},idH:function(t){return idH(t)},mig:function(x){return idMigrate(x)},tstats:function(){var o={};NOTES.forEach(function(n){o[n.topic]=tStats(n)});return o},missWhat:function(k){return missWhat(k)},les:{md:function(t,l){return lmd(t,l)},go:function(i){go('lesson',{lesson:i})},get L(){return LESSONS}},rd:{chunk:function(m){return rdChunk(m)},queue:function(){return rdQueue()},html:function(n,s,o){return noteHTML(n,s,o)},mark:function(l){rdMark(l)},get RSEQ(){return RSEQ}},known:{pool:function(){return knownPool()},start:function(){knownQuiz()}}};",1)
open('hub_test.html','w').write('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+t+'</body></html>')
print(len(o),len(m))
# GitHub Pages site (installable, works offline)
HEAD=('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
 '<meta name="theme-color" content="#16284A"><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="icon" href="icon-192.png?v=3" sizes="192x192">'
 '<link rel="apple-touch-icon" href="apple-touch-icon.png?v=3"><meta name="mobile-web-app-capable" content="yes"></head><body>')
SW=('<script>if("serviceWorker"in navigator&&location.protocol==="https:"){addEventListener("load",function(){navigator.serviceWorker.register("sw.js")});'
 # the offline cache found a newer version: offer a reload (sw.js)
 'navigator.serviceWorker.addEventListener("message",function(e){if(!e.data||e.data.t!=="ppl-update"||document.getElementById("upd"))return;'
 'var b=document.createElement("button");b.id="upd";b.className="btn";b.textContent="Update ready: tap to reload";'
 'b.style.cssText="position:fixed;left:50%;transform:translateX(-50%);top:calc(12px + env(safe-area-inset-top));z-index:60;margin:0;white-space:nowrap;box-shadow:0 4px 14px var(--lg-sh)";'
 'b.onclick=function(){location.reload()};document.body.appendChild(b)})}</script>')
if os.path.isdir('../docs'):
    open('../docs/index.html','w').write(HEAD+m+SW+'</body></html>')
