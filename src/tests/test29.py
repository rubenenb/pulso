# Pulso IA: especialistas por perfil (triatleta / perder grasa con tratamiento) y plan de carrera y natación con la API simulada
import json, threading, http.server, socketserver, functools, datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = 8794
ROOT = next(p for p in [Path('web'), Path(__file__).resolve().parents[2]] if (p / 'v2' / 'index.html').exists())
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(ROOT.resolve()))); threading.Thread(target=srv.serve_forever, daemon=True).start()
CANNED = {
 'programa_gimnasio': {'nombre': 'Cuerpo completo ×3', 'por_que': 'Fuerza para perder grasa.', 'sesiones': [{'nombre': 'Sesión A', 'dia': 'lun', 'ejercicios': [{'n': 'Prensa', 'series': 3, 'reps': '10-12', 'rir': 3, 'descanso': 90}]}]},
 'ajuste_nutricional': {'decision': 'mantener', 'kcal_cambio': 0, 'motivo': 'Vas bien.', 'revisar_en_dias': 7},
 'plan_cardio': {'nombre': 'Empezar a correr', 'por_que': 'Caminar-correr 3 días.', 'semanas': [
    {'semana': 1, 'enfoque': 'Adaptación', 'sesiones': [{'dia': d, 'titulo': 'Caminar-correr', 'min': 30, 'km': 3, 'desc': '6 × (1 min trote + 2 min caminando), RPE 3–4'} for d in ['mar', 'jue', 'sab']]},
    {'semana': 2, 'enfoque': 'Más trote', 'sesiones': [{'dia': d, 'titulo': 'Caminar-correr', 'min': 32, 'desc': '6 × (2 min trote + 2 min caminando)'} for d in ['mar', 'jue', 'sab']]}]}
}
REQS = []
def api(route):
    body = json.loads(route.request.post_data or '{}'); REQS.append(body)
    ts = body.get('tools') or []
    if len(ts) == 1: content = [{'type': 'tool_use', 'id': 'tu1', 'name': ts[0]['name'], 'input': CANNED.get(ts[0]['name'], {})}]
    else: content = [{'type': 'text', 'text': 'OK'}]
    route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'id': 'm', 'type': 'message', 'role': 'assistant', 'content': content, 'stop_reason': 'end_turn', 'usage': {'input_tokens': 10, 'output_tokens': 10}}))
sysof = lambda: REQS[-1]['system'] if isinstance(REQS[-1]['system'], str) else REQS[-1]['system'][0]['text']
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1');localStorage.setItem('pulso.ai', JSON.stringify({key:'sk-ant-prueba'}))}catch(e){}")
    ctx.route('https://api.anthropic.com/**', api)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and errs.append(m.text))
    pg.goto(f'http://127.0.0.1:{PORT}/v2/#entreno'); pg.wait_for_timeout(900)
    # 1 · perfil de triatleta
    print('triatleta:', pg.evaluate("[aiSpec('gym'), aiSpec('nutri'), aiCardioOn('car')]"))
    pg.evaluate("aiGymOpen()"); pg.wait_for_timeout(150); print('  ventana gym:', pg.locator('.ai-who').inner_text().replace('\n', ' '))
    pg.click('[data-act=ai-g-go]'); pg.wait_for_timeout(500); s = sysof(); print('  skill gym:', 'HIPERTROFIA Y TRIATLÓN' in s, '| común:', 'DISEÑO DEL PROGRAMA' in s, '| ejercicios:', '{EXS}' not in s)
    pg.click('.modal [data-act=close-modal]'); pg.wait_for_timeout(100)
    pg.evaluate("aiNutriOpen()"); pg.wait_for_timeout(500); print('  skill nutri:', 'RECOMPOSICIÓN' in sysof(), '| ventana:', pg.locator('.ai-who').inner_text().replace('\n', ' ')); pg.click('.modal [data-act=close-modal]')
    pg.click('.sp-tabs button[data-v=car]'); pg.wait_for_timeout(300); print('  carrera sin plan IA (tiene TrainingPeaks):', pg.locator('[data-act=ai-cd-open]').count() == 0)
    # 2 · perfil que no es triatleta, sin TrainingPeaks, con tratamiento
    pg.evaluate("S.profile.sports = ['car','nat','fue']; S.profile.tp = false; S.profile.goals = ['perder','tono']; S.profile.care = Object.assign(S.profile.care || {}, {on:true}); save(); render()"); pg.wait_for_timeout(300)
    print('perder grasa + tratamiento:', pg.evaluate("[aiSpec('gym'), aiSpec('nutri'), aiCardioOn('car'), aiCardioOn('nat')]"))
    pg.evaluate("aiGymOpen()"); pg.wait_for_timeout(150); print('  TrainingPeaks oculto:', pg.locator('#ai-g-tp').is_hidden(), '|', pg.locator('.ai-who').inner_text().replace('\n', ' '))
    pg.click('[data-act=ai-g-go]'); pg.wait_for_timeout(500); s = sysof(); print('  skill gym:', 'FUERZA PARA PERDER GRASA' in s, '| sin la de triatlón:', 'HIPERTROFIA Y TRIATLÓN' not in s, '| tratamiento en contexto:', 'TRATAMIENTO MÉDICO EN CURSO' in s)
    pg.click('.modal [data-act=close-modal]'); pg.wait_for_timeout(100)
    pg.evaluate("aiNutriOpen()"); pg.wait_for_timeout(500); print('  skill nutri:', 'PÉRDIDA DE GRASA (adaptada' in sysof()); pg.click('.modal [data-act=close-modal]')
    # plan de carrera
    pg.evaluate("location.hash = '#entreno'"); pg.wait_for_timeout(300); pg.click('.sp-tabs button[data-v=car]'); pg.wait_for_timeout(300)
    print('  tarjeta carrera:', pg.locator('.ai-note').first.inner_text().replace('\n', ' ')[:110])
    pg.click('[data-act=ai-cd-open]'); pg.wait_for_timeout(200); pg.fill('#ai-cd-brief', 'Nunca he corrido'); pg.select_option('#ai-cd-start', '1'); pg.click('[data-act=ai-cd-go]'); pg.wait_for_timeout(600)
    s = sysof(); print('  skill carrera:', 'ENTRENADOR DE CARRERA' in s, '| común cardio:', 'PLAN DE CARDIO' in s, '| historial:', 'HISTORIAL DE CARRERA' in s, '| propuesta:', pg.locator('.ai-res h3').inner_text(), pg.locator('.ai-ses').count(), 'semanas')
    pg.screenshot(path='/tmp/plan-carrera.png')
    n0 = pg.evaluate("S.plan.filter(p => p.src === 'ai').length"); pg.click('[data-act=ai-cd-apply]'); pg.wait_for_timeout(400)
    print('  puestas en el calendario:', pg.evaluate("S.plan.filter(p => p.src === 'ai').length") - n0, '|', pg.evaluate("JSON.stringify(S.plan.filter(p => p.src === 'ai').slice(0, 1))")[:200])
    print('  tarjeta tras aplicar:', pg.locator('.ai-note').first.inner_text().replace('\n', ' ')[:120])
    pg.click('[data-act=ai-cd-open]'); pg.wait_for_timeout(200); pg.select_option('#ai-cd-start', '1'); pg.click('[data-act=ai-cd-go]'); pg.wait_for_timeout(500); pg.click('[data-act=ai-cd-apply]'); pg.wait_for_timeout(300)
    print('  rehacer no duplica:', pg.evaluate("S.plan.filter(p => p.src === 'ai').length"))
    # natación
    pg.click('.sp-tabs button[data-v=nat]'); pg.wait_for_timeout(300); pg.click('[data-act=ai-cd-open]'); pg.wait_for_timeout(200); pg.click('[data-act=ai-cd-go]'); pg.wait_for_timeout(500)
    print('  skill natación:', 'ENTRENADORA DE NATACIÓN' in sysof(), '|', pg.locator('.ai-who').inner_text().replace('\n', ' ')); pg.click('.modal [data-act=close-modal]')
    # 3 · elegir especialista a mano en Ajustes
    pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(400)
    print('ajustes:', pg.locator('#ai-spec-gym option').all_inner_texts(), '|', pg.locator('#ai-spec-nutri option').first.inner_text())
    pg.select_option('#ai-spec-nutri', 'nutriRecomp'); pg.wait_for_timeout(200); print('  forzado:', pg.evaluate("aiSpec('nutri')"))
    pg.select_option('#ai-spec-nutri', ''); pg.wait_for_timeout(200); print('  automático otra vez:', pg.evaluate("aiSpec('nutri')"))
    # 4 · chat con los especialistas de este perfil
    pg.click('.ai-fab'); pg.wait_for_timeout(200); pg.fill('#ai-c-txt', 'hazme un plan para correr'); pg.click('[data-act=ai-c-send]'); pg.wait_for_timeout(500)
    s = sysof(); print('chat:', 'Especialistas de este perfil' in s, '| carrera:', 'ENTRENADOR DE CARRERA' in s, '| natación:', 'ENTRENADORA DE NATACIÓN' in s, '| herramienta plan:', any(t['name'] == 'plan_cardio' for t in REQS[-1]['tools']), '| sin skill de triatlón:', 'HIPERTROFIA Y TRIATLÓN' not in s)
    print('forzado:', any((r.get('tool_choice') or {}).get('type') in ('tool', 'any') for r in REQS))
    b.close()
srv.shutdown(); print('errores:', errs)
