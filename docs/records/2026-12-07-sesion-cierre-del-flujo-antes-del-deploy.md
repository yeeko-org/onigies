---
type: record
id: 2026-12-07-sesion-cierre-del-flujo-antes-del-deploy
title: Sesión del 7 de diciembre de 2026, abierta para el deploy de la dictaminación final y usada para cerrar todas las reglas del flujo del cuestionario
date: 2026-12-07
session: 1b4b3199-01ef-4395-bd22-9e7360aa220a
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
related: ["[[task-218]]", "[[task-204]]", "[[task-219]]", "[[task-220]]", "[[task-221]]", "[[task-165]]", "[[task-55]]", "[[task-186]]", "[[task-201]]"]
---

# Sesión del 7 de diciembre de 2026, abierta para el deploy de la dictaminación final y usada para cerrar todas las reglas del flujo del cuestionario

Corrió el 7 de diciembre de 2026, de las 14:20 a pasadas las 23:00 (hora de México), en la rama `dictaminacion-final`, con HEAD en `4926424` (el cierre de la sesión de implementación, [[2026-12-04-sesion-implementacion-dictaminacion-final]]). Al escribir este registro nada de la sesión tiene commit. En el árbol de trabajo hay 51 archivos fuera de `docs/`: 48 modificados y 3 nuevos, con unas 1 970 líneas agregadas. Contando `docs/` son 72, sin `.claude/tmp/`. El commit lo hace el coordinador después del crítico. Sin push y sin deploy. Bitácora: `1b4b3199-01ef-4395-bd22-9e7360aa220a`.

Sobre la numeración de las preguntas: el primer mensaje del coordinador usó P1 a P4; el segundo volvió a empezar en P1 (P1 a P6); desde el tercero siguió de P7 a P20. Ricardo lo marcó (ver «Correcciones»). Aquí, «P1 de la primera ronda» y «P1 de la segunda ronda» distinguen las repetidas; de P7 en adelante el número es único.

## Cómo empezó y cómo terminó

Ricardo abrió con: «Hoy hagamos el deploy, entiendo que había mini detalles faltantes que debíamos hacer antes del deploy, ayúdame a resolverlos de la forma más ágil posible, para que pronto se pueda hacer el deploy, si hay cosas menores (que tienen una solución única o que son miniedades), solo repórtalas o incluso resolverlas reportándome, lo que es de vedad mío pues sí abre diálogo, pero intentemos ser consisos para avanzar rápido».

El coordinador le propuso desplegar ese día y dejar casi todos los puntos de [[task-218]] para después. Ricardo jaló la mayoría a la sesión (15:28): «Lo siguiente se resuelve de una vez», y más tarde (19:57): «No dejemos NADA pendiente de Flow, nada nada (aunque no alcancemos a hacer el deploy en esta sesión)». A las 20:52: «no me respodas, pero el deploy no será en esta sesión, para que tenga el cierre bien antes del deploy, para que nada se nos escape». Y al dar paso al cierre (23:00): «Que la sesión de deploy sea muy agil, según yo ya no me tendría que preguntar nada». Por eso [[task-218]] quedó reescrita como runbook.

## Lo decidido

Las reglas del flujo, en cuatro ADR:

- [[adr-0044]] sustituye a [[adr-0035]]: el «dictamen vigente» como criterio único del candado y de lo que ve la IES (P11); «Aprobar» y «Dictaminar» exigen el bloque completo y dentro de topes por cualquier puerta (P10, P15); la revisora tiene tres respuestas ante un reajuste; la reversión de la fase solo cuando el eje no tenía dictámenes vigentes al iniciarla (P18); el texto de «Resuelto por dictamen» en «tú» (P3 de la primera ronda).
- [[adr-0045]] sustituye a [[adr-0038]]: la IES nunca borra un dictamen (P9, «Lo de hoy», contra su P52 de la sesión de diseño).
- [[adr-0046]] sustituye a [[adr-0040]]: pedir la revisión preliminar exige un bloque pospuesto, la revisora aprueba el observable directo, y la reparación de producción manda 95 bloques a «En llenado» y los 5 de UAZ a «Pospuesta», firmados con la cuenta de Ricardo (P12, P13).
- [[adr-0047]]: el «No» de la pregunta inicial pasa siempre con el eje abierto y en turno de la IES, con advertencia solo si había respuesta previa (P3 de la segunda ronda, P7, P8); sin candado para posponer un bloque reabierto (P1 de la segunda ronda, «Dejémoslo así»).

Lo demás, con sus palabras:

- **Los commits** (P1 de la primera ronda): «Opción 2»: push de los 13 commits como están, sin colapsar. La pregunta que iba junto, si se borra la rama `mantenimiento-grafo`, no tuvo respuesta ([[task-186]]).
- **La pregunta 1.12-5** (P2 de la primera ronda): «1»: no bloquea el deploy; Ricardo le pasa la lista a Rubén con el aviso de que ya está en producción ([[task-165]]).
- **Los porcentajes borrados por las migraciones** (15:18): «Ojo: no hay nada de datos en porcentajes».
- **Los cuatro correos a la usuaria externa** (P4 de la primera ronda): «No hace falta, déjalo así, cierra el tema».
- **Las pruebas propuestas** (punto 8): «Tú decide por completo, te lo dejo a ti, pero cerramos eso». El coordinador fijó seis pruebas de API (la regresión del punto 4, la idempotencia de la foto inicial del historial, el comando de reparación, que la válvula a «Aprobado» borre dictámenes, lo que la IES no ve en el historial y el 403 de una revisora en un catálogo de administración) y descartó el resto de la lista. Cada regla nueva posterior llegó con su regresión.
- **«No acreditada» de buenas prácticas** (P5 de la segunda ronda): «Café», el color de «Descartada». Era el único estatus rojo del catálogo; Ricardo había pedido (15:28): «De una vez el recoloreo, dame alguna propuesta para solucionarlo de una vez».
- **El punto 10 de [[task-218]]**, las tres microdecisiones de los ejecutores: la primera (revertir solo mientras el eje sigue en la fase), «ok»; la segunda (cambiar una respuesta dictaminada borra el dictamen de la fila) la sustituyó P9; la tercera (los topes revisan todo el grupo) se le explicó y la extendieron P10 y P15.
- **«En llenado» como comodín** (17:48): «"en llenado" no podría ser una especie de "comodín" para desatorar varios de estos embrollos? No lo sé, pensemos». El coordinador contestó que ya lo es en tres lugares y que hacerlo universal choca con las rondas de ajustes, y propuso como tarea un comodín de administración. Ricardo (19:57): «Lo de "lo propongo como tarea para después del deploy", la respuesta es no, descartado por completo». No se registra como tarea.
- **Las dos fechas de información base** (P17, 20:44): «Me parece bien, pero hagamos esto: que sean dos fechas: para enviar la información completa y otra fecha para enviar las correcciones, el problema es que este cambio implica ver dónde se despliega para las IES y dónde del dashboard, así que mejor mover todo esto a una nueva tarea». Es [[task-220]], que absorbe [[task-55]]. El coordinador no adelantó nada: con dos fechas cambia cuál bloquea la edición.
- **El HP después del deploy** (15:28): «Todo lo del HP, después del deploy hacemos todos los ajustes que hagan falta». Y (17:48): «Al final, cuando modifiquemos el HP, deberíamos hacer las modificaciones necesarias para que no existan de nuevo esas confusiones». La excepción fue P19 (23:00): «Sí ahora por un fork con brief mínimo»: las correcciones de hecho de las skills `flow` y `cp-questionnaire` se hicieron en la sesión. Lo demás está en [[task-221]].
- **El plan de deploy** (P14, 19:57): «Espera». El deploy pasó a la siguiente sesión.
- **El aviso a las IES y a Rubén** (15:28): «Modifica todo lo que haga falta para las IES y para Rubén luego de las correcciones porfa». Los borradores reescritos están en [[task-218]]; los manda Ricardo.

## Lo hecho

- **UNAM 2025 en producción**, analizado sobre una copia local del dump del día. UNAM usó «Parcialmente respondido» como si fuera «Completado»: movió a mano sus 91 bloques de captura a ese estatus (comentarios «.» ×52, «completo» ×29), pospuso sus 31 observables con «Sí» y envió los cuatro ejes; el 4 de diciembre una cuenta de administración abrió cada eje y lo devolvió en segundos con «Requiere ajustes», sin tocar ningún bloque. Con el catálogo de producción, la IES no podía editar ni mover esos bloques (estatus de la revisora, no editable) y la revisora tampoco (ejes del lado de la IES); la válvula de administración se negaba igual. Salir por el flujo normal costaba 366 movimientos. Mismo candado en chico: CIAD, 4 bloques. UAZ tenía 5 bloques en el mismo estatus con sus ejes enviados. La reparación de [[adr-0046]] los resuelve; sin ella UNAM seguiría atorada también con el catálogo nuevo.
- **Cuatro pasadas de ejecutor** sobre el código: el punto 4 de [[task-218]], el texto en «tú» y las seis pruebas; las reglas de P1 a P10 (el «No» con advertencia, la salida directa a «Aprobado», el bloque pospuesto, UAZ a «Pospuesta», el café, la IES que no borra dictámenes, los topes en «Aprobar», y un hueco que el coordinador cerró por su cuenta: con el único bloque dictaminado de un eje en reajuste, la revisora podía devolver el eje a la IES); el dictamen vigente, el bloque completo en «Aprobar» y «Dictaminar», el menú de la revisora con esos bloqueos de antemano, `GeneralGroupPanel.vue` decidiendo por el catálogo y otros cierres menores; y la regla de la reversión de P18 más el reemplazo de las listas de nombres de estatus del servidor que deciden qué transiciones validan contenido por una propiedad del modelo, `Status.commits_content`.
- **Auditoría del seed**, corridas 4 a 6. La cuarta, cero estados sin salida y 16 789 estados sin diferencias entre modelo y motor; atrapó un 500 en la regla nueva del bloque pospuesto. La quinta encontró dos familias tras revertir una fase iniciada sobre un eje con dictámenes vigentes (22 898 y 234 502 estados que no cerraban por el camino normal), que dieron lugar a P18. La sexta: cero en los nueve escenarios, cero dictámenes vigentes en manos de la IES en las 12 búsquedas, cero diferencias en 21 860 estados.
- **Suites al final:** 320 pruebas de API tras el recorte que Ricardo eligió al cierre (P22, «Opción 1»: tres pruebas débiles borradas; eran 322), 56 unitarias del frontend y 44 de Playwright en verde; build de Netlify emulado en local, bien. API y unitarias las volvió a correr el coordinador; Playwright y el build son cifras del ejecutor.
- **Ensayo del deploy** sobre la copia de producción (con una versión intermedia del código): migraciones, `seed_flow`, reparación y foto inicial del historial, limpias. Cifras en [[task-218]].
- **Skills sincronizadas** (P19): un fork corrigió las frases de hecho de `flow` y `cp-questionnaire`; después el auditor de congruencia aplicó siete correcciones más a esas skills y a `api/TESTING.md`, y una línea al paso 7 de `deploy-api` (que `seed_flow` pisa lo editado a mano en el catálogo). Sus hallazgos de regla quedaron para [[task-221]].
- **Informes administrativos.** Ricardo pidió desde el celular «los 3 informes que habíamos hecho por acá»; el coordinador le mandó primero los informes de los delegados del día, y Ricardo: «No eran los informes que quería, eran los administrativos». Luego recibió los de octubre, noviembre y diciembre en PDF, y pidió: «Puedes cambiar la fecha del último al 4 de enero de 2027 y enviarlo de nuevo?». El oficio de [[2026-12-11-informe-de-actividades-diciembre-2026]] quedó fechado «Ciudad de México a 4 de enero de 2027», con su .docx y su PDF regenerados; el periodo sigue «del 1 al 11 de diciembre de 2026» ([[task-201]]).

## Correcciones y desviaciones

Registradas como feedback global, de [[global:fb-1968]] a [[global:fb-1976]], más [[global:fb-1979]] (del crítico: las pruebas que se agregaron sin proponérselas a Ricardo):

- Ricardo, «FB: una pregunta P# por pregunta real, no es un marcador para títulos de temas. Y que los números no se repitan a lo largo del texto».
- Ricardo, «FB: algunas sesiones, cuando ya esté el tema agotado, deberían intentar cerrar temas en lugar de seguir abriendo la brecha más y más», a propósito del comodín.
- Ricardo, «FB: creo que no aporta mucho valor que me des el plan de deploy, no estoy seguro».
- Ricardo, «FB: Yo voy a leer solo los últimos mensajes, y en tu útimo mensaje no hay preguntas. No leeré nada de lo de arriba, consolida un mensaje final, no esta porquería de mandar diálogo y seguir mandando agentes», tras cuatro turnos del coordinador de una línea («Sigue pendiente tu respuesta a P18») ante reenvíos del mismo informe de un ejecutor.
- Sin la palabra FB: los informes equivocados ante «los 3 informes»; la explicación del punto 2 («Me confundes! Seguro que así está la cosa?»), que el coordinador había dado sin verificar; el ejecutor que entregó su informe cinco veces, despertado por sus propios monitores, antes de terminar la auditoría; y dos mensajes de estado del coordinador después de que Ricardo pidió, al lanzar el cierre, «No me escribas hasta que todos y cada uno hayan regresado, sin mensajes intermedios».
- A las 21:01 Ricardo pegó un tuit sobre Claude («insane overengineering», «junk tests», «hallucinating») y escribió: «otra sesión simultánea que acabo de abrir hizo también otra cagada grande como tú y chale, estoy muy frustrado, cómo carajo te volviste más estúpido si eras ultra inteligente?». Pidió: «cuando sea el diálogo, dialoguemos este tweet». El coordinador reconoció lo suyo de la sesión (abrir en vez de cerrar, la explicación confusa, los informes adivinados, los mensajes largos, el número de pruebas) y propuso revisarlo con evidencia, comparando bitácoras de hace unas semanas con las actuales. Ese diálogo no ocurrió en la sesión.

## Lo que queda abierto

- **El deploy**, como runbook sin preguntas: Ricardo aprobó `seed_flow` y `snapshot_answer_history` al contestar el mensaje de cierre («P21. Sí apruebo»): [[task-218]].
- **Los ajustes del HP** después del deploy: [[task-221]]. Los doce patrones de código sin acuerdo siguen en [[task-219]].
- **Las dos fechas de información base:** [[task-220]].
- **La rama `mantenimiento-grafo`:** [[task-186]]. **La 1.12-5 y lo que se le cuenta a Rubén:** [[task-165]].
- **El diálogo sobre el tuit**, pedido por Ricardo y pendiente.
- **No verificado en la sesión:** el coordinador no leyó el diff línea por línea (los 51 archivos fuera de `docs/`, unas 1 970 líneas agregadas; lo revisó el crítico tras este cierre), y la reversión bloqueada solo está probada con el backend simulado.
- **La pasada del crítico del cierre:** leyó el diff del código contra las decisiones de Ricardo (P2 a P18) y las encontró todas aplicadas, con los textos aprobados literales; sus hallazgos fueron de documentación, de conteo de commits, de pruebas agregadas sin proponer y de limpieza menor, ya registrados en [[task-218]], [[task-219]], [[task-221]] y [[adr-0044]]. No cubrió: la lectura línea por línea de las pruebas nuevas, los scripts de la auditoría del seed, la sincronía completa de las skills con el código ni el rendimiento de los serializadores, y no volvió a correr las suites.
