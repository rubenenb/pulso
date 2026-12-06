import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = 'file://' + str(Path(__file__).parent / 'dist' / 'Pulso Tracker.html')
OUT = Path(__file__).parent / 'shots'; OUT.mkdir(exist_ok=True)
errors = []

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.goto(URL); pg.wait_for_timeout(600)
    # ids de la demo que no existen
    missing = pg.evaluate("""() => { const m = new Set(); for (const d in S.days) for (const it of S.days[d].items||[]) if(!FOOD_MAP.has(it.f)) m.add(it.f); return [...m]; }""")
    print('missing demo ids:', missing)
    print('fonts:', pg.evaluate("() => [...document.fonts].map(f => f.family + ' ' + f.weight + ' ' + f.status)"))
    for r in ['inicio', 'dieta', 'alimentos', 'cuerpo', 'entreno', 'ajustes']:
        pg.evaluate(f"location.hash = '#{r}'"); pg.wait_for_timeout(350)
        pg.screenshot(path=str(OUT / f'{r}.png'), full_page=True)
    # flujo: picker
    pg.evaluate("location.hash='#dieta'"); pg.wait_for_timeout(300)
    pg.click('.toolbar .btn.pri'); pg.wait_for_timeout(200)
    pg.fill('#pk-q', 'pollo plan'); pg.wait_for_timeout(150)
    first = pg.inner_text('.pk-row .n')
    print('picker first result for "pollo plan":', first.replace('\n', ' | '))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    pg.fill('#pk-qty', '150'); pg.wait_for_timeout(100)
    print('preview:', pg.inner_text('#pk-prev .pk-k'))
    pg.screenshot(path=str(OUT / 'picker.png'))
    n0 = pg.evaluate("dayItems(CUR).length")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    print('items after add:', n0, '->', pg.evaluate("dayItems(CUR).length"))
    # crear alimento desde picker y volver
    pg.click('[data-act="food-new"]'); pg.wait_for_timeout(150)
    pg.fill('#fe-n', 'Pan de espelta test'); pg.fill('#fe-p', '11'); pg.fill('#fe-c', '45'); pg.fill('#fe-fat', '3'); pg.fill('#fe-fib', '6')
    pg.fill('#fe-u', 'rebanada=35'); pg.click('[data-act="fe-kcal"]')
    print('kcal calc:', pg.input_value('#fe-kcal'), '|', pg.inner_text('#fe-chk'))
    pg.click('[data-act="fe-save"]'); pg.wait_for_timeout(200)
    print('back in picker, sel:', pg.evaluate("PK && PK.sel"), 'unit:', pg.evaluate("PK && PK.unit"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    print('PK after close:', pg.evaluate("PK"))
    # sesión
    pg.evaluate("location.hash='#entreno'"); pg.wait_for_timeout(300)
    pg.click('[data-act="wo-new"]'); pg.wait_for_timeout(150)
    pg.click('[data-act="wo-sport"][data-v="fue"]'); pg.wait_for_timeout(100)
    pg.fill('[data-in="wo-exf"][data-k="n"]', 'Sentadilla'); pg.fill('[data-in="wo-exf"][data-k="sets"]', '5'); pg.fill('[data-in="wo-exf"][data-k="reps"]', '5'); pg.fill('[data-in="wo-exf"][data-k="kg"]', '130')
    pg.screenshot(path=str(OUT / 'workout-modal.png'))
    print('est:', pg.inner_text('#wo-est'))
    w0 = pg.evaluate("S.workouts.length"); pg.click('[data-act="wo-save"]'); pg.wait_for_timeout(200)
    print('workouts:', w0, '->', pg.evaluate("S.workouts.length"))
    # cuerpo
    pg.evaluate("location.hash='#cuerpo'"); pg.wait_for_timeout(300)
    pg.fill('#bd-w', '107.4'); pg.click('[data-act="bd-save"]'); pg.wait_for_timeout(200)
    print('body today:', pg.evaluate("S.body[todayISO()]"))
    # receta desde comida
    pg.evaluate("location.hash='#dieta'"); pg.wait_for_timeout(300)
    btn = pg.query_selector('[data-act="meal-recipe"]')
    if btn:
        btn.click(); pg.wait_for_timeout(150); pg.click('[data-act="rc-save"]'); pg.wait_for_timeout(200)
        print('recipes:', pg.evaluate("S.recipes.map(r => r.n)"))
    pg.evaluate("location.hash='#alimentos'"); pg.wait_for_timeout(300)
    pg.click('[data-act="food-tab"][data-v="rec"]'); pg.wait_for_timeout(200)
    pg.screenshot(path=str(OUT / 'recetas.png'))
    pg.click('[data-act="food-tab"][data-v="db"]'); pg.wait_for_timeout(200)
    pg.click('tr.click'); pg.wait_for_timeout(200); pg.screenshot(path=str(OUT / 'ficha.png'))
    pg.keyboard.press('Escape')
    # ajustes: cambiar edad y modo manual
    pg.evaluate("location.hash='#ajustes'"); pg.wait_for_timeout(300)
    pg.click('[data-act="prof-mode"][data-v="manual"]'); pg.wait_for_timeout(200)
    print('calc manual:', pg.inner_text('#calc')[:160].replace('\n', ' | '))
    pg.click('[data-act="prof-mode"][data-v="auto"]'); pg.wait_for_timeout(200)
    # hover tooltip en gráfico de peso
    pg.evaluate("location.hash='#inicio'"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#ch-w').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    box = pg.query_selector('#ch-w svg').bounding_box()
    pg.mouse.move(box['x'] + box['width'] * 0.7, box['y'] + 60); pg.wait_for_timeout(150)
    print('tip:', pg.inner_text('#tip').replace('\n', ' | '))
    pg.screenshot(path=str(OUT / 'hover.png'))
    # export
    with pg.expect_download() as dl:
        pg.click('[data-act="export"]') if pg.query_selector('[data-act="export"]') else (pg.evaluate("location.hash='#ajustes'"), pg.wait_for_timeout(200), pg.click('[data-act="export"]'))
    print('download:', dl.value.suggested_filename)
    # móvil
    m = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); m.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    mp = m.new_page(); mp.on('pageerror', lambda e: errors.append(f'mobile pageerror: {e}'))
    mp.goto(URL); mp.wait_for_timeout(500)
    for r in ['inicio', 'dieta', 'entreno']:
        mp.evaluate(f"location.hash = '#{r}'"); mp.wait_for_timeout(300)
        mp.screenshot(path=str(OUT / f'm-{r}.png'), full_page=True)
    mp.evaluate("location.hash='#dieta'"); mp.wait_for_timeout(200)
    mp.click('.toolbar .btn.pri'); mp.wait_for_timeout(200); mp.fill('#pk-q', 'arepa'); mp.wait_for_timeout(100)
    mp.click('.pk-row'); mp.wait_for_timeout(150); mp.screenshot(path=str(OUT / 'm-picker.png'))
    b.close()

print('\nERRORS:' if errors else '\nSin errores de consola.')
for e in errors: print(' ', e)
