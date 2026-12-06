import json, gzip, sys, threading, functools, datetime as dt, os, subprocess
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, '.'); import mockgh
mockgh.start(8765)
class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = ThreadingHTTPServer(('127.0.0.1', 8800), functools.partial(Q, directory='web')); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://localhost:8800/'; errs = []; today = dt.date.today().isoformat()
def chunk(c): return json.loads(gzip.decompress(mockgh.STORE['datos/' + c + '.json.gz']))
def ctxp(b, mobile=False):
    c = b.new_context(viewport={'width': 390, 'height': 844} if mobile else {'width': 1440, 'height': 900}, user_agent=('Mozilla/5.0 (Linux; Android 14) Mobile' if mobile else None), service_workers='allow')
    c.add_init_script("try{ localStorage.setItem('pulso.guide','1') }catch(e){}")
    c.route('https://api.github.com/**', lambda r: r.fulfill(response=r.fetch(url=r.request.url.replace('https://api.github.com', 'http://127.0.0.1:8765'))) if not getattr(c, 'offline_gh', False) else r.abort('internetdisconnected'))
    p = c.new_page(); tag = 'B' if mobile else 'A'
    p.on('pageerror', lambda e: errs.append(tag + ' ' + str(e)))
    p.on('console', lambda m: errs.append(tag + ' ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text and 'ERR_INTERNET' not in m.text else None)
    p.goto(URL); p.wait_for_timeout(700); return c, p
def sync(p, wait=1200): p.evaluate("ghSync({force:true})"); p.wait_for_timeout(wait)
def connect(p, token='good'):
    p.evaluate("location.hash = '#ajustes'"); p.wait_for_timeout(300)
    p.fill('#gh-o', 'u'); p.fill('#gh-t', token); p.click('[data-act="gh-connect"]'); p.wait_for_timeout(1500)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    cA, A = ctxp(b)
    # A: deja los datos de ejemplo y apunta algo real
    A.evaluate("clearData(true)"); A.evaluate(f"S.body['{today}'] = {{w:108.2}}; S.body['2026-11-20'] = {{w:109.5}}; S.profile.raceName = 'Media de Vigo'; S.days['{today}'] = {{items:[{{id:'i1', m:'des', f:'copos-de-avena', g:80}}]}}; save()")
    A.evaluate("location.hash = '#ajustes'"); A.wait_for_timeout(300)
    A.locator('#sincro').scroll_into_view_if_needed(); A.screenshot(path='shots9/ajustes-sin-conectar.png')
    connect(A, token='mala'); print('1 clave mala:', A.inner_text('#gh-msg'))
    mockgh.STATE['private'] = False; connect(A); print('  repo público:', A.inner_text('#gh-msg')[:70]); mockgh.STATE['private'] = True
    connect(A); print('  conectado A:', A.evaluate("GH && GH.owner + '/' + GH.repo"), '| estado:', A.evaluate("GHS.st"), '| repo:', sorted(mockgh.STORE))
    print('  base perfil carrera:', chunk('base')['p']['base/profile']['raceName'], '| dic peso hoy:', chunk(today[:7])['p'][f'body/{today}'])
    A.locator('#sincro').scroll_into_view_if_needed(); A.screenshot(path='shots9/ajustes-conectado.png')
    # B: móvil nuevo (datos de ejemplo) → adopta lo del repositorio
    cB, B = ctxp(b, mobile=True)
    print('2 B antes: demo', B.evaluate("S.demo"), '| días con peso', B.evaluate("Object.keys(S.body).length"))
    connect(B); print('  B tras conectar: demo', B.evaluate("S.demo"), '| pesos', B.evaluate("S.body"), '| carrera', B.evaluate("S.profile.raceName"), '| comida hoy', B.evaluate(f"S.days['{today}'].items.length"))
    # B edita y borra; A recibe
    B.evaluate(f"S.body['2026-12-01'] = {{w:108.9}}; delete S.body['2026-11-20']; S.days['{today}'].items.push({{id:'i2', m:'alm', f:'arroz-blanco__cocido', g:200}}); save()"); sync(B)
    sync(A); print('3 A recibe: pesos', sorted(A.evaluate("Object.keys(S.body)")), '| comidas hoy', A.evaluate(f"S.days['{today}'].items.map(i => i.f)"))
    # ediciones en paralelo: registros distintos se juntan; el mismo registro, gana el último
    A.evaluate("S.check['2026-12-05'] = {e:4}; S.profile.protKg = 2.0; save()"); A.wait_for_timeout(50)
    B.evaluate("S.check['2026-12-04'] = {e:2}; S.profile.protKg = 2.2; save()")
    sync(A); sync(B); sync(A)
    print('4 paralelo A:', A.evaluate("Object.keys(S.check).sort()"), A.evaluate("S.profile.protKg"), '| B:', B.evaluate("Object.keys(S.check).sort()"), B.evaluate("S.profile.protKg"))
    # conflicto al escribir (otro dispositivo se adelanta): se vuelve a juntar y se reintenta
    mockgh.STATE['fail_put'] = 1; A.evaluate("S.check['2026-12-06'] = {e:5}; save()"); sync(A, 2000)
    sync(B); print('5 tras conflicto: A', A.evaluate("GHS.st"), '| B ve check 6 dic:', B.evaluate("!!S.check['2026-12-06']"))
    # sin conexión: se guarda y se sube al volver
    cA.offline_gh = True; A.evaluate("S.body['2026-12-02'] = {w:108.6}; save()"); sync(A)
    print('6 sin conexión:', A.evaluate("GHS.st"), '| pendientes:', A.evaluate("[...DIRTY]"), '| pie:', A.inner_text('#side-foot').replace('\n', ' · '))
    cA.offline_gh = False; sync(A); sync(B); print('  al volver:', A.evaluate("GHS.st"), '| B tiene 2 dic:', B.evaluate("!!S.body['2026-12-02']"))
    # bandeja de entrada: el script sube Garmin y TrainingPeaks
    env = dict(os.environ, HOME='/tmp/gh_home2', PYTHONPATH='/tmp/mockgc', PULSO_GH_API='http://127.0.0.1:8765')
    Path('/tmp/gh_home2/Pulso').mkdir(parents=True, exist_ok=True); json.dump({'owner': 'u', 'repo': 'pulso-datos', 'token': 'good'}, open('/tmp/gh_home2/.pulso-github.json', 'w'))
    Path('/tmp/gh_home2/Pulso/workouts_tp.csv').write_text(Path('testdata/workouts.csv').read_text())
    subprocess.run([sys.executable, 'garmin_a_pulso.py', '14', '--carpeta', '/tmp/gh_home2/Pulso'], env=env, capture_output=True)
    sync(A, 2500); print('7 A importa entrada:', A.inner_text('.toast')[:120] if A.locator('.toast').count() else '-', '| noches', A.evaluate("Object.values(S.well).filter(w => w.sleepMin).length"), '| sesiones', A.evaluate("S.workouts.length"))
    sync(A, 1500); sync(B, 1500); print('  B recibe por sincronización:', B.evaluate("Object.values(S.well).filter(w => w.sleepMin).length"), 'noches,', B.evaluate("S.workouts.length"), 'sesiones | B reimporta:', B.evaluate("Object.keys(S.inbox)"), B.locator('.toast').count() and B.inner_text('.toast')[:60])
    # cifras: los dos dispositivos iguales
    same = A.evaluate("JSON.stringify([...syncPaths(S)].sort())") == B.evaluate("JSON.stringify([...syncPaths(S)].sort())")
    print('8 A y B idénticos:', same, '| archivos en repo:', sorted(k for k in mockgh.STORE if k.startswith('datos/')))
    # tercer dispositivo con datos propios → pregunta y junta
    cC, C = ctxp(b); C.evaluate("clearData(true)"); C.evaluate("S.body['2026-10-01'] = {w:111}; S.check['2026-12-04'] = {e:5}; save()")
    connect(C); print('9 C pregunta:', C.locator('.modal').count() > 0, '|', C.inner_text('.modal h3, .modal-h').split('\n')[0] if C.locator('.modal').count() else '')
    C.screenshot(path='shots9/pregunta-juntar.png'); C.click('#gh-merge'); C.wait_for_timeout(1800)
    print('  C juntado: 1 oct', C.evaluate("!!S.body['2026-10-01']"), '| check 4 dic (gana repo e=2):', C.evaluate("S.check['2026-12-04']"), '| peso hoy', C.evaluate(f"S.body['{today}']"))
    # desconectar y borrar todo: el borrado viaja
    print('10 aviso borrar:', 'otros dispositivos' in C.evaluate("(() => { let t=''; const o = askConfirm; askConfirm = (m) => { t = m; }; ACT['wipe'](); askConfirm = o; return t; })()"))
    # funciona sin conexión (service worker)
    A.wait_for_timeout(500); cA.set_offline(True); A.reload(); A.wait_for_timeout(1200)
    print('11 sin conexión carga:', A.evaluate("typeof S === 'object' && !!document.querySelector('#main h1')"), '| título:', A.inner_text('#main h1'), '| sw:', A.evaluate("!!navigator.serviceWorker.controller"))
    cA.set_offline(False)
    B.evaluate("location.hash = '#ajustes'"); B.wait_for_timeout(300); B.locator('#sincro').scroll_into_view_if_needed(); B.screenshot(path='shots9/m-ajustes.png')
    B.evaluate("location.hash = '#inicio'"); B.wait_for_timeout(300); B.screenshot(path='shots9/m-inicio.png')
    print('commits:', len(mockgh.STATE['puts']), '| tamaño mes:', len(mockgh.STORE['datos/' + today[:7] + '.json.gz']), 'B')
    b.close()
print('errores:', errs)
