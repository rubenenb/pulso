# Entreno por deporte: pestañas General · Carrera · Bici · Natación · Gimnasio
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []; SH = 'shots21'; Path(SH).mkdir(exist_ok=True)
def run(pg, tag, dark=True):
    pg.goto(URL + '#entreno'); pg.wait_for_timeout(600)
    if not dark: pg.evaluate("lookSet('theme', 'light')"); pg.wait_for_timeout(200)
    if tag == 'l':   # zonas y datos de Garmin en algunas sesiones para probar la intensidad, la cadencia, el SWOLF y la potencia
        pg.evaluate("""S.workouts.forEach((w, i) => { if(w.sport !== 'fue'){ w.hz = i % 4 ? [10, 30, 6, 3, 1] : [5, 15, 12, 10, 4]; w.hzm = 'g5'; w.det = Object.assign({}, w.det, w.sport === 'car' ? {cad: 166 + i % 8, up: 60 + i % 90} : w.sport === 'nat' ? {swolf: 44 - (i % 6)} : {np: 190 + i % 40, up: 300 + i % 500}); if(w.sport === 'bic') w.pw = 170 + i % 35; } }); render()"""); pg.wait_for_timeout(300)
    print(tag, 'pestañas:', pg.locator('.sp-tabs button').all_inner_texts())
    for k in ['car', 'bic', 'nat', 'fue']:
        pg.click(f'.sp-tabs button[data-v={k}]'); pg.wait_for_timeout(500)
        txt = pg.inner_text('.main') if pg.locator('.main').count() else pg.inner_text('body')
        print(f'--- {tag} {k}:', ' | '.join(pg.locator('.kpi-h').all_inner_texts())[:300])
        print('    lead:', pg.locator('.lead').inner_text().replace('\n', ' ')[:220])
        print('    marcas:', pg.locator('.rec-r').count(), '| svg:', pg.locator('#ch-sp-vol svg').count(), pg.locator('#ch-sp-tr svg').count(), '| sesiones:', pg.locator('.sess').count(), '| empty:', pg.locator('.empty').count())
        if k == 'fue': print('    gym:', pg.locator('.tbl.gp tbody tr').count(), 'filas ·', pg.locator('.tbl.gp tbody tr').first.inner_text().replace('\n', ' ') if pg.locator('.tbl.gp tbody tr').count() else '', '| grupos:', pg.locator('.mg-r').all_inner_texts())
        pg.screenshot(path=f'{SH}/{tag}-{k}.png', full_page=True)
    pg.click('.sp-tabs button[data-v=all]'); pg.wait_for_timeout(400)
    print(tag, 'general tiene PMC:', pg.locator('#ch-pmc2').count(), '| chip filtro =', pg.evaluate('UI.sport'))
    pg.click('.dist-go[data-v=car]'); pg.wait_for_timeout(300); print(tag, 'clic distancia →', pg.evaluate('UI.trTab'))
    pg.reload(); pg.wait_for_timeout(500); print(tag, 'tras recargar →', pg.evaluate('UI.trTab'), pg.locator('.sp-tabs button.on').inner_text())
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for tag, vp, dark in [('d', {'width': 1440, 'height': 900}, True), ('l', {'width': 1440, 'height': 900}, False), ('m', {'width': 390, 'height': 844}, True)]:
        ctx = b.new_context(viewport=vp, device_scale_factor=1 if tag != 'm' else 2); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        run(pg, tag, dark); ctx.close()
    b.close()
print('errores:', errs)
