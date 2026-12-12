"""Solo o en salsa: preparaciones en el menú y el diario, calorías añadidas y lista de la compra. Ejecutar tras build.py."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

SRC = next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists())
URL = 'file://' + str(SRC / 'dist' / 'Pulso Tracker.html')
OUT = SRC / 'tests' / 'shots33'; OUT.mkdir(exist_ok=True)
errors = []
def ok(c, m):
    print(('  ok  ' if c else '  MAL ') + m)
    if not c: errors.append(m)

SEED = """
(() => {
  const t = todayISO();
  S.demo = false; S.days = {}; S.menu = {}; S.shop = {};
  S.profile.sex = 'H'; S.profile.age = 30; S.profile.height = 178; (S.body[t] ||= {}).w = 76;
  S.menu[t] = {items: []};
  mnPush(t, 'alm', 'pollo-muslo__asado-sin-piel'); mnPush(t, 'alm', 'arroz-blanco__cocido'); mnPush(t, 'alm', 'brocoli__cocido');
  mnPush(t, 'cen', 'merluza__a-la-plancha'); mnPush(t, 'cen', 'patata-papa__cocida'); mnPush(t, 'cen', 'atun-en-lata__al-natural');
  mnPush(t, 'des', 'copos-de-avena'); mnPush(t, 'des', 'leche-semidesnatada');
  save(); UI.dietTab = 'menu'; UI.mnOff = 0; UI.mnDay = t; location.hash = '#dieta'; render();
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
    miss = pg.evaluate("[...new Set(PREPS.flatMap(P => P.ing.map(i => i[0])))].filter(id => !FOOD_MAP.has(id))")
    ok(miss == [], f'todos los ingredientes de las salsas están en la base ({miss})')
    print('kcal por 100 g:', pg.evaluate("JSON.stringify(Object.fromEntries(PREPS.map(P => [P.id, Math.round(prepExtra(P).kcal)])))"))
    ok(pg.evaluate("PREPS.every(P => { const k = prepExtra(P).kcal; return k >= 15 && k <= 140; })"), 'las calorías añadidas son razonables (15–140 kcal por 100 g)')
    pg.evaluate(SEED); pg.wait_for_timeout(500)
    g = pg.evaluate("JSON.stringify({pollo: prepGroup(FOOD_MAP.get('pollo-muslo__asado-sin-piel')), arroz: prepGroup(FOOD_MAP.get('arroz-blanco__cocido')), bro: prepGroup(FOOD_MAP.get('brocoli__cocido')), atun: prepGroup(FOOD_MAP.get('atun-en-lata__al-natural')), avena: prepGroup(FOOD_MAP.get('copos-de-avena')), leche: prepGroup(FOOD_MAP.get('leche-semidesnatada')), crudo: prepGroup(FOOD_MAP.get('arroz-blanco__crudo'))})")
    print('grupos:', g); g = json.loads(g)
    ok(g == {'pollo': 'car', 'arroz': 'hc', 'bro': 'ver', 'atun': None, 'avena': None, 'leche': None, 'crudo': None}, 'solo se ofrece salsa donde tiene sentido')
    ok(pg.locator('.prep-b').count() == 5, f"botones de preparación en el menú: {pg.locator('.prep-b').count()} (pollo, arroz, brócoli, merluza, patata)")
    before = json.loads(pg.evaluate("JSON.stringify((() => { const s = solveDay(todayISO()); return {k: s.tot.kcal, T: s.T.kcal, g: s.rows.find(r => r.it.f.startsWith('pollo')).g}; })())"))
    n0 = pg.evaluate("[...FOOD_MAP.values()].length")
    # abrir y elegir salsa de vino
    pg.locator('.prep-b').first.click(); pg.wait_for_timeout(250)
    ok(pg.locator('.prep-o').count() >= 10, f"opciones para la carne: {pg.locator('.prep-o').count()}")
    pg.screenshot(path=str(OUT / 'hoja.png'))
    pg.click('.prep-o[data-p="vino"]'); pg.wait_for_timeout(400)
    st = json.loads(pg.evaluate("JSON.stringify((() => { const t = todayISO(), s = solveDay(t), r = s.rows.find(r => r.it.f.startsWith('pollo')); return {f: r.it.f, n: r.f.n, v: r.f.v, base: r.f.base, k100: r.f.kcal, b100: FOOD_MAP.get(r.f.base).kcal, g: r.g, k: s.tot.kcal, T: s.T.kcal, has: FOOD_MAP.has(r.it.f), n1: [...FOOD_MAP.values()].length}; })())"))
    print('tras elegir:', st)
    ok(st['f'] == 'pollo-muslo__asado-sin-piel@vino' and st['n'] == 'Pollo, muslo en salsa de vino', 'el alimento pasa a ser el plato en salsa de vino')
    ok(40 <= st['k100'] - st['b100'] <= 65, f"suma {st['k100'] - st['b100']:.0f} kcal por 100 g")
    ok(st['k'] <= st['T'] + 5, 'el día sigue sin pasarse del máximo')
    ok(st['has'] and st['n1'] == n0, 'el plato no ensucia la base de alimentos ni el buscador')
    ok('Pollo, muslo en salsa de vino' in pg.locator('.mn-meals').inner_text(), 'el menú muestra el plato')
    ok(pg.locator('.prep-b.on').count() == 1 and 'kcal de la preparación' in pg.locator('.prep-b.on').inner_text(), 'la fila indica las calorías de la preparación')
    pg.screenshot(path=str(OUT / 'menu.png'))
    # pasta/arroz y verdura
    pg.evaluate("(() => { const t = todayISO(); mnItems(t).find(i => i.f === 'arroz-blanco__cocido').f = 'arroz-blanco__cocido@verduras'; mnItems(t).find(i => i.f === 'merluza__a-la-plancha').f = 'merluza__a-la-plancha@verde'; save(); render(); })()"); pg.wait_for_timeout(300)
    # lista de la compra
    shop = json.loads(pg.evaluate("JSON.stringify(shopList(weekStart(todayISO())).map(a => [a.f.id, Math.round(a.g)]))"))
    ids = dict(shop); print('compra:', shop)
    ok('pollo-muslo__asado-sin-piel' in ids and not any('@' in k for k in ids), 'la compra lleva el alimento base, no el plato')
    ok(all(k in ids for k in ['vino-tinto', 'cebolla', 'ajo', 'aceite-de-oliva-virgen-extra', 'vino-blanco', 'zanahoria', 'pimiento-rojo']), 'y los ingredientes de las salsas')
    snap = json.loads(pg.evaluate("JSON.stringify((save(), S.shop[weekStart(todayISO())] || []).map(x => x.n))"))
    ok('Vino tinto' in snap and 'Pollo, muslo' in snap, 'lo que lee la app de la compra incluye el vino y el pollo')
    # al diario
    pg.evaluate("mnToDiary(todayISO())"); pg.wait_for_timeout(300)
    pg.evaluate("UI.dietTab = 'diario'; render()"); pg.wait_for_timeout(300)
    d = json.loads(pg.evaluate("JSON.stringify(dayItems(todayISO()).map(i => i.f))"))
    ok('pollo-muslo__asado-sin-piel@vino' in d and 'Pollo, muslo en salsa de vino' in pg.locator('#main').inner_text(), 'el plato pasa al diario con su salsa')
    k1 = pg.evaluate("sumItems(dayItems(todayISO())).kcal")
    pg.locator('.prep-b.on').first.click(); pg.wait_for_timeout(250)
    pg.click('.prep-o[data-p=""]'); pg.wait_for_timeout(300)
    k2 = pg.evaluate("sumItems(dayItems(todayISO())).kcal")
    ok(k2 < k1 - 20 and 'pollo-muslo__asado-sin-piel' in json.loads(pg.evaluate("JSON.stringify(dayItems(todayISO()).map(i => i.f))")), f'en el diario, «Solo» quita la salsa ({k1:.0f} → {k2:.0f} kcal)')
    # copiar a otro día y recargar: el dato sobrevive
    pg.evaluate("(() => { const t = todayISO(); weekCopy(weekStart(t), addD(weekStart(t), 7), 'all'); save(); })()")
    # se vuelve a cargar lo guardado (sin recargar la página: con file:// Chrome sin interfaz pierde a veces el localStorage)
    pg.evaluate("S = migrate(JSON.parse(localStorage.getItem(KEY))); rebuildFoods(); render()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("(() => { const t = todayISO(), x = addD(t, 7); return mnItems(x).some(i => i.f === 'pollo-muslo__asado-sin-piel@vino') && solveDay(x).rows.some(r => r.f.prep === 'vino'); })()"), 'se copia a otra semana y sobrevive a guardar y volver a cargar')
    # un id desconocido no rompe nada
    ok(pg.evaluate("FOOD_MAP.get('pollo-muslo__asado-sin-piel@nada') === undefined && !FOOD_MAP.has('noexiste@vino') && FOOD_MAP.get('x@') === undefined"), 'una preparación o un alimento que no existe se ignora')
    for r in ['inicio', 'dieta', 'semana', 'alimentos']:
        pg.evaluate(f"location.hash = '#{r}'"); pg.wait_for_timeout(300)
    b.close()

print('ERRORES:', errors if errors else 'ninguno')
sys.exit(1 if errors else 0)
