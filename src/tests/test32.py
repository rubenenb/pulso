# Pulso v4: pantalla «Hoy», botón «+», lenguaje llano, apuntar por voz/texto/foto (IA simulada), calendario .ics y cierre de semana
import json, threading, http.server, socketserver, functools, base64, datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = 8796
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(Path('web').resolve()))); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{PORT}'
CANNED = {'apuntar_dia': {'comidas': [{'comida': 'mer', 'items': [{'food': 'platano', 'g': 120}, {'food': 'yogur natural', 'g': 125, 'confianza': 'baja'}, {'food': 'pastel de luna relleno', 'g': 80}]}], 'peso_kg': '80,9', 'agua_ml': 500,
                          'sesiones': [{'deporte': 'nat', 'min': 35, 'titulo': 'Nado suave', 'km': 1.2, 'rpe': 4}], 'nota': 'No encuentro el pastel en tu base.'}}
REQS = []; errs = []; bad = []
def api(route):
    body = json.loads(route.request.post_data or '{}'); REQS.append(body)
    if (body.get('tool_choice') or {}).get('type') in ('tool', 'any'): bad.append('tool_choice forzado')
    ts = body.get('tools') or []; tc = ts[0]['name'] if len(ts) == 1 else None
    if tc in CANNED:
        inp = dict(CANNED[tc])
        for k in ('comidas', 'sesiones'): inp[k] = json.dumps(inp[k], ensure_ascii=False)   # como el modelo real: listas como texto JSON
        content = [{'type': 'thinking', 'thinking': '', 'signature': 'x'}, {'type': 'tool_use', 'id': 'tu1', 'name': tc, 'input': inp}]
    else: content = [{'type': 'text', 'text': 'OK'}]
    route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'id': 'm', 'type': 'message', 'role': 'assistant', 'content': content, 'stop_reason': 'tool_use', 'usage': {'input_tokens': 900, 'output_tokens': 200}}))
def ok(c, msg):
    if not c: bad.append(msg)
    return c
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAFklEQVR4nGP8z4AdMOGQGJXAAxgHnQQAZeMBD9w0FRUAAAAASUVORK5CYII=')
SH = Path('shots32'); SH.mkdir(exist_ok=True); (SH / 'plato.png').write_bytes(PNG)
J = lambda pg, s: pg.evaluate(s)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def page(vp, mobile=False):
        ctx = b.new_context(viewport=vp, device_scale_factor=2 if mobile else 1, has_touch=mobile, service_workers='block', accept_downloads=True); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
        ctx.route('https://api.anthropic.com/**', api)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300] + ' @ ' + (e.stack or '')[:200])); pg.on('console', lambda m: m.type == 'error' and 'Failed to load resource' not in m.text and errs.append(m.text[:300]))
        return ctx, pg
    ctx, pg = page({'width': 1440, 'height': 1000})
    # las otras versiones no cambian
    pg.goto(U + '/v2/'); pg.wait_for_timeout(900); ok(pg.locator('h1').first.inner_text() == 'Inicio' and not pg.locator('.v4-top').count(), 'la v2 ha cambiado')
    pg.goto(U + '/v4/'); pg.wait_for_timeout(1100)
    # el ejemplo cambia con la hora: deja pendientes almuerzo, merienda, cena y los registros del día
    J(pg, "(() => { const t = todayISO(), day = S.days[t], c = S.check[t]; if(day && day.items) day.items = day.items.filter(i => !['alm', 'mer', 'cen'].includes(i.m)); if(c){ delete c.ml; delete c.tags; ['e', 'h', 'a', 'm'].forEach(k => delete c[k]); } save(); render(); })()"); pg.wait_for_timeout(300)
    T = J(pg, 'todayISO()'); print('v4:', pg.title(), '|', pg.locator('h1').first.inner_text(), '|', pg.locator('#nav a').first.inner_text().strip(), '|', pg.locator('.v4-say').inner_text()[:120])
    ok(pg.locator('h1').first.inner_text() == 'Hoy' and pg.locator('.v4-tl .v4-b').count() >= 5, 'Hoy no pinta la línea de tiempo')
    ok(pg.locator('.v4-b.now').count() <= 1, 'más de un bloque «ahora»')
    # 1 · comido con un toque
    n0 = J(pg, f"dayItems('{T}').filter(i => i.m === 'alm').length")
    pg.click('.v4-b[data-k="m-alm"] [data-act=meal-from-menu]'); pg.wait_for_timeout(300)
    print('almuerzo comido:', J(pg, f"dayItems('{T}').filter(i => i.m === 'alm').length"), 'alimentos · estado', J(pg, f"mlOf('{T}', 'alm')"), '· en hechos', pg.locator('.v4-done .v4-b[data-k="m-alm"]').count())
    ok(J(pg, f"dayItems('{T}').filter(i => i.m === 'alm').length") > n0 and J(pg, f"mlOf('{T}', 'alm')") == 'ok' and pg.locator('.v4-done .v4-b[data-k="m-alm"]').count() == 1, '«Comido» no apunta el almuerzo')
    # hoja de la comida
    pg.click('.v4-b[data-k="m-mer"] [data-act=v4-meal]'); pg.wait_for_timeout(250); print('hoja merienda:', [x.split('\n')[0] for x in pg.locator('.v4-ms .v4-row').all_inner_texts()], '| repetidas', pg.locator('.v4-ms [data-act=v4-rep]').count())
    pg.screenshot(path=str(SH / 'hoja-comida.png'))
    pg.click('.v4-ms [data-act=v4-eat]'); pg.wait_for_timeout(300); ok(J(pg, f"dayItems('{T}').some(i => i.m === 'mer')") and not pg.locator('.modal').count(), '«Comí lo del menú» no apunta')
    pg.click('.v4-b[data-k="m-cen"] [data-act=v4-meal]'); pg.wait_for_timeout(250); pg.click('[data-act=v4-skip]'); pg.wait_for_timeout(300); ok(J(pg, f"mlOf('{T}', 'cen')") == 'no', '«Hoy no la hago» no marca')
    J(pg, f"(() => {{ mlSet('{T}', 'cen', 'no'); save(); render(); }})()"); pg.wait_for_timeout(200)   # la deja pendiente otra vez
    # agua
    w0 = J(pg, f"(S.days['{T}'] || {{}}).water || 0"); pg.click('.v4-wat [data-act=v4-water][data-v="250"]'); pg.wait_for_timeout(200); ok(J(pg, f"S.days['{T}'].water") == w0 + 250, 'el agua no suma')
    # cómo estás: se despliega dentro del bloque
    pg.click('.v4-b[data-k="ck"] [data-act=v4-exp]'); pg.wait_for_timeout(250); ok(pg.locator('.v4-b[data-k="ck"] .v4-x .ck').count() == 1, 'el bloque no se despliega')
    for k in ['e', 'h', 'a', 'm']: pg.click(f'.v4-b[data-k="ck"] [data-act=ck][data-k="{k}"][data-v="4"]'); pg.wait_for_timeout(120)
    pg.click('.v4-b[data-k="ck"] .v4-xc [data-act=v4-exp]'); pg.wait_for_timeout(250); print('cómo estás:', J(pg, f"JSON.stringify(['e','h','a','m'].map(k => S.check['{T}'][k]))"), '· hecho', pg.locator('.v4-done .v4-b[data-k="ck"]').count())
    ok(pg.locator('.v4-done .v4-b[data-k="ck"]').count() == 1, 'el registro de cómo estás no queda hecho')
    # sesión de cardio hecha en dos toques
    pid = J(pg, f"(planOn('{T}').find(p => p.sport !== 'fue') || {{}}).id || ''")
    if pid:
        pg.click(f'[data-act=v4-did][data-id="{pid}"]'); pg.wait_for_timeout(250); pg.click('[data-act=v4d-rpe][data-v="7"]'); pg.fill('#v4d-m', '58'); pg.click('[data-act=v4d-save]'); pg.wait_for_timeout(300)
        w = J(pg, f"JSON.stringify(S.workouts.filter(w => w.date === '{T}' && w.min === 58).map(w => [w.sport, w.rpe, w.planMin, w.title]))"); print('sesión hecha:', w, '· plan restante', J(pg, f"planOn('{T}').filter(p => p.id === '{pid}').length"))
        ok('58' not in w or J(pg, f"planOn('{T}').filter(p => p.id === '{pid}').length") == 0, 'la sesión hecha no consume el plan'); ok(',7,' in w, 'no guarda el esfuerzo')
    # gimnasio: empezar abre el modo en vivo
    if pg.locator('.v4-tl [data-act=live-start]').count():
        pg.locator('.v4-tl [data-act=live-start]').first.click(); pg.wait_for_timeout(400); ok(pg.locator('.modal').count() == 1 and J(pg, '!!LIVE'), 'el gimnasio no arranca'); print('gimnasio en vivo:', J(pg, 'LIVE && LIVE.title'), J(pg, 'LIVE && LIVE.ex.length'), 'ejercicios')
        J(pg, "(() => { LIVE = null; livePut(); closeModal(true); render(); })()"); pg.wait_for_timeout(200)
    pg.screenshot(path=str(SH / 'hoy.png'), full_page=True)
    # 2 · botón +
    ok(pg.locator('.fab').is_visible(), 'el botón + no se ve en escritorio')
    pg.click('.fab'); pg.wait_for_timeout(250); print('botón +:', [x.split('\n')[0] for x in pg.locator('.v4q .qk-b').all_inner_texts()]); pg.screenshot(path=str(SH / 'mas.png'))
    pg.click('.v4q [data-act=qk-weight]'); pg.wait_for_timeout(250); pg.fill('#wq-v', '80,4'); pg.click('[data-act=wq-save]'); pg.wait_for_timeout(300); ok(J(pg, f"S.body['{T}'].w") == 80.4, 'el peso no se guarda')
    pg.click('.fab'); pg.wait_for_timeout(200); pg.click('.v4q [data-act=v4-go][data-k="hab"]'); pg.wait_for_timeout(400); ok(pg.locator('.v4-b[data-k="hab"] .v4-x .hb').count() == 1, '«Hábitos» no abre su bloque'); pg.click('.v4-b[data-k="hab"] [data-act=hb-none]'); pg.wait_for_timeout(200); pg.click('.v4-b[data-k="hab"] .v4-xc [data-act=v4-exp]'); pg.wait_for_timeout(200)
    # 5 · apuntar de palabra, sin clave de IA
    pg.click('.v4-top [data-act=v4-say]'); pg.wait_for_timeout(250)
    pg.fill('#v4s-t', 'Me pesé, 81,3. He desayunado 80 g de avena y un plátano. Luego 2 vasos de agua y 40 minutos de rodillo'); pg.click('[data-act=v4s-go]'); pg.wait_for_timeout(400)
    R = J(pg, "JSON.stringify({w:V4S.res.w, wat:V4S.res.wat, ses:V4S.res.ses.map(s => [s.sp, s.min]), meals:V4S.res.meals.map(c => [c.m, c.rows.map(r => r.f && r.f.n + ' ' + r.g)])})"); print('sin IA:', R)
    r = json.loads(R); ok(r['w'] == 81.3 and r['wat'] == 500 and r['ses'] == [['bic', 40]] and r['meals'] and r['meals'][0][0] == 'des' and len(r['meals'][0][1]) == 2, 'el reconocimiento sin IA falla: ' + R)
    pg.screenshot(path=str(SH / 'voz-local.png'))
    d0 = J(pg, f"dayItems('{T}').filter(i => i.m === 'des').length"); pg.click('[data-act=v4s-apply]'); pg.wait_for_timeout(300)
    ok(J(pg, f"S.body['{T}'].w") == 81.3 and J(pg, f"dayItems('{T}').filter(i => i.m === 'des').length") == d0 + 2 and J(pg, f"S.workouts.some(w => w.date === '{T}' && w.sport === 'bic' && w.min === 40)"), 'apuntar de palabra no guarda todo')
    ok(len(REQS) == 0, 'sin clave no debe llamar a la IA')
    # 5 · con IA y foto
    J(pg, "localStorage.setItem('pulso.ai' + NS, JSON.stringify({key:'sk-ant-prueba-1234567890'}))")
    pg.click('.fab'); pg.wait_for_timeout(200); pg.click('.v4q [data-act=v4-say]'); pg.wait_for_timeout(250)
    pg.set_input_files('#v4s-ph input[type=file]', str(SH / 'plato.png')); pg.wait_for_timeout(400); ok(J(pg, '!!V4S.img'), 'la foto no se carga')
    pg.fill('#v4s-t', 'merendé esto y nadé 35 minutos'); pg.click('[data-act=v4s-go]'); pg.wait_for_timeout(600)
    q = REQS[-1]; img = any(c.get('type') == 'image' for c in q['messages'][0]['content']); sysm = q['system'] if isinstance(q['system'], str) else ' '.join(x['text'] for x in q['system'])
    print('con IA: herramienta', [t['name'] for t in q['tools']], '· foto', img, '· skill', 'APUNTAR EL DÍA' in sysm, '· ENTREGA', 'apuntar_dia' in sysm, '· filas', pg.locator('.v4s-l').count(), '· no encontradas', pg.locator('.v4s-l.bad').count(), '·', pg.locator('#v4s-out .hint').first.inner_text()[:60])
    ok(img and 'APUNTAR EL DÍA' in sysm and pg.locator('.v4s-l').count() == 6 and pg.locator('.v4s-l.bad').count() == 1, 'la propuesta de la IA no se pinta bien')
    pg.screenshot(path=str(SH / 'voz-ia.png'))
    pg.fill('[data-ch=v4s-v][data-k="f0-0"]', '150'); pg.locator('[data-ch=v4s-v][data-k="f0-0"]').dispatch_event('change'); pg.wait_for_timeout(150)
    pg.locator('[data-ch=v4s-on][data-k="wat"]').uncheck(); pg.wait_for_timeout(150)
    wa = J(pg, f"S.days['{T}'].water"); m0 = J(pg, f"dayItems('{T}').filter(i => i.m === 'mer').length"); pg.click('[data-act=v4s-apply]'); pg.wait_for_timeout(300)
    print('aplicado: peso', J(pg, f"S.body['{T}'].w"), '· merienda +', J(pg, f"dayItems('{T}').filter(i => i.m === 'mer').length") - m0, '· plátano', J(pg, f"dayItems('{T}').filter(i => i.m === 'mer').map(i => i.g).includes(150)"), '· nado', J(pg, f"S.workouts.some(w => w.date === '{T}' && w.sport === 'nat' && w.min === 35)"), '· agua sin tocar', J(pg, f"S.days['{T}'].water") == wa)
    ok(J(pg, f"S.body['{T}'].w") == 80.9 and J(pg, f"dayItems('{T}').filter(i => i.m === 'mer').length") - m0 == 2 and J(pg, f"S.workouts.some(w => w.date === '{T}' && w.sport === 'nat' && w.min === 35)") and J(pg, f"S.days['{T}'].water") == wa, 'la propuesta de la IA no se aplica bien')
    ok(not J(pg, "JSON.stringify(S).includes('sk-ant')"), 'la clave se ha colado en los datos')
    # 4 · lenguaje llano
    for r in ['dieta', 'entreno', 'cuerpo', 'recuperacion', 'semana']:
        J(pg, f"location.hash = '#{r}'"); pg.wait_for_timeout(500); ok(pg.locator('.v4-plain p').count() == 1 and len(pg.locator('.v4-plain p').inner_text()) > 30, 'sin resumen en ' + r)
    J(pg, "location.hash = '#cuerpo'"); pg.wait_for_timeout(500)
    vis = J(pg, "[...document.querySelectorAll('#main > *')].filter(e => e.offsetParent !== null).map(e => e.className.split(' ')[0])"); print('cuerpo plegado, visible:', vis)
    ok(set(vis) <= {'icon-btn', 'ph', 'v4-plain', 'banner'}, 'el detalle no queda plegado')
    pg.screenshot(path=str(SH / 'cuerpo-plegado.png'))
    pg.click('[data-act=v4-det]'); pg.wait_for_timeout(600); cw = J(pg, "[...document.querySelectorAll('#main .chart')].map(e => Math.round(e.getBoundingClientRect().width))"); print('cuerpo abierto, gráficas:', cw[:6])
    ok(cw and min(cw) > 150, 'las gráficas no se dibujan al abrir el detalle')
    J(pg, "location.hash = '#ajustes'"); pg.wait_for_timeout(500); ok(pg.locator('.v4-set').count() == 1, 'sin tarjeta de la v4 en Ajustes'); pg.locator('[data-ch=v4-simple]').uncheck(); pg.wait_for_timeout(300)
    J(pg, "location.hash = '#semana'"); pg.wait_for_timeout(500); ok(pg.locator('.v4-plain.fold').count() == 0 and not pg.locator('[data-act=v4-det]').count() and J(pg, 'S.profile.v4.simple') is False, 'el modo sencillo no se apaga')
    J(pg, "(() => { S.profile.v4.simple = true; save(); location.hash = '#resumen'; })()"); pg.wait_for_timeout(600); ok(pg.locator('h1').first.inner_text() == 'Resumen' and pg.locator('.v4-back').count() == 1 and pg.locator('#ch-w svg').count() == 1, 'el resumen con gráficas no abre')
    # 6 · calendario
    J(pg, "location.hash = '#inicio'"); pg.wait_for_timeout(400); pg.click('.v4-foot [data-act=v4-ics]'); pg.wait_for_timeout(300)
    pg.click('[data-act=v4i-w][data-v="esta"]'); pg.locator('[data-ch=v4i-k][data-k="peso"]').check(); pg.wait_for_timeout(200)
    ics = J(pg, "v4IcsFile()"); print('calendario:', pg.locator('.v4i .hint').inner_text()[:70], '|', ics and ics['name'])
    if ok(bool(ics), 'no genera el calendario'):
        tx = ics['text']; lines = tx.split('\r\n'); ev = tx.count('BEGIN:VEVENT'); uids = [l for l in lines if l.startswith('UID:')]
        ok(tx.startswith('BEGIN:VCALENDAR\r\nVERSION:2.0') and tx.endswith('END:VCALENDAR\r\n') and '\n' not in tx.replace('\r\n', ''), 'cabecera o saltos de línea del .ics')
        ok(ev == ics['n'] == tx.count('END:VEVENT') == tx.count('BEGIN:VALARM') and len(set(uids)) == ev and 'TRIGGER:-PT10M' in tx, 'eventos, UID o avisos del .ics')
        ok(max(len(l.encode()) for l in lines) <= 75, 'líneas de más de 75 octetos')
        ok(all(len(l) == 23 for l in lines if l.startswith('DTSTART:')) and 'SUMMARY:Pesarme' in tx, 'fechas del .ics')
        un = tx.replace('\r\n ', ''); print(' ', ev, 'eventos ·', [l[8:60] for l in un.split('\r\n') if l.startswith('SUMMARY:')][:5]); (SH / 'semana.ics').write_text(tx)
    with pg.expect_download() as dl: pg.click('[data-act=v4i-dl]')
    ok(dl.value.suggested_filename.endswith('.ics'), 'no descarga el .ics'); pg.screenshot(path=str(SH / 'calendario.png')); pg.click('.modal [data-act=close-modal]')
    # 7 · cierre de semana
    pg.click('.v4-foot [data-act=v4-close]'); pg.wait_for_timeout(400); D = J(pg, "JSON.stringify({ws:V4C.ws, nx:V4C.nx, ch:V4C.ch.map(c => c.k), notes:V4C.notes.length, ok:V4C.pts.ok.length, fix:V4C.pts.fix.length})"); print('cierre:', D, '· días', pg.locator('.v4c-d').count()); d = json.loads(D)
    ok(pg.locator('.v4c-s').count() == 4 and pg.locator('.v4c-d').count() == 7, 'el cierre no pinta sus cuatro partes'); pg.screenshot(path=str(SH / 'cierre.png'))
    mn0 = J(pg, f"Array.from({{length:7}}, (_, i) => mnItems(addD('{d['nx']}', i)).length).filter(Boolean).length")
    pg.click('[data-act=v4c-ok]'); pg.wait_for_timeout(700)
    mn1 = J(pg, f"Array.from({{length:7}}, (_, i) => mnItems(addD('{d['nx']}', i)).length).filter(Boolean).length"); print('aceptado: menú', mn0, '→', mn1, 'días · cerrada', J(pg, f"!!S.profile.v4.close['{d['ws']}']"), '· modo', J(pg, 'S.profile.mode'))
    ok(J(pg, f"!!S.profile.v4.close['{d['ws']}']") and ('menu' not in d['ch'] or mn1 == 7) and pg.locator('.v4c-end').count() == 1, 'aceptar el cierre no aplica los cambios')
    pg.click('.modal [data-act=v4-ics]'); pg.wait_for_timeout(300); ok(J(pg, "V4I.w") == 'prox' and J(pg, 'V4I.n') > 0, 'el calendario de la semana siguiente sale vacío'); print('semana siguiente al calendario:', J(pg, 'V4I.n'), 'eventos'); pg.click('.modal [data-act=close-modal]')
    # tratamiento: medicación y síntomas en la línea de tiempo
    J(pg, "(() => { S.profile.care = Object.assign(CARE(), {on:true, meds:[{id:'m1', n:'Medicamento de prueba', k:'oral', every:1, hour:'09:00'}]}); save(); location.hash = '#inicio'; render(); })()"); pg.wait_for_timeout(400)
    ok(pg.locator('.v4-b[data-k="med"]').count() == 1 and pg.locator('.v4-b[data-k="sx"]').count() == 1, 'sin bloques de tratamiento'); pg.click('.v4-b[data-k="med"] [data-act=dose]'); pg.wait_for_timeout(250); ok(J(pg, f"!!(S.check['{T}'].dose || {{}}).m1"), 'la dosis no se marca')
    pg.click('.v4-b[data-k="sx"] [data-act=v4-exp]'); pg.wait_for_timeout(250); pg.locator('.v4-b[data-k="sx"] [data-act=sx]').first.click(); pg.wait_for_timeout(200); ok(J(pg, f"Object.keys(S.check['{T}'].sx || {{}}).length") == 1, 'el síntoma no se apunta')
    J(pg, "(() => { S.profile.care.on = false; V4.exp = null; save(); render(); })()")
    # programa de hipertrofia sin entrenador (el gimnasio sale del programa, no del plan)
    J(pg, "(() => { const t = todayISO(); S.plan = S.plan.filter(p => p.sport !== 'fue'); S.workouts = S.workouts.filter(w => !(w.date === t && w.sport === 'fue')); S.profile.sports = ['car', 'nat', 'fue']; S.profile.tp = false; S.profile.gymGoal = 'hip'; S.profile.hyp = Object.assign(hyDef(), {split:'ulu', days:3, from:{[weekStart(t)]:wday(t)}}); save(); location.hash = '#inicio'; render(); })()"); pg.wait_for_timeout(500)
    g = pg.locator('.v4-b[data-k="g-0"]'); print('programa propio:', g.inner_text().replace('\n', ' ')[:110] if g.count() else 'SIN BLOQUE', '|', pg.locator('.v4-say').inner_text()[-60:])
    if ok(g.count() == 1, 'el gimnasio del programa no sale en Hoy'):
        g.locator('[data-act=live-start]').click(); pg.wait_for_timeout(400); ok(J(pg, '!!LIVE && LIVE.ex.length >= 5'), 'la sesión del programa no arranca'); J(pg, "(() => { LIVE = null; livePut(); closeModal(true); render(); })()")
        J(pg, "v4IcsOpen('prox')"); pg.wait_for_timeout(200); ok('Gimnasio: ' in J(pg, 'v4IcsFile().text'), 'el gimnasio del programa no va al calendario'); pg.click('.modal [data-act=close-modal]')
        J(pg, "location.hash = '#entreno'"); pg.wait_for_timeout(500); print('entreno en claro:', pg.locator('.v4-plain p').inner_text()[:160]); J(pg, "location.hash = '#inicio'"); pg.wait_for_timeout(300)
    # perfil vacío
    J(pg, "(() => { clearData(true); save(); location.hash = '#inicio'; render(); })()"); pg.wait_for_timeout(500); print('vacío:', pg.locator('.v4-say').inner_text()[:80], '· bloques', pg.locator('.v4-tl .v4-b').count())
    for r in ['dieta', 'entreno', 'cuerpo', 'recuperacion', 'semana', 'ajustes', 'resumen', 'inicio']: J(pg, f"location.hash = '#{r}'"); pg.wait_for_timeout(350)
    pg.click('.v4-foot [data-act=v4-close]'); pg.wait_for_timeout(300); pg.click('.modal [data-act=close-modal]'); pg.click('.v4-foot [data-act=v4-ics]'); pg.wait_for_timeout(300); pg.click('.modal [data-act=close-modal]')
    ctx.close()
    # móvil
    ctx, pg = page({'width': 390, 'height': 844}, True); pg.goto(U + '/v4/'); pg.wait_for_timeout(1100)
    ov = J(pg, 'document.scrollingElement.scrollWidth - innerWidth'); print('móvil: desborde', ov, '· + visible', pg.locator('.fab').is_visible()); ok(ov <= 1 and pg.locator('.fab').is_visible(), 'el móvil desborda o no tiene +')
    pg.screenshot(path=str(SH / 'm-hoy.png')); pg.click('.fab'); pg.wait_for_timeout(300); pg.screenshot(path=str(SH / 'm-mas.png')); pg.click('.v4q [data-act=v4-meal]'); pg.wait_for_timeout(300); pg.screenshot(path=str(SH / 'm-comida.png')); pg.click('.modal [data-act=close-modal]')
    pg.click('.v4-foot [data-act=v4-close]'); pg.wait_for_timeout(300); ok(J(pg, "document.querySelector('.modal').scrollWidth <= innerWidth + 1"), 'el cierre desborda en móvil'); pg.screenshot(path=str(SH / 'm-cierre.png')); pg.click('.modal [data-act=close-modal]')
    for r in ['cuerpo', 'semana', 'dieta']: J(pg, f"location.hash = '#{r}'"); pg.wait_for_timeout(450); ok(J(pg, 'document.scrollingElement.scrollWidth - innerWidth') <= 1, 'desborde en ' + r)
    pg.screenshot(path=str(SH / 'm-dieta.png')); ctx.close(); b.close()
print('fallos:', bad); print('errores:', errs)
