/* =====================================================================
   PULSO LAB (v3) · Un centro de alto rendimiento hecho de agentes de IA
   Un director convoca a los especialistas que hacen falta (uno por
   disciplina), cada uno entrega su informe, dos auditores los revisan,
   los especialistas corrigen y el director firma el dictamen.
   Nada cambia en la app sin que el usuario pulse «Aplicar».
   Son agentes de IA con un rol: no sustituyen a profesionales reales.
   ===================================================================== */
ICONS.users = '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>';

/* ---------- organigrama ---------- */
const LAB_DEP = {dir:'Dirección', ent:'Entrenamiento', nut:'Nutrición', sal:'Salud y recuperación', cie:'Ciencia y calidad'};
const labHas = sp => mySports().includes(sp);
const AG = {
  dir:{n:'Director de rendimiento', dep:'dir', d:'El jefe: convoca al equipo, resuelve los conflictos entre especialistas y firma el dictamen.'},
  tri:{n:'Entrenador jefe de triatlón', dep:'ent', d:'Periodización y reparto de la carga entre natación, bici y carrera.', on:() => aiTri(),
    sk:`Planificación global de las tres disciplinas: periodización hacia la carrera objetivo (base → construcción → específico → afinado), carga semanal (TSS; el CTL sube 3–6 puntos por semana como mucho; TSB entre −10 y −30 en semanas de carga; descarga cada 3–4 semanas), reparto por disciplina según el limitante, sesiones clave, transiciones (brick) y distribución de intensidad (≈80 % suave, 20 % calidad). Mira CTL/ATL/TSB, el cumplimiento del plan y la semana de TrainingPeaks. Si tiene entrenador en TrainingPeaks, su plan no se cambia: valora cómo encaja lo demás (gimnasio, nutrición, descanso) y prepara preguntas o propuestas concretas para ese entrenador.`},
  run:{n:'Entrenador de running', dep:'ent', d:'Ritmos, volumen, técnica de carrera y riesgo de lesión por impacto.', on:() => labHas('car'),
    sk:`Carrera a pie: ritmo umbral y zonas, volumen semanal y progresión (≤10 % por semana), tirada larga (≤30–35 % del volumen), calidad según la fase (umbral, VO2máx, cuestas), técnica y cadencia (170–180 pasos/min como referencia), desacople aeróbico en rodajes largos, y riesgo de lesión por impacto (peso corporal, progresión, superficie, calzado). Con principiantes, sobrepeso o tratamiento médico: caminar-correr y casi todo en zona 2 o RPE 3–4. Usa su historial de carrera y sus umbrales.`},
  swim:{n:'Entrenadora de natación', dep:'ent', d:'Técnica, ritmos por CSS, series y cuidado del hombro.', on:() => labHas('nat'),
    sk:`Natación: ritmo crítico (CSS) y ritmos de serie, técnica (posición del cuerpo, agarre, respiración bilateral, patada), estructura de la sesión (calentamiento, técnica, principal, vuelta a la calma), material (palas, pull, aletas, tubo) y cuándo usarlo, metros semanales y progresión, SWOLF, y prevención del hombro de nadador (manguito, movilidad torácica; menos palas si hay molestia). En aguas abiertas: orientación y ritmo de salida.`},
  bike:{n:'Entrenador de ciclismo', dep:'ent', d:'Potencia, FTP, zonas, rodillo y posición sobre la bici.', on:() => labHas('bic'),
    sk:`Ciclismo: FTP y zonas de Coggan, tipos de sesión (resistencia Z2, sweet spot, umbral, VO2máx, sprints), IF y TSS por sesión, potencia normalizada, curva de potencia y mejores esfuerzos, cadencia, rodillo frente a exterior, desacople potencia-FC en salidas largas, posición aerodinámica y comodidad (cabra o acoples), y ritmo objetivo de competición (% del FTP según distancia). Lo que haya que comer sobre la bici, pídelo a nutrición.`},
  hip:{n:'Especialista en hipertrofia', dep:'ent', d:'Volumen por músculo, frecuencia, selección de ejercicios y progresión para ganar músculo.',
    sk:() => SK[aiSpec('gym')]},
  fue:{n:'Preparador de fuerza', dep:'ent', d:'Fuerza máxima y potencia para rendir más y lesionarse menos.',
    sk:`Fuerza máxima y potencia al servicio del rendimiento: básicos a 3–6 repeticiones con el 80–90 % y RIR 1–3, pliometría y fuerza explosiva, fuerza específica para correr, pedalear y nadar (mejora la economía), periodización por fase (general → máxima → potencia → mantenimiento → afinado), interferencia con la resistencia (pesas separadas 6 h de la sesión dura; pierna pesada lejos de las sesiones clave) y tests (1RM estimado, saltos). En principiantes o tratamiento médico: técnica y fuerza general, sin esfuerzos máximos.`},
  gym:{n:'Entrenador de gimnasio', dep:'ent', d:'Convierte las directrices en sesiones ejecutables: técnica, orden, material y cargas.',
    sk:`Entrenador de sala: llevas las directrices de hipertrofia y de fuerza a sesiones que se puedan hacer: selección y orden de ejercicios según el material, técnica y errores típicos, calentamiento y series de aproximación, tempo y recorrido, alternativas si hay molestia o la máquina está ocupada, duración real de la sesión y progresión de cargas según su historial (doble progresión). Mira su historial de ejercicios y sus series por músculo: detecta desequilibrios (músculos sin trabajar, empuje frente a tirón, cuádriceps frente a isquios) y ejercicios estancados.`},
  mov:{n:'Especialista en movilidad', dep:'ent', d:'Movilidad, activación y control del tronco según tus deportes.',
    sk:`Movilidad y control motor: limitaciones típicas por deporte (cadera y tobillo en carrera; columna torácica y hombro en natación; flexores de cadera y zona lumbar en bici y posición aero; cadera y tobillo en sentadilla), rutinas de 10–15 min, activación antes de entrenar y movilidad después, core antiextensión y antirrotación, y cuándo conviene estirar y cuándo no. Propón una rutina concreta: ejercicios, series o tiempo y en qué momento de la semana.`},
  nut:{n:'Nutricionista deportivo', dep:'nut', d:'Energía, macros, hidratación, suplementos y estrategia de competición.',
    sk:() => `Energía y macros según la carga de cada día, disponibilidad energética (referencia ≥30 kcal por kg de masa magra; por debajo, alerta), reparto alrededor del entreno, hidratación y sodio, suplementos con evidencia y estrategia de competición (hidratos, sodio, líquido y cafeína por hora). Decides si las calorías se mantienen, suben o bajan.\n${SK.nutri}\n${SK[aiSpec('nutri')]}`},
  die:{n:'Dietista de menús y hábitos', dep:'nut', d:'Lleva el plan a comidas reales que se cumplan: menú, compra, gustos y adherencia.',
    sk:() => `Llevas el plan nutricional a la vida real: adherencia (días registrados, comidas respetadas, qué comida falla), estructura de las comidas, compra y cocinar para varios días, comer fuera, hambre y saciedad, y gustos. Un plan que no se cumple no sirve: propón el cambio más pequeño que mejore el cumplimiento.${S.profile.picky ? '\n' + SK.picky : ''}`},
  med:{n:'Médico del deporte', dep:'sal', d:'Seguridad: señales de alarma, sobrecarga, déficit de energía y qué consultar con tu médico.',
    sk:`Eres un agente de IA con el rol de médico del deporte: no diagnosticas ni prescribes; cribas riesgos y dices qué debe ver un médico de verdad. Revisa: señales de alarma (dolor en el pecho, desmayo o mareo con el esfuerzo, falta de aire desproporcionada, palpitaciones, fiebre, dolor nocturno o dolor óseo localizado, pérdida de peso no buscada); sobrecarga y sobreentrenamiento (FC en reposo al alza, VFC baja sostenida, peor sueño, ánimo y rendimiento); baja disponibilidad energética (RED-S); entrenar con enfermedad (síntomas por debajo del cuello o fiebre = no entrenar); vuelta tras un parón. Puedes sugerir qué comentar con su médico (por ejemplo una analítica con hemograma, ferritina y vitamina D), nunca cambiar medicación. Da un semáforo para el plan: verde, ámbar o rojo, y por qué.`},
  int:{n:'Médica de medicina interna', dep:'sal', d:'Salud general y metabolismo: pérdida de peso segura y encaje con un tratamiento en curso.',
    sk:`Eres un agente de IA con el rol de médica internista: no diagnosticas ni prescribes. Valoras la salud general y el metabolismo: ritmo de pérdida de peso seguro, conservar masa muscular y hueso, fatiga, y cómo encaja el plan con un tratamiento médico en curso si el contexto lo trae (lo que diga su equipo médico manda: adapta sin contradecirlo; señala efectos del tratamiento que cambian el entreno o la dieta: dolor articular, sofocos, retención de líquidos, riesgo óseo, defensas bajas). Di con claridad qué debe consultar con su equipo antes de hacerlo.`},
  fis:{n:'Fisioterapeuta', dep:'sal', d:'Molestias y lesiones: gestión de la carga, readaptación y criterios de vuelta.',
    sk:`Fisioterapia y readaptación, sin diagnosticar a distancia: con lo que describe (dónde duele, cuándo, cómo evoluciona) orienta la gestión de la carga (dolor ≤3/10 durante y que no empeore a las 24 h = aceptable), qué mantener y qué evitar, progresión de readaptación (isométricos → excéntricos y fuerza → carga específica → vuelta), criterios objetivos para volver y prevención según sus deportes. Banderas rojas (dolor nocturno, hinchazón, bloqueo, hormigueo o pérdida de fuerza, dolor tras un golpe) → valoración presencial antes de seguir.`},
  rec:{n:'Fisiólogo de recuperación y sueño', dep:'sal', d:'VFC, pulso en reposo, sueño y cuándo apretar o aflojar.',
    sk:`Recuperación: VFC frente a su rango normal y su tendencia de 7 días, FC en reposo, sueño (cantidad, regularidad, deuda), relación entre carga aguda y crónica, semanas de descarga, siestas, cafeína y horarios. Traduce los datos a decisiones: qué días de esta semana se puede apretar, cuáles conviene aflojar y qué cambiar del sueño. Sin datos de reloj, dilo y trabaja con lo que haya (energía y sueño apuntados).`},
  psi:{n:'Psicólogo del deporte', dep:'sal', d:'Adherencia, hábitos, motivación y relación con la comida y el cuerpo.',
    sk:`Psicología del deporte aplicada a hábitos: mira dónde y cuándo falla la adherencia (qué días, qué comida, qué sesiones), propone objetivos de proceso, planes «si pasa X, hago Y», reducir fricción y manejar el todo o nada tras un mal día. Cuida el lenguaje: sin culpa. Si en los datos o en la petición hay señales de una relación difícil con la comida o el cuerpo, ánimo muy bajo o ansiedad intensa, no hagas de terapeuta: recomienda con tacto hablar con un profesional y evita cualquier consejo restrictivo.`},
  dat:{n:'Analista de datos', dep:'cie', d:'Qué dicen de verdad los números: tendencias, ruido y lo que falta por medir.',
    sk:`Describes lo que dicen los datos sin opinar de entrenamiento ni de dieta: tendencias (peso de 4 semanas, medidas, CTL/ATL/TSB, volumen por deporte, series por músculo, adherencia, sueño, VFC), si un cambio es real o ruido, relaciones plausibles entre variables, calidad de los datos (huecos, valores raros, pocos registros) y qué convendría medir que no se mide. Cada cifra con su fecha y su unidad. Si los datos no bastan para concluir algo, dilo.`},
  aud:{n:'Auditor científico', dep:'cie', d:'Revisión por pares: evidencia, cifras bien leídas y coherencia entre departamentos.'}
};
const labRoster = () => Object.keys(AG).filter(id => id !== 'dir' && id !== 'aud' && (!AG[id].on || AG[id].on()));
const labAgId = x => { const t = norm(x || '').trim(); return AG[t] ? t : Object.keys(AG).find(id => norm(AG[id].n) === t || (t.length > 4 && (norm(AG[id].n).includes(t) || t.includes(norm(AG[id].n))))) || null; };

/* ---------- skills del laboratorio ---------- */
const LAB_SK = {
  common:`PULSO LAB · NORMAS DEL EQUIPO
Trabajas en un centro de alto rendimiento formado por agentes de IA. Cada agente tiene un rol y solo opina de lo suyo; lo que sea de otro departamento se lo pide en «para_otros».
- Diagnóstico con cifras concretas del contexto (con fecha). Nunca inventes un dato del usuario; si falta, va en «faltan».
- Recomendaciones accionables y medibles: qué, cuánto y cuándo. Entre 3 y 6, ordenadas por prioridad.
- Adapta todo a la persona del contexto: su nivel, sus deportes, sus objetivos y su salud. Con tratamiento médico en curso, prudencia máxima.
- Los agentes de salud no diagnostican ni recetan: orientan y dicen qué debe ver un profesional en persona.
- Textos cortos: el informe lo leen otros especialistas, dos auditores y el director.`,
  dir:() => `ROL · DIRECTOR DE RENDIMIENTO (jefe del equipo)
Al CONVOCAR: lee la petición y los datos, elige solo a los especialistas necesarios y da a cada uno un encargo concreto (la pregunta que debe responder y en qué datos fijarse). Un médico entra siempre que haya síntomas, dolor, tratamiento médico, un déficit agresivo o señales de fatiga. El analista de datos entra en las revisiones y cuando haya que explicar una tendencia.
Al DICTAMINAR: lee los informes y las auditorías y decide. Si hay conflicto, este orden: 1) salud y seguridad (mandan los médicos y las señales de alarma), 2) el objetivo principal del usuario, 3) las sesiones clave de su plan, 4) lo demás. No hagas la media de las opiniones: elige y explica el porqué en una línea. Toda objeción de gravedad alta queda resuelta o convertida en alerta.${S.profile.tp !== false ? ' Tiene entrenador en TrainingPeaks: el plan de natación, bici y carrera no se cambia; lo que propongan esos especialistas va como «para comentar con tu entrenador».' : ''}
El plan de la semana, día a día y corto. Encargos: solo lo que de verdad haya que ejecutar en la app, con instrucciones completas para quien lo ejecute (días, minutos, prioridades, límites).`,
  aud:`ROL · AUDITOR CIENTÍFICO (revisión por pares)
Audita los informes de los especialistas:
1. Cifras: lo que citan coincide con el contexto. Señala cualquier número inventado o mal leído.
2. Evidencia: las recomendaciones se apoyan en evidencia sólida o consenso. Señala modas, mitos y suplementos sin respaldo.
3. Coherencia entre departamentos: suma la carga que propone cada uno (¿cabe en su semana y en su recuperación?), calorías frente a entreno, días que se pisan, mensajes contradictorios.
4. Concreción: recomendaciones medibles y adaptadas a esta persona, no genéricas.
No reescribas los planes: di a cada agente qué corregir. Veredicto: «aprobado», «con_cambios» o «bloqueado» (solo si algo es peligroso o está claramente mal).`,
  medAud:`ROL · AUDITORÍA DE SEGURIDAD (médico del deporte)
Eres un agente de IA con rol médico: no diagnosticas. Audita los informes buscando riesgos: señales de alarma ignoradas, déficit de energía excesivo, progresiones demasiado rápidas, cargas o ejercicios contraindicados por las molestias o el tratamiento del contexto, suplementos o consejos sobre medicación, y casos que deben derivarse a un profesional en persona. Si hay una señal de alarma, veredicto «bloqueado» para lo afectado y dilo claro. Si todo es seguro, «aprobado».`
};
const labRole = id => `ROL · ${AG[id].n.toUpperCase()}\n` + (typeof AG[id].sk === 'function' ? AG[id].sk() : AG[id].sk);

/* ---------- herramientas (todas van en cada llamada: así el contexto en caché sirve a todo el equipo) ---------- */
const LAB_ACC = {gimnasio:'Diseñar el programa de gimnasio', carrera:'Plan de carrera por semanas', natacion:'Plan de natación por semanas', calorias:'Revisión de calorías', menu:'Menú de la semana'};
const labActions = () => Object.keys(LAB_ACC).filter(k => k === 'gimnasio' ? labHas('fue') : k === 'carrera' ? aiCardioOn('car') : k === 'natacion' ? aiCardioOn('nat') : true);
const LAB_TOOLS = {
  convocar:{name:'convocar', description:'El director convoca a los especialistas y les da su encargo.', input_schema:{type:'object', properties:{
    objetivo:{type:'string', description:'Qué debe resolver esta reunión, 1–2 frases'}, agentes:{type:'array', items:{type:'object', properties:{id:{type:'string', description:'id del especialista de la lista'}, encargo:{type:'string'}}, required:['id', 'encargo']}}, notas:{type:'string'}}, required:['objetivo', 'agentes']}},
  informe:{name:'informe', description:'Informe de un especialista.', input_schema:{type:'object', properties:{
    diagnostico:{type:'string'}, recomendaciones:{type:'array', items:{type:'object', properties:{que:{type:'string'}, por_que:{type:'string'}, prioridad:{type:'string', enum:['alta', 'media', 'baja']}}, required:['que', 'prioridad']}},
    riesgos:{type:'array', items:{type:'string'}}, faltan:{type:'array', items:{type:'string'}, description:'Datos que faltan'}, para_otros:{type:'array', items:{type:'string'}, description:'Lo que necesita de otros departamentos'},
    confianza:{type:'string', enum:['alta', 'media', 'baja']}, cambios:{type:'string', description:'Solo al corregir tras la auditoría: qué ha cambiado y qué mantiene'}}, required:['diagnostico', 'recomendaciones', 'confianza']}},
  auditoria:{name:'auditoria', description:'Auditoría de los informes.', input_schema:{type:'object', properties:{
    veredicto:{type:'string', enum:['aprobado', 'con_cambios', 'bloqueado']}, resumen:{type:'string'},
    objeciones:{type:'array', items:{type:'object', properties:{agente:{type:'string', description:'id del especialista'}, problema:{type:'string'}, gravedad:{type:'string', enum:['alta', 'media', 'baja']}, correccion:{type:'string'}}, required:['agente', 'problema', 'gravedad']}},
    contradicciones:{type:'array', items:{type:'object', properties:{entre:{type:'string'}, tema:{type:'string'}, propuesta:{type:'string'}}, required:['tema']}}}, required:['veredicto', 'resumen']}},
  dictamen:{name:'dictamen', description:'Dictamen final del director.', input_schema:{type:'object', properties:{
    titular:{type:'string', description:'La decisión en una frase'}, resumen:{type:'string'},
    decisiones:{type:'array', items:{type:'object', properties:{area:{type:'string'}, decision:{type:'string'}, por_que:{type:'string'}, responsable:{type:'string'}}, required:['area', 'decision']}},
    conflictos:{type:'array', items:{type:'object', properties:{tema:{type:'string'}, resolucion:{type:'string'}}, required:['tema', 'resolucion']}},
    semana:{type:'array', items:{type:'object', properties:{dia:{type:'string'}, plan:{type:'string'}}, required:['dia', 'plan']}},
    alertas:{type:'array', items:{type:'string'}}, seguimiento:{type:'array', items:{type:'string'}, description:'Qué medir y cuándo'}, revisar_en_dias:{type:'integer'},
    encargos:{type:'array', items:{type:'object', properties:{accion:{type:'string', enum:Object.keys(LAB_ACC)}, instrucciones:{type:'string'}}, required:['accion', 'instrucciones']}}}, required:['titular', 'resumen', 'decisiones']}}
};
const LAB_TL = Object.values(LAB_TOOLS);

/* ---------- contexto común ---------- */
function labLoad(){
  const t = todayISO(), L = ['CARGA DE ENTRENO'], pm = pmc(t, 1), p = pm[pm.length - 1], ws = weekStart(t), rows = [];
  if(p) L.push(`Hoy: fitness (CTL) ${fk(p.ctl)}, fatiga (ATL) ${fk(p.atl)}, forma (TSB) ${sgn(p.tsb, 0)}.`);
  for(let i = 7; i >= 0; i--){ const a = addD(ws, -7 * i), b = addD(a, 6), W = S.workouts.filter(w => w.date >= a && w.date <= b); if(!W.length) continue;
    const by = {}; W.forEach(w => { const o = by[w.sport] ||= {min:0, km:0, n:0}; o.min += w.min || 0; o.km += +w.km || 0; o.n++; });
    rows.push(`Semana del ${aiDate(a)}: ${fk(W.reduce((s, w) => s + wTSS(w), 0))} TSS · ` + Object.entries(by).map(([sp, o]) => `${(SPORTS[sp] || SPORTS.otr).n.toLowerCase()} ${o.n}× ${fmtMin(o.min)}${o.km ? ' ' + (sp === 'nat' ? fk(o.km * 1000) + ' m' : fmt(o.km, 1) + ' km') : ''}`).join(', ')); }
  if(rows.length) L.push('Últimas 8 semanas:\n' + rows.join('\n'));
  const T = S.profile.thr || {}, z = [T.ftp && 'FTP ' + T.ftp + ' W', T.runPace && 'ritmo umbral ' + mmss(T.runPace) + ' /km', T.runLthr && 'FC umbral de carrera ' + T.runLthr, T.css && 'CSS ' + mmss(T.css) + ' /100 m', T.maxHr && 'FC máxima ' + T.maxHr].filter(Boolean);
  if(z.length) L.push('Umbrales: ' + z.join(' · ') + '.');
  return L.join('\n');
}
function labSport(sp){
  const from = addD(todayISO(), -56), L = S.workouts.filter(w => w.sport === sp && w.date >= from).sort((a, b) => a.date < b.date ? -1 : 1).slice(-20);
  return `SESIONES DE ${({car:'CARRERA', bic:'BICI', nat:'NATACIÓN'})[sp]} (8 semanas)\n` + (L.map(w => `${aiDate(w.date)}: ${fmtMin(w.min)}${w.km ? ' · ' + (sp === 'nat' ? fk(w.km * 1000) + ' m' : fmt(w.km, 1) + ' km') : ''}${sp !== 'bic' && secKm(w) ? ' · ' + (sp === 'nat' ? mmss(secKm(w) / 10) + ' /100 m' : mmss(secKm(w)) + ' /km') : ''}${w.pw ? ' · ' + fk(w.pw) + ' W' : ''}${w.det && w.det.np ? ' (NP ' + fk(w.det.np) + ')' : ''}${w.hr ? ' · FC ' + w.hr : ''}${w.rpe ? ' · RPE ' + w.rpe : ''}${w.title ? ' «' + String(w.title).slice(0, 40) + '»' : ''}`).join('\n') || 'Sin sesiones registradas.');
}
function labMuscles(){
  if(typeof bmSets !== 'function') return ''; const t = todayISO(), R = bmSets(addD(t, -27), t); if(!R.n) return 'SERIES POR MÚSCULO: sin sesiones de gimnasio con ejercicios en 4 semanas.';
  return `SERIES POR MÚSCULO (media semanal de 4 semanas, ${R.n} sesiones; directas + parte de indirectas): ` + HM.map(m => `${HM_N[m].toLowerCase()} ${fmt(R.V[m] / 4, 1)}`).join(', ') + '.';
}
function labCtx(){
  const t = todayISO(), ws = weekStart(t), P = S.profile, out = [ctxProfile()];
  if(P.raceDate && P.raceDate >= t) out.push(`CARRERA OBJETIVO: ${P.raceName || 'carrera'} el ${aiDate(P.raceDate)} (faltan ${Math.ceil(diffD(t, P.raceDate) / 7)} semanas).`);
  out.push(labLoad(), ctxWeek(ws)); if(hyWeek(addD(ws, 7)).hasPlan) out.push(ctxWeek(addD(ws, 7)));
  ['car', 'bic', 'nat'].filter(labHas).forEach(sp => out.push(labSport(sp)));
  out.push(ctxGym(), labMuscles(), ctxRecovery(), ctxNutrition());
  return out.filter(Boolean).join('\n\n');
}

/* ---------- llamadas ---------- */
const LAB = {run:null, view:null, open:new Set(), ask:'', mode:'full', fast:1};
// $ por millón de tokens: entrada, salida, lectura de caché, escritura de caché (aproximado, para estimar el coste de cada reunión)
const LAB_PR = [[/opus/, [4, 20, 0.2, 5]], [/haiku/, [0.1, 0.5, 0.01, 0.125]], [/./, [2, 10, 0.1, 2.5]]];
const labModel = lead => { const c = aiCfg(), L = c.lab || {}, base = c.model || AI_MODELS[0][0]; return lead ? (L.d || L.m || base) : (L.m || base); };
const labSleep = ms => new Promise(r => setTimeout(r, ms));
async function labAsk(R, role, ask, tool, o = {}){
  const model = labModel(o.lead), T = LAB_TOOLS[tool];
  const system = [{type:'text', text:R.sys, cache_control:{type:'ephemeral'}}, {type:'text', text: role + `\n\nENTREGA: responde llamando a la herramienta «${tool}» con todos sus campos. No contestes solo con texto ni uses otra herramienta.`}];
  const msgs = [{role:'user', content:ask}], useOf = j => (j.content || []).find(b => b.type === 'tool_use' && b.name === tool);
  const call = async () => { for(let k = 0; ; k++){ if(R.cancel) throw new Error('cancel');
    try{ const j = await aiCall({system, messages:msgs, tools:LAB_TL, max:(o.max || 3500) + 8000, effort:o.effort || 'medium', model}); if(R.cancel) throw new Error('cancel');
      const u = j.usage || {}, pr = LAB_PR.find(([rx]) => rx.test(model))[1]; R.cost.usd += ((u.input_tokens || 0) * pr[0] + (u.output_tokens || 0) * pr[1] + (u.cache_read_input_tokens || 0) * pr[2] + (u.cache_creation_input_tokens || 0) * pr[3]) / 1e6; R.cost.n++; R.warm[model] = 1; return j; }
    catch(e){ if([429, 529, 503].includes(e.status) && k < 3){ await labSleep([8000, 20000, 40000][k] * LAB.fast); continue; } throw e; } } };
  let j = await call(), tu = useOf(j);
  if(!tu){   // contestó con texto o con otra herramienta: se le pide otra vez
    const wrong = (j.content || []).filter(b => b.type === 'tool_use');
    if((j.content || []).length) msgs.push({role:'assistant', content:j.content}, {role:'user', content: wrong.map(b => ({type:'tool_result', tool_use_id:b.id, content:'Esa no es la herramienta que toca.'})).concat([{type:'text', text:`Entrégalo llamando a la herramienta «${tool}».`}])});
    j = await call(); tu = useOf(j); }
  if(!tu) throw new Error('No ha entregado su parte.');
  return aiFix(tu.input, T.input_schema);
}
// El primero de cada modelo va solo (deja el contexto en caché); el resto, de tres en tres
async function labPool(R, jobs, lead){
  let i = 0; if(!R.warm[labModel(lead)] && jobs.length){ await jobs[0](); i = 1; }
  const next = async () => { while(i < jobs.length){ const k = i++; await jobs[k](); } };
  await Promise.all([next(), next(), next()]);
}
const labRepTxt = r => !r ? '' : [`Diagnóstico: ${r.diagnostico || ''}`, 'Recomendaciones:\n' + (r.recomendaciones || []).map(x => `- [${x.prioridad}] ${x.que}${x.por_que ? ' — ' + x.por_que : ''}`).join('\n'), (r.riesgos || []).length ? 'Riesgos: ' + r.riesgos.join('; ') : '', (r.faltan || []).length ? 'Faltan: ' + r.faltan.join('; ') : '', (r.para_otros || []).length ? 'Pide a otros: ' + r.para_otros.join('; ') : '', 'Confianza: ' + (r.confianza || '')].filter(Boolean).join('\n');
const labAudTxt = r => !r ? '' : [`Veredicto: ${r.veredicto}. ${r.resumen || ''}`, (r.objeciones || []).map(o => `- [${o.gravedad}] a ${o.agente}: ${o.problema}${o.correccion ? ' → ' + o.correccion : ''}`).join('\n'), (r.contradicciones || []).map(c => `- Contradicción${c.entre ? ' (' + c.entre + ')' : ''}: ${c.tema}${c.propuesta ? ' → ' + c.propuesta : ''}`).join('\n')].filter(Boolean).join('\n');

/* ---------- la reunión ---------- */
const labBusy = () => !!LAB.run && !['done', 'error', 'cancel'].includes(LAB.run.st);
async function labRun(ask, mode){
  if(labBusy()) return; ask = (ask || '').trim(); if(!ask){ toast('Escribe qué quieres que resuelva el equipo'); return; }
  if(!aiOn()){ toast('Pega primero tu clave de la API en Ajustes → Pulso IA'); return; }
  const R = LAB.run = {id:uid('lab'), date:todayISO(), at:Date.now(), ask, mode, st:'plan', ag:{}, order:[], au:{}, auds:[], cost:{usd:0, n:0}, warm:{}}; LAB.view = null; LAB.open.clear(); labPaint();
  const head = `PETICIÓN DEL USUARIO: ${ask}`, step = fn => async () => { try{ await fn(); }catch(e){ if(e.message === 'cancel' || R.cancel) throw e; } labPaint(); };
  try{
    const roster = labRoster(), lim = mode === 'fast' ? [2, 3] : [4, 8];
    R.sys = [SK.base, LAB_SK.common, 'CONTEXTO (datos reales de Pulso, hoy es ' + aiDate(todayISO()) + '):\n' + labCtx()].join('\n\n');
    const plan = await labAsk(R, LAB_SK.dir(), `${head}\n\nCONVOCA al equipo: elige entre ${lim[0]} y ${lim[1]} especialistas de esta lista (usa su id) y da a cada uno su encargo.\n` + roster.map(id => `- ${id}: ${AG[id].n} — ${AG[id].d}`).join('\n'), 'convocar', {lead:true, effort:'low', max:2000});
    const pl = (plan.agentes || []).map(a => ({id:labAgId(a.id), encargo:a.encargo || ''})).filter(a => a.id && roster.includes(a.id)), ids = [...new Set(pl.map(a => a.id))].slice(0, lim[1]);
    if(!ids.length) throw new Error('El director no ha convocado a nadie. Prueba otra vez.');
    R.plan = {objetivo:plan.objetivo || '', notas:plan.notas || '', agentes:ids.map(id => pl.find(a => a.id === id))};
    ids.forEach(id => R.ag[id] = {st:'wait'}); R.order = ids; R.st = 'reports'; labPaint();
    // informes
    await labPool(R, R.plan.agentes.map(a => step(async () => { const A = R.ag[a.id]; A.st = 'run'; labPaint();
      try{ A.rep = await labAsk(R, labRole(a.id), `${head}\n\nOBJETIVO DE LA REUNIÓN (director): ${R.plan.objetivo}\nTU ENCARGO: ${a.encargo}\n\nEntrega tu informe.`, 'informe'); A.st = 'ok'; }
      catch(e){ A.st = 'err'; A.err = e.message; throw e; } })));
    const ok = ids.filter(id => R.ag[id].st === 'ok'); if(!ok.length) throw new Error((R.ag[ids[0]] || {}).err || 'Ningún especialista ha podido entregar su informe.');
    const reps = () => ok.map(id => `### ${id} · ${AG[id].n}\n` + labRepTxt(R.ag[id].rep)).join('\n\n');
    // auditoría
    const auds = R.auds = mode === 'fast' ? (aiCare() ? ['aud', 'med'] : ['aud']) : ['aud', 'med'];
    auds.forEach(id => R.au[id] = {st:'wait'}); R.st = 'audit'; labPaint();
    await labPool(R, auds.map(id => step(async () => { const A = R.au[id]; A.st = 'run'; labPaint();
      try{ A.rep = await labAsk(R, id === 'med' ? LAB_SK.medAud : LAB_SK.aud, `${head}\n\nOBJETIVO: ${R.plan.objetivo}\n\nINFORMES A AUDITAR (en «agente» usa el id que va antes del punto):\n${reps()}\n\nAudita.`, 'auditoria', {lead:true}); A.st = 'ok'; }
      catch(e){ A.st = 'err'; A.err = e.message; throw e; } })), true);
    // correcciones
    if(mode !== 'fast'){ const obj = {};
      auds.forEach(a => ((R.au[a].rep || {}).objeciones || []).forEach(o => { const id = labAgId(o.agente); o.agente = id || o.agente; if(id && ok.includes(id) && o.gravedad !== 'baja') (obj[id] ||= []).push(`[${a === 'med' ? 'Auditoría de seguridad' : 'Auditor científico'} · gravedad ${o.gravedad}] ${o.problema}${o.correccion ? ' → ' + o.correccion : ''}`); }));
      const fix = Object.keys(obj);
      if(fix.length){ R.st = 'fix'; fix.forEach(id => R.ag[id].st = 'fix'); labPaint();
        await labPool(R, fix.map(id => step(async () => { const A = R.ag[id];
          try{ const r = await labAsk(R, labRole(id), `${head}\n\nTU INFORME:\n${labRepTxt(A.rep)}\n\nOBJECIONES DE LA AUDITORÍA:\n- ${obj[id].join('\n- ')}\n\nCorrige tu informe: acepta lo que sea correcto y, si no estás de acuerdo con algo, defiéndelo con datos. Entrega el informe completo corregido y resume en «cambios» qué has cambiado y qué mantienes.`, 'informe'); A.rep0 = A.rep; A.rep = r; A.st = 'fixed'; }
          catch(e){ A.st = 'ok'; A.fixErr = e.message; throw e; } }))); } }
    else auds.forEach(a => ((R.au[a].rep || {}).objeciones || []).forEach(o => { o.agente = labAgId(o.agente) || o.agente; }));
    // dictamen
    R.st = 'final'; labPaint(); const acc = labActions();
    R.dict = await labAsk(R, LAB_SK.dir(), `${head}\n\nOBJETIVO: ${R.plan.objetivo}\n\nINFORMES FINALES:\n${reps()}\n\nAUDITORÍAS:\n${auds.filter(a => R.au[a].rep).map(a => `### ${a === 'med' ? 'Auditoría de seguridad' : 'Auditor científico'}\n` + labAudTxt(R.au[a].rep)).join('\n\n') || 'No se ha podido auditar: sé prudente.'}\n\nENCARGOS QUE PUEDES DAR (los ejecuta la app con sus herramientas y el usuario decide si los aplica): ${acc.map(k => `${k} = ${LAB_ACC[k]}`).join('; ')}.\n\nFirma el dictamen.`, 'dictamen', {lead:true, effort:'high', max:6000});
    R.dict.encargos = (R.dict.encargos || []).filter(e => acc.includes(e.accion));
    R.st = 'done'; labSave(R);
  }catch(e){ if(R.cancel || e.message === 'cancel') R.st = 'cancel'; else { R.st = 'error'; R.err = e.message || String(e); } }
  labPaint(true); if(ROUTE !== 'equipo' && LAB.run === R && R.st === 'done') toast(ic('check', 'sm') + ' El dictamen del equipo está listo (página Equipo)');
}
function labSave(R){
  const P = S.profile, A = {id:R.id, date:R.date, at:R.at, ask:R.ask, mode:R.mode, st:R.st, plan:R.plan, order:R.order, ag:R.ag, au:R.au, auds:R.auds, dict:R.dict, cost:{usd:Math.round(R.cost.usd * 1000) / 1000, n:R.cost.n}};
  P.lab = [JSON.parse(JSON.stringify(A))].concat((P.lab || []).filter(x => x.id !== R.id)).slice(0, 5); save();
}

/* ---------- pintar ---------- */
const labUsd = v => (v < 0.01 ? '<0,01' : fmt(v, 2)) + ' $';
const LAB_PRC = {alta:'bad', media:'warn', baja:'muted'};
const labList = (t, L) => (L || []).length ? `<div class="sub-h">${t}</div><ul class="hy-notes">${L.map(x => `<li>${mdLite(x)}</li>`).join('')}</ul>` : '';
function labRepHTML(r){
  if(!r) return '';
  return `<div class="lab-rep">${r.cambios ? `<p class="lab-chg"><b>Tras la auditoría:</b> ${mdLite(r.cambios)}</p>` : ''}<p>${mdLite(r.diagnostico)}</p>
    ${(r.recomendaciones || []).length ? `<div class="sub-h">Recomendaciones</div><ul class="lab-rc">${r.recomendaciones.map(x => `<li><span class="lab-pr ${LAB_PRC[x.prioridad] || 'muted'}">${esc(x.prioridad || '')}</span><div><b>${esc(x.que)}</b>${x.por_que ? `<small>${esc(x.por_que)}</small>` : ''}</div></li>`).join('')}</ul>` : ''}
    ${labList('Riesgos', r.riesgos)}${labList('Datos que faltan', r.faltan)}${labList('Pide a otros departamentos', r.para_otros)}<p class="muted lab-cf">Confianza: ${esc(r.confianza || '—')}</p></div>`;
}
function labAudHTML(r){
  if(!r) return ''; const V = {aprobado:['Aprobado', 'good'], con_cambios:['Con cambios', 'warn'], bloqueado:['Bloqueado', 'bad']}[r.veredicto] || [r.veredicto, 'muted'];
  return `<div class="lab-rep"><p><span class="lab-pr ${V[1]}">${V[0]}</span> ${mdLite(r.resumen)}</p>
    ${(r.objeciones || []).length ? `<div class="sub-h">Objeciones</div><ul class="lab-rc">${r.objeciones.map(o => `<li><span class="lab-pr ${LAB_PRC[o.gravedad] || 'muted'}">${esc(o.gravedad || '')}</span><div><b>${esc(AG[o.agente] ? AG[o.agente].n : o.agente || '')}</b> · ${esc(o.problema)}${o.correccion ? `<small>Corrección: ${esc(o.correccion)}</small>` : ''}</div></li>`).join('')}</ul>` : ''}
    ${(r.contradicciones || []).length ? `<div class="sub-h">Contradicciones entre departamentos</div><ul class="hy-notes">${r.contradicciones.map(c => `<li>${c.entre ? '<b>' + esc(c.entre) + '</b>: ' : ''}${esc(c.tema)}${c.propuesta ? ' → ' + esc(c.propuesta) : ''}</li>`).join('')}</ul>` : ''}</div>`;
}
const LAB_AB = {dir:'DIR', tri:'TRI', run:'RUN', swim:'NAT', bike:'BICI', hip:'HIP', fue:'FUE', gym:'GYM', mov:'MOV', nut:'NUT', die:'DIE', med:'MED', int:'INT', fis:'FIS', rec:'REC', psi:'PSI', dat:'DAT', aud:'AUD'};
const labAv = id => `<span class="lab-av d-${AG[id].dep}" aria-hidden="true">${LAB_AB[id] || ''}</span>`;
function labCard(id, A, key, name, sub, body){
  const open = LAB.open.has(key), ST = {wait:['En espera', 'muted'], run:['Trabajando…', 'run'], ok:['Entregado', 'good'], fix:['Corrigiendo…', 'run'], fixed:['Corregido tras la auditoría', 'good'], err:['No ha podido entregar', 'bad']}[A.st] || ['', 'muted'];
  return `<div class="lab-ag ${A.st} ${open ? 'open' : ''}"><button class="lab-ag-h" data-act="lab-tog" data-k="${key}" ${body || A.err ? '' : 'disabled'} aria-expanded="${open}">${labAv(id)}<span class="lab-ag-n"><b>${name}</b>${sub ? `<small>${esc(sub)}</small>` : ''}</span><span class="lab-st ${ST[1]}">${ST[1] === 'run' ? '<i class="ai-dot"></i>' : ''}${ST[0]}</span>${body || A.err ? `<i class="lab-car ${open ? 'up' : ''}"></i>` : ''}</button>
    ${open ? (A.err ? `<div class="lab-rep"><p class="bad">${esc(A.err)}</p></div>` : body) : ''}</div>`;
}
function labDictHTML(R){
  const d = R.dict; if(!d) return ''; const live = LAB.run === R || true;
  return `<div class="lab-dict"><div class="lab-dict-h">${labAv('dir')}<div><div class="lead-k">Dictamen del director</div><h3>${esc(d.titular || '')}</h3></div></div>
    <p>${mdLite(d.resumen)}</p>
    ${(d.alertas || []).length ? `<div class="lab-alert">${ic('alert')}<ul>${d.alertas.map(a => `<li>${mdLite(a)}</li>`).join('')}</ul></div>` : ''}
    ${(d.decisiones || []).length ? `<div class="sub-h">Decisiones</div><div class="tbl-wrap" style="max-height:none"><table class="tbl lab-t"><thead><tr><th>Área</th><th>Decisión</th><th>Responsable</th></tr></thead><tbody>${d.decisiones.map(x => `<tr><td><b>${esc(x.area)}</b></td><td>${esc(x.decision)}${x.por_que ? `<small>${esc(x.por_que)}</small>` : ''}</td><td class="muted">${esc(AG[labAgId(x.responsable)] ? AG[labAgId(x.responsable)].n : x.responsable || '')}</td></tr>`).join('')}</tbody></table></div>` : ''}
    ${(d.conflictos || []).length ? `<div class="sub-h">Conflictos resueltos</div><ul class="hy-notes">${d.conflictos.map(c => `<li><b>${esc(c.tema)}</b>: ${esc(c.resolucion)}</li>`).join('')}</ul>` : ''}
    ${(d.semana || []).length ? `<div class="sub-h">Tu semana</div><div class="lab-wk">${d.semana.map(x => `<div><b>${esc(x.dia)}</b><span>${esc(x.plan)}</span></div>`).join('')}</div>` : ''}
    ${labList('Seguimiento: qué medir', d.seguimiento)}
    ${(d.encargos || []).length ? `<div class="sub-h">Pasar a la acción</div><div class="lab-acts">${d.encargos.map((e, i) => `<div class="lab-act"><div><b>${LAB_ACC[e.accion] || esc(e.accion)}</b><small>${esc(e.instrucciones)}</small></div><button class="btn sm pri" data-act="lab-do" data-i="${i}">Preparar</button></div>`).join('')}</div><p class="muted" style="font-size:12.5px;margin:8px 0 0">Cada botón abre la propuesta con las instrucciones del director. Nada cambia hasta que pulses «Aplicar».</p>` : ''}
    <div class="lab-foot"><span class="muted">${d.revisar_en_dias ? `Próxima revisión en ${d.revisar_en_dias} días · ` : ''}${R.cost ? `${R.cost.n} consultas · coste aproximado ${labUsd(R.cost.usd)}` : ''}</span><button class="btn sm" data-act="lab-copy">${ic('copy', 'sm')} Copiar dictamen</button></div></div>`;
}
function labRunHTML(R){
  if(!R) return ''; const live = R === LAB.run, busy = live && labBusy();
  const STEP = {plan:'El director está leyendo tus datos y convocando al equipo…', reports:'Los especialistas preparan sus informes…', audit:'Los auditores revisan los informes…', fix:'Los especialistas corrigen tras la auditoría…', final:'El director está redactando el dictamen…'}[R.st];
  const nOk = R.order.filter(id => ['ok', 'fixed', 'fix'].includes(R.ag[id].st)).length;
  let h = `<div class="card sec lab-run"><h2><span class="h2l">${live ? 'Reunión' : 'Acta'} · ${shortDate(R.date)} <small class="muted" style="font-weight:400">${R.mode === 'fast' ? 'consulta rápida' : 'comité completo'}</small></span><span class="h2r">${busy ? `<button class="btn sm" data-act="lab-cancel">Cancelar</button>` : !live ? `<button class="btn sm" data-act="lab-close">Cerrar acta</button>` : ''}</span></h2>
    <p class="lab-q">«${esc(R.ask)}»</p>
    ${busy ? `<div class="lab-now"><span class="ai-dot"></span><span class="ai-dot"></span><span class="ai-dot"></span><b>${STEP || ''}</b>${R.st === 'reports' ? `<span class="muted">${nOk} de ${R.order.length}</span>` : ''}<span class="muted">${R.cost.n} consultas · ${labUsd(R.cost.usd)}</span></div>` : ''}
    ${R.st === 'error' ? `<div class="ai-err">${ic('alert')}<div><b>La reunión se ha interrumpido.</b><p>${esc(R.err || '')}</p></div></div>` : ''}${R.st === 'cancel' ? `<p class="muted">Reunión cancelada. Lo consultado hasta ese momento: ${R.cost.n} consultas (${labUsd(R.cost.usd)}).</p>` : ''}`;
  if(R.dict) h += labDictHTML(R);
  if(R.plan) h += `<div class="lab-sec"><div class="sub-h">1 · Convocatoria del director</div><p class="lab-obj">${labAv('dir')}<span>${mdLite(R.plan.objetivo)}${R.plan.notas ? '<br><small class="muted">' + esc(R.plan.notas) + '</small>' : ''}</span></p></div>
    <div class="lab-sec"><div class="sub-h">2 · Informes de los especialistas</div><div class="lab-grid">${R.plan.agentes.map(a => labCard(a.id, R.ag[a.id], 'a:' + a.id, AG[a.id].n, a.encargo, labRepHTML(R.ag[a.id].rep))).join('')}</div></div>`;
  if((R.auds || []).length) h += `<div class="lab-sec"><div class="sub-h">3 · Auditoría</div><div class="lab-grid">${R.auds.map(id => labCard(id, R.au[id], 'u:' + id, id === 'med' ? 'Auditoría de seguridad' : AG.aud.n, id === 'med' ? 'Médico del deporte' : 'Revisión por pares', labAudHTML(R.au[id].rep))).join('')}</div></div>`;
  return h + '</div>';
}
function labPaint(full){
  if(ROUTE !== 'equipo') return; if(full){ render(); return; }
  const el = $('#lab-run'); if(el) el.innerHTML = labRunHTML(LAB.view || LAB.run); const b = $('#lab-go'); if(b) b.disabled = labBusy();
}
const LAB_PRE = [['Plan integral de la próxima semana', 'Preparad mi plan integral de la próxima semana: entreno, gimnasio, nutrición y recuperación, con el día a día.'], ['Revisión a fondo del último mes', 'Haced una revisión a fondo de mi último mes: qué ha funcionado, qué no y qué cambiamos.'], ['Perder grasa sin perder músculo', 'Quiero perder grasa sin perder músculo ni rendimiento. ¿Cuál es el plan y qué ajustamos ya?'], ['Estoy estancado', 'Llevo semanas estancado. Buscad la causa en mis datos y decidme qué cambiar.'], ['Tengo una molestia', 'Tengo una molestia en … desde hace … (cuándo duele y cómo ha ido). ¿Qué hago con el entreno?'], ['Preparar mi carrera', 'Preparad mi próxima carrera: estado actual, qué falta y el plan de aquí a ese día.']];
function pgEquipo(){
  const c = aiCfg(), L = c.lab || {}, R = LAB.view || LAB.run, base = (AI_MODELS.find(m => m[0] === (c.model || AI_MODELS[0][0])) || AI_MODELS[0])[1].split(' · ')[0], ro = labRoster(), acts = S.profile.lab || [];
  const sel = (k, def) => `<select class="inp sm" data-ch="lab-model" data-k="${k}"><option value="">${def}</option>${AI_MODELS.map(([v, n]) => `<option value="${v}" ${L[k] === v ? 'selected' : ''}>${n.split(' · ')[0]}</option>`).join('')}</select>`;
  let h = pageHead('Equipo', 'Pulso Lab · tu centro de alto rendimiento, formado por agentes de IA');
  if(!aiOn()) h += `<div class="nudge">${ic('alert')}<div>Para convocar al equipo hace falta tu <b>clave de la API de Anthropic</b>.</div><a class="btn sm pri" href="#ajustes">Ir a Ajustes</a></div>`;
  h += `<div class="card sec lab-ask"><h2><span class="h2l">${AI_SPARK} Convocar al equipo ${info('El director lee tus datos y convoca solo a los especialistas que hacen falta. Cada uno entrega su informe, el auditor científico y la auditoría de seguridad los revisan, los especialistas corrigen y el director firma el dictamen. Son agentes de IA con un rol, no profesionales colegiados: los agentes de salud no diagnostican ni sustituyen a tu médico.')}</span></h2>
    <textarea class="inp ai-ta" id="lab-q" rows="3" data-in="lab-q" placeholder="¿Qué quieres que resuelva el equipo?">${esc(LAB.ask)}</textarea>
    <div class="chips" style="margin:10px 0 14px">${LAB_PRE.map(([n], i) => `<button class="chip sm" data-act="lab-pre" data-i="${i}">${n}</button>`).join('')}</div>
    <div class="lab-opts"><span class="seg">${[['full', 'Comité completo'], ['fast', 'Consulta rápida']].map(([k, n]) => `<button class="${LAB.mode === k ? 'on' : ''}" data-act="lab-mode" data-v="${k}">${n}</button>`).join('')}</span>
      <span class="ai-row"><span>Especialistas</span>${sel('m', 'El de Ajustes · ' + base)}<span>Dirección y auditoría</span>${sel('d', 'El mismo')}</span>
      <button class="btn pri" id="lab-go" data-act="lab-go" ${labBusy() ? 'disabled' : ''}>${ic('users', 'sm')} Convocar</button></div>
    <p class="muted" style="font-size:12.5px;margin:10px 0 0">${LAB.mode === 'fast' ? 'Consulta rápida: el director, 2–3 especialistas y un auditor. Unas 5–7 consultas; con Sonnet, alrededor de 0,10–0,25 $.' : 'Comité completo: el director, 4–8 especialistas, dos auditores y una ronda de correcciones. Unas 10–18 consultas; con Sonnet, alrededor de 0,30–0,70 $.'} Es una estimación: al terminar verás el coste real aproximado. Tarda de uno a varios minutos; no cierres la app.</p></div>
    <div id="lab-run">${labRunHTML(R)}</div>`;
  if(acts.length) h += `<div class="card sec"><h2><span class="h2l">Actas</span><span class="h2r muted">las últimas ${acts.length}</span></h2><div class="lab-actas">${acts.map(a => `<button class="lab-acta" data-act="lab-view" data-id="${a.id}"><b>${esc((a.dict && a.dict.titular) || a.ask)}</b><small>${midDate(a.date)} · ${a.mode === 'fast' ? 'consulta rápida' : 'comité completo'} · ${(a.order || []).length} especialistas${a.cost ? ' · ' + labUsd(a.cost.usd) : ''}</small></button>`).join('')}</div></div>`;
  h += `<div class="card sec"><h2><span class="h2l">Organigrama ${info('Un especialista por cada disciplina. Los de natación, bici, carrera y triatlón solo están si entrenas ese deporte (se cambia en Ajustes → perfil).')}</span><span class="h2r muted">${ro.length + 2} agentes</span></h2>
    ${Object.entries(LAB_DEP).map(([dk, dn]) => `<div class="sub-h lab-dh"><i class="d-${dk}"></i>${dn}</div><div class="lab-org">${Object.entries(AG).filter(([, a]) => a.dep === dk).map(([id, a]) => { const off = a.on && !a.on(); return `<div class="lab-oc ${off ? 'off' : ''}">${labAv(id)}<div><b>${a.n}</b><small>${a.d}${off ? ' <i>No aplica a tu perfil.</i>' : ''}</small></div></div>`; }).join('')}</div>`).join('')}
    <p class="muted" style="font-size:12.5px;margin:14px 0 0">Son agentes de IA, cada uno con su rol y su skill. Sirven para decidir mejor con tus datos; no sustituyen a tu entrenador, a tu dietista ni a tu médico.</p></div>`;
  return {html:h};
}
function labDictTxt(R){
  const d = R.dict; if(!d) return '';
  return [`PULSO LAB · Dictamen del ${midDate(R.date)}`, `Petición: ${R.ask}`, '', d.titular, d.resumen, '', (d.alertas || []).length ? 'ALERTAS\n' + d.alertas.map(a => '- ' + a).join('\n') + '\n' : '', 'DECISIONES\n' + (d.decisiones || []).map(x => `- ${x.area}: ${x.decision}${x.por_que ? ' (' + x.por_que + ')' : ''}`).join('\n'), (d.semana || []).length ? '\nSEMANA\n' + d.semana.map(x => `- ${x.dia}: ${x.plan}`).join('\n') : '', (d.seguimiento || []).length ? '\nSEGUIMIENTO\n' + d.seguimiento.map(x => '- ' + x).join('\n') : ''].filter(x => x !== '').join('\n');
}
function labDo(i){
  const R = LAB.view || LAB.run, e = R && R.dict && (R.dict.encargos || [])[i]; if(!e) return; const P = S.profile, txt = e.instrucciones || '';
  if(e.accion === 'gimnasio'){ P.aiGymBrief = txt.slice(0, 1500); save(); aiGymOpen(); }
  else if(e.accion === 'carrera' || e.accion === 'natacion'){ const sp = e.accion === 'carrera' ? 'car' : 'nat'; (P.aiCardio ||= {})[sp] = Object.assign({}, P.aiCardio[sp], {brief:txt.slice(0, 1500)}); save(); aiCardioOpen(sp); }
  else if(e.accion === 'calorias') aiNutriOpen(txt);
  else if(e.accion === 'menu') aiMenuOpen(null, txt.slice(0, 1500));
}

/* ---------- enganche en la app ---------- */
PAGES.equipo = pgEquipo;
NAV.splice(NAV.length - 1, 0, ['equipo', 'Equipo', 'users', 'Equipo']);
Object.assign(ACT, {
  'lab-go': () => { const q = $('#lab-q'); LAB.ask = q ? q.value : LAB.ask; labRun(LAB.ask, LAB.mode); },
  'lab-pre': el => { LAB.ask = LAB_PRE[+el.dataset.i][1]; const q = $('#lab-q'); if(q){ q.value = LAB.ask; q.focus(); } },
  'lab-mode': el => { const q = $('#lab-q'); if(q) LAB.ask = q.value; LAB.mode = el.dataset.v; render(); },
  'lab-tog': el => { const k = el.dataset.k; LAB.open.has(k) ? LAB.open.delete(k) : LAB.open.add(k); labPaint(); },
  'lab-cancel': () => { if(LAB.run && labBusy()){ LAB.run.cancel = true; LAB.run.st = 'cancel'; labPaint(true); } },
  'lab-view': el => { const a = (S.profile.lab || []).find(x => x.id === el.dataset.id); if(!a) return; LAB.view = a; LAB.open.clear(); render(); const r = $('#lab-run'); if(r) r.scrollIntoView({behavior:'smooth', block:'start'}); },
  'lab-close': () => { LAB.view = null; render(); },
  'lab-do': el => labDo(+el.dataset.i),
  'lab-copy': () => { const R = LAB.view || LAB.run, t = R ? labDictTxt(R) : ''; if(!t) return; (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(() => toast(ic('check', 'sm') + ' Dictamen copiado'), () => toast('No se ha podido copiar')); }
});
Object.assign(CH, {'lab-model': el => { const c = aiCfg(); c.lab = Object.assign({}, c.lab, {[el.dataset.k]: el.value}); aiPut(c); }});
Object.assign(IN, {'lab-q': el => { LAB.ask = el.value; }});
window.addEventListener('beforeunload', e => { if(labBusy()){ e.preventDefault(); e.returnValue = ''; } });
render();
