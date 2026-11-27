---
type: task
id: task-13
title: "Test de sincronía entre las transiciones del servidor y el cálculo del cliente"
state: open
date: 2026-08-03
owner: ai
related: ["[[adr-0006]]"]
source: ["[[2026-07-03-auditoria-y-mejoras-del-flujo]]"]
---

# Test de sincronía entre las transiciones del servidor y el cálculo del cliente

Sesión S7, opcional. Dos cosas chicas: un test que garantice que `get_available_transitions` del servidor y el cálculo del cliente no divergen (hallazgo B9), y usar `priority` para ordenar las colecciones del dashboard — hoy el frontend ignora `order` y `priority` (hallazgo F8).

## Criterios de aceptación

- [ ] Existe el test de sincronía
- ~~Las colecciones del dashboard se ordenan por prioridad~~ — contradice [[adr-0006]]: el menú del dashboard se declara a mano en el frontend, que ignora a propósito `order` y `priority` del payload

**2026-11-26:** colgaba de [[task-1]] (la migración al motor de flujo), que se cerró ese día con sus criterios cumplidos; queda sin padre. Lo único vivo es el test de sincronía entre `get_available_transitions` del servidor y el cálculo del cliente.
