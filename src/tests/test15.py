# v15–v18: inicio/dieta sin huecos, comido, compra, batch cooking, platos completos y accesos directos
import subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []; SH = 'shots17'; Path(SH).mkdir(exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8812', '--directory', 'web'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL + '#inicio'); pg.wait_for_timeout(500)
    print('inicio · entreno de hoy:', pg.inner_text('.hoy-r').replace('\n', ' | ')[:220])
    print('inicio · próxima comida:', pg.inner_text('.lead-l .nx').replace('\n', ' | ')[:200] if pg.locator('.lead-l .nx').count() else '—')
    print('kpis:', [t.split('\n')[0] for t in pg.locator('.grid.kpis .kpi').all_inner_texts()])
    # día de descanso sin datos de hoy
    pg.evaluate("S.plan = S.plan.filter(p => p.date !== todayISO()); S.workouts = S.workouts.filter(w => w.date !== todayISO()); S.days[todayISO()] = {items:[]}; save(); render()"); pg.wait_for_timeout(300)
    print('descanso:', pg.inner_text('.hoy-r .rest').replace('\n', ' | ')[:160])
    pg.screenshot(path=f'{SH}/d-inicio.png')
    # menú de hoy y «lo he comido» desde Dieta
    pg.evaluate("UI.dietTab='menu'; UI.mnOff=0; UI.mnDay=todayISO(); location.hash='#dieta'"); pg.wait_for_timeout(400)
    if not pg.evaluate("mnItems(todayISO()).length"): pg.click('[data-act=mn-prop]'); pg.wait_for_timeout(300)
    print('botones comido:', pg.locator('[data-act=mn-eaten]').count())
    pg.click('[data-act=mn-eaten] >> nth=0'); pg.wait_for_timeout(300)
    print('tras comido:', pg.locator('.ate').count(), 'en el diario ·', pg.evaluate("dayItems(todayISO()).length"), 'ítems')
    pg.screenshot(path=f'{SH}/d-menu.png')
    pg.evaluate("UI.dietTab='diario'; CUR=todayISO(); render()"); pg.wait_for_timeout(300)
    print('dieta · próxima:', pg.inner_text('.lead-l .nx').replace('\n', ' | ')[:200])
    n0 = pg.evaluate("dayItems(todayISO()).length")
    if pg.locator('.lead-l .nx [data-act=meal-from-menu]').count():
        pg.click('.lead-l .nx [data-act=meal-from-menu]'); pg.wait_for_timeout(300); print('  lo he comido: ítems', n0, '→', pg.evaluate("dayItems(todayISO()).length"))
    pg.screenshot(path=f'{SH}/d-dieta.png')
    # lista de la compra
    pg.evaluate("UI.dietTab='menu'; UI.mnOff=1; UI.mnDay=null; render()"); pg.click('[data-act=mn-prop-wk]'); pg.wait_for_timeout(500)
    pg.click('[data-act=mn-shop]'); pg.wait_for_timeout(400)
    print('compra secciones:', pg.locator('#shop .shop-g .sub-h').all_inner_texts())
    first = pg.locator('#shop input[data-ch=shop-chk]').first; fid = first.get_attribute('data-id'); first.check(); pg.wait_for_timeout(200)
    print('  marcado:', pg.locator(f'#shop .shop-i.done input[data-id="{fid}"]').count() == 1, '|', pg.inner_text('.shop-n'))
    pg.screenshot(path=f'{SH}/d-compra.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('[data-act=mn-shop]'); pg.wait_for_timeout(300); print('  sigue marcado al reabrir:', pg.locator(f'#shop input[data-id="{fid}"]').is_checked()); pg.keyboard.press('Escape')
    # batch cooking
    pg.click('[data-act=mn-batch]'); pg.wait_for_timeout(400)
    print('batch:', [t.replace('\n', ' ')[:80] for t in pg.locator('#batch .bc-r').all_inner_texts()[:5]], '| táperes', pg.locator('#batch .bc-x').count())
    pg.screenshot(path=f'{SH}/d-batch.png'); pg.click('[data-act=batch-r][data-v=s]'); pg.wait_for_timeout(200); print('  semana entera táperes:', pg.locator('#batch .bc-x').count()); pg.keyboard.press('Escape')
    # plato completo en un ingrediente
    pg.click('.item.mnr [data-act=mn-swap] >> nth=6'); pg.wait_for_timeout(300)
    pg.fill('#swp-q', 'arroz con pollo'); pg.click('[data-act=swp-check]'); pg.wait_for_timeout(300)
    print('arroz con pollo:', pg.inner_text('#swp-res').replace('\n', ' ')[:220])
    pg.fill('#swp-q', 'café con leche'); pg.click('[data-act=swp-check]'); pg.wait_for_timeout(300)
    print('café con leche (uno solo):', pg.inner_text('#swp-res').replace('\n', ' ')[:120])
    pg.fill('#swp-q', 'arroz integral con salmón y brócoli'); pg.click('[data-act=swp-check]'); pg.wait_for_timeout(300)
    print('plato de 3:', pg.inner_text('#swp-res').replace('\n', ' ')[:240]); pg.screenshot(path=f'{SH}/d-plato.png')
    n0 = pg.evaluate("mnItems(UI.mnDay).length"); pg.click('[data-act=swp-go-dish]'); pg.wait_for_timeout(300); print('  ítems del día', n0, '→', pg.evaluate("mnItems(UI.mnDay).length"))
    # comida entera desde texto
    pg.click('[data-act=mn-meal-swap][data-meal=des]'); pg.wait_for_timeout(400)
    pg.fill('#mms-q', '2 huevos con pan integral y aguacate'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    print('desayuno texto:', pg.inner_text('#mms-res').replace('\n', ' ')[:220]); pg.screenshot(path=f'{SH}/d-mms.png')
    pg.click('[data-act=mms-go]'); pg.wait_for_timeout(300); print('  desayuno ahora:', pg.evaluate("mnItems(UI.mnDay).filter(i => i.m === 'des').map(i => FOOD_MAP.get(i.f).n)"))
    # accesos directos (versión web)
    w = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2); w.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    wp = w.new_page(); wp.on('pageerror', lambda e: errs.append(str(e)))
    wp.goto('http://127.0.0.1:8812/?a=comida'); wp.wait_for_timeout(1500); print('?a=comida →', wp.evaluate("location.hash"), '| selector abierto:', wp.locator('#pk-q').count() == 1, '| url:', wp.evaluate("location.search"))
    wp.goto('http://127.0.0.1:8812/?a=menu'); wp.wait_for_timeout(1200); print('?a=menu →', wp.evaluate("location.hash"), wp.evaluate("UI.dietTab"))
    wp.goto('http://127.0.0.1:8812/?a=peso'); wp.wait_for_timeout(1300); print('?a=peso →', wp.evaluate("location.hash"), '| foco en peso:', wp.evaluate("document.activeElement && document.activeElement.id"))
    wp.goto('http://127.0.0.1:8812/?a=dia'); wp.wait_for_timeout(1300); print('?a=dia → modal:', wp.locator('.modal').count())
    wp.goto('http://127.0.0.1:8812/#inicio'); wp.wait_for_timeout(800)
    wp.evaluate("S.plan = S.plan.filter(p => p.date !== todayISO()); S.workouts = S.workouts.filter(w => w.date !== todayISO()); save(); render(); window.scrollTo(0, 900)"); wp.wait_for_timeout(300); wp.screenshot(path=f'{SH}/m-inicio.png')
    b.close()
finally:
    srv.terminate()
print('errores:', errs)
