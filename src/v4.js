/* =====================================================================
   PULSO v4 · el día a día
   Se carga después de ai.js. Cambia la portada por «Hoy» (una línea de
   tiempo con un botón por bloque), rehace el botón «+», añade resúmenes
   en lenguaje llano, apuntar hablando, escribiendo o con foto, la semana
   al calendario del móvil y el cierre de semana.
   Comparte los datos con las otras versiones; lo único propio que guarda
   es profile.v4 = {simple, close:{lunes:{at, ok, fix}}}.
   ===================================================================== */
const V4 = {exp:null, open:{}, memo:{}};
const v4P = () => S.profile.v4 || {};
const v4Set = o => { S.profile.v4 = Object.assign({}, S.profile.v4, o); };
const v4Simple = () => v4P().simple !== false;
const v4Now = () => { const n = new Date(); return n.getHours() * 60 + n.getMinutes(); };
const v4Short = f => esc(String(f.n || '').split(/[,(]/)[0].trim());
const v4Qty = r => r.u ? uQty(r.g, r.u) : fg(r.g) + ' g';
const v4MealT = () => Object.assign({}, MEAL_T0, S.profile.mealT || {});
const v4Wake = d => { const P = S.profile, we = wday(d) >= 5; return hm2m(we ? (P.wakeWe || P.wake) : P.wake) ?? 420; };
const v4Day = d => cap(pISO(d).toLocaleDateString('es-ES', {weekday:'long'}));
const v4List = a => a.length > 1 ? a.slice(0, -1).join(', ') + ' y ' + a[a.length - 1] : a[0] || '';

/* ---------- gimnasio del programa que toca un día ---------- */
function v4Gym(d){
  const key = 'g|' + d + '|' + VER; if(V4.memo.k === VER && V4.memo[key]) return V4.memo[key];
  if(V4.memo.k !== VER) V4.memo = {k:VER};
  const out = [];
  try{
    if(mySports().includes('fue') && !planOn(d).some(p => p.sport === 'fue')){
      if(S.profile.gymGoal !== 'fuerza' || !hyTri()){
        const H = hyH();
        if(H){ const ws = weekStart(d), W = hyWeek(ws), B = hyBuild(H, ws, W), A = hyAssign(B, H, W); hyLite(B, H.tp ? W : null, A);
          B.sessions.forEach((s, si) => { if(s.day === wday(d)) out.push({title:s.n, min:s.min, v:'h:' + ws + ':' + si, lite:s.lite, ex:s.ex.map(e => e.n + ' ' + e.sets + '×' + e.rng[0] + (e.rng[1] !== e.rng[0] ? '–' + e.rng[1] : '') + (e.sec ? ' s' : ''))}); }); }
      } else if(S.plan.length || S.workouts.length){
        const G = gymDays(d), gp = gymPhase(d);
        if(G.days.some(x => x.d === d)){ const ws = weekStart(d), R = Object.keys(ROUTINES[gp.k] || {A:1}), done = S.workouts.filter(w => w.sport === 'fue' && w.date >= ws && w.date < d).length, k = R[done % R.length] || 'A';
          out.push({title:'Rutina ' + k + ' · ' + PHASES[gp.k].n.toLowerCase(), min:45, v:gp.k + ':' + k, ex:routineOf(gp.k, k).map(([n, s, r]) => n + ' ' + s + '×' + r)}); }
      }
    }
  }catch(e){}
  return V4.memo[key] = out;
}

/* ---------- comidas del día: plan, registro y estado ---------- */
function v4Meals(d){
  const sk = mealSkip(d), di = dayItems(d), rows = solveDay(d).rows, mt = v4MealT();
  return MEALS.filter(m => m.id === 'ent' ? di.some(i => i.m === 'ent') : !sk.has(m.id) || di.some(i => i.m === m.id)).map(m => {
    const plan = rows.filter(r => r.it.m === m.id), log = di.filter(i => i.m === m.id), st = mlOf(d, m.id);
    return {id:m.id, n:m.n, t:hm2m(mt[m.id]), plan, log, st, done:log.length > 0 || !!st, kcal:plan.length ? sumItems(plan.map(r => ({f:r.it.f, g:r.g}))).kcal : 0};
  });
}
function v4Freq(m, d){   // lo que más repite en esa comida (últimos 60 días)
  const by = new Map();
  for(let i = 1; i <= 60; i++){ const x = addD(d, -i), its = dayItems(x).filter(q => q.m === m && FOOD_MAP.has(q.f)); if(!its.length) continue;
    const k = [...new Set(its.map(q => q.f))].sort().join('+'), o = by.get(k) || {n:0, its, last:x}; o.n++; by.set(k, o); }
  return [...by.values()].filter(o => o.n >= 2).sort((a, b) => b.n - a.n || (a.last < b.last ? 1 : -1)).slice(0, 3);
}

/* ---------- bloques de la línea de tiempo ---------- */
function v4Blocks(d){
  const P = S.profile, B = [], now = v4Now(), c = S.check[d] || {}, wake = v4Wake(d);
  // peso
  { const w = S.body[d] && S.body[d].w, lw = latestWeight(), ws = wsCached(), last = ws[ws.length - 1];
    B.push({k:'peso', t:wake, icon:'body', title:'Peso', done:!!w,
      txt: w ? `<b>${fmt(w, 1)} kg</b>${last ? ' · tendencia ' + fmt(last.tr, 1) + ' kg' : ''}` : lw ? 'En ayunas, después de ir al baño. Último: ' + fmt(lw, 1) + ' kg.' : 'En ayunas, después de ir al baño.',
      btn: `<button class="btn ${w ? 'sm ghost' : 'pri'}" data-act="qk-weight">${w ? 'Cambiar' : 'Apuntar'}</button>`}); }
  // tratamiento
  if(careOn()){
    const ms = careMeds().map(m => ({m, st:medState(m, d)})).filter(({m, st}) => +m.every === 1 || st.took || (st.days != null && st.days <= 0));
    if(ms.length){ const pend = ms.filter(x => !x.st.took), one = pend.length === 1 ? pend[0].m : null;
      B.push({k:'med', t:hm2m(((pend[0] || ms[0]).m.hour)) ?? wake + 10, icon:'pill', title:'Medicación', done:!pend.length,
        txt: pend.length ? v4List(pend.map(x => esc(x.m.n))) : 'Todo tomado hoy.',
        btn: one ? `<button class="btn pri" data-act="dose" data-d="${d}" data-id="${one.id}">${+one.every === 1 ? 'Tomada' : 'Hecho'}</button>` : `<button class="btn ${pend.length ? 'pri' : 'sm ghost'}" data-act="v4-exp" data-k="med">${pend.length ? 'Marcar' : 'Ver'}</button>`,
        more: () => medTodayHTML(d)}); }
    const sx = c.sx || {}, n = Object.keys(sx).length;
    B.push({k:'sx', t:Math.max(wake + 20, 20 * 60), icon:'heart', title:'¿Cómo te encuentras?', done:n >= SX.length,
      txt: n ? `Apuntados ${n} de ${SX.length} síntomas.` : 'Síntomas de hoy, un toque por fila.',
      btn: `<button class="btn ${n >= SX.length ? 'sm ghost' : 'pri'}" data-act="v4-exp" data-k="sx">${n >= SX.length ? 'Cambiar' : 'Apuntar'}</button>`, more: () => sxBlock(d)});
  }
  // cómo estás (energía, hambre, ánimo, molestias)
  { const done = CK.every(([k]) => c[k]);
    B.push({k:'ck', t:wake + 5, icon:'bolt', title:'¿Cómo estás hoy?', done,
      txt: done ? CK.map(([k, n]) => `${n} <b>${c[k]}</b>/5`).join(' · ') : 'Energía, hambre, ánimo y molestias: cuatro toques.',
      btn: `<button class="btn ${done ? 'sm ghost' : ''}" data-act="v4-exp" data-k="ck">${done ? 'Cambiar' : 'Responder'}</button>`, more: () => { UI.ckEdit = 'keep'; return checkBlock(d); }}); }
  // comidas
  v4Meals(d).forEach(M => {
    const names = M.plan.map(r => `${v4Short(r.f)} <b>${v4Qty(r)}</b>`).join(' · ');
    B.push({k:'m-' + M.id, t:M.t ?? (M.id === 'ent' ? now : 12 * 60), icon:'food', title:M.n, done:M.done,
      txt: M.done ? (M.log.length ? `${esc(foodsTxt(M.log))} · <b>${fk(sumItems(M.log).kcal)} kcal</b>` : M.st === 'no' ? 'Hoy no la has hecho.' : 'Marcada como hecha.')
        : M.plan.length ? `${names} <span class="muted">· ${fk(M.kcal)} kcal</span>` : 'Sin menú para esta comida.',
      btn: M.done ? `<button class="btn sm ghost" data-act="v4-meal" data-m="${M.id}">${M.log.length ? 'Añadir' : 'Cambiar'}</button>`
        : M.plan.length ? `<button class="btn pri" data-act="meal-from-menu" data-meal="${M.id}" data-d="${d}">${ic('check', 'sm')} Comido</button><button class="btn" data-act="v4-meal" data-m="${M.id}">Otra cosa</button>`
        : `<button class="btn pri" data-act="v4-meal" data-m="${M.id}">Apuntar</button>`});
  });
  // entreno
  { const ses = sessionsOf(d), live = liveGet(), gy = workoutsOn(d).some(w => w.sport === 'fue') ? [] : v4Gym(d); let end = 0;
    ses.forEach(x => { const w = x.w, sp = SPORTS[w.sport] || SPORTS.otr; if(!x.done) end = Math.max(end, x.en);
      if(x.done) B.push({k:'w-' + w.id, t:x.st, icon:sp.icon, col:sp.hex, title:esc(w.title || sp.n), done:true, txt:`Hecho · <b>${fmtMin(w.min)}</b>${w.km ? ' · ' + distStr(w) : ''}`, btn:`<button class="btn sm ghost" data-act="wo-detail" data-id="${w.id}">Ver</button>`});
      else { const m = planMinOf(w), gym = w.sport === 'fue';
        B.push({k:'p-' + w.id, t:x.st, icon:sp.icon, col:sp.hex, title:esc(w.title || sp.n), done:false,
          txt:`${m ? (w.min && !w.estMin ? '' : '≈ ') + fmtMin(m) : ''}${w.km ? ' · ' + distStr(w) : ''}${w.desc ? ` · <span class="muted">${esc(w.desc.length > 90 ? w.desc.slice(0, 89) + '…' : w.desc)}</span>` : ''}` || sp.n,
          btn: gym ? `<button class="btn pri" data-act="live-start" data-v="${parseRoutineTxt([w.desc, w.coach].filter(Boolean).join(' · ')).length ? 'p:' + w.id : gymPhase(d).k + ':A'}">${ic('act', 'sm')} Empezar</button><button class="btn" data-act="plan-detail" data-id="${w.id}">Ver</button>`
            : `<button class="btn pri" data-act="plan-detail" data-id="${w.id}">Ver sesión</button><button class="btn" data-act="v4-did" data-id="${w.id}">${ic('check', 'sm')} Hecha</button>`}); } });
    gy.forEach((g, i) => { const st = end ? end + 30 : hm2m((P.trainT || {})[wday(d) >= 5 ? 'we' : 'wd']) ?? 1080; end = st + g.min;
      B.push({k:'g-' + i, t:st, icon:'dumbbell', col:(SPORTS.fue || {}).hex, title:'Gimnasio · ' + esc(g.title), done:false,
        txt:`≈ ${fmtMin(g.min)}${g.lite ? ' · versión ligera, mañana hay sesión clave' : ''}${g.ex && g.ex.length ? ` · <span class="muted">${esc(g.ex.slice(0, 3).map(x => x.replace(/ \d+×.*$/, '')).join(', '))}${g.ex.length > 3 ? ' y ' + (g.ex.length - 3) + ' más' : ''}</span>` : ''}`,
        btn: live ? `<button class="btn pri" data-act="live-open">Continuar</button>` : `<button class="btn pri" data-act="live-start" data-v="${g.v}">${ic('act', 'sm')} Empezar</button>`}); });
    if(live && !gy.length && !ses.some(x => !x.done && x.w.sport === 'fue')) B.push({k:'live', t:now, icon:'dumbbell', title:'Gimnasio en marcha', done:false, txt:'Empezaste a las ' + new Date(live.start).toTimeString().slice(0, 5) + '.', btn:`<button class="btn pri" data-act="live-open">Continuar</button>`});
    if(!ses.length && !gy.length && !live && (S.plan.length || S.workouts.length)) B.push({k:'rest', t:hm2m((P.trainT || {}).wd) ?? 1080, icon:'moon', title:'Descanso', info:true, txt:'Hoy no toca entrenar. Algo de movilidad suave y a dormir bien.', btn:`<button class="btn sm ghost" data-act="qk-session">Apuntar sesión</button>`});
  }
  // hábitos y sueño
  { const sn = sleepNeed(d), tags = c.tags;
    B.push({k:'hab', t:Math.min(sn.bed != null && sn.bed > 18 * 60 ? sn.bed - 60 : 21 * 60 + 30, 23 * 60), icon:'moon', title:'Cierre del día', done:Array.isArray(tags),
      txt:`${Array.isArray(tags) ? (tags.length ? 'Hábitos apuntados. ' : 'Nada especial hoy. ') : ''}Esta noche necesitas <b>${fmtMin(sn.need)}</b>${sn.bed != null ? `: a la cama a las <b>${m2hm(sn.bed)}</b>` : ''}.`,
      btn:`<button class="btn ${Array.isArray(tags) ? 'sm ghost' : ''}" data-act="v4-exp" data-k="hab">${Array.isArray(tags) ? 'Cambiar' : 'Hábitos de hoy'}</button>`, more: () => { UI.hbDay = d; return habitsRow(d); }}); }
  return B.sort((a, b) => a.t - b.t);
}
function v4BlockHTML(b, cls){
  const open = V4.exp === b.k && b.more;
  return `<div class="v4-b ${cls || ''} ${b.done ? 'done' : ''} ${b.info ? 'inf' : ''}" data-k="${b.k}"><div class="v4-t"><span>${b.done ? ic('check', 'sm') : m2hm(b.t)}</span><i style="${b.col ? '--c:' + b.col : ''}">${ic(b.icon, 'sm')}</i></div>
    <div class="v4-m"><h3>${b.title}${cls === 'now' ? '<em>Ahora</em>' : cls === 'late' ? '<em class="late">Pendiente</em>' : ''}</h3><p>${b.txt}</p></div>
    <div class="v4-a">${b.btn || ''}</div>${open ? `<div class="v4-x">${b.more()}<div class="v4-xc"><button class="btn sm" data-act="v4-exp" data-k="">Listo</button></div></div>` : ''}</div>`;
}

/* ---------- 1 · PÁGINA «HOY» ---------- */
function v4Line(d){   // el día en una frase
  const T = targets(d), tot = sumItems(dayItems(d)), rem = T.kcal - tot.kcal, pl = Math.max(0, T.p - tot.p), out = [];
  out.push(rem >= 0 ? `Te quedan <b>${fk(rem)} kcal</b>${pl > 15 ? ` y <b>${fk(pl)} g</b> de proteína` : ''}.` : `Llevas <b>${fk(-rem)} kcal</b> por encima de tu objetivo de hoy.`);
  const ses = sessionsOf(d), pend = ses.filter(x => !x.done), gy = workoutsOn(d).some(w => w.sport === 'fue') ? [] : v4Gym(d);
  const todo = pend.map(x => `<b>${esc(x.w.title || (SPORTS[x.w.sport] || SPORTS.otr).n)}</b>${planMinOf(x.w) ? ' (' + fmtMin(planMinOf(x.w)) + ')' : ''}`).concat(gy.map(g => `<b>${esc(g.title)}</b> (${fmtMin(g.min)})`));
  if(todo.length) out.push('Hoy toca ' + v4List(todo) + '.');
  else if(ses.length) out.push('Entreno de hoy, hecho.');
  else if(S.plan.length || S.workouts.length) out.push('Hoy descansas.');
  return {T, tot, rem, txt:out.join(' ')};
}
const v4Closed = ws => !!((v4P().close || {})[ws]);
function v4CloseNudge(){
  const t = todayISO(), wd = wday(t); if(wd !== 6 && wd !== 0) return '';
  const ws = weekStart(addD(t, -1)); if(v4Closed(ws) || !hasData()) return '';
  return `<div class="nudge">${ic('calendar')}<div>${wd === 6 ? 'Se acaba la semana' : 'Empieza semana nueva'}: <b>ciérrala en un minuto</b> y deja lista la siguiente.</div><button class="btn sm pri" data-act="v4-close">Cerrar la semana</button></div>`;
}
function pgHoy(){
  const d = todayISO(), L = v4Line(d), now = v4Now(), wt = (S.days[d] && S.days[d].water) || 0, T = L.T;
  let h = pageHead('Hoy', longDate(d), `<button class="btn" data-act="morning">${ic('sun', 'sm')} Tu día</button><button class="btn pri" data-act="quick">${ic('plus', 'sm')} Apuntar</button>`) + banners();
  { const nz = careAlertsHTML(d) + illHTML(d) + syncNudges() + speedNudge() + adaptNudge(d) + hitoNudge() + v4CloseNudge(); if(nz) h += `<div class="nudges">${nz}</div>`; }
  if(!hasData()) h += welcome();
  const pct = T.kcal ? clamp(L.tot.kcal / T.kcal * 100, 0, 100) : 0;
  h += `<section class="v4-top"><p class="v4-say">${L.txt}</p>
    <div class="lead-bar ${L.rem < 0 ? 'bad' : ''}"><i style="width:${pct}%"></i></div>
    <div class="v4-sub"><span><b>${fk(L.tot.kcal)}</b> de ${fk(T.kcal)} kcal</span><span>Proteína <b>${fk(L.tot.p)}</b> de ${fk(T.p)} g</span><a href="#dieta" class="muted">ver detalle ${ic('right', 'sm')}</a></div>
    <div class="v4-wat"><span>${ic('drop', 'sm')} Agua <b>${fmt(wt / 1000, 2)}</b> de ${fmt((T.water || S.profile.water || 0) / 1000, 2)} L</span><span><button class="btn sm" data-act="v4-water" data-v="250">+250 ml</button><button class="btn sm" data-act="v4-water" data-v="500">+500 ml</button></span></div>
    <button class="v4-saybar" data-act="v4-say">${ic('mic')}<span>Dilo o escríbelo: «desayuné dos huevos», «pesé 81,3»…</span></button></section>`;
  const B = v4Blocks(d), todo = B.filter(b => !b.done && !b.info), nxt = todo.find(b => b.t >= now - 90) || null;
  // lo siguiente arriba; después lo que viene y, al final, lo que se quedó atrás
  const late = b => !b.info && b.t < now - 90 && b !== nxt, pend = B.filter(b => !b.done && b === nxt).concat(B.filter(b => !b.done && b !== nxt && !late(b)), B.filter(b => !b.done && late(b))), done = B.filter(b => b.done);
  h += `<div class="v4-tl">${pend.length ? pend.map(b => v4BlockHTML(b, b.info ? '' : b === nxt ? 'now' : late(b) ? 'late' : '')).join('') : `<div class="v4-all">${ic('check')}<div><b>Todo lo de hoy está hecho.</b><span>Mañana más.</span></div></div>`}</div>`;
  if(done.length) h += `<details class="v4-done" ${V4.exp && done.some(b => b.k === V4.exp) ? 'open' : ''}><summary>${ic('check', 'sm')} Hecho hoy <b>${done.length}</b><span class="muted">${done.map(b => b.title.replace(/<[^>]+>/g, '')).slice(0, 4).join(' · ')}${done.length > 4 ? '…' : ''}</span></summary><div class="v4-tl">${done.map(b => v4BlockHTML(b, '')).join('')}</div></details>`;
  h += `<div class="v4-foot"><a class="btn" href="#resumen">${ic('act', 'sm')} Resumen y gráficas</a><button class="btn" data-act="v4-ics">${ic('calendar', 'sm')} Semana al calendario</button><button class="btn" data-act="v4-close">${ic('flag', 'sm')} Cerrar la semana</button></div>`;
  return {html:h};
}

/* ---------- 2 · BOTÓN «+» y hoja de cada comida ---------- */
function v4Quick(){
  const d = todayISO(), m = suggestMeal(), lw = latestWeight(), wt = (S.days[d] && S.days[d].water) || 0, bw = S.body[d] && S.body[d].w, care = careOn();
  const tp = S.tpl.slice().sort((a, b) => (b.used || 0) - (a.used || 0)).slice(0, 4), q = (act, icon, t, s, ex = '') => `<button class="qk-b" data-act="${act}" ${ex}>${ic(icon, 'lg')}<b>${t}</b><small>${s}</small></button>`;
  openModal(`<div class="qk v4q">
    <button class="v4-saybar" data-act="v4-say">${ic('mic')}<span>Dilo o escríbelo todo de una vez</span></button>
    <div class="qk-grid">
      ${q('v4-meal', 'food', 'Comida', MEALS.find(x => x.id === m).n, `data-m="${m}"`)}
      ${q('qk-weight', 'body', 'Peso', bw ? fmt(bw, 1) + ' kg hoy' : lw ? 'Último: ' + fmt(lw, 1) + ' kg' : 'Primera pesada')}
      ${q('qk-session', 'act', 'Entreno', 'Apuntar una sesión')}
      ${q('v4-go', care ? 'heart' : 'bolt', care ? 'Síntomas' : 'Cómo estoy', care ? 'Cómo te encuentras' : 'Energía y ánimo', `data-k="${care ? 'sx' : 'ck'}"`)}
      ${q('v4-photo', 'scan', 'Foto del plato', 'La IA lo reconoce')}
      ${q('qk-scan', 'scan', 'Código de barras', 'Producto envasado')}
      ${q('v4-go', 'moon', 'Hábitos', 'Cierre del día', 'data-k="hab"')}
      ${q('qk-morning', 'sun', 'Tu día', 'Recuperación y plan')}
    </div>
    <div class="qk-row"><span>Agua hoy <b>${fmt(wt / 1000, 2)} L</b></span><span style="display:flex;gap:6px"><button class="btn sm" data-act="qk-water" data-v="250">+250 ml</button><button class="btn sm" data-act="qk-water" data-v="500">+500 ml</button></span></div>
    ${tp.length ? `<div class="sub-h" style="margin:18px 0 2px">Plantillas</div>${tp.map(t => tplRow(t)).join('')}` : ''}
  </div>`, {title:'Apuntar', cls:'sheet'});
}
let V4M = null;
function v4MealOpen(m, d){
  d = d || todayISO(); const M = v4Meals(d).find(x => x.id === m) || {id:m, n:(MEALS.find(x => x.id === m) || {}).n || 'Comida', plan:[], log:[], kcal:0};
  const fr = v4Freq(m, d), tp = S.tpl.filter(t => t.m === m).slice(0, 3), mt = v4MealT()[m];
  V4M = {m, d, fr};
  const row = (act, icon, t, s, ex = '', pri = '') => `<button class="v4-row ${pri}" data-act="${act}" data-m="${m}" data-meal="${m}" data-d="${d}" ${ex}>${ic(icon)}<span><b>${t}</b>${s ? `<small>${s}</small>` : ''}</span>${ic('right', 'sm')}</button>`;
  openModal(`<div class="v4-ms">
    ${M.log.length ? `<p class="hint" style="margin:0 0 10px">Ya apuntado: ${esc(foodsTxt(M.log))} · ${fk(sumItems(M.log).kcal)} kcal.</p>` : ''}
    ${M.plan.length ? row('v4-eat', 'check', 'Comí lo del menú', M.plan.map(r => v4Short(r.f) + ' ' + v4Qty(r)).join(' · ') + ' · ' + fk(M.kcal) + ' kcal', '', 'pri') + row('v4-eat-cam', 'edit', 'Lo del menú, pero cambié algo', 'Lo apunto y lo ajustas en el diario') : ''}
    ${row('v4-m-text', 'pen', SR ? 'Escribirlo o dictarlo' : 'Escribirlo', '«80 g de avena, un plátano y leche»')}
    ${row('add-food', 'search', 'Buscar un alimento', 'En tu base de alimentos')}
    ${row('v4-photo', 'scan', 'Foto del plato', 'La IA reconoce los alimentos y los gramos')}
    ${row('v4-m-scan', 'scan', 'Código de barras', 'Producto envasado')}
    ${fr.length ? `<div class="sub-h" style="margin:16px 0 4px">Lo que más repites</div>${fr.map((o, i) => `<div class="tp-row"><div><b>${esc(foodsTxt(o.its))}</b><small>${o.n} veces · ${fk(sumItems(o.its).kcal)} kcal</small></div><button class="btn sm" data-act="v4-rep" data-i="${i}">${ic('plus', 'sm')} Añadir</button></div>`).join('')}` : ''}
    ${tp.length ? `<div class="sub-h" style="margin:16px 0 4px">Tus plantillas</div>${tp.map(t => tplRow(t, m)).join('')}` : ''}
    ${m !== 'ent' && !M.log.length ? `<div class="v4-msf"><button class="btn sm ghost" data-act="v4-skip" data-m="${m}" data-d="${d}">Hoy no la hago</button></div>` : ''}
  </div>`, {title:M.n + (mt ? ' · ' + mt : ''), cls:'sheet'});
}
function v4LogMenu(m, d, st){
  const rs = solveDay(d).rows.filter(r => r.it.m === m); if(!rs.length) return false;
  const day = S.days[d] ||= {items:[]}; day.items ||= [];
  rs.forEach(r => day.items.push(Object.assign({id:uid('i'), m, f:r.it.f, g:r.g}, r.it.u ? {u:r.it.u} : {})));
  mlSet(d, m, st); if(mlOf(d, m) !== st) mlSet(d, m, st);
  return true;
}
/* sesión de cardio hecha, en dos toques */
let V4D = null;
function v4DidOpen(id){
  const p = planById(id); if(!p) return; const sp = SPORTS[p.sport] || SPORTS.otr; V4D = {id, rpe:5};
  openModal(`<div class="fld"><label for="v4d-m">Minutos</label><input class="inp" id="v4d-m" type="number" inputmode="numeric" min="1" value="${Math.round(planMinOf(p) || 60)}" style="font-size:22px;font-weight:600"></div>
    <div class="fld" style="margin-top:14px"><label>¿Cómo de dura ha sido? <span class="muted">1 muy suave · 10 al límite</span></label><div class="seg v4-rpe">${[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(v => `<button class="${v === 5 ? 'on' : ''}" data-act="v4d-rpe" data-v="${v}">${v}</button>`).join('')}</div></div>
    <p class="hint" style="margin-top:12px">Si tu reloj sube luego esta sesión, Pulso las une y se queda con sus datos.</p>`,
    {title:esc(p.title || sp.n) + ' · hecha', foot:`<button class="btn ghost" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="v4d-save">${ic('check', 'sm')} Guardar</button>`});
}
function v4DidSave(){
  const p = V4D && planById(V4D.id), min = Math.round(pn($('#v4d-m').value) || 0); if(!p) return; if(!(min > 0)){ toast('Indica los minutos'); return; }
  const u = snapshotUndo('Sesión guardada');
  S.workouts.push({id:uid('w'), date:p.date, sport:p.sport, title:p.title || (SPORTS[p.sport] || SPORTS.otr).n, min, km:'', hr:'', rpe:V4D.rpe, tss:'', kcal:'', notes:'', ex:[], planMin:planMinOf(p) || '', desc:p.desc || '', coach:p.coach || ''});
  S.plan = S.plan.filter(x => x.id !== p.id); save(); closeModal(true); render(); u();
}

/* ---------- 5 · APUNTAR HABLANDO, ESCRIBIENDO O CON FOTO ---------- */
let V4S = null;
if(typeof SK !== 'undefined'){
  SK.apunta = `SKILL · APUNTAR EL DÍA (voz, texto o foto)
El usuario cuenta de una vez lo que ha hecho: lo que ha comido o bebido, su peso, el agua y sus entrenos. Sepáralo y entrégalo con la herramienta.
- Comidas: una entrada por comida (des, mm, alm, mer, cen; ent = durante el entreno o picoteo). Si no dice cuál, dedúcela por la hora actual y por las horas de sus comidas. Identifica cada alimento y estima su peso en gramos tal como se come. Unidades a gramos (huevo 55 g, rebanada de pan de molde 30 g, plátano 120 g sin piel, arepa mediana 100 g, vaso 200–250 ml). No olvides aceite de cocinar, salsas y bebidas con calorías. Si dudas, ración media y confianza «baja». Usa los alimentos de la lista (con su id) siempre que encajen.
- Foto: usa referencias (plato llano ≈ 26–28 cm, tenedor ≈ 19 cm). Si la foto es de una etiqueta o un envase, apunta el producto.
- Peso corporal en kg solo si lo dice. Agua en ml solo si la menciona (un vaso = 250 ml).
- Entrenos: deporte (car = correr, bic = bici o rodillo, nat = nadar, fue = gimnasio o pesas, otr = otro), minutos, y km o esfuerzo percibido (1–10) si los dice.
- No inventes nada que no haya dicho o no se vea. Lo que no entiendas, explícalo en «nota» en una frase.`;
  TOOLS.apuntar_dia = {name:'apuntar_dia', description:'Lo que el usuario ha dicho que ha comido, pesado, bebido y entrenado, listo para apuntarlo.', input_schema:{type:'object', properties:{
    comidas:{type:'array', items:{type:'object', properties:{comida:{type:'string', enum:['des', 'mm', 'alm', 'mer', 'cen', 'ent']}, items:{type:'array', items:{type:'object', properties:{id:{type:'string'}, food:{type:'string'}, g:{type:'number'}, confianza:{type:'string', enum:['alta', 'media', 'baja']}}, required:['food', 'g']}}}, required:['comida', 'items']}},
    peso_kg:{type:'number'}, agua_ml:{type:'number'},
    sesiones:{type:'array', items:{type:'object', properties:{deporte:{type:'string', enum:['car', 'bic', 'nat', 'fue', 'otr']}, titulo:{type:'string'}, min:{type:'number'}, km:{type:'number'}, rpe:{type:'integer'}}, required:['deporte', 'min']}},
    nota:{type:'string'}}, required:[]}};
  AI_EFF.apunta = 'low';
}
const v4HasAI = () => typeof aiOn === 'function' && aiOn();
function v4SayOpen(pre){
  V4S = {img:null, d:todayISO(), res:null, meal:(pre && pre.m) || null, busy:false};
  const ai = v4HasAI();
  openModal(`<div class="v4s"><div class="tx-top"><textarea class="inp" id="v4s-t" rows="3" placeholder="Ej.: «Me pesé, 81,3. Desayuné dos huevos con pan y un café con leche, y luego hice 40 minutos de rodillo»"></textarea>
      ${SR ? `<button class="btn tx-mic" data-act="v4s-mic" aria-label="Dictar" title="Dictar">${ic('mic')}</button>` : ''}</div>
    <div class="v4s-r"><label class="btn" id="v4s-ph"><input type="file" accept="image/*" capture="environment" data-ch="v4s-photo" hidden>${ic('scan', 'sm')} Foto del plato</label>
      <span class="muted">${ai ? 'La IA separa comidas, peso, agua y entrenos. Nada se guarda hasta que lo confirmes.' : 'Sin clave de IA: reconozco comidas sencillas, peso, agua y minutos de entreno. La foto necesita la IA (Ajustes → Pulso IA).'}</span></div>
    <div id="v4s-out"></div></div>`,
    {title:'Apuntar hablando, escribiendo o con foto', cls:'lg', foot:`<button class="btn ghost" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="v4s-go" id="v4s-go">${ic('check', 'sm')} Entender</button>`});
  setTimeout(() => { const el = $('#v4s-t'); if(el && !(pre && pre.photo)) el.focus(); if(pre && pre.photo){ const i = $('#v4s-ph input'); if(i) i.click(); } }, 60);
}
function v4SayMic(btn){
  if(!SR) return; const r = new SR(); r.lang = 'es-ES'; r.interimResults = false; r.maxAlternatives = 1; btn.classList.add('on');
  r.onresult = e => { const t = e.results[0][0].transcript, el = $('#v4s-t'); if(el) el.value = (el.value.trim() ? el.value.trim() + '. ' : '') + t; };
  r.onerror = e => toast(e.error === 'not-allowed' || e.error === 'service-not-allowed' ? 'Permite el micrófono para dictar' : 'No te he entendido: prueba otra vez');
  r.onend = () => btn.classList.remove('on');
  try{ r.start(); }catch(e){ btn.classList.remove('on'); }
}
async function v4SayPhoto(el){
  const f = el.files && el.files[0]; if(!f || !V4S) return;
  try{
    const img = await new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ko; i.src = URL.createObjectURL(f); });
    const k = Math.min(1, 1100 / Math.max(img.width, img.height)), c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    const url = c.toDataURL('image/jpeg', 0.82); V4S.img = url.split(',')[1];
    const ph = $('#v4s-ph'); if(ph) ph.innerHTML = `<input type="file" accept="image/*" capture="environment" data-ch="v4s-photo" hidden><img src="${url}" alt="Foto"> Cambiar foto`;
  }catch(e){ toast('No he podido leer esa foto'); }
}
// sin IA: lo básico con expresiones y el buscador de alimentos de la app (el resultado se puede corregir antes de apuntar)
function v4Local(txt){
  const R = {comidas:[], sesiones:[], nota:''}; let s = ' ' + txt.replace(/\s+/g, ' ').trim() + ' ';
  const num = q => ({un:1, una:1, uno:1, dos:2, tres:3, cuatro:4, media:0.5, medio:0.5})[q.toLowerCase()] ?? parseFloat(q.replace(',', '.'));
  s = s.replace(/(?:me\s+)?(?:he\s+)?(?:pes[eéo]|peso|pesaba|pesado)\D{0,14}?(\d{2,3}(?:[.,]\d{1,2})?)\s*(?:kg|kilos?)?/i, (a, v) => { const n = parseFloat(v.replace(',', '.')); if(n > 30 && n < 250){ R.peso_kg = n; return ' . '; } return a; });
  s = s.replace(/(\d+(?:[.,]\d+)?|un|una|dos|tres|cuatro|medio)\s*(ml|l|litros?|vasos?|botellas?)\s*(?:de\s+)?agua/gi, (a, q, u) => { u = u.toLowerCase(); R.agua_ml = (R.agua_ml || 0) + Math.round(num(q) * (u === 'ml' ? 1 : /^vaso/.test(u) ? 250 : /^botella/.test(u) ? 500 : 1000)); return ' . '; });
  const SPX = [['car', /^(corr|carrera|trot|rodaje|running)/], ['bic', /^(bici|rodillo|ciclis|spinning|pedal)/], ['nat', /^(nad|nataci|piscina)/], ['fue', /^(gimnasio|pesas|fuerza|gym)/]], spOf = w => (SPX.find(x => x[1].test(norm(w))) || [])[0];
  const mins = (q, u) => Math.round(/^h/i.test(u) ? num(q) * 60 : num(q));
  s = s.replace(/(\d+(?:[.,]\d+)?|una|un|media)\s*(min(?:utos?)?|h(?:oras?)?)\s*(?:y\s+media\s+)?(?:de\s+|en\s+|en\s+el\s+|en\s+la\s+)?([a-záéíóúñ]+)/gi, (a, q, u, w) => { const sp = spOf(w); if(!sp) return a; R.sesiones.push({deporte:sp, min:mins(q, u)}); return ' . '; });
  s = s.replace(/(?:he\s+|hice\s+)?([a-záéíóúñ]+)\s+(?:durante\s+)?(\d+(?:[.,]\d+)?|una|un|media)\s*(min(?:utos?)?|h(?:oras?)?)(?![a-záéíóúñ])/gi, (a, w, q, u) => { const sp = spOf(w); if(!sp) return a; R.sesiones.push({deporte:sp, min:mins(q, u)}); return ' . '; });
  const VB = [['des', /\b(?:he\s+)?desayun[a-zéó]*|\b(?:de|en el|para el|al)\s+desayuno\b/i], ['mm', /\ba\s+media\s+mañana\b/i], ['alm', /\b(?:he\s+)?(?:almorc|almorz|com[ií])[a-zéó]*|\b(?:de|en el|para el|al)\s+almuerzo\b/i], ['mer', /\b(?:he\s+)?merend[a-zéó]*|\b(?:de|en la|para la|a la)\s+merienda\b/i], ['cen', /\b(?:he\s+)?cen[eéó][a-z]*|\b(?:de|en la|para la|a la)\s+cena\b/i]];
  let cur = (V4S && V4S.meal) || null; const by = {}, miss = [];
  s.split(/[.;\n,]| y luego | y despu[eé]s | luego | despu[eé]s | y /i).map(x => x.trim()).filter(Boolean).forEach(seg => {
    let body = seg; for(const [k, rx] of VB){ if(rx.test(body)){ cur = k; body = body.replace(rx, ' '); break; } }
    body = body.replace(/\b(?:hoy|ayer|esta mañana|esta tarde|esta noche|también|tambien|me|he|luego|para|tomé|tome|tomado|bebí|bebi|bebido|me he)\b/gi, ' ').replace(/\s+/g, ' ').trim();
    if(norm(body).replace(/[^a-z0-9]/g, '').length < 3) return;
    const rows = parseFoodText(body).filter(r => r.f && r.g > 0); if(!rows.length){ miss.push(body); return; }
    const m = cur || suggestMeal(); (by[m] ||= []).push(...rows.map(r => { const w = norm(r.name).split(/\s+/)[0], first = f => norm(f.n).split(/[\s,(]+/)[0], c = first(r.f) !== w ? (r.cands || []).find(x => first(x) === w) : null, f = c || r.f;   // «pan» es pan, no panceta
      return {id:f.id, food:f.n, g:c ? Math.round(gramsFor(f, r.q, r.u)) : r.g, q:r.name}; }));
  });
  R.comidas = Object.keys(by).map(m => ({comida:m, items:by[m]}));
  if(miss.length) R.nota = 'No he reconocido ' + v4List(miss.map(x => '«' + x + '»')) + '.';
  return R;
}
async function v4SayGo(){
  if(!V4S || V4S.busy) return; const txt = ($('#v4s-t').value || '').trim(), out = $('#v4s-out'), go = $('#v4s-go');
  if(!txt && !V4S.img){ toast('Di, escribe o fotografía lo que quieres apuntar'); return; }
  let r;
  if(v4HasAI()){
    V4S.busy = true; if(go) go.disabled = true; out.innerHTML = aiLoading(V4S.img ? 'Mirando la foto…' : 'Entendiendo lo que has dicho…'); const tok = V4S;
    try{
      const d = V4S.d, mt = v4MealT(), ms = v4Meals(d);
      const ctx = ctxFoods() + `\n\nAHORA: ${aiDate(d)}, ${nowHM()}. Horas de sus comidas: ${MEALS.filter(m => mt[m.id]).map(m => m.id + ' ' + mt[m.id]).join(', ')}.` + (ms.some(M => M.log.length) ? '\nYa apuntado hoy: ' + ms.filter(M => M.log.length).map(M => M.id + ' (' + foodsTxt(M.log) + ')').join('; ') + '.' : '');
      r = await aiRun('apunta', ctx, (V4S.meal ? `La comida es ${(MEALS.find(m => m.id === V4S.meal) || {}).n}. ` : '') + (txt ? 'Ha dicho: «' + txt + '»' : 'Mira la foto y apunta lo que se ve.') + (txt && V4S.img ? ' Mira también la foto.' : ''), 'apuntar_dia', {max:2200, images:V4S.img ? [V4S.img] : []});
    }catch(e){ if(V4S === tok){ V4S.busy = false; if(go) go.disabled = false; out.innerHTML = aiErr(e); } return; }
    if(V4S !== tok || !MODAL) return; V4S.busy = false; if(go) go.disabled = false;
  } else {
    if(!txt){ toast('La foto necesita la IA: escribe o dicta lo que has comido'); return; }
    r = v4Local(txt);
  }
  V4S.res = {
    meals:(r.comidas || []).map(c => ({m:MEALS.some(x => x.id === c.comida) ? c.comida : (V4S.meal || suggestMeal()), rows:(c.items || []).map(it => { const f = (it.id && FOOD_MAP.get(it.id)) || resolveFood(it.food) || null; return {f, name:it.food, cands:foodCands(it.q || it.food, 6).filter(x => x !== f), g:Math.round(+it.g || 0), low:it.confianza === 'baja', on:true}; })})).filter(c => c.rows.length),
    w:+r.peso_kg > 20 && +r.peso_kg < 400 ? r1(+r.peso_kg) : null, wOn:true, wat:+r.agua_ml > 0 ? Math.round(+r.agua_ml) : null, watOn:true,
    ses:(r.sesiones || []).filter(x => +x.min > 0).map(x => ({sp:SPORTS[x.deporte] ? x.deporte : 'otr', t:x.titulo || '', min:Math.round(+x.min), km:+x.km > 0 ? +x.km : '', rpe:+x.rpe >= 1 && +x.rpe <= 10 ? Math.round(+x.rpe) : '', on:true})), nota:r.nota || ''};
  v4SayRender();
}
function v4SayRender(){
  const R = V4S && V4S.res, out = $('#v4s-out'); if(!R || !out) return;
  const n = R.meals.reduce((a, c) => a + c.rows.filter(x => x.f && x.on && x.g > 0).length, 0) + (R.w && R.wOn ? 1 : 0) + (R.wat && R.watOn ? 1 : 0) + R.ses.filter(x => x.on).length;
  const ck = (k, on) => `<input type="checkbox" data-ch="v4s-on" data-k="${k}" ${on ? 'checked' : ''} aria-label="Apuntar esto">`;
  let h = '';
  if(R.w) h += `<div class="v4s-l">${ck('w', R.wOn)}${ic('body', 'sm')}<span><b>Peso</b></span><span class="it-g"><input class="inp sm" type="number" step="0.1" value="${R.w}" data-ch="v4s-v" data-k="w" aria-label="Peso">kg</span></div>`;
  R.meals.forEach((c, ci) => { const tot = sumItems(c.rows.filter(x => x.f && x.on).map(x => ({f:x.f.id, g:x.g})));
    h += `<div class="v4s-h"><select class="inp sm" data-ch="v4s-meal" data-i="${ci}" aria-label="Comida">${MEALS.map(m => `<option value="${m.id}" ${m.id === c.m ? 'selected' : ''}>${m.n}</option>`).join('')}</select><span class="muted">${fk(tot.kcal)} kcal · P ${fk(tot.p)} g</span></div>`
      + c.rows.map((x, i) => x.f ? `<div class="v4s-l">${ck('f' + ci + '-' + i, x.on)}${ic('food', 'sm')}${x.cands.length ? `<select class="inp sm" data-ch="v4s-food" data-k="f${ci}-${i}" aria-label="Alimento">${[x.f].concat(x.cands).map(f => `<option value="${f.id}">${esc(fname(f))}</option>`).join('')}</select>` : `<span><b>${esc(x.f.n)}</b></span>`}${x.low ? '<em>a ojo</em>' : ''}<span class="it-g"><input class="inp sm" type="number" min="0" step="any" value="${x.g}" data-ch="v4s-v" data-k="f${ci}-${i}" aria-label="Gramos">g</span></div>`
        : `<div class="v4s-l bad">${ic('alert', 'sm')}${x.cands.length ? `<select class="inp sm" data-ch="v4s-food" data-k="f${ci}-${i}" aria-label="Alimento"><option value="">«${esc(x.name)}»: elige el más parecido…</option>${x.cands.map(f => `<option value="${f.id}">${esc(fname(f))}</option>`).join('')}</select>` : `<span>«${esc(x.name)}» no está en tu base</span>`}<button class="btn sm" data-act="v4s-find" data-q="${esc(x.name)}" data-m="${c.m}">Buscar</button></div>`).join(''); });
  if(R.wat) h += `<div class="v4s-l">${ck('wat', R.watOn)}${ic('drop', 'sm')}<span><b>Agua</b></span><span class="it-g"><input class="inp sm" type="number" step="50" value="${R.wat}" data-ch="v4s-v" data-k="wat" aria-label="Agua">ml</span></div>`;
  R.ses.forEach((x, i) => { const sp = SPORTS[x.sp] || SPORTS.otr; h += `<div class="v4s-l">${ck('s' + i, x.on)}${ic(sp.icon, 'sm')}<span><b>${esc(x.t || sp.n)}</b>${x.km ? ` · ${fmt(x.km, 1)} km` : ''}${x.rpe ? ` · esfuerzo ${x.rpe}/10` : ''}</span><span class="it-g"><input class="inp sm" type="number" min="1" value="${x.min}" data-ch="v4s-v" data-k="s${i}" aria-label="Minutos">min</span></div>`; });
  out.innerHTML = (R.nota ? `<p class="hint">${esc(R.nota)}</p>` : '') + (h ? `<div class="v4s-res">${h}</div>` : '<p class="hint">No he encontrado nada que apuntar. Prueba a decirlo de otra forma.</p>');
  const f = MODAL && MODAL.el.querySelector('.modal-f'); if(f) f.innerHTML = `<button class="btn ghost" data-act="close-modal">Descartar</button><button class="btn" data-act="v4s-go" id="v4s-go">Volver a entender</button><button class="btn pri" data-act="v4s-apply" ${n ? '' : 'disabled'}>${ic('check', 'sm')} Apuntar${n ? ' ' + n : ''}</button>`;
}
function v4SayApply(){
  const R = V4S && V4S.res; if(!R) return; const d = V4S.d, L = [];
  const u = snapshotUndo('Apuntado');
  R.meals.forEach(c => { const ok = c.rows.filter(x => x.f && x.on && x.g > 0); if(!ok.length) return; const day = S.days[d] ||= {items:[]}; day.items ||= [];
    ok.forEach(x => day.items.push({id:uid('i'), m:c.m, f:x.f.id, g:r1(x.g)})); L.push((MEALS.find(m => m.id === c.m) || {}).n.toLowerCase()); });
  if(R.w && R.wOn){ S.body[d] = Object.assign(S.body[d] || {}, {w:r1(R.w)}); L.push('peso'); }
  if(R.wat && R.watOn){ const day = S.days[d] ||= {items:[]}; day.water = (day.water || 0) + R.wat; L.push('agua'); }
  R.ses.filter(x => x.on && x.min > 0).forEach(x => { const sp = SPORTS[x.sp] || SPORTS.otr, pi = S.plan.findIndex(p => p.date === d && p.sport === x.sp), w = {id:uid('w'), date:d, sport:x.sp, title:x.t || sp.n, min:x.min, km:x.km || '', hr:'', rpe:x.rpe || 5, tss:'', kcal:'', notes:'', ex:[]};
    if(pi >= 0){ const p = S.plan[pi]; w.planMin = planMinOf(p) || ''; w.desc = p.desc || ''; w.coach = p.coach || ''; if(p.title) w.title = p.title; S.plan.splice(pi, 1); }
    S.workouts.push(w); L.push('entreno'); });
  if(!L.length){ toast('Nada que apuntar'); return; }
  save(); closeModal(true); render(); u();
}

/* ---------- 4 · LENGUAJE LLANO ---------- */
const V4_FOLD = ['cuerpo', 'recuperacion', 'semana'];
function v4Plain(r){
  const d = todayISO(), L = [], B = [];
  if(r === 'dieta'){
    const x = CUR || d, T = targets(x), tot = sumItems(dayItems(x)), rem = T.kcal - tot.kcal, pl = T.p - tot.p;
    if(x === d){
      L.push(tot.kcal ? `Hoy llevas <b>${fk(tot.kcal)}</b> de ${fk(T.kcal)} kcal: ${rem >= 0 ? `te quedan <b>${fk(rem)}</b>` : `te has pasado <b>${fk(-rem)}</b>`}.` : `Hoy te tocan <b>${fk(T.kcal)} kcal</b> y aún no has apuntado nada.`);
      if(pl > 15) L.push(`Te faltan <b>${fk(pl)} g de proteína</b>.`); else if(tot.kcal) L.push('La proteína de hoy ya está cubierta.');
      const nx = v4Meals(d).find(M => !M.done && M.id !== 'ent'); if(nx){ L.push(`Siguiente: <b>${nx.n.toLowerCase()}</b>${nx.t != null ? ' a las ' + m2hm(nx.t) : ''}${nx.plan.length ? ' (' + nx.plan.slice(0, 3).map(q => v4Short(q.f)).join(', ') + ')' : ''}.`); B.push(`<button class="btn sm pri" data-act="v4-meal" data-m="${nx.id}">${ic('plus', 'sm')} Apuntar ${nx.n.toLowerCase()}</button>`); }
    } else L.push(`${cap(midDate(x))}: <b>${fk(tot.kcal)}</b> de ${fk(T.kcal)} kcal${tot.kcal ? (Math.abs(rem) <= T.kcal * 0.08 ? ', clavado' : rem > 0 ? ', por debajo' : ', por encima') : ''}.`);
  }
  if(r === 'entreno'){
    const ses = sessionsOf(d), pend = ses.filter(x => !x.done), gy = workoutsOn(d).some(w => w.sport === 'fue') ? [] : v4Gym(d), WT = weekTrain(d);
    const todo = pend.map(x => `<b>${esc(x.w.title || (SPORTS[x.w.sport] || SPORTS.otr).n)}</b>${planMinOf(x.w) ? ' (' + fmtMin(planMinOf(x.w)) + ')' : ''}`).concat(gy.map(g => `<b>${esc(g.title)}</b> (${fmtMin(g.min)})`));
    L.push(todo.length ? 'Hoy toca ' + v4List(todo) + '.' : ses.length ? 'El entreno de hoy ya está hecho.' : 'Hoy no toca entrenar.');
    if(WT.pM) L.push(`Esta semana llevas <b>${fmtMin(WT.dM)}</b> de ${fmtMin(WT.pM)} planificadas.`); else if(WT.dM) L.push(`Esta semana llevas <b>${fmtMin(WT.dM)}</b> de entreno.`);
    for(let i = 1; i <= 6; i++){ const x = addD(d, i), g = v4Gym(x); if(g.length){ L.push(`Próximo gimnasio: <b>${v4Day(x).toLowerCase()}</b>, ${esc(g[0].title)}.`); break; } }
    if(gy.length) B.push(`<button class="btn sm pri" data-act="live-start" data-v="${gy[0].v}">${ic('act', 'sm')} Empezar ${esc(gy[0].title)}</button>`);
  }
  if(r === 'cuerpo'){
    const ws = wsCached(), last = ws[ws.length - 1], wr = weeklyRate(ws), rb = rateBand(), bc = bodyComp(d);
    if(!last) L.push('Aún no hay pesadas. Apunta la primera y Pulso empieza a calcular tu tendencia.');
    else { L.push(`Tu peso real (la tendencia, sin los vaivenes del agua) es <b>${fmt(last.tr, 1)} kg</b>.`);
      if(wr != null) L.push(`Vas a <b>${sgn(wr, 2)} kg por semana</b>: ${wr >= rb.lo - 0.05 && wr <= rb.hi + 0.05 ? 'justo el ritmo que buscas.' : rb.mid < 0 ? (wr > rb.hi ? 'más lento de lo que buscas.' : 'más rápido de lo que buscas; cuida no perder músculo.') : (wr < rb.lo ? 'por debajo de lo que buscas.' : 'por encima de lo que buscas.')}`);
      if(bc) L.push(`Grasa estimada: <b>${fmt(bc.bf, 0)} %</b>${bc.how === 'imc' || bc.how === 'rfm' ? ' (orientativa' + (bc.need.length ? '; con ' + v4List(bc.need) + ' afina más' : '') + ')' : ''}. En reposo gastas unas <b>${fk(bc.bmr)} kcal</b> al día.`); }
    B.push(`<button class="btn sm pri" data-act="qk-weight">${ic('plus', 'sm')} Apuntar peso</button>`);
  }
  if(r === 'recuperacion'){
    const rd = readiness(d), lv = readyLevel(rd ? rd.score : null), lw = lastWellDate(d, 1), W = lw ? S.well[lw] : null, sn = sleepNeed(d), prev = sleepNeed(addD(d, -1));
    L.push(rd ? `Recuperación <b>${lv.t.toLowerCase()}</b> (${Math.round(rd.score)} de 100). ${lv.rec}` : lv.rec);
    if(W && W.sleepMin) L.push(`Anoche dormiste <b>${fmtMin(W.sleepMin)}</b>${prev.need ? (W.sleepMin >= prev.need - 20 ? ', lo que necesitabas.' : ', ' + fmtMin(prev.need - W.sleepMin) + ' menos de lo que necesitabas.') : '.'}`);
    L.push(`Esta noche: <b>${fmtMin(sn.need)}</b>${sn.bed != null ? `, a la cama a las <b>${m2hm(sn.bed)}</b>` : ''}.`);
  }
  if(r === 'semana'){
    const ws = addD(weekStart(addD(d, -1)), (typeof RV_OFF === 'number' ? RV_OFF : 0) * 7), R = weekReview(ws), pts = reviewPoints(R);
    L.push(`Semana del ${shortDate(R.ws)} al ${shortDate(R.we)}: <b>${pts.ok.length}</b> ${pts.ok.length === 1 ? 'cosa ha ido' : 'cosas han ido'} bien y <b>${pts.fix.length}</b> ${pts.fix.length === 1 ? 'se puede' : 'se pueden'} mejorar.`);
    if(pts.fix.length) L.push('Lo más importante: ' + pts.fix[0]); else if(pts.ok.length) L.push(pts.ok[0]);
    B.push(`<button class="btn sm pri" data-act="v4-close">${ic('flag', 'sm')} Cerrar la semana</button><button class="btn sm" data-act="v4-ics">${ic('calendar', 'sm')} Al calendario</button>`);
  }
  if(!L.length) return '';
  const fold = V4_FOLD.includes(r) && v4Simple(), open = !!V4.open[r];
  if(fold) B.push(`<button class="btn sm ${open ? 'ghost' : ''}" data-act="v4-det" data-r="${r}">${open ? 'Ocultar el detalle' : 'Ver el detalle'} ${ic(open ? 'up' : 'down', 'sm')}</button>`);
  return `<section class="v4-plain ${fold && !open ? 'fold' : ''}"><div class="v4-pk">${ic('info', 'sm')} En claro</div><p>${L.join(' ')}</p>${B.length ? `<div class="v4-pb">${B.join('')}</div>` : ''}</section>`;
}
function v4Inject(r){
  const main = $('#main'); if(!main) return; $$('.v4-plain, .v4-set', main).forEach(x => x.remove());
  const ph = $('.ph', main); if(!ph) return;
  if(r === 'ajustes'){ ph.insertAdjacentHTML('afterend', v4SettingsCard()); return; }
  const h = v4Plain(r); if(h) ph.insertAdjacentHTML('afterend', h);
}
function v4SettingsCard(){
  return `<div class="card v4-set"><h2><span class="h2l">Pulso v4 · el día a día</span></h2>
    <label class="switch"><input type="checkbox" data-ch="v4-simple" ${v4Simple() ? 'checked' : ''}> Modo sencillo: primero la frase clara, los números finos detrás de «Ver el detalle»</label>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px"><button class="btn sm" data-act="v4-ics">${ic('calendar', 'sm')} Semana al calendario</button><button class="btn sm" data-act="v4-close">${ic('flag', 'sm')} Cerrar la semana</button></div></div>`;
}

/* ---------- 6 · LA SEMANA AL CALENDARIO (.ics) ---------- */
let V4I = null;
const v4IcsEsc = s => String(s == null ? '' : s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
function v4IcsFold(line){   // líneas de 75 octetos como máximo (RFC 5545)
  const enc = new TextEncoder(); let out = '', cur = '', n = 0;
  for(const ch of line){ const b = enc.encode(ch).length; if(n + b > 73){ out += cur + '\r\n '; cur = ''; n = 1; } cur += ch; n += b; }
  return out + cur;
}
const v4IcsDT = (d, min) => d.replace(/-/g, '') + 'T' + String(Math.floor(min / 60) % 24).padStart(2, '0') + String(Math.round(min) % 60).padStart(2, '0') + '00';
function v4IcsEvents(o){
  const t = todayISO(), now = v4Now(), ev = [], mt = v4MealT();
  for(let i = 0; i < o.days; i++){ const d = addD(o.from, i); if(d < t) continue; const fut = m => d > t || m > now;
    if(o.peso){ const m = v4Wake(d); if(fut(m)) ev.push({uid:d + '-peso', d, st:m, min:5, t:'Pesarme', x:'En ayunas, después de ir al baño. Apúntalo en Pulso.'}); }
    const eaten = d === t ? new Set(v4Meals(d).filter(M => M.done).map(M => M.id)) : new Set();
    if(o.comidas) solveDay(d).rows.filter(r => !eaten.has(r.it.m)).reduce((a, r) => { (a.find(x => x.m === r.it.m) || a[a.push({m:r.it.m, rs:[]}) - 1]).rs.push(r); return a; }, []).forEach(g => { const m = hm2m(mt[g.m]); if(m == null || !fut(m)) return;
      const tot = sumItems(g.rs.map(r => ({f:r.it.f, g:r.g})));
      ev.push({uid:d + '-' + g.m, d, st:m, min:30, t:(MEALS.find(x => x.id === g.m) || {}).n + ': ' + g.rs.slice(0, 3).map(r => r.f.n.split(/[,(]/)[0].trim()).join(', ') + (g.rs.length > 3 ? '…' : ''),
        x:g.rs.map(r => '· ' + r.f.n + ' — ' + (r.u ? uQty(r.g, r.u) : fg(r.g) + ' g')).join('\n') + '\n' + fk(tot.kcal) + ' kcal · P ' + fk(tot.p) + ' · HC ' + fk(tot.c) + ' · G ' + fk(tot.fat) + ' g'}); });
    if(o.entrenos){ let end = 0;
      sessionsOf(d).forEach(x => { if(x.done) return; end = Math.max(end, x.en); if(!fut(x.st)) return; const w = x.w, sp = SPORTS[w.sport] || SPORTS.otr;
        ev.push({uid:d + '-p-' + w.id, d, st:x.st, min:planMinOf(w) || 60, t:sp.n + (w.title && w.title !== sp.n ? ': ' + w.title : ''), x:[w.desc, w.coach].filter(Boolean).join('\n\n').slice(0, 900)}); });
      if(!workoutsOn(d).some(w => w.sport === 'fue')) v4Gym(d).forEach((g, gi) => { const st = end ? end + 30 : hm2m((S.profile.trainT || {})[wday(d) >= 5 ? 'we' : 'wd']) ?? 1080; end = st + g.min; if(!fut(st)) return;
        ev.push({uid:d + '-g-' + gi, d, st, min:g.min, t:'Gimnasio: ' + g.title, x:(g.ex || []).map(e => '· ' + e).join('\n')}); }); }
  }
  return ev.sort((a, b) => a.d < b.d ? -1 : a.d > b.d ? 1 : a.st - b.st);
}
function v4IcsText(ev, alarm){
  const st = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z'), L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Pulso//Pulso v4//ES', 'CALSCALE:GREGORIAN', 'X-WR-CALNAME:Pulso'];
  ev.forEach(e => { const en = e.st + e.min, d2 = en >= 1440 ? addD(e.d, 1) : e.d;
    L.push('BEGIN:VEVENT', 'UID:pulso-' + e.uid + '@pulso', 'DTSTAMP:' + st, 'DTSTART:' + v4IcsDT(e.d, e.st), 'DTEND:' + v4IcsDT(d2, en % 1440), 'SUMMARY:' + v4IcsEsc(e.t));
    if(e.x) L.push('DESCRIPTION:' + v4IcsEsc(e.x));
    if(alarm >= 0) L.push('BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + v4IcsEsc(e.t), 'TRIGGER:-PT' + alarm + 'M', 'END:VALARM');
    L.push('END:VEVENT'); });
  L.push('END:VCALENDAR');
  return L.map(v4IcsFold).join('\r\n') + '\r\n';
}
function v4IcsOpen(which){
  const t = todayISO(), ws = weekStart(t), wd = wday(t);
  V4I = Object.assign({w:which || (wd >= 5 ? 'prox' : 'esta'), comidas:true, entrenos:true, peso:false, alarm:10}, V4I && !which ? {comidas:V4I.comidas, entrenos:V4I.entrenos, peso:V4I.peso, alarm:V4I.alarm, w:V4I.w} : {});
  openModal(`<div class="v4i" id="v4i"></div>`, {title:'Tu semana en el calendario', foot:`<button class="btn ghost" data-act="close-modal">Cerrar</button><button class="btn" data-act="v4i-dl">Descargar .ics</button><button class="btn pri" data-act="v4i-go">${ic('calendar', 'sm')} Añadir al calendario</button>`});
  v4IcsRender();
}
function v4IcsRange(){ const t = todayISO(), ws = weekStart(t); return V4I.w === 'prox' ? {from:addD(ws, 7), days:7} : {from:t, days:7 - wday(t)}; }
function v4IcsRender(){
  const el = $('#v4i'); if(!el) return; const R = v4IcsRange(), ev = v4IcsEvents(Object.assign({}, V4I, R)), by = {}; ev.forEach(e => { (by[e.d] ||= []).push(e); });
  const sw = (k, n) => `<label class="switch"><input type="checkbox" data-ch="v4i-k" data-k="${k}" ${V4I[k] ? 'checked' : ''}> ${n}</label>`;
  el.innerHTML = `<div class="seg" style="margin-bottom:14px"><button class="${V4I.w === 'esta' ? 'on' : ''}" data-act="v4i-w" data-v="esta">Lo que queda de esta semana</button><button class="${V4I.w === 'prox' ? 'on' : ''}" data-act="v4i-w" data-v="prox">La semana que viene</button></div>
    <div class="v4i-o">${sw('comidas', 'Comidas del menú')}${sw('entrenos', 'Entrenos')}${sw('peso', 'Pesarme al levantarme')}
      <label class="v4i-al">Aviso <select class="inp sm" data-ch="v4i-al">${[[-1, 'Sin aviso'], [0, 'A la hora'], [10, '10 min antes'], [30, '30 min antes'], [60, '1 h antes']].map(([v, n]) => `<option value="${v}" ${V4I.alarm === v ? 'selected' : ''}>${n}</option>`).join('')}</select></label></div>
    ${ev.length ? `<div class="v4i-l">${Object.keys(by).map(d => `<div class="v4i-d"><b>${cap(midDate(d))}</b>${by[d].map(e => `<span><i>${m2hm(e.st)}</i> ${esc(e.t)}</span>`).join('')}</div>`).join('')}</div><p class="hint"><b>${ev.length}</b> ${ev.length === 1 ? 'evento' : 'eventos'} del ${shortDate(R.from)} al ${shortDate(addD(R.from, R.days - 1))}. Si lo vuelves a añadir tras cambiar el menú o el plan, los eventos se actualizan en vez de duplicarse (depende de tu app de calendario).</p>`
      : `<p class="hint">No hay nada que llevar al calendario en esos días: prepara el menú de la semana o importa tu plan de entreno.</p>`}`;
  V4I.n = ev.length;
}
function v4IcsFile(){ const R = v4IcsRange(), ev = v4IcsEvents(Object.assign({}, V4I, R)); return ev.length ? {name:'pulso-semana-' + R.from + '.ics', text:v4IcsText(ev, V4I.alarm), n:ev.length} : null; }
async function v4IcsGo(dl){
  const F = v4IcsFile(); if(!F){ toast('No hay eventos que añadir'); return; }
  if(!dl){ try{ const file = new File([F.text], F.name, {type:'text/calendar'}); if(navigator.canShare && navigator.canShare({files:[file]})){ await navigator.share({files:[file], title:'Pulso · mi semana'}); return; } }catch(e){ if(e && e.name === 'AbortError') return; } }
  download(new Blob([F.text], {type:'text/calendar;charset=utf-8'}), F.name); toast(ic('check', 'sm') + ' ' + F.n + ' eventos en ' + F.name + ': ábrelo para añadirlos');
}

/* ---------- 7 · CIERRE DE SEMANA ---------- */
let V4C = null;
function v4CloseData(){
  const t = todayISO(), ws = weekStart(addD(t, -1)), nx = addD(ws, 7), R = weekReview(ws), pts = reviewPoints(R), P = S.profile, ch = [], notes = [];
  const rec = adaptRec(nx);
  if(rec && P.mode !== 'adapt' && P.mode !== 'manual' && rec.A.conf >= 0.4 && Math.abs(rec.avg - rec.cur) >= 100)
    ch.push({k:'adapt', on:true, t:`<b>Calorías:</b> usar tu gasto real (${fk(rec.A.est)} kcal/día). La media de la semana pasa de ${fk(rec.cur)} a <b>${fk(rec.avg)} kcal/día</b> para ${rateTxt()}.`, go:() => { S.profile.mode = 'adapt'; }});
  else if(rec && P.mode === 'adapt') notes.push(`Tus calorías ya se ajustan solas cada lunes: la media prevista es de <b>${fk(rec.cur)} kcal/día</b>.`);
  const days = Array.from({length:7}, (_, i) => addD(nx, i)), noMenu = days.filter(x => x >= t && mealsFor(x).some(m => !mnItems(x).some(i => i.m === m)));
  if(noMenu.length) ch.push({k:'menu', on:true, t:`<b>Menú:</b> preparar ${noMenu.length === 7 ? 'el de toda la semana' : 'los ' + noMenu.length + ' días que faltan'} del ${shortDate(nx)} al ${shortDate(addD(nx, 6))}, con tus gustos y tus calorías.`, go:() => { noMenu.forEach(x => mnPropose(x, false)); }});
  else notes.push('El menú de la semana que viene ya está preparado.');
  let gymN = 0, gymP = 0, hy = null;
  try{ const H = hyH(); if(H && mySports().includes('fue') && (P.gymGoal !== 'fuerza' || !hyTri())){ const W = hyWeek(nx), B = hyBuild(H, nx, W); hy = {wk:B.wk, n:B.sessions.length, deload:B.deload}; gymP = hyBuild(H, ws, hyWeek(ws)).sessions.length; gymN = S.workouts.filter(w => w.sport === 'fue' && w.date >= ws && w.date <= R.we).length; } }catch(e){}
  if(hy) notes.push(`Gimnasio: semana <b>${hy.wk + 1} de 5</b> (${HB_PH[hy.wk].toLowerCase()})${hy.deload ? ', de descarga: la mitad de series' : ''}, ${hy.n} sesiones.` + (gymP && gymN < gymP && R.we < t ? ` Esta hiciste ${gymN} de ${gymP}: si vas justo, elige el día de inicio en Entreno → Gimnasio.` : ''));
  if(R.wIn < 3) notes.push(`Solo te pesaste ${R.wIn} ${R.wIn === 1 ? 'día' : 'días'}: con 4 mañanas la tendencia es fiable.`);
  return {t, ws, nx, R, pts, ch, notes, days};
}
function v4CloseOpen(){
  const D = V4C = v4CloseData(), R = D.R, done = v4Closed(D.ws);
  const dayCell = x => { const ps = planOn(x).concat(v4Gym(x).map(g => ({sport:'fue', title:g.title}))), T = targets(x), mn = mnItems(x).length > 0;
    return `<div class="v4c-d"><b>${WD[wday(x)]} ${pISO(x).getDate()}</b><div>${ps.length ? ps.map(p => { const sp = SPORTS[p.sport] || SPORTS.otr; return `<i style="color:${sp.hex}" title="${esc(p.title || sp.n)}">${ic(sp.icon, 'sm')}</i>`; }).join('') : '<span class="muted">·</span>'}</div><small>${fk(T.kcal)} kcal</small><small class="${mn ? 'good' : 'muted'}">${mn ? 'menú' : 'sin menú'}</small></div>`; };
  openModal(`<div class="v4c">
    <div class="v4c-s"><div class="sub-h">${ic('check', 'sm')} Lo que ha ido bien</div>${D.pts.ok.length ? `<ul class="rv-l ok">${D.pts.ok.slice(0, 4).map(x => `<li>${ic('check', 'sm')}<span>${x}</span></li>`).join('')}</ul>` : '<p class="muted">Aún no hay datos suficientes de esta semana.</p>'}</div>
    <div class="v4c-s"><div class="sub-h">${ic('alert', 'sm')} A mejorar</div>${D.pts.fix.length ? `<ul class="rv-l fix">${D.pts.fix.slice(0, 3).map(x => `<li>${ic('alert', 'sm')}<span>${x}</span></li>`).join('')}</ul>` : '<p class="muted">Nada que corregir: semana redonda.</p>'}</div>
    <div class="v4c-s"><div class="sub-h">${ic('target', 'sm')} Qué cambia la semana que viene</div>
      ${D.ch.length ? D.ch.map((c, i) => `<label class="v4c-c"><input type="checkbox" data-ch="v4c-on" data-i="${i}" ${c.on ? 'checked' : ''}><span>${c.t}</span></label>`).join('') : '<p class="muted" style="margin:0 0 6px">No hace falta cambiar nada: sigue igual.</p>'}
      ${D.notes.length ? `<ul class="v4c-n">${D.notes.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
      ${typeof aiNutriOpen === 'function' ? `<div style="margin-top:8px">${aiBtn('ai-n-open', 'Pedir una revisión nutricional a la IA')}</div>` : ''}</div>
    <div class="v4c-s"><div class="sub-h">${ic('calendar', 'sm')} Tu próxima semana · ${shortDate(D.nx)} – ${shortDate(addD(D.nx, 6))}</div><div class="v4c-w">${D.days.map(dayCell).join('')}</div></div>
  </div>`, {title:'Cierre de semana · ' + shortDate(R.ws) + ' – ' + shortDate(R.we), cls:'lg', foot:`<button class="btn ghost" data-act="close-modal">Ahora no</button><button class="btn pri" data-act="v4c-ok">${ic('check', 'sm')} ${done ? 'Aceptar de nuevo' : 'Aceptar y cerrar la semana'}</button>`});
}
function v4CloseOk(){
  const D = V4C; if(!D) return; const u = snapshotUndo('Semana cerrada'), on = D.ch.filter(c => c.on);
  on.forEach(c => { try{ c.go(); }catch(e){} });
  const close = Object.assign({}, v4P().close, {[D.ws]:{at:D.t, ok:D.pts.ok.length, fix:D.pts.fix.length}}); Object.keys(close).sort().slice(0, -12).forEach(k => delete close[k]);
  v4Set({close}); save(); closeModal(true); render(); u();
  openModal(`<div class="v4c-end">${ic('check', 'lg')}<div><b>Semana cerrada.</b><p>${on.length ? 'Aplicado: ' + v4List(on.map(c => c.k === 'adapt' ? 'calorías con tu gasto real' : 'menú de la semana')) + '.' : 'Sin cambios: la semana que viene sigue igual.'} ¿La llevas a tu calendario para que el móvil te avise de cada comida y cada entreno?</p></div></div>`,
    {title:'Listo', foot:`<button class="btn ghost" data-act="close-modal">Ahora no</button><button class="btn pri" data-act="v4-ics" data-w="prox">${ic('calendar', 'sm')} Semana al calendario</button>`});
}

/* ---------- enganche con la app ---------- */
Object.assign(ACT, {
  'v4-exp': el => { V4.exp = el.dataset.k && V4.exp !== el.dataset.k ? el.dataset.k : null; if(!V4.exp){ UI.ckEdit = false; } render(); const b = V4.exp && $('.v4-b[data-k="' + V4.exp + '"]'); if(b) b.scrollIntoView({block:'nearest', behavior:'smooth'}); },
  'v4-go': el => { closeModal(true); V4.exp = el.dataset.k; if(ROUTE !== 'inicio') location.hash = '#inicio'; else render(); setTimeout(() => { const b = $('.v4-b[data-k="' + V4.exp + '"]'); if(b) b.scrollIntoView({block:'center', behavior:'smooth'}); }, 80); },
  'v4-water': el => { const d = S.days[todayISO()] ||= {items:[]}; d.water = (d.water || 0) + (+el.dataset.v); save(); render(); toast(ic('check', 'sm') + ' +' + el.dataset.v + ' ml · ' + fmt(d.water / 1000, 2) + ' L hoy'); },
  'v4-meal': el => v4MealOpen(el.dataset.m, el.dataset.d),
  'v4-eat': el => { const m = el.dataset.m, d = el.dataset.d || todayISO(), u = snapshotUndo((MEALS.find(x => x.id === m) || {}).n + ' apuntado'); if(!v4LogMenu(m, d, 'ok')) return; save(); closeModal(true); render(); u(); },
  'v4-eat-cam': el => { const m = el.dataset.m, d = el.dataset.d || todayISO(); if(!v4LogMenu(m, d, 'cam')) return; save(); closeModal(true); CUR = d; UI.dietTab = 'diario'; if(ROUTE !== 'dieta') location.hash = '#dieta'; else render(); toast('Apuntado: cambia aquí lo que fuera distinto'); },
  'v4-m-text': el => { const m = el.dataset.m; closeModal(true); openTextLog(m); },
  'v4-m-scan': el => openScanner(el.dataset.m),
  'v4-photo': el => { const m = el.dataset.m || null; closeModal(true); v4SayOpen({m, photo:true}); },
  'v4-rep': el => { const o = V4M && V4M.fr[+el.dataset.i]; if(!o) return; const {m, d} = V4M, u = snapshotUndo('Añadido'), day = S.days[d] ||= {items:[]}; day.items ||= [];
    o.its.forEach(q => day.items.push(Object.assign({id:uid('i'), m, f:q.f, g:q.g}, q.u ? {u:q.u} : {}))); if(!mlOf(d, m)) mlSet(d, m, mnItems(d).some(i => i.m === m) ? 'cam' : 'ok'); save(); closeModal(true); render(); u(); },
  'v4-skip': el => { const u = snapshotUndo('Comida marcada como no hecha'); mlSet(el.dataset.d, el.dataset.m, 'no'); if(mlOf(el.dataset.d, el.dataset.m) !== 'no') mlSet(el.dataset.d, el.dataset.m, 'no'); save(); closeModal(true); render(); u(); },
  'v4-did': el => v4DidOpen(el.dataset.id),
  'v4d-rpe': el => { if(!V4D) return; V4D.rpe = +el.dataset.v; $$('.v4-rpe button').forEach(b => b.classList.toggle('on', b === el)); },
  'v4d-save': () => v4DidSave(),
  'v4-say': () => { closeModal(true); v4SayOpen(); },
  'v4s-mic': el => v4SayMic(el),
  'v4s-go': () => v4SayGo(),
  'v4s-apply': () => v4SayApply(),
  'v4s-find': el => { const m = el.dataset.m, q = el.dataset.q; closeModal(true); CUR = todayISO(); openPicker(m); setTimeout(() => { const i = $('#pk-q') || $('.modal input[type=search]') || $('.modal input'); if(i){ i.value = q; i.dispatchEvent(new Event('input', {bubbles:true})); } }, 80); },
  'v4-det': el => { V4.open[el.dataset.r] = !V4.open[el.dataset.r]; render(); },
  'v4-ics': el => v4IcsOpen(el.dataset.w),
  'v4i-w': el => { V4I.w = el.dataset.v; v4IcsRender(); },
  'v4i-go': () => v4IcsGo(false), 'v4i-dl': () => v4IcsGo(true),
  'v4-close': () => v4CloseOpen(),
  'v4c-ok': () => v4CloseOk()
});
Object.assign(CH, {
  'v4-simple': el => { v4Set({simple:el.checked}); save(); render(); },
  'v4s-photo': el => v4SayPhoto(el),
  'v4s-on': el => { const R = V4S && V4S.res; if(!R) return; const k = el.dataset.k, on = el.checked; if(k === 'w') R.wOn = on; else if(k === 'wat') R.watOn = on; else if(k[0] === 's'){ const x = R.ses[+k.slice(1)]; if(x) x.on = on; } else { const [ci, i] = k.slice(1).split('-'), x = R.meals[+ci] && R.meals[+ci].rows[+i]; if(x) x.on = on; } v4SayRender(); },
  'v4s-v': el => { const R = V4S && V4S.res; if(!R) return; const k = el.dataset.k, v = pn(el.value) || 0; if(k === 'w') R.w = v; else if(k === 'wat') R.wat = v; else if(k[0] === 's'){ const x = R.ses[+k.slice(1)]; if(x) x.min = Math.round(v); } else { const [ci, i] = k.slice(1).split('-'), x = R.meals[+ci] && R.meals[+ci].rows[+i]; if(x) x.g = v; } v4SayRender(); },
  'v4s-food': el => { const R = V4S && V4S.res; if(!R || !el.value) return; const [ci, i] = el.dataset.k.slice(1).split('-'), x = R.meals[+ci] && R.meals[+ci].rows[+i], f = FOOD_MAP.get(el.value); if(!x || !f) return; x.cands = [x.f].concat(x.cands).filter(c => c && c !== f); x.f = f; x.on = true; if(!(x.g > 0)) x.g = Math.round(gramsFor(f, null, null)); v4SayRender(); },
  'v4s-meal': el => { const R = V4S && V4S.res, c = R && R.meals[+el.dataset.i]; if(c) c.m = el.value; },
  'v4i-k': el => { V4I[el.dataset.k] = el.checked; v4IcsRender(); },
  'v4i-al': el => { V4I.alarm = +el.value; },
  'v4c-on': el => { const c = V4C && V4C.ch[+el.dataset.i]; if(c) c.on = el.checked; }
});
(function(){
  // «Hoy» es la portada; la de antes queda como «Resumen y gráficas»
  const inicio0 = PAGES.inicio;
  PAGES.resumen = () => { const pg = inicio0(); return {html:pg.html.replace('<h1>Inicio</h1>', '<h1>Resumen</h1>').replace('<div class="ph">', '<a class="btn sm ghost v4-back" href="#inicio">' + ic('left', 'sm') + ' Hoy</a><div class="ph">'), after:pg.after}; };
  PAGES.inicio = pgHoy;
  NAV[0] = ['inicio', 'Hoy', 'home', 'Hoy'];
  ['dieta', 'entreno', 'cuerpo', 'recuperacion', 'semana', 'ajustes'].forEach(r => { const f = PAGES[r]; if(!f) return; PAGES[r] = () => { const pg = f(); return {html:pg.html, after(){ if(pg.after) pg.after(); v4Inject(r); }}; }; });
  window.openQuick = v4Quick;
  document.documentElement.classList.add('v4');
})();
render();
