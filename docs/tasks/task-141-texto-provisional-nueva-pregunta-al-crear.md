---
type: task
id: task-141
title: Texto provisional «Nueva pregunta» al crear, o `blank=True` en las cinco columnas `text`
state: closed
date: 2026-09-10
owner: ricardo
parent: "[[task-2]]"
source: ["[[2026-09-10-editor-por-bloques-cuestionario-abierto-y-retiro-del-seed]]"]
related: ["[[adr-0015]]"]
---

# Texto provisional «Nueva pregunta» al crear, o `blank=True` en las cinco columnas `text`

Las columnas `text` de AQuestion, BQuestion, ReachQuestion, PlanQuestion y SpecialQuestion son `TextField()` sin `blank=True`, así que el POST con texto vacío responde 400. El editor crea hoy la pregunta con el texto «Nueva pregunta» preseleccionado para que al escribir se reemplace. Ricardo decidió no tocar el esquema en el deploy del 10 de septiembre.

Riesgo que queda: una «Nueva pregunta» olvidada llega al instrumento publicado. La alternativa es `blank=True` en las cinco columnas más una migración, con la tarjeta nueva vacía y enfocada.

## Cierre, 2026-11-27

Ricardo decidió dejar «Nueva pregunta» como está. El riesgo de una «Nueva pregunta» olvidada solo existe si el instrumento se reabre a la edición.

## Criterios de aceptación

- [x] Decisión de Ricardo registrada — 2026-11-27: el texto provisional «Nueva pregunta» se queda como está; no hay `blank=True` ni migración
- ~~Si se abre el vacío: migración aplicada y el editor crea la pregunta sin texto provisional~~ — no se abre: decisión de Ricardo del 2026-11-27, con el instrumento cerrado a la edición ese mismo día
