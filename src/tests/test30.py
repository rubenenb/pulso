# Test de gustos (me encanta / no me gusta / normal), menú poco variado y gustos en la IA
import json, threading, http.server, socketserver, functools
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = 8795
ROOT = next(p for p in [Path('web'), Path(__file__).resolve().parents[2]] if (p / 'v2' / 'index.html').exists())
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(ROOT.resolve()))); threading.Thread(target=srv.serve_forever, daemon=True).start()
REQS = []
def api(route):
    body = json.loads(route.request.post_data or '{}'); REQS.append(body); ts = body.get('tools') or []
    content = [{'type': 'tool_use', 'id': 'tu1', 'name': ts[0]['name'], 'input': {'dias': []}}] if len(ts) == 1 else [{'type': 'text', 'text': 'OK'}]
    route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'id': 'm', 'type': 'message', 'role': 'assistant', 'content': content, 'stop_reason': 'end_turn', 'usage': {}}))
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for tag, vp in [('d', {'width': 1440, 'height': 900}), ('m', {'width': 390, 'height': 844})]:
        ctx = b.new_context(viewport=vp, device_scale_factor=2 if tag == 'm' else 1); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1');localStorage.setItem('pulso.ai', JSON.stringify({key:'sk-ant-prueba'}))}catch(e){}")
        ctx.route('https://api.anthropic.com/**', api)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and errs.append(m.text))
        pg.goto(f'http://127.0.0.1:{PORT}/v2/#dieta'); pg.wait_for_timeout(900)
        pg.evaluate("UI.dietTab = 'menu'; render()"); pg.wait_for_timeout(300)
        print(tag, 'menú:', pg.locator('.tg-sum').first.inner_text().replace('\n', ' ')[:110])
        pg.locator('[data-act=taste]').first.click(); pg.wait_for_timeout(300)
        print(tag, 'test:', pg.locator('.tg-pane[data-tab=f] .tg[data-f]').count(), 'alimentos ·', pg.locator('.tg-pane[data-tab=d] .tg[data-f]').count(), 'platos ·', pg.locator('.tg-q').count(), 'preguntas | pestaña visible:', pg.locator('.tg-pane:visible').get_attribute('data-tab'))
        if tag == 'm': pg.screenshot(path='/tmp/gustos-m.png'); ctx.close(); continue
        like = ['pollo-pechuga__a-la-plancha', 'arroz-blanco__cocido', 'pizza-margarita', 'platano', 'yogur-griego', 'patata-papa__al-horno', 'huevo__revuelto-tortilla-francesa', 'pasta-macarrones-espaguetis__cocida', 'pan-de-molde__blanco', 'manzana', 'tortilla-de-patatas', 'jamon-cocido-york__extra', 'leche-semidesnatada', 'copos-de-maiz-corn-flakes', 'zanahoria', 'crema-de-verduras']
        dis = ['brocoli__cocido', 'salmon__a-la-plancha', 'lentejas__cocidas', 'espinacas__crudas', 'berenjena', 'champinones', 'kiwi', 'quinoa__cocida', 'gambas__crudas-peladas', 'coliflor']
        for k, v in [('variety', 'poca'), ('veg', 'coc'), ('fish', 'lik'), ('tupper', 'tup'), ('bfast', 'dulce')]: pg.click(f'[data-act=tg-q][data-k={k}][data-v={v}]')
        pg.fill('#tg-notes', 'La verdura solo en crema. El pollo a la plancha.')
        pg.click('[data-act=tg-next]'); pg.wait_for_timeout(100); print('pestaña platos:', pg.locator('.tg-pane:visible').get_attribute('data-tab'))
        for d in ['alm:Pollo con arroz', 'alm:Filete de ternera con patatas', 'cen:Pollo con patata']: pg.locator(f'.tg[data-f="{d}"]').click()
        for d in ['alm:Lentejas con arroz y verduras', 'cen:Tofu salteado con arroz']: pg.locator(f'.tg[data-f="{d}"]').click(); pg.locator(f'.tg[data-f="{d}"]').click()
        pg.click('[data-act=tg-next]'); pg.wait_for_timeout(100)
        for f in like: pg.click(f'.modal .tg[data-f="{f}"]')
        for f in dis: pg.click(f'.modal .tg[data-f="{f}"]'); pg.click(f'.modal .tg[data-f="{f}"]')
        pg.click('.modal .tg[data-f="kefir"]'); pg.click('.modal .tg[data-f="kefir"]'); pg.click('.modal .tg[data-f="kefir"]')
        print('estados:', pg.locator('.modal .tg-g .tg.like').count(), 'me encantan ·', pg.locator('.modal .tg-g .tg.dis').count(), 'no ·', 'kéfir normal:', pg.locator('.modal .tg[data-f="kefir"]').get_attribute('class'), '| contador:', pg.locator('#tg-cnt').inner_text())
        pg.fill('#tg-q', 'arepa'); pg.wait_for_timeout(200); print('buscar arepa:', pg.locator('#tg-res .tg').all_inner_texts()[:4])
        pg.locator('#tg-res .tg').first.click(); pg.wait_for_timeout(100)
        pg.screenshot(path='/tmp/gustos.png'); pg.click('[data-act=tg-save]'); pg.wait_for_timeout(400)
        print('guardado:', pg.evaluate("JSON.stringify({l:S.profile.likes.length, d:S.profile.dislikes.length, ok:S.profile.tasteOk.length, picky:S.profile.picky, notes:S.profile.foodNotes.slice(0,20), q:S.profile.taste, dl:S.profile.dishLike, dn:S.profile.dishNo})"), '|', pg.locator('.tg-sum').first.inner_text().replace('\n', ' ')[:120])
        # menú poco variado: proponer la semana y comprobar qué usa
        r = pg.evaluate("""() => { const ws = weekStart(todayISO()), days = Array.from({length:7}, (_, i) => addD(ws, i)); days.forEach(d => { S.menu[d] = {items:[]}; mnPropose(d, true); });
          const P = S.profile, dis = new Set(P.dislikes), TS = tasteCtx(), its = days.flatMap(d => mnItems(d));
          const bad = its.filter(i => dis.has(i.f)).map(i => i.f), out = its.filter(i => TS.ok && !TS.ok.has(i.f)).map(i => i.f), liked = its.filter(i => TS.likes.has(i.f)).length;
          const cat = i => FOOD_MAP.get(i.f).cat, alm = days.map(d => mnItems(d).filter(i => i.m === 'alm').map(i => FOOD_MAP.get(i.f).n.split(/[,(]/)[0].trim()).join(' + '));
          return {n:its.length, bad:[...new Set(bad)], fuera:[...new Set(out)], encanta: Math.round(liked / its.length * 100), pescadoEnTaper: its.filter(i => i.m === 'alm' && ['pes', 'mar'].includes(cat(i))).length, crudas: its.filter(i => RAW_VEG.test(i.f)).length, pescadoNoMarcado: its.filter(i => ['pes', 'mar'].includes(cat(i)) && !TS.likes.has(i.f)).length, desayunoSalado: its.filter(i => i.m === 'des' && ['emb', 'hue', 'car'].includes(cat(i))).length, almuerzos: alm, ejemplo: mnItems(days[2]).map(i => i.m + ':' + FOOD_MAP.get(i.f).n).join(' | ')}; }""")
        print('menú semana:', json.dumps(r, ensure_ascii=False)[:500])
        print('cambiar arroz por:', pg.evaluate("altFoods(FOOD_MAP.get('arroz-blanco__cocido'), 'alm', todayISO(), null, 5).map(f => f.n)"))
        # sin «poco variado»: los gustos puntúan pero no limitan
        pg.evaluate("S.profile.picky = false; save()"); print('sin poco variado, cambiar arroz por:', pg.evaluate("altFoods(FOOD_MAP.get('arroz-blanco__cocido'), 'alm', todayISO(), null, 5).map(f => f.n)")); pg.evaluate("S.profile.picky = true; save()")
        # IA: contexto y skill
        print('IA perfil:', [x for x in pg.evaluate("ctxProfile()").split('\n') if x.startswith(('Le encanta', 'No le gusta', 'Cómo le', 'COME POCO'))][:4])
        cf = pg.evaluate("ctxFoods()"); print('IA alimentos:', cf.split('\n')[0][:150], '| ♥ en lista:', cf.count('♥ '), '| brócoli en lista:', 'brocoli__cocido' in cf, '| filas:', cf.count('\n'))
        pg.evaluate("aiMenuOpen()"); pg.wait_for_timeout(200); pg.uncheck('#ai-m-keep'); pg.click('[data-act=ai-m-go]'); pg.wait_for_timeout(500)
        s = REQS[-1]['system']; print('IA menú: skill comedor selectivo', 'COMEDOR SELECTIVO' in s, '| notas', 'solo en crema' in s)
        pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(400); print('ajustes:', pg.locator('.tg-sum').first.inner_text().replace('\n', ' ')[:100])
        ctx.close()
    b.close()
srv.shutdown(); print('errores:', errs)
