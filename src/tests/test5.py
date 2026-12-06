import json
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve()); OUT = Path('shots6'); OUT.mkdir(exist_ok=True)
G = "try{localStorage.setItem('pulso.guide','1')}catch(e){}"
errs = []
PROD = {'status':1, 'product':{'code':'8480000123456','product_name':'Bebida de avena sin azúcar','brands':'Hacendado','serving_quantity':250,'categories_tags':['en:plant-based-beverages'],
        'nutriments':{'energy-kcal_100g':42,'proteins_100g':1,'carbohydrates_100g':6.6,'sugars_100g':3.2,'fat_100g':1.3,'saturated-fat_100g':0.2,'fiber_100g':0.8,'salt_100g':0.1}}}
SEARCH = {'products':[{'code':'8410000000017','product_name':'Skyr natural','brands':'Pastoret','categories_tags':['en:dairies','en:yogurts'],'nutriments':{'energy-kcal_100g':63,'proteins_100g':11,'carbohydrates_100g':4,'fat_100g':0.2}},
                      {'code':'8410000000024','product_name':'Sin datos','nutriments':{}}]}
def off(route):
    u = route.request.url
    body = SEARCH if 'search.pl' in u else (PROD if '8480000123456' in u else {'status':0})
    route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin':'*'}, body=json.dumps(body))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script(G); ctx.route('**/world.openfoodfacts.org/**', off)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL); pg.wait_for_timeout(700)
    # 1. Gasto real
    A = pg.evaluate("(() => { const a = adaptAt(weekStart(todayISO())); return a && {est:Math.round(a.est), real:Math.round(a.real), formula:Math.round(a.formula), intake:Math.round(a.intake), rate:+a.rate.toFixed(2), n:a.n, conf:+a.conf.toFixed(2)}; })()")
    print('gasto real:', A)
    before = pg.evaluate("Math.round(weekAvgTarget(todayISO()))")
    pg.evaluate("location.hash='#cuerpo'"); pg.wait_for_timeout(500)
    print('gráfica gasto real:', pg.query_selector('#ch-ad svg') is not None)
    pg.screenshot(path=str(OUT / 'cuerpo.png'), full_page=True)
    pg.click('[data-act="use-adapt"]'); pg.wait_for_timeout(300)
    after = pg.evaluate("Math.round(weekAvgTarget(todayISO()))")
    exp = pg.evaluate("Math.round(adaptAt(weekStart(todayISO())).est + rateBand().mid*7700/7)")
    print('modo:', pg.evaluate("S.profile.mode"), '| media semanal antes', before, '→ después', after, '(esperado', exp, ')')
    print('tipos de día esta semana:', pg.evaluate("Array.from({length:7}, (_, i) => { const d = addD(weekStart(todayISO()), i), T = targets(d); return T.type[0] + Math.round(T.kcal); }).join(' ')"))
    # 2. Notas
    pg.click('[data-act="note-open"]'); pg.wait_for_timeout(150)
    pg.fill('#nt-t', 'Test de rampa'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    print('notas:', pg.evaluate("S.notes.length"), '| marcas en peso:', pg.evaluate("document.querySelectorAll('#ch-wb .nt-l').length"))
    # 3. Revisión semanal
    pg.evaluate("location.hash='#semana'"); pg.wait_for_timeout(500)
    print('revisión:', pg.inner_text('.ph .sub'), '|', pg.inner_text('.lead-n'))
    print('mensaje:', pg.input_value('#rv-msg').replace('\n', ' / ')[:300])
    print('bien:', len(pg.query_selector_all('.rv-l.ok li')), '| a mejorar:', len(pg.query_selector_all('.rv-l.fix li')))
    pg.screenshot(path=str(OUT / 'semana.png'), full_page=True)
    pg.click('[data-act="rv-prev"]'); pg.wait_for_timeout(300); print('semana anterior:', pg.inner_text('.ph .sub'))
    pg.click('[data-act="rv-copy"]'); pg.wait_for_timeout(200)
    # 4. Combustible
    print('combustible:', pg.evaluate("['Salida larga','Tirada larga','Rodaje suave','Series 100 m','Gimnasio · torso'].map(t => { const w = S.plan.concat(S.workouts).find(x => x.title === t); if(!w) return t + ': -'; const F = fuelPlan(w); return t + ' ' + w.min + ' min ' + F.it + ': ' + (F.during ? F.during.lo + '-' + F.during.hi + ' g/h' : 'sin HC'); }).join(' | ')"))
    pg.evaluate("location.hash='#inicio'"); pg.wait_for_timeout(500)
    print('líneas de combustible en Inicio:', len(pg.query_selector_all('.lead .fuel')), '| avisos:', len(pg.query_selector_all('.nudge')))
    pg.screenshot(path=str(OUT / 'inicio.png'), full_page=False)
    # 5. Dieta: flechas, repetir de ayer, plantillas
    pg.evaluate("location.hash='#dieta'"); pg.wait_for_timeout(400)
    print('combustible en Dieta:', len(pg.query_selector_all('.lead-r .fz')))
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300); print('flecha → día:', pg.evaluate("CUR"))
    rep = pg.query_selector('[data-act="meal-repeat"][data-meal="des"]')
    print('repetir de ayer disponible:', rep is not None)
    if rep: rep.click(); pg.wait_for_timeout(250); print('desayuno tras repetir:', pg.evaluate("dayItems(CUR).filter(i => i.m === 'des').length"))
    pg.click('[data-act="tpl-apply"][data-meal="mm"]'); pg.wait_for_timeout(250); print('media mañana con plantilla:', pg.evaluate("dayItems(CUR).filter(i => i.m === 'mm').length"))
    pg.click('[data-act="tpl-save"][data-meal="des"]'); pg.wait_for_timeout(150); pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
    print('plantillas:', pg.evaluate("S.tpl.map(t => t.n)"))
    pg.screenshot(path=str(OUT / 'dieta-manana.png'), full_page=False)
    # 6. Buscador: plantillas y Open Food Facts
    pg.click('.toolbar .btn.pri'); pg.wait_for_timeout(200)
    pg.click('[data-act="pk-cat"][data-v="tpl"]'); pg.wait_for_timeout(150); print('plantillas en buscador:', len(pg.query_selector_all('#pk-list .tp-row')))
    pg.click('[data-act="pk-cat"][data-v="all"]'); pg.fill('#pk-q', 'skyr pastoret'); pg.wait_for_timeout(150)
    pg.click('[data-act="pk-off"]'); pg.wait_for_timeout(500)
    print('resultados OFF:', len(pg.query_selector_all('[data-act="pk-offsel"]')))
    pg.screenshot(path=str(OUT / 'picker-off.png'))
    pg.click('[data-act="pk-offsel"]'); pg.wait_for_timeout(250)
    print('OFF seleccionado:', pg.evaluate("PK.sel"), '|', pg.inner_text('#pk-det h4'), '| cat', pg.evaluate("FOOD_MAP.get(PK.sel).cat"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    b2 = ctx
    # 7. Móvil: botón +, agua, peso, escáner manual
    m = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); m.add_init_script(G); m.route('**/world.openfoodfacts.org/**', off)
    mp = m.new_page(); mp.on('pageerror', lambda e: errs.append('m ' + str(e))); mp.on('console', lambda x: errs.append('m ' + x.text) if x.type == 'error' else None)
    mp.goto(URL); mp.wait_for_timeout(700)
    print('botón + visible:', mp.is_visible('.fab'), '| Alimentos oculto en barra:', not mp.is_visible('.nav a[href="#alimentos"]'))
    mp.click('.fab'); mp.wait_for_timeout(250); mp.screenshot(path=str(OUT / 'm-registrar.png'))
    w0 = mp.evaluate("(S.days[todayISO()] || {}).water || 0"); mp.click('[data-act="qk-water"][data-v="500"]'); mp.wait_for_timeout(200)
    print('agua', w0, '→', mp.evaluate("S.days[todayISO()].water"), '| panel sigue abierto:', mp.is_visible('.qk'))
    mp.click('[data-act="qk-weight"]'); mp.wait_for_timeout(150); mp.fill('#wq-v', '108,4'); mp.keyboard.press('Enter'); mp.wait_for_timeout(250)
    print('peso hoy:', mp.evaluate("S.body[todayISO()].w"), '| medidas conservadas:', mp.evaluate("Object.keys(S.body[todayISO()]).length"))
    mp.click('.fab'); mp.wait_for_timeout(200); mp.click('[data-act="qk-scan"]'); mp.wait_for_timeout(300)
    print('escáner:', mp.inner_text('#sc-st')[:80])
    mp.fill('#sc-code', '8480000123456'); mp.keyboard.press('Enter'); mp.wait_for_timeout(600)
    print('tras escanear:', mp.evaluate("PK && PK.sel"), '|', mp.evaluate("PK && FOOD_MAP.get(PK.sel) && FOOD_MAP.get(PK.sel).n"), '| ración', mp.evaluate("PK && JSON.stringify(FOOD_MAP.get(PK.sel).u)"))
    mp.screenshot(path=str(OUT / 'm-escaneado.png'))
    mp.keyboard.press('Escape'); mp.wait_for_timeout(200)
    mp.evaluate("location.hash='#dieta'"); mp.wait_for_timeout(400)
    d0 = mp.evaluate("CUR")
    mp.evaluate("""(() => { const el = document.querySelector('.meals'); const mk = (type, x) => new TouchEvent(type, {bubbles:true, cancelable:true, touches: type === 'touchend' ? [] : [new Touch({identifier:1, target:el, clientX:x, clientY:400})], changedTouches:[new Touch({identifier:1, target:el, clientX:x, clientY:400})]});
      el.dispatchEvent(mk('touchstart', 300)); el.dispatchEvent(mk('touchend', 120)); })()"""); mp.wait_for_timeout(300)
    print('deslizar ←:', d0, '→', mp.evaluate("CUR"))
    for r in ['inicio', 'semana']:
        mp.evaluate(f"location.hash='#{r}'"); mp.wait_for_timeout(500); mp.screenshot(path=str(OUT / f'm-{r}.png'), full_page=True)
    print('ancho móvil:', mp.evaluate("document.documentElement.scrollWidth"))
    b.close()
print('errores:', errs)
