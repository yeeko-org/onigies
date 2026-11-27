---
type: task
id: task-207
title: Rehacer por completo el grafo de tasks de ONIGIES
state: open
date: 2026-11-26
owner: ricardo
---

# Rehacer por completo el grafo de tasks de ONIGIES

Pedida por Ricardo el 2026-11-26, al cierre de la sesión que llevó al grafo la reunión con Rubén del 12 de noviembre ([[2026-11-26-sesion-meeting-reunion-ruben-del-12-de-noviembre]]):

> No manches, siento que estamos pulverizando las tareas a un nivel sin sentido (anotarlo como FB pero también abrir una task para rehacer completamente el grafo de tasks, me preocupa demasiado que haya tantas y que algunas sean como estas de hoy, que no deberían ser tareas como tal)

Las «de hoy» fueron tres: [[task-204]] y dos que el mismo día se fundieron en [[task-165]] (reagendar la reunión presencial con Rubén y preparar su guion de una hoja). El alcance y el método de la reconstrucción se definen en su propia sesión; aquí solo queda la petición.

## Residuos del árbol de trabajo a resolver en la misma pasada

Añadido el 2026-11-26 a petición de Ricardo; no son tasks, son restos sin rastrear o sin commit que la sesión de limpieza dejó sin tocar:

- En `docs/records/assets/`, los dos archivos de bloqueo de LibreOffice (los `.~lock…docx#` de la cotización del 2 de octubre y del maquetado 2025) están rastreados en git y borrados en disco: falta el commit que los quite, y evitar que vuelvan a entrar. <!-- nopath -->
- La carpeta `.claude/scratch/`, sin rastrear, guarda cuatro restos: el JSON del lote de tasks del 2026-11-26 (incluye los cuerpos de las dos tasks que se fundieron en [[task-165]]), el triaje de memorias del 28 de septiembre (ya no aplica: las memorias se borraron el 2026-11-26), un borrador de UX de la válvula de admin del 2 de octubre y la carpeta `cotiz`. Decidir qué se borra y qué merece vivir en el grafo. <!-- nopath -->

## Criterios de aceptación

- [ ] Ricardo definió qué merece ser task y qué no en este repo
- [ ] El grafo de tasks quedó rehecho con ese criterio
- [ ] Los residuos del árbol de trabajo quedaron resueltos
