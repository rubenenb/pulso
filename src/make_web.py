"""Genera la versión instalable (web/) a partir de dist/Pulso Tracker.html."""
import json, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).parent; WEB = ROOT.parent   # la app publicada vive en la raíz del repositorio (GitHub Pages)
NAVY, AMBER = (10, 18, 32), (245, 166, 35)

def icon(size, pad, rounded):
    k = 4; S = size * k
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=NAVY)
    else: d.rectangle([0, 0, S, S], fill=NAVY)
    a, b = S * pad, S * (1 - pad); w = b - a; mid = S / 2
    pts = [(a, mid), (a + w * .28, mid), (a + w * .38, mid - w * .30), (a + w * .52, mid + w * .30), (a + w * .62, mid), (b, mid)]
    d.line(pts, fill=AMBER, width=int(S * 0.075), joint='curve')
    r = S * 0.0375
    for x, y in (pts[0], pts[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=AMBER)
    return im.resize((size, size), Image.LANCZOS)

icon(192, .2, True).save(WEB / 'icon-192.png'); icon(512, .2, True).save(WEB / 'icon-512.png')
icon(512, .28, False).save(WEB / 'icon-maskable.png'); icon(180, .2, False).convert('RGB').save(WEB / 'apple-touch-icon.png')

# Iconos de los accesos directos (mantener pulsado el icono de la app)
def sc_icon(kind, size=96):
    k = 4; S = size * k; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.24), fill=NAVY); c = S / 2; w = int(S * 0.075)
    if kind == 'comida':
        L = S * 0.22; d.line([(c - L, c), (c + L, c)], fill=AMBER, width=w); d.line([(c, c - L), (c, c + L)], fill=AMBER, width=w)
    elif kind == 'peso':
        r = S * 0.26; d.rounded_rectangle([c - r, c - r, c + r, c + r], radius=int(r * 0.45), outline=AMBER, width=w)
        d.arc([c - r * 0.55, c - r * 0.75, c + r * 0.55, c + r * 0.35], 200, 340, fill=AMBER, width=w)
    elif kind == 'dia':
        r = S * 0.12; d.ellipse([c - r, c - r, c + r, c + r], outline=AMBER, width=w)
        import math
        for i in range(8):
            a = i * math.pi / 4; d.line([(c + math.cos(a) * S * 0.2, c + math.sin(a) * S * 0.2), (c + math.cos(a) * S * 0.29, c + math.sin(a) * S * 0.29)], fill=AMBER, width=w)
    elif kind == 'menu':
        r = S * 0.25; d.rounded_rectangle([c - r, c - r * 0.8, c + r, c + r], radius=int(r * 0.25), outline=AMBER, width=w)
        d.line([(c - r, c - r * 0.25), (c + r, c - r * 0.25)], fill=AMBER, width=w)
        for x in (c - r * 0.45, c + r * 0.45): d.line([(x, c - r * 1.1), (x, c - r * 0.55)], fill=AMBER, width=w)
    return im.resize((size, size), Image.LANCZOS)
SHORTCUTS = [('comida', 'Añadir comida', 'Comida'), ('peso', 'Registrar peso', 'Peso'), ('dia', 'Tu día', 'Tu día'), ('menu', 'Menú de la semana', 'Menú')]
for k, _, _ in SHORTCUTS: sc_icon(k).save(WEB / f'sc-{k}.png')

html = (ROOT / 'dist' / 'Pulso Tracker.html').read_text('utf-8')
ver = hashlib.sha1(html.encode()).hexdigest()[:10]
head = '''<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Pulso">
'''
reg = '''<script>
if('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
</script>
'''
assert html.count('<title>') == 1 and html.count('</body>') == 1
html = html.replace('<title>', head + '<title>', 1).replace('</body>', reg + '</body>', 1)
(WEB / 'index.html').write_text(html, 'utf-8')
(WEB / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'Pulso', 'short_name': 'Pulso', 'description': 'Peso, dieta, entreno y recuperación',
    'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'any',
    'background_color': '#0a1220', 'theme_color': '#0a1220', 'lang': 'es',
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
              {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
              {'src': 'icon-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
    'shortcuts': [{'name': n, 'short_name': sn, 'url': './?a=' + k, 'icons': [{'src': f'sc-{k}.png', 'sizes': '96x96', 'type': 'image/png'}]} for k, n, sn in SHORTCUTS]
}, ensure_ascii=False, indent=1), 'utf-8')
(WEB / 'sw.js').write_text('''// Pulso: funciona sin conexión. Versión ''' + ver + '''
const CACHE = 'pulso-''' + ver + '''';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'sc-comida.png', 'sc-peso.png', 'sc-dia.png', 'sc-menu.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if(r.method !== 'GET' || u.origin !== location.origin) return;   // GitHub y Open Food Facts van directos a la red
  if(r.mode === 'navigate'){
    // la red primero (para recibir versiones nuevas), con 3 s de margen; si no, la copia guardada
    e.respondWith(new Promise(res => {
      let done = false; const fall = () => caches.match('index.html').then(m => { if(!done && m){ done = true; res(m); } });
      const t = setTimeout(fall, 3000);
      fetch(r).then(n => { clearTimeout(t); if(n.ok){ const c = n.clone(); caches.open(CACHE).then(k => k.put('index.html', c)); } if(!done){ done = true; res(n); } })
        .catch(() => { clearTimeout(t); fall().then(() => { if(!done){ done = true; res(Response.error()); } }); });
    }));
    return;
  }
  e.respondWith(caches.match(r).then(m => m || fetch(r).then(n => { if(n.ok){ const c = n.clone(); caches.open(CACHE).then(k => k.put(r, c)); } return n; })));
});
''', 'utf-8')

print('web/ OK · versión', ver, '·', sorted(p.name for p in WEB.iterdir()))
