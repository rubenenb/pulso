import json
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve()); errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.set_input_files('#file-import', 'testdata/pulso-menu-ejemplo.json'); pg.wait_for_timeout(800)
    print('resultado:', pg.inner_text('.modal-b').replace('\n', ' | '))
    pg.click('.modal-f .btn.pri'); pg.wait_for_timeout(400)
    print('ruta:', pg.evaluate("location.hash"), '| pestaña:', pg.evaluate("UI.dietTab"), '| día:', pg.evaluate("UI.mnDay"), '| tipo 8 dic:', pg.evaluate("dayType('2026-12-08').t"))
    for d in ['2026-12-07', '2026-12-08']:
        print(d, pg.evaluate(f"(() => {{ const s = solveDay('{d}'), T = s.T, t = s.tot; return Math.round(t.kcal) + '/' + Math.round(T.kcal) + ' kcal · P ' + Math.round(t.p) + '/' + Math.round(T.p) + ' · HC ' + Math.round(t.c) + '/' + Math.round(T.c) + ' · G ' + Math.round(t.fat) + '/' + Math.round(T.fat) + ' · avisos: ' + menuChecks(s).map(c => c.t.replace(/<[^>]+>/g, '')).join(' | '); }})()"))
    print('cantidades 7 dic:', pg.evaluate("solveDay('2026-12-07').rows.map(r => r.f.n.split(/[ ,(]/)[0] + ' ' + r.g + (r.auto ? '' : '*')).join(', ')"))
    pg.screenshot(path='shots7/menu-importado.png', full_page=True)
    with pg.expect_download() as dl: pg.click('[data-act="mn-export"]')
    f = dl.value; path = 'testdata/' + f.suggested_filename; f.save_as(path)
    o = json.load(open(path)); d0 = o['days']['2026-12-07']
    print('exportado:', f.suggested_filename, '| días:', len(o['days']), '| objetivo lun:', d0['objetivo'], '| sesiones lun:', d0['sesiones'][:2], '| des:', d0['meals'].get('des', [])[:2])
    # reimportar lo exportado: las automáticas siguen automáticas
    pg.set_input_files('#file-import', path); pg.wait_for_timeout(700); pg.click('.modal-f .btn.pri'); pg.wait_for_timeout(300)
    print('reimport: fijas', pg.evaluate("mnItems('2026-12-07').filter(i => i.lock).length"), 'de', pg.evaluate("mnItems('2026-12-07').length"))
    b.close()
print('errores:', errs)
