from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).parent
URL = 'file://' + str(ROOT / 'dist' / 'Pulso Tracker.html')
OUT = ROOT / 'shots3'; OUT.mkdir(exist_ok=True)
TD = ROOT / 'testdata'
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.goto(URL); pg.wait_for_timeout(700)
    print('demo: well', pg.evaluate("Object.keys(S.well).length"), 'plan', pg.evaluate("S.plan.length"), 'workouts', pg.evaluate("S.workouts.length"))
    print('readiness hoy:', pg.evaluate("JSON.stringify(readiness(todayISO()))")[:300])
    for r in ['inicio', 'recuperacion', 'entreno', 'dieta', 'cuerpo', 'ajustes']:
        pg.evaluate(f"location.hash = '#{r}'"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f'{r}.png'), full_page=True)
    # hover banda proyección
    pg.evaluate("location.hash='#cuerpo'"); pg.wait_for_timeout(400)
    box = pg.query_selector('#ch-wb svg').bounding_box()
    pg.mouse.move(box['x'] + box['width'] * 0.9, box['y'] + 80); pg.wait_for_timeout(150)
    print('tip proyección:', pg.inner_text('#tip').replace('\n', ' | '))
    # semana: navegación
    pg.evaluate("location.hash='#entreno'"); pg.wait_for_timeout(300)
    pg.click('[data-act="wk-next"]'); pg.wait_for_timeout(200)
    print('semana siguiente chips plan:', pg.evaluate("document.querySelectorAll('.wchip.plan').length"))
    pg.click('[data-act="wk-now"]'); pg.wait_for_timeout(200)
    pg.click('.wd.today'); pg.wait_for_timeout(300)
    print('goto-day ->', pg.evaluate("location.hash"), pg.evaluate("CUR"))
    # importar archivos reales (borra el ejemplo)
    pg.evaluate("location.hash='#ajustes'"); pg.wait_for_timeout(300)
    pg.set_input_files('#file-import', [str(TD / 'workouts.csv'), str(TD / 'metrics.csv'), str(TD / 'garmin-pulso.json')])
    pg.wait_for_timeout(900)
    print('modal import:', pg.inner_text('.modal-b').replace('\n', ' | '))
    pg.screenshot(path=str(OUT / 'import-modal.png'))
    pg.click('.modal-f .btn.pri'); pg.wait_for_timeout(300)
    print('tras import: demo', pg.evaluate("S.demo"), 'workouts', pg.evaluate("S.workouts.length"), 'plan', pg.evaluate("S.plan.length"), 'well', pg.evaluate("Object.keys(S.well).length"), 'body', pg.evaluate("Object.keys(S.body).length"))
    print('tp desc multilinea:', repr(pg.evaluate("S.workouts.find(w => w.title==='Rodillo 3x12 umbral').desc")))
    print('brick ->', pg.evaluate("S.plan.find(p => p.title==='Brick').sport"), '| dayType mañana:', pg.evaluate("dayType(addD(todayISO(),1)).t"), '| hoy:', pg.evaluate("dayType(todayISO()).t"))
    # reimport idempotente
    pg.set_input_files('#file-import', [str(TD / 'workouts.csv')]); pg.wait_for_timeout(600)
    pg.click('.modal-f .btn.pri'); pg.wait_for_timeout(200)
    print('reimport workouts:', pg.evaluate("S.workouts.length"), 'plan', pg.evaluate("S.plan.length"))
    for r in ['inicio', 'recuperacion', 'entreno']:
        pg.evaluate(f"location.hash = '#{r}'"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f'real-{r}.png'), full_page=True)
    # descarga script
    pg.evaluate("location.hash='#ajustes'"); pg.wait_for_timeout(300)
    with pg.expect_download() as dl:
        pg.click('[data-act="dl-garmin"]')
    path = dl.value.path(); txt = Path(path).read_text()
    print('script descargado:', dl.value.suggested_filename, len(txt), 'bytes', 'OK' if txt.startswith('#!/usr/bin/env python3') else 'MAL')
    with pg.expect_download() as dl2:
        pg.click('[data-act="export-foods"]')
    print('foods export:', dl2.value.suggested_filename)
    # móvil
    m = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); m.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    mp = m.new_page(); mp.on('pageerror', lambda e: errors.append(f'mobile pageerror: {e}'))
    mp.goto(URL); mp.wait_for_timeout(600)
    for r in ['inicio', 'recuperacion']:
        mp.evaluate(f"location.hash = '#{r}'"); mp.wait_for_timeout(500)
        mp.screenshot(path=str(OUT / f'm-{r}.png'), full_page=True)
    b.close()
print('\nERRORS:' if errors else '\nSin errores de consola.')
for e in errors[:20]: print(' ', e)
