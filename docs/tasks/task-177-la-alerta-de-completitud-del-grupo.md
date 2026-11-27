---
type: task
id: task-177
title: La alerta de completitud del grupo cp no debe leerse como rechazo tras un guardado normal
state: closed
date: 2026-09-25
owner: ai
parent: "[[task-2]]"
related: ["[[task-174]]", "[[task-169]]"]
---

# La alerta de completitud del grupo cp no debe leerse como rechazo tras un guardado normal

Viene de la §Alerta de [[task-174]], que se cerró el 2026-09-25 con el bug de la transición redundante corregido y esta parte sin tocar.

El `v-alert type="error"` de `completion.errors` en `CpGroupCard.vue` se llena tras cada guardado y dice «Para marcar este bloque como completado falta: …». Tras el primer guardado de un grupo «Por iniciar» sigue apareciendo en rojo aunque la IES no pidió «Marcar como completado», y esa lista roja es parte de lo que Ricardo leyó en la reunión del 23 como «no me deja guardarlo». Es UX, no bug: las respuestas se guardan.

Propuesta: tono informativo o `warning` por defecto (lo que falta para completar, como guía), y rojo solo tras un intento rechazado de «Marcar como completado» (el 400 del POST `cp_completed`). Relacionado con la descubribilidad de «Marcar como completado» dentro de «Guardar ▾» ([[task-169]], hallazgos de los ejecutores).

## Cierre, 2026-11-27

La alerta de faltantes de `CpGroupCard.vue` es informativa por defecto y roja solo tras una transición rechazada por el servidor. Compila; no se vio en navegador. Si la lista aún no está cargada (sin guardado previo en la sesión), un rechazo solo se ve en el snackbar, como antes.

## Criterios de aceptación

- [x] Tras un guardado sin transición la lista de faltantes se muestra en tono informativo — 2026-11-27, `CpGroupCard.vue`: `type="info"` por defecto
- [x] Tras un «Marcar como completado» rechazado la lista se muestra en rojo — 2026-11-27: en rojo cuando el POST de cualquier transición del grupo falla sin que se haya abierto un diálogo (bloqueo o comentario); el siguiente guardado vuelve al tono informativo
- ~~Propuesta de e2e presentada a Ricardo si la suite cp de task-166 ya existe~~ — la suite e2e de cp no existe al 2026-11-27 (`nuxt/e2e/` solo tiene gen, login y rutas); la condición no se cumplió
