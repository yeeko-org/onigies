---
type: task
id: task-216
title: Reestructurar por completo el menú del dashboard
state: open
date: 2026-12-04
owner: ai
parent: "[[task-3]]"
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[adr-0006]]", "[[task-101]]"]
---

# Reestructurar por completo el menú del dashboard

Ricardo, 3 de diciembre: «hacia el final cuando toque el doc-closer, que agregue una tarea nueva para reestructurar por completo el menú del dashboard, siento que es muy poco claro ahora y podría mejorar muchísimo en orden y forma».

El menú se declara a mano en el frontend, en `nuxt/app/layouts/dashboard.vue` ([[adr-0006]]). Es diseño: la nueva estructura se dialoga con Ricardo antes de tocar código.

## Criterios de aceptación

- [ ] Ricardo aprobó una propuesta de estructura (agrupación, orden y nombres)
- [ ] El menú implementado sigue esa estructura
