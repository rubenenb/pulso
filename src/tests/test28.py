"""v30 · perfiles por dispositivo, asistente, tratamiento (Salud), COROS. Ejecutar tras build.py."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

SRC = next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists())
DIST = SRC / 'dist' / 'Pulso Tracker.html'
URL = 'file://' + str(DIST)
OUT = SRC / 'tests' / 'shots28'; OUT.mkdir(exist_ok=True)
COROS = json.loads((SRC / 'tests' / 'testdata' / 'coros-pulso.json').read_text())
errors = []

SEED = """
(() => {
  const t = todayISO(), C = CARE();
  C.on = true; C.arm = 'izq'; C.phone = '986 000 000';
  const L = {id:'m_l', n:'Letrozol', k:'oral', every:1, start:'', hour:'09:00', g:'ai', added:addD(t, -40)};
  const T = {id:'m_t', n:'Trastuzumab', k:'sc', every:21, start:addD(t, -48), hour:'', g:'her2', added:addD(t, -48)};
  const Z = {id:'m_z', n:'Goserelina (Zoladex)', k:'sc', every:28, start:addD(t, -20), hour:'', g:'ofs', added:addD(t, -40)};
  C.meds = [L, T, Z];
  C.appts = [{id:'a1', d:addD(t, 5), t:'Ecocardiograma', h:'10:30', note:''}, {id:'a2', d:addD(t, 12), t:'Consulta de oncología', h:'09:15', note:'llevar la analítica'}];
  const inj = [addD(t, -48), addD(t, -27), addD(t, -6)];
  for(let i = 40; i >= 1; i--){
    const d = addD(t, -i), c = S.check[d] ||= {};
    let last = inj.filter(x => x <= d).pop(), k = last ? diffD(last, d) : 10;
    c.e = k <= 2 ? 2 : k <= 4 ? 3 : 4; if(i % 9 === 0) c.e = 5;
    c.sx = {art: k <= 3 ? 2 : 1, hot: i % 3 === 0 ? 2 : 1, sw: k <= 3 ? 2 : (i % 4 === 0 ? 1 : 0), nau: k === 0 ? 1 : 0};
    if(c.sx.sw) c.swAt = ['pi'];
    if(i % 6 !== 0) (c.dose ||= {})['m_l'] = '09:05';
    if(inj.includes(d)) (c.dose ||= {})['m_t'] = '11:00';
    if(d === addD(t, -20)) (c.dose ||= {})['m_z'] = '11:00';
    const w = 61.2 + Math.sin(i / 3) * 0.3 + (k <= 2 ? 0.6 : 0);
    (S.body[d] ||= {}).w = Math.round(w * 10) / 10;
    if(i % 7 === 0){ S.body[d].ankR = 22.5 + (k <= 3 ? 0.6 : 0); S.body[d].ankL = 22.3 + (k <= 3 ? 0.5 : 0); S.body[d].armL = 27.0 + (40 - i) * 0.08; S.body[d].armR = 26.6; }
    if(i % 2 === 0) S.workouts.push({id:uid('w'), src:'manual', date:d, sport: i % 4 === 0 ? 'fue' : i % 3 === 0 ? 'nat' : 'car', title:'', min: 40, km:'', hr:'', rpe:5, notes:'', ex:[]});
  }
  // hoy: subida de peso y más hinchazón
  const ct = S.check[t] ||= {}; ct.e = 3; ct.sx = {art:1, hot:1, sw:3, nau:0}; ct.swAt = ['pi'];
  (S.body[t] ||= {}).w = 63.4;
  save(); render();
})();
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type in ('error',) else None)
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.goto(URL); pg.wait_for_timeout(700)
    main_sig = pg.evaluate("JSON.stringify({demo:S.demo, n:S.workouts.length, h:S.profile.height})")
    print('principal:', main_sig)
    for r in ['inicio', 'entreno', 'ajustes', 'salud']:
        pg.evaluate(f"location.hash = '#{r}'"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'main_salud_off.png'), full_page=False)
    # perfil nuevo
    pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(300)
    pg.click('[data-act="who-add"]'); pg.wait_for_timeout(150)
    pg.fill('#wa-n', 'Prueba'); pg.click('#wa-ok'); pg.wait_for_timeout(2500)
    print('ls:', pg.evaluate("[localStorage.getItem('pulso.who'), window.PNS, location.href]"))
    print('NS tras crear:', pg.evaluate("NS"), '| demo:', pg.evaluate("S.demo"), '| modal:', pg.evaluate("!!document.querySelector('.modal')"))
    pg.screenshot(path=str(OUT / 'setup.png'))
    pg.click('[data-act="su"][data-k="sex"][data-v="M"]'); pg.fill('#su-age', '28'); pg.fill('#su-h', '165'); pg.fill('#su-w', '61.5')
    pg.click('[data-act="su"][data-k="goals"][data-v="tono"]')
    for k in ['car', 'nat', 'fue']: pg.click(f'[data-act="su"][data-k="sports"][data-v="{k}"]')
    pg.click('[data-act="su"][data-k="watch"][data-v="coros"]')
    pg.check('#su-care'); pg.click('[data-act="su-save"]'); pg.wait_for_timeout(900)
    print('perfil:', pg.evaluate("JSON.stringify({sex:S.profile.sex, age:S.profile.age, h:S.profile.height, sports:S.profile.sports, watch:S.profile.watch, tp:S.profile.tp, care:S.profile.care.on, rate:[S.profile.rateA,S.profile.rateB], prot:S.profile.protKg, water:S.profile.water, route:ROUTE})"))
    pg.evaluate(SEED); pg.wait_for_timeout(300)
    # importar COROS
    r = pg.evaluate("(async () => { const f = new File([%s], 'coros-pulso.json'); const L = await importFiles([f], {silent:true}); save(); render(); return L; })()" % json.dumps(json.dumps(COROS)))
    print('import COROS:', r, '| sesiones coros:', pg.evaluate("S.workouts.filter(w => w.src === 'coros').length"), '| hrv hoy:', pg.evaluate("(S.well[todayISO()]||{}).hrv"))
    for name, route in [('salud', 'salud'), ('inicio', 'inicio'), ('cuerpo', 'cuerpo'), ('entreno', 'entreno'), ('ajustes', 'ajustes')]:
        pg.evaluate(f"location.hash = '#{route}'"); pg.wait_for_timeout(450)
        pg.screenshot(path=str(OUT / f'd_{name}.png'), full_page=True)
    print('alertas:', pg.evaluate("careAlerts().map(a => a.lvl + ': ' + stripTags(a.t))"))
    print('semáforo:', pg.evaluate("JSON.stringify(careLight())"))
    print('estado meds:', pg.evaluate("JSON.stringify(careMeds().map(m => [m.n, medState(m, todayISO())]))"))
    print('ciclo listo:', pg.evaluate("(() => { const c = cycleStats(todayISO()); return c && [c.n, c.ready]; })()"))
    print('tabs entreno:', pg.evaluate("[...document.querySelectorAll('.sp-tabs button')].map(b => b.dataset.v).join(',')") if pg.evaluate("location.hash") == '#entreno' else '')
    pg.evaluate("location.hash = '#salud'"); pg.wait_for_timeout(300)
    pg.click('[data-act="care-report"]'); pg.wait_for_timeout(300)
    rep = pg.input_value('#rep-t'); print('--- informe ---\n' + rep[:1800])
    pg.screenshot(path=str(OUT / 'report.png'))
    pg.click('[data-act="close-modal"]')
    # marcar señal
    pg.click('.fl-d summary'); pg.click('[data-act="fl"][data-k="air"]'); pg.wait_for_timeout(250)
    print('con señal:', pg.evaluate("careAlerts().map(a => a.lvl)"), pg.evaluate("careLight().k"))
    pg.click('[data-act="fl"][data-k="air"]'); pg.wait_for_timeout(200)
    # medicación: editar y añadir
    pg.click('.medl [data-act="med-edit"]'); pg.wait_for_timeout(200); pg.click('[data-act="close-modal"]')
    pg.click('.card [data-act="med-edit"]:not([data-id])'); pg.wait_for_timeout(200)
    pg.fill('#me-n', 'Ácido zoledrónico'); pg.dispatch_event('#me-n', 'input'); pg.wait_for_timeout(100)
    print('preset:', pg.input_value('#me-k'), pg.input_value('#me-e'), pg.inner_text('#me-g')[:60])
    pg.click('[data-act="med-save"]'); pg.wait_for_timeout(200)
    print('meds:', pg.evaluate("careMeds().map(m => m.n + '/' + m.every).join(' · ')"))
    # dosis de hoy
    pg.click('.lead [data-act="dose"][data-id="m_l"]'); pg.wait_for_timeout(200)
    print('letrozol hoy:', pg.evaluate("tookOn(careMeds()[0], todayISO())"))
    # móvil
    pg.set_viewport_size({'width': 390, 'height': 844})
    for name in ['inicio', 'salud']:
        pg.evaluate(f"location.hash = '#{name}'"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f'm_{name}.png'), full_page=True)
    print('nav móvil visible:', pg.evaluate("[...document.querySelectorAll('#nav a')].filter(a => getComputedStyle(a).display !== 'none').map(a => a.getAttribute('href')).join(' ')"))
    pg.set_viewport_size({'width': 1440, 'height': 900})
    # volver al principal y comprobar que no se ha tocado
    pg.evaluate("whoSwitch('main')"); pg.wait_for_timeout(1200)
    print('principal después:', pg.evaluate("JSON.stringify({demo:S.demo, n:S.workouts.length, h:S.profile.height})"), '| NS:', repr(pg.evaluate("NS")), '| igual:', pg.evaluate("JSON.stringify({demo:S.demo, n:S.workouts.length, h:S.profile.height})") == main_sig)
    print('nav principal:', pg.evaluate("[...document.querySelectorAll('#nav a')].map(a => a.getAttribute('href')).join(' ')"))
    pg.evaluate("location.hash = '#ajustes'"); pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT / 'main_ajustes.png'), full_page=True)
    b.close()
print('ERRORES:', errors if errors else 'ninguno')
