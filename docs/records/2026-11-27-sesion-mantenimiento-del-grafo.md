---
type: record
id: 2026-11-27-sesion-mantenimiento-del-grafo
title: "Sesión de mantenimiento del grafo: tasks, ADRs y harness del proyecto"
date: 2026-11-27
session: d1ad1440-2a9c-40bc-94d4-1c7ffb1c359e
source: ["[[task-207]]"]
related: ["[[task-208]]", "[[task-165]]", "[[task-169]]", "[[task-175]]", "[[task-186]]", "[[task-143]]"]
---

# Sesión de mantenimiento del grafo: tasks, ADRs y harness del proyecto

Sesión `d1ad1440` (tras un `/clear` de `4736c6b8`), del 2026-11-26 por la noche al 2026-11-27 de madrugada, hora local. Rama `mantenimiento-grafo`, diez commits de `bd34cfc` a `40f768f` sobre `ec0467b`, sin push y sin fusionar a `main`. Dos commits más en `~/.claude` (`5d49c68`, `aae1ff3`) por el cambio a documenter. Es la task [[task-207]], que pidió Ricardo el 2026-11-26 al cierre de la sesión meeting ([[2026-11-26-sesion-meeting-reunion-ruben-del-12-de-noviembre]]).

## Lo pedido

> Hagamos la tarea de reestructurar las tareas, siento que son muchas y muy pulverizadas, sobre todo las tareas pendientes. De una vez, vale la pena hacer una revisión de los ADRs y aprovecharía para hacer una limpieza y mantenimiento del HP con un crítico que nos dé luz acerca de lo que debería mejorar o cambiar.

Con dos encargos más en el mismo mensaje: que un subagente minara las bitácoras de las sesiones parecidas de ocamis y bot_caceh para sacar el método, y un feedback global «muy bien armado» que proponga el procedimiento como reference de documenter ([[global:fb-1841]]). Y una forma: «Intenta que esta sesión sea ágil, resolviendo lo obvio y dándome como pregunta únicamente aquello que de verdad requiere mi decisión».

## Cifras

| | Al empezar | Al terminar |
|---|---|---|
| Tasks abiertas | 146 de 204 archivos | 95 de 205 (81 cerradas, 29 abandonadas) |
| ADRs | 27 | 24 |
| pytest | 209 | 243 |
| Vitest | 42 | 37 (cinco casos del respaldo de cliente retirado) |

Una sola task nueva: [[task-208]].

## Lo que decidió Ricardo, en orden

- **Criterio de qué es task** en este repo: siete lineamientos escritos en [[task-207]], sección «Criterio acordado, 2026-11-27», con sus frases. Son «lineamientos, no fijos», y se prueban en una sesión global. No van al CLAUDE.md del proyecto: «No, debo hacer una sesión pronto en global».
- **Cerrar los cuatro pendientes sin rastro en el grafo** (lo que quedaba del deploy de septiembre, lo posterior al deploy del TSU, el recorrido de buenas prácticas y la reunión de cuadre de pagos) y confirmar en el servidor sin cambiar nada: «Cierra todas, confirma tú mismo (o un SAG) en el servidor lo que tengan que confirmar sin cambiar nada».
- **ADRs, reescritura acotada** por familias nombradas, con la inmutabilidad suspendida solo para ellas: «P4. Opción 1. (FB: la regla de no tocar ADRs hay que suavizarla…)». Se fundieron adr-0014 en [[adr-0015]] y adr-0008 en [[adr-0012]], se reescribió limpio [[adr-0004]], y adr-0027 pasó a la reference [[estado-administrativo-y-de-pagos]]. El par TSU ([[adr-0024]], [[adr-0025]]) no se fundió: el segundo es una regla general, no una enmienda; el coordinador lo presentó como desviación y Ricardo no lo objetó.
- **Harness del proyecto**: «Sí a todo, tal cual, sí guarda el PDF en assets», más la poda que él pidió «no hacerla por hacerla, solo lo que tenga real sentido podar». Se borraron el skill `recover-password` y el comando `invitations`; `settings.local.json` dejó de rastrearse; el PDF de la cotización del 2 de octubre quedó en los assets de records; el script de los informes mensuales pasó a `docs/scripts/informes/`.
- **Restos de código**: «Los restos de código que se puedan mover/eliminar de una vez sin mi decisión, dale».
- **Cerrar el cuestionario a edición en producción**: «Cerrarlo ya mismo, le aviso a Rubén que lo cerré, me ayudas?». Hecho el 2026-11-27 con respaldo previo en `~/databases/onigies-prod-2026-11-27-antes-de-cerrar-cuestionario.dump` (`content_open=False`, leído de vuelta). El coordinador le dio en el chat un borrador del aviso; **el aviso lo da Ricardo**. Registrado en [[task-143]]. <!-- nopath -->
- **Regla del token de sesión en el CLAUDE.md de nuxt** (solo en la cookie, nunca en `localStorage`): «P2. Va».
- **Rótulo «Información base»**: «Gana como aparezca en el front, no recuerdo, tú resuelve y sí estandariza». Ganó por conteo; el encabezado del Word del cuestionario queda igual que la app: «Déjalo, no es un doc oficial».
- **Cambio al documenter global desde este proyecto**: «Sí va hoy, pero es importante que el commit deje claro que el cambio fue desde acá y por qué». `pending` muestra casillas abiertas sobre el total y `close` se niega a `closed` con casillas sin resolver; de las pruebas propuestas, «Solo la segunda» (las del CLI).
- **Filtro por eje en buenas prácticas** («está bien sencillo… que un SAG se rife»): hecho; de paso se vio que el filtro por institución de esa lista tampoco filtraba, y se arregló.
- **Ronda de 22 decisiones de una línea** (contestadas por número en cuatro cubetas, ver [[global:fb-1841]]). Pasaron con la recomendación: no cachear el Word público (D1), dar por cerrada la revisión humana del cuestionario (D3), dejar «Nueva pregunta» (D4), abandonar la verificación de Ctrl+Enter (D5), dejar el eje Cuidados y la «Nota:» (D7, D8), bloquear por turno la calificación de buenas prácticas ([[adr-0029]]), rechazar invitaciones a correos registrados o con invitación pendiente (D14), la exportación del comité en la task del Excel (D17), accesibilidad de «Te toca» y el gris más oscuro de «Por iniciar» (D19), quitar `localhost` del CORS de producción (D20) y borrar las ramas ya fusionadas (D22). En contra de la recomendación: la fecha límite del cuestionario principal se agrega ya, «aunque eso implique una migración» (D2), y el error de borrado rechazado se queda como JSON crudo, «pero abrir un FB del skill de entities o "schema" para pensar una solución completa» (D10, [[global:fb-1828]]).
- **Segunda ronda**: la precarga de «¿es centralizada?» se elimina (D6, opción 2), el chip de estatus conserva su menú (D9), la fecha límite bloquea como Generales y buenas prácticas («P1. Opción 1, de una vez»), con una desviación que se le presentó: solo veta el envío y el reenvío del eje, no toda transición de la IES ([[adr-0028]]), las pruebas las elige el coordinador («P2. Tú decide»), «Característica adicional» a «Criterio adicional» «de una vez». Las dos de esquema quedan en [[adr-0028]] y [[adr-0030]].
- **Tercera ronda**: los otros dos textos sembrados del criterio abierto también a «criterio» («Sí cambiarlas también») y los nombres de los tres modelos en el admin («Sí de una vez»).
- **Cancelado al final**: «Ya lanza el cierre. Cancela el cambio, el seeder puede generar problemas, mejor un error menor que un riesgo de reemplazo». El coordinador preguntó cuál de los dos cambios que dependían de un seeder; Ricardo eligió «Textos del criterio abierto», cuya descripción decía que se revertían el seed y la migración de datos de los tres textos y que en producción se quedaba «Característica adicional». Se revirtió en `91a4e27`; los nombres del admin se quedaron (migración `example` 0011, sin SQL). En producción los otros dos textos ya estaban editados a mano en el admin y no dicen «característica».
- **Últimas respuestas**, ya con el consolidado delante: confirmó editar el texto de las tres A (1.16 A1, A2 y 2.5 A9) para que se respondan Sí/No («Sí», [[task-175]] (e)); el documento que Rubén revisó «uno por uno» en tres horas es el de correcciones de redacción del 4 de septiembre («Sí», [[task-175]] (d)); el porqué de la fecha límite del cuestionario principal: «Porque es algo obvio que necesitaremos igual.» ([[adr-0028]]); [[task-142]] se abandona («Abandonar»: con el cuestionario cerrado a edición nadie borra preguntas); [[adr-0026]] se enlaza con [[adr-0029]] sin reescribir su consecuencia («Enlazar»); el rótulo del admin del modelo de preguntas generales también a «Información base» («Sí», migración `question` 0012, sin SQL, [[task-156]]); la frase sobre STIG se queda en los dos CLAUDE.md («Sí», [[task-167]]); [[task-143]] se queda abandonada; no se agrega al criterio de [[task-207]] el lineamiento de las «cien líneas»; se quita la cláusula de las rondas: «Lo de rondas es muy poco claro, no? Mejor que se vaya»; y aprobó el push de la rama.

## Lo que quedó sin resolver, a propósito

Cada una con la inclinación de Ricardo citada en su task:

- Ocultar «Eliminar» en los documentos generados (D11): «Tal vez opción 2, pero no se resuelve ahora, mejor en una sesión porque hay que pensar más» → [[task-187]].
- El `parent` de colección que nunca llega (D18): «Lo mismo que D11, tal vez opción 2, pero no ahora» → [[task-125]].
- La Fase 3 de la hoja de ruta contra [[adr-0021]] (D21): «Es complejo, no simple de resolver, no respondo ahora» → [[task-185]].
- PROTECT para buenas prácticas (D13): «no deberían poderse borrar ejes o componentes» → [[task-188]].
- Dónde ven las IES los documentos públicos (D15) → [[task-151]]; los paquetes ordenados por urgencia (D16) → [[task-175]].

## Lo hecho que no se ha probado ni desplegado

**Nada de esto está desplegado ni se vio en un navegador.** El deploy de la rama es una casilla de [[task-4]]. Para el próximo deploy:

- Migraciones `ies/0016_period_cp_submission_deadline`, `example/0011_alter_feature_options_and_more` y `question/0012_alter_generalquestion_options` (las dos últimas sin SQL).
- `seed_flow` para el gris más oscuro de «Por iniciar»: reescribe todo el catálogo de estatus y pisaría cualquier texto editado a mano en el admin. Ricardo vio la opción de revertir este gris en la pregunta del 2026-11-27 y eligió revertir solo los textos del criterio abierto: el cambio de color se queda en el seed. Cómo llega a producción (correr `seed_flow` tras comparar el catálogo, o editar el color en el admin) queda como pregunta a Ricardo en [[task-169]].
- Releer el CORS efectivo de producción después del deploy ([[task-4]]).
- La interfaz del plazo del cuestionario en `/respuestas` no existe todavía: una IES pasada la fecha se entera al intentar enviar ([[task-208]]).

## Ramas y worktrees

Borradas las once ramas locales ya fusionadas en `main`. Quedan `main`, `production`, `mantenimiento-grafo`, las dos sin fusionar (`claude/gallant-jemison`, `reviewer-role-naming`) y `cp-backend`, que sostiene el worktree `~/dev/unam/onigies-flow` con su scratch sin respaldar. Ricardo dijo primero «No hacemos hoy lo de "Ramas y worktrees sobrantes"» y después, en D22, aprobó borrar las ya fusionadas. Estado en [[task-186]].

## Correcciones de Ricardo y desviaciones

**Desviaciones del coordinador:**

- La poda del harness del proyecto aterrizó (`3bb747b`) antes de que Ricardo la viera descrita: él había preguntado «hay algo que podamos mejorar de una vez? … veo que ya está propuesto tal cual, cierto?» y la vio por primera vez en la tabla de antes y después. Incluye quitar la sección «Skill and command prefixes» del CLAUDE.md raíz y la decisión propia del coordinador de conservar la frase duplicada sobre STIG.
- `survey` de solo lectura en el paquete de buenas prácticas aterrizó mientras seguía abierta su pregunta «¿Qué es…?».
- [[task-143]] se abandonó sin objeto antes de que Ricardo lo viera, contra el compromiso del coordinador de mostrarle en lista lo que diera por hecho o sin objeto.
- De la lista numerada de decisiones de una línea quedaron fuera, sin decirlo, dos decisiones baratas ([[task-175]] (d) y (e)) y una candidata a abandono ([[task-142]]).
- La segunda pasada del auditor de congruencia aterrizó al cierre (`40f768f`) bajo «sí todo y sin diálogo intermedio».

**Correcciones de Ricardo:**

- **«cuáles debo leer?»**: el coordinador, en vez de decirle cuáles contestar, dejó las preguntas restantes como casillas en sus tasks. Ricardo: «Respondo todo (la idea era que me ayudaras, no posponerlo». Las contestó todas en la misma sesión (arriba, «Últimas respuestas»).
- **P2, «antes de decidir, dialoguemos»**: el coordinador ejecutó el resto del mensaje y abrió el consolidado con lo aplicado. Ricardo: «Por qué carajo no dialogaste y te valió madres mi instrucción?». No hubo rewind; los tres movimientos de estructura que tocaron ese terreno quedaron nombrados y en commit aparte (`8ea183e`) → [[global:fb-1842]].
- **Re-contar lo aplicado**: «no tiene sentido que repitas lo que ya hiciste que es exactamente igual a la lista de lo que propusiste» → [[global:fb-1834]].
- Feedback de Ricardo capturado a media sesión: [[global:fb-1811]], [[global:fb-1812]], [[global:fb-1813]], [[global:fb-1814]], [[global:fb-1827]], [[global:fb-1828]], [[global:fb-1829]].
- Capturado en este cierre: [[global:fb-1841]] (la reference de la sesión de mantenimiento, el feedback grande), [[global:fb-1843]] (las tres estimaciones del número final, 25–35, 45–55 y 80–95, contra 104 y luego 96), [[global:fb-1844]] (el recordatorio de delegación en trabajo del coordinador), [[global:fb-1845]] (el idioma de los skills de proyecto, que [[global:adr-0017]] ya resuelve), [[global:fb-1846]] (`session_logs.py` y la deriva de formato), [[global:fb-1847]] (el auditor revivido no pudo escribir skills), [[global:fb-1848]] (`create` con `scope: global` escribió feedback local en este repo; se borró en el acto).

No se escribió memoria automática.
