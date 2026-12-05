---
type: task
id: task-212
title: Historial de cambios de las respuestas del cuestionario principal, dentro de la entrega de la dictaminación final
state: closed
date: 2026-12-04
owner: ai
parent: "[[task-204]]"
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[adr-0034]]"]
---

# Historial de cambios de las respuestas del cuestionario principal, dentro de la entrega de la dictaminación final

Hoy no se puede saber si la IES cambió una respuesta ni cuándo: la respuesta A no tiene fechas ni historia, cada guardado sobrescribe, y no hay librería de auditoría instalada; solo los estatus tienen bitácora (coordinador, 2 de diciembre, a la pregunta de Ricardo).

Ricardo primero lo quiso aparte: «Creo que sí necesitamos guardar el historial de cambios, pero esto anotémoslo como una tarea aparte porfa» (3 de diciembre). Después de ver que un dictamen borrado no dejaría rastro, lo metió en la entrega: P55, «De acuerdo, entra» (4 de diciembre). Por eso es hija del plan y no una task suelta.

De este historial depende que [[adr-0034]] no agregue columnas de autor y fecha al dictamen.

**La librería no está aceptada.** El coordinador propuso `django-simple-history`; Ricardo, P63: «Creo que podría ser, pero sabes... Me gustaría entender bien y a fondo que es esa librería en la sesión de implementación». Es dependencia nueva: necesita su sí, después de esa explicación.

## Criterios de aceptación

- [x] Ricardo recibió la explicación de la librería propuesta (y de las alternativas mantenidas) y decidió — `django-reversion` ([[adr-0039]])
- [x] Los cambios a las respuestas declaradas y a los dictámenes guardan quién, cuándo y el valor anterior — con una foto después de cada cambio de estatus, como corrigió Ricardo; los dictámenes que «Aprobar» borra sin un cambio de estatus intermedio no quedan, y Ricardo lo aceptó
- ~~Si no se adopta un historial que cubra autor y fecha del dictamen, se reabrió ese punto de adr-0034~~ — se adoptó; [[adr-0038]] cierra ese punto sin columnas de autor y fecha

## Cierre (2026-12-05)

Hecho en [[2026-12-04-sesion-implementacion-dictaminacion-final]]. La foto inicial de producción se toma en el deploy con `snapshot_answer_history` ([[task-218]]).
