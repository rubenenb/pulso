# Pulso IA (v2) con la API simulada: ajustes, gimnasio, nutrición, menú, registro, cuadrar el día, sesión en vivo y chat
import json, threading, http.server, socketserver, functools, datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = 8791
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(Path('web').resolve()))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(Path('web').resolve()))); threading.Thread(target=srv.serve_forever, daemon=True).start()
today = dt.date.today(); mon = today - dt.timedelta(days=today.weekday())
D = lambda i: (mon + dt.timedelta(days=i)).isoformat()
CANNED = {
 'programa_gimnasio': {'nombre': 'Pretemporada · Torso/Pierna ×2', 'split': 'Torso / Pierna ×2', 'por_que': 'Pretemporada: **foco gimnasio**, frecuencia 2 y pierna dos veces.', 'ajustar_trainingpeaks': False, 'foco': 'gym',
   'sesiones': [{'nombre': 'Torso A', 'dia': 'lun', 'ejercicios': [{'n': 'Press banca', 'series': 4, 'reps': '6-8', 'rir': 2, 'descanso': 150, 'nota': 'Pausa 1 s'}, {'n': 'Dominadas', 'series': 4, 'reps': '6-10', 'rir': 2, 'descanso': 150}, {'n': 'Curl inclinado', 'series': 3, 'reps': '10-15', 'rir': 1, 'descanso': 75}]},
                {'nombre': 'Pierna A', 'dia': 'mar', 'ejercicios': [{'n': 'Sentadilla', 'series': 4, 'reps': '6-8', 'rir': 2, 'descanso': 180}, {'n': 'Curl femoral sentado', 'series': 3, 'reps': '10-12', 'rir': 1, 'descanso': 90}]},
                {'nombre': 'Torso B', 'dia': 'jue', 'ejercicios': [{'n': 'Press inclinado mancuernas', 'series': 4, 'reps': '8-12', 'rir': 2, 'descanso': 120}, {'n': 'Remo pecho apoyado', 'series': 4, 'reps': '8-12', 'rir': 2, 'descanso': 120}]},
                {'nombre': 'Pierna B', 'dia': 'vie', 'ejercicios': [{'n': 'Peso muerto rumano', 'series': 3, 'reps': '8-10', 'rir': 2, 'descanso': 150}, {'n': 'Hip thrust', 'series': 3, 'reps': '8-12', 'rir': 1, 'descanso': 120}]}],
   'volumen': [{'musculo': 'Pecho', 'series': 14}], 'notas': ['Sube 2,5 kg al llegar al tope']},
 'revision_gimnasio': {'resumen': 'Buena semana: subes en press y sentadilla.', 'decisiones': [{'ejercicio': 'Press banca', 'decision': 'subir', 'kg': 87.5, 'reps': '6-8', 'motivo': 'Hiciste 4×8 a 85'}, {'ejercicio': 'Sentadilla', 'decision': 'repetir', 'kg': 100, 'motivo': 'Busca una rep más'}], 'avisos': ['Duerme más de 7 h']},
 'ajuste_nutricional': {'decision': 'bajar', 'kcal_cambio': -150, 'ritmo_real': '−0,4 kg/sem frente a −0,8', 'adherencia': '6 de 7 días dentro de ±10 %', 'medidas': 'Cintura −0,5 cm en 4 semanas', 'motivo': 'Vas más lento de lo previsto con buena adherencia.', 'en_las_comidas': ['Media ración menos de arroz en la cena de días suaves'], 'revisar_en_dias': 7, 'rehacer_menu': False},
 'menu_semana': {'notas': ['Pescado en 3 cenas'], 'batch': 'Domingo: pollo y arroz', 'dias': [{'fecha': D(i), 'comidas': {'des': [{'food': 'copos de avena'}, {'food': 'platano'}, {'food': 'proteina whey aislado', 'g': 30}], 'alm': [{'food': 'arroz basmati cocido'}, {'food': 'pollo pechuga plancha'}, {'food': 'aceite de oliva virgen extra', 'g': 10}], 'cen': [{'food': 'merluza plancha'}, {'food': 'patata cocida'}]}} for i in range(7)]},
 'registrar_comida': {'comida': 'alm', 'items': [{'food': 'arepa', 'g': 100, 'confianza': 'media'}, {'food': 'pollo pechuga plancha', 'g': 120}, {'food': 'aguacate', 'g': 50, 'confianza': 'baja'}], 'nota': 'Arepa mediana con pollo y aguacate.'},
 'ajustar_dia': {'fecha': today.isoformat(), 'comido': [{'comida': 'alm', 'food': 'pan blanco barra', 'g': 120}], 'resto': {'cen': [{'food': 'merluza plancha'}, {'food': 'brocoli cocido'}]}, 'mensaje': 'Cena ligera y alta en proteína.'},
 'ajustar_sesion': {'mensaje': 'Con 30 min, quito aislamiento.', 'cambios': [{'accion': 'quitar', 'ejercicio': 'Curl inclinado', 'motivo': 'Falta tiempo'}, {'accion': 'series', 'ejercicio': 'Dominadas', 'series': 3, 'motivo': 'Una serie menos'}]}
}
REQS = []
def api(route):
    req = route.request; body = json.loads(req.post_data or '{}'); REQS.append({'h': req.headers, 'b': body})
    if (body.get('tool_choice') or {}).get('type') in ('tool', 'any'): errs.append('tool_choice forzado (los modelos 5.5 lo rechazan)')
    ts = body.get('tools') or []; tc = ts[0]['name'] if len(ts) == 1 else None
    if tc:
        inp = dict(CANNED[tc])
        # como hace el modelo real sin herramienta forzada: listas anidadas como texto JSON y números como texto
        for k in ('sesiones', 'dias', 'decisiones', 'items'):
            if k in inp: inp[k] = json.dumps(inp[k], ensure_ascii=False)
        if 'kcal_cambio' in inp: inp['kcal_cambio'] = str(inp['kcal_cambio'])
        content = [{'type': 'thinking', 'thinking': '', 'signature': 'x'}, {'type': 'tool_use', 'id': 'tu_' + tc, 'name': tc, 'input': inp}]
    elif body.get('tools'):
        msgs = body['messages']
        if len(msgs) == 1: content = [{'type': 'text', 'text': 'Vas algo lento. **Te propongo bajar 150 kcal**:'}, {'type': 'tool_use', 'id': 'tu_chat1', 'name': 'ajuste_nutricional', 'input': CANNED['ajuste_nutricional']}]
        else: content = [{'type': 'text', 'text': 'Perfecto, lo vemos en 7 días.'}]
    else: content = [{'type': 'text', 'text': 'OK'}]
    route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'id': 'm', 'type': 'message', 'role': 'assistant', 'content': content, 'stop_reason': 'tool_use' if any(c['type'] == 'tool_use' for c in content) else 'end_turn', 'usage': {'input_tokens': 1200, 'output_tokens': 300}}))
errs = []; SH = 'shots27'; Path(SH).mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    ctx.route('https://api.anthropic.com/**', api)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e) + ' @ ' + (e.stack or '')[:300])); pg.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and errs.append(m.text))
    pg.goto(f'http://127.0.0.1:{PORT}/#ajustes'); pg.wait_for_timeout(800)
    print('v1: botón IA', pg.locator('.ai-fab').count(), '| tarjeta IA', pg.locator('.ai-set').count())
    pg.goto(f'http://127.0.0.1:{PORT}/v2/#ajustes'); pg.wait_for_timeout(900)
    print('v2: título', pg.title(), '| botón IA', pg.locator('.ai-fab').count(), '| tarjeta IA', pg.locator('.ai-set').count())
    # sin clave: avisa
    pg.click('.ai-fab'); pg.wait_for_timeout(200); pg.fill('#ai-c-txt', 'hola'); pg.click('[data-act=ai-c-send]'); pg.wait_for_timeout(300); print('sin clave:', pg.locator('.ai-err').inner_text()[:90].replace('\n', ' ')); pg.click('.modal [data-act=close-modal]')
    pg.fill('#ai-key', 'sk-ant-prueba-123456789'); pg.click('[data-act=ai-key-save]'); pg.wait_for_timeout(300)
    print('clave guardada:', pg.locator('.ai-set .h2r').inner_text(), '| en S?', pg.evaluate("JSON.stringify(S).includes('sk-ant')"), '| export?', pg.evaluate("localStorage.getItem('pulso.ai').length > 10"))
    pg.click('[data-act=ai-key-test]'); pg.wait_for_timeout(500); print('probar:', pg.locator('.toast').inner_text() if pg.locator('.toast').count() else '?', '| cabeceras:', REQS[-1]['h'].get('anthropic-dangerous-direct-browser-access'), REQS[-1]['h'].get('x-api-key', '')[:10], REQS[-1]['b']['model'])
    pg.fill('#ai-about', 'Trabajo de 8 a 17. No me gustan las ensaladas.'); pg.locator('#ai-about').dispatch_event('change'); pg.wait_for_timeout(100)
    pg.screenshot(path=f'{SH}/ajustes.png', full_page=False)
    # gimnasio: diseñar con IA (pretemporada, sin TrainingPeaks)
    pg.goto(f'http://127.0.0.1:{PORT}/v2/#entreno'); pg.wait_for_timeout(500); pg.click('.sp-tabs button[data-v=fue]'); pg.wait_for_timeout(300)
    pg.click('[data-act=ai-g-open]'); pg.wait_for_timeout(200); pg.fill('#ai-g-brief', 'Pretemporada, 4 días, foco gimnasio'); pg.uncheck('#ai-g-tp'); pg.select_option('#ai-g-days', '4'); pg.select_option('#ai-g-focus', 'gym')
    pg.click('[data-act=ai-g-go]'); pg.wait_for_timeout(600)
    print('gym: petición con contexto?', 'PERFIL' in REQS[-1]['b']['system'], '| sin TP en contexto:', 'NO quiere ajustar' in REQS[-1]['b']['system'], '| skill:', 'HIPERTROFIA' in REQS[-1]['b']['system'], '| sobre mí:', 'ensaladas' in REQS[-1]['b']['system'])
    print('gym propuesta:', pg.locator('.ai-res h3').inner_text(), pg.locator('.ai-ses').count(), 'sesiones'); pg.screenshot(path=f'{SH}/gym-propuesta.png')
    pg.click('[data-act=ai-g-apply]'); pg.wait_for_timeout(500)
    print('gym aplicado:', pg.locator('.hy h3').inner_text(), '|', pg.locator('.hy-sub').inner_text()[:60], '| días:', [x.split('\n')[0] for x in pg.locator('.hy-d.on .hy-dh').all_inner_texts()], '| tp', pg.evaluate('S.profile.hyp.tp'), pg.evaluate('S.profile.hyp.focus'))
    pg.click('[data-act=ai-r-open]'); pg.wait_for_timeout(600); print('revisión:', pg.locator('.ai-res tbody tr').count(), 'ejercicios'); pg.click('[data-act=ai-r-apply]'); pg.wait_for_timeout(400)
    print('cargas puestas:', pg.locator('.ai-note').count(), '| peso press banca en tabla:', pg.locator('.hy-s').first.locator('tbody tr').first.inner_text().split('\t')[-1])
    pg.screenshot(path=f'{SH}/gym.png', full_page=True)
    # sesión en vivo + ajuste con IA
    pg.locator('.hy-g [data-act=live-start]').first.click() if pg.locator('.hy-g [data-act=live-start]').count() else pg.evaluate("liveStart('h:' + weekStart(todayISO()) + ':0')")
    pg.wait_for_timeout(400); n0 = pg.locator('.lv-ex').count(); pg.click('[data-act=ai-l-open]'); pg.wait_for_timeout(200); pg.click('[data-act=ai-l-chip] >> nth=0'); pg.wait_for_timeout(600); pg.click('[data-act=ai-l-apply]'); pg.wait_for_timeout(400)
    print('vivo:', n0, '→', pg.locator('.lv-ex').count(), 'ejercicios'); pg.click('[data-act=live-discard]'); pg.wait_for_timeout(300)
    # nutrición
    pg.goto(f'http://127.0.0.1:{PORT}/v2/#cuerpo'); pg.wait_for_timeout(500); k0 = pg.evaluate('Math.round(targets(todayISO()).kcal)')
    pg.click('[data-act=ai-n-open]'); pg.wait_for_timeout(600); print('nutri:', pg.locator('.ai-dec').inner_text().replace('\n', ' ')); pg.screenshot(path=f'{SH}/nutri.png')
    pg.click('[data-act=ai-n-apply]'); pg.wait_for_timeout(400); print('kcal hoy:', k0, '→', pg.evaluate('Math.round(targets(todayISO()).kcal)'), '| nota:', pg.locator('.ai-note').inner_text()[:120].replace('\n', ' '))
    print('explicación kcal:', pg.evaluate("kcalInfo(targets(todayISO())).replace(/<[^>]+>/g,'').slice(0,90)"))
    # menú
    pg.goto(f'http://127.0.0.1:{PORT}/v2/#dieta'); pg.wait_for_timeout(500); pg.evaluate("UI.dietTab = 'menu'; render()"); pg.wait_for_timeout(300)
    pg.click('[data-act=ai-m-open]'); pg.wait_for_timeout(200); pg.uncheck('#ai-m-keep'); pg.click('[data-act=ai-m-go]'); pg.wait_for_timeout(600)
    print('menú: filas', pg.locator('.ai-mt tbody tr').count(), '| sin encontrar', pg.locator('.ai-mt .warn').count(), '| lista alimentos en contexto:', 'ALIMENTOS DE SU BASE' in REQS[-1]['b']['system'])
    pg.click('[data-act=ai-m-apply]'); pg.wait_for_timeout(500); print('menú puesto:', pg.evaluate(f"(S.menu['{D(2)}'] || {{items:[]}}).items.length"), 'alimentos el miércoles')
    # registro por texto
    pg.evaluate("UI.dietTab = 'diario'; render()"); pg.wait_for_timeout(200); n0 = pg.evaluate('dayItems(todayISO()).length')
    pg.click('[data-act=ai-f-open]'); pg.wait_for_timeout(200); pg.fill('#ai-f-txt', 'arepa con pollo y aguacate'); pg.click('[data-act=ai-f-go]'); pg.wait_for_timeout(600)
    print('registro:', [x.replace('\n', ' ').replace('\t', ' | ') for x in pg.locator('.ai-res tbody tr').all_inner_texts()], pg.locator('#ai-tot').inner_text())
    pg.locator('.ai-g').first.fill('90'); pg.locator('.ai-g').first.dispatch_event('input'); pg.wait_for_timeout(100)
    pg.click('[data-act=ai-f-apply]'); pg.wait_for_timeout(400); print('diario:', n0, '→', pg.evaluate('dayItems(todayISO()).length'))
    # cuadrar el día
    pg.click('[data-act=ai-d-open]'); pg.wait_for_timeout(200); pg.fill('#ai-d-txt', 'He comido un bocadillo fuera'); pg.click('[data-act=ai-d-go]'); pg.wait_for_timeout(600); pg.click('[data-act=ai-d-apply]'); pg.wait_for_timeout(400)
    print('día cuadrado: cena del menú =', pg.evaluate("mnItems(todayISO()).filter(i => i.m === 'cen').map(i => FOOD_MAP.get(i.f).n)"))
    # chat con herramienta
    pg.click('.ai-fab'); pg.wait_for_timeout(200); pg.click('[data-act=ai-c-chip] >> nth=2'); pg.wait_for_timeout(700)
    print('chat:', pg.locator('.ai-a').first.inner_text()[:60], '| tarjeta:', pg.locator('.ai-tool').count(), '| caché:', REQS[-1]['b']['system'][0].get('cache_control') if isinstance(REQS[-1]['b']['system'], list) else 'no')
    pg.screenshot(path=f'{SH}/chat.png')
    pg.click('[data-act=ai-c-tool]'); pg.wait_for_timeout(300); pg.click('[data-act=ai-n-apply]'); pg.wait_for_timeout(400)
    pg.click('.ai-fab'); pg.wait_for_timeout(200); pg.fill('#ai-c-txt', 'gracias'); pg.keyboard.press('Enter'); pg.wait_for_timeout(600)
    last = REQS[-1]['b']['messages']; print('tool_result enviado:', [c.get('content') for c in last[-1]['content'] if c.get('type') == 'tool_result'], '| respuesta:', pg.locator('.ai-a').last.inner_text())
    print('uso del mes:', pg.evaluate("JSON.stringify(aiCfg().usage)"))
    # móvil
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); ctx2.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}"); ctx2.route('https://api.anthropic.com/**', api)
    m = ctx2.new_page(); m.on('pageerror', lambda e: errs.append(str(e))); m.goto(f'http://127.0.0.1:{PORT}/v2/#dieta'); m.wait_for_timeout(800); m.screenshot(path=f'{SH}/m-dieta.png')
    m.click('.ai-fab'); m.wait_for_timeout(300); m.screenshot(path=f'{SH}/m-chat.png')
    b.close()
srv.shutdown()
print('errores:', errs)
