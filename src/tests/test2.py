from pathlib import Path
from playwright.sync_api import sync_playwright
URL='file://'+str(Path('dist/Pulso Tracker.html').resolve())
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':1440,'height':900}); pg.add_init_script("try{localStorage.setItem('pulso.guide','1')}catch(e){}")
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(500)
    # migración desde v1
    for r in (-0.5,-0.25):
        res=pg.evaluate(f"(() => {{ const o = JSON.parse(JSON.stringify(S)); o.profile.rate={r}; delete o.profile.pv; delete o.profile.rateA; delete o.profile.rateB; const m = migrate(o); return [m.profile.rateA, m.profile.rateB, m.profile.rate, m.profile.pv]; }})()")
        print('migrate', r, '->', res)
    print('band', pg.evaluate("rateBand()"), pg.evaluate("rateTxt()"))
    t=pg.evaluate("['descanso','normal','duro'].map(k => Math.round(targets(todayISO(), k).kcal))")
    print('kcal descanso/normal/duro:', t, 'peso usado', pg.evaluate("Math.round(targets(todayISO()).w*10)/10"), 'mant', pg.evaluate("Math.round(targets(todayISO()).tdee)"))
    pg.evaluate("location.hash='#cuerpo'"); pg.wait_for_timeout(400)
    pg.screenshot(path='shots/cuerpo2.png', clip={'x':580,'y':80,'width':860,'height':260})
    pg.evaluate("location.hash='#ajustes'"); pg.wait_for_timeout(400)
    pg.screenshot(path='shots/ajustes2.png', full_page=True)
    pg.evaluate("location.hash='#inicio'"); pg.wait_for_timeout(400)
    pg.screenshot(path='shots/inicio2.png', clip={'x':260,'y':170,'width':300,'height':230})
    b.close()
print('errores:', errs)
