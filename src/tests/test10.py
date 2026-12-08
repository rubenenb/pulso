import datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve()); errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL); pg.wait_for_timeout(700)
    # datos extra: zonas, VO2máx, predicciones, hábitos con efecto, carrera
    pg.evaluate("""(() => { const t = todayISO();
      S.workouts.forEach((w, i) => { if(w.sport !== 'fue' && w.min) { const m = w.min; w.hz = i % 3 ? [m*0.35, m*0.4, m*0.12, m*0.08, 0, 0, 0] : [m*0.2, m*0.3, m*0.25, m*0.15, m*0.07, m*0.03, 0]; w.hzm = 'tp'; } });
      for(let i = 0; i < 120; i++){ const d = addD(t, -i); (S.well[d] ||= {}).vo2run = r1(52.5 - i * 0.012 + (i % 5) * 0.05); if(i % 2 === 0) S.well[d].vo2bike = r1(55.8 - i * 0.01); }
      S.sync.pred = {t5k:1290, t10k:2700, half:6000, mar:12900, date:t};
      for(let i = 1; i <= 60; i++){ const d = addD(t, -i), alc = i % 5 === 0, c = S.check[d] ||= {}; c.tags = alc ? ['alc'] : (i % 7 === 0 ? ['movil'] : []);
        const n = addD(d, 1); if(S.well[n] && S.well[n].hrv != null && alc){ S.well[n].hrv = Math.round(S.well[n].hrv * 0.86); S.well[n].sleepScore = Math.max(40, (S.well[n].sleepScore || 75) - 8); } }
      S.profile.raceName = 'Media de prueba'; S.profile.raceDate = addD(t, 40); S.profile.raceKind = '703';
      save(); render(); })()""")
    pg.wait_for_timeout(300)
    # 1. Inicio + informe
    print('1 botón Tu día:', pg.locator('[data-act="morning"]').count(), '| hábitos en inicio:', pg.locator('.hb .chip').count())
    print('  sueño KPI:', pg.locator('.kpi', has_text='Sueño').inner_text().replace('\n', ' | ')[:140])
    pg.click('[data-act="morning"]'); pg.wait_for_timeout(300)
    print('  informe:', pg.inner_text('.modal-b')[:600].replace('\n', ' | '))
    pg.screenshot(path='shots10/informe.png'); pg.click('.modal-f .btn.pri'); pg.wait_for_timeout(200)
    # 2. Entreno
    pg.evaluate("location.hash = '#entreno'"); pg.wait_for_timeout(500)
    print('2 carga:', pg.inner_text('#carga')[:700].replace('\n', ' | '))
    print('  proyección dibujada:', pg.locator('#ch-proj svg').count(), '| VO2:', pg.locator('#ch-vo2 svg').count(), '| reparto:', pg.inner_text('.iz')[:160].replace('\n', ' '))
    pg.locator('#carga').scroll_into_view_if_needed(); pg.wait_for_timeout(200); pg.screenshot(path='shots10/entreno-carga.png')
    pg.locator('#combustible').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    print('  combustible:', pg.inner_text('#combustible')[:500].replace('\n', ' | '))
    pg.screenshot(path='shots10/entreno-combustible.png')
    # test de sudoración
    pg.click('[data-act="sweat-new"]'); pg.wait_for_timeout(200)
    pg.fill('#sw-m', '75'); pg.fill('#sw-a', '108.6'); pg.fill('#sw-b', '107.5'); pg.fill('#sw-w', '500'); pg.fill('#sw-t', '22'); pg.wait_for_timeout(100)
    print('  test:', pg.inner_text('#sw-r')); pg.click('[data-act="sweat-save"]'); pg.wait_for_timeout(300)
    print('  tasa carrera ahora:', pg.evaluate("sweatRate('car')"), '| hidratación 2 h carrera:', pg.evaluate("hydration({sport:'car', min:120})"))
    # 3. Recuperación
    pg.evaluate("location.hash = '#recuperacion'"); pg.wait_for_timeout(500)
    print('3 sueño:', pg.locator('.card', has_text='Planificador de sueño').inner_text()[:200].replace('\n', ' | '))
    print('  hábitos:', pg.locator('.card', has_text='Hábitos y recuperación').inner_text()[:300].replace('\n', ' | '))
    pg.locator('.card', has_text='Hábitos y recuperación').scroll_into_view_if_needed(); pg.screenshot(path='shots10/habitos.png')
    # 4. Dieta: hidratos por comida, micronutrientes y escribir
    pg.evaluate("location.hash = '#dieta'"); pg.wait_for_timeout(500)
    print('4 chips HC:', [x[:40] for x in pg.locator('.meal-h .cc').all_inner_texts()])
    print('  micro:', pg.locator('.card', has_text='Micronutrientes clave').inner_text()[:300].replace('\n', ' | '))
    pg.screenshot(path='shots10/dieta.png', full_page=True)
    n0 = pg.evaluate("dayItems(CUR).length")
    pg.click('[data-act="tx-open"]'); pg.wait_for_timeout(200)
    pg.fill('#tx-in', '80 g de avena, un plátano y 250 ml de leche sin lactosa, 2 huevos, 1 cucharada de aceite de oliva, pechuga de pollo 150g, cosa rara'); pg.wait_for_timeout(500)
    print('  interpretado:', [ (r[0], r[1]) for r in pg.evaluate("TX.rows.map(r => [r.f ? r.f.n + (r.f.v ? ' · ' + r.f.v : '') : 'NO: ' + r.name, r.g])")])
    pg.screenshot(path='shots10/escribir.png')
    pg.click('#tx-add'); pg.wait_for_timeout(300)
    print('  añadidos:', pg.evaluate("dayItems(CUR).length") - n0)
    # 5. menú: el cálculo sigue funcionando
    print('5 menú ejemplo:', pg.evaluate("(() => { const d = Object.keys(S.menu)[0]; if(!d) return 'sin menú'; const s = solveDay(d); return Math.round(s.tot.kcal) + '/' + Math.round(s.T.kcal) + ' kcal, HC ' + Math.round(s.tot.c) + '/' + Math.round(s.T.c); })()"))
    # 6. Ajustes
    pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(400)
    pg.locator('#rutina').scroll_into_view_if_needed(); pg.screenshot(path='shots10/ajustes-rutina.png')
    pg.locator('#rutina input[data-k="wake"]').fill('06:30'); pg.locator('#rutina input[data-k="wake"]').dispatch_event('change'); pg.wait_for_timeout(100)
    print('6 wake:', pg.evaluate("S.profile.wake"), '| cama esta noche:', pg.evaluate("(() => { const s = sleepNeed(todayISO()); return s.bed != null ? m2hm(s.bed) : null })()"))
    # 7. móvil
    m = b.new_context(viewport={'width': 390, 'height': 844}); m.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    mp = m.new_page(); mp.on('pageerror', lambda e: errs.append('M ' + str(e)))
    mp.goto(URL + '#entreno'); mp.wait_for_timeout(700); mp.locator('#carga').scroll_into_view_if_needed(); mp.screenshot(path='shots10/m-carga.png')
    mp.evaluate("location.hash = '#dieta'"); mp.wait_for_timeout(500); mp.screenshot(path='shots10/m-dieta.png', full_page=True)
    mp.evaluate("location.hash = '#inicio'"); mp.wait_for_timeout(400); mp.click('[data-act="morning"]'); mp.wait_for_timeout(300); mp.screenshot(path='shots10/m-informe.png')
    b.close()
print('errores:', errs)
