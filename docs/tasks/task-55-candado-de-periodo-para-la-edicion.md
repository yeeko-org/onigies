---
type: task
id: task-55
title: Candado de periodo para la edición de los datos base del Survey
state: closed
date: 2026-08-03
owner: ai
source: ["[[2026-07-28-reunion-flujo-bp-e-informacion-base]]"]
related: ["[[task-193]]", "[[adr-0007]]"]
---

# Candado de periodo para la edición de los datos base del Survey

En la reunión mencionó haber empezado los bloqueos de edición posterior de los datos base: `[22:10]` «ya empecé a hacer los bloqueos para que como que no se pudiera hacer la edición posterior de los datos base, eso es importante». La verificación del código muestra que **eso todavía no existe para los datos base**.

Lo que sí llegó con el despliegue del 29 de julio fue el candado de *envío de buenas prácticas*: `Period.submission_deadline` y `Period.is_bp_submission_closed` en `api/ies/models.py`, aplicados en `GoodPracticePackage.validate_flow_transition` (`api/example/models.py`) y en las acciones `discard` y `reopen` de `api/api/views/example/__init__.py`. Es otra cosa: bloquea transiciones de flujo del paquete de bp, no la edición de la información base.

**El hueco:** `SurveyViewSet` (`api/api/views/survey/__init__.py`) solo declara `IsInstitutionOwnerOrSuperuser` y acota el queryset por institución. No tiene ninguna noción de periodo, así que un `PATCH` sobre los datos base pasa siempre.

Se separa de [[task-193]] (antes [[task-10]], absorbida) —que cubre el mismo agujero en los viewsets de buenas prácticas— porque aquí el candado **no puede reusar `submission_deadline`**: ese campo es específico del envío de bp y su fecha es distinta. Cerrar la edición de la información base requiere **otro campo de periodo** (una fecha de cierre de datos base, o un estado de periodo). Eso toca esquema: **la definición del campo es decisión de Ricardo antes de implementar nada.**

**Actualización (2026-08-06, sesión duo):** el campo ya existe desde la sesión del 2026-08-04 — `Period.gen_submission_deadline` + `is_gen_submission_closed` (`api/ies/models.py`, migración `ies/0012`) — y `GeneralPackage.validate_flow_transition` ya bloquea las *transiciones* fuera de periodo. Lo que sigue faltando es el guard del contenido: `SurveyViewSet` no valida periodo ni `content_editable` en el `PATCH`, así que la edición pasa siempre. Relacionado: los adjuntos de flow tampoco aplican candado de periodo, a propósito, para ser consistentes con este mismo hueco — la decisión de cerrarlos juntos quedó en [[task-93]].

**Actualización (2026-08-09, cierre de [[task-93]]):** Ricardo decidió que el candado de adjuntos se cierra **junto con esta task**, no antes: al implementar el guard de periodo del PATCH del Survey, aplicar el mismo candado a la escritura de adjuntos de flow (`_check_write` en `api/flow/attachment_views.py` / `user_can_edit_flow_content`).

**Actualización (2026-12-05, sesión de implementación de la dictaminación final):** cambió el punto de partida. Desde `2a01453` el PATCH del `Survey` ya revisa el turno y `content_editable` para la IES (`api/api/views/survey/serializers.py`, código `not_editable`, prueba `GeneralContentTurnLockTests` en `api/survey/tests.py`): con el paquete fuera de su turno, o un grupo ya aprobado, responde 403 y no guarda nada. Lo único que falta es la mitad del periodo —el 403 cuando `is_gen_submission_closed`— y el mismo candado en los adjuntos. El ejecutor lo dejó para esta task y lo devolvió como pregunta: Ricardo decide antes del deploy si se hace ya o se queda aquí ([[task-218]], punto 5).

**Actualización (2026-12-07, absorbida por [[task-220]]):** el coordinador propuso cerrar aquí el candado por fecha en la sesión del 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]). Ricardo (P17): «Me parece bien, pero hagamos esto: que sean dos fechas: para enviar la información completa y otra fecha para enviar las correcciones, el problema es que este cambio implica ver dónde se despliega para las IES y dónde del dashboard, así que mejor mover todo esto a una nueva tarea». Todo lo pendiente de esta task, el candado de los adjuntos incluido, sigue en [[task-220]].

Es el respaldo técnico de [[adr-0007]]: si las IES pueden mover los datos base después de validados, cambian los denominadores de los indicadores.

## Criterios de aceptación

- [x] Ricardo definió cómo se modela el cierre de la información base — `Period.gen_submission_deadline` + `is_gen_submission_closed` (sesión del 2026-08-04, migración `ies/0012`; ver «Actualización (2026-08-06)»)
- ~~Una petición de actualización del Survey con la información base cerrada responde 403~~ — se muda a [[task-220]], con dos fechas
- ~~La revisora conserva la capacidad de corregir después del cierre, si así se definió~~ — se muda a [[task-220]] — la pregunta de si las revisoras corrigen datos de generales está en la agenda con Rubén, [[task-165]], «Información base»; sin su respuesta se mantiene el 403 de hoy
- ~~Hay un test que lo cubre~~ — se muda a [[task-220]]

**2026-11-26:** colgaba de [[task-41]] (la sección de información base capturable por las IES), cerrada ese día con sus criterios cumplidos; queda sin padre.
