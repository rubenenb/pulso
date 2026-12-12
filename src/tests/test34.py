"""Cenas ligeras (profile.taste.dinner = 'lig'): propuestas sin arroz, pasta, patata ni legumbre y con menos calorías. Ejecutar tras build.py."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

SRC = next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists())
URL = 'file://' + str(SRC / 'dist' / 'Pulso Tracker.html')
errors = []
def ok(c, m):
    print(('  ok  ' if c else '  MAL ') + m)
    if not c: errors.append(m)

WEEK = """
(() => {
  const ws = addD(weekStart(todayISO()), 7), out = [];
  for(let i = 0; i < 7; i++){ const d = addD(ws, i); S.menu[d] = {items: []}; mnPropose(d, true); }
  VER++;
  for(let i = 0; i < 7; i++){ const d = addD(ws, i), s = solveDay(d), cen = s.rows.filter(r => r.it.m === 'cen');
    out.push({d, T: Math.round(s.T.kcal), k: Math.round(s.tot.kcal), p: Math.round(s.tot.p), Tp: Math.round(s.T.p), cenK: Math.round(sumItems(cen.map(r => ({f: r.it.f, g: r.g}))).kcal),
      cen: cen.map(r => r.f.n + ' ' + Math.round(r.g) + ' g'), cats: cen.map(r => r.f.cat), ids: cen.map(r => r.it.f), meals: [...new Set(s.rows.map(r => r.it.m))].length}); }
  return JSON.stringify(out);
})()
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page()
    pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type in ('error',) else None)
    pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.goto(URL); pg.wait_for_timeout(700)
    ok(pg.evaluate("CEN_LIG.every(([n, f]) => f.every(id => FOOD_MAP.has(id)) && !heavyDinner(f))"), 'las plantillas de cena ligera existen en la base y son ligeras')
    # perfil limpio, sin historial que condicione
    pg.evaluate("(() => { S.demo = false; S.days = {}; S.menu = {}; S.tpl = []; S.plan = []; S.workouts = []; S.profile.taste = {}; S.profile.picky = false; S.profile.dislikes = []; S.profile.likes = []; S.profile.skipMeals = []; save(); })()")
    for nombre, pre in [('normal', ""), ('ligera', "S.profile.taste = {dinner: 'lig'}; save();"),
                         ('ligera y come poco variado', "S.profile.taste = {dinner: 'lig', variety: 'poca', veg: 'coc'}; S.profile.picky = true; S.profile.dislikes = ['calabacin', 'brocoli__cocido', 'judias-verdes-vainitas__cocidas', 'tomate__crudo', 'merluza__a-la-plancha']; S.profile.likes = ['salmon__a-la-plancha', 'pollo-pechuga__a-la-plancha', 'huevo__revuelto-tortilla-francesa', 'pan-integral', 'pimiento-rojo', 'aceite-de-oliva-virgen-extra', 'arroz-blanco__cocido', 'copos-de-avena', 'leche-semidesnatada', 'platano', 'yogur-natural', 'ternera-filete-magro__a-la-plancha', 'patata-papa__al-horno', 'pan-de-molde__integral', 'pechuga-de-pavo-fiambre', 'manzana']; save();")]:
        if pre: pg.evaluate(f"(() => {{ {pre} }})()")
        W = json.loads(pg.evaluate(WEEK))
        print(f'--- cena {nombre}')
        for x in W: print(f"   {x['d']}  día {x['k']}/{x['T']} kcal · P {x['p']}/{x['Tp']} · cena {x['cenK']} kcal ({round(100 * x['cenK'] / max(1, x['k']))} %): " + ', '.join(x['cen']))
        share = sum(x['cenK'] for x in W) / max(1, sum(x['k'] for x in W))
        heavy = sum(1 for x in W if any(c in ('cer', 'tub', 'leg', 'pla') for c in x['cats']))
        if nombre == 'normal':
            base = share; ok(heavy >= 4, f'sin la preferencia, la mayoría de las cenas llevan arroz, pasta o patata ({heavy} de 7)')
        else:
            ok(all(x['cen'] for x in W), 'todas las cenas tienen propuesta')
            ok(heavy == 0, f'ninguna cena lleva arroz, pasta, patata ni legumbre ({heavy} de 7)')
            ok(all(any(c in ('car', 'pes', 'mar', 'hue', 'emb') for c in x['cats']) for x in W), 'todas llevan su proteína')
            ok(share < base - 0.04, f'la cena pesa menos en el día ({round(base * 100)} % → {round(share * 100)} %)')
            ok(all(x['k'] <= x['T'] + 5 for x in W), 'ningún día se pasa del máximo')
            ok(sum(1 for x in W if x['k'] >= x['T'] * 0.93) >= 6, f"el día sigue llegando a sus calorías ({sum(1 for x in W if x['k'] >= x['T'] * 0.93)} de 7 días ≥ 93 %)")
            lim = 0.85 if 'poco variado' in nombre else 0.9   # con muy pocos alimentos permitidos cuesta más llegar
            ok(all(x['p'] >= x['Tp'] * lim for x in W), f"y a su proteína (el peor día, {min(round(100 * x['p'] / x['Tp']) for x in W)} %)")
            ok(len(set(tuple(sorted(x['ids'])) for x in W)) >= 3, f"hay variedad de cenas ({len(set(tuple(sorted(x['ids'])) for x in W))} distintas)")
        if nombre == 'ligera y come poco variado':
            bad = [i for x in W for i in x['ids'] if i in ('calabacin', 'brocoli__cocido', 'judias-verdes-vainitas__cocidas', 'tomate__crudo', 'merluza__a-la-plancha')]
            ok(not bad, f'respeta lo que no le gusta ({bad})')
    # la pregunta está en el test de gustos y se guarda
    pg.evaluate("S.profile.taste = {}; save(); location.hash = '#dieta'; UI.dietTab = 'menu'; render(); tasteOpen()"); pg.wait_for_timeout(400)
    ok(pg.locator('[data-act="tg-q"][data-k="dinner"][data-v="lig"]').count() == 1, 'el test de gustos pregunta por la cena')
    b.close()
print('ERRORES:', errors if errors else 'ninguno')
sys.exit(1 if errors else 0)
