import json
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve()); errs = []
streams = json.loads(Path('/tmp/pulso_d/actividades/222.json').read_text())
g = json.loads(Path('/tmp/pulso_d/garmin-pulso.json').read_text())
det = g['activities'][-1]['det']
def run(viewport, tag):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = b.new_context(viewport=viewport); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(tag + str(e))); pg.on('console', lambda m: errs.append(tag + m.text) if m.type == 'error' else None)
        pg.goto(URL + '#entreno'); pg.wait_for_timeout(700)
        # una salida en bici de los datos de ejemplo, enlazada a una actividad de Garmin con su detalle
        wid = pg.evaluate("""([det, st]) => { const w = S.workouts.filter(x => x.sport === 'bic' && x.min >= 80).sort((a, b) => a.date < b.date ? 1 : -1)[0];
            w.gid = '222'; w.det = det; w.hz = [20, 45, 18, 7, 2]; w.hzm = 'g5'; w.time = '09:15'; w.pw = 205; w.hr = 134; save(); return kvSet('act:222', st).then(() => w.id); }""", [det, streams])
        pg.evaluate("render()"); pg.wait_for_timeout(300)
        pg.click(f'.sess[data-id="{wid}"]'); pg.wait_for_timeout(1200)
        if tag == 'D:':
            print('cabecera:', pg.inner_text('.wdd-h').replace('\n', ' | '))
            print('KPIs:', ' || '.join(x.replace('\n', ' ') for x in pg.locator('.wdd .lk').all_inner_texts()))
            print('secciones:', [x.split('\n')[0] for x in pg.locator('.wdd-s .sub-h').all_inner_texts()])
            print('gráficas:', pg.locator('#wdd-ts svg').count(), '| paneles:', pg.locator('#wdd-ts .tsc-n').all_inner_texts(), '| vueltas:', pg.locator('#wdd-streams tbody tr').count())
            box = pg.locator('#wdd-ts svg').bounding_box(); pg.mouse.move(box['x'] + box['width'] * 0.55, box['y'] + 60); pg.wait_for_timeout(200)
            print('tooltip:', pg.inner_text('#tip').replace('\n', ' | ') if pg.locator('#tip').count() else '-')
            print('comparación:', pg.locator('.wdd-s', has_text='Frente a sesiones parecidas').inner_text()[:260].replace('\n', ' | '))
            pg.screenshot(path='shots11/detalle.png')
            pg.locator('#wdd-ts').scroll_into_view_if_needed(); pg.wait_for_timeout(150); pg.screenshot(path='shots11/detalle-graficas.png')
            pg.click('[data-act="wo-detail-edit"]'); pg.wait_for_timeout(300); print('editar abre:', pg.inner_text('.modal-h')[:40] if pg.locator('.modal-h').count() else pg.evaluate("MODAL && MODAL.el.querySelector('h3,h2') ? MODAL.el.querySelector('h3,h2').textContent : '?'"))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
            # sesión sin detalle de Garmin y de fuerza
            sid = pg.evaluate("S.workouts.find(x => x.sport === 'fue' && (x.ex || []).length).id")
            pg.evaluate("location.hash = '#inicio'"); pg.wait_for_timeout(300); pg.evaluate(f"openWoDetail('{sid}')"); pg.wait_for_timeout(400)
            print('fuerza:', pg.locator('.wdd-s', has_text='Fuerza').inner_text()[:200].replace('\n', ' | '))
            pg.screenshot(path='shots11/detalle-fuerza.png')
        else:
            pg.screenshot(path='shots11/m-detalle.png'); pg.locator('#wdd-ts').scroll_into_view_if_needed(); pg.wait_for_timeout(150); pg.screenshot(path='shots11/m-detalle-graficas.png')
        b.close()
run({'width': 1440, 'height': 900}, 'D:')
run({'width': 390, 'height': 844}, 'M:')
print('errores:', errs)
