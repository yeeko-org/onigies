---
type: task
id: task-193
title: Bloqueo del periodo cerrado en bp también en el servidor
state: open
date: 2026-10-02
owner: ai
parent: "[[task-6]]"
source: ["[[2026-10-02-comentarios-editables-y-valvula-de-admin]]", "[[2026-07-03-auditoria-y-mejoras-del-flujo]]", "[[2026-08-06-temas-reunion-fer]]"]
related: ["[[task-190]]", "[[task-10]]", "[[task-55]]", "[[task-74]]", "[[task-75]]"]
---

# Bloqueo del periodo cerrado en bp también en el servidor

Hoy el periodo cerrado solo lo bloquea el cliente en bp: `GoodPracticeList.vue` lo admite en un comentario («el backend no lo bloquea en /good_practice/»). Desde el 2026-10-02 los dos viewsets de bp pasan por `PracticeContentWriteMixin`, que surge los mensajes de `content_lock_errors` de la raíz; bastaría un `GoodPracticePackage.content_lock_errors(user)` que devuelva el mensaje de periodo cerrado a la IES no de prueba, como hace `AxisValue` en cp, para que el servidor lo aplique sin más cambios.

## Lo que trae de task-10 (2026-11-26)

[[task-10]] describía el mismo candado desde la auditoría del flujo de julio y quedó abandonada como absorbida por esta. Lo que aportaba y esta task no decía:

- **Los dos viewsets.** El agujero estaba en `GoodPracticeViewSet` y en `FeatureGoodPracticeViewSet`, que es donde viven la justificación de la IES y la calificación de la revisora: el contenido que más importa proteger tras el cierre. Hoy los dos pasan por `PracticeContentWriteMixin` (`api/api/views/example/__init__.py`).
- **El alcance ampliado del 2026-08-06** (revisión con Fernanda, [[2026-08-06-temas-reunion-fer]] §15 `[49:43]`–`[58:41]`): pasada la fecha límite el sistema bloqueaba enviar y cambiar de estatus, pero dejaba seguir agregando contenido. El candado cubre `create`, `update` y `destroy`, no solo la actualización; Ricardo cree que hay más superficies de escritura dependientes del periodo que las dos identificadas y pidió revisarlas todas; y **con el periodo cerrado la IES no puede crear borradores nuevos por ninguna vía** (regla de Ricardo, 2026-08-06: «no debería poder en absoluto»).
- **Lo que ya existía:** el candado de *transiciones* (`Period.is_bp_submission_closed` en `GoodPracticePackage.validate_flow_transition` y en `discard`/`reopen`) bloquea mover el estado del paquete, no escribir contenido.
- **Coherencia:** el aviso en la interfaz de que el periodo cerró es [[task-74]]; qué sí puede hacer la revisora después de la fecha límite es [[task-76]]. Los datos base del Survey tienen su propio candado en [[task-55]], porque `submission_deadline` es específico de bp.

## Criterios de aceptación

- [ ] Con el periodo cerrado, una IES real recibe 403 al escribir contenido de bp por API; una institución «De prueba» sigue pudiendo
- [ ] El mensaje del 403 es el mismo que muestra la UI
- [ ] La protección cubre `create`, `update` y `destroy` en `GoodPracticeViewSet` y `FeatureGoodPracticeViewSet`
- [ ] Se revisaron todas las superficies de escritura de bp que dependen del periodo, no solo esas dos
- [ ] Con el periodo cerrado la IES real no puede crear borradores nuevos por ninguna vía
- [ ] Hay un test que lo cubre
