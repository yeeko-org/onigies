---
type: task
id: task-158
title: EditCommon muestra los errores de borrado como JSON crudo
state: abandoned
date: 2026-09-22
owner: ricardo
parent: "[[task-2]]"
related: ["[[task-150]]"]
---

# EditCommon muestra los errores de borrado como JSON crudo

Propuesta surgida el 2026-09-22 al proteger del borrado los documentos generados ([[task-150]]): cuando el API rechaza un borrado, `EditCommon.vue` muestra «No se pudo eliminar el registro:» seguido del cuerpo JSON serializado, por ejemplo `{"detail":"Los documentos generados desde la base no se pueden eliminar."}`. Propuesta: mostrar `errors.detail` cuando exista, y el JSON solo como último recurso. Toca el marco genérico que usan todas las colecciones; por eso no se implementó sin decisión de Ricardo.

## Abandonada, 2026-11-27

Absorbida por [[task-187]], que pasa a reunir los borrados rechazados en el dashboard: el marco genérico `EditCommon.vue` (esta task), el editor de observables y el botón «Eliminar» de los documentos generados. La pregunta a Ricardo de esta task es una casilla de [[task-187]] y su contexto, la sección «El marco genérico muestra el JSON crudo».

## Criterios de aceptación

- [ ] Decidido si se cambia el marco genérico
- [ ] Un rechazo de borrado con `detail` se lee en español, sin llaves ni comillas
