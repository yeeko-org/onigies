---
type: task
id: task-74
title: Avisar en la interfaz que el periodo cerró y ya no se puede editar
state: closed
date: 2026-08-06
owner: ai
parent: "[[task-98]]"
source: ["[[2026-08-06-temas-reunion-fer]]"]
related: ["[[task-193]]"]
---

# Avisar en la interfaz que el periodo cerró y ya no se puede editar

§15 de la reunión con Fernanda, `[55:45]`–`[58:41]`. Hoy, pasada la fecha límite, el sistema bloquea algunas acciones (enviar, cambiar de estatus) pero **no dice nada**: la IES descubre el cierre al chocar con un botón que no responde. Fernanda planteó en `[58:25]` que hiciera falta un aviso automático de que el periodo ya se cerró, y Ricardo cerró con «eso sí lo agrego» en `[58:41]`.

**Es este aviso lo que Ricardo se comprometió a agregar** — no el recordatorio previo al cierre, que quedó como propuesta a Rubí por no estar presupuestado (`[57:39]`).

El aviso es la cara visible del candado que [[task-193]] endurece en el backend (antes [[task-10]], absorbida): si el bloqueo va a ser total, la interfaz tiene que decirlo de forma clara y anticipada, no dejar que la usuaria lo descubra por ensayo y error.

## Criterios de aceptación

- [x] Con el periodo cerrado, la IES ve un aviso explícito de que ya no puede editar — «El periodo de envío ya cerró.» en información base (`nuxt/app/components/dashboard/survey/GeneralGroupList.vue`) y en buenas prácticas (`nuxt/app/components/dashboard/example/good_practice/GoodPracticeList.vue`), con la condición `!isReviewer && !periodOpen && packageStatus?.role === 'ies'`; en buenas prácticas el 8 de diciembre se quitó el requisito de haber contestado el Sí/No, que dejaba sin aviso a la IES que nunca contestó. Desplegado el 8 de diciembre (commit `278f150`). El del cuestionario va en [[task-208]]
- [x] El aviso se muestra al entrar a la sección, no solo al intentar una acción bloqueada — se pinta con el paquete cargado, leyendo el cierre que calcula el backend
