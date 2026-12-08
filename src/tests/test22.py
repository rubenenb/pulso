# Descanso pro: planificador de sueño, VFC tendencia, aviso de enfermedad
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve())
errs = []; SH = 'shots22'; Path(SH).mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for tag, vp in [('d', {'width': 1440, 'height': 900}), ('m', {'width': 390, 'height': 844})]:
        ctx = b.new_context(viewport=vp, device_scale_factor=1 if tag == 'd' else 2); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        pg.goto(URL + '#recuperacion'); pg.wait_for_timeout(800)
        print(tag, 'plan sueño:', pg.locator('.sp3-a').inner_text().replace('\n', ' | ')[:300])
        print(tag, 'rutina:', pg.locator('.wdn li').all_inner_texts()[:6])
        print(tag, 'reloj svg:', pg.locator('#ch-sclock svg rect[rx]').count(), '| vfc:', pg.locator('.hv-st').inner_text().replace('\n', ' ') if pg.locator('.hv-st').count() else 'sin', '| resp svg:', pg.locator('#ch-resp svg').count())
        print(tag, 'aviso enfermedad (demo):', pg.locator('.nudge.ill').count())
        pg.screenshot(path=f'{SH}/{tag}-recup.png', full_page=True)
        # simula una noche con señales de infección
        pg.evaluate("""(() => { const t = todayISO(), w = S.well[t] || (S.well[t] = {}); const r = avgOf(wellVals('rhr', addD(t,-2), 30).map(p=>p.y)); w.rhr = Math.round(r + 7); w.resp = 15.6; w.skinT = 0.7; w.hrv = 45; render(); })()""")
        pg.wait_for_timeout(300)
        print(tag, 'aviso:', pg.locator('.nudge.ill').inner_text()[:260] if pg.locator('.nudge.ill').count() else 'NO')
        pg.goto(URL + '#inicio'); pg.wait_for_timeout(500); print(tag, 'en inicio:', pg.locator('.nudge.ill').count())
        # mañana entreno temprano → se levanta antes
        pg.evaluate("""(() => { S.profile.trainT = {wd:'06:00', we:'08:00'}; const d1 = addD(todayISO(), 1); if(!planOn(d1).length) S.plan.push({id:'pt', date:d1, sport:'nat', title:'Natación', min:60}); })()""")
        print(tag, 'sueño con entreno a las 6:', pg.evaluate("(() => { const s = sleepNeed(todayISO()); return [m2hm(s.bed), m2hm(s.wake), s.wakeWhy]; })()"))
        ctx.close()
    b.close()
print('errores:', errs)
