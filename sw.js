'use strict';
const VERSION='taha-public-v3-1';const scope=new URL(self.registration.scope);
const files=['offline.html','smart-teacher.html','smart-teacher.js?v=1','student-tools.html','student-tools.js?v=1','pwa.js?v=1','icon.png','pwa-icon.svg','manifest.webmanifest'];
const urls=files.map(p=>new URL(p,scope).href);const allowed=new Set(urls);
self.addEventListener('install',event=>{event.waitUntil(caches.open(VERSION).then(cache=>cache.addAll(urls)));});
self.addEventListener('activate',event=>{event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('taha-public-v3-')&&key!==VERSION)await caches.delete(key);await self.clients.claim()})());});
self.addEventListener('fetch',event=>{const req=event.request;if(req.method!=='GET')return;const u=new URL(req.url);if(u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;if(allowed.has(u.href)){event.respondWith((async()=>{try{const res=await fetch(req);if(res.ok){const cache=await caches.open(VERSION);await cache.put(req,res.clone())}return res}catch{return (await caches.match(req))||Response.error()}})());return}if(req.mode==='navigate'){event.respondWith(fetch(req).catch(async()=> (await caches.match(new URL('offline.html',scope).href))||Response.error()));}});
