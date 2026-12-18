// Serves the saved app offline. New versions are installed by the update button in the page.
const SHELL=['index.html','data.json','manifest.json','icon-180.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open('shell').then(async c=>{
  for(const f of SHELL){const u=new URL(f,self.registration.scope).href;if(!await c.match(u))await c.put(u,await fetch(u,{cache:'reload'}))}
  return self.skipWaiting()})));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin||u.searchParams.has('t')||u.pathname.endsWith('.mp3'))return;
  const k=e.request.mode==='navigate'?new URL('index.html',self.registration.scope).href:u.origin+u.pathname;
  e.respondWith(caches.open('shell').then(c=>c.match(k)).then(r=>r||fetch(e.request)))});
