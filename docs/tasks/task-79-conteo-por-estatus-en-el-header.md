---
type: task
id: task-79
title: "Conteos de buenas prácticas: por estatus en el header del envío y del último año en la lista de instituciones"
state: open
date: 2026-08-06
owner: ai
parent: "[[task-6]]"
source: ["[[2026-08-06-temas-reunion-fer]]", "[[2026-07-28-reunion-flujo-bp-e-informacion-base]]"]
---

# Conteos de buenas prácticas: por estatus en el header del envío y del último año en la lista de instituciones

Dos conteos que comparten el dato subyacente y el mismo trabajo de agregación en el serializer; se resuelven juntos. El de la lista de instituciones viene de [[task-49]] desde el 2026-11-27. El procedimiento para tocar el esquema de catálogo está en el skill `manage-collections`.

## Conteo por estatus en el header del envío

§12 de la reunión con Fernanda, `[29:43]`–`[34:37]`. Hoy el header de un envío muestra el total («4 buenas prácticas»), que no dice nada útil a la revisora: cuatro prácticas en borrador y cuatro calificadas se ven igual. Ricardo pidió mostrar el **conteo por estatus, cada uno con su icono**.

## Buenas prácticas del último año en la lista de instituciones (viene de [[task-49]])

Reunión del 28 de julio ([[2026-07-28-reunion-flujo-bp-e-informacion-base]]), `[06:02]`: «como la lista de instituciones, qué bueno que me estoy dando cuenta que lo voy a poner como en el giro también, como si ya tiene buenas prácticas y cuántas y así del último año al menos». Sirve para el seguimiento de campo de Rubí y las revisoras: saber de un vistazo qué instituciones ya enviaron algo. Estado al 2026-08-03: `InstitutionSchema` en `api/ies/catalog_schema.py` no expone ningún conteo.

## Criterios de aceptación

- [ ] El header del envío muestra cuántas prácticas hay en cada estatus, cada una con su icono, y el total sigue siendo legible
- [ ] La lista de instituciones indica si la institución tiene buenas prácticas en el periodo vigente, y cuántas (viene de [[task-49]])
