---
type: task
id: task-45
title: "Clics de las transiciones de flujo: cerrar el detalle al concluir e ir directo a la confirmación cuando hay una sola"
state: open
date: 2026-08-03
owner: ai
parent: "[[task-98]]"
source: ["[[2026-07-28-reunion-flujo-bp-e-informacion-base]]"]
---

# Clics de las transiciones de flujo: cerrar el detalle al concluir e ir directo a la confirmación cuando hay una sola

Las dos correcciones mínimas del lote que Ricardo comprometió en la demo del 28 de julio, `[37:50]`: «voy a intentar como incorporar de una vez las correcciones estas mínimas, como que cierre el diálogo cuando ya concluyes». Tocan la misma costura (el kernel de acciones de flujo y sus consumidores) y se hacen en la misma sesión; la segunda viene de [[task-46]] desde el 2026-11-27.

## Cerrar el diálogo de detalle al concluir la acción

Al ejecutar una transición desde el detalle de una buena práctica, el diálogo de detalle se queda abierto aunque la acción ya no tenga sentido allí. Salió tres veces en la demo: `[11:46]` «no sé si se debería cerrar solito algunas veces, como cuando ya lo mandas pues ya no tiene sentido que siga apareciendo»; `[16:56]` «Creo que hay que cerrar el diálogo, esa acción me falta»; `[18:33]` «esto se tiene que cerrar solito».

Estado actual: `nuxt/app/composables/useFlowActions.js` ya llama a `closeDialog()` tras una transición exitosa, pero eso cierra el diálogo *de transición*, no el diálogo de detalle que lo contiene. El kernel ya devuelve el resultado de `onSelect` precisamente para que el consumidor decida si cierra el suyo; falta que los consumidores lo usen.

## Transición única: directo al diálogo de confirmación (viene de [[task-46]])

Cuando solo hay una transición disponible, la interfaz obliga a tres clics: abrir el menú, elegir la única opción y confirmar. `[16:56]` «Creo que son muchos, muchos clics ahora que lo estoy volviendo a hacer. Como que, por ejemplo, si hay una sola opción, no debería... o sea, como que debería ser directo que le piques y ya te salga el diálogo de confirmación en lugar de que le piques, te salga una opción, le piques de nuevo, te salga el diálogo y ya envías».

Estado al 2026-08-03: `nuxt/app/components/dashboard/flow/FlowStatusActions.vue` monta siempre el `v-menu` cuando `hasActions` es verdadero, sin caso especial para `transitions.length === 1`. El atajo consiste en llamar a `onSelect` directamente desde el chip cuando hay una sola transición; el diálogo de confirmación y el bloqueo por `entry_rules` siguen igual, porque ambos viven dentro de `onSelect`. Desde entonces la captura cp sumó `FlowSaveMenu` y la válvula de admin un botón junto al chip: revisar el estado actual antes de tocar.

## Criterios de aceptación

- [ ] Tras una transición exitosa desde el detalle, el diálogo de detalle se cierra
- [ ] Si la transición falla o se cancela, el diálogo permanece abierto
- [ ] Con una sola transición disponible, el clic en el chip abre directo el diálogo de confirmación; con dos o más el menú sigue apareciendo (viene de [[task-46]])
- [ ] El bloqueo por `entry_rules` se sigue mostrando en el caso de transición única (viene de [[task-46]])
