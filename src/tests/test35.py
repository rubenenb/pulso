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
    pg.evaluate("(() => { const t = todayISO(); S.demo = false; S.days = {}; S.menu = {}; S.menu[t] = {items: []}; mnPush(t, 'alm', 'pollo-muslo__asado-sin-piel@vino'); mnPush(t, 'alm', 'arroz-blanco__cocido', 200); mnPush(t, 'cen', 'salmon__a-la-plancha'); save(); UI.dietTab = 'menu'; UI.mnOff = 0; UI.mnDay = t; location.hash = '#dieta'; render(); })()"); pg.wait_for_timeout(400)
    btn = pg.locator('.mn-tools [data-act="mn-copy"]')
    ok(btn.count() == 1 and 'Copiar día' in btn.inner_text() and btn.is_enabled(), 'botón «Copiar día» junto a «Copiar semana»')
    btn.click(); pg.wait_for_timeout(300)
    n = pg.locator('[data-act="mnc-t"]').count(); ok(n >= 21, f'se puede copiar a esta semana y a las tres siguientes ({n} días)')
    t10 = pg.evaluate("addD(todayISO(), 10)"); t16 = pg.evaluate("addD(todayISO(), 16)")
    pg.click(f'[data-act="mnc-t"][data-d="{t10}"]'); pg.click(f'[data-act="mnc-t"][data-d="{t16}"]'); pg.click('[data-act="mnc-go"]'); pg.wait_for_timeout(400)
    r = json.loads(pg.evaluate(f"JSON.stringify(['{t10}', '{t16}'].map(x => mnItems(x).map(i => i.f + ':' + (i.lock ? i.g : 'auto'))))"))
    print(r)
    ok(all(x == ['pollo-muslo__asado-sin-piel@vino:auto', 'arroz-blanco__cocido:200', 'salmon__a-la-plancha:auto'] for x in r), 'el día se copia entero, con su salsa y sus cantidades fijas')
    pg.evaluate("UI.mnDay = addD(todayISO(), 1); render()"); pg.wait_for_timeout(300)
    ok(pg.locator('.mn-tools [data-act="mn-copy"]').is_disabled(), 'en un día vacío el botón está apagado')
    b.close()
print('ERRORES:', errors if errors else 'ninguno'); sys.exit(1 if errors else 0)
