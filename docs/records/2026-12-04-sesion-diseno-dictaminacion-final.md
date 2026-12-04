---
type: record
id: 2026-12-04-sesion-diseno-dictaminacion-final
date: 2026-12-04
title: Sesión de diseño de la dictaminación final (medios puntos y «no acreditado»), 2 al 4 de diciembre de 2026
session: a6b229c9-a0e9-4c29-86da-0df79c7045b5
source: ["[[2026-12-03-acta-revision-rapida-ruben]]"]
related: ["[[task-204]]", "[[task-165]]", "[[task-173]]"]
---

# Sesión de diseño de la dictaminación final, 2 al 4 de diciembre de 2026

Sesión de diseño, sin código, sobre [[task-204]]: cómo dictaminan las revisoras las respuestas del cuestionario por observable. Corrió del 2 de diciembre (11:04, hora de México) a la madrugada del 4, con un día de ausencia de Ricardo y una reunión de 30 minutos con Rubén el 3 de diciembre a media sesión ([[2026-12-03-revision-rapida-ruben]], acta en [[2026-12-03-acta-revision-rapida-ruben]]). Rama `mantenimiento-grafo`; sin commits al escribir este record. Bitácora: `a6b229c9-a0e9-4c29-86da-0df79c7045b5`. Las horas de abajo son de México; «P#» son las preguntas numeradas del coordinador.

## Cómo empezó

Ricardo abrió con: «Teníamos pendiente un compromiso con Rubén desde hace tiempo y era urgente: completar lo de las calificaciones a la mitad». El explorador de apertura lo ubicó en [[task-204]] (medios puntos y «no acreditado», sin código). Ricardo confirmó (P1), metió los dos ajustes (P2) y dejó fuera la hoja del guion para la reunión del índice (P3: «No entra hoy»). Cambió el registro a diálogo profundo: «Olvida mi instrucción inicial de ser ágiles, ya me di cuenta que sí son temas que requieren diálogo normal y profundo».

## Cómo cambió el diseño, en orden

1. **2 de diciembre.** El coordinador propuso un dictamen en campo aparte junto a la respuesta. Ricardo: «P1. Sí campo aparte» (3 de diciembre, 13:04), «P3. Sí un status propio mejor», «P6. Solo sobre "Sí"», «P9. Confirmo» (no acreditado 0, medio punto .5). Pidió por WhatsApp una reunión a Rubén y el coordinador le preparó la lista de preguntas.
2. **Reunión del 3 de diciembre** ([[2026-12-03-acta-revision-rapida-ruben]]). Revirtió dos respuestas suyas: la IES puede elegir «Parcialmente» y la revisora dictamina libre, no solo sobre «Sí»; el dictamen se extiende a instancias, sectorial, planes y especial; «Dictaminado» para todos en lugar de «Aprobado», con notita.
3. **3 de diciembre, 15:13.** Ricardo rechazó la regla del coordinador para el ciclo del dictamen («creo que no estás entendiendo a fondo el skill /flow») y su «segunda fila» de la revisora (P11), y metió la pregunta inicial (P15). El coordinador admitió que no había leído las referencias de `flow`, las leyó y lanzó un analista (executor con modelo Fable, a petición de Ricardo) que trajo tres diseños.
4. **3 de diciembre, 17:09: el «Diseño 4» de Ricardo.** «Aprobado» sobrevive como cierre normal y el dictamen pasa a ser una fase extraordinaria por eje. A partir de ahí se cerraron, en tres rondas más hasta las 01:53 del 4 de diciembre, la fase, sus nombres, la reversión, el motor y el guardado.

## Lo decidido

Los ADR: [[adr-0031]] (la fase «En dictaminación final» y «Resuelto por dictamen»), [[adr-0032]] (la raíz gobierna las transiciones de los dos lados en el núcleo, en cp, gen y bp; supera a [[adr-0019]]), [[adr-0033]] («Parcialmente» en la escala y en la pregunta inicial, `init_answer`) y [[adr-0034]] (el dictamen en la misma fila; vacío = se acepta lo declarado). El resto, en el plan:

- **El registro gemelo de las `entry_rules` en Django** se hace en la misma implementación, sin task aparte: «es algo de un solo camino que un SAG podrá resolver perfecto» ([[task-209]]).
- **El historial de cambios de respuestas entra en la entrega** (P55: «De acuerdo, entra»), aunque antes Ricardo lo había pedido como tarea aparte; queda como hija del plan ([[task-212]]). La librería no está aceptada.
- **La línea de conteo en la tarjeta se descartó**, y el correo del eje no lleva conteo (P66: «Hagamos algo simple, ya que entren que revisen»).
- **Sin código en esta sesión;** la siguiente es de implementación y arranca de las tasks. Propuesta del coordinador aceptada en P58 («Ok, pero aún falta un poco más de diálogo para lo del motor»).
- **Commit local, sin push:** P69, «Local, el push es de la otra sesión».

## Lo hecho

- Transcripción de la reunión y acta, por el agente `meeting` (records del 3 de diciembre).
- Un fork actualizó cuatro archivos de las skills del proyecto (`flow`, sus referencias `cp.md` y `permissions.md`, y `cp-questionnaire`) para apuntar a [[task-204]] como el plan y corregir que la raíz solo gobierna las transiciones de la revisora (P68: «Está bien, aunque el fork podría evaluar con calma y podría agregar algo más si lo ve necesario»). El auditor de congruencia (P70: «Sí») las revisó y se le aceptaron cuatro correcciones, que aplicó.
- El plan: [[task-204]] reescrita como plan, con las hijas [[task-209]] (motor), [[task-210]] (etapa 1), [[task-211]] (etapa 2), [[task-212]] (historial), [[task-213]] (clasificación con IA) y [[task-214]] (decisiones de Ricardo).
- Tareas fuera del plan: [[task-215]] (presupuesto), [[task-216]] (menú del dashboard, pedido por Ricardo: «siento que es muy poco claro ahora»), [[task-217]] (relación revisora–IES por periodo).
- La agenda con Rubén ([[task-165]], «Revisión de ejes») recibió una línea por cada cosa que tiene que validar o contestar, y el aviso de que las revisoras ya pueden empezar.
- [[task-173]] (a) y (f) actualizados: C1 superado, la clasificación movida a [[task-213]].
- Del servicio de transcripción salieron tres feedbacks en el repo de written.django, escritos por el agente `meeting` (el audio, grabado en estéreo a 256 kbps, se comprimió a mono antes de enviarlo).

## Lo que queda abierto

- Interfaz y UX de la revisora; renombre de la entrega por partes, esperando la recomendación del crítico; cómo plantearle a Rubén sus preguntas: [[task-214]].
- La librería del historial: [[task-212]].
- Las hipótesis leídas en código y no ejecutadas: [[task-209]] y [[task-210]].
- Todo lo que Rubén valida o contesta: [[task-165]].
- Preguntas del coordinador que quedaron sin respuesta: P38 (fecha límite de producción) la volvió innecesaria la fase sin requisito de fecha; P20 (cuántas revisoras tienen cuenta de administración) sigue pendiente en [[task-214]], porque la reversión de la fase es solo de administración; P25 (si la entrega por partes se usa en producción) pasa a [[task-209]] y a [[task-214]].

## Correcciones de Ricardo durante la sesión

- **No haber leído las referencias de la skill `flow`:** «creo que no estás entendiendo a fondo el skill /flow (por cierto, dime si no lo habías leído y si no, habrá que generar un FB de "tu falta")». El coordinador lo admitió.
- **Una pregunta sin número:** «Siempre que tengas preguntas se numeran como P#, lo de "Una duda de lectura" me lo preguntaste sin P#».
- **Tablas que no se leían en el celular:** «No entendí bien el punto 7 (no estoy viendo bien las tablas en el celular)». El coordinador dejó de usar tablas desde ese mensaje.
- **Cerrar un punto que no se había discutido:** el coordinador listó la reversión de la fase como acordada; Ricardo: «No hemos discutido cómo se vería o se despegaría el punto 8».
- **Llevar a tasks lo simple en vez de dialogarlo:** «creo que hay detalles muy muy fáciles de resolver en "Lo que sigue abierto", como lo del comentario obligatorio, sugiero que si son cosas simples las pongas de una vez a diálogo».
- **Sobre la reunión:** Ricardo aclaró que «no les avisamos a las IES» de Rubén se refería a que no se les dijo que existirían los medios puntos, no a si la IES ve el dictamen; y que las «dos rondas» de Rubén no son regla fija.

Todas, más las ideas de Ricardo sobre el orden del diálogo, la variante de la skill `meeting` y los permisos para consultar producción, quedaron como feedback global en `~/.claude/system/feedback/`.
