---
type: task
id: task-220
title: Dos fechas límite de información base, una para el envío completo y otra para las correcciones, con su candado en el servidor
state: open
date: 2026-12-07
owner: ai
source: ["[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]"]
related: ["[[task-55]]", "[[task-165]]", "[[task-218]]", "[[adr-0007]]", "[[adr-0043]]"]
---

# Dos fechas límite de información base, una para el envío completo y otra para las correcciones, con su candado en el servidor

## De dónde sale

En la sesión del 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]) el coordinador propuso cerrar ahí mismo el candado por fecha de información base que [[task-55]] tenía abierto desde agosto. Ricardo (P17, 20:44, hora de México):

> Me parece bien, pero hagamos esto: que sean dos fechas: para enviar la información completa y otra fecha para enviar las correcciones, el problema es que este cambio implica ver dónde se despliega para las IES y dónde del dashboard, así que mejor mover todo esto a una nueva tarea. Si crees que hay algo de lo que me dijiste que ya se pueda implementar, adelante.

No se adelantó nada: con dos fechas cambia cuál de ellas bloquea la edición, y el candado con una sola fecha se habría reescrito. Esta task absorbe [[task-55]], que se cerró con sus casillas mudadas aquí.

## Lo que hay hoy

- **Una sola fecha:** `Period.gen_submission_deadline` y `is_gen_submission_closed` (`api/ies/models.py`, migración `ies/0012`, del 4 de agosto). `GeneralPackage.validate_flow_transition` ya rechaza el envío del paquete después de esa fecha.
- **El contenido no tiene candado por fecha en el servidor.** Desde `2a01453` el PATCH del `Survey` revisa el turno y `content_editable` para la IES (código `not_editable`, prueba `GeneralContentTurnLockTests` en `api/survey/tests.py`): una IES con la información base validada no la edita por ninguna vía. El hueco es el de un paquete que sigue del lado de la IES después de la fecha (sin enviar, o devuelto con «Requiere ajustes»): la pantalla ya no deja editar, pero una petición directa al servidor guardaría cambios en poblaciones o autoridades, y subiría o borraría adjuntos.
- **Reglas ya decididas que se conservan:** las instituciones de prueba quedan exentas, como en todas las fechas límite; los adjuntos siguen el mismo candado que el contenido (Ricardo, 9 de agosto, cierre de [[task-93]]; el punto de entrada es `_check_write` en `api/flow/attachment_views.py`).
- **Los periodos son catálogo de administración** desde [[adr-0043]]: las revisoras ya no editan fechas.
- **Pregunta abierta con Rubén:** si las revisoras pueden corregir información base después del cierre ([[task-165]], «Información base»). Mientras no conteste, nadie edita después del cierre.

## Lo que hay que diseñar con Ricardo antes de construir

Es cambio de esquema (un campo nuevo en `Period`), así que el diseño lo aprueba Ricardo:

- Qué significa cada fecha: hasta cuándo se envía la información completa por primera vez y hasta cuándo se envían las correcciones de una ronda de ajustes; cuál bloquea el envío y cuál la edición del contenido y los adjuntos en cada caso.
- Dónde la ve la IES (encabezado de información base, avisos de plazo, correo) y dónde la ve y edita administración en el dashboard.
- Si las instituciones de prueba siguen exentas de las dos.

## Criterios de aceptación

- [ ] Ricardo aprobó el diseño: los dos campos de `Period`, qué bloquea cada fecha, y dónde se muestran a la IES y en el dashboard
- [ ] Las dos fechas existen en `Period`, con su migración, y administración las edita desde el catálogo de periodos
- [ ] Una petición de actualización del `Survey` fuera de la fecha que corresponde responde 403, y la escritura de adjuntos de información base también; las instituciones de prueba quedan exentas (heredado de [[task-55]])
- [ ] La IES ve las dos fechas donde Ricardo decidió
- [ ] La revisora conserva la capacidad de corregir después del cierre solo si Rubén lo define así ([[task-165]]); sin su respuesta se mantiene que nadie edita (heredado de [[task-55]])
- [ ] Hay pruebas del candado del contenido y de los adjuntos, con las dos fechas (heredado de [[task-55]])
