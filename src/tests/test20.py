# Calorías según el entreno de cada día y margen «un poco por debajo»
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []; SH = 'shots19'; Path(SH).mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL + '#entreno'); pg.wait_for_timeout(500)
    print('perfil:', pg.evaluate("JSON.stringify({perio:S.profile.perio, under:S.profile.under, pv:S.profile.pv, mode:S.profile.mode})"))
    rows = pg.evaluate("""Array.from({length:7}, (_, i) => { const d = addD(weekStart(todayISO()), i), T = targets(d, null, true), pl = planOn(d).concat(workoutsOn(d)); return d.slice(5) + ' ' + T.type + ' · ' + Math.round(T.kcal) + ' kcal (media ' + Math.round(T.perio.avg) + ' ' + (T.perio.delta >= 0 ? '+' : '') + Math.round(T.perio.delta) + ' −' + Math.round(T.perio.und) + ') HC ' + Math.round(T.c) + ' · ' + pl.map(x => (x.title || x.sport) + ' ' + planMinOf(x) + 'min').join(', '); })""")
    for r in rows: print(' ', r)
    print('media semana:', pg.evaluate("Math.round(Array.from({length:7}, (_, i) => targets(addD(weekStart(todayISO()), i), null, true).kcal).reduce((a,b) => a+b, 0) / 7)"))
    pg.evaluate("S.profile.under = 0; save()"); print('sin margen, hoy:', pg.evaluate("Math.round(targets(todayISO(), null, true).kcal)"))
    pg.evaluate("S.profile.perio = false; save()"); print('sin ajuste por entreno, hoy:', pg.evaluate("Math.round(targets(todayISO(), null, true).kcal)"))
    pg.evaluate("S.profile.perio = true; S.profile.under = 150; save(); location.hash='#ajustes'"); pg.wait_for_timeout(400)
    pg.locator('.perio').scroll_into_view_if_needed(); pg.screenshot(path=f'{SH}/d-ajustes-perio.png')
    pg.click('[data-act=set-under][data-v="250"]'); pg.wait_for_timeout(200); print('margen 250 →', pg.evaluate("S.profile.under"), '| aplicado hoy:', pg.evaluate("Math.round(targets(todayISO(), null, true).perio.und)"))
    pg.evaluate("location.hash='#dieta'"); pg.wait_for_timeout(400); pg.click('.lead-l .lead-k .info'); pg.wait_for_timeout(200); print('explicación:', pg.inner_text('#tip').replace('\n', ' | ')[:400])
    b.close()
print('errores:', errs)
