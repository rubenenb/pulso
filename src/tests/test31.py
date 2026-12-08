# Pulso Lab (v3): equipo de agentes con la API simulada (director, especialistas, auditores, correcciones y dictamen)
import json, re, threading, http.server, socketserver, functools
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = 8796
ROOT = next(p for p in [Path('web'), Path(__file__).resolve().parents[2]] if (p / 'v3' / 'index.html').exists())
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(ROOT.resolve()))); threading.Thread(target=srv.serve_forever, daemon=True).start()
REQS = []; N = {'429': 0, 'txt': 0}; FLAGS = {'slow': 0}
def rep(who): return {'diagnostico': f'Diagnóstico de {who} con **cifras** del contexto.', 'recomendaciones': json.dumps([{'que': f'Recomendación 1 de {who}', 'por_que': 'Porque sí', 'prioridad': 'alta'}, {'que': 'Recomendación 2', 'prioridad': 'media'}], ensure_ascii=False), 'riesgos': ['Riesgo A'], 'faltan': ['Dato X'], 'para_otros': ['Pide Y a nutrición'], 'confianza': 'media'}
def api(route):
    body = json.loads(route.request.post_data or '{}'); REQS.append(body); sysb = body.get('system')
    if not isinstance(sysb, list) or len(sysb) < 2:   # llamadas de la v2 (p. ej. diseñar gimnasio)
        ts = body.get('tools') or []
        return route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'content': [{'type': 'text', 'text': 'OK'}], 'stop_reason': 'end_turn', 'usage': {}}))
    role = sysb[1]['text']; tool = re.search(r'herramienta «(\w+)»', role.split('ENTREGA:')[1]).group(1); ask = body['messages'][0]['content']; who = role.split('\n')[0]
    def ok(inp, extra=None): route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'content': (extra or [{'type': 'thinking', 'thinking': '', 'signature': 'x'}]) + ([{'type': 'tool_use', 'id': 'tu1', 'name': tool, 'input': inp}] if inp is not None else []), 'stop_reason': 'tool_use', 'usage': {'input_tokens': 600, 'output_tokens': 900, 'cache_read_input_tokens': 7000 if len(REQS) > 1 else 0, 'cache_creation_input_tokens': 0 if len(REQS) > 1 else 7000}}))
    if FLAGS['slow']: import time; time.sleep(0.6)
    if tool == 'convocar':
        fast = 'entre 2 y 3' in ask
        return ok({'objetivo': 'Plan de la semana coherente entre gimnasio, triatlón y dieta.', 'agentes': json.dumps([{'id': i, 'encargo': f'Encargo para {i}'} for i in (['hip', 'nut', 'inventado'] if fast else ['tri', 'hip', 'Nutricionista deportivo', 'gym', 'psi', 'rec', 'med'])], ensure_ascii=False), 'notas': 'Semana cargada.'})
    if tool == 'informe':
        if 'PSICÓLOGO' in who: return route.fulfill(status=500, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'error': {'message': 'fallo interno'}}))
        if 'RECUPERACIÓN' in who and N['429'] < 2: N['429'] += 1; return route.fulfill(status=429, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'error': {'message': 'rate limit'}}))
        if 'GIMNASIO' in who and N['txt'] == 0 and len(body['messages']) == 1: N['txt'] = 1; return ok(None, [{'type': 'text', 'text': 'Aquí va mi informe en texto…'}])
        r = rep(who.replace('ROL · ', '').title())
        if 'OBJECIONES DE LA AUDITORÍA' in ask: r['cambios'] = 'Bajo el déficit a 300 kcal; mantengo la proteína.'
        return ok(r)
    if tool == 'auditoria':
        if 'SEGURIDAD' in who: return ok({'veredicto': 'aprobado', 'resumen': 'Sin riesgos relevantes.', 'objeciones': [{'agente': 'tri', 'problema': 'Detalle menor', 'gravedad': 'baja'}]})
        return ok({'veredicto': 'con_cambios', 'resumen': 'Dos puntos a corregir.', 'objeciones': json.dumps([{'agente': 'nut', 'problema': 'Déficit de 700 kcal con semana cargada', 'gravedad': 'alta', 'correccion': 'Máximo 300–400'}, {'agente': 'Especialista en hipertrofia', 'problema': 'Volumen de pierna alto', 'gravedad': 'media', 'correccion': 'Bajar 2 series'}], ensure_ascii=False), 'contradicciones': [{'entre': 'hip y tri', 'tema': 'Pierna el día antes de las series', 'propuesta': 'Mover a jueves'}]})
    if tool == 'dictamen':
        return ok({'titular': 'Semana de carga con déficit suave y pierna el jueves', 'resumen': 'Se prioriza la **recuperación**.', 'decisiones': [{'area': 'Nutrición', 'decision': 'Déficit de 300 kcal', 'por_que': 'Semana cargada', 'responsable': 'nut'}, {'area': 'Gimnasio', 'decision': 'Pierna el jueves', 'responsable': 'hip'}],
                   'conflictos': [{'tema': 'Pierna antes de series', 'resolucion': 'Se mueve al jueves'}], 'semana': [{'dia': 'Lunes', 'plan': 'Torso A + natación'}, {'dia': 'Jueves', 'plan': 'Pierna'}], 'alertas': ['Si la VFC sigue baja 3 días, descarga.'], 'seguimiento': ['Peso diario', 'VFC'], 'revisar_en_dias': 7,
                   'encargos': [{'accion': 'gimnasio', 'instrucciones': 'Torso/Pierna 3 días, pierna el jueves, 60 min.'}, {'accion': 'calorias', 'instrucciones': 'Déficit máximo 300 kcal.'}, {'accion': 'carrera', 'instrucciones': 'No debería salir: tiene entrenador.'}, {'accion': 'menu', 'instrucciones': 'Más hidratos lunes y miércoles.'}]})
    ok({})
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1');localStorage.setItem('pulso.ai', JSON.stringify({key:'sk-ant-prueba', lab:{m:'claude-haiku-5-5', d:'claude-opus-5-5'}}))}catch(e){}")
    ctx.route('https://api.anthropic.com/**', api)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and not re.search('favicon|429|500', m.text) and errs.append(m.text))
    for v in ['', 'v2/']: pg.goto(f'http://127.0.0.1:{PORT}/{v}#equipo'); pg.wait_for_timeout(700); print(v or 'v1', '· página Equipo:', pg.locator('.lab-ask').count(), '| nav:', pg.locator('#nav a[href="#equipo"]').count())
    pg.goto(f'http://127.0.0.1:{PORT}/v3/#equipo'); pg.wait_for_timeout(900)
    print('v3:', pg.title(), '| nav Equipo:', pg.locator('#nav a[href="#equipo"]').count(), '| organigrama:', pg.locator('.lab-oc').count(), 'agentes,', pg.locator('.lab-oc.off').count(), 'no aplican | deptos:', pg.locator('.lab-dh').all_inner_texts())
    print('disciplinas:', [x.split('\n')[0] for x in pg.locator('.lab-org').nth(1).locator('.lab-oc').all_inner_texts()])
    pg.evaluate("LAB.fast = 0.001"); pg.click('[data-act=lab-pre][data-i="0"]'); pg.wait_for_timeout(100); pg.click('#lab-go')
    pg.wait_for_function("LAB.run && ['done','error','cancel'].includes(LAB.run.st)", timeout=30000); pg.wait_for_timeout(300)
    R = pg.evaluate("JSON.parse(JSON.stringify(LAB.run, (k, v) => k === 'sys' ? undefined : v))")
    print('estado:', R['st'], R.get('err'), '| convocados:', R['order'], '| estados:', {k: v['st'] for k, v in R['ag'].items()}, '| auditores:', {k: v['st'] for k, v in R['au'].items()})
    print('psi error:', R['ag']['psi'].get('err'), '| 429 reintentado:', N['429'], '| gym tras reintento:', R['ag']['gym']['st'], '| corregidos:', [k for k, v in R['ag'].items() if v['st'] == 'fixed'], '| cambios:', R['ag']['nut']['rep'].get('cambios'))
    print('recomendaciones como lista:', isinstance(R['ag']['hip']['rep']['recomendaciones'], list), '| encargos:', [e['accion'] for e in R['dict']['encargos']], '| coste:', R['cost'])
    lab = [r for r in REQS if isinstance(r.get('system'), list) and len(r['system']) == 2]
    print('llamadas:', len(lab), '| mismo contexto en caché:', len(set(r['system'][0]['text'] for r in lab)) == 1 and all(r['system'][0].get('cache_control') for r in lab), '| mismas herramientas:', len(set(json.dumps(r['tools']) for r in lab)) == 1, len(lab[0]['tools']), '| forzado:', any('tool_choice' in r for r in lab), '| modelos:', sorted(set(r['model'] for r in lab)))
    c0 = lab[0]['system'][0]['text']; print('contexto:', len(c0), 'caracteres |', [k for k in ['PERFIL', 'CARGA DE ENTRENO', 'SEMANA DE TRAININGPEAKS', 'SESIONES DE CARRERA', 'SESIONES DE BICI', 'PROGRAMA ACTUAL', 'SERIES POR MÚSCULO', 'RECUPERACIÓN', 'NUTRICIÓN'] if k in c0])
    print('rol hipertrofia lleva su skill:', 'HIPERTROFIA Y TRIATLÓN' in next(r for r in lab if 'ROL · ESPECIALISTA EN HIPERTROFIA' in r['system'][1]['text'])['system'][1]['text'], '| dictamen recibe auditorías:', 'AUDITORÍAS' in lab[-1]['messages'][0]['content'] and 'Tras' not in lab[-1]['messages'][0]['content'][:5], '| informe corregido en dictamen:', 'Recomendación 1' in lab[-1]['messages'][0]['content'])
    print('dictamen:', pg.locator('.lab-dict h3').inner_text(), '| decisiones:', pg.locator('.lab-t tbody tr').count(), '| alerta:', pg.locator('.lab-alert').count(), '| botones:', pg.locator('[data-act=lab-do]').count(), '|', pg.locator('.lab-foot').inner_text().replace('\n', ' ')[:90])
    pg.locator('.lab-ag-h').nth(1).click(); pg.wait_for_timeout(150); print('informe abierto:', pg.locator('.lab-ag.open .lab-rc li').count(), 'recomendaciones')
    pg.screenshot(path='/tmp/lab-d.png', full_page=True)
    pg.locator('[data-act=lab-do]').first.click(); pg.wait_for_timeout(300); print('encargo gimnasio → ventana:', pg.locator('.modal .ai-who').inner_text().replace('\n', ' ')[:60], '| instrucciones:', pg.locator('#ai-g-brief').input_value()[:50]); pg.click('.modal [data-act=close-modal]'); pg.wait_for_timeout(200)
    print('acta guardada:', pg.evaluate("S.profile.lab.length"), pg.locator('.lab-acta').count(), '| tamaño perfil:', pg.evaluate("JSON.stringify(S.profile.lab).length"))
    pg.reload(); pg.wait_for_timeout(800); pg.locator('.lab-acta').first.click(); pg.wait_for_timeout(300); print('acta tras recargar:', pg.locator('.lab-run h2').inner_text().replace('\n', ' ')[:40], '|', pg.locator('.lab-dict h3').inner_text()[:40]); pg.click('[data-act=lab-close]')
    # consulta rápida
    pg.evaluate("LAB.fast = 0.001"); n0 = len(REQS); pg.click('[data-act=lab-mode][data-v=fast]'); pg.fill('#lab-q', '¿Subo calorías?'); pg.click('#lab-go'); pg.wait_for_function("LAB.run && ['done','error','cancel'].includes(LAB.run.st)", timeout=30000)
    print('rápida:', pg.evaluate("[LAB.run.st, LAB.run.order, LAB.run.auds, Object.values(LAB.run.ag).map(a => a.st)]"), '| llamadas:', len(REQS) - n0)
    # cancelar a mitad
    FLAGS['slow'] = 1; n0 = len(REQS); pg.click('#lab-go'); pg.wait_for_timeout(900); pg.click('[data-act=lab-cancel]'); pg.wait_for_timeout(2500); FLAGS['slow'] = 0
    print('cancelada:', pg.evaluate("LAB.run.st"), '| llamadas hechas:', len(REQS) - n0, '| actas:', pg.evaluate("S.profile.lab.length"), '| botón activo:', pg.locator('#lab-go').is_enabled())
    ctx.close()
    # móvil y perfil que no es triatleta
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1');localStorage.setItem('pulso.ai', JSON.stringify({key:'sk-ant-prueba'}))}catch(e){}"); ctx.route('https://api.anthropic.com/**', api)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/v3/#equipo'); pg.wait_for_timeout(900)
    pg.evaluate("S.profile.sports = ['car','nat','fue']; S.profile.tp = false; save(); render()"); pg.wait_for_timeout(200)
    print('móvil · no triatleta:', pg.evaluate("labRoster()"), '| encargos posibles:', pg.evaluate("labActions()"), '| nav:', pg.locator('#nav a').count(), 'ancho nav ok:', pg.evaluate("document.querySelector('#nav').scrollWidth <= innerWidth + 1"))
    pg.evaluate("LAB.fast = 0.001"); pg.fill('#lab-q', 'Plan de la semana'); pg.click('#lab-go'); pg.wait_for_function("LAB.run && ['done','error','cancel'].includes(LAB.run.st)", timeout=30000); pg.wait_for_timeout(300)
    print('móvil reunión:', pg.evaluate("[LAB.run.st, LAB.run.order.join(','), LAB.run.dict.encargos.map(e => e.accion).join(',')]"))
    pg.screenshot(path='/tmp/lab-m.png', full_page=True); pg.evaluate("window.scrollTo(0, 0)"); pg.screenshot(path='/tmp/lab-m-top.png')
    ctx.close(); b.close()
srv.shutdown(); print('errores:', errs)
