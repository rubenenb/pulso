// Pulso Lab: funciona sin conexión. Versión 725781ae3a
const CACHE = 'pulso-lab-725781ae3a';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'sc-comida.png', 'sc-peso.png', 'sc-dia.png', 'sc-menu.png'];
const BASE = new URL('./', self.location).pathname;
// GitHub Pages manda max-age=600: sin «reload»/«no-cache» el navegador serviría hasta 10 min la versión anterior
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL.map(u => new Request(u, {cache:'reload'})))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && /^pulso-lab-[0-9a-f]{10}$/.test(k)).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if(r.method !== 'GET' || u.origin !== location.origin) return;   // GitHub, Anthropic y Open Food Facts van directos a la red
  if(!u.pathname.startsWith(BASE) || u.pathname.slice(BASE.length).includes('/')) return;   // las otras versiones de la app (p. ej. /v2/) no son cosa de esta
  if(r.mode === 'navigate'){
    // la red primero (para recibir versiones nuevas), con 3 s de margen; si no, la copia guardada
    e.respondWith(new Promise(res => {
      let done = false; const fall = () => caches.match('index.html').then(m => { if(!done && m){ done = true; res(m); } });
      const t = setTimeout(fall, 3000);
      fetch(r.url, {cache:'no-cache', credentials:'same-origin'}).then(n => { clearTimeout(t); if(n.ok){ const c = n.clone(); caches.open(CACHE).then(k => k.put('index.html', c)); } if(!done){ done = true; res(n); } })
        .catch(() => { clearTimeout(t); fall().then(() => { if(!done){ done = true; res(Response.error()); } }); });
    }));
    return;
  }
  e.respondWith(caches.match(r).then(m => m || fetch(r).then(n => { if(n.ok){ const c = n.clone(); caches.open(CACHE).then(k => k.put(r, c)); } return n; })));
});
