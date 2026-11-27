---
type: task
id: task-12
title: Comando export_flow_seed para regenerar el seed desde la base
state: abandoned
date: 2026-08-03
owner: ai
related: ["[[adr-0003]]"]
source: ["[[2026-07-03-auditoria-y-mejoras-del-flujo]]"]
---

# Comando export_flow_seed para regenerar el seed desde la base

Sesión S6, marcada como opcional: un comando que regenere el bloque de datos del seed leyendo la base, para poder editar cómodo en el admin y commitear el resultado. Choca de frente con la política «el seed manda» (§6-f de la auditoría), así que antes de construirlo hay que decidir si sigue teniendo sentido.

## Criterios de aceptación

- [ ] ~~El comando existe y su salida vuelve a producir el catálogo actual~~ — se abandona con la razón escrita abajo

## Abandonada, 2026-11-26

La rebasó [[adr-0003]] («el seed manda sobre el catálogo de estados; el admin no es fuente de verdad»): con el catálogo de estados versionado en `seed.py` y sobreescrito en cada `seed_flow`, un comando que regenere el seed desde la base solo cabría como comodidad de Ricardo para volcar a código un experimento del admin, nunca como camino para que el admin sea la fuente. Era la sesión S6 opcional de la auditoría y nadie la pidió en casi cuatro meses. Si Ricardo quiere esa comodidad, nace como task nueva. Colgaba de [[task-1]], cerrada el mismo día.
