---
type: task
id: task-82
title: "Header de institución: nombre completo con tooltip y estatus del último año activo"
state: open
date: 2026-08-06
owner: ai
parent: "[[task-84]]"
source: ["[[2026-08-06-temas-reunion-fer]]"]
related: ["[[task-43]]", "[[task-84]]"]
---

# Header de institución: nombre completo con tooltip y estatus del último año activo

§14 de la reunión con Fernanda, `[43:57]`–`[49:43]`. Las dos piezas del header de una institución que sí quedaron definidas; tocan los mismos dos archivos y se hacen en la misma sesión. La segunda viene de [[task-83]] desde el 2026-11-27. El resto del rediseño —la organización por año, las pestañas y cuánto se parece a la tarjeta de año de la vista IES— es [[task-84]], que espera el diálogo con Ricardo.

Archivos: `nuxt/app/components/dashboard/ies/institution/InstitutionHeader.vue` y `InstitutionCard.vue`.

## Nombre completo con tooltip

El header de una institución muestra solo las siglas. Ricardo pidió conservarlas visibles y agregar debajo el nombre completo, en tamaño más chico y con tooltip. Cree que ya existe una herramienta de `title` genérico reutilizable para esto — hay que ubicarla antes de escribir una nueva.

Es el equivalente, para la institución, de lo que [[task-43]] hace en la tarjeta de buena práctica; mismo patrón, mismo criterio de diseño.

## Estatus del último año activo (viene de [[task-83]])

Ricardo pidió que en el header de una institución aparecieran los estatus, o los años registrados con el estatus de cada uno, y en la llamada lo dejó en «hay que pensarlo bien». **Lo definió después (2026-08-06):** el header muestra **los estatus del último año activo**.

**Qué es el último año activo:** el año cuyo `Period.results_published` sea falso; si todos están publicados, el último año. `Period` vive en `api/ies/models.py` y `results_published` ya existe, reservado para la futura página pública de resultados — ver [[adr-0009]], que decidió no absorberlo para otros usos.

## Criterios de aceptación

- [ ] El header conserva las siglas y muestra debajo el nombre completo en tamaño menor, con tooltip
- [ ] Se reusó el helper de `title` existente si lo hay, en vez de duplicarlo
- [ ] El header de una institución muestra los estatus del último año activo: el año con `results_published` falso, o el último si todos están publicados (viene de [[task-83]])
