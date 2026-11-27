---
type: task
id: task-187
title: "Borrados rechazados en el dashboard: decir por qué, en el marco genérico y en el editor de observables"
state: open
date: 2026-09-28
owner: ai
parent: "[[task-3]]"
related: ["[[task-178]]", "[[task-151]]", "[[task-150]]"]
---

# Borrados rechazados en el dashboard: decir por qué, en el marco genérico y en el editor de observables

Cuando el API rechaza un borrado, el dashboard no dice el motivo: en el marco genérico muestra el JSON crudo y en el editor de observables un mensaje genérico. Desde el 2026-11-27 reúne tres piezas del mismo tema, que se resuelven en una sesión: el editor de observables (esta task), el marco genérico `EditCommon.vue` (viene de [[task-158]]) y el botón «Eliminar» de los documentos públicos generados (viene de [[task-159]]). Las dos que venían con `owner: ricardo` traen su pregunta como casilla.

## El editor de observables

Propuesta salida de [[task-178]] el 2026-09-28, sin respuesta de Ricardo. Cuando el dashboard intenta borrar una pregunta con respuestas, el API responde 400 con `report_data` (la lista de modelos dependientes, vía `CustomDeleteMixin.destroy`) y, si el borrado llegara a ejecutarse, 409 con `detail` (manejador global). El editor `nuxt/app/components/dashboard/indicator/observable/ObservableEditSimple.vue` muestra en ambos casos el genérico `DELETE_QUESTION_ERROR` («No se pudo eliminar la pregunta.») sin decir el motivo. Con IES capturando, quien edita el instrumento necesita saber que el bloqueo es por respuestas existentes y no por un fallo. Con el instrumento cerrado desde el 2026-11-27 el editor no ofrece borrar: esta pieza solo se ejercita si se reabre.

## El marco genérico muestra el JSON crudo (viene de [[task-158]])

Surgió el 2026-09-22 al proteger del borrado los documentos generados ([[task-150]]): cuando el API rechaza un borrado, `nuxt/app/components/dashboard/common/generic/EditCommon.vue` muestra «No se pudo eliminar el registro:» seguido del cuerpo JSON serializado, por ejemplo `{"detail":"Los documentos generados desde la base no se pueden eliminar."}`. Propuesta: mostrar `errors.detail` cuando exista, y el JSON solo como último recurso. Toca el marco genérico que usan todas las colecciones; por eso no se implementó sin decisión de Ricardo.

## «Eliminar» en los documentos públicos generados (viene de [[task-159]])

El API rechaza borrar un `PublicDocument` con generador (400 con mensaje), pero el dashboard sigue mostrando el botón «Eliminar» en su detalle, porque `EditCommon.vue` lo muestra para toda colección primaria y no tiene un gancho por registro. Opciones: (a) dejarlo así, el guardián del API basta (y con la pieza de arriba el rechazo ya se lee en español); (b) prop genérica `hide_delete` o predicado por registro en `EditCommon`, pasado desde `nuxt/app/components/dashboard/common/main/PanelCommon.vue`; (c) exponer un selector de generador en el editor para poder recrearlo. Surgió el 2026-09-22 en [[task-150]].

## Criterios de aceptación

- ~~Pregunta a Ricardo: ¿`EditCommon` muestra `errors.detail` en lugar del JSON crudo cuando un borrado se rechaza? Toca el marco de todas las colecciones. Opciones: sí, con el JSON solo como último recurso, o dejarlo (viene de [[task-158]])~~ — Ricardo, 2026-11-27: «Quitarla como tarea o casilla, dejar el JSON»; la solución completa de los errores se diseña aparte
- ~~Si dijo que sí: un rechazo de borrado con `detail` se lee en español, sin llaves ni comillas (viene de [[task-158]])~~ — no se hace: el marco genérico sigue mostrando el JSON por decisión de Ricardo del 2026-11-27
- [ ] Pregunta a Ricardo: ¿se oculta «Eliminar» en los documentos públicos generados desde la base? Opciones (a), (b) o (c) de arriba (viene de [[task-159]]) — Ricardo, 2026-11-27: «tal vez opción 2, pero no ahora… mejor en una sesión porque hay que pensar más»; se inclina por (b), el gancho genérico en `EditCommon`, y pide pensarlo en una sesión de diseño
- [ ] Texto del snackbar del editor de observables propuesto a Ricardo —qué dice cuando el 400 trae respuestas en `report_data` y cuando llega un 409 con `detail`— e implementado con su ok, sin cambiar el contrato del API
