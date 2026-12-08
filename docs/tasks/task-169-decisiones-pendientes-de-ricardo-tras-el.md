---
type: task
id: task-169
title: "Decisiones de Ricardo sobre el diseño de la captura del cuestionario (cp) — ronda de noviembre de 2026"
state: open
date: 2026-09-23
owner: ricardo
parent: "[[task-2]]"
source: ["[[2026-09-23-diseno-de-la-captura-cp-y-decisiones-pendientes]]"]
related: ["[[task-208]]", "[[task-168]]", "[[adr-0020]]", "[[task-174]]", "[[task-165]]", "[[task-98]]", "[[task-175]]"]
---

# Decisiones de Ricardo sobre el diseño de la captura del cuestionario (cp) — ronda de noviembre de 2026

Ronda de decisiones ([[task-207]], criterio acordado, regla 4): se vacía en **una sesión de diálogo** con Ricardo y se cierra; no es una lista permanente. Cada casilla es una pregunta suya con su contexto mínimo, sus opciones y la recomendación del modelo. Lo que la respuesta convierta en trabajo se anota en la task de trabajo que corresponda o abre una nueva; lo que se deja, se tacha con la razón.

Nació como lo que la sesión del 23 de septiembre ([[2026-09-23-diseno-de-la-captura-cp-y-decisiones-pendientes]]) dejó abierto porque es llamado de Ricardo; nada de esto está implementado salvo donde se dice «hoy». El 2026-11-27 se reorganizó como ronda: el punto 3 (orden de los paquetes gen y bp en el dashboard) y el 6 (prueba `gen-capture.test.ts` inestable) pasaron a la ronda hermana, [[task-175]], y entró aquí la pregunta de diseño que colgaba de la raíz [[task-98]].

Resueltos antes de la ronda, sin casilla: el punto 10 (los seis textos de `QuestionType.description`, cerrado por duplicado el 2026-09-25; hoy su revisión por Rubén está en la agenda, [[task-165]]) y el 11 (la transición redundante tras el primer guardado, [[task-174]], cerrado el 2026-09-25: Ricardo eligió la opción 2 más la 1 y salió en el deploy de esa noche).

## Criterios de aceptación

- [x] **1. Menú del chip para la IES en «Pospuesta» y «Aprobado».** Se acordó que la IES ve el chip de estatus del grupo solo como etiqueta y actúa por el botón «Guardar ▾» (`FlowSaveMenu`). Ese botón solo existe cuando el grupo es editable, y en «Pospuesta» (puede retomar y completar) y «Aprobado» (puede solicitar reajuste) no lo es. Hoy el chip conserva su menú en esos dos estatus. Opciones: dejarlo (recomendado; gen y bp no tienen esos estatus) u otro activador. — Ricardo, 2026-11-27: se queda como está
- [ ] **2. Ver la línea de tiempo del estatus sin comentarios.** La tarjeta amarilla de comentarios (que abre el diálogo con comentarios e historia de estatus) aparece solo cuando hay comentarios reales (decisión del 23). Con cero comentarios y sin turno no hay forma de abrir la historia. Opciones: ícono `history` pequeño junto a comentarios en eje, observable y grupo, que abra el mismo diálogo en modo lectura (recomendado si la historia le sirve a la IES), o dejarlo.
- [x] **4. Contraste del ícono `pending`.** El ícono de «sin responder» toma el color de «Por iniciar», ahora `grey-lighten-1`, sobre el título teñido `lighten-5` del eje: ~1.8:1, por debajo del 3:1 de WCAG 1.4.11 para elementos con significado. Opciones: un gris más oscuro en el catálogo para «Por iniciar», o contorno en el ícono. — Ricardo, 2026-11-27: gris más oscuro. Hecho: `cp_pre_start` pasa a `grey-darken-1` en `api/flow/seed.py`; contraste calculado de 3.8:1 (Igualdad, morado) a 4.2:1 (Cuidados, naranja) sobre el tinte `lighten-5` de los cuatro ejes. Llega a producción solo con `seed_flow` en el deploy (que reescribe todo el catálogo de status) o editando el color de «Por iniciar» en el admin; no visto en navegador
- [ ] **5. Ancho global de `/respuestas`.** Se aplicó la opción 1 (cuerpo del panel del observable a 900 px). Ricardo descartó la opción 2 (dos columnas) y dejó la 3 (`v-container` no fluido para toda la vista, afecta gen y bp) para pensarla «con calma». Opciones: aplicar la 3 o quedarse con la 1.
- [ ] **7. Adoptar `YesNoRadio` en gen y bp.** Candidatos reales: la pregunta de población no binaria en gen y `has_good_practices` en bp (radio vertical, sin `color="accent"`). `FeatureItem.vue` usa `disabled` donde el resto usa `readonly` (mismo problema de contraste que el punto 7 de [[task-168]]). Ricardo lo dejó para después de ver el componente en cp, que ya está en producción. Opciones: adoptarlo en esos dos lugares, o dejarlos. La tabla de todos los Sí/No de la app está abajo.
- [x] **8. La bandera «Te toca» no es enfocable.** El ícono `flag` junto al chip lleva `aria-label` pero no recibe foco; con teclado el hint solo llega por el tooltip del chip. Opción: `aria-describedby` del chip al texto del hint, o dejarlo. — Ricardo, 2026-11-27: sí. Hecho en `FlowStatusActions.vue`: con `hint="tooltip"` el hint se repite en un texto oculto (`d-sr-only`) al que apuntan por `aria-describedby` el chip y la bandera; no probado con lector de pantalla ni en navegador
- [ ] **9. Etiquetas de la pregunta especial hardcodeadas.** «Total proyectos» / «Dirigidos por mujeres» viven en `CpQuestionsSpecial.vue` porque la única pregunta especial de la siembra es 1.14. Una pregunta especial creada desde el dashboard con otro sujeto las heredaría. Con el instrumento cerrado desde el 2026-11-27 el riesgo solo existe si se reabre. Opciones: llevarlas al catálogo, o dejarlas.
- [ ] **El botón «Enviar a revisión» del eje cuando faltan observables** (viene de [[task-98]]). Ricardo, `[20:13]` de la reunión con Rubén del 23 de septiembre ([[2026-09-23-reunion-ruben]]), en el encabezado del eje de la captura cp: «No se puede enviar a revisión porque aquí dice "faltan observables"; puede ser que esté deshabilitado, o que le des clic y te aparezca por qué no. Eso lo pienso». Opciones: deshabilitado con la razón a la vista, o activo con un clic que explique por qué no.
- [x] **Cómo se hace cumplir la fecha límite de envío de cp** (`Period.cp_submission_deadline`, agregada el 2026-11-27 por decisión de Ricardo en [[task-175]] (b); hoy el campo existe y no bloquea nada). gen y bp cierran solo el **envío**: con la fecha vencida la IES no transiciona su paquete (`validate_flow_transition` de `GeneralPackage` y `GoodPracticePackage`), la revisión sigue y las instituciones de prueba quedan exentas. En cp hay dos lugares posibles con conductas distintas: (1) igual que gen y bp, en el gancho del eje (`AxisValue.validate_flow_transition`): la IES ya no envía ni reenvía el eje, pero sigue pudiendo guardar respuestas; (2) como tercera causa de la compuerta de captura (`survey/cp_gate.py`, junto a «aún no abre» y «base sin validar»): se cierra todo —respuestas, booleano inicial, transiciones y adjuntos—, incluido el ajuste de un grupo que la revisión devolvió después de la fecha, y el frontend necesita el texto de la nueva causa. Opciones: (1), (2), o (2) solo para lo que no esté devuelto por la revisión. Recomendación: (1), por simetría con gen y bp. — Ricardo, 2026-11-27: opción 1, «de una vez». Hecho en el backend: `Period.is_cp_submission_closed` (`api/ies/models.py`, como `is_gen_submission_closed`) y el veto en `AxisValue.validate_flow_transition` (`api/survey/models.py`) solo para `cp_sent` y `cp_resent`: la IES sigue guardando respuestas; la revisión y las instituciones de prueba quedan exentas; el mensaje sigue el de gen. `PeriodSimpleSerializer` expone la bandera. Test en `api/flow/tests/test_period_lock.py`. Falta el frontend: gen y bp muestran el plazo y el cierre con avisos propios en `GeneralGroupList.vue` y `GoodPracticeList.vue`, no con un mecanismo genérico, así que en `/respuestas` hoy el rechazo solo llega como el error de la transición; queda en [[task-208]]
- [x] **Cómo llega a producción el gris de «Por iniciar»** (casilla 4). El cambio vive en `api/flow/seed.py`, y `seed_flow` reescribe todo el catálogo de estatus, textos incluidos: pisaría cualquier hint o rótulo editado a mano en el admin. Es el mismo riesgo por el que Ricardo canceló el 2026-11-27 el cambio de textos sembrados del criterio abierto («el seeder puede generar problemas, mejor un error menor que un riesgo de reemplazo»). Opciones: correr `seed_flow` en el próximo deploy después de comparar el catálogo de producción con el seed; o editar a mano el color de «Por iniciar» en el admin y no correr `seed_flow`. Ricardo vio la opción de revertir este gris en la pregunta del 2026-11-27 («Gris de «Por iniciar»… pisaría textos editados en el admin») y eligió revertir solo los textos del criterio abierto: el cambio de color se queda en el seed. **Actualización (2026-12-05):** la segunda opción dejó de existir para el próximo deploy: la dictaminación final trae estatus nuevos y reglas que solo llegan con `seed_flow`, así que correrlo es obligatorio; lo que queda es comparar antes el catálogo de producción con el seed. Va como paso del deploy en [[task-218]]. **Actualización (2026-12-07):** la comparación se hizo sobre la copia de producción: `seed_flow` sustituye las ediciones a mano del cuestionario con el catálogo nuevo y cambia 7 textos de ayuda de buenas prácticas e información base; consta en el inventario de [[task-218]]. Esta casilla se cumple con el `seed_flow` del deploy. **Cumplida (2026-12-08):** `seed_flow` corrió en producción («creados: 2, actualizados: 33») sin mover el estatus de ningún objeto ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]])
- [ ] **Validar lo aplicado sin su voto** (sección de abajo): `FlowSaveMenu` en gen y bp, el subtítulo de evidencia oculto sin archivos, el texto del candado por raíz; y decidir si la comparación exhaustiva cp frente a gen, bp y dashboard se pide como análisis o se descarta.
- [ ] **Hallazgos de los ejecutores que no llegaron a ningún nodo** (sección de abajo): para cada uno de los cinco, atenderlo (y en qué task) o dejarlo.

## Aplicado sin tu voto, pendiente de tu validación

- gen y bp adoptan `FlowSaveMenu` (unas 80 líneas duplicadas menos); el subtítulo «Evidencia probatoria» se oculta en gen y bp cuando no hay archivos ni edición; el texto del candado «aún no se ha enviado» ahora viene por raíz (`not_sent_message`). bp no tiene e2e que lo cubra.
- La comparación exhaustiva cp vs gen/bp/dashboard que pediste para validar no se entregó como tal; lo que se reutilizó y lo que quedó nuevo está en el record; queda pendiente como análisis.

## Hallazgos de los ejecutores que no llegaron a ningún nodo

- Descubribilidad del «Guardar ▾»: una IES puede no encontrar «Marcar como completado» dentro del menú del botón (relacionado con [[task-174]]).
- Área de toque de los radios `compact`: ~40 px, por debajo de los 44 recomendados.
- La colección GoodPractice del dashboard monta `GoodPracticeEditSimple` sin paquete, así que la revisora no ve el candado hasta el 400.
- Tras el fix del deep-link, un usuario staff en `/respuestas` sin `ies_data` ve la barra de progreso indefinida, igual que cualquier IES cuyo perfil o catálogos fallen.
- El prefijo «Error:» solo va en la primera línea de un error multilínea.

## Todos los Sí/No de la app (para corroborar)

| Lugar | Control | Ancho | Orientación | readonly / disabled |
|---|---|---|---|---|
| cp, pregunta inicial del observable | `YesNoRadio` booleano | etiqueta ≤560 px, radios 180 px | horizontal, Sí-No | readonly sin turno; disabled con compuerta cerrada o guardando |
| cp, cada fila A | `YesNoRadio` con ids de la escala global | igual | horizontal, Sí-No | readonly si no es editable; disabled en consulta previa o con compuerta cerrada |
| gen, «¿mide población no binaria?» | `v-radio-group inline` | sin ancho | horizontal | readonly |
| gen, «Está presente» por sector | `v-select` Sí/No en celda de tabla | 120 px, `solo-inverted` (cambio manual de Ricardo) | desplegable | readonly |
| gen, forma de gobierno | radio vertical de dos opciones largas | ancho completo | vertical | readonly |
| gen, sexo de la titular | radio inline Mujer/Hombre/(No binaria) | sigue al texto | horizontal | readonly |
| bp, `has_good_practices` | `v-radio-group` | 680 px | vertical, sin accent | no se pinta si no puede editar |
| bp, `FeatureItem` | `v-checkbox` | — | — | disabled (no readonly) |
