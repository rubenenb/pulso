# Mejores esfuerzos, desacoplamiento e importación de .FIT
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []; SH = 'shots24'; Path(SH).mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for tag, vp in [('d', {'width': 1440, 'height': 900}), ('m', {'width': 390, 'height': 844})]:
        ctx = b.new_context(viewport=vp, device_scale_factor=1 if tag == 'd' else 2); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        pg.goto(URL + '#entreno'); pg.wait_for_timeout(700)
        for k in ['bic', 'car']:
            pg.click(f'.sp-tabs button[data-v={k}]'); pg.wait_for_timeout(500)
            print(tag, k, 'mosaico:', pg.locator('.ef-t').all_inner_texts()[:4])
            print(tag, k, 'curva svg:', pg.locator('#ch-ef svg circle').count(), '| desacop:', pg.locator('.dec-r').count(), pg.locator('.dec-r').first.inner_text().replace('\n', ' ') if pg.locator('.dec-r').count() else '')
            pg.screenshot(path=f'{SH}/{tag}-{k}.png', full_page=True)
        if tag == 'd':
            # sincronización de un archivo real: efortsOf con series
            print('esfuerzos sintéticos:', pg.evaluate("""JSON.stringify(effortsOf('bic', {t:[...Array(3600).keys()], pw:[...Array(3600).keys()].map(t => t < 600 ? 150 : t < 1800 ? 262 : 205), hr:[...Array(3600).keys()].map(t => 120 + Math.min(40, t/60)), v:Array(3600).fill(9)}))"""))
            pg.set_input_files('#file-import', ['testfit/bici.fit', 'testfit/carrera.fit']); pg.wait_for_timeout(1500)
            print('importar .fit:', pg.locator('.modal').inner_text().replace('\n', ' | ')[:500])
            pg.click('.modal [data-act=close-modal]'); pg.wait_for_timeout(300)
            pg.set_input_files('#file-import', ['testfit/WorkoutFileExport.zip']); pg.wait_for_timeout(1500)
            print('zip de .fit (repetido):', pg.locator('.modal').inner_text().replace('\n', ' | ')[:400])
            pg.click('.modal [data-act=close-modal]'); pg.wait_for_timeout(300)
            r = pg.evaluate("(() => { const w = S.workouts.filter(w => w.sk).map(w => [w.sport, w.date, w.min, w.km, w.hr, w.pw, JSON.stringify(w.ef)]); return w; })()")
            for x in r: print('  sesión .fit:', x)
            wid = pg.evaluate("S.workouts.find(w => w.sk && w.sport === 'car').id")
            pg.evaluate(f"openWoDetail('{wid}')"); pg.wait_for_timeout(1200)
            print('detalle .fit gráficas:', pg.locator('#wdd-ts svg').count(), '| esfuerzos:', pg.locator('.wdd-s').filter(has_text='Mejores esfuerzos').inner_text().replace('\n', ' ')[:300] if pg.locator('.wdd-s').filter(has_text='Mejores esfuerzos').count() else 'NO')
            pg.screenshot(path=f'{SH}/detalle-fit.png', full_page=True)
        ctx.close()
    b.close()
print('errores:', errs)
