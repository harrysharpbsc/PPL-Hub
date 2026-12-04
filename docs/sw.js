/* PPL Study Hub offline cache (Dec 2026): opens straight from the saved copy, so a weak signal doesn't slow the start.
   Each launch also fetches the page in the background; if it has changed, the new copy is saved and the page is told,
   so it can offer an "Update ready" button. Offline, the saved copy is all there is. */
const C='ppl-hub-v4',CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon.svg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
function tell(){self.clients.matchAll({type:'window'}).then(cs=>cs.forEach(c=>c.postMessage({t:'ppl-update'})))}
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
  const page=r.mode==='navigate';
  const fresh=fetch(r).then(n=>{if(!n.ok)return n;const cp=n.clone();
    caches.open(C).then(c=>c.match(r,{ignoreSearch:page}).then(old=>{
      if(!page||!old)return c.put(r,cp);
      return Promise.all([old.text(),cp.clone().text()]).then(t=>{if(t[0]!==t[1])return c.put(r,cp).then(tell)})}));
    return n});
  e.respondWith(caches.match(r,{ignoreSearch:page}).then(m=>m||(page?caches.match('./index.html'):null)).then(m=>{
    if(m){e.waitUntil(fresh.catch(()=>{}));return m}
    return fresh.catch(()=>caches.match('./index.html'))}))});
