---
type: task
id: task-184
title: "El árbol de respuestas cp no sigue los cambios del instrumento: el GroupResponse huérfano al quitar un tipo y las altas sin reprovisionar"
state: open
date: 2026-09-28
owner: ai
parent: "[[task-2]]"
related: ["[[task-178]]", "[[adr-0020]]", "[[task-143]]"]
---

# El árbol de respuestas cp no sigue los cambios del instrumento: el GroupResponse huérfano al quitar un tipo y las altas sin reprovisionar

Hallazgo colateral de [[task-178]] (2026-09-28), al poner en `PROTECT` las FKs de respuestas hacia el instrumento. Es preexistente: el cambio de hoy no lo introduce ni lo corrige.

**Qué pasa.** `removeType` (`nuxt/app/components/dashboard/indicator/observable/ObservableEditSimple.vue`, l. 441) borra la fila puente `ObservableQuestionType` (`api/question/models.py`, l. 81). Pero `GroupResponse.question_type` (`api/answer/models.py`, l. 65) apunta a `QuestionType`, no a la fila puente: el `GroupResponse` de cada IES para ese tipo, con sus respuestas tipadas, sigue existiendo sin que ningún tipo activo del observable lo referencie. Ni la cascada lo arrastra (la puente no es su padre) ni `PROTECT` lo bloquea (el `QuestionType` no se borra). El borrado de la puente solo es posible con el cuestionario abierto (`QuestionnaireSettings.content_open`).

**Qué hay que decidir.** Si la fila puente debe quedar protegida cuando existe algún `GroupResponse` con captura para ese (observable, tipo), o si el huérfano se conserva a propósito —por si el tipo vuelve— y se oculta del cálculo y de las pantallas. Antes de decidir, contar los huérfanos que ya existan en producción.

**Precedente (2026-10-30).** El caso inverso ocurrió en producción con el 1.12: fila puente de orgánica sin preguntas, y 67 GroupResponse vacíos que atoraban a las IES. Se borraron a mano la puente y los grupos, reasignando antes un adjunto y un comentario al grupo de planes ([[2026-10-30-hotfix-en-produccion-organica-retirada-del]]). Muestra que el huérfano con contenido de flow (adjuntos, comentarios) necesita destino antes de borrarse.

## Criterios de aceptación

- [ ] Contados en producción los GroupResponse cuyo (observable, question_type) no tiene fila ObservableQuestionType, distinguiendo los que tienen respuestas tipadas
- [ ] Decidido si la fila puente se protege cuando hay captura o si el huérfano se conserva y se oculta
- [ ] Aplicado lo decidido, y los huérfanos existentes resueltos en consecuencia
- [ ] Pregunta a Ricardo: ¿qué se hace con el riesgo de las altas estructurales? Hoy `provision_cp_responses` solo corre en `Institution.save` y como backfill, así que un observable o un tipo de pregunta creado desde el dashboard no tiene `ObservableResponse` ni `GroupResponse` para las encuestas existentes. Opciones: reprovisionar automáticamente al crear, correrlo a mano tras cada edición estructural, o descartarlo mientras el instrumento siga cerrado (viene de [[task-178]])

## Las altas estructurales (viene de [[task-178]], 2026-11-27)

Es la otra cara del mismo problema: el árbol eager de respuestas (`ObservableResponse` y `GroupResponse` por encuesta, [[adr-0020]]) no sigue los cambios del instrumento. Aquí, al quitar un tipo, sobra un `GroupResponse`; en las altas, falta. [[task-178]] resolvió los borrados con `PROTECT` (decisión de Ricardo del 2026-09-28, «Va con PROTECT») y dejó sin decidir la mitad «reprovisionar». Las dos situaciones solo pueden ocurrir con el instrumento abierto (`QuestionnaireSettings.content_open`), y el instrumento se cerró el 2026-11-27 ([[task-143]]); reabrirlo solo es posible desde el admin. La decisión importa si se reabre, o para el instrumento del año siguiente.
