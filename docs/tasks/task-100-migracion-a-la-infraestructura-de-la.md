---
type: task
id: task-100
title: Migración a la infraestructura de la UNAM
state: open
date: 2026-08-11
owner: ricardo
source: ["[[2026-08-11-reunion-con-ruben-sobre-la-informacion-base]]"]
---

# Migración a la infraestructura de la UNAM

Raíz nueva para lo que hasta hoy solo vivía en el roadmap del skill `deployment`, que se declara a sí mismo un esqueleto. La reunión del 11 de agosto le puso contenido.

Estado que hereda: el servidor actual es de 2018 —ocho años— y está obsoleto, con acceso de Ricardo; **no hay trámite abierto para uno nuevo**; mientras tanto la plataforma vive en un servidor de Yeeko, con respaldo diario de la base retenido siete días. Ricardo evalúa el riesgo real: no el colapso de la base —está en AWS y es estable— sino el borrado accidental por una persona usuaria, el único caso en que la ventana de siete días ha servido de verdad. Rubén subrayó que el periodo más vulnerable es el actual, con la estructura de la base todavía cambiando y datos reales entrando en paralelo.

> **Corrección del 2026-09-11.** Esta task nació diciendo que «el trámite del nuevo lo inició Sandy y Nazul podría ayudar a avanzarlo». Ninguna de las dos cosas sirve hoy: la solicitud que inició Sandy es la de la máquina virtual del **STIG** —otro proyecto de la misma CIGU, con repo propio en `~/dev/unam/stig` y completamente independiente de este—, y **Nazul Valencia ya no trabaja en la CIGU**. Para ONIGIES no hay solicitud de servidor, ni reunión con Cómputo UNAM, ni interlocutor en la DGTIC ([[task-102]]). Quien levanta los tickets del lado de la entidad es **Carlos Gutiérrez**, titular del área TIC de la CIGU: [[interlocucion-con-la-cigu]].

**Por qué no hay ADR todavía.** La preferencia de Ricardo es que sea un servidor nuevo y no el mismo que gestionó Sandra —la máquina virtual del STIG—, porque serían proyectos distintos con entornos distintos aunque ambos de la CIGU, pero condicionada: «pero preguntamos». La decisión se toma con la respuesta de Cómputo en la mano.

Hijas: [[task-95]] y [[task-103]] (la decisión de servidor y respaldos). Desde el 2026-11-27 los respaldos temporales del servidor ([[task-25]]) están en [[task-4]], y la reunión con Cómputo ([[task-102]]), que espera la gestión de Rubén, es una línea de la agenda con Rubén, [[task-165]].

**Dato sin verificar (2026-11-26).** El host SSH de onigies/observatoria en la UNAM sería `cig@132.247.22.53:2248`, la misma máquina que la producción de STIG. Sale de un perfil de Bitvise (`~/Descargas/unam-stig.tlp`) y nunca se ha probado: es una pista, no un procedimiento.

## Criterios de aceptación

- [ ] El API corre en infraestructura de la UNAM y no en el servidor de Yeeko
- [ ] El dominio onigies.unam.mx sirve el sistema nuevo sin el puente temporal a Netlify
- [ ] Hay una política de respaldos escrita y funcionando en el servidor destino
