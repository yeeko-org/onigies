---
type: task
id: task-209
title: "Motor de flujo: la raíz gobierna las transiciones de los dos lados, y las entry_rules se exigen también en el servidor"
state: closed
date: 2026-12-04
owner: ai
parent: "[[task-204]]"
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[adr-0032]]", "[[adr-0019]]", "[[task-13]]"]
---

# Motor de flujo: la raíz gobierna las transiciones de los dos lados, y las entry_rules se exigen también en el servidor

Primera pieza del plan de [[task-204]]: la etapa 1 depende de ella, porque la dictaminación final da por hecho que la IES no transiciona nada mientras el eje está del lado de la revisión.

**Decidido, no se rediscute:** [[adr-0032]]. La raíz gobierna las transiciones de los hijos en los dos sentidos, en el núcleo de `flow`, para cp, gen y bp. Ricardo, P50 (4 de diciembre): «que ya no quede como "parche", sino como parte del core del motor de flow, bien hecho y revisando con detalle si había parches que esto soluciona».

**Registro gemelo de las `entry_rules` en Django, en esta misma implementación.** Hoy las `entry_rules` del catálogo de estatus solo las revisa el navegador (afirmación del coordinador del 4 de diciembre). Un registro en Django con los mismos nombres de regla las haría valer también en el servidor, y los ganchos nuevos de la dictaminación final serían sus primeros clientes. Ricardo: «En la implementación de una vez sí hacer lo del registro gemelo para Django, no veo necesidad de una tarea nueva, es algo de un solo camino que un SAG podrá resolver perfecto». Por eso es una casilla de esta task y no una task propia.

**Hipótesis leídas en código, no ejecutadas** (del coordinador y del analista, 3 de diciembre):

- La IES puede transicionar un hijo con la raíz en turno de la revisora (el hueco que esta task cierra).
- Si la IES pide «Solicitar reajuste» sobre un grupo cerrado mientras ajusta otro, el eje salta al turno de la revisión y su única salida queda bloqueada por la regla de hijos: el eje se atora.
- Un observable en `cp_partial_approved` («Parcialmente aprobado») bloquea la devolución del eje. Ricardo no contestó si esa entrega por partes se usa en producción (P25).

## Criterios de aceptación

- [x] Un test por sección (cp, gen, bp) reproduce el hueco —la IES transiciona un hijo con la raíz en turno de la revisora— antes del cambio, y pasa después — los tres fallaban antes y pasan después (`bed5cd0`)
- [x] La regla vive en el núcleo de flow; los parches que vuelve innecesarios (empezando por root_turn_errors en cada validate_flow_transition) se retiraron o se justifica por qué se quedan — `root_turn_errors` corre en `validate_transition` del núcleo; se retiraron las cuatro llamadas de los modelos
- [x] Ningún flujo de gen ni de bp dependía del hueco, verificado antes del cambio — por lectura de código y sobre la base local: ninguna transición de la IES con la raíz del lado de la revisora
- [x] Las entry_rules se exigen en el servidor con un registro gemelo en Django, referido desde el catálogo por nombre de regla — `api/flow/entry_rules.py`
- [x] Las dos hipótesis restantes (reajuste a media ronda que atora el eje; cp_partial_approved que bloquea la devolución) se reprodujeron con test y se corrigieron, o se descartaron con evidencia — las dos se reprodujeron; la de «Parcialmente aprobado» se corrigió en el seed (`41a7bfb`) y la del reajuste con [[adr-0036]]

## Cierre (2026-12-05)

Hecho en la sesión de implementación ([[2026-12-04-sesion-implementacion-dictaminacion-final]]). La pregunta P25 (si la entrega por partes se usa en producción) la contestó Ricardo con un hecho: una IES la usó para todo; terminó en [[adr-0040]].
