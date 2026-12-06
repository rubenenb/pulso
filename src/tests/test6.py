from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve()); OUT = Path('shots7'); OUT.mkdir(exist_ok=True)
G = "try{localStorage.setItem('pulso.guide','1')}catch(e){}"
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script(G)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL); pg.wait_for_timeout(700)
    print('== Cuadre por día (kcal/máx · prot/obj · HC/obj · grasa/obj · fibra · avisos)')
    print(pg.evaluate("""(() => { const ws = weekStart(todayISO()); return Array.from({length:7}, (_, i) => { const d = addD(ws, i), s = solveDay(d), T = s.T, t = s.tot;
      return d.slice(5) + ' ' + T.type[0] + ' ' + Math.round(t.kcal) + '/' + Math.round(T.kcal) + ' · P ' + Math.round(t.p) + '/' + Math.round(T.p) + ' · HC ' + Math.round(t.c) + '/' + Math.round(T.c) + ' · G ' + Math.round(t.fat) + '/' + Math.round(T.fat) + ' · fib ' + Math.round(t.fib) + ' · ' + menuChecks(s).map(c => c.t.replace(/<[^>]+>/g,'')).join(' | '); }).join('\\n'); })()"""))
    print('== Cantidades del lunes:', pg.evaluate("solveDay(weekStart(todayISO())).rows.map(r => r.f.n.split(' ')[0] + ' ' + r.g + (r.auto ? '' : '*')).join(', ')"))
    pg.evaluate("location.hash='#dieta'"); pg.wait_for_timeout(300)
    pg.click('[data-act="diet-tab"][data-v="menu"]'); pg.wait_for_timeout(300)
    print('día por defecto:', pg.evaluate("UI.mnDay"), '| intro vacío:', pg.is_visible('.mn-empty'))
    pg.evaluate("UI.mnDay = addD(weekStart(todayISO()), 6); render()"); pg.wait_for_timeout(200)   # domingo: vacío en los datos de ejemplo
    pg.screenshot(path=str(OUT / 'menu-vacio.png'))
    pg.click('[data-act="mn-from"][data-src="menu"]'); pg.wait_for_timeout(300)
    print('copiado del sábado:', len(pg.query_selector_all('.item.mnr')), 'filas')
    ws = pg.evaluate("weekStart(todayISO())")
    pg.click(f'[data-act="mn-day"][data-d="{ws}"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'menu-lunes.png'), full_page=True)
    # añadir con el buscador en modo menú (cantidad automática)
    n0 = pg.evaluate(f"mnItems('{ws}').length")
    pg.click('[data-act="mn-add"][data-meal="mer"]'); pg.wait_for_timeout(200)
    pg.fill('#pk-q', 'platano'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    print('cantidad en buscador:', repr(pg.input_value('#pk-qty')), '|', pg.inner_text('#pk-prev')[:70].replace('\n', ' '))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    print('items', n0, '→', pg.evaluate(f"mnItems('{ws}').length"), '| plátano merienda:', pg.evaluate(f"solveDay('{ws}').rows.filter(r => r.it.m === 'mer' && r.f.n === 'Plátano').map(r => r.g)"))
    # fijar y liberar una cantidad
    inp = pg.query_selector('.item.mnr .it-g input'); inp.fill('70'); inp.dispatch_event('change'); pg.wait_for_timeout(250)
    print('fijada:', pg.evaluate(f"mnItems('{ws}').filter(i => i.lock).length"), 'fijas | candado visible:', len(pg.query_selector_all('[data-act="mn-unlock"]')))
    pg.click('[data-act="mn-unlock"]'); pg.wait_for_timeout(250); print('tras liberar:', pg.evaluate(f"mnItems('{ws}').filter(i => i.lock).length"), 'fijas')
    # quitar proteína → aviso y sugerencia
    pg.evaluate(f"S.menu['{ws}'].items = S.menu['{ws}'].items.filter(i => !/pollo|merluza|whey|pavo/.test(i.f)); save(); render();"); pg.wait_for_timeout(300)
    print('avisos sin proteína:', [x.split('+')[0].strip() for x in pg.eval_on_selector_all('.mn-r .rv-l li', 'els => els.map(e => e.innerText.replace(/\\n/g, " "))')])
    sug = pg.query_selector('[data-act="mn-sug"]'); print('sugerencia:', sug.inner_text() if sug else None)
    if sug: sug.click(); pg.wait_for_timeout(300); print('proteína tras sugerencia:', pg.evaluate(f"Math.round(solveDay('{ws}').tot.p) + '/' + Math.round(solveDay('{ws}').T.p)"))
    # tipo de día
    c1 = pg.evaluate(f"Math.round(solveDay('{ws}').tot.c)"); pg.click('[data-act="mn-type"][data-v="duro"]'); pg.wait_for_timeout(250)
    print('día duro: HC', c1, '→', pg.evaluate(f"Math.round(solveDay('{ws}').tot.c)"), '| máx', pg.evaluate(f"Math.round(solveDay('{ws}').T.kcal)"))
    pg.click('[data-act="mn-type"][data-v="duro"]'); pg.wait_for_timeout(200)
    # copiar a todos
    pg.click('[data-act="mn-copy"]'); pg.wait_for_timeout(200); pg.click('[data-act="mnc-all"]'); pg.click('[data-act="mnc-go"]'); pg.wait_for_timeout(300)
    print('copiado a la semana:', pg.evaluate(f"Array.from({{length:7}}, (_, i) => mnItems(addD('{ws}', i)).length).join(',')"))
    # lista de la compra
    pg.click('[data-act="mn-shop"]'); pg.wait_for_timeout(250)
    print('lista:', len(pg.query_selector_all('.shop-i')), 'productos |', [x for x in pg.eval_on_selector_all('.shop-i', 'els => els.map(e => e.innerText.replace(/\\n/g, " "))') if 'Arroz' in x or 'Pasta' in x or 'Huevo' in x or 'Copos' in x][:3])
    pg.screenshot(path=str(OUT / 'compra.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # pasar al diario y «del menú» en el diario
    nm = pg.evaluate("addD(weekStart(todayISO()), 7)")
    pg.evaluate(f"S.menu['{nm}'] = JSON.parse(JSON.stringify(S.menu['{ws}'])); save(); UI.dietTab = 'diario'; CUR = '{nm}'; render();"); pg.wait_for_timeout(300)
    print('botones «del menú» en el diario:', len(pg.query_selector_all('[data-act="meal-from-menu"]')))
    pg.click('[data-act="meal-from-menu"][data-meal="alm"]'); pg.wait_for_timeout(250); print('almuerzo desde el menú:', pg.evaluate(f"dayItems('{nm}').length"), 'alimentos')
    pg.evaluate("UI.dietTab = 'menu'; UI.mnOff = 1; UI.mnDay = null; render();"); pg.wait_for_timeout(300)
    pg.click('[data-act="mn-diary"]'); pg.wait_for_timeout(200)
    if pg.is_visible('#cf-yes'): pg.click('#cf-yes'); pg.wait_for_timeout(250)
    print('tras pasar al diario:', pg.evaluate(f"dayItems('{nm}').length"), 'alimentos')
    # registro diario
    pg.evaluate("location.hash='#inicio'"); pg.wait_for_timeout(400)
    print('bloque registro:', pg.is_visible('.ck .ck-g'))
    for k, v in [('e', 4), ('h', 2), ('a', 4), ('m', 1)]: pg.click(f'[data-act="ck"][data-k="{k}"][data-v="{v}"]'); pg.wait_for_timeout(120)
    print('registro hoy:', pg.evaluate("JSON.stringify(S.check[todayISO()])"), '| resumen:', pg.inner_text('.ck.done').replace('\n', ' ')[:80])
    # carrera
    pg.evaluate("location.hash='#ajustes'"); pg.wait_for_timeout(300)
    pg.fill('#pf-rn', 'IRONMAN 70.3 Valencia'); pg.dispatch_event('#pf-rn', 'change')
    pg.fill('#pf-rd', '2027-04-18'); pg.dispatch_event('#pf-rd', 'change'); pg.wait_for_timeout(150)
    pg.evaluate("location.hash='#inicio'"); pg.wait_for_timeout(400)
    print('cuenta atrás:', pg.inner_text('.cd').replace('\n', ' | '))
    pg.screenshot(path=str(OUT / 'inicio.png'), full_page=True)
    # recuperación: cómo te sientes
    pg.evaluate("location.hash='#recuperacion'"); pg.wait_for_timeout(500)
    print('gráfica registro:', pg.query_selector('#ch-feel svg') is not None, '| factores:', [x.replace('\n', ' ') for x in pg.eval_on_selector_all('.ff', 'els => els.map(e => e.innerText)')][:3])
    pg.evaluate("document.querySelector('#ch-feel').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
    pg.screenshot(path=str(OUT / 'recuperacion-feel.png'))
    # hitos
    pg.evaluate("location.hash='#semana'"); pg.wait_for_timeout(500)
    print('hitos:', [x.replace('\n', ' · ') for x in pg.eval_on_selector_all('.hito', 'els => els.map(e => e.innerText)')])
    print('próximos:', [x.replace('\n', ' · ') for x in pg.eval_on_selector_all('.hitos-n .mx', 'els => els.map(e => e.innerText)')])
    pg.evaluate("document.querySelector('.hitos').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200)
    pg.screenshot(path=str(OUT / 'hitos.png'))
    # móvil
    m = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); m.add_init_script(G)
    mp = m.new_page(); mp.on('pageerror', lambda e: errs.append('m ' + str(e)))
    mp.goto(URL); mp.wait_for_timeout(700)
    mp.evaluate("location.hash='#dieta'; UI.dietTab='menu'; UI.mnDay = weekStart(todayISO()); render();"); mp.wait_for_timeout(500)
    mp.screenshot(path=str(OUT / 'm-menu.png'), full_page=True)
    mp.evaluate("location.hash='#inicio'"); mp.wait_for_timeout(400); mp.screenshot(path=str(OUT / 'm-inicio.png'), full_page=True)
    print('ancho móvil:', mp.evaluate("document.documentElement.scrollWidth"))
    b.close()
print('errores:', errs)
