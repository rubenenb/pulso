# Pulso · notas para seguir trabajando

App HTML autocontenida (sin CDN) en español. Estilo de la casa: navy/ámbar, Oswald + IBM Plex Sans (embebidas). No poner nombres de persona en el código ni en los scripts.

## Estructura
- `src/app.html`: plantilla de la app (todo el JS y CSS). Se edita aquí.
- `src/build.py`: incrusta fuentes, la base de alimentos (`foods.txt` genéricos + `foods_super.txt` supermercado + `foods_micro.txt` micronutrientes) y el script de Garmin → `src/dist/Pulso Tracker.html` (versión de archivo, funciona con doble clic).
- `src/make_web.py`: genera la versión instalable en la raíz del repo (`index.html`, `sw.js` con versión nueva, `manifest.webmanifest`, iconos). GitHub Pages publica la raíz de `main`.
- `src/garmin_a_pulso.py`: script de Garmin Connect (tarea diaria, `--instalar`, `--github` sube a `entrada/` del repo de datos).
- `src/tests/`: pruebas con Playwright (Chrome). `mockgh.py` simula la API de GitHub.

## Compilar y publicar
```
cd src && python3 build.py && python3 make_web.py
git add -A && git commit -m "…" && git push
```
La app se actualiza sola al abrirla con conexión (service worker: red primero, 3 s, luego caché).

## Datos (no romper la compatibilidad)
- Estado en localStorage `pulso.v1` (`DEFAULT()`/`migrate()` en app.html). Añadir campos con valor por defecto en `migrate`.
- Menú semanal: `S.menu[fecha].items` = `{id, m, f, g, lock}`; las cantidades sin `lock` las calcula `solveDay0(fecha, itemsAlternativos?)`. Preferencias en el perfil: `dislikes` (ids que no le gustan, nunca se proponen) y `noHave` (`{id: fechaHasta}`, «no lo tengo» hasta el domingo). Propuestas: plantillas del usuario (`S.tpl`) > lo que ha comido (`S.days`) > `MEAL_TPL`.
- Unidades: cada ítem del menú o del diario puede llevar `u` (nombre de la porción, p. ej. `rebanada`, o `g`). `fUnits(f)` normaliza las porciones de `f.u` («2 huevos: 110» → huevo de 55 g). Sin `u`, se muestran en la unidad contable si la hay; el menú redondea las cantidades automáticas a unidades enteras.
- Lista de la compra marcada por dispositivo en localStorage `pulso.shop` (`{lunes: {idAlimento: 1}}`). Accesos directos del icono: `?a=comida|peso|dia|menu` (manifest `shortcuts`, iconos `sc-*.png`).
- Calorías según el entreno (`profile.perio`, `profile.under`): objetivo medio de siempre (fórmula o gasto real + ritmo) ± 0,7 × (entreno del día − entreno habitual), entre −250 (días con entreno) / −600 (descanso) y +900; margen «un poco por debajo» entero en días suaves y la mitad en duros, con tope del 1 % del peso/semana; suelo: basal en días con entreno, basal − 300 en descanso.
- Entreno por deporte: pestañas `UI.trTab` = `all|car|bic|nat|fue` (se recuerda en sessionStorage `pulso.trTab`); `sportPage(sp, d)` pinta cada una con lo que ya traen las sesiones (`km`, `min`, `hr`, `pw`, `hz`, `det.np|cad|swolf|up|mov`). Gimnasio: historial por ejercicio `gymHistory()` y carga sugerida `nextLoad()` (progresión doble). `coachCard(d, sp)` filtra el plan por deporte.
- Umbrales en `profile.thr` = `{runPace (s/km), runLthr, ftp, bikeLthr, css (s/100 m), maxHr, d:{run, bike, css}}` (fechas del último test). `zoneRows(sp)` da las zonas (Friel para FC y ritmo, Coggan para potencia, CSS en natación); `zoneChips(texto, sp)` traduce «Z2», «Z5b»… del entrenador; `wTSS` usa `thrTSS` (potencia → ritmo → FC) cuando la sesión no trae TSS.
- Mejores esfuerzos en `workout.ef` = `{v, p:{segundos: W}, r:{metros: s}, dec, decK}`: los calcula `effortsOf(sport, series)` (y `esfuerzos()` del script de Garmin con 2000 puntos, que los mete en cada actividad). Los .FIT (sueltos o en el ZIP «Workout Files» de TrainingPeaks) se leen con `parseFIT`/`importFIT`; sus series van a IndexedDB como `act:fit_<inicio>` y la sesión guarda `sk`.
- Gimnasio en vivo: estado por dispositivo en localStorage `pulso.live`; al terminar se guarda como sesión de fuerza (`src:'live'`). Fase de fuerza por semanas hasta `profile.raceDate` o fija en `profile.gymPhase`.
- Descanso: `sleepNeed` usa `wakeTrain` (entreno temprano mañana → te levantas antes); VFC con rango normal de 60 días (`hrvNorm`, ±0,75 DE en ln) y CV de 7 días (`hrvTrend`); `illness(d)` cruza FC en reposo, respiración (`resp`), temperatura de la piel (`skinT`), VFC y SpO₂.
- Hipertrofia: programa en `profile.hyp` = `{split, days, len, lvl, eq, pri[], tp, start, custom?}`; `profile.gymGoal` = `hip|fuerza` elige entre este programa y las rutinas por fase. Biblioteca `HX`, huecos `HS`, sesiones `HT`, splits `HSPL`; `hyBuild` reparte series por músculo (`HVOL` ajustado por nivel, prioridad, déficit y semana de TrainingPeaks), `hyAssign` coloca las sesiones en la semana (fuerza bruta sobre días y orden) y `hyLite` cambia a ejercicios de menos fatiga si al día siguiente hay sesión clave. Bloque de 5 semanas desde `start` (la 5.ª, descarga). La skill del chat entrega `pulso-rutina-*.json` (`{source:'pulso-rutina', name, tp, sessions:[{name, ex:[{n, sets, reps:'lo-hi', rir, rest, note}]}]}`), que `importRoutine` guarda como `split:'custom'`.
- **Dos versiones publicadas**: la de siempre en la raíz (sin IA) y **Pulso IA (v2)** en `/v2/`. `make_web.py` construye las dos desde el mismo `dist/Pulso Tracker.html`; la v2 añade `ai.js` y `ai.css` en un `<script>`/`<style>` propios. Comparten datos (mismo origen: localStorage, IndexedDB y sincronización). Cada una tiene su manifest y su service worker; el de la raíz ignora las rutas de subcarpetas y cada uno solo borra sus cachés (`pulso-<ver>` / `pulso-ia-<ver>`).
- La app común solo expone ganchos `aiSlot(clave, …)` (vacíos en la v1): `settings`, `gym-intro`, `gym-head`, `gym-note`, `live`, `menu-head`, `diet-head`, `body-head`, `body-note`. La v2 define `AI.slot` y añade sus acciones a `ACT`/`CH`/`IN`.
- IA (v2): API de Anthropic directa desde el navegador (cabecera `anthropic-dangerous-direct-browser-access`), clave y uso en localStorage `pulso.ai` (solo en el dispositivo, nunca en `S`). Cada función usa su skill (`SK.*`) y una herramienta con esquema (`TOOLS`) forzada; nada se aplica sin pulsar «Aplicar». Datos que guarda en `S.profile`: `aiAbout`, `aiGymBrief`, `kcalAdj` (+`kcalAdjWhy`, `kcalAdjDate`; `targets()` lo suma con tope ±500 y respetando los suelos), `aiNut` (revisiones nutricionales) y `hyp.ai` (cargas de la revisión del gimnasio, válidas hasta `until`).
- Foco del programa de hipertrofia: `hyp.focus` = `tri` (en temporada) o `gym` (pretemporada: más pierna y se permiten 4–5 días).
- Apariencia por dispositivo (no se sincroniza) en localStorage `pulso.look` = `{theme: auto|light|dark|black, acc: ambar|naranja|cian|violeta|rosa, dark}`. Los colores van en variables CSS por `html[data-theme]`/`html[data-acc]`; en JS los grises de las gráficas salen de `COL` (lo rellena `applyLook()`), nunca con hex fijos. Blancos translúcidos en CSS: `rgb(var(--fgc) / α)`.
- Sincronización con el repo privado `pulso-datos`: `datos/base.json.gz` y `datos/AAAA-MM.json.gz` = gzip de `{v:1, p:{ruta: valor}, mt:{ruta: ms}}`. Rutas: `base/profile|favs|sync|meta`, `days|body|well|menu|check|inbox/<clave>`, `workouts|custom|recipes|plan|tpl|notes/<fecha o ->/<id>`. Gana la marca de tiempo más reciente; los borrados viajan como `mt` sin valor.
- `entrada/` del repo de datos: archivos que suben el script u otras herramientas (`garmin-pulso.json`, CSV de TrainingPeaks, `pulso-menu-*.json`). La app los importa y anota su sha en `inbox`.
