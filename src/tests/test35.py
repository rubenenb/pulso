"""Botón «Copiar día» en la barra del menú y copia a esta semana y a las tres siguientes. Ejecutar tras build.py."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
URL = 'file://' + str(next(p for p in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents] if (p / 'build.py').exists()) / 'dist' / 'Pulso Tracker.html'); errors = []
def ok(c, m):
    print(('  ok  ' if c else '  MAL ') + m)
    if not c: errors.append(m)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    pg.on('console', lambda m: errors.append(f'console.{m.type}: {m.text}') if m.type == 'error' else None)
    pg.goto(URL); pg.wait_for_timeout(700)
    pg.evaluate("(() => { const t = addD(weekStart(todayISO()), 7); S.demo = false; S.days = {}; S.menu = {}; S.menu[t] = {items: []}; mnPush(t, 'alm', 'pollo-muslo__asado-sin-piel@vino'); mnPush(t, 'alm', 'arroz-blanco__cocido', 200); mnPush(t, 'cen', 'salmon__a-la-plancha'); save(); UI.dietTab = 'menu'; UI.mnOff = 1; UI.mnDay = t; location.hash = '#dieta'; render(); })()"); pg.wait_for_timeout(400)
    btn = pg.locator('.mn-tools [data-act="mn-copy"]')
    ok(btn.count() == 1 and 'Copiar día' in btn.inner_text() and btn.is_enabled(), 'botón «Copiar día» junto a «Copiar semana»')
    btn.click(); pg.wait_for_timeout(300)
    n = pg.locator('[data-act="mnc-t"]').count(); ok(n >= 21, f'se puede copiar a esta semana y a las tres siguientes ({n} días)')
    D0 = pg.evaluate("addD(weekStart(todayISO()), 7)")   # lunes de la semana que viene: la prueba no depende del día en que se ejecute
    t10 = pg.evaluate(f"addD('{D0}', 10)"); t16 = pg.evaluate(f"addD('{D0}', 16)")
    pg.click(f'[data-act="mnc-t"][data-d="{t10}"]'); pg.click(f'[data-act="mnc-t"][data-d="{t16}"]'); pg.click('[data-act="mnc-go"]'); pg.wait_for_timeout(400)
    r = json.loads(pg.evaluate(f"JSON.stringify(['{t10}', '{t16}'].map(x => mnItems(x).map(i => i.f + ':' + (i.lock ? i.g : 'auto'))))"))
    print(r)
    ok(all(x == ['pollo-muslo__asado-sin-piel@vino:auto', 'arroz-blanco__cocido:200', 'salmon__a-la-plancha:auto'] for x in r), 'el día se copia entero, con su salsa y sus cantidades fijas')
    pg.evaluate(f"UI.mnDay = addD('{D0}', 1); render()"); pg.wait_for_timeout(300)
    ok(pg.locator('.mn-tools [data-act="mn-copy"]').is_disabled(), 'en un día vacío el botón está apagado')
    # traer otro día al que se está viendo (vacío): se elige de cuál
    t1 = pg.evaluate(f"addD('{D0}', 1)"); t0 = D0
    bb = pg.locator('.mn-tools [data-act="mn-bring"]'); ok(bb.count() == 1 and 'Traer otro día' in bb.inner_text(), 'botón «Traer otro día» en la barra del menú')
    bb.click(); pg.wait_for_timeout(300)
    opts = pg.locator('[data-act="mn-bring-go"]'); ok(opts.count() == 3, f'ofrece los días con menú ({opts.count()}: hoy y los dos copiados)')
    ok('kcal' in opts.first.inner_text() and 'Pollo' in opts.first.inner_text(), 'cada día dice qué lleva y sus calorías')
    pg.screenshot(path='/tmp/traer.png')
    pg.click(f'[data-act="mn-bring-go"][data-d="{t0}"]'); pg.wait_for_timeout(400)
    r = json.loads(pg.evaluate(f"JSON.stringify(mnItems('{t1}').map(i => i.f + ':' + (i.lock ? i.g : 'auto')))"))
    ok(r == ['pollo-muslo__asado-sin-piel@vino:auto', 'arroz-blanco__cocido:200', 'salmon__a-la-plancha:auto'] and pg.evaluate("UI.mnDay") == t1, 'el día elegido se copia al que estaba viendo')
    ok(pg.evaluate(f"new Set(mnItems('{t1}').map(i => i.id).concat(mnItems('{t0}').map(i => i.id))).size") == 6, 'son copias independientes (ids nuevos)')
    # sobre un día con menú: lo sustituye y se puede deshacer
    pg.evaluate(f"(() => {{ S.menu['{t1}'] = {{items: []}}; mnPush('{t1}', 'des', 'copos-de-avena'); save(); render(); }})()"); pg.wait_for_timeout(200)
    pg.click('.mn-tools [data-act="mn-bring"]'); pg.wait_for_timeout(300)
    ok('Sustituye' in pg.locator('.modal-b').inner_text(), 'avisa de que sustituye el menú que hay')
    pg.click(f'[data-act="mn-bring-go"][data-d="{t10}"]'); pg.wait_for_timeout(400)
    ok(pg.evaluate(f"mnItems('{t1}').length") == 3, 'sustituye el menú del día')
    pg.locator('.toast button, #toast button').first.click(); pg.wait_for_timeout(400)
    ok(json.loads(pg.evaluate(f"JSON.stringify(mnItems('{t1}').map(i => i.f))")) == ['copos-de-avena'], 'y «Deshacer» lo devuelve como estaba')
    b.close()
print('ERRORES:', errors if errors else 'ninguno'); sys.exit(1 if errors else 0)
