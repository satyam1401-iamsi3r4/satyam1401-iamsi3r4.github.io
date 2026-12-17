// Offline support: cache the site shell and assets; pages and stats are network-first.
const C='sk-v5';
const CORE=['./','index.html','me.webp','home.webp','duniya.webp','donate.webp','opac.webp','icon-192.png','manifest.webmanifest'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
 const fresh=r.mode==='navigate'||u.pathname.endsWith('.json')||u.pathname.endsWith('.html');
 if(fresh){e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));return res}).catch(()=>caches.match(r).then(m=>m||caches.match('index.html'))));return}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok&&(u.origin===location.origin||/cdnjs|jsdelivr|gstatic|googleapis/.test(u.host))){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})))});
