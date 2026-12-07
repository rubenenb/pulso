# Importar ZIP de TrainingPeaks (CSV dentro, CSV.gz dentro, o solo archivos de entrenos)
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL + '#recuperacion'); pg.wait_for_timeout(500)
    for z in ['WorkoutExport-Prueba-ok.zip', 'WorkoutExport-Prueba-gz.zip', 'WorkoutFiles-Prueba.zip']:
        pg.set_input_files('#file-import', '/tmp/zt/' + z); pg.wait_for_timeout(900)
        print(z, '→', pg.inner_text('.modal').replace('\n', ' ')[:260] if pg.locator('.modal').count() else 'sin modal')
        if pg.locator('.modal').count(): pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    print('plan hoy:', pg.evaluate("planOn(todayISO()).map(p => p.title + ' · ' + p.min + ' min · coach: ' + (p.coach || ''))"))
    b.close()
print('errores:', errs)
