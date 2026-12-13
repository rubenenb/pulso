"""Menú más visual (iconos, plato y barra de macros por comida, avance en la tira de días) y líquidos en ml. Ejecutar tras build.py."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
SRC = next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists())
URL = 'file://' + str(SRC / 'dist' / 'Pulso Tracker.html'); OUT = SRC / 'tests' / 'shots37'; OUT.mkdir(exist_ok=True); errors = []
def ok(c, m):
    print(('  ok  ' if c else '  MAL ') + m)
    if not c: errors.append(m)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, name in [(1440, 900, 'pc'), (390, 844, 'movil')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
        pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type == 'error' else None)
        pg.goto(URL); pg.wait_for_timeout(700)
        pg.evaluate("""(() => { const ws = addD(weekStart(todayISO()), 7); S.demo = false; S.days = {}; S.menu = {};
          for(let i = 0; i < 5; i++){ const d = addD(ws, i); S.menu[d] = {items: []};
            mnPush(d, 'des', resolveFood('café con leche desnatada sin lactosa').id, 250); mnPush(d, 'des', 'pan-de-molde__blanco'); mnPush(d, 'des', 'manzana');
            mnPush(d, 'mm', 'yogur-natural'); mnPush(d, 'mm', resolveFood('zumo de naranja natural').id, 200);
            mnPush(d, 'alm', i % 2 ? 'salmon__a-la-plancha' : 'pollo-muslo__asado-sin-piel@vino'); mnPush(d, 'alm', 'arroz-blanco__cocido'); mnPush(d, 'alm', 'mezcla-de-lechugas-bolsa'); mnPush(d, 'alm', 'aceite-de-oliva-virgen-extra', 10);
            mnPush(d, 'cen', 'huevo__revuelto-tortilla-francesa'); mnPush(d, 'cen', 'pan-integral'); mnPush(d, 'cen', 'leche-semidesnatada', 200); }
          save(); UI.dietTab = 'menu'; UI.mnOff = 1; UI.mnDay = ws; location.hash = '#dieta'; render(); })()"""); pg.wait_for_timeout(500)
        if name == 'pc':
            t = pg.locator('.mn-meals').inner_text()
            units = json.loads(pg.evaluate("JSON.stringify([...document.querySelectorAll('.mnr')].map(r => r.querySelector('.it-t').firstChild.textContent + '|' + (r.querySelector('.qu-s') ? r.querySelector('.qu-s').selectedOptions[0].textContent + '/' + r.querySelector('.qu-s option').textContent : r.querySelector('.qu-g').textContent)))"))
            print(units)
            U = dict(x.split('|') for x in units)
            ok(U['Café con leche'].endswith('/ml') and U['Zumo de naranja'].endswith('/ml') and U['Leche semidesnatada'].endswith('/ml'), 'café, zumo y leche se miden en ml')
            ok(U['Arroz blanco'].endswith('g') and U['Aceite de oliva virgen extra'].endswith('/g') and U['Manzana'].endswith('/g'), 'lo sólido (y el aceite) sigue en gramos')
            lq = json.loads(pg.evaluate("JSON.stringify([...FOOD_MAP.values()].filter(f => !f.st && liq(f)).map(f => f.n + (f.v ? ' (' + f.v + ')' : '')))")); print('   líquidos:', lq)
            ok(pg.evaluate("liq(FOOD_MAP.get('leche-semidesnatada')) && !liq(FOOD_MAP.get('yogur-natural')) && !liq(resolveFood('proteina whey aislado')) && !liq(FOOD_MAP.get('aceite-de-oliva-virgen-extra')) && !liq({cat:'lac', n:'Leche condensada'}) && !liq({cat:'beb', n:'Café soluble', v:'en polvo'})"), 'leche sí; yogur, whey, aceite, leche condensada y café soluble no')
            ok(pg.locator('.mnr .fi').count() == pg.locator('.mnr').count() and pg.locator('.meal-e').count() >= 5, 'cada alimento y cada comida tienen su icono')
            ic = json.loads(pg.evaluate("JSON.stringify(['cafe-con-leche__semidesnatada-sin-azucar','pollo-muslo__asado-sin-piel@vino','salmon__a-la-plancha','arroz-blanco__cocido','mezcla-de-lechugas-bolsa','huevo__revuelto-tortilla-francesa','pan-integral','manzana','aceite-de-oliva-virgen-extra','yogur-natural','tortilla-de-trigo-wrap','platano','platano-macho__cocido-al-horno','pechuga-de-pavo-fiambre','tomate-frito','te-infusion'].map(id => foodE(FOOD_MAP.get(id))))"))
            print(ic)
            ok(ic[:10] == ['☕','🍗','🐟','🍚','🥬','🥚','🍞','🍎','🫒','🥣'], 'iconos coherentes con el alimento')
            ok(pg.locator('.meal-sub .mbar').count() == 4 and 'Pollo' in pg.locator('.meal-dish').nth(2).inner_text(), 'cada comida dice qué plato es y su reparto de macros')
            ok(pg.locator('.mn-day .mn-pb').count() == 5 and pg.locator('.mn-day .mn-de').count() == 5, 'la tira de días enseña el avance y lo que hay de comer')
            sh = pg.evaluate("shopList(addD(weekStart(todayISO()), 7)).filter(a => liq(a.f)).map(a => a.f.n + ': ' + shopQty(a)).join(' | ')"); print('   compra:', sh)
            ok(' L' in sh or ' ml' in sh, 'la lista de la compra da los líquidos en ml o litros')
            cnt = pg.evaluate("(() => { const c = {}; let n = 0; for(const f of FOOD_MAP.values()){ if(f.st) continue; n++; const e = foodE(f); if(e === '🍽️') c[f.n] = 1; } return JSON.stringify({n, sin: Object.keys(c).slice(0, 25)}); })()"); print('   sin icono propio:', cnt)
        pg.screenshot(path=str(OUT / f'menu_{name}.png'), full_page=(name == 'movil'))
        if name == 'pc':
            pg.evaluate("(() => { const src = UI.mnDay, t = todayISO(); S.days[t] = {items: solveDay(src).rows.map(r => ({id: uid('i'), m: r.it.m, f: r.it.f, g: r.g}))}; save(); UI.dietTab = 'diario'; UI.mnOff = 0; CUR = t; render(); })()"); pg.wait_for_timeout(300)
            ok(pg.locator('.item .fi').count() >= 10 and pg.locator('.meal-e').count() >= 5, 'el diario también lleva iconos')
            pg.screenshot(path=str(OUT / 'diario.png'))
        ctx.close()
    b.close()
print('ERRORES:', errors if errors else 'ninguno'); sys.exit(1 if errors else 0)
