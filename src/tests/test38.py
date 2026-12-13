"""Tablero de la semana: tarjetas por comida, ficha al tocar, copiar a varios días, arrastrar para mover, intercambiar y copiar,
arrastrar un alimento a otra comida y anillo del día. Ejecutar tras build.py."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
SRC = next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists())
URL = 'file://' + str(SRC / 'dist' / 'Pulso Tracker.html'); OUT = SRC / 'tests' / 'shots38'; OUT.mkdir(exist_ok=True)
errors = []
def ok(c, m):
    print(('  ok  ' if c else '  MAL ') + m)
    if not c: errors.append(m)
def drag(pg, a, b, alt=False):
    A = pg.locator(a).first.bounding_box(); B = pg.locator(b).first.bounding_box()
    pg.mouse.move(A['x'] + A['width'] / 2, A['y'] + A['height'] / 2); pg.mouse.down()
    if alt: pg.keyboard.down('Alt')
    pg.mouse.move(A['x'] + A['width'] / 2 + 12, A['y'] + A['height'] / 2 + 12, steps=3)
    pg.mouse.move(B['x'] + B['width'] / 2, B['y'] + B['height'] / 2, steps=8); pg.wait_for_timeout(80)
    pg.mouse.up()
    if alt: pg.keyboard.up('Alt')
    pg.wait_for_timeout(350)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}')); pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type == 'error' else None)
    pg.goto(URL); pg.wait_for_timeout(700)
    D = json.loads(pg.evaluate("""(() => { const ws = addD(weekStart(todayISO()), 7), D = Array.from({length: 7}, (_, i) => addD(ws, i)); S.demo = false; S.days = {}; S.menu = {}; S.profile.skipMeals = [];
      const day = (d, alm, cen) => { S.menu[d] = {items: []}; mnPush(d, 'des', 'copos-de-avena'); mnPush(d, 'des', 'leche-semidesnatada', 250); alm.forEach(f => mnPush(d, 'alm', f)); cen.forEach(f => mnPush(d, 'cen', f)); };
      day(D[0], ['pollo-pechuga__a-la-plancha', 'arroz-blanco__cocido', 'mezcla-de-lechugas-bolsa'], ['salmon__a-la-plancha', 'pimiento-rojo']);
      day(D[1], ['ternera-filete-magro__a-la-plancha', 'patata-papa__cocida'], ['huevo__revuelto-tortilla-francesa', 'pan-integral']);
      day(D[2], ['merluza__a-la-plancha', 'arroz-blanco__cocido'], []);
      save(); UI.dietTab = 'menu'; UI.mnOff = 1; UI.mnDay = D[0]; location.hash = '#dieta'; render(); return JSON.stringify(D); })()""")); pg.wait_for_timeout(500)
    f = lambda d, m: json.loads(pg.evaluate(f"JSON.stringify(mnItems('{d}').filter(i => i.m === '{m}').map(i => i.f))"))
    cell = lambda d, m: f'.wb-c[data-bd="{d}"][data-bm="{m}"]'
    ok(pg.locator('.wb').count() == 1 and pg.locator('.wb-c').count() == 35, f"tablero con 7 días × 5 comidas ({pg.locator('.wb-c').count()} casillas)")
    ok(pg.locator('.wb-c[data-drag]').count() == 8 and pg.locator('.wb-c.empty').count() == 27, 'tarjetas llenas y casillas vacías')
    ok('Pollo' in pg.locator(cell(D[0], 'alm')).inner_text() and 'kcal' in pg.locator(cell(D[0], 'alm')).inner_text() and pg.locator(cell(D[0], 'alm') + ' .mbar').count() == 1, 'cada tarjeta dice el plato, las calorías y el reparto de macros')
    ok(pg.locator('.mn-ring svg').count() == 4 and pg.locator('.mn-ring .mn-n').count() == 1, 'anillo de calorías y tres de macros en el día')
    pg.screenshot(path=str(OUT / 'tablero.png'))
    # ficha de una comida y copia a dos días
    pg.click(cell(D[0], 'alm')); pg.wait_for_timeout(300)
    ok(pg.locator('.mc-i').count() == 3 and 'Almuerzo' in pg.locator('.modal').inner_text(), 'al tocar una comida se abre su ficha con lo que lleva')
    pg.screenshot(path=str(OUT / 'ficha.png'))
    pg.click(f'[data-act="mc-t"][data-d="{D[4]}"]'); pg.click(f'[data-act="mc-t"][data-d="{D[5]}"]'); ok('Copiar a 2 días' in pg.locator('#mc-copy').inner_text(), 'el botón cuenta los días elegidos')
    pg.click('#mc-copy'); pg.wait_for_timeout(400)
    ok(f(D[4], 'alm') == f(D[0], 'alm') == f(D[5], 'alm') and len(f(D[0], 'alm')) == 3, 'la comida se copia a los días marcados')
    # casilla vacía: traer la de otro día
    pg.click(cell(D[2], 'cen')); pg.wait_for_timeout(300)
    ok(pg.locator('[data-act="mc-from"]').count() >= 2 and pg.locator('[data-act="mc-go"][data-v="prop"]').count() == 1, 'una casilla vacía ofrece proponer, añadir o traer la de otro día')
    pg.locator('[data-act="mc-from"]').first.click(); pg.wait_for_timeout(400)
    ok(len(f(D[2], 'cen')) >= 2, 'y la trae')
    # arrastrar: mover a una casilla vacía
    a0 = f(D[1], 'cen')
    drag(pg, cell(D[1], 'cen'), cell(D[3], 'cen'))
    ok(f(D[3], 'cen') == a0 and f(D[1], 'cen') == [], 'arrastrar a una casilla vacía mueve la comida')
    # arrastrar sobre otra comida: intercambio
    x0, y0 = f(D[0], 'alm'), f(D[1], 'alm')
    drag(pg, cell(D[0], 'alm'), cell(D[1], 'alm'))
    ok(f(D[0], 'alm') == y0 and f(D[1], 'alm') == x0, 'arrastrar sobre otra comida las intercambia')
    # con Alt: copia
    drag(pg, cell(D[0], 'cen'), cell(D[6], 'cen'), alt=True)
    ok(f(D[6], 'cen') == f(D[0], 'cen') and len(f(D[0], 'cen')) == 2, 'con Alt se copia y el origen se queda')
    # deshacer
    pg.locator('.toast button, #toast button').first.click(); pg.wait_for_timeout(400)
    ok(f(D[6], 'cen') == [], '«Deshacer» devuelve el tablero a como estaba')
    # un clic sin arrastrar sigue abriendo la ficha y no mueve nada
    pg.click(cell(D[0], 'cen')); pg.wait_for_timeout(300); ok(pg.locator('.mc-i').count() == 2, 'un clic normal sigue abriendo la ficha'); pg.evaluate('closeModal(true)'); pg.wait_for_timeout(200)
    # arrastrar un alimento a otra comida del día
    n0 = len(f(D[0], 'cen'))
    pg.evaluate(f"UI.mnDay = '{D[0]}'; render()"); pg.wait_for_timeout(300)
    src = '.card.meal[data-meal="alm"] .fi.grab'; pg.locator(src).first.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    moved = pg.evaluate("mnItem(document.querySelector('.card.meal[data-meal=\"alm\"] .fi.grab').dataset.id).f")
    drag(pg, src, '.card.meal[data-meal="cen"] .meal-h')
    ok(moved in f(D[0], 'cen') and len(f(D[0], 'cen')) == n0 + 1 and moved not in f(D[0], 'alm'), 'un alimento se arrastra de una comida a otra')
    # se puede ocultar y se recuerda
    pg.click('[data-act="mn-board"]'); pg.wait_for_timeout(300)
    ok(pg.locator('.wb').count() == 0 and pg.locator('.mn-day').count() == 7 and pg.evaluate("localStorage.getItem(BOARD_K)") == '0', 'el tablero se puede ocultar y se recuerda')
    pg.click('[data-act="mn-board"]'); pg.wait_for_timeout(300)
    ctx.close()
    # móvil: tablero plegado de entrada, se abre y la ficha funciona tocando
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(f'pageerror móvil: {e}'))
    pg.goto(URL); pg.wait_for_timeout(700)
    pg.evaluate("""(() => { const ws = addD(weekStart(todayISO()), 7); S.demo = false; S.days = {}; S.menu = {}; S.menu[ws] = {items: []}; mnPush(ws, 'alm', 'pollo-pechuga__a-la-plancha'); mnPush(ws, 'alm', 'arroz-blanco__cocido'); save(); UI.dietTab = 'menu'; UI.mnOff = 1; UI.mnDay = ws; location.hash = '#dieta'; render(); })()"""); pg.wait_for_timeout(400)
    ok(pg.locator('.wb').count() == 0, 'en el móvil el tablero empieza plegado')
    pg.tap('[data-act="mn-board"]'); pg.wait_for_timeout(300)
    ok(pg.locator('.wb-c').count() == 35, 'y se abre con un toque')
    pg.screenshot(path=str(OUT / 'movil.png'))
    pg.tap('.wb-c[data-drag]'); pg.wait_for_timeout(300); ok(pg.locator('.mc-i').count() == 2, 'en el móvil, tocar la tarjeta abre la ficha (para copiarla o moverla sin arrastrar)')
    b.close()
print('ERRORES:', errors if errors else 'ninguno'); sys.exit(1 if errors else 0)
