---
type: task
id: task-175
title: "Decisiones de Ricardo sobre el instrumento, el Word y el dashboard del cuestionario — ronda de noviembre de 2026"
state: open
date: 2026-09-23
owner: ricardo
parent: "[[task-2]]"
related: ["[[2026-09-23-reunion-ruben]]", "[[2026-09-23-sesion-meeting-reunion-con-ruben]]", "[[task-163]]", "[[task-164]]", "[[task-153]]", "[[task-157]]", "[[task-174]]", "[[task-169]]", "[[task-173]]", "[[2026-09-25-deploy-del-cuestionario-principal-y-documento-para-ruben]]"]
---

# Decisiones de Ricardo sobre el instrumento, el Word y el dashboard del cuestionario — ronda de noviembre de 2026

**Ronda de decisiones desde el 2026-11-27** ([[task-207]], criterio acordado, regla 4): se vacía en una sesión de diálogo con Ricardo y se cierra; no es una lista permanente. Su hermana para el diseño de la captura cp es [[task-169]]. Ese día entraron aquí la pregunta del cacheo del Word (que era [[task-162]]) y dos puntos que estaban en [[task-169]]: el orden de los paquetes gen y bp en el dashboard (su punto 3) y la prueba `gen-capture.test.ts` inestable (su punto 6). Las casillas están abajo, en «Criterios de aceptación»; las secciones (a)–(f) conservan el contexto con que nació.

Ricardo se fue antes del cierre de la sesión meeting de la reunión con Rubén del 23 de septiembre ([[2026-09-23-reunion-ruben]], record de sesión [[2026-09-23-sesion-meeting-reunion-con-ruben]]) y pidió: «si hay otras decisiones que debo tomar, guárdalas en alguna tarea y después retomamos la conversación». Esta es esa tarea. Cada entrada trae contexto, opciones numeradas y la recomendación del coordinador; ninguna está aplicada.

## (a) Liberar hoy con el bug de [[task-174]] o arreglarlo antes

Cada grupo cp nace en «Por iniciar». Elegir «En llenado» en el menú «Guardar ▾» con cambios guarda las respuestas y el guardado ya promueve el grupo a «En llenado»; luego el POST de transición `cp_filling → cp_filling` da 400. Resultado: el primer guardado con «En llenado» de cualquier IES mostrará snackbar rojo y alerta roja, aunque las respuestas sí se guardan. Rubén espera el deploy hoy (`[1:25:04]`) para su reunión del viernes 25 ([[task-163]]).

1. Liberar hoy con el bug y arreglarlo después.
2. Aplicar antes la opción 2 de [[task-174]]: omitir el POST de transición cuando el guardado ya dejó el estatus en el destino. Cambio pequeño, solo de frontend (`saveAndTransition` en `CpGroupCard.vue`).

Recomendación del coordinador: opción 2 antes de abrir.

**Resuelta el 2026-09-25:** Ricardo eligió la opción 2 más la 1 de [[task-174]] («Opción 3, un sag lo hace en chinga») y salió en el deploy de esa madrugada.

## (b) Campo de «cierre de cp»

Sobre las fechas límite por sección de la reunión (`[35:41]`–`[37:59]`), Ricardo respondió: «Eso no nos corresponde, no guardar nada, con los campos existentes tenemos, si acaso uno para "cierre de cp"». `Period` tiene hoy `submission_deadline`, `gen_submission_deadline` y `cp_open_at` (`api/ies/models.py`); no hay fecha de cierre de cp. Agregarla es cambio de esquema y requiere su ok ([[task-153]]).

1. No abrirlo: los campos existentes bastan.
2. Abrir una task para `cp_submission_deadline` en `Period`.

Recomendación del coordinador: ninguna fuerte; si Rubén no ha pedido cerrar cp en una fecha, la 1 hasta que lo pida.

## (c) Destino de [[task-162]]

[[task-162]] (decidir si la descarga pública del Word se cachea, owner ricardo) quedó colgando de [[task-2]] al cerrar [[task-150]]. Ricardo dijo: «No importa, el exportador de word ya está cerrado, no se harán más cambios». [[task-158]] y [[task-161]] (plan de pruebas acordado el 22 de septiembre) se recolgaron igual de [[task-2]] y se mantienen.

1. Abandonar [[task-162]]: sin cambios al exportador, el cacheo no entra.
2. Mantenerla abierta.

Recomendación del coordinador: abandonarla, por la literalidad de «no se harán más cambios».

## (d) Qué documento revisó Rubén «uno por uno… como en tres horas»

Rubén, `[34:31]`: «Me ayudó mucho el que me mandaste; la verdad, me fui uno por uno y acabé como en tres horas». Hipótesis, no confirmada: es el documento de correcciones de redacción del 4 de septiembre ([[2026-09-04-correcciones-de-redaccion-del-instrumento]]). No es el de la brecha, que Ricardo le manda el 24 de septiembre. Falta decidir a qué task va la línea «Rubén lo revisó y aplicó».

1. Confirmar la hipótesis y anotar la línea en [[task-157]].
2. Es otro documento: Ricardo dice cuál y a qué task va.

Recomendación del coordinador: la 1 si Ricardo lo reconoce; es la lectura más probable.

## (e) Las tres A que piden texto que la plataforma no guarda

1.16 A1 y A2 y 2.5 A9 piden a la IES un texto que la captura no guarda (las A son Sí/No). Es P2 de [[task-164]] y lo único de la brecha que bloquea compartir las preguntas tal cual.

1. Editar el texto de esas tres A para que se respondan con Sí/No.
2. Abrir un campo de texto en `AResponse` (cambio de esquema).

Recomendación del coordinador: la 1, como propone el análisis de la brecha ([[2026-09-23-brecha-entre-pregunta-inicial-y-preguntas-a]], bloque 3: «Un campo de texto en `AResponse` para dos o tres preguntas es más maquinaria que valor; propongo editar el texto»).

**Aplicada con la recomendación el 2026-09-25, sin respuesta de Ricardo:** la 1. La redacción Sí/No propuesta de las tres A va en el documento a Rubén ([[2026-09-24-documento-para-ruben-brecha-entre-pregunta]], apartado 3) y la alternativa del campo de texto no aparece ahí; Ricardo no eligió: preguntó «el contenido ya quedó, no?» y el coordinador cerró las notas con su propia recomendación (⚠️ en [[task-164]]). Si confirma la 1, Rubén decide y la edición se hace en el dashboard de producción.

## (f) Dónde están las demás

- Brecha: [[task-164]] §Decisiones pendientes de Ricardo, P1–P4.
- Diseño de la captura cp: [[task-169]].
- Metodológicas: [[task-173]].
- [[task-98]]: botón «Enviar a revisión» deshabilitado con la razón a la vista, o activo con un clic que explique por qué no — desde el 2026-11-27, casilla de la ronda [[task-169]].
- [[task-172]] punto 6: si se toca el tamaño del eje Cuidados — casilla de [[task-172]].

## (g) El cacheo de la descarga pública del Word (viene de [[task-162]])

Prioridad baja. Propuesta del cierre del 2026-09-22. La descarga pública `GET /api/public-documents/cuestionario-2026/download/` regenera el Word de 1.9 MB en cada petición (unos 0.3 s y 13 consultas en local), sin caché, en el servidor de Yeeko que comparten unos veinte clientes. Es anónima: cualquiera puede pedirla en bucle.

- **Cachear** el archivo generado con llave en la fecha de última modificación del cuestionario (se regenera solo cuando cambian los textos). Cuesta decidir qué cuenta como «modificación» —observables, preguntas, grupos de información de base, notas— y guardar el archivo (disco o S3).
- **Aceptar** el costo actual: el tráfico esperado es bajo (las IES y el equipo de la CIGU) y la generación es barata. Con el instrumento cerrado desde el 2026-11-27, el contenido del Word ya casi no cambia.

Si Ricardo elige cachear, se abre la task de trabajo; si acepta, la casilla se marca y no queda nada.

## Criterios de aceptación

- [x] (a) Liberar con el bug de [[task-174]] o aplicar antes su opción 2 — se aplicó la 2 más la 1 antes de liberar (2026-09-25)
- [x] (b) Campo de «cierre de cp»: no abrirlo o abrir task para `cp_submission_deadline` — Ricardo, 2026-11-27: «sí se agrega de una vez, aunque eso implique una migración». Hecho el mismo día: `Period.cp_submission_deadline` (fecha, nulable, «Fecha límite de envío del cuestionario principal»), migración `ies.0016_period_cp_submission_deadline` (sin aplicar en producción), visible en el admin de Django y en los serializers de periodo. Cómo se hace cumplir el cierre quedó como pregunta en [[task-169]]
- [x] (c) ¿Se cachea la descarga pública del Word del cuestionario o se acepta el costo de regenerarlo en cada petición? (viene de [[task-162]], contexto abajo en «(g)»). Opciones: cachear o aceptar. Recomendación del coordinador del 23 de septiembre: aceptar, por la literalidad de «no se harán más cambios» al exportador — Ricardo, 2026-11-27: no se cachea; el Word se regenera en cada petición. Nada que programar
- [x] (d) Documento de las tres horas identificado y su línea anotada en la task que corresponda — Ricardo, 2026-11-27: «Sí»: es el documento de correcciones de redacción del 4 de septiembre ([[2026-09-04-correcciones-de-redaccion-del-instrumento]]). [[task-157]] ya está cerrada, así que la línea «Rubén lo revisó y aplicó» queda anotada aquí
- [x] (e) Las tres A de texto: editar el texto o abrir campo en `AResponse` — la propuesta de editar el texto viaja en el documento a Rubén con la recomendación del coordinador, sin que Ricardo eligiera (2026-09-25); falta su confirmación ([[task-164]]) — Ricardo, 2026-11-27, a «¿Confirmas editar el texto de las tres preguntas A (1.16 A1, A2 y 2.5 A9) para que se respondan Sí/No?»: «Sí». Queda la 1; sin campo nuevo en `AResponse`
- [ ] (h) **Orden de los paquetes gen y bp en el dashboard** (viene de [[task-169]], punto 3). Los ejes pasaron a orden natural; los listados de `GeneralPackage` y `GoodPracticePackage` del dashboard siguen por urgencia (`ordering = ['-status__priority', 'id']`). Opciones: dejarlos por urgencia (es una lista de trabajo para la revisora) u orden natural también
- [ ] (i) **`gen-capture.test.ts` falla con los workers por defecto de Playwright** (viene de [[task-169]], punto 6): «el tri-estado gobierna los conteos…» y «las poblaciones estructurales…» fallan en paralelo y pasan solas y con `--workers=2`. Hipótesis de que es preexistente: la prueba con HEAD solo restauró `GeneralGroupPanel.vue`; siguen sin aislar `GeneralPopulations.vue` (edición manual de Ricardo), `FlowSaveMenu` y los componentes de flow. La captura del fallo muestra «Forma de gobierno» abierto y Poblaciones no visible: apunta al orden de apertura de paneles bajo carga o a `GeneralPopulations.vue`. Opciones: investigar `GeneralGroupList`, fijar `workers` en la configuración de Playwright, o dejarlo
- [x] Pregunta a Ricardo: ¿por qué agregar ya la fecha límite del cuestionario principal al periodo, y no cuando Rubén la pida? [[adr-0028]] quedó con `rationale: not-recorded`; con una línea suya se completa. — Ricardo, 2026-11-27: «Porque es algo obvio que necesitaremos igual.» Registrado en [[adr-0028]]
