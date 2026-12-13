"""Menú con IA: guardia de lo que no come (segundo intento y corrección local), normas guardadas y lista de alimentos sin lo que nunca comió.
API de Anthropic simulada. Ejecutar tras build.py y make_web.py."""
import sys, json, threading, http.server, socketserver, functools, datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright

SRC = next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists())
WEB = SRC.parent if (SRC.parent / '.git').exists() else SRC / 'web'
PORT = 8796
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(WEB))); threading.Thread(target=srv.serve_forever, daemon=True).start()
today = dt.date.today(); mon = today - dt.timedelta(days=today.weekday()) + dt.timedelta(days=7)
D = lambda i: (mon + dt.timedelta(days=i)).isoformat()
errors = []
def ok(c, m):
    print(('  ok  ' if c else '  MAL ') + m)
    if not c: errors.append(m)

def menu(alm, cen, excl=None):
    return {'notas': ['Menú sencillo'], 'excluidos': excl or [], 'dias': [{'fecha': D(i), 'comidas': {'des': [{'id': 'copos-de-avena'}, {'id': 'leche-semidesnatada', 'g': 250}], 'alm': alm, 'cen': cen}} for i in range(3)]}
# 1.ª respuesta: brócoli (no le gusta), merluza (pidió sin pescado en su texto) y un alimento por nombre que resuelve a algo que no le gusta
BAD = menu([{'id': 'pollo-pechuga__a-la-plancha'}, {'id': 'arroz-blanco__cocido'}, {'id': 'brocoli__cocido'}], [{'id': 'merluza__a-la-plancha'}, {'food': 'calabacín'}], ['pescado'])
# 2.ª respuesta: arregla el pescado pero insiste con el brócoli en el almuerzo
HALF = menu([{'id': 'pollo-pechuga__a-la-plancha'}, {'id': 'arroz-blanco__cocido'}, {'id': 'brocoli__cocido'}], [{'id': 'huevo__revuelto-tortilla-francesa'}, {'id': 'pan-integral'}], ['pescado'])
GOOD = menu([{'id': 'pollo-pechuga__a-la-plancha'}, {'id': 'arroz-blanco__cocido'}, {'id': 'pimiento-rojo'}], [{'id': 'huevo__revuelto-tortilla-francesa'}, {'id': 'pan-integral'}])
PLAN = []; REQS = []
def api(route):
    body = json.loads(route.request.post_data or '{}'); REQS.append(body)
    inp = PLAN.pop(0) if PLAN else GOOD
    route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'id': 'm', 'type': 'message', 'role': 'assistant', 'content': [{'type': 'tool_use', 'id': 'tu1', 'name': 'menu_semana', 'input': inp}], 'stop_reason': 'tool_use', 'usage': {'input_tokens': 1000, 'output_tokens': 500}}))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    ctx.route('https://api.anthropic.com/**', api)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}')); pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' and 'favicon' not in m.text else None)
    pg.goto(f'http://127.0.0.1:{PORT}/v2/#dieta'); pg.wait_for_timeout(900)
    pg.evaluate("""(() => { const t = todayISO();
      S.demo = false; S.days = {}; S.menu = {}; S.tpl = []; S.plan = []; S.workouts = [];
      Object.assign(S.profile, {picky: false, taste: {}, likes: ['pollo-pechuga__a-la-plancha', 'arroz-blanco__cocido'], tasteOk: [], dislikes: ['brocoli__cocido', 'calabacin'], aiMenuRules: '', foodNotes: ''});
      // comió avena; un menú antiguo le propuso lentejas y nunca las comió
      S.days[addD(t, -3)] = {items: [{id: 'a1', m: 'des', f: 'copos-de-avena', g: 60}]};
      S.menu[addD(t, -5)] = {items: [{id: 'b1', m: 'alm', f: resolveFood('tofu').id, g: null}, {id: 'b2', m: 'des', f: 'copos-de-avena', g: null}]};
      localStorage.setItem('pulso.ai', JSON.stringify({key: 'sk-ant-prueba-1234567890'})); save(); UI.dietTab = 'menu'; UI.mnOff = 1; render(); })()"""); pg.wait_for_timeout(400)
    foods = pg.evaluate("ctxFoods()")
    tofu = pg.evaluate("resolveFood('tofu').id")
    ok('copos-de-avena |' in foods and (tofu + ' |') not in foods, 'la lista para la IA lleva lo que come, no lo que un menú propuso y nunca comió')
    ok('brocoli__cocido |' not in foods and 'calabacin |' not in foods, 'ni lo que no le gusta')

    # --- caso 1: la IA incumple, se le hace repetir y aun así insiste con una cosa → Pulso la corrige
    PLAN[:] = [BAD, HALF]
    pg.click('[data-act=ai-m-open]'); pg.wait_for_timeout(300)
    pg.fill('#ai-m-rules', 'Nada de pescado. El pollo, siempre a la plancha.'); pg.fill('#ai-m-brief', 'El miércoles ceno fuera.')
    pg.uncheck('#ai-m-keep'); pg.click('[data-act=ai-m-go]'); pg.wait_for_timeout(1500)
    ok(len(REQS) == 2, f'al incumplir se le pide otra vez ({len(REQS)} llamadas)')
    a1 = REQS[0]['messages'][0]['content'][-1]['text']; a2 = REQS[1]['messages'][0]['content'][-1]['text']
    ok('LO QUE PIDE EL USUARIO' in a1 and 'Siempre: Nada de pescado' in a1 and 'Para esta semana: El miércoles ceno fuera.' in a1, 'lo que pide va destacado en la petición')
    ok('NO VALE' in a2 and 'Brócoli' in a2 and 'Merluza' in a2 and 'Calabacín' in a2, 'el segundo intento nombra lo que puso mal (también lo que llegó por nombre)')
    ok((REQS[0].get('output_config') or {}).get('effort') == 'high', 'el menú se pide con razonamiento alto')
    sysx = REQS[0]['system'] if isinstance(REQS[0]['system'], str) else json.dumps(REQS[0]['system'], ensure_ascii=False)
    ok('NORMAS DEL USUARIO PARA SUS MENÚS' in sysx and 'ORDEN DE PRIORIDAD' in sysx, 'las normas guardadas y el orden de prioridad van en el contexto')
    txt = pg.locator('.ai-res').inner_text()
    ok('Brócoli' not in pg.locator('.ai-mt').inner_text() and 'Merluza' not in pg.locator('.ai-mt').inner_text(), 'lo que se enseña ya no lleva brócoli ni pescado')
    ok('Corregido antes de enseñártelo' in txt and 'Brócoli' in pg.locator('.ai-chk.warn').inner_text(), 'y dice qué ha corregido')
    ok('He entendido que no quieres' in txt and 'pescado' in txt, 'enseña lo que ha entendido que no quiere')
    pg.screenshot(path='/tmp/menu_ia.png')
    pg.click('[data-act=ai-m-apply]'); pg.wait_for_timeout(600)
    ids = json.loads(pg.evaluate(f"JSON.stringify([0, 1, 2].flatMap(i => mnItems(addD('{D(0)}', i)).map(x => x.f)))"))
    ok(len(ids) >= 15 and not any(x in ids for x in ['brocoli__cocido', 'calabacin', 'merluza__a-la-plancha']), f'el menú aplicado no lleva nada de lo que no come ({len(ids)} alimentos)')
    ok(pg.evaluate("S.profile.aiMenuRules") == 'Nada de pescado. El pollo, siempre a la plancha.', 'las normas se guardan')

    # --- caso 2: a la primera cumple → una sola llamada, sin avisos, y las normas salen ya escritas
    REQS.clear(); PLAN[:] = [GOOD]
    pg.evaluate("UI.dietTab = 'menu'; UI.mnOff = 1; render()"); pg.wait_for_timeout(300)
    pg.click('[data-act=ai-m-open]'); pg.wait_for_timeout(300)
    ok(pg.input_value('#ai-m-rules') == 'Nada de pescado. El pollo, siempre a la plancha.', 'la próxima vez las normas ya están escritas')
    pg.uncheck('#ai-m-keep'); pg.click('[data-act=ai-m-go]'); pg.wait_for_timeout(1200)
    ok(len(REQS) == 1 and pg.locator('.ai-chk.warn').count() == 0, 'si cumple a la primera no hay segunda llamada ni correcciones')

    # --- caso 3: come poco variado, no entrena resistencia y pega un texto largo con sus gustos
    sysx = REQS[0]['system'] if isinstance(REQS[0]['system'], str) else json.dumps(REQS[0]['system'], ensure_ascii=False)
    ok('{MENU_EST}' not in sysx and 'deportista de resistencia' in sysx, 'al triatleta le toca la estructura de deportista')
    LONG = ('No me gustan las verduras cocidas. Prefiero las verduras crujientes. No me gusta el queso de ningún tipo. Los huevos solo en tortilla francesa. '
            'Me gusta la sandía y el gallo a la plancha. Tomate cocinado sí, crudo no. ' * 12).strip()
    pg.evaluate('closeModal(true)'); pg.wait_for_timeout(200)
    pg.evaluate("""(() => { Object.assign(S.profile, {sports: ['fue'], picky: true, taste: {variety: 'poca', veg: 'cru'}, likes: ['pollo-pechuga__a-la-plancha', 'lechuga', 'huevo__revuelto-tortilla-francesa', 'pan-de-molde__blanco'], tasteOk: ['cebolla', 'zanahoria'], dislikes: ['platano']}); save(); UI.dietTab = 'menu'; UI.mnOff = 1; render(); })()"""); pg.wait_for_timeout(300)
    no = json.loads(pg.evaluate("JSON.stringify(['espinacas__cocidas', 'brocoli__cocido', 'menestra-de-verduras__congelada', 'lechuga', 'cebolla', 'zanahoria', 'espinacas__crudas', 'calabacin', 'tomate-triturado__conserva'].map(id => tasteCtx().no.has(id)))"))
    ok(no == [True, True, True, False, False, False, False, False, False], f'«verdura cruda y crujiente» bloquea la cocida y deja la cruda y la de sofrito ({no})')
    chk = json.loads(pg.evaluate("""JSON.stringify((() => { const r = {excluidos: ['queso', 'verduras cocidas', 'tomate crudo', 'verduras', 'purés de verduras', 'huevo cocido'], dias: [{fecha: addD(todayISO(), 8), comidas: {alm: [
      {id: 'sandia-patilla'}, {food: 'gallo a la plancha'}, {id: 'lechuga'}, {id: 'cebolla'}, {id: 'queso-fresco-tipo-burgos__0'}, {id: 'alcachofa__cocida'}, {id: 'tomate__crudo'}, {id: 'tomate-triturado__conserva'}, {id: 'huevo__cocido'}, {id: 'huevo__revuelto-tortilla-francesa'}, {id: 'pollo-pechuga__a-la-plancha'}]}}]};
      return aiMenuBad(r).map(x => x.f.id); })())"""))
    print('   incumplen:', chk)
    ok(sorted(chk) == sorted(['queso-fresco-tipo-burgos__0', 'alcachofa__cocida', 'tomate__crudo', 'huevo__cocido']), 'la guardia marca queso, verdura cocida, tomate crudo y huevo cocido')
    ok('sandia-patilla' not in chk and not any('gallo' in x for x in chk) and 'lechuga' not in chk, 'y no toca lo que pide en su texto aunque no esté en su lista (sandía, gallo) ni la verdura cruda')
    ok(pg.evaluate("!!resolveFood('rapante') && /gallo/.test(resolveFood('gallo a la plancha').id) && /desnatada-sin-lactosa/.test(resolveFood('café con leche desnatada sin lactosa').id)"), 'gallo (rapante) y café con leche desnatada sin lactosa están en la base')
    REQS.clear(); PLAN[:] = [GOOD]
    pg.click('[data-act=ai-m-open]'); pg.wait_for_timeout(300); pg.fill('#ai-m-rules', LONG); pg.uncheck('#ai-m-keep'); pg.click('[data-act=ai-m-go]'); pg.wait_for_timeout(1200)
    ok(pg.evaluate("S.profile.aiMenuRules.length") == len(LONG) and len(LONG) > 2500, f'un texto largo se guarda entero ({len(LONG)} caracteres)')
    sysx = REQS[0]['system'] if isinstance(REQS[0]['system'], str) else json.dumps(REQS[0]['system'], ensure_ascii=False)
    a1 = REQS[0]['messages'][0]['content'][-1]['text']
    ok('no entrena resistencia' in sysx and 'deportista de resistencia' not in sysx and 'whey (30 g)' in sysx and 'Nada de whey' in sysx, 'a quien no entrena resistencia le toca la estructura general')
    ok('PRIORIDAD FINAL EN LA COMIDA' in sysx and sysx.index('PRIORIDAD FINAL') > sysx.index('ESPECIALISTA QUE TE TOCA SER'), 'la prioridad del usuario va después del especialista')
    ok('nada de verdura cocida' in sysx and 'eso manda' in sysx and LONG[:80] in a1 and LONG[-60:] in a1, 'el texto entero y «verdura cruda» llegan a la IA')
    b.close()
srv.shutdown()
print('ERRORES:', errors if errors else 'ninguno')
sys.exit(1 if errors else 0)
