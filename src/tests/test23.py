# Tests y zonas: umbrales, tablas de zonas, «Z2» traducido y TSS con umbrales
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []; SH = 'shots23'; Path(SH).mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL + '#entreno'); pg.wait_for_timeout(700)
    print('tarjeta umbrales:', pg.locator('.thr-i').all_inner_texts())
    tss0 = pg.evaluate("(() => { const w = S.workouts.filter(w => w.sport === 'car').slice(-1)[0]; delete w.tss; return [w.title, w.min, w.km, w.hr, Math.round(wTSS(w))]; })()"); print('TSS sin umbral:', tss0)
    # test de carrera
    pg.click('[data-act=thr-test]'); pg.wait_for_timeout(300)
    pg.fill('#thr-dist', '6,4'); pg.fill('#thr-hr20', '168'); pg.wait_for_timeout(200); print('resultado test:', pg.locator('#thr-res').inner_text())
    pg.click('[data-act=thr-save]'); pg.wait_for_timeout(300)
    # bici y natación
    pg.click('[data-act=thr-test]'); pg.wait_for_timeout(200); pg.click('[data-act=thr-tab][data-v=bic]'); pg.wait_for_timeout(200)
    pg.fill('#thr-pw', '250'); pg.fill('#thr-hr', '166'); pg.click('[data-act=thr-save]'); pg.wait_for_timeout(200)
    pg.click('[data-act=thr-test]'); pg.wait_for_timeout(200); pg.click('[data-act=thr-tab][data-v=nat]'); pg.wait_for_timeout(200)
    pg.fill('#thr-t400', '7:20'); pg.fill('#thr-t200', '3:26'); pg.wait_for_timeout(100); print('CSS:', pg.locator('#thr-res').inner_text()); pg.click('[data-act=thr-save]'); pg.wait_for_timeout(300)
    print('umbrales:', pg.evaluate('JSON.stringify(S.profile.thr)'))
    print('TSS con umbral:', pg.evaluate("(() => { const w = S.workouts.filter(w => w.sport === 'car').slice(-1)[0]; return [Math.round(wTSS(w)), thrTSS(w).k]; })()"))
    print('chips Z2:', pg.evaluate("zoneChips('Rodaje en Z2 con 4x1 min Z4 y final Z5b', 'car').replace(/<[^>]+>/g, ' ')"))
    print('chips bici:', pg.evaluate("zoneChips('3x10 min Z3-Z4', 'bic').replace(/<[^>]+>/g, ' ')"))
    print('chips nado:', pg.evaluate("zoneChips('8x100 Z4 desc 15s', 'nat').replace(/<[^>]+>/g, ' ')"))
    pg.screenshot(path=f'{SH}/general.png', full_page=True)
    for k in ['car', 'bic', 'nat']:
        pg.click(f'.sp-tabs button[data-v={k}]'); pg.wait_for_timeout(400)
        print(k, 'zonas:', pg.locator('.zt tbody tr').all_inner_texts()[:7])
        if k == 'car': pg.screenshot(path=f'{SH}/car.png', full_page=True)
    # detalle de una sesión planificada con Z
    pg.evaluate("(() => { S.plan.push({id:'pz', date:addD(todayISO(), 1), sport:'car', title:'Series', desc:'Calentamiento 15 min Z1-Z2, 5x4 min Z4 rec 2 min Z1', min:60}); render(); openPlanDetail('pz'); })()"); pg.wait_for_timeout(300)
    print('plan detalle:', pg.locator('.modal .zcs').inner_text().replace('\n', ' | ') if pg.locator('.modal .zcs').count() else 'NO')
    pg.screenshot(path=f'{SH}/plan.png')
    ctx.close(); b.close()
print('errores:', errs)
