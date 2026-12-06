import json, datetime as dt
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(Path('dist/Pulso Tracker.html').resolve()); errs = []
hoy = dt.date.today(); D = lambda n: (hoy + dt.timedelta(days=n)).isoformat()
garmin = Path('/tmp/pulso_t/garmin-pulso.json').read_text()
tp = ('Title,WorkoutType,WorkoutDescription,PlannedDuration,PlannedDistanceInMeters,WorkoutDay,CoachComments,DistanceInMeters,TimeTotalInHours,HeartRateAverage,TSS\n'
      f'Rodillo umbral,Bike,3x12,1.5,,{D(0)},Cadencia alta,45000,1.48,141,90\n'
      f'Rodaje Z2,Run,45 min Z2,0.75,,{D(1)},,,,,\n'
      f'Series piscina,Swim,10x100,1,,{D(2)},,,,,\n')
FAKE = """
window.__perm = 'granted'; window.__files = {};
window.__setFile = (name, text, lm) => { window.__files[name] = {text, lm: lm || Date.now()}; };
window.__handle = {name:'Pulso', kind:'directory',
  async *entries(){ for(const [n, f] of Object.entries(window.__files)) yield [n, {kind:'file', getFile: async () => new File([f.text], n, {lastModified:f.lm})}]; },
  queryPermission: async () => window.__perm, requestPermission: async () => (window.__perm = 'granted')};
window.showDirectoryPicker = async () => window.__handle;
try{ localStorage.setItem('pulso.guide','1') }catch(e){}
"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script(FAKE)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'DataCloneError' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("([g]) => { __setFile('garmin-pulso.json', g, 1000); __setFile('notas.txt', 'hola', 1000); __setFile('pulso-copia-2026-12-01.json', '{\"profile\":{}}', 1000); }", [garmin])
    pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(300)
    pg.screenshot(path='shots8/ajustes-sin-carpeta.png', clip={'x':0,'y':0,'width':1440,'height':900})
    pg.locator('#conexiones').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    pg.click('[data-act="dir-pick"]'); pg.wait_for_timeout(900)
    print('1 toast:', pg.inner_text('.toast') if pg.locator('.toast').count() else '-')
    print('  demo:', pg.evaluate("S.demo"), '| días well:', pg.evaluate("Object.keys(S.well).length"), '| sesiones garmin:', pg.evaluate("S.workouts.filter(w => w.src === 'garmin').map(w => w.date + ' ' + w.sport + ' ' + w.min + 'min tss ' + w.tss)"), '| archivos vistos:', pg.evaluate("Object.keys(S.sync.files)"))
    print('  estado garmin:', pg.evaluate("S.sync.gStatus"), '| peso hoy:', pg.evaluate("S.body[todayISO()] && S.body[todayISO()].w"))
    pg.locator('#conexiones').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    pg.screenshot(path='shots8/ajustes-carpeta.png')
    pg.evaluate("syncDir(true)"); pg.wait_for_timeout(500)
    print('2 sin cambios:', pg.inner_text('.toast'))
    # TrainingPeaks guardado en la carpeta: la sesión de bici de hoy llega también de Garmin → sin duplicar
    pg.evaluate("([t]) => __setFile('workouts_tp.csv', t, 2000)", [tp]); pg.evaluate("syncDir()"); pg.wait_for_timeout(700)
    print('3 toast:', pg.inner_text('.toast'))
    print('  sesiones hoy:', pg.evaluate("S.workouts.filter(w => w.date === todayISO()).map(w => w.src + ' ' + w.sport + ' ' + w.min)"), '| ayer:', pg.evaluate("S.workouts.filter(w => w.date === addD(todayISO(), -1)).map(w => w.src + ' ' + w.sport)"), '| plan:', pg.evaluate("S.plan.map(p => p.date + ' ' + p.sport)"))
    # Garmin vuelve a sincronizar: no reaparece la bici duplicada
    o = json.loads(garmin); o['status'] = {'ok': False, 'last': dt.datetime.now().isoformat(timespec='seconds'), 'error': 'sesión caducada'}
    pg.evaluate("([g]) => __setFile('garmin-pulso.json', g, 3000)", [json.dumps(o)]); pg.evaluate("syncDir()"); pg.wait_for_timeout(700)
    print('4 bici hoy tras resync:', pg.evaluate("S.workouts.filter(w => w.date === todayISO()).map(w => w.src + ' ' + w.sport)"), '| gStatus ok:', pg.evaluate("S.sync.gStatus.ok"))
    pg.evaluate("location.hash = '#inicio'"); pg.wait_for_timeout(400)
    print('  avisos inicio:', [t[:90] for t in pg.locator('#main .nudge').all_inner_texts()])
    pg.screenshot(path='shots8/inicio-avisos.png')
    # nueva sesión del navegador: permiso pendiente → aviso con botón
    pg.evaluate("__perm = 'prompt'; DIR_ST = 'prompt'; render()"); pg.wait_for_timeout(300)
    print('5 aviso permiso:', pg.locator('[data-act="dir-grant"]').count(), '| pie:', pg.inner_text('#side-foot').replace('\n', ' · '))
    o['status'] = {'ok': True, 'last': dt.datetime.now().isoformat(timespec='seconds'), 'days': 4}
    pg.evaluate("([g]) => __setFile('garmin-pulso.json', g, 4000)", [json.dumps(o)])
    pg.click('#main [data-act="dir-grant"]'); pg.wait_for_timeout(800)
    print('  tras dar acceso:', pg.evaluate("DIR_ST"), '| gStatus ok:', pg.evaluate("S.sync.gStatus.ok"), '| avisos:', [t[:60] for t in pg.locator('#main .nudge').all_inner_texts()])
    # desconectar
    pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(300)
    pg.click('[data-act="dir-forget"]'); pg.wait_for_timeout(200); pg.click('#cf-yes'); pg.wait_for_timeout(300)
    print('6 desconectada:', pg.evaluate("DIR === null && !S.sync.dirName"), '| botón elegir:', pg.locator('[data-act="dir-pick"]').count())
    # navegador sin acceso a carpetas
    ctx2 = b.new_context(viewport={'width': 390, 'height': 844}); ctx2.add_init_script("try{ localStorage.setItem('pulso.guide','1') }catch(e){} delete window.showDirectoryPicker;")
    p2 = ctx2.new_page(); p2.on('pageerror', lambda e: errs.append(str(e)))
    p2.goto(URL + '#ajustes'); p2.wait_for_timeout(600)
    print('7 sin API:', p2.inner_text('.sync')[:110].replace('\n', ' '))
    p2.locator('#conexiones').scroll_into_view_if_needed(); p2.screenshot(path='shots8/m-ajustes.png')
    b.close()
print('errores:', errs)
