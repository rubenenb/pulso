"""Genera la versión instalable a partir de dist/Pulso Tracker.html:
- la de siempre (sin IA) en la raíz de la web
- Pulso IA (v2) en /v2/, con el módulo de IA (ai.js y ai.css)
Las dos comparten los datos del navegador (mismo origen) y la sincronización."""
import json, hashlib, math
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).parent
WEB = ROOT.parent if (ROOT.parent / '.git').exists() else ROOT / 'web'   # en el repositorio, la raíz de GitHub Pages
WEB.mkdir(exist_ok=True)
NAVY, AMBER, VIOLET = (10, 18, 32), (245, 166, 35), (167, 139, 250)

def icon(size, pad, rounded, ai=False):
    k = 4; S = size * k
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=NAVY)
    else: d.rectangle([0, 0, S, S], fill=NAVY)
    a, b = S * pad, S * (1 - pad); w = b - a; mid = S / 2 + (S * 0.05 if ai else 0)
    pts = [(a, mid), (a + w * .28, mid), (a + w * .38, mid - w * .30), (a + w * .52, mid + w * .30), (a + w * .62, mid), (b, mid)]
    d.line(pts, fill=AMBER, width=int(S * 0.075), joint='curve')
    r = S * 0.0375
    for x, y in (pts[0], pts[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=AMBER)
    if ai:   # destello violeta arriba a la derecha
        cx, cy, R, q = b - w * 0.08, a + w * 0.06, S * 0.12, S * 0.035
        d.polygon([(cx, cy - R), (cx + q, cy - q), (cx + R, cy), (cx + q, cy + q), (cx, cy + R), (cx - q, cy + q), (cx - R, cy), (cx - q, cy - q)], fill=ai if isinstance(ai, tuple) else VIOLET)
    return im.resize((size, size), Image.LANCZOS)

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
        for i in range(8):
            a = i * math.pi / 4; d.line([(c + math.cos(a) * S * 0.2, c + math.sin(a) * S * 0.2), (c + math.cos(a) * S * 0.29, c + math.sin(a) * S * 0.29)], fill=AMBER, width=w)
    elif kind == 'menu':
        r = S * 0.25; d.rounded_rectangle([c - r, c - r * 0.8, c + r, c + r], radius=int(r * 0.25), outline=AMBER, width=w)
        d.line([(c - r, c - r * 0.25), (c + r, c - r * 0.25)], fill=AMBER, width=w)
        for x in (c - r * 0.45, c + r * 0.45): d.line([(x, c - r * 1.1), (x, c - r * 0.55)], fill=AMBER, width=w)
    return im.resize((size, size), Image.LANCZOS)
SHORTCUTS = [('comida', 'Añadir comida', 'Comida'), ('peso', 'Registrar peso', 'Peso'), ('dia', 'Tu día', 'Tu día'), ('menu', 'Menú de la semana', 'Menú')]

SW = '''// __NAME__: funciona sin conexión. Versión __VER__
const CACHE = '__PREFIX__-__VER__';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'apple-touch-icon.png', 'sc-comida.png', 'sc-peso.png', 'sc-dia.png', 'sc-menu.png'];
const BASE = new URL('./', self.location).pathname;
// GitHub Pages manda max-age=600: sin «reload»/«no-cache» el navegador serviría hasta 10 min la versión anterior
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL.map(u => new Request(u, {cache:'reload'})))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && /^__PREFIX__-[0-9a-f]{10}$/.test(k)).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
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
'''

def build(html, out, name, short, desc, prefix, ai=False):
    out.mkdir(exist_ok=True)
    icon(192, .2, True, ai).save(out / 'icon-192.png'); icon(512, .2, True, ai).save(out / 'icon-512.png')
    icon(512, .28, False, ai).save(out / 'icon-maskable.png'); icon(180, .2, False, ai).convert('RGB').save(out / 'apple-touch-icon.png')
    for k, _, _ in SHORTCUTS: sc_icon(k).save(out / f'sc-{k}.png')
    ver = hashlib.sha1(html.encode()).hexdigest()[:10]
    head = f'''<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="{short}">
'''
    reg = '''<script>
if('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
</script>
'''
    assert html.count('<title>') == 1 and html.count('</body>') == 1
    html = html.replace('<title>', head + '<title>', 1).replace('</body>', reg + '</body>', 1)
    (out / 'index.html').write_text(html, 'utf-8')
    (out / 'manifest.webmanifest').write_text(json.dumps({
        'name': name, 'short_name': short, 'description': desc, 'id': './',
        'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'any',
        'background_color': '#0a1220', 'theme_color': '#0a1220', 'lang': 'es',
        'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                  {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                  {'src': 'icon-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}],
        'shortcuts': [{'name': n, 'short_name': sn, 'url': './?a=' + k, 'icons': [{'src': f'sc-{k}.png', 'sizes': '96x96', 'type': 'image/png'}]} for k, n, sn in SHORTCUTS]
    }, ensure_ascii=False, indent=1), 'utf-8')
    (out / 'sw.js').write_text(SW.replace('__NAME__', name).replace('__VER__', ver).replace('__PREFIX__', prefix), 'utf-8')
    return ver

base = (ROOT / 'dist' / 'Pulso Tracker.html').read_text('utf-8')
v1 = build(base, WEB, 'Pulso', 'Pulso', 'Peso, dieta, entreno y recuperación', 'pulso')

# Pulso IA (v2): misma app + módulo de IA
ai_js, ai_css = (ROOT / 'ai.js').read_text('utf-8'), (ROOT / 'ai.css').read_text('utf-8')
assert '</script>' not in ai_js and '</style>' not in ai_css
html2 = base.replace('</head>', '<style>\n' + ai_css + '\n</style>\n</head>', 1).replace('</body>', '<script>\n' + ai_js + '\n</script>\n</body>', 1)
import re
html2 = re.sub(r'<title>[^<]*</title>', '<title>Pulso IA · Peso, dieta y entreno con IA</title>', html2, count=1)
v2 = build(html2, WEB / 'v2', 'Pulso IA', 'Pulso IA', 'Pulso con entrenador de IA', 'pulso-ia', ai=True)

# Pulso Lab (v3): la v2 + el equipo de agentes (director, especialistas y auditores)
team_js, team_css = (ROOT / 'team.js').read_text('utf-8'), (ROOT / 'team.css').read_text('utf-8')
assert '</script>' not in team_js and '</style>' not in team_css
html3 = html2.replace('</head>', '<style>\n' + team_css + '\n</style>\n</head>', 1).replace('</body>', '<script>\n' + team_js + '\n</script>\n</body>', 1)
html3 = re.sub(r'<title>[^<]*</title>', '<title>Pulso Lab · Tu equipo de alto rendimiento con IA</title>', html3, count=1)
v3 = build(html3, WEB / 'v3', 'Pulso Lab', 'Pulso Lab', 'Pulso con un equipo de agentes de IA', 'pulso-lab', ai=(52, 211, 153))

# Pulso v4: la v2 + el día a día (pantalla «Hoy», botón «+», lenguaje llano, voz y foto, calendario y cierre de semana)
v4_js, v4_css = (ROOT / 'v4.js').read_text('utf-8'), (ROOT / 'v4.css').read_text('utf-8')
assert '</script>' not in v4_js and '</style>' not in v4_css
html4 = html2.replace('</head>', '<style>\n' + v4_css + '\n</style>\n</head>', 1).replace('</body>', '<script>\n' + v4_js + '\n</script>\n</body>', 1)
html4 = re.sub(r'<title>[^<]*</title>', '<title>Pulso v4 · Tu día, fácil</title>', html4, count=1)
v4 = build(html4, WEB / 'v4', 'Pulso v4', 'Pulso v4', 'Pulso para el día a día: qué te toca ahora', 'pulso-v4', ai=(56, 189, 248))
print('web OK · v1', v1, '· v2', v2, '· v3', v3, '· v4', v4)
