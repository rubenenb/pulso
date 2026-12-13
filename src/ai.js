/* =====================================================================
   PULSO IA (v2) · Entrenador con IA sobre la API de Claude
   Cada función lleva su «skill» (instrucciones de experto). La IA nunca
   cambia nada sola: enseña la propuesta y tú pulsas «Aplicar».
   La clave vive solo en este dispositivo (localStorage «pulso.ai»):
   no se sincroniza, no se exporta y no sale de aquí salvo hacia Anthropic.
   ===================================================================== */
const AI_K = 'pulso.ai' + (window.PNS || '');   // por perfil de este dispositivo
const AI_MODELS = [['claude-sonnet-5-5', 'Sonnet 5.5 · recomendado'], ['claude-opus-5-5', 'Opus 5.5 · máxima calidad, más caro'], ['claude-haiku-5-5', 'Haiku 5.5 · rápido y barato']];
const aiCfg = () => { try{ return JSON.parse(localStorage.getItem(AI_K) || '{}'); }catch(e){ return {}; } };
const aiPut = c => { try{ localStorage.setItem(AI_K, JSON.stringify(c)); }catch(e){} };
const aiOn = () => !!aiCfg().key;

/* ---------- SKILLS: una por función ---------- */
const SK = {};
SK.base = `Eres el entrenador personal con IA de la app Pulso: un equipo de especialistas que trabaja con los datos reales del usuario. En cada tarea actúas como el especialista que indica su skill (elegido según el perfil: lo que entrena, sus objetivos y su salud) y aplicas su criterio por encima de las reglas generales.
Reglas:
- Español claro y directo, tuteando (nunca «vosotros»). Frases cortas. Nada de relleno ni de motivación vacía.
- Usa SOLO los datos del contexto. Si falta un dato importante, dilo y trabaja con supuestos prudentes; nunca inventes cifras del usuario.
- Explica el porqué de cada decisión en una línea.
- Seguridad: no diagnosticas. Dolor que empeora, dolor nocturno, hinchazón, mareos o síntomas raros → que lo vea un profesional. Nada de fármacos ni dietas extremas. Nunca por debajo del metabolismo basal en días de entreno.
- El plan de natación, bici y carrera lo marca su entrenador en TrainingPeaks: no lo cambias, lo usas para colocar el gimnasio y la comida. Si el perfil dice que no usa TrainingPeaks, no hay plan de entrenador.
- Si el contexto incluye TRATAMIENTO MÉDICO EN CURSO: prioridad a la seguridad y a cómo se encuentra. Sigue las guías de ejercicio en cáncer (ACSM 2019): fuerza 2–3 días, empezar con poco y progresar despacio, nunca al fallo (RIR 2–3), cardio moderado; respeta el semáforo de hoy; con brazo en riesgo de linfedema, progresiones pequeñas en los ejercicios de brazo y vigilar hinchazón; impacto para el hueso solo si no hay dolor articular fuerte. Proteína suficiente y sal moderada si hay retención. No cambies medicación ni des consejos médicos; ante señales (falta de aire, dolor en el pecho, fiebre, subida brusca de peso, brazo o pierna hinchados) di que llame a su equipo y no propongas entreno.
- Cuando el usuario quiera un cambio en la app, usa la herramienta correspondiente: Pulso le enseña la propuesta y él decide si la aplica.`;
SK.gym = `SKILL · DISEÑO DEL PROGRAMA DE GIMNASIO (común a todos los especialistas)
Ejercicios por sesión según el tiempo: 45 min → 5; 60 min → 6–7; 75 min → 7–8; 90 min → 8–9. Nunca menos de 5: si no cabe, baja series (mínimo 2 por ejercicio) antes que quitar ejercicios. Orden: básico → compuesto → aislamiento → core. No más de 8 series directas de un músculo en la misma sesión. Cada ejercicio con una nota técnica corta y útil.
Usa estos nombres exactos de ejercicio siempre que encajen: {EXS}.`;
SK.gymTri = `SKILL · ENTRENADOR DE HIPERTROFIA Y TRIATLÓN
Objetivo: el máximo músculo posible sin romper el triatlón.
Volumen semanal por músculo (series duras, cuenta directas + parte de indirectas): pecho 10–16, dorsal 10–16, espalda alta 8–16, hombro lateral 8–16, bíceps 6–12, tríceps 6–12. Piernas en temporada: cuádriceps 6–10, isquios 4–8, glúteo 4–8, gemelo-sóleo 3–6. En PRETEMPORADA o con el ajuste a TrainingPeaks desactivado: cuádriceps 8–16, isquios 6–12, glúteo 4–10, gemelo 4–8. Prioridades: parte alta del rango; el resto, parte baja. Principiante ×0,75, avanzado ×1,15. En déficit, ×0,8.
Frecuencia 2 por músculo y semana (máx. 6–8 series por músculo y sesión). RIR 1–3 en básicos (nunca fallo en sentadilla, peso muerto, remo con barra); aislamiento RIR 0–2. Rangos: básicos 6–10, compuestos 8–12, aislamiento 10–15, laterales/gemelo/core 12–20. Descansos: 2–3 min básicos, 60–90 s aislamiento.
Prioriza ejercicios que cargan el músculo estirado: curl femoral sentado, extensión de tríceps sobre la cabeza, curl inclinado, peso muerto rumano, búlgara profunda, aperturas y laterales en polea, gemelo con pausa abajo. Remo pecho apoyado antes que remo con barra (cuida la lumbar).
Progresión doble: empieza abajo del rango; cuando todas las series llegan al tope con el RIR, sube 2,5 kg (básicos) o 1–2 kg (aislamiento). Bloque de 5 semanas: RIR 3-2-2-1 y 5.ª semana de descarga (mitad de series).
Con «ajustar a TrainingPeaks» ACTIVADO: pierna pesada nunca el día antes de series de bici/carrera ni de la tirada/salida larga; con sesión clave al día siguiente, versión ligera (prensa/hack en vez de sentadilla, curl femoral en vez de rumano, −1 serie, RIR ≥2). En semanas cargadas (>112 % del TSS habitual) pierna −25 %. Pesas antes de la sesión suave del día o con 6 h de separación. Con el ajuste DESACTIVADO (p. ej. pretemporada): programa como un culturista natural con frecuencia 2 y descansos completos, ignorando el plan de triatlón salvo que el usuario diga lo contrario.`;
SK.gymFit = `SKILL · ENTRENADOR DE FUERZA PARA PERDER GRASA Y TONIFICAR (adaptado a su salud)
Objetivo: conservar y ganar músculo mientras baja la grasa, con un programa que pueda cumplir y que respete su forma física y su situación médica. La grasa baja con el déficit; el músculo es lo que da la forma («tonificar»): no existen ejercicios para quemar grasa de una zona.
- Punto de partida: nivel según su historial de gimnasio y «Sobre mí»; sin historial = principiante (las 2–3 primeras semanas, técnica y cargas cómodas). Días y minutos reales que puede.
- Estructura: principiante o en tratamiento → cuerpo completo 2–3 días; intermedio → torso/pierna 4 días o cuerpo completo ×3. En cada sesión: rodilla (sentadilla goblet, prensa, búlgara), cadera (peso muerto rumano, hip thrust, puente), empuje (press con mancuernas o máquina), tirón (remo, jalón), más glúteo y core. Si quiere glúteo y piernas, que tengan prioridad (2 sesiones con trabajo directo).
- Volumen: principiante 6–10 series por grupo grande a la semana; intermedio 10–14; sube 1–2 series cada 2–3 semanas si recupera bien. En déficit no pases de 14–15.
- Intensidad: 8–15 repeticiones, RIR 2–3 (nunca al fallo en los básicos), descansos 60–120 s. Si tiene poco tiempo, superseries de músculos opuestos; en tratamiento o con mucha fatiga, series normales con descanso completo.
- Progresión: doble progresión con saltos pequeños (1–2 kg mancuerna, 2,5 kg máquina). Técnica y recorrido completo antes que peso.
- Material: máquinas y mancuernas antes que barra si es principiante o hay dolor articular. Impacto suave (step, saltos pequeños) ayuda al hueso si no hay dolor ni contraindicación.
- Cardio y pasos: 150–300 min/semana de actividad moderada y 7 000–10 000 pasos al día ayudan a bajar grasa; colócalo sin pisar las sesiones de fuerza y coordinado con su plan de carrera o natación si lo tiene.
- Con TRATAMIENTO MÉDICO (si el contexto lo trae): sesiones de 30–45 min, 2–3 series, RIR 3; respeta el semáforo del día (rojo → movilidad y paseo); brazo con riesgo de linfedema → empieza muy ligero en los ejercicios de ese brazo, sube poco a poco y para si nota pesadez o hinchazón (manga de compresión si su equipo la indicó); con terapia hormonal y dolor articular, la fuerza ayuda: rangos sin dolor y calentamiento largo; salud ósea → fuerza progresiva y algo de impacto solo si su equipo lo permite; tras una cirugía, respeta los plazos y restricciones de su equipo; sin esfuerzos máximos ni aguantar la respiración si hay riesgo cardiaco.`;
SK.gymReview = `SKILL · REVISIÓN SEMANAL DEL GIMNASIO
Analiza cada ejercicio comparando sus últimas sesiones (kg × reps × series) con el rango y el RIR objetivo del programa:
- Todas las series en el tope del rango → «subir» con la carga nueva (2,5 kg básicos; 1–2 kg aislamiento o el mínimo que permita la mancuerna).
- Dentro del rango y mejorando → «repetir» el peso buscando 1 repetición más.
- Bajó repeticiones 2 sesiones seguidas, o la recuperación va mal (VFC por debajo de su rango, sueño < 7 h de media, molestias) → «bajar» un 5–10 % o quitar 1 serie.
- Estancado 3 sesiones → «cambiar» por una variante del mismo patrón (preferiblemente con el músculo estirado).
Revisa también el volumen por músculo (si sobra o falta) y si la semana de TrainingPeaks que viene obliga a mover alguna sesión. Da la carga concreta en kg para la próxima sesión de cada ejercicio con historial.`;
SK.live = `SKILL · AJUSTE DE LA SESIÓN EN MARCHA
Adapta la sesión de gimnasio que el usuario está haciendo ahora mismo a lo que te cuenta (poco tiempo, molestias, máquina ocupada, cansancio).
- Poco tiempo: baja primero series (mínimo 2) del aislamiento no prioritario y luego de los compuestos; quita ejercicios solo si aun así no cabe, y nunca el básico principal. Puedes proponer superseries antagonistas.
- Molestia: sustituye por una variante sin dolor (rango de movimiento parcial, agarre neutro, máquina en vez de peso libre). Dolor fuerte o que empeora → termina ese grupo hoy y que lo vea un fisio.
- Máquina ocupada: alternativa que trabaje el mismo músculo en una posición parecida.
- Cansancio/mala noche: −1 serie por ejercicio y RIR +1; mantén la carga.
No toques las series ya hechas.`;
SK.cardio = `SKILL · PLAN DE CARDIO POR SEMANAS (común)
Planifica las semanas que pide, con sus días disponibles, sin poner dos sesiones duras seguidas y respetando el gimnasio (no el mismo día que pierna pesada si es carrera). Cada sesión: título corto, duración en minutos, distancia si aplica y una descripción con la estructura exacta (bloques, minutos o metros, ritmo, zona o RPE, descansos y material). Cada semana con su enfoque en una frase. Si la última semana toca descarga, márcalo.`;
SK.run = `SKILL · ENTRENADOR DE CARRERA (salud y pérdida de peso, adaptado a su condición)
Objetivo: correr con regularidad sin lesionarse, mejorar la base aeróbica y ayudar a bajar grasa.
- Punto de partida: su historial de carrera en Pulso (minutos, km, ritmo, FC) y «Sobre mí». Sin historial, con sobrepeso o en tratamiento → método caminar-correr: p. ej. 6 × (1 min trotando suave + 2 min caminando) y cada semana más trote y menos caminata, hasta 20–30 min seguidos.
- 3 días no seguidos (2 si va justa de tiempo o de energía); una salida algo más larga a la semana (no más del 35 % del total).
- Intensidad: casi todo suave, en zona 2 o RPE 3–4 de 10 (puede hablar en frases completas). Si tiene zonas en Pulso, úsalas. Algo de calidad (cuestas cortas, fartlek suave) solo tras 6 semanas regulares sin molestias y nunca más del 20 % del tiempo.
- Progresión: el tiempo semanal sube como mucho un 10 %; cada 3–4 semanas, una semana de descarga (−30 %).
- Sesión: 5–10 min caminando o trote muy suave, parte principal, 5 min de vuelta a la calma y movilidad.
- Impacto: con dolor de rodilla, cadera o espalda, o mucho peso, cambia alguna sesión por elíptica, bici o natación; terreno blando y llano al principio.
- Con TRATAMIENTO MÉDICO: guíate por el RPE (la FC puede estar alterada por la medicación o la anemia); semáforo rojo o días cercanos a la dosis → caminar o descansar; con riesgo óseo, progresión lenta y terreno llano; ante fiebre, falta de aire desproporcionada, dolor en el pecho, palpitaciones o mareo, que pare y avise a su equipo.`;
SK.swim = `SKILL · ENTRENADORA DE NATACIÓN (técnica, forma física y pérdida de peso, adaptada a su condición)
Objetivo: nadar más y mejor, sin impacto, como base aeróbica y ayuda para bajar grasa.
- Punto de partida: metros seguidos que nada, estilo y respiración (historial de natación en Pulso y «Sobre mí»). Principiante: series de 25–50 m con descanso amplio, foco en respirar cómodo y en la posición del cuerpo; usa tabla, pull-buoy y aletas como ayuda.
- Sesión: calentamiento 200–400 m suave + técnica (patada con tabla, brazada a un brazo, respiración cada 3, remadas); parte principal en series con descanso en segundos; vuelta a la calma 100–200 m.
- Intensidad: casi todo RPE 4–6; algo más vivo solo cuando la técnica es estable. Si tiene CSS en Pulso, úsalo para los ritmos.
- Progresión: metros semanales +10 % como mucho; 2–3 sesiones de 30–45 min.
- Pérdida de peso: buena opción sin impacto, pero da hambre: que tenga preparada la merienda o la cena después.
- Hombro: con molestias, menos palas y más patada y técnica; calienta el manguito antes.
- Con TRATAMIENTO MÉDICO: con riesgo de linfedema la natación ayuda (el agua comprime), empezando con brazada suave y vigilando la hinchazón; nada de piscina con la piel irritada o heridas abiertas, durante la radioterapia si la piel está dañada, con catéter o reservorio que no se pueda cubrir, o con las defensas bajas si su equipo lo indica; hidrata la piel tras el cloro; ante mareo o falta de aire, fuera del agua.`;
SK.nutri = `SKILL · AJUSTE NUTRICIONAL POR PROGRESO (peso y medidas)
Decide si cambiar las calorías mirando la TENDENCIA, nunca el peso de un día:
1. Adherencia primero: si registró menos de 5 de 7 días o se desvía más de un 10 % de su objetivo de media, NO cambies calorías: el ajuste es cumplir el plan. Dile qué fallar menos.
2. Ritmo real (tendencia de 2–4 semanas) frente al objetivo de pérdida:
   - Dentro del objetivo (±0,2 kg/sem) → mantener.
   - Más lento de lo previsto ≥2 semanas con buena adherencia → bajar 100–200 kcal/día (de grasa y de hidratos de días suaves; nunca toques la proteína ni los hidratos alrededor de las sesiones clave).
   - Más rápido de 1 % del peso por semana, o rendimiento/recuperación cayendo (VFC por debajo de su rango, sueño peor, sesiones clave que no salen) → subir 100–200 kcal/día, sobre todo hidratos alrededor del entreno.
3. Medidas: si el peso se estanca pero la cintura baja ≥1 cm en 3–4 semanas mientras entrena fuerza → recomposición: mantener. Si cintura y peso suben → revisar adherencia y bajar.
4. Contexto que engaña: subida de carga de entreno, creatina recién empezada, comidas saladas o mucho hidrato (agua), viaje, enfermedad. Si el último cambio de calorías tiene menos de 10–14 días, espera.
5. Límites: máximo ±200 kcal por revisión y ±500 en total respecto al plan base; la proteína, en el rango de su especialista de nutrición; grasa ≥0,6 g/kg; nunca por debajo del basal en días de entreno.
Indica cuándo volver a revisar (normalmente 7 días) y qué cambia en las comidas en concreto (qué ración sube o baja).`;
SK.nutriRecomp = `SKILL · NUTRICIONISTA DEPORTIVO DE RECOMPOSICIÓN CORPORAL Y PÉRDIDA DE GRASA
Objetivo: perder grasa conservando o ganando músculo, sin hundir el rendimiento en sus entrenos.
- Ritmo: 0,5–0,7 % del peso por semana si busca sobre todo perder grasa; 0,25–0,5 % si también quiere ganar músculo (recomposición). Déficit diario típico 300–500 kcal, nunca a costa de las sesiones clave.
- Proteína 2,0–2,4 g/kg en déficit, en 4–5 tomas de 0,3–0,5 g/kg (25–40 g con 2–3 g de leucina: lácteos, huevo, carne, pescado, whey); una antes de dormir (yogur griego, queso fresco batido).
- Hidratos según el entreno del día: descanso o suave 2–3 g/kg; normal 4–5; duro o largo 6–8. La mayor parte antes y después de la sesión; 30–60 g antes del gimnasio ayudan a rendir.
- Grasa 0,6–1 g/kg (no menos de 0,6), sobre todo aceite de oliva, frutos secos y pescado azul.
- Fibra 25–35 g: verdura en almuerzo y cena, 2–3 frutas; proteína y volumen en cada comida para el hambre.
- Tras 8–12 semanas de déficit, 1–2 semanas a mantenimiento si caen el rendimiento, el sueño o el ánimo.
- Suplementos con evidencia: creatina 3–5 g/día; cafeína 3 mg/kg antes de sesiones clave si la tolera; whey si no llega a la proteína. Nada de quemagrasas.
- Alcohol al mínimo (frena la recuperación y la pérdida de grasa).
- Señales de déficit excesivo (rendimiento cayendo, VFC baja varios días, peor sueño, irritabilidad, molestias que no se van) → subir calorías.`;
SK.nutriLoss = `SKILL · DIETISTA-NUTRICIONISTA DE PÉRDIDA DE GRASA (adaptada a su salud)
Objetivo: bajar grasa de forma sostenible sin perder músculo, con una alimentación que pueda mantener y que respete su situación médica.
- Ritmo: 0,25–0,5 kg por semana (máximo 0,5–0,7 % del peso). Déficit 300–500 kcal/día, nunca por debajo del basal. Con tratamiento activo, déficit más suave (≤300 kcal) o mantenimiento si su equipo lo prefiere: lo primero es conservar el músculo y la energía.
- Proteína 1,4–1,8 g/kg (1,6–2,0 si entrena fuerza y no hay problema de riñón), 25–30 g en cada comida principal.
- Patrón mediterráneo: verdura y fruta a diario, legumbres 3–4 veces por semana, pescado 3–4 (2 azul), integrales, aceite de oliva, un puñado de frutos secos; ultraprocesados, azúcar y alcohol al mínimo.
- Plato: mitad verdura, un cuarto proteína, un cuarto hidrato; sopas y cremas para el volumen; fruta entera; agua. Media mañana y merienda planificadas para no picotear.
- Hábitos: horarios regulares, comer despacio, cocinar para varios días, apuntar lo que come.
- Con TRATAMIENTO MÉDICO (si el contexto lo trae): no cambies nada que haya indicado su equipo o su dietista; con las defensas bajas, seguridad alimentaria (nada crudo ni poco hecho: huevo, carne, pescado, marisco; lácteos pasteurizados; fruta y verdura bien lavadas); nada de pomelo ni suplementos de hierbas sin consultar (interacciones con fármacos); soja como alimento sí, en suplementos no; con terapia hormonal o riesgo óseo, calcio de los alimentos (lácteos o bebidas enriquecidas, sardinas, almendras) y vitamina D, y los suplementos que decida su equipo; sofocos: alcohol, picante y cafeína pueden empeorarlos; náuseas: comidas pequeñas, frías y secas; retención de líquidos: sal moderada; alcohol: mejor nada.
- Sin dietas extremas, ayunos largos ni productos milagro.`;
SK.picky = `SKILL · COMEDOR SELECTIVO (come poco variado) · manda sobre las reglas de variedad
- Construye todo con lo que le encanta (♥), lo que marcó como normal y lo que ya come. Nunca propongas lo que no le gusta, ni «para probar».
- Repetir está bien: 2–3 desayunos, 3–4 comidas y 3–4 cenas que rotan. Mejor un menú corto que cumple que uno variado que no se come.
- Respeta cómo le gustan las cosas (preparaciones, texturas, salsas) tal como lo escribe.
- Si en su texto pide más variedad, platos distintos o alimentos concretos que no están en la lista, hazle caso: lo que escribe manda sobre esta skill y sobre la lista.
- Verdura y fruta: usa las que acepta aunque se repitan; si casi no hay, métela donde no se note (cremas y purés, salsa de tomate con verdura triturada, tortillas, hamburguesas o albóndigas con verdura rallada, batidos con fruta).
- Antes que alimentos nuevos, variantes de lo que ya le gusta: el mismo alimento con otra preparación o condimento.
- Alimento nuevo: como mucho uno a la semana, opcional, en poca cantidad, dentro de una comida que ya le gusta y parecido a lo que come; márcalo como opcional en las notas.
- Huecos: revisa fibra (≥25 g), calcio (lácteos o bebidas enriquecidas), hierro (carne, legumbre), omega-3 (pescado azul), vitamina C y folatos (fruta y verdura). Si falta algo por lo que deja fuera, dilo en una línea con la solución que menos le cueste; los suplementos, que los consulte con su médico o dietista.
- Si la adherencia falla, mira primero si el menú tenía cosas que no le gustan antes de pedirle más esfuerzo.`;
SK.menu = `SKILL · PLANIFICADOR DE MENÚ SEMANAL
Eliges los alimentos de cada comida; Pulso calcula los gramos para cuadrar cada día con su objetivo de kcal y macros según el tipo de día (descanso, normal, duro). No pongas gramos salvo: aceite (10 g almuerzo, 8 g cena), whey (30 g), leche o bebida vegetal (250 g), yogur (125 g), huevos si quieres un número exacto (55 g por huevo) y lo de entreno.
{MENU_EST}
Almuerzo y cena con cara de plato normal, de los de toda la vida: UNA proteína principal + UN hidrato + verdura que le guste (si la hay) + aceite. Ejemplos: pollo con arroz; filete de ternera con patatas; ternera con pimiento, cebolla y patata; pasta con carne picada y tomate; lomo con arroz. No mezcles legumbre con carne ni dos carnes, ni pongas dos hidratos salvo platos tradicionales (lentejas con arroz, pabellón). Máximo 4–5 alimentos en almuerzo y cena.
Máximo 5–6 alimentos por comida. Repite desayunos y medias mañanas; rota almuerzos y cenas (el pescado, solo el que le gusta y las veces que encaje); piensa en batch cooking (2 proteínas y 2 hidratos cocinados para varios días).
ORDEN DE PRIORIDAD (lo de arriba manda sobre lo de abajo): 1) lo que el usuario pide para este menú y sus normas de siempre; 2) «No le gusta», platos que no quiere, «Cómo come», «Cómo le gustan las cosas» y «Sobre mí»; 3) los objetivos del día; 4) el patrón del especialista (legumbres, pescado azul, cremas, verdura cocida, integrales…), que se aplica SOLO con alimentos y preparaciones que le gustan; 5) la estructura general de esta skill.
Si el usuario describe lo que suele desayunar, merendar o cenar, parte de eso y mejóralo poco a poco: no lo sustituyas por otra cosa. Si dice cómo le gusta un alimento (crudo, a la plancha, solo en tortilla…), úsalo SOLO así. Si pide variedad o probar cosas nuevas, dale platos distintos con lo que le gusta y, como mucho, un alimento nuevo o dos en toda la semana. Si «Cómo come» dice cenas ligeras, la cena NO lleva hidrato aunque arriba ponga otra cosa.
Lo que no le gusta no se propone NUNCA: ni como ingrediente secundario, ni en otra forma de cocinado, ni «un poco», ni porque cuadre mejor los macros. Si un plato típico lleva algo que no le gusta, cambia ese ingrediente por uno de su lista o elige otro plato.
Antes de entregar, repasa comida por comida: ¿hay algo de «No le gusta», de los platos que no quiere o de lo que ha pedido evitar? Si lo hay, cámbialo. Un menú que incumple lo que pidió no vale aunque los macros cuadren.
En «excluidos» escribe, en minúsculas y con una palabra o dos por elemento, lo que el usuario ha pedido en su texto que NO aparezca en ninguna comida de este menú (p. ej. «brócoli», «pescado», «pan de molde»). Solo prohibiciones totales: si es solo para un día o una comida, no lo pongas ahí (cúmplelo y ya). Si no ha prohibido nada, déjalo vacío.
Usa los alimentos de la lista (con su id) siempre que puedas; si necesitas otro, un nombre concreto con su forma de cocinado («arroz basmati cocido», no «arroz»).`;
SK.menuTri = `Estructura (deportista de resistencia): desayuno (hidrato + proteína + fruta) · media mañana (portátil) · almuerzo (hidrato + proteína magra + verdura como le guste + aceite) · merienda = comida previa al entreno de la tarde (hidratos fáciles, poca grasa y fibra) · cena post-entreno (proteína + hidrato, más en días duros) · «ent» solo si la sesión pasa de 75–90 min (30–60 g HC/h; 60–90 g/h si pasa de 2,5 h), con cantidades fijas. Proteína en desayuno, almuerzo y cena y en una de las otras.`;
SK.menuGen = `Estructura (no entrena resistencia): desayuno sencillo, como el que ya hace (si dice qué desayuna, respétalo y añade solo lo que pida) · media mañana y merienda ligeras (yogur, fruta, frutos secos, café con leche o lo que diga que toma) · almuerzo = plato completo (proteína + verdura como le guste + hidrato moderado + aceite) · cena más ligera que el almuerzo pero completa (proteína + ensalada o verdura como le guste; hidrato pequeño o ninguno). Nada de whey, geles, barritas ni comida «de entreno» salvo que los pida. No fuerces proteína en el desayuno si no la toma.`;
const skMenu = () => SK.menu.replace('{MENU_EST}', typeof hyTri === 'function' && !hyTri() ? SK.menuGen : SK.menuTri);
SK.log = `SKILL · REGISTRO DE COMIDAS (foto o texto)
Identifica cada alimento y estima su peso en gramos tal como se come (cocinado si está cocinado).
- Foto: usa referencias (plato llano ≈ 26–28 cm, tenedor ≈ 19 cm, mano). Ración típica de carne o pescado 120–180 g, arroz o pasta cocidos 150–250 g, aceite visible 5–15 g, salsas aparte.
- Texto: si dice unidades («2 huevos», «una arepa»), conviértelas a gramos (huevo 55 g, arepa mediana 90–110 g, rebanada de pan de molde 30 g, plátano 120 g sin piel).
- No olvides lo que no se ve: aceite de cocinar (sartén ≈ 5–10 g por plato), salsas, bebidas.
- Si dudas, ración media y marca confianza «baja».
Usa los alimentos de la lista (con su id) siempre que encajen; si no, nombre concreto con forma de cocinado.`;
SK.day = `SKILL · CUADRAR EL DÍA
El usuario ha comido algo fuera del plan o se ha saltado algo. Con lo que ya lleva comido hoy y su objetivo del día:
1. Si describe lo que comió, regístralo (estimando gramos como en un registro de comidas).
2. Rehaz SOLO las comidas que le quedan para acercarse al objetivo: primero la proteína; luego hidratos según si aún entrena hoy (si entrena, hidratos antes); la grasa, lo que sobre. Si ya se pasó de calorías, cena ligera alta en proteína y verdura cocinada, sin dejar el día por debajo de 1,6 g/kg de proteína. No compenses todo de golpe: como mucho −30 % de lo que quedaba.
3. Alimentos sencillos que tenga en casa (los de su menú de la semana o los que suele comer).`;
SK.chat = `MODO CONVERSACIÓN
Respondes a lo que pregunte sobre su entreno, gimnasio, comida, peso y recuperación con sus datos. Respuestas breves (5–10 líneas) salvo que pida detalle. Si la respuesta implica cambiar algo en la app (programa de gimnasio, cargas, menú, calorías, registro de comida, cuadrar el día), usa la herramienta adecuada en vez de describir el cambio a mano.`;

/* ---------- especialistas: cuál atiende cada área según el perfil ---------- */
const SPECS = {
  gymTri:{a:'gym', n:'Entrenador de hipertrofia y triatlón', d:'Máximo músculo sin romper el triatlón.'},
  gymFit:{a:'gym', n:'Entrenador de fuerza para perder grasa y tonificar', d:'Fuerza para bajar grasa y ganar forma, adaptada a tu nivel y a tu salud.'},
  nutriRecomp:{a:'nutri', n:'Nutricionista de recomposición corporal', d:'Perder grasa conservando y ganando músculo, con hidratos según el entreno.'},
  nutriLoss:{a:'nutri', n:'Dietista de pérdida de grasa', d:'Bajar peso de forma sostenible y segura, adaptada a tu salud.'},
  run:{a:'run', n:'Entrenador de carrera', d:'Correr con regularidad sin lesionarte y ayudar a bajar grasa.'},
  swim:{a:'swim', n:'Entrenadora de natación', d:'Técnica y base aeróbica sin impacto, adaptada a tu condición.'}
};
const aiTri = () => typeof hyTri === 'function' ? hyTri() : true, aiCare = () => typeof careOn === 'function' && careOn();
function aiSpecAuto(area){
  if(area === 'gym') return aiTri() && !aiCare() ? 'gymTri' : 'gymFit';
  if(area === 'nutri'){ const g = typeof goalsOf === 'function' ? goalsOf(S.profile) : []; return !aiCare() && (aiTri() || g.includes('musculo') || g.includes('tono') || g.includes('rendir')) ? 'nutriRecomp' : 'nutriLoss'; }
  return area;
}
function aiSpec(area){ const o = (S.profile.aiSpec || {})[area]; return o && SPECS[o] && SPECS[o].a === area ? o : aiSpecAuto(area); }
const aiCardioOn = sp => S.profile.tp === false && mySports().includes(sp);   // sin entrenador en TrainingPeaks, la IA planifica la carrera y la natación
const aiWho = k => `<div class="ai-who">${AI_SPARK}<span>Te atiende: <b>${SPECS[k].n}</b></span><a href="#ajustes" data-act="close-modal">Cambiar</a></div>`;

/* ---------- herramientas (salida estructurada) ---------- */
const exS = {type:'object', properties:{n:{type:'string', description:'Nombre del ejercicio'}, series:{type:'integer'}, reps:{type:'string', description:'Rango «8-12» o segundos «30-45 s»'}, rir:{type:'integer'}, descanso:{type:'integer', description:'Segundos'}, nota:{type:'string'}}, required:['n', 'series', 'reps', 'rir', 'descanso']};
const foodS = {type:'object', properties:{id:{type:'string', description:'id del alimento de la lista, si está'}, food:{type:'string', description:'Nombre concreto'}, g:{type:'number', description:'Gramos (solo si es cantidad fija)'}}, required:['food']};
const mealsS = {type:'object', description:'Claves: des, mm, alm, mer, cen, ent', properties:Object.fromEntries(['des', 'mm', 'alm', 'mer', 'cen', 'ent'].map(k => [k, {type:'array', items:foodS}]))};
const TOOLS = {
  programa_gimnasio:{name:'programa_gimnasio', description:'Propone un programa de gimnasio completo para aplicarlo en Pulso.', input_schema:{type:'object', properties:{
    nombre:{type:'string'}, split:{type:'string', description:'Tipo de split, p. ej. «Torso/Pierna ×2»'}, por_que:{type:'string', description:'Por qué este programa, 2–4 frases'},
    ajustar_trainingpeaks:{type:'boolean'}, foco:{type:'string', enum:['tri', 'gym'], description:'tri = en temporada, gym = pretemporada/foco gimnasio'},
    sesiones:{type:'array', items:{type:'object', properties:{nombre:{type:'string'}, dia:{type:'string', description:'lun, mar, mie, jue, vie, sab o dom (opcional)'}, ejercicios:{type:'array', items:exS}}, required:['nombre', 'ejercicios']}},
    volumen:{type:'array', description:'Series semanales por músculo', items:{type:'object', properties:{musculo:{type:'string'}, series:{type:'number'}}, required:['musculo', 'series']}},
    notas:{type:'array', items:{type:'string'}}}, required:['nombre', 'por_que', 'sesiones']}},
  revision_gimnasio:{name:'revision_gimnasio', description:'Revisión semanal del gimnasio con la carga de cada ejercicio para la próxima sesión.', input_schema:{type:'object', properties:{
    resumen:{type:'string'}, decisiones:{type:'array', items:{type:'object', properties:{ejercicio:{type:'string'}, decision:{type:'string', enum:['subir', 'repetir', 'bajar', 'cambiar']}, kg:{type:'number'}, reps:{type:'string'}, cambiar_por:{type:'string'}, motivo:{type:'string'}}, required:['ejercicio', 'decision', 'motivo']}},
    volumen:{type:'array', items:{type:'object', properties:{musculo:{type:'string'}, cambio:{type:'string'}, motivo:{type:'string'}}, required:['musculo', 'cambio']}},
    avisos:{type:'array', items:{type:'string'}}}, required:['resumen', 'decisiones']}},
  ajustar_sesion:{name:'ajustar_sesion', description:'Cambia la sesión de gimnasio en marcha.', input_schema:{type:'object', properties:{
    mensaje:{type:'string'}, cambios:{type:'array', items:{type:'object', properties:{accion:{type:'string', enum:['cambiar', 'quitar', 'añadir', 'series', 'carga']}, ejercicio:{type:'string', description:'Ejercicio actual (para cambiar, quitar, series o carga)'}, nuevo:{type:'string', description:'Ejercicio nuevo (cambiar o añadir)'}, series:{type:'integer'}, reps:{type:'string'}, kg:{type:'number'}, motivo:{type:'string'}}, required:['accion', 'motivo']}}}, required:['mensaje', 'cambios']}},
  ajuste_nutricional:{name:'ajuste_nutricional', description:'Decisión de la revisión nutricional semanal.', input_schema:{type:'object', properties:{
    decision:{type:'string', enum:['mantener', 'bajar', 'subir']}, kcal_cambio:{type:'integer', description:'kcal/día a sumar al ajuste actual (negativo para bajar). 0 si mantener.'}, proteina_g_kg:{type:'number', description:'Solo si cambia'},
    ritmo_real:{type:'string'}, adherencia:{type:'string'}, medidas:{type:'string'}, motivo:{type:'string'}, en_las_comidas:{type:'array', items:{type:'string'}, description:'Cambios concretos en raciones'}, revisar_en_dias:{type:'integer'}, rehacer_menu:{type:'boolean'}}, required:['decision', 'kcal_cambio', 'motivo', 'revisar_en_dias']}},
  menu_semana:{name:'menu_semana', description:'Menú de varios días para Pulso (Pulso calcula los gramos).', input_schema:{type:'object', properties:{
    notas:{type:'array', items:{type:'string'}}, excluidos:{type:'array', items:{type:'string'}, description:'Alimentos que el usuario ha pedido en su texto que no aparezcan en ninguna comida'}, batch:{type:'string', description:'Plan de batch cooking'}, dias:{type:'array', items:{type:'object', properties:{fecha:{type:'string', description:'AAAA-MM-DD'}, comidas:mealsS}, required:['fecha', 'comidas']}}}, required:['dias']}},
  registrar_comida:{name:'registrar_comida', description:'Alimentos identificados con sus gramos para apuntarlos en el diario.', input_schema:{type:'object', properties:{
    comida:{type:'string', enum:['des', 'mm', 'alm', 'mer', 'cen', 'ent']}, items:{type:'array', items:{type:'object', properties:{id:{type:'string'}, food:{type:'string'}, g:{type:'number'}, confianza:{type:'string', enum:['alta', 'media', 'baja']}}, required:['food', 'g']}}, nota:{type:'string'}}, required:['items']}},
  plan_cardio:{name:'plan_cardio', description:'Plan de carrera o de natación por semanas para ponerlo en el calendario de Pulso.', input_schema:{type:'object', properties:{
    nombre:{type:'string'}, por_que:{type:'string', description:'Por qué este plan, 2–4 frases'}, semanas:{type:'array', items:{type:'object', properties:{semana:{type:'integer'}, enfoque:{type:'string'}, sesiones:{type:'array', items:{type:'object', properties:{
      dia:{type:'string', enum:['lun', 'mar', 'mie', 'jue', 'vie', 'sab', 'dom']}, titulo:{type:'string'}, min:{type:'integer', description:'Duración en minutos'}, km:{type:'number', description:'Distancia en km (en natación también en km: 1,2 = 1200 m)'}, desc:{type:'string', description:'Estructura exacta de la sesión'}}, required:['dia', 'titulo', 'min', 'desc']}}}, required:['sesiones']}},
    avisos:{type:'array', items:{type:'string'}}}, required:['nombre', 'por_que', 'semanas']}},
  ajustar_dia:{name:'ajustar_dia', description:'Registra lo comido fuera de plan y rehace las comidas que quedan del día.', input_schema:{type:'object', properties:{
    fecha:{type:'string'}, comido:{type:'array', items:{type:'object', properties:{comida:{type:'string', enum:['des', 'mm', 'alm', 'mer', 'cen', 'ent']}, id:{type:'string'}, food:{type:'string'}, g:{type:'number'}}, required:['comida', 'food', 'g']}},
    resto:mealsS, mensaje:{type:'string'}}, required:['mensaje']}}
};

/* ---------- contexto con tus datos ---------- */
function ctxCare(){
  if(typeof careOn !== 'function' || !careOn()) return '';
  const d = todayISO(), C = CARE(), L = ['', 'TRATAMIENTO MÉDICO EN CURSO (lo apunta el usuario; manda su equipo médico)'];
  careMeds().forEach(m => { const st = medState(m, d), g = medG(m); L.push(`- ${m.n}${g ? ' (' + g.n.toLowerCase() + ')' : ''}: ${+m.every === 1 ? 'a diario' : 'cada ' + m.every + ' días' + (st.cyc ? ', hoy es el día ' + st.cyc + ' del ciclo' : '') + (st.next ? ', próxima ' + aiDate(st.next) : '')}`); });
  if(C.arm) L.push(`Brazo con riesgo de linfedema: ${C.arm === 'izq' ? 'izquierdo' : 'derecho'}.`);
  const sx = []; for(let i = 6; i >= 0; i--){ const x = addD(d, -i), c = S.check[x]; if(c && (c.e != null || c.sx)) sx.push(`${aiDate(x)}: energía ${c.e ?? '—'}/5, dolor articular ${c.sx && c.sx.art != null ? c.sx.art : '—'}/3, hinchazón ${c.sx && c.sx.sw != null ? c.sx.sw : '—'}/3, sofocos ${c.sx && c.sx.hot != null ? c.sx.hot : '—'}/3${c.fl && c.fl.length ? ', SEÑALES: ' + c.fl.join(', ') : ''}`); }
  if(sx.length) L.push('Síntomas (7 días):\n' + sx.join('\n'));
  const al = careAlerts(d); if(al.length) L.push('Avisos de hoy: ' + al.map(a => stripTags(a.t)).join('; ') + '.');
  L.push(`Semáforo de entreno de hoy: ${LIGHTS[careLight(d).k].t}.`);
  return L.join('\n');
}
const aiDate = d => cap(pISO(d).toLocaleDateString('es-ES', {weekday:'short', day:'numeric', month:'short'}));
function ctxProfile(){
  const P = S.profile, ws = wsCached(), last = ws[ws.length - 1], wr = weeklyRate(ws), RB = rateBand(), lines = [];
  lines.push(`Sexo ${P.sex === 'H' ? 'hombre' : 'mujer'}, ${P.age} años, ${P.height} cm.`);
  if(typeof goalsOf === 'function' && goalsOf(P).length) lines.push('Objetivos que ha marcado: ' + goalsOf(P).map(k => GOALS[k].n.toLowerCase()).join(' + ') + '. Combínalos en un solo plan (p. ej. perder grasa + tonificar = déficit suave con proteína alta y entreno de fuerza para ganar músculo).');
  if(last) lines.push(`Peso (tendencia) ${fmt(last.tr, 1)} kg el ${aiDate(last.d)}; ritmo real ${wr != null ? sgn(wr, 2) + ' kg/sem (' + sgn(wr / last.tr * 100, 2) + ' %/sem)' : 'sin datos'}; objetivo de ritmo ${fmt(RB.mid, 2)} kg/sem; peso objetivo ${P.targetWeight || '—'} kg.`);
  const M = ['waist', 'hip', 'chest', 'arm', 'thigh', 'bf'], ds = Object.keys(S.body).sort(), meas = ds.filter(d => M.some(k => S.body[d][k] != null)).slice(-8);
  if(meas.length) lines.push('Medidas recientes: ' + meas.map(d => aiDate(d) + ' ' + M.filter(k => S.body[d][k] != null).map(k => ({waist:'cintura', hip:'cadera', chest:'pecho', arm:'brazo', thigh:'muslo', bf:'%grasa'})[k] + ' ' + fmt(S.body[d][k], 1)).join(', ')).join(' | '));
  { const C = typeof bodyComp === 'function' ? bodyComp(todayISO()) : null; if(C) lines.push(`Composición ${C.how === 'medido' ? 'medida' : C.how === 'imc' ? 'muy aproximada (solo peso y altura; no te fíes)' : 'estimada con medidas (±3–5 puntos)'}: ${fmt(C.bf, 1)} % de grasa, masa magra ${fmt(C.lean, 1)} kg. Metabolismo basal con su peso de hoy: ${fk(C.bmr)} kcal${C.how !== 'imc' ? ' (por masa magra, ' + fk(C.katch) + ')' : ''}; mantenimiento por fórmula ${fk(C.bmr * P.activity)} kcal.`); }
  lines.push(`Proteína objetivo ${fmt(P.protKg, 1)} g/kg; grasa ${fmt(P.fatKg, 1)} g/kg; modo de calorías ${P.perio ? 'según entreno de cada día' : P.mode}; ajuste de calorías vigente ${P.kcalAdj ? sgn(P.kcalAdj, 0) + ' kcal/día' + (P.kcalAdjDate ? ' desde el ' + aiDate(P.kcalAdjDate) : '') : 'ninguno'}.`);
  const fnm = id => FOOD_MAP.get(id) ? FOOD_MAP.get(id).n : id;
  if((P.likes || []).length) lines.push('Le encanta: ' + P.likes.map(fnm).slice(0, 80).join(', ') + '.');
  if((P.dislikes || []).length) lines.push('No le gusta (no lo propongas nunca): ' + P.dislikes.map(fnm).slice(0, 80).join(', ') + '.');
  if((P.dishLike || []).length) lines.push('Platos que le encantan: ' + P.dishLike.map(k => k.split(':').slice(1).join(':')).join('; ') + '.');
  if((P.dishNo || []).length) lines.push('Platos que NO quiere: ' + P.dishNo.map(k => k.split(':').slice(1).join(':')).join('; ') + '.');
  { const q = P.taste || {}, T = [q.variety === 'mucha' ? 'quiere mucha variedad' : '', q.bfast ? 'desayuno ' + q.bfast : '', q.veg === 'cru' ? 'la verdura, cruda y crujiente (ensaladas); nada de verdura cocida, cremas ni purés (cebolla, pimiento, zanahoria y tomate sí valen cocinados en sofritos y salsas)' : q.veg === 'coc' ? 'verdura cocinada, sin ensaladas' : q.veg === 'esc' ? 'verdura solo si no se nota (cremas, salsas, tortillas)' : '', q.fish === 'no' ? 'no come pescado ni marisco' : q.fish === 'lik' ? 'de pescado, solo los que le encantan' : '', q.tupper ? 'el almuerzo entre semana es de táper en el trabajo (que aguante bien recalentado, sin pescado)' : '', q.dinner === 'lig' ? 'cenas ligeras: proteína a la plancha o huevo con ensalada, verdura o unas tostadas; sin arroz, pasta, patata ni legumbre' : '', q.time === 'poco' ? 'poco tiempo para cocinar (recetas de 15 min)' : q.time === 'mucho' ? 'le gusta cocinar' : ''].filter(Boolean); if(T.length) lines.push('Cómo come: ' + T.join('; ') + '.'); }
  if(P.foodNotes) lines.push('Cómo le gustan las cosas: ' + P.foodNotes);
  if(P.aiMenuRules) lines.push('NORMAS DEL USUARIO PARA SUS MENÚS (obligatorias, mandan sobre las reglas generales): ' + P.aiMenuRules);
  if(P.picky) lines.push('COME POCO VARIADO: usa lo que le encanta, lo que marcó como normal y lo que ya come (lista de alimentos); repetir está bien. Si en sus normas o en su petición pide variedad o alimentos que no están en la lista, eso manda.');
  lines.push(`Entrena: ${mySports().map(k => SPORTS[k].n.toLowerCase()).join(', ')}; ${P.tp !== false ? 'su entrenador le planifica en TrainingPeaks' : 'no usa TrainingPeaks (no hay plan de entrenador: tú propones también el cardio si lo pide)'}.`);
  if((P.skipMeals || []).length) lines.push('Comidas que no hace nunca: ' + P.skipMeals.map(m => (MEALS.find(x => x.id === m) || {}).n).join(', ') + '. No las propongas.');
  if(P.aiAbout) lines.push('Sobre mí (escrito por el usuario): ' + P.aiAbout);
  return 'PERFIL\n' + lines.join('\n') + ctxCare();
}
function ctxWeek(ws){
  const W = hyWeek(ws), H = hyH();
  return `SEMANA DE TRAININGPEAKS (${aiDate(ws)} – ${aiDate(addD(ws, 6))}) · ${fk(W.tot)} TSS${W.avg ? ' (lo habitual ' + fk(W.avg) + ')' : ''} · semana ${W.lvl}\n` + W.days.map(d => `${aiDate(d.x)}: ${d.E.length ? d.E.map(o => `${(SPORTS[o.w.sport] || SPORTS.otr).n} «${o.w.title || ''}» ${fmtMin(o.done ? o.w.min : planMinOf(o.w))}${o.done ? ' (hecha)' : ''}${(o.w.desc || '').trim() ? ' · ' + String(o.w.desc).replace(/\s+/g, ' ').slice(0, 90) : ''}`).join(' + ') : 'descanso'}${d.gym ? ' · gimnasio' : ''}`).join('\n') + (H ? `\nAjuste a TrainingPeaks en el programa de gimnasio: ${H.tp ? 'ACTIVADO' : 'DESACTIVADO'} · momento: ${H.focus === 'gym' ? 'PRETEMPORADA (foco gimnasio)' : 'en temporada'}.` : '');
}
function ctxGym(){
  const H = hyH(), out = [];
  if(H){ const ws = weekStart(todayISO()), W = hyWeek(ws), B = hyBuild(H, ws, W), A = hyAssign(B, H, W); hyLite(B, H.tp ? W : null, A);
    out.push(`PROGRAMA ACTUAL: ${H.split === 'custom' ? (H.custom && H.custom.name) || 'rutina propia' : HSPL[H.split].n} · ${H.days} días · ${H.len} min · nivel ${({pri:'principiante', int:'intermedio', ava:'avanzado'})[H.lvl]} · material ${H.eq === 'd' ? 'mancuernas' : 'gimnasio completo'} · prioridades ${(H.pri || []).join(', ') || 'ninguna'} · semana ${B.wk + 1} de 5 (${HB_PH[B.wk]})${A.from ? ' · esta semana empieza el ' + ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'][A.from] + ' por decisión del usuario' : ''}`);
    B.sessions.forEach(s => out.push(`- ${s.n}${s.day != null ? ' (' + ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom'][s.day] + ')' : A.out ? ' (no cabe esta semana)' : ''}: ` + s.ex.map(e => `${e.n} ${e.sets}×${e.rng[0]}-${e.rng[1]} RIR${e.rir}`).join('; ')));
  } else out.push('PROGRAMA ACTUAL: ninguno todavía.');
  const Hs = gymHistory().filter(h => diffD(h.ss[h.ss.length - 1].d, todayISO()) <= 56);
  if(Hs.length) out.push('HISTORIAL (últimas sesiones por ejercicio, kg×reps×series):\n' + Hs.map(h => `${h.n}: ` + h.ss.slice(-4).map(x => `${aiDate(x.d)} ${x.kg ? fmt(x.kg, 1) : 'PC'}×${x.reps}×${x.sets}`).join(' · ')).join('\n'));
  return out.join('\n');
}
function ctxRecovery(){
  const d = todayISO(), L = []; for(let i = 13; i >= 0; i--){ const x = addD(d, -i), w = S.well[x]; if(w && (w.sleepMin || w.hrv || w.rhr)) L.push(`${aiDate(x)}: sueño ${w.sleepMin ? fmtMin(w.sleepMin) : '—'}, VFC ${w.hrv ?? '—'}, FC reposo ${w.rhr ?? '—'}`); }
  const T = hrvTrend(d), rd = readiness(d);
  return 'RECUPERACIÓN (14 días)\n' + (L.join('\n') || 'sin datos de Garmin') + (T ? `\nVFC: ${T.t} (media 7 d ${fk(T.m7)} ms, rango normal ${fk(T.nr.lo)}–${fk(T.nr.hi)})` : '') + (rd ? `\nPreparación hoy: ${rd.score}/100` : '');
}
function ctxNutrition(){
  const d = todayISO(), out = ['NUTRICIÓN'];
  const T7 = []; for(let i = 0; i < 7; i++){ const x = addD(d, i), T = targets(x); T7.push(`${aiDate(x)} ${DAYTYPES[T.type].toLowerCase()}: ${fk(T.kcal)} kcal · P ${fk(T.p)} · HC ${fk(T.c)} · G ${fk(T.fat)}`); }
  out.push('Objetivos próximos 7 días:\n' + T7.join('\n'));
  const H = []; let n = 0, okd = 0; for(let i = 14; i >= 1; i--){ const x = addD(d, -i), it = dayItems(x); if(!it.length) continue; n++; const s = sumItems(it), T = targets(x); if(Math.abs(s.kcal / T.kcal - 1) <= 0.1) okd++; H.push(`${aiDate(x)}: ${fk(s.kcal)} kcal de ${fk(T.kcal)} · P ${fk(s.p)} de ${fk(T.p)}`); }
  out.push(`Registro de los últimos 14 días (${n} días con registro, ${okd} dentro de ±10 %):\n` + (H.join('\n') || 'sin registros'));
  const w = []; for(let i = 28; i >= 0; i -= 7){ const x = addD(d, -i), t = trendAt(wsCached(), x); if(t) w.push(`${aiDate(x)} ${fmt(t, 1)}`); }
  if(w.length) out.push('Tendencia de peso semanal: ' + w.join(' → '));
  const today = dayItems(d); if(today.length) out.push('Hoy lleva comido: ' + today.map(i => `${(MEALS.find(m => m.id === i.m) || {}).n || i.m}: ${FOOD_MAP.get(i.f) ? FOOD_MAP.get(i.f).n : i.f} ${fk(i.g)} g`).join('; '));
  const mt = mnItems(d); if(mt.length) out.push('Menú de hoy: ' + MEALS.map(m => { const L = mt.filter(i => i.m === m.id); return L.length ? m.n + ': ' + L.map(i => FOOD_MAP.get(i.f) ? FOOD_MAP.get(i.f).n : i.f).join(', ') : ''; }).filter(Boolean).join(' | '));
  { const C = ctStats(d, 14); if(C.tot) out.push(`Comidas respetadas (control de comidas, 14 días): ${C.pct} % de ${C.tot} marcadas (${C.ok} respetadas, ${C.cam} cambiadas, ${C.no} sin hacer)` + (() => { const w = Object.entries(C.per).filter(([, p]) => p.n >= 3).map(([k, p]) => [(MEALS.find(m => m.id === k) || {}).n, Math.round(p.s / p.n * 100)]).sort((a, b) => a[1] - b[1])[0]; return w && w[1] < 85 ? `; la que más le cuesta: ${w[0]} (${w[1]} %)` : ''; })() + '.'); }
  const log = (S.profile.aiNut || []).slice(-3); if(log.length) out.push('Revisiones anteriores: ' + log.map(r => `${aiDate(r.date)} ${r.decision} ${sgn(r.delta, 0)} kcal`).join(' · '));
  return out.join('\n');
}
function ctxFoods(){
  const cnt = new Map(), from = addD(todayISO(), -60);
  for(const [d, D] of Object.entries(S.days)) if(d >= from) (D.items || []).forEach(i => cnt.set(i.f, (cnt.get(i.f) || 0) + 1));
  const P = S.profile, TS = tasteCtx(), eaten = new Set(cnt.keys()), keep = new Set([...(P.likes || []), ...(P.tasteOk || [])]);
  // del menú solo cuenta lo que además ha comido o ha marcado: lo que un menú propuso y nunca comió no es «suyo»
  for(const [d, D] of Object.entries(S.menu)) if(d >= from) (D.items || []).forEach(i => { if(eaten.has(i.f) || keep.has(i.f)) cnt.set(i.f, (cnt.get(i.f) || 0) + 1); });
  const dis = new Set(P.dislikes || []), likes = (P.likes || []).map(id => FOOD_MAP.get(id)).filter(Boolean), okL = (P.tasteOk || []).map(id => FOOD_MAP.get(id)).filter(Boolean);
  const mine = [...cnt.entries()].sort((a, b) => b[1] - a[1]).slice(0, 120).map(([id]) => FOOD_MAP.get(id)).filter(f => f && !f.prep);
  const base = ['copos de avena', 'leche sin lactosa semidesnatada', 'bebida de avena', 'proteina whey aislado', 'pan de molde integral', 'pan blanco barra', 'huevo cocido', 'huevos revueltos', 'claras de huevo', 'crema de cacahuete', 'miel', 'pollo pechuga plancha', 'pavo pechuga plancha', 'ternera magra plancha', 'carne picada de ternera 5% grasa', 'lomo de cerdo plancha', 'salmon plancha', 'merluza plancha', 'bacalao', 'gambas', 'pechuga de pavo fiambre', 'jamon cocido extra', 'jamon serrano', 'yogur natural sin lactosa', 'arroz blanco cocido', 'arroz basmati cocido', 'pasta macarrones cocida', 'patata cocida', 'boniato asado', 'lentejas cocidas', 'garbanzos cocidos', 'caraotas negras cocidas', 'arepa', 'tortitas de arroz', 'wrap de trigo', 'brocoli cocido', 'judias verdes cocidas', 'calabacin', 'zanahoria', 'tomate', 'platano', 'manzana', 'naranja', 'kiwi', 'fresas', 'arandanos', 'aceite de oliva virgen extra', 'aguacate', 'almendras tostadas', 'nueces', 'chocolate negro 85', 'bebida isotonica', 'gel energetico', 'barrita energetica']
    .map(n => resolveFood(n)).filter(Boolean);
  const lk = new Set(likes.map(f => f.id)), all = [...new Map(likes.concat(mine, okL, P.picky ? [] : base).map(f => [f.id, f])).values()].filter(f => !dis.has(f.id) && !TS.no.has(f.id));
  return `ALIMENTOS DE SU BASE (id | nombre | kcal, P, HC, G por 100 g${lk.size ? '; ♥ = le encanta' : ''}${P.picky ? '; come poco variado: usa estos, más lo que pida expresamente en su texto' : ''}):\n` + all.map(f => `${f.id} | ${lk.has(f.id) ? '♥ ' : ''}${f.n}${f.v ? ' ' + f.v : ''} | ${fk(f.kcal)}, ${fmt(f.p, 1)}, ${fmt(f.c, 1)}, ${fmt(f.fat, 1)}`).join('\n');
}

/* ---------- llamada a la API ---------- */
// Los modelos 5.5 no aceptan forzar una herramienta (tool_choice «tool»/«any» → 400) y razonan por defecto:
// la herramienta se pide en el prompt, el esfuerzo de razonamiento va en output_config.effort y max_tokens deja sitio para pensar.
let AI_NOEFF = false;
async function aiCall(o){
  const {system, messages, tools, max = 4000, cache, effort, allowCut, model} = o;
  const c = aiCfg(); if(!c.key) throw Object.assign(new Error('Falta tu clave de la API de Anthropic (Ajustes → Pulso IA).'), {code:'nokey'});
  const body = {model: model || c.model || AI_MODELS[0][0], max_tokens: max, system: Array.isArray(system) ? system : cache ? [{type:'text', text:system, cache_control:{type:'ephemeral'}}] : system, messages};
  if(tools && tools.length) body.tools = tools;
  if(effort && !AI_NOEFF) body.output_config = {effort};
  let r; try{ r = await fetch('https://api.anthropic.com/v1/messages', {method:'POST', headers:{'x-api-key':c.key, 'anthropic-version':'2023-06-01', 'content-type':'application/json', 'anthropic-dangerous-direct-browser-access':'true'}, body:JSON.stringify(body)}); }
  catch(e){ throw new Error('No hay conexión con la IA. Revisa tu internet.'); }
  let j = null; try{ j = await r.json(); }catch(e){}
  if(!r.ok){ const m = (j && j.error && j.error.message) || ''; if(r.status === 400 && body.output_config && /output_config|effort/i.test(m)){ AI_NOEFF = true; return aiCall(o); } throw Object.assign(new Error(r.status === 401 ? 'La clave no es válida. Revísala en Ajustes → Pulso IA.' : r.status === 429 ? 'Has llegado al límite de uso de la API por ahora. Prueba en un minuto o revisa tu saldo.' : r.status === 529 || r.status === 503 ? 'La IA está saturada en este momento. Prueba en unos minutos.' : r.status === 400 && /credit|balance/i.test(m) ? 'Tu cuenta de la API no tiene saldo. Recárgala en console.anthropic.com.' : 'La IA ha fallado (' + r.status + ')' + (m ? ': ' + m : '.')), {status:r.status}); }
  const u = j.usage || {}, mo = todayISO().slice(0, 7), cc = aiCfg(); cc.usage ||= {}; const U = cc.usage[mo] ||= {in:0, out:0, n:0}; U.in += (u.input_tokens || 0) + (u.cache_read_input_tokens || 0) + (u.cache_creation_input_tokens || 0); U.out += u.output_tokens || 0; U.n++; aiPut(cc);
  if(j.stop_reason === 'max_tokens' && !allowCut) throw new Error('La respuesta de la IA se ha cortado por larga. Prueba a pedir algo más acotado.');
  return j;
}
// Sin herramienta forzada, el modelo a veces manda una lista o un objeto como texto JSON, un número como texto
// o una lista de un solo elemento sin corchetes: se corrige según el esquema de la herramienta antes de usarlo.
function aiFix(v, sc){
  if(!sc) return v; const t = sc.type;
  if(typeof v === 'string' && (t === 'array' || t === 'object')){ const x = v.trim(); try{ v = JSON.parse(x); }catch(e){ const m = x.match(t === 'array' ? /\[[\s\S]*\]/ : /\{[\s\S]*\}/); if(m) try{ v = JSON.parse(m[0]); }catch(e2){} } }
  if(t === 'array'){ if(v == null || v === '') return []; if(!Array.isArray(v)) v = v && typeof v === 'object' && Object.keys(v).length && Object.keys(v).every(k => /^\d+$/.test(k)) ? Object.values(v) : [v]; return v.map(x => aiFix(x, sc.items)); }
  if(t === 'object'){ if(!v || typeof v !== 'object' || Array.isArray(v)) return v; const o = {...v}, ap = sc.additionalProperties && typeof sc.additionalProperties === 'object' ? sc.additionalProperties : null;
    for(const k of Object.keys(o)){ const s2 = (sc.properties || {})[k] || ap; if(s2) o[k] = aiFix(o[k], s2); } return o; }
  if((t === 'integer' || t === 'number') && typeof v === 'string'){ const n = parseFloat(v.replace(',', '.')); return isNaN(n) ? v : t === 'integer' ? Math.round(n) : n; }
  if(t === 'boolean' && typeof v === 'string') return /^(true|s[ií]|1)$/i.test(v.trim());
  return v;
}
const AI_EFF = {gym:'medium', gymReview:'medium', nutri:'medium', menu:'high', cardio:'medium', live:'low', log:'low', day:'low'};
// skill de la función + skill del especialista que toca a este perfil (opt.spec)
async function aiRun(skill, ctx, ask, tool, opt = {}){
  const picky = S.profile.picky && ['nutri', 'menu', 'day'].includes(skill) ? SK.picky : '';
  const system = [SK.base, skill === 'menu' ? skMenu() : SK[skill], opt.spec ? 'ESPECIALISTA QUE TE TOCA SER:\n' + SK[opt.spec] : '', picky, 'CONTEXTO (datos reales de Pulso, hoy es ' + aiDate(todayISO()) + '):\n' + ctx].filter(Boolean).join('\n\n').replace('{EXS}', Object.keys(HX).join(', '));
  const content = (opt.images || []).map(b => ({type:'image', source:{type:'base64', media_type:'image/jpeg', data:b}})).concat([{type:'text', text:ask}]);
  const T = TOOLS[tool], name = T.name || tool, effort = AI_EFF[skill] || 'medium', max = (opt.max || 4000) + (effort === 'low' ? 3000 : 8000);
  const pri = ['menu', 'day', 'nutri'].includes(skill) ? '\n\nPRIORIDAD FINAL EN LA COMIDA: los gustos del usuario, lo que no le gusta, cómo le gustan las cosas y lo que pide por escrito mandan sobre el especialista y sobre cualquier regla general. El patrón del especialista se cumple solo con alimentos y preparaciones que le gustan; si chocan, gana el usuario y no pasa nada por no cumplir el patrón.' : '';
  const sys = system + pri + `\n\nENTREGA: responde llamando a la herramienta «${name}» con todos sus campos. No contestes solo con texto.`;
  const msgs = [{role:'user', content}], call = () => aiCall({system:sys, messages:msgs, tools:[T], max, effort}), useOf = j => (j.content || []).find(b => b.type === 'tool_use' && b.name === name);
  let j = await call(), tu = useOf(j);
  if(!tu){ if((j.content || []).length) msgs.push({role:'assistant', content:j.content}, {role:'user', content:`Ahora entrégalo llamando a la herramienta «${name}».`}); j = await call(); tu = useOf(j); }
  if(!tu) throw new Error('La IA no ha devuelto una propuesta. Prueba otra vez.');
  return aiFix(tu.input, T.input_schema);
}

/* ---------- interfaz común ---------- */
const AI_SPARK = '<svg class="ic sm ai-sp" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.6 4.6L18 9.2l-4.4 1.6L12 15.4l-1.6-4.6L6 9.2l4.4-1.6z"/><path d="M18.5 15l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z"/></svg>';
const aiBtn = (act, txt, extra = '', cls = '') => `<button class="btn sm ai-b ${cls}" data-act="${act}" ${extra}>${AI_SPARK} ${txt}</button>`;
let AIW = null, AI_TOK = null;   // estado de la ventana activa y de la petición en curso
function aiModal(title, body, foot){ openModal(`<div class="ai-w">${body}</div>`, {title: AI_SPARK + ' ' + title, cls:'lg ai-m', foot: foot || '<span></span>'}); }
function aiBody(html){ const b = MODAL && MODAL.el.querySelector('.ai-w'); if(b) b.innerHTML = html; }
function aiFoot(html){ const f = MODAL && MODAL.el.querySelector('.modal-f'); if(f) f.innerHTML = html; }
const aiLoading = t => `<div class="ai-load"><span class="ai-dot"></span><span class="ai-dot"></span><span class="ai-dot"></span><p>${t}</p></div>`;
const aiErr = e => `<div class="ai-err">${ic('alert')}<div><b>No se ha podido completar.</b><p>${esc(e.message || String(e))}</p>${e.code === 'nokey' ? '<a href="#ajustes" data-act="close-modal">Ir a Ajustes</a>' : ''}</div></div>`;
async function aiGo(loadingTxt, fn, done){
  if(!aiOn()){ aiBody(aiErr({message:'Para usar la IA pega tu clave de la API de Anthropic en Ajustes → Pulso IA.', code:'nokey'})); return; }
  aiBody(aiLoading(loadingTxt)); aiFoot('<button class="btn" data-act="close-modal">Cancelar</button>');
  const tok = AI_TOK = {}; try{ const r = await fn(); if(AI_TOK !== tok || !MODAL) return; done(r); }catch(e){ if(AI_TOK !== tok) return; aiBody(aiErr(e)); aiFoot('<button class="btn" data-act="close-modal">Cerrar</button>'); }
}
const mdLite = t => esc(String(t || '')).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/^[-•] (.+)$/gm, '<li>$1</li>').replace(/(<li>.*<\/li>\n?)+/g, m => `<ul>${m}</ul>`).replace(/\n{2,}/g, '<br><br>').replace(/\n/g, '<br>');

/* ========== 1 · GIMNASIO: diseñar programa ========== */
function aiGymOpen(){
  const H = hyH() || hyDef();
  const tri = aiTri();
  aiModal('Diseñar programa con IA', `${aiWho(aiSpec('gym'))}<p class="ai-lead">Cuéntale a tu entrenador qué quieres. Verá tu historial, tu recuperación${tri ? ' y, si lo activas, tu semana de TrainingPeaks' : ' y tu salud'}.</p>
    <textarea class="inp ai-ta" id="ai-g-brief" rows="4" placeholder="Ej.: Estoy en pretemporada y quiero centrarme en el gimnasio. 4 días de 70 min. Prioridad pecho, espalda y brazos. Me molesta un poco el hombro izquierdo en press por encima de la cabeza.">${esc(S.profile.aiGymBrief || '')}</textarea>
    <div class="ai-opts"><label class="hy-tp" ${tri ? '' : 'style="display:none"'}><input type="checkbox" id="ai-g-tp" ${H.tp && tri ? 'checked' : ''}><span class="hy-tp-b"><b>Ajustar a mi semana de TrainingPeaks</b><small>Desactívalo para que programe como en pretemporada, sin tener en cuenta el triatlón.</small></span></label>
    <div class="ai-row"><span>Días</span><select class="inp sm" id="ai-g-days">${[2, 3, 4, 5, 6].map(n => `<option value="${n}" ${n === H.days ? 'selected' : ''}>${n}</option>`).join('')}</select><span>Minutos</span><select class="inp sm" id="ai-g-len">${[45, 60, 75, 90].map(n => `<option ${n === H.len ? 'selected' : ''}>${n}</option>`).join('')}</select><span ${tri ? '' : 'style="display:none"'}>Momento</span><select class="inp sm" id="ai-g-focus" ${tri ? '' : 'style="display:none"'}><option value="gym" ${H.focus === 'gym' ? 'selected' : ''}>Pretemporada · foco gimnasio</option><option value="tri" ${H.focus !== 'gym' && tri ? 'selected' : ''}>En temporada</option></select></div></div>`,
    `<button class="btn" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="ai-g-go">${AI_SPARK} Diseñar</button>`);
}
function aiGymGo(){
  const brief = $('#ai-g-brief').value.trim(), tp = $('#ai-g-tp').checked, days = +$('#ai-g-days').value, len = +$('#ai-g-len').value, focus = $('#ai-g-focus').value;
  S.profile.aiGymBrief = brief; save();
  const ctx = [ctxProfile(), tp ? ctxWeek(weekStart(todayISO())) : 'El usuario NO quiere ajustar el gimnasio a TrainingPeaks esta vez.', ctxGym(), ctxRecovery()].join('\n\n');
  const ask = `Diseña mi programa de gimnasio. Días por semana: ${days}. Minutos por sesión: ${len}.${aiTri() ? ` Momento: ${focus === 'gym' ? 'pretemporada, foco en el gimnasio' : 'en temporada de triatlón'}. Ajustar a TrainingPeaks: ${tp ? 'sí' : 'no'}.` : ' No soy triatleta: programa para mi objetivo y mi salud.'}${brief ? '\nLo que quiero: ' + brief : ''}\nSi ajustas a TrainingPeaks, indica el día de cada sesión según mi semana; si no, propón días separados al menos 48 h para el mismo músculo.`;
  aiGo('Tu entrenador está diseñando el programa…', () => aiRun('gym', ctx, ask, 'programa_gimnasio', {max:7000, spec:aiSpec('gym')}), r => { AIW = {prog:r, tp, days, len, focus}; aiBody(aiGymPreview(r)); aiFoot(`<button class="btn" data-act="close-modal">Descartar</button><button class="btn" data-act="ai-g-open">Cambiar lo que pedí</button><button class="btn pri" data-act="ai-g-apply">${ic('check', 'sm')} Aplicar programa</button>`); });
}
function aiGymPreview(r){
  return `${aiWho(aiSpec('gym'))}<div class="ai-res"><h3>${esc(r.nombre || 'Programa')}</h3>${r.split ? `<div class="muted" style="font-size:13px;margin:-4px 0 8px">${esc(r.split)}</div>` : ''}<p>${mdLite(r.por_que)}</p>
    ${(r.sesiones || []).map(s => `<div class="ai-ses"><div class="ai-ses-h"><b>${esc(s.nombre)}</b>${s.dia ? `<span class="hy-dd">${esc(s.dia)}</span>` : ''}</div><table class="tbl hy-t"><thead><tr><th>Ejercicio</th><th class="num">Series</th><th class="num">Reps</th><th class="num">RIR</th><th class="num">Desc.</th></tr></thead><tbody>${(s.ejercicios || []).map(e => `<tr><td><b>${esc(e.n)}</b>${e.nota ? `<small>${esc(e.nota)}</small>` : ''}</td><td class="num">${e.series}</td><td class="num">${esc(e.reps)}</td><td class="num">${e.rir}</td><td class="num">${e.descanso >= 90 ? fmt(e.descanso / 60, 1).replace(',0', '') + ' min' : e.descanso + ' s'}</td></tr>`).join('')}</tbody></table></div>`).join('')}
    ${(r.volumen || []).length ? `<div class="sub-h">Series por semana</div><div class="ai-chips">${r.volumen.map(v => `<span class="zc"><b>${esc(v.musculo)}</b> ${fmt(v.series, 0)}</span>`).join('')}</div>` : ''}
    ${(r.notas || []).length ? `<ul class="hy-notes">${r.notas.map(n => `<li>${mdLite(n)}</li>`).join('')}</ul>` : ''}</div>`;
}
function aiGymApply(){
  const W = AIW; if(!W || !W.prog) return; const r = W.prog;
  const o = {source:'pulso-rutina', name:r.nombre, tp:W.tp, focus:W.focus, notes:r.notas || [], sessions:(r.sesiones || []).map(s => ({name:s.nombre, day:s.dia, ex:(s.ejercicios || []).map(e => ({n:e.n, sets:e.series, reps:e.reps, rir:e.rir, rest:e.descanso, note:e.nota}))}))};
  const u = snapshotUndo('Programa de la IA aplicado'), msg = importRoutine(o); const H = hyH(); if(H){ H.len = W.len; H.aiWhy = r.por_que; }
  save(); closeModal(true); UI.trTab = 'fue'; location.hash = '#entreno'; render(); u(); if(/bad/.test(msg)) toast(msg);
}

/* ========== 2 · GIMNASIO: revisión semanal ========== */
function aiReviewOpen(){
  aiModal('Revisión semanal del gimnasio', '', '');
  const ctx = [ctxProfile(), ctxGym(), ctxRecovery(), ctxWeek(addD(weekStart(todayISO()), 7))].join('\n\n');
  aiGo('Revisando tus sesiones de la semana…', () => aiRun('gymReview', ctx, 'Haz mi revisión semanal del gimnasio y dime la carga de cada ejercicio para la próxima sesión.', 'revision_gimnasio', {max:4000, spec:aiSpec('gym')}), r => {
    AIW = {rev:r};
    const C = {subir:'good', repetir:'muted', bajar:'warn', cambiar:'warn'};
    aiBody(`<div class="ai-res"><p>${mdLite(r.resumen)}</p><table class="tbl hy-t"><thead><tr><th>Ejercicio</th><th>Decisión</th><th class="num">Próxima</th></tr></thead><tbody>${(r.decisiones || []).map(x => `<tr><td><b>${esc(x.ejercicio)}</b><small>${esc(x.motivo || '')}</small></td><td><span class="${C[x.decision] || ''}">${cap(x.decision)}</span>${x.cambiar_por ? ' → ' + esc(x.cambiar_por) : ''}</td><td class="num">${x.kg != null ? fmt(x.kg, 1) + ' kg' : ''}${x.reps ? ' · ' + esc(x.reps) : ''}</td></tr>`).join('')}</tbody></table>
      ${(r.volumen || []).length ? `<div class="sub-h">Volumen</div><ul class="hy-notes">${r.volumen.map(v => `<li><b>${esc(v.musculo)}</b>: ${esc(v.cambio)}${v.motivo ? ' — ' + esc(v.motivo) : ''}</li>`).join('')}</ul>` : ''}
      ${(r.avisos || []).length ? `<ul class="hy-notes">${r.avisos.map(v => `<li>${mdLite(v)}</li>`).join('')}</ul>` : ''}</div>`);
    aiFoot(`<button class="btn" data-act="close-modal">Cerrar</button><button class="btn pri" data-act="ai-r-apply">${ic('check', 'sm')} Poner estas cargas</button>`);
  });
}
function aiReviewApply(){
  const r = AIW && AIW.rev; if(!r) return; const H = hyH(); if(!H){ toast('Primero crea un programa'); return; }
  const loads = {}; (r.decisiones || []).forEach(x => { if(x.kg != null && x.kg > 0) loads[x.ejercicio] = x.kg; });
  const u = snapshotUndo('Cargas de la revisión puestas');
  H.ai = {date:todayISO(), until:addD(todayISO(), 10), loads, msg:r.resumen, changes:(r.decisiones || []).filter(x => x.decision === 'cambiar' && x.cambiar_por).map(x => [x.ejercicio, x.cambiar_por])};
  if(H.split === 'custom' && H.custom) H.ai.changes.forEach(([a, b]) => H.custom.sessions.forEach(s => s.ex.forEach(e => { if(norm(e.n) === norm(a)) e.n = b; })));
  save(); closeModal(true); render(); u();
}

/* ========== 3 · GIMNASIO: ajustar la sesión en marcha ========== */
function aiLiveOpen(){
  if(!LIVE) return; const back = () => openLive();
  aiModal('Ajustar la sesión', `<p class="ai-lead">¿Qué pasa hoy?</p><div class="ai-chips">${['Solo tengo 30 minutos', 'Me molesta el hombro', 'La máquina está ocupada', 'He dormido fatal, estoy muy cansado'].map(t => `<button class="chip" data-act="ai-l-chip" data-v="${esc(t)}">${t}</button>`).join('')}</div><textarea class="inp ai-ta" id="ai-l-txt" rows="3" placeholder="Cuéntalo con tus palabras"></textarea>`,
    `<button class="btn" data-act="live-open">Volver a la sesión</button><button class="btn pri" data-act="ai-l-go">${AI_SPARK} Ajustar</button>`);
}
function aiLiveGo(){
  const txt = ($('#ai-l-txt').value || '').trim(); if(!txt){ toast('Cuéntale qué pasa'); return; }
  const cur = LIVE.ex.map(e => `${e.n}: ${e.sets.map(s => `${s.kg || '—'}kg×${s.reps}${s.done ? ' (hecha)' : ''}`).join(', ')}${e.rng ? ' · objetivo ' + e.rng[0] + '-' + e.rng[1] + ' RIR' + e.rir : ''}`).join('\n');
  const ctx = [ctxProfile(), `SESIÓN EN MARCHA «${LIVE.title}» (empezó hace ${Math.round((Date.now() - LIVE.start) / 60000)} min):\n${cur}`, ctxRecovery()].join('\n\n');
  aiGo('Adaptando tu sesión…', () => aiRun('live', ctx, txt, 'ajustar_sesion', {max:2000, spec:aiSpec('gym')}), r => {
    AIW = {live:r};
    aiBody(`<div class="ai-res"><p>${mdLite(r.mensaje)}</p><ul class="ai-ch">${(r.cambios || []).map(c => `<li><b>${cap(c.accion)}</b> ${esc(c.ejercicio || '')}${c.nuevo ? ' → ' + esc(c.nuevo) : ''}${c.series ? ' · ' + c.series + ' series' : ''}${c.reps ? ' · ' + esc(c.reps) : ''}${c.kg ? ' · ' + fmt(c.kg, 1) + ' kg' : ''}<small>${esc(c.motivo || '')}</small></li>`).join('')}</ul></div>`);
    aiFoot(`<button class="btn" data-act="live-open">Volver sin cambios</button><button class="btn pri" data-act="ai-l-apply">${ic('check', 'sm')} Aplicar a la sesión</button>`);
  });
}
function aiLiveApply(){
  const r = AIW && AIW.live; if(!r || !LIVE) return;
  const find = n => LIVE.ex.findIndex(e => norm(e.n) === norm(n || '')) ;
  for(const c of r.cambios || []){
    const i = find(c.ejercicio), e = LIVE.ex[i];
    if(c.accion === 'quitar' && e){ if(!e.sets.some(s => s.done)) LIVE.ex.splice(i, 1); else e.sets = e.sets.filter(s => s.done); }
    else if(c.accion === 'cambiar' && e && c.nuevo){ const done = e.sets.filter(s => s.done); const nx = liveExercise(c.nuevo, Math.max(1, e.sets.length - done.length), pn(c.reps) || (e.rng ? e.rng[0] : 10), e.rest); if(c.kg) nx.sets.forEach(s => s.kg = c.kg); nx.why = c.motivo || ''; if(done.length){ e.sets = done; LIVE.ex.splice(i + 1, 0, nx); } else LIVE.ex[i] = Object.assign(nx, {rng:e.rng, rir:e.rir}); }
    else if(c.accion === 'añadir' && c.nuevo){ const nx = liveExercise(c.nuevo, c.series || 3, pn(c.reps) || 10, 75); if(c.kg) nx.sets.forEach(s => s.kg = c.kg); LIVE.ex.push(nx); }
    else if(c.accion === 'series' && e && c.series){ const done = e.sets.filter(s => s.done).length, want = Math.max(done, c.series); while(e.sets.length > want) e.sets.pop(); while(e.sets.length < want){ const l = e.sets[e.sets.length - 1] || {kg:'', reps:10}; e.sets.push({kg:l.kg, reps:l.reps, s:l.s, done:false}); } }
    else if(c.accion === 'carga' && e && c.kg){ e.sets.forEach(s => { if(!s.done) s.kg = c.kg; }); }
  }
  livePut(); closeModal(true); openLive(); toast(ic('check', 'sm') + ' Sesión ajustada');
}

/* ========== 4 · NUTRICIÓN: revisión semanal por peso y medidas ========== */
function aiNutriOpen(extra){
  aiModal('Revisión nutricional', '', '');
  const who = aiWho(aiSpec('nutri'));
  const ctx = [ctxProfile(), ctxNutrition(), ctxRecovery(), ctxWeek(weekStart(todayISO()))].join('\n\n');
  aiGo('Analizando tu peso, tus medidas y lo que has comido…', () => aiRun('nutri', ctx, 'Haz mi revisión nutricional semanal: ¿ajustamos calorías y comidas según cómo bajan mi peso y mis medidas?' + (typeof extra === 'string' && extra ? '\nIndicaciones del comité de Pulso Lab: ' + extra : ''), 'ajuste_nutricional', {max:2500, spec:aiSpec('nutri')}), r => {
    AIW = {nut:r}; const P = S.profile, nowAdj = +P.kcalAdj || 0, nx = clamp(nowAdj + (+r.kcal_cambio || 0), -500, 500), T0 = targets(todayISO());
    const wk = Array.from({length:7}, (_, i) => addD(todayISO(), i)), avg = (adj) => { const keep = P.kcalAdj; P.kcalAdj = adj; const v = avgOf(wk.map(x => targets(x).kcal)); P.kcalAdj = keep; return v; }, a0 = avg(nowAdj), a1 = avg(nx);
    const floorHit = r.kcal_cambio < 0 && Math.abs((a1 - a0) - (nx - nowAdj)) > 20;
    const C = {mantener:'muted', bajar:'warn', subir:'good'};
    aiBody(`${who}<div class="ai-res"><div class="ai-dec"><span class="${C[r.decision]}">${cap(r.decision)}</span><b>${r.kcal_cambio ? sgn(r.kcal_cambio, 0) + ' kcal/día' : 'sin cambios'}</b><small>Media de los próximos 7 días: ${fk(a0)} → ${fk(a1)} kcal${r.proteina_g_kg ? ' · proteína ' + fmt(r.proteina_g_kg, 1) + ' g/kg' : ''}${floorHit ? '. En los días de entreno no bajo de tu metabolismo basal, así que el recorte se nota sobre todo en los días suaves.' : ''}</small></div>
      <div class="ai-kv">${r.ritmo_real ? `<div><span>Ritmo real</span><p>${esc(r.ritmo_real)}</p></div>` : ''}${r.adherencia ? `<div><span>Adherencia</span><p>${esc(r.adherencia)}</p></div>` : ''}${r.medidas ? `<div><span>Medidas</span><p>${esc(r.medidas)}</p></div>` : ''}</div>
      <p>${mdLite(r.motivo)}</p>${(r.en_las_comidas || []).length ? `<div class="sub-h">En tus comidas</div><ul class="hy-notes">${r.en_las_comidas.map(x => `<li>${mdLite(x)}</li>`).join('')}</ul>` : ''}
      <p class="muted" style="font-size:12.5px">Próxima revisión: en ${r.revisar_en_dias || 7} días.</p></div>`);
    aiFoot(`<button class="btn" data-act="close-modal">Cerrar</button>${r.decision !== 'mantener' || r.proteina_g_kg ? `<button class="btn pri" data-act="ai-n-apply">${ic('check', 'sm')} Aplicar${r.rehacer_menu ? ' y rehacer el menú' : ''}</button>` : `<button class="btn pri" data-act="ai-n-apply">${ic('check', 'sm')} Anotar revisión</button>`}`);
  });
}
function aiNutriApply(){
  const r = AIW && AIW.nut; if(!r) return; const P = S.profile, u = snapshotUndo('Revisión nutricional aplicada'), prev = +P.kcalAdj || 0;
  P.kcalAdj = clamp(prev + (+r.kcal_cambio || 0), -500, 500); if(r.kcal_cambio){ P.kcalAdjWhy = 'revisión IA del ' + shortDate(todayISO()); P.kcalAdjDate = todayISO(); }
  if(r.proteina_g_kg && r.proteina_g_kg >= 1.2 && r.proteina_g_kg <= 2.6) P.protKg = r.proteina_g_kg;
  (P.aiNut ||= []).push({date:todayISO(), decision:r.decision, delta:+r.kcal_cambio || 0, msg:r.motivo, next:addD(todayISO(), r.revisar_en_dias || 7)}); P.aiNut = P.aiNut.slice(-20);
  save(); closeModal(true); render(); u();
  if(r.rehacer_menu) setTimeout(() => aiMenuOpen(weekStart(addD(todayISO(), new Date().getDay() >= 5 || new Date().getDay() === 0 ? 7 : 0)), 'Rehaz el menú con mis nuevas calorías.'), 250);
}

/* ========== 5 · NUTRICIÓN: menú de la semana ========== */
// Guardia del menú: lo que propone la IA se comprueba contra lo que no come antes de enseñarlo
const AI_CATW = {pescado:['pes', 'mar'], pescados:['pes', 'mar'], marisco:['mar'], mariscos:['mar'], legumbre:['leg'], legumbres:['leg'], embutido:['emb'], embutidos:['emb']};
const AI_COOKED = /cocid|hervid|vapor|pure|crema de|menestra/;   // verdura cocida, cremas y purés
function aiMenuFood(it){ return (it.id && FOOD_MAP.get(it.id)) || resolveFood(it.food); }
function aiMenuWhy(f, d, kw){
  const P = S.profile, TS = tasteCtx(), b = f.prep ? f.base : f.id, s = norm(f.n + ' ' + (f.v || ''));
  if((P.dislikes || []).includes(b)) return 'no te gusta';
  if(TS.no.has(b)) return 'no encaja con cómo comes';
  if(mnNoHave(d).has(b)) return 'no lo tienes esta semana';
  for(const k of kw){ if((AI_CATW[k] || []).includes(f.cat)) return 'pediste que no hubiera ' + k;
    if(/^(verduras?|hortalizas?) (cocid|hervid|blanda|al vapor)/.test(k) || /^(pures?|cremas?)( de verduras?)?$/.test(k)){ if((f.cat === 'ver' || /^(pure|crema) de/.test(s)) && AI_COOKED.test(s)) return 'pediste que no hubiera ' + k; continue; }
    if(/^(verduras?|frutas?|carnes?|lacteos?|hidratos?)( |$)/.test(k)) continue;   // demasiado amplio para comprobarlo por palabra: lo cumple la IA
    const k1 = k.replace(/e?s$/, ''); if(k1.length >= 3 && new RegExp('(^|[^a-z])' + k1.replace(/[^a-z0-9 ]/g, '')).test(s)) return 'pediste que no hubiera ' + k; }
  return '';
}
function aiMenuBad(r){
  const kw = (r.excluidos || []).map(x => norm(String(x)).trim()).filter(x => x.length >= 3), out = [];
  (r.dias || []).forEach(D => Object.entries(D.comidas || {}).forEach(([m, L]) => (L || []).forEach((it, i) => { const f = aiMenuFood(it); if(!f) return; const why = aiMenuWhy(f, D.fecha, kw); if(why) out.push({D, m, i, it, f, why}); })));
  return out;
}
// lo que aún incumpla tras el segundo intento se cambia aquí por algo parecido que sí come (o se quita)
function aiMenuFix(r){
  const kw = (r.excluidos || []).map(x => norm(String(x)).trim()).filter(x => x.length >= 3), fix = [];
  aiMenuBad(r).forEach(x => {
    const used = new Set((x.D.comidas[x.m] || []).map(o => (aiMenuFood(o) || {}).id)), alt = altFoods(x.f.prep ? FOOD_MAP.get(x.f.base) : x.f, x.m, x.D.fecha, null, 12).find(a => !used.has(a.id) && !aiMenuWhy(a, x.D.fecha, kw));
    fix.push({d:x.D.fecha, m:x.m, from:x.f.n, to:alt ? alt.n : '', why:x.why});
    if(alt){ x.it.id = alt.id; x.it.food = alt.n; delete x.it.g; } else x.it._del = 1;
  });
  (r.dias || []).forEach(D => Object.keys(D.comidas || {}).forEach(m => { D.comidas[m] = (D.comidas[m] || []).filter(o => !o._del); }));
  return fix;
}
async function aiMenuAsk(ctx, ask){
  const run = extra => aiRun('menu', ctx, ask + (extra || ''), 'menu_semana', {max:12000, spec:aiSpec('nutri')});
  let r = await run(), bad = aiMenuBad(r);
  if(bad.length){   // segundo intento diciéndole exactamente qué ha puesto mal
    const L = [...new Set(bad.map(x => `${x.f.n} (${aiDate(x.D.fecha)}, ${(MEALS.find(m => m.id === x.m) || {}).n.toLowerCase()}): ${x.why}`))].slice(0, 30);
    try{ const r2 = await run('\n\nTU PROPUESTA ANTERIOR NO VALE porque incluía esto que el usuario no come:\n- ' + L.join('\n- ') + '\nRehaz el menú completo sin esos alimentos y sin nada más de lo que no le gusta o ha pedido evitar. Vuelve a repasarlo comida por comida antes de entregar.'); if(aiMenuBad(r2).length < bad.length){ r2.retry = bad.length; r = r2; } }catch(e){}
  }
  r.fix = aiMenuFix(r);
  return r;
}
function aiMenuNotes(r){
  const ex = (r.excluidos || []).filter(Boolean), fx = r.fix || [];
  return (ex.length ? `<p class="ai-chk"><b>He entendido que no quieres:</b> ${ex.map(esc).join(', ')}.</p>` : '')
    + (fx.length ? `<p class="ai-chk warn"><b>Corregido antes de enseñártelo:</b> ${(() => { const G = new Map(); fx.forEach(x => { const k = x.from + '|' + x.to + '|' + x.why, g = G.get(k) || {x, n:0}; g.n++; G.set(k, g); }); return [...G.values()].map(({x, n}) => `${esc(x.from)} ${x.to ? '→ ' + esc(x.to) : 'quitado'} <small>(${n > 1 ? n + ' veces' : aiDate(x.d)}, ${x.why})</small>`).join(' · '); })()}</p>` : '');
}
function aiMenuOpen(ws, pre){
  ws = ws || menuWeek();
  aiModal('Menú de la semana con IA', `${aiWho(aiSpec('nutri'))}<p class="ai-lead">Semana del <b>${shortDate(ws)}</b> al <b>${shortDate(addD(ws, 6))}</b>. Elige los alimentos según tus entrenos y tus gustos; Pulso calculará los gramos con tu objetivo de cada día.</p>
    <div class="fld"><label for="ai-m-rules">Lo que siempre debe respetar <small class="ink3">(se guarda para las próximas veces; puedes pegar un texto largo)</small></label>
    <textarea class="inp ai-ta" id="ai-m-rules" rows="5" placeholder="Ej.: nada de brócoli ni coliflor; el pollo, a la plancha o en salsa, nunca cocido; no me repitas el mismo almuerzo más de dos días; los domingos como fuera">${esc(S.profile.aiMenuRules || '')}</textarea></div>
    <div class="fld" style="margin-top:10px"><label for="ai-m-brief">Solo para esta semana</label>
    <textarea class="inp ai-ta" id="ai-m-brief" rows="2" placeholder="Ej.: el miércoles ceno fuera; batch cooking el domingo; esta semana más comida venezolana">${esc(pre || '')}</textarea></div>
    <label class="hy-tp" style="margin-top:10px"><input type="checkbox" id="ai-m-keep" checked><span class="hy-tp-b"><b>Respetar los días que ya tengo hechos</b><small>Solo rellena los días sin menú.</small></span></label>
    <p class="hint" style="margin-top:10px">Antes de enseñarte el menú, Pulso comprueba que no lleve nada de lo que no te gusta: si lo lleva, se lo hace repetir y, si insiste, lo cambia por algo que sí comes.</p>`,
    `<button class="btn" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="ai-m-go" data-ws="${ws}">${AI_SPARK} Preparar menú</button>`);
}
function aiMenuGo(ws){
  const brief = $('#ai-m-brief').value.trim(), rules = $('#ai-m-rules').value.trim().slice(0, 8000), keep = $('#ai-m-keep').checked, days = Array.from({length:7}, (_, i) => addD(ws, i)).filter(d => !keep || !mnItems(d).length);
  if(rules !== (S.profile.aiMenuRules || '')){ S.profile.aiMenuRules = rules; save(); }
  if(!days.length){ toast('Todos los días ya tienen menú: desmarca «Respetar…» para rehacerlos'); return; }
  const tgt = days.map(d => { const T = targets(d), W = workoutsOn(d).concat(planOn(d)).filter(w => w.sport !== 'fue' || true); return `${d} (${aiDate(d)}): día ${DAYTYPES[T.type].toLowerCase()} · ${fk(T.kcal)} kcal, P ${fk(T.p)}, HC ${fk(T.c)}, G ${fk(T.fat)} · entreno: ${W.length ? W.map(w => (SPORTS[w.sport] || SPORTS.otr).n + ' ' + fmtMin(w.min || planMinOf(w)) + ' «' + (w.title || '') + '»').join(' + ') : 'descanso'}${typeof mealSkip === 'function' && mealSkip(d).size ? ' · NO hace (déjalas vacías): ' + [...mealSkip(d)].map(m => (MEALS.find(x => x.id === m) || {}).n).join(', ') : ''}`; }).join('\n');
  const ctx = [ctxProfile(), 'DÍAS A PLANIFICAR:\n' + tgt, ctxFoods()].join('\n\n');
  const ask = 'Prepara el menú de estos días.' + (rules || brief ? '\n\nLO QUE PIDE EL USUARIO (cúmplelo al pie de la letra; manda sobre la estructura general y sobre los macros):' + (rules ? '\n- Siempre: ' + rules : '') + (brief ? '\n- Para esta semana: ' + brief : '') : '')
    + '\n\nRecuerda: nada de lo que no le gusta, en ninguna forma. Repásalo comida por comida antes de entregar.';
  aiGo('Preparando tu menú y comprobando que respeta lo que no comes…', () => aiMenuAsk(ctx, ask), r => {
    AIW = {menu:r};
    const name = it => { const f = aiMenuFood(it); return f ? `<span class="ai-fe" aria-hidden="true">${foodE(f)}</span> ` + esc(f.n) + (it.g ? ` <small>${fk(it.g)} ${gu(f)}</small>` : '') : `<span class="warn">${esc(it.food)}?</span>`; };
    aiBody(`<div class="ai-res">${aiMenuNotes(r)}${(r.notas || []).length ? `<ul class="hy-notes" style="margin-top:0">${r.notas.map(n => `<li>${mdLite(n)}</li>`).join('')}</ul>` : ''}${r.batch ? `<p><b>Batch cooking:</b> ${esc(r.batch)}</p>` : ''}
      <div class="tbl-wrap" style="max-height:none"><table class="tbl ai-mt"><thead><tr><th>Día</th>${MEALS.map(m => `<th>${m.n}</th>`).join('')}</tr></thead><tbody>${(r.dias || []).map(d => `<tr><td><b>${aiDate(d.fecha)}</b></td>${MEALS.map(m => `<td>${((d.comidas || {})[m.id] || []).map(name).join('<br>')}</td>`).join('')}</tr>`).join('')}</tbody></table></div></div>`);
    aiFoot(`<button class="btn" data-act="close-modal">Descartar</button><button class="btn pri" data-act="ai-m-apply">${ic('check', 'sm')} Poner en mi menú</button>`);
  });
}
function aiMenuApply(){
  const r = AIW && AIW.menu; if(!r) return; const u = snapshotUndo('Menú de la IA puesto');
  const o = {source:'pulso-menu', days:Object.fromEntries((r.dias || []).map(d => [d.fecha, {meals:Object.fromEntries(Object.entries(d.comidas || {}).filter(([k]) => typeof mealSkip !== 'function' || !mealSkip(d.fecha).has(k)).map(([k, L]) => [k, (L || []).map(it => ({id:it.id, food:it.food, g:it.g}))]))}]))};
  const lines = importMenu(o); save(); closeModal(true); location.hash = '#dieta'; render(); u();
  const miss = lines.find(l => /bad/.test(l)); if(miss) setTimeout(() => toast(miss.replace(/<[^>]+>/g, '').slice(0, 160)), 400);
}

/* ========== 5b · CARRERA y NATACIÓN: plan por semanas ========== */
const AI_DN = ['lun', 'mar', 'mie', 'jue', 'vie', 'sab', 'dom'], AI_DNL = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'];
function ctxSport(sp){
  const from = addD(todayISO(), -56), L = S.workouts.filter(w => w.sport === sp && w.date >= from).sort((a, b) => a.date < b.date ? -1 : 1).slice(-24);
  const T = S.profile.thr || {}, z = sp === 'car' ? (T.runPace ? ` · ritmo umbral ${mmss(T.runPace)} /km` : '') + (T.runLthr ? ` · FC umbral ${T.runLthr}` : '') : (T.css ? ` · CSS ${mmss(T.css)} /100 m` : '');
  return `HISTORIAL DE ${sp === 'car' ? 'CARRERA' : 'NATACIÓN'} (8 semanas)${z}\n` + (L.map(w => `${aiDate(w.date)}: ${fmtMin(w.min)}${w.km ? ' · ' + (sp === 'nat' ? fk(w.km * 1000) + ' m' : fmt(w.km, 1) + ' km') : ''}${secKm(w) ? ' · ' + (sp === 'nat' ? mmss(secKm(w) / 10) + ' /100 m' : mmss(secKm(w)) + ' /km') : ''}${w.hr ? ' · FC ' + w.hr : ''}${w.rpe ? ' · RPE ' + w.rpe : ''}${w.title ? ' «' + w.title + '»' : ''}`).join('\n') || 'Sin sesiones registradas: trátalo como principiante salvo que «Sobre mí» diga otra cosa.');
}
function aiCardioOpen(sp){
  const P = S.profile, k = sp === 'car' ? 'run' : 'swim', nm = sp === 'car' ? 'carrera' : 'natación', B = (P.aiCardio || {})[sp] || {};
  aiModal(`Plan de ${nm} con IA`, `${aiWho(k)}<p class="ai-lead">Cuéntale tu nivel y lo que buscas. Verá tus sesiones de ${nm}, tu gimnasio, tu recuperación${aiCare() ? ' y tu salud' : ''}. Las sesiones irán a tu calendario.</p>
    <textarea class="inp ai-ta" id="ai-cd-brief" rows="4" placeholder="${sp === 'car' ? 'Ej.: Nunca he corrido / ahora troto 15 min seguidos; puedo martes, jueves y sábado por la mañana; quiero bajar peso; a veces me molesta la rodilla derecha.' : 'Ej.: Nado 200 m seguidos a braza y quiero aprender crol; puedo lunes y miércoles 45 min; piscina de 25 m.'}">${esc(B.brief || '')}</textarea>
    <div class="ai-row"><span>Días por semana</span><select class="inp sm" id="ai-cd-days">${[2, 3, 4, 5].map(n => `<option ${n === (B.days || 3) ? 'selected' : ''}>${n}</option>`).join('')}</select><span>Minutos</span><select class="inp sm" id="ai-cd-min">${[20, 30, 40, 45, 60].map(n => `<option ${n === (B.min || (sp === 'car' ? 30 : 40)) ? 'selected' : ''}>${n}</option>`).join('')}</select><span>Semanas</span><select class="inp sm" id="ai-cd-wk">${[2, 4, 6].map(n => `<option ${n === (B.wk || 4) ? 'selected' : ''}>${n}</option>`).join('')}</select><span>Empieza</span><select class="inp sm" id="ai-cd-start"><option value="0">esta semana</option><option value="1" ${new Date().getDay() >= 5 || new Date().getDay() === 0 ? 'selected' : ''}>la semana que viene</option></select></div>`,
    `<button class="btn" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="ai-cd-go" data-sp="${sp}">${AI_SPARK} Diseñar plan</button>`);
}
function aiCardioGo(sp){
  const brief = $('#ai-cd-brief').value.trim(), days = +$('#ai-cd-days').value, min = +$('#ai-cd-min').value, wk = +$('#ai-cd-wk').value, start = +$('#ai-cd-start').value;
  const P = S.profile; (P.aiCardio ||= {})[sp] = {brief, days, min, wk}; save();
  const ws = addD(weekStart(todayISO()), 7 * start), k = sp === 'car' ? 'run' : 'swim', t = todayISO();
  const ctx = [ctxProfile(), ctxSport(sp), ctxWeek(ws), ctxGym(), ctxRecovery()].join('\n\n');
  const ask = `Diseña mi plan de ${sp === 'car' ? 'carrera' : 'natación'} para ${wk} semanas a partir del lunes ${aiDate(ws)}. ${days} días por semana, unos ${min} minutos por sesión.${start === 0 ? ` Esta semana solo quedan días desde el ${AI_DNL[(new Date().getDay() + 6) % 7]}.` : ''}${brief ? '\nLo que quiero: ' + brief : ''}`;
  aiGo(`Tu ${SPECS[k].n.toLowerCase()} está diseñando el plan…`, () => aiRun('cardio', ctx, ask, 'plan_cardio', {max:9000, spec:k}), r => {
    AIW = {cardio:r, sp, ws};
    aiBody(aiCardioPreview(r, sp, ws)); aiFoot(`<button class="btn" data-act="close-modal">Descartar</button><button class="btn" data-act="ai-cd-open" data-sp="${sp}">Cambiar lo que pedí</button><button class="btn pri" data-act="ai-cd-apply">${ic('check', 'sm')} Poner en mi calendario</button>`);
  });
}
function aiCardioDates(r, ws){ const t = todayISO(), out = []; (r.semanas || []).forEach((w, i) => (w.sesiones || []).forEach(s => { const j = AI_DN.indexOf(norm(s.dia).slice(0, 3)); if(j < 0) return; const d = addD(ws, 7 * ((+w.semana || i + 1) - 1) + j); if(d >= t) out.push({d, s}); })); return out; }
function aiCardioPreview(r, sp, ws){
  const fmtD = s => sp === 'nat' && s.km ? fk(s.km * 1000) + ' m' : s.km ? fmt(s.km, 1) + ' km' : '';
  return `${aiWho(sp === 'car' ? 'run' : 'swim')}<div class="ai-res"><h3>${esc(r.nombre || 'Plan')}</h3><p>${mdLite(r.por_que)}</p>
    ${(r.semanas || []).map((w, i) => `<div class="ai-ses"><div class="ai-ses-h"><b>Semana ${w.semana || i + 1}</b><span class="muted">${shortDate(addD(ws, 7 * ((+w.semana || i + 1) - 1)))}${w.enfoque ? ' · ' + esc(w.enfoque) : ''}</span></div><table class="tbl hy-t"><thead><tr><th style="width:110px">Día</th><th>Sesión</th><th class="num" style="width:90px">Duración</th></tr></thead><tbody>${(w.sesiones || []).map(s => { const j = AI_DN.indexOf(norm(s.dia).slice(0, 3)), d = j >= 0 ? addD(ws, 7 * ((+w.semana || i + 1) - 1) + j) : null; return `<tr${d && d < todayISO() ? ' class="muted"' : ''}><td>${j >= 0 ? cap(AI_DNL[j]) + ' ' + pISO(d).getDate() : esc(s.dia)}</td><td><b>${esc(s.titulo)}</b><small>${esc(s.desc || '')}</small></td><td class="num">${fmtMin(+s.min || 0)}${fmtD(s) ? '<br><small>' + fmtD(s) + '</small>' : ''}</td></tr>`; }).join('')}</tbody></table></div>`).join('')}
    ${(r.avisos || []).length ? `<ul class="hy-notes">${r.avisos.map(n => `<li>${mdLite(n)}</li>`).join('')}</ul>` : ''}
    <p class="muted" style="font-size:12.5px">Los días que ya han pasado no se ponen. Si ya tenías un plan de la IA para estas fechas, se sustituye; lo de TrainingPeaks no se toca.</p></div>`;
}
function aiCardioApply(){
  const W = AIW; if(!W || !W.cardio) return; const L = aiCardioDates(W.cardio, W.ws); if(!L.length){ toast('No quedan días por poner en esas semanas'); return; }
  const u = snapshotUndo('Plan de la IA puesto'), lo = L.reduce((a, x) => x.d < a ? x.d : a, L[0].d), hi = addD(W.ws, 7 * Math.max(1, (W.cardio.semanas || []).length) - 1);
  S.plan = S.plan.filter(p => !(p.src === 'ai' && p.sport === W.sp && p.date >= lo && p.date <= hi));
  L.forEach((x, i) => S.plan.push({src:'ai', id:'aip_' + W.sp + '_' + x.d + '_' + i, date:x.d, sport:W.sp, title:x.s.titulo || '', desc:x.s.desc || '', coach:'Pulso IA', min:Math.round(+x.s.min || 0), km: x.s.km ? +x.s.km : ''}));
  save(); closeModal(true); render(); u(); toast(ic('check', 'sm') + ` ${L.length} sesiones puestas en tu calendario`);
}

/* ========== 6 · NUTRICIÓN: registrar con foto o texto ========== */
function aiLogOpen(d){
  d = d || CUR || todayISO(); const h = new Date().getHours(), mDef = h < 10 ? 'des' : h < 12.5 ? 'mm' : h < 16 ? 'alm' : h < 19.5 ? 'mer' : 'cen';
  AIW = {img:null, d};
  aiModal('Registrar comida con IA', `<div class="ai-log"><label class="ai-photo" id="ai-ph"><input type="file" accept="image/*" capture="environment" data-ch="ai-photo" hidden><span>${ic('scan')} Hacer o elegir una foto</span></label>
    <textarea class="inp ai-ta" id="ai-f-txt" rows="3" placeholder="O escríbelo: «arepa con pollo mechado y aguacate, un plátano y un café con leche»"></textarea>
    <div class="ai-row"><span>Comida</span><select class="inp sm" id="ai-f-meal">${MEALS.map(m => `<option value="${m.id}" ${m.id === mDef ? 'selected' : ''}>${m.n}</option>`).join('')}</select><span>Día</span><input class="inp sm" type="date" id="ai-f-d" value="${d}"></div></div>`,
    `<button class="btn" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="ai-f-go">${AI_SPARK} Analizar</button>`);
}
async function aiPhoto(el){
  const f = el.files && el.files[0]; if(!f) return;
  const img = await new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ko; i.src = URL.createObjectURL(f); });
  const k = Math.min(1, 1100 / Math.max(img.width, img.height)), c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  const url = c.toDataURL('image/jpeg', 0.82); AIW.img = url.split(',')[1];
  const ph = $('#ai-ph'); if(ph) ph.innerHTML = `<img src="${url}" alt="Foto de la comida"><span class="muted">Toca para cambiarla</span><input type="file" accept="image/*" capture="environment" data-ch="ai-photo" hidden>`;
}
function aiLogGo(){
  const txt = ($('#ai-f-txt').value || '').trim(), meal = $('#ai-f-meal').value, d = $('#ai-f-d').value || todayISO();
  if(!txt && !AIW.img){ toast('Haz una foto o escribe lo que has comido'); return; }
  const img = AIW.img; AIW.d = d; AIW.meal = meal;
  aiGo('Identificando los alimentos…', () => aiRun('log', ctxFoods(), `Registra esta comida (${(MEALS.find(m => m.id === meal) || {}).n}).${txt ? ' Descripción: ' + txt : ' Mira la foto.'}`, 'registrar_comida', {max:1800, images: img ? [img] : []}), r => {
    const rows = (r.items || []).map(it => ({f: (it.id && FOOD_MAP.get(it.id)) || resolveFood(it.food), it}));
    AIW = Object.assign(AIW, {log:r, rows});
    const tot = sumItems(rows.filter(x => x.f).map(x => ({f:x.f.id, g:x.it.g})));
    aiBody(`<div class="ai-res">${r.nota ? `<p>${mdLite(r.nota)}</p>` : ''}<table class="tbl hy-t"><thead><tr><th>Alimento</th><th class="num">Gramos</th><th class="num">kcal</th></tr></thead><tbody>${rows.map((x, i) => `<tr><td>${x.f ? `<b>${esc(x.f.n)}</b>${x.f.v ? ` <small style="display:inline">${esc(x.f.v)}</small>` : ''}` : `<span class="warn">${esc(x.it.food)} · no está en tu base</span>`}${x.it.confianza === 'baja' ? ' <span class="hy-L lite">a ojo</span>' : ''}</td><td class="num"><input class="inp sm ai-g" type="number" min="0" value="${Math.round(x.it.g)}" data-in="ai-g" data-i="${i}"></td><td class="num" id="ai-k-${i}">${x.f ? fk(x.f.kcal * x.it.g / 100) : '—'}</td></tr>`).join('')}</tbody></table>
      <p class="muted" style="font-size:13px" id="ai-tot">Total: <b>${fk(tot.kcal)} kcal</b> · P ${fk(tot.p)} · HC ${fk(tot.c)} · G ${fk(tot.fat)}</p></div>`);
    aiFoot(`<button class="btn" data-act="close-modal">Descartar</button><button class="btn pri" data-act="ai-f-apply">${ic('check', 'sm')} Añadir al diario</button>`);
  });
}
function aiLogApply(){
  const W = AIW; if(!W || !W.rows) return; const ok = W.rows.filter(x => x.f && x.it.g > 0); if(!ok.length){ toast('Nada que añadir'); return; }
  const u = snapshotUndo('Comida registrada'), day = S.days[W.d] ||= {items:[]};
  ok.forEach(x => day.items.push({id:uid('i'), m:W.meal, f:x.f.id, g:Math.round(x.it.g)})); CUR = W.d;
  save(); closeModal(true); location.hash = '#dieta'; render(); u();
}

/* ========== 7 · NUTRICIÓN: cuadrar el día ========== */
function aiDayOpen(d){
  d = d || CUR || todayISO();
  aiModal('Cuadrar el día', `<p class="ai-lead">¿Qué ha pasado hoy? Rehará solo las comidas que te quedan.</p><textarea class="inp ai-ta" id="ai-d-txt" rows="3" placeholder="Ej.: He almorzado fuera: hamburguesa con patatas y una cerveza sin alcohol. Esta tarde tengo rodillo de 1 h."></textarea>`,
    `<button class="btn" data-act="close-modal">Cancelar</button><button class="btn pri" data-act="ai-d-go" data-d="${d}">${AI_SPARK} Cuadrar</button>`);
}
function aiDayGo(d){
  const txt = ($('#ai-d-txt').value || '').trim(), T = targets(d), it = dayItems(d), s = sumItems(it), h = new Date().getHours();
  const ctx = [ctxProfile(), `DÍA ${d} (${aiDate(d)}), hora actual ${h}:${String(new Date().getMinutes()).padStart(2, '0')}. Objetivo ${fk(T.kcal)} kcal · P ${fk(T.p)} · HC ${fk(T.c)} · G ${fk(T.fat)}. Lleva ${fk(s.kcal)} kcal · P ${fk(s.p)} · HC ${fk(s.c)} · G ${fk(s.fat)}.\nRegistrado: ${it.map(i => `${i.m}: ${FOOD_MAP.get(i.f) ? FOOD_MAP.get(i.f).n : i.f} ${fk(i.g)} g`).join('; ') || 'nada'}\nMenú previsto: ${mnItems(d).map(i => `${i.m}: ${FOOD_MAP.get(i.f) ? FOOD_MAP.get(i.f).n : i.f}`).join('; ') || 'sin menú'}\nEntreno de hoy: ${workoutsOn(d).concat(planOn(d)).map(w => (SPORTS[w.sport] || SPORTS.otr).n + ' ' + fmtMin(w.min || planMinOf(w)) + (w.planMin != null || w.src ? '' : ' (pendiente)')).join(' + ') || 'ninguno'}`, ctxFoods()].join('\n\n');
  aiGo('Cuadrando tu día…', () => aiRun('day', ctx, txt || 'Cuadra lo que me queda de hoy.', 'ajustar_dia', {max:2500, spec:aiSpec('nutri')}), r => {
    AIW = {day:r, d};
    const nm = it => { const f = (it.id && FOOD_MAP.get(it.id)) || resolveFood(it.food); return f ? esc(f.n) + (it.g ? ` ${fk(it.g)} g` : '') : `<span class="warn">${esc(it.food)}?</span>`; };
    aiBody(`<div class="ai-res"><p>${mdLite(r.mensaje)}</p>${(r.comido || []).length ? `<div class="sub-h">Lo que apunto como comido</div><ul class="ai-ch">${r.comido.map(c => `<li><b>${(MEALS.find(m => m.id === c.comida) || {}).n || c.comida}</b> · ${nm(c)}</li>`).join('')}</ul>` : ''}
      ${r.resto && Object.keys(r.resto).length ? `<div class="sub-h">Lo que te queda</div><ul class="ai-ch">${Object.entries(r.resto).filter(([, L]) => L && L.length).map(([k, L]) => `<li><b>${(MEALS.find(m => m.id === k) || {}).n || k}</b> · ${L.map(nm).join(', ')}</li>`).join('')}</ul><p class="muted" style="font-size:12.5px">Pulso calculará los gramos de lo que no lleva cantidad.</p>` : ''}</div>`);
    aiFoot(`<button class="btn" data-act="close-modal">Descartar</button><button class="btn pri" data-act="ai-d-apply">${ic('check', 'sm')} Aplicar</button>`);
  });
}
function aiDayApply(){
  const W = AIW; if(!W || !W.day) return; const r = W.day, d = W.d, u = snapshotUndo('Día cuadrado');
  const day = S.days[d] ||= {items:[]};
  (r.comido || []).forEach(c => { const f = (c.id && FOOD_MAP.get(c.id)) || resolveFood(c.food); if(f && c.g > 0) day.items.push({id:uid('i'), m:MEAL_KEYS[c.comida] || c.comida, f:f.id, g:Math.round(c.g)}); });
  const keys = Object.keys(r.resto || {}).filter(k => Array.isArray(r.resto[k]) && r.resto[k].length);
  if(keys.length){ const M = S.menu[d] ||= {items:[]}; M.items = M.items.filter(i => !keys.includes(i.m)); keys.forEach(k => r.resto[k].forEach(it => { const f = (it.id && FOOD_MAP.get(it.id)) || resolveFood(it.food); if(f) M.items.push({id:uid('n'), m:k, f:f.id, g: it.g > 0 ? r1(it.g) : null, lock: it.g > 0}); })); }
  save(); closeModal(true); render(); u();
}

/* ========== 8 · CHAT con tu entrenador ========== */
let AIC = [], AIC_SYS = null;   // conversación de esta sesión y su contexto (fijo durante la conversación, para aprovechar la caché)
function aiChatOpen(){
  const hist = AIC.filter(m => m.ui).map(m => m.ui).join('');
  openModal(`<div class="ai-chat"><div class="ai-msgs" id="ai-msgs">${hist || `<div class="ai-hello"><p>Pregúntame lo que quieras sobre tu entreno, tu gimnasio, tu comida o tu recuperación. Veo tus datos de Pulso.</p><div class="ai-chips">${['¿Qué hago hoy en el gimnasio?', '¿Cómo voy de peso y medidas?', 'Ajusta mis calorías', 'Revisa mi semana de gimnasio', 'Prepárame el menú de la semana que viene'].map(t => `<button class="chip" data-act="ai-c-chip" data-v="${esc(t)}">${t}</button>`).join('')}</div></div>`}</div>
    <div class="ai-in"><textarea class="inp" id="ai-c-txt" rows="1" placeholder="Escribe a tu entrenador…" data-in="ai-c-grow"></textarea><button class="btn pri" data-act="ai-c-send" aria-label="Enviar">${ic('up')}</button></div></div>`,
    {title: AI_SPARK + ' Tu entrenador IA', cls:'lg ai-m ai-cm', foot: AIC.length ? '<button class="btn sm" data-act="ai-c-new">Nueva conversación</button>' : ''});
  const m = $('#ai-msgs'); if(m) m.scrollTop = m.scrollHeight; setTimeout(() => { const t = $('#ai-c-txt'); if(t) t.focus(); }, 50);
}
async function aiChatSend(text){
  text = (text || '').trim(); if(!text) return; if(!aiOn()){ aiChatAdd(aiErr({message:'Para hablar con tu entrenador pega tu clave de la API en Ajustes → Pulso IA.', code:'nokey'})); return; }
  const t = $('#ai-c-txt'); if(t) t.value = '';
  const hello = MODAL && MODAL.el.querySelector('.ai-hello'); if(hello) hello.remove();
  const pend = AIC.filter(m => m.role === 'assistant').slice(-1)[0], toolRes = pend && pend.content.filter(b => b.type === 'tool_use').map(b => ({type:'tool_result', tool_use_id:b.id, content: AI_DONE.has(b.id) ? 'El usuario lo aplicó en Pulso.' : 'El usuario no lo ha aplicado (todavía).'})) || [];
  const ui = `<div class="ai-u">${esc(text)}</div>`; AIC.push({role:'user', content: toolRes.concat([{type:'text', text}]), ui}); aiChatAdd(ui);
  aiChatAdd(`<div class="ai-a ai-wait">${aiLoading('')}</div>`);
  const cardio = ['car', 'nat'].filter(aiCardioOn), sys0 = [SK.base, SK.chat, `Especialistas de este perfil: gimnasio → ${SPECS[aiSpec('gym')].n}; nutrición → ${SPECS[aiSpec('nutri')].n}${cardio.map(sp => '; ' + (sp === 'car' ? 'carrera → ' + SPECS.run.n : 'natación → ' + SPECS.swim.n)).join('')}. Skills disponibles (aplica la del especialista que toque):`,
    SK.gym, SK[aiSpec('gym')], SK.gymReview, SK.nutri, SK[aiSpec('nutri')], S.profile.picky ? SK.picky : '', skMenu(), SK.log, SK.day].filter(Boolean).concat(cardio.length ? [SK.cardio].concat(cardio.map(sp => SK[sp === 'car' ? 'run' : 'swim'])) : []);
  const system = AIC_SYS || (AIC_SYS = sys0.concat(['CONTEXTO (hoy es ' + aiDate(todayISO()) + '):\n' + [ctxProfile(), ctxWeek(weekStart(todayISO())), ctxGym(), ctxRecovery(), ctxNutrition()].concat(cardio.map(ctxSport)).join('\n\n')]).join('\n\n').replace('{EXS}', Object.keys(HX).join(', ')));
  try{
    const j = await aiCall({system, messages: AIC.map(m => ({role:m.role, content:m.content})), tools: Object.values(TOOLS).filter(T => T.name !== 'plan_cardio' || ['car', 'nat'].some(aiCardioOn)), max:12000, cache:true, effort:'medium'});
    const w = MODAL && MODAL.el.querySelector('.ai-wait'); if(w) w.remove();
    const html = (j.content || []).map(b => b.type === 'text' ? `<div class="ai-a">${mdLite(b.text)}</div>` : b.type === 'tool_use' ? aiToolCard(b) : '').join('');
    AIC.push({role:'assistant', content:j.content, ui:html}); aiChatAdd(html);
    const f = MODAL && MODAL.el.querySelector('.modal-f'); if(f && !f.innerHTML.trim()) f.innerHTML = '<button class="btn sm" data-act="ai-c-new">Nueva conversación</button>';
  }catch(e){ const w = MODAL && MODAL.el.querySelector('.ai-wait'); if(w) w.remove(); AIC.pop(); aiChatAdd(aiErr(e)); }
}
function aiChatAdd(html){ const m = $('#ai-msgs'); if(!m) return; m.insertAdjacentHTML('beforeend', html); m.scrollTop = m.scrollHeight; }
const AI_DONE = new Set(), AI_TU = new Map();
const AI_TOOL_N = {plan_cardio:'Plan de cardio', programa_gimnasio:'Programa de gimnasio', revision_gimnasio:'Revisión del gimnasio', ajustar_sesion:'Ajuste de la sesión', ajuste_nutricional:'Ajuste de calorías', menu_semana:'Menú', registrar_comida:'Registro de comida', ajustar_dia:'Cuadrar el día'};
function aiToolCard(b){
  AI_TU.set(b.id, b);
  return `<div class="ai-tool"><div>${AI_SPARK}<b>${AI_TOOL_N[b.name] || b.name}</b><span class="muted">propuesta lista</span></div><button class="btn sm pri" data-act="ai-c-tool" data-id="${b.id}">Ver y aplicar</button></div>`;
}
function aiToolOpen(id){
  const b = AI_TU.get(id); if(!b) return; const r = aiFix(b.input, (TOOLS[b.name] || {}).input_schema), back = '<button class="btn" data-act="ai-chat">Volver al chat</button>';
  const done = () => AI_DONE.add(id);
  if(b.name === 'programa_gimnasio'){ const H = hyH() || hyDef(); AIW = {prog:r, tp: r.ajustar_trainingpeaks ?? H.tp, days:(r.sesiones || []).length, len:H.len || 60, focus: r.foco || H.focus, onApply:done}; aiModal('Programa de gimnasio', aiGymPreview(r), back + `<button class="btn pri" data-act="ai-g-apply">${ic('check', 'sm')} Aplicar programa</button>`); }
  else if(b.name === 'revision_gimnasio'){ AIW = {rev:r, onApply:done}; aiModal('Revisión del gimnasio', `<div class="ai-res"><p>${mdLite(r.resumen)}</p><ul class="ai-ch">${(r.decisiones || []).map(x => `<li><b>${esc(x.ejercicio)}</b> · ${esc(x.decision)}${x.kg != null ? ' · ' + fmt(x.kg, 1) + ' kg' : ''}<small>${esc(x.motivo || '')}</small></li>`).join('')}</ul></div>`, back + `<button class="btn pri" data-act="ai-r-apply">${ic('check', 'sm')} Poner estas cargas</button>`); }
  else if(b.name === 'ajuste_nutricional'){ AIW = {nut:r, onApply:done}; aiModal('Ajuste de calorías', `<div class="ai-res"><div class="ai-dec"><span>${cap(r.decision)}</span><b>${r.kcal_cambio ? sgn(r.kcal_cambio, 0) + ' kcal/día' : 'sin cambios'}</b></div><p>${mdLite(r.motivo)}</p>${(r.en_las_comidas || []).length ? `<ul class="hy-notes">${r.en_las_comidas.map(x => `<li>${mdLite(x)}</li>`).join('')}</ul>` : ''}</div>`, back + `<button class="btn pri" data-act="ai-n-apply">${ic('check', 'sm')} Aplicar</button>`); }
  else if(b.name === 'menu_semana'){ r.fix = aiMenuFix(r); AIW = {menu:r, onApply:done}; aiModal('Menú', `<div class="ai-res">${aiMenuNotes(r)}${(r.dias || []).map(d => `<p><b>${aiDate(d.fecha)}</b>: ${MEALS.map(m => ((d.comidas || {})[m.id] || []).length ? m.n.toLowerCase() + ' ' + d.comidas[m.id].map(x => esc((aiMenuFood(x) || {}).n || x.food)).join(', ') : '').filter(Boolean).join(' · ')}</p>`).join('')}</div>`, back + `<button class="btn pri" data-act="ai-m-apply">${ic('check', 'sm')} Poner en mi menú</button>`); }
  else if(b.name === 'registrar_comida'){ const rows = (r.items || []).map(it => ({f:(it.id && FOOD_MAP.get(it.id)) || resolveFood(it.food), it})); AIW = {rows, d:todayISO(), meal: r.comida || 'alm', onApply:done}; aiModal('Registro de comida', `<div class="ai-res"><ul class="ai-ch">${rows.map(x => `<li>${x.f ? esc(x.f.n) : `<span class="warn">${esc(x.it.food)}?</span>`} · ${fk(x.it.g)} g</li>`).join('')}</ul></div>`, back + `<button class="btn pri" data-act="ai-f-apply">${ic('check', 'sm')} Añadir al diario</button>`); }
  else if(b.name === 'ajustar_dia'){ AIW = {day:r, d: r.fecha || todayISO(), onApply:done}; aiModal('Cuadrar el día', `<div class="ai-res"><p>${mdLite(r.mensaje)}</p></div>`, back + `<button class="btn pri" data-act="ai-d-apply">${ic('check', 'sm')} Aplicar</button>`); }
  else if(b.name === 'plan_cardio'){ const sp = /nata|piscina|nado|crol|braza/i.test(JSON.stringify(r)) && aiCardioOn('nat') ? 'nat' : 'car', ws = addD(weekStart(todayISO()), new Date().getDay() >= 5 || new Date().getDay() === 0 ? 7 : 0); AIW = {cardio:r, sp, ws, onApply:done}; aiModal('Plan de ' + (sp === 'car' ? 'carrera' : 'natación'), aiCardioPreview(r, sp, ws), back + `<button class="btn pri" data-act="ai-cd-apply">${ic('check', 'sm')} Poner en mi calendario</button>`); }
  else if(b.name === 'ajustar_sesion'){ if(!LIVE){ toast('Abre la sesión en marcha para aplicarlo'); return; } AIW = {live:r, onApply:done}; aiModal('Ajuste de la sesión', `<div class="ai-res"><p>${mdLite(r.mensaje)}</p></div>`, back + `<button class="btn pri" data-act="ai-l-apply">${ic('check', 'sm')} Aplicar</button>`); }
}
const aiDoneWrap = fn => () => { const cb = AIW && AIW.onApply; fn(); if(cb) cb(); };

/* ========== Ajustes ========== */
function aiSettingsCard(){
  const c = aiCfg(), mo = todayISO().slice(0, 7), U = (c.usage || {})[mo] || {in:0, out:0, n:0};
  return `<div class="card sec ai-set"><h2><span class="h2l">${AI_SPARK} Pulso IA ${info('La IA usa la API de Claude (Anthropic) con tu propia clave. La clave se guarda solo en este dispositivo: no se sincroniza con GitHub ni va en las copias. Cada consulta envía a Anthropic los datos de Pulso que necesita esa función.')}</span><span class="h2r">${c.key ? '<span class="good">' + ic('check', 'sm') + ' Conectada</span>' : '<span class="warn">Sin clave</span>'}</span></h2>
    <div class="fgrid"><div class="fld"><label for="ai-key">Clave de la API de Anthropic</label><input class="inp" id="ai-key" type="password" autocomplete="off" spellcheck="false" placeholder="${c.key ? 'Guardada · ' + c.key.slice(0, 7) + '…' + c.key.slice(-4) : 'sk-ant-…'}"></div>
      <div class="fld"><label for="ai-model">Modelo</label><select class="inp" id="ai-model" data-ch="ai-model">${AI_MODELS.map(([v, n]) => `<option value="${v}" ${(c.model || AI_MODELS[0][0]) === v ? 'selected' : ''}>${n}</option>`).join('')}</select></div></div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 4px"><button class="btn sm pri" data-act="ai-key-save">Guardar clave</button><button class="btn sm" data-act="ai-key-test" ${c.key ? '' : 'disabled'}>Probar conexión</button>${c.key ? '<button class="btn sm" data-act="ai-key-del">Quitar clave</button>' : ''}<a class="btn sm ghost" href="https://console.anthropic.com/settings/keys" target="_blank" rel="noopener">Conseguir una clave</a></div>
    <p class="muted" style="font-size:12.5px;margin:6px 0 14px">Se paga aparte de tu suscripción de Claude, por uso. Pon un límite de gasto en la consola de Anthropic. Este mes: <b>${U.n}</b> consultas · ${fk(U.in / 1000)} mil tokens de entrada y ${fk(U.out / 1000)} mil de salida.</p>
    <div class="sub-h" style="margin:4px 0 8px">Tus especialistas ${info('Cada función de la IA la lleva un especialista con su propia skill. En «Automático», Pulso lo elige según este perfil: lo que entrenas, tus objetivos y si sigues un tratamiento médico. La carrera y la natación las planifica la IA solo si no tienes entrenador en TrainingPeaks.')}</div>
    <div class="fgrid">${[['gym', 'Gimnasio'], ['nutri', 'Nutrición']].map(([a, n]) => `<div class="fld"><label for="ai-spec-${a}">${n}</label><select class="inp" id="ai-spec-${a}" data-ch="ai-spec" data-a="${a}"><option value="">Automático · ${SPECS[aiSpecAuto(a)].n}</option>${Object.entries(SPECS).filter(([, x]) => x.a === a).map(([k, x]) => `<option value="${k}" ${(S.profile.aiSpec || {})[a] === k ? 'selected' : ''}>${x.n}</option>`).join('')}</select></div>`).join('')}</div>
    ${['car', 'nat'].filter(aiCardioOn).length ? `<p class="muted" style="font-size:12.5px;margin:2px 0 14px">${['car', 'nat'].filter(aiCardioOn).map(sp => (sp === 'car' ? SPECS.run.n : SPECS.swim.n) + ': en Entreno → ' + (sp === 'car' ? 'Carrera' : 'Natación') + ' → «Plan con IA».').join(' ')}</p>` : ''}
    <div class="fld"><label for="ai-about">Sobre mí, para tu entrenador ${info('Lo que la IA debe saber siempre: horario, intolerancias o alimentos que no tomas, gustos, lesiones o molestias, material de tu gimnasio, objetivos. Se sincroniza con tus datos.')}</label><textarea class="inp" id="ai-about" rows="4" data-ch="ai-about" placeholder="Ej.: horario de trabajo y de entreno, alimentos que no tomas o no toleras, gustos, molestias o lesiones, material de tu gimnasio.">${esc(S.profile.aiAbout || '')}</textarea></div></div>`;
}

/* ========== ganchos en la interfaz ========== */
const AI = {slot(k, ...a){
  switch(k){
    case 'settings': return aiSettingsCard();
    case 'gym-intro': return aiBtn('ai-g-open', 'Diseñar con IA', '', 'pri');
    case 'gym-head': return aiBtn('ai-g-open', 'Rediseñar con IA') + aiBtn('ai-r-open', 'Revisión semanal');
    case 'gym-note': { const H = a[0]; return H && H.ai && H.ai.until >= todayISO() ? `<div class="ai-note">${AI_SPARK}<div><b>Revisión del ${shortDate(H.ai.date)}</b><p>${mdLite(H.ai.msg)}</p>${Object.keys(H.ai.loads || {}).length ? `<small class="muted">Las cargas de la tabla ya son las de tu revisión.</small>` : ''}</div></div>` : ''; }
    case 'live': return aiBtn('ai-l-open', 'Ajustar con IA');
    case 'sport': { const sp = a[0]; if(!aiCardioOn(sp)) return ''; const k = sp === 'car' ? 'run' : 'swim', t = todayISO(), n = S.plan.filter(p => p.src === 'ai' && p.sport === sp && p.date >= t).length;
      return `<div class="ai-note">${AI_SPARK}<div><b>${SPECS[k].n}</b><p>${SPECS[k].d}${n ? ` Tienes <b>${n}</b> ${n === 1 ? 'sesión planificada' : 'sesiones planificadas'} en el calendario.` : ' Te diseña un plan por semanas y lo pone en tu calendario.'}</p></div>${aiBtn('ai-cd-open', n ? 'Rehacer plan' : 'Plan con IA', `data-sp="${sp}"`, 'pri')}</div>`; }
    case 'menu-head': return aiBtn('ai-m-open', 'Menú con IA', `data-ws="${a[0] || ''}"`);
    case 'diet-head': return aiBtn('ai-f-open', 'Foto o texto') + aiBtn('ai-d-open', 'Cuadrar el día');
    case 'body-head': return aiBtn('ai-n-open', 'Revisión nutricional', '', 'pri');
    case 'body-note': { const L = (S.profile.aiNut || []).slice(-1)[0]; if(!L) return ''; const due = L.next && L.next <= todayISO();
      return `<div class="ai-note ${due ? 'due' : ''}">${AI_SPARK}<div><b>${due ? 'Toca revisión nutricional' : 'Última revisión nutricional · ' + shortDate(L.date)}</b><p>${cap(L.decision)}${L.delta ? ' · ' + sgn(L.delta, 0) + ' kcal/día' : ''} — ${esc(L.msg || '')}</p><small class="muted">Ajuste vigente: ${S.profile.kcalAdj ? sgn(S.profile.kcalAdj, 0) + ' kcal/día' : 'ninguno'}${L.next ? ' · próxima revisión el ' + shortDate(L.next) : ''}</small></div>${due ? aiBtn('ai-n-open', 'Revisar ahora', '', 'pri') : S.profile.kcalAdj ? '<button class="btn sm" data-act="ai-n-reset">Quitar ajuste</button>' : ''}</div>`; }
  }
  return '';
}};
Object.assign(ACT, {
  'ai-chat': () => aiChatOpen(),
  'ai-c-send': () => aiChatSend(($('#ai-c-txt') || {}).value),
  'ai-c-chip': el => aiChatSend(el.dataset.v),
  'ai-c-new': () => { AIC = []; AIC_SYS = null; AI_TU.clear(); AI_DONE.clear(); aiChatOpen(); },
  'ai-c-tool': el => aiToolOpen(el.dataset.id),
  'ai-cd-open': el => aiCardioOpen(el.dataset.sp), 'ai-cd-go': el => aiCardioGo(el.dataset.sp), 'ai-cd-apply': aiDoneWrap(aiCardioApply),
  'ai-g-open': () => aiGymOpen(), 'ai-g-go': () => aiGymGo(), 'ai-g-apply': aiDoneWrap(aiGymApply),
  'ai-r-open': () => aiReviewOpen(), 'ai-r-apply': aiDoneWrap(aiReviewApply),
  'ai-l-open': () => aiLiveOpen(), 'ai-l-go': () => aiLiveGo(), 'ai-l-apply': aiDoneWrap(aiLiveApply), 'ai-l-chip': el => { const t = $('#ai-l-txt'); if(t){ t.value = el.dataset.v; } aiLiveGo(); },
  'ai-n-open': () => aiNutriOpen(), 'ai-n-apply': aiDoneWrap(aiNutriApply), 'ai-n-reset': () => { const u = snapshotUndo('Ajuste de calorías quitado'); S.profile.kcalAdj = 0; save(); render(); u(); },
  'ai-m-open': el => aiMenuOpen(el.dataset.ws || null), 'ai-m-go': el => aiMenuGo(el.dataset.ws), 'ai-m-apply': aiDoneWrap(aiMenuApply),
  'ai-f-open': () => aiLogOpen(CUR), 'ai-f-go': () => aiLogGo(), 'ai-f-apply': aiDoneWrap(aiLogApply),
  'ai-d-open': () => aiDayOpen(CUR), 'ai-d-go': el => aiDayGo(el.dataset.d), 'ai-d-apply': aiDoneWrap(aiDayApply),
  'ai-key-save': () => { const v = ($('#ai-key').value || '').trim(); if(!v){ toast('Pega tu clave primero'); return; } if(!/^sk-ant-/.test(v)){ toast('Esa no parece una clave de Anthropic (empiezan por sk-ant-)'); return; } const c = aiCfg(); c.key = v; aiPut(c); render(); toast(ic('check', 'sm') + ' Clave guardada en este dispositivo'); },
  'ai-key-del': () => { const c = aiCfg(); delete c.key; aiPut(c); render(); toast('Clave quitada de este dispositivo'); },
  'ai-key-test': async el => { el.disabled = true; el.textContent = 'Probando…'; try{ await aiCall({system:'Responde solo: OK', messages:[{role:'user', content:'Prueba'}], max:64, effort:'low', allowCut:true}); toast(ic('check', 'sm') + ' Conexión correcta con la IA'); }catch(e){ toast(e.message); } render(); }
});
Object.assign(CH, {
  'ai-model': el => { const c = aiCfg(); c.model = el.value; aiPut(c); },
  'ai-spec': el => { const P = S.profile; P.aiSpec = Object.assign({}, P.aiSpec, {[el.dataset.a]: el.value || undefined}); if(!el.value) delete P.aiSpec[el.dataset.a]; AIC_SYS = null; save(); render(); },
  'ai-about': el => { S.profile.aiAbout = el.value.trim().slice(0, 8000); save(); },
  'ai-photo': el => aiPhoto(el)
});
Object.assign(IN, {
  'ai-g': el => { const W = AIW; if(!W || !W.rows) return; const x = W.rows[+el.dataset.i]; if(!x) return; x.it.g = +el.value || 0; const k = $('#ai-k-' + el.dataset.i); if(k && x.f) k.textContent = fk(x.f.kcal * x.it.g / 100); const t = sumItems(W.rows.filter(r => r.f).map(r => ({f:r.f.id, g:r.it.g}))); const tt = $('#ai-tot'); if(tt) tt.innerHTML = `Total: <b>${fk(t.kcal)} kcal</b> · P ${fk(t.p)} · HC ${fk(t.c)} · G ${fk(t.fat)}`; },
  'ai-c-grow': el => { el.style.height = 'auto'; el.style.height = Math.min(160, el.scrollHeight) + 'px'; }
});
document.addEventListener('keydown', e => { if(e.key === 'Enter' && !e.shiftKey && e.target && e.target.id === 'ai-c-txt'){ e.preventDefault(); aiChatSend(e.target.value); } });
/* botón flotante del entrenador */
(function(){ const b = document.createElement('button'); b.className = 'ai-fab'; b.setAttribute('data-act', 'ai-chat'); b.setAttribute('aria-label', 'Tu entrenador IA'); b.innerHTML = AI_SPARK.replace('ic sm', 'ic') + '<span>IA</span>'; document.body.appendChild(b); })();
render();
