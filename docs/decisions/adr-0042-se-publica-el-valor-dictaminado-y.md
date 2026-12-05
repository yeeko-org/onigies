---
type: decision
id: adr-0042
title: Se publica el valor dictaminado y un eje no se publica hasta que todos sus grupos cierren
state: accepted
date: 2026-12-05
origin: ricardo
deliberation: confirmed
rationale: recorded
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
affects: ["api/answer/rulings.py", "api/flow/seed.py"]
related: ["[[task-165]]", "[[adr-0038]]"]
---

# Se publica el valor dictaminado y un eje no se publica hasta que todos sus grupos cierren

## Contexto y planteamiento del problema

La sesión de diseño dejó dos puntos metodológicos para la agenda con Rubén ([[task-165]], «Revisión de ejes»): cuando exista publicación, qué valor se publica de una respuesta dictaminada, y cuánto vale un grupo que nunca se cerró al final del periodo. Hoy no existe ningún cálculo ni publicación, así que no generan código; quedan como decisión escrita para cuando existan.

## Criterios de decisión

- No exponer en público el desacuerdo entre la IES y la revisora.
- No premiar lo que nadie revisó ni castigar a la IES por un retraso que puede ser de la revisión.

## Opciones consideradas

Qué se publica (P19): lo declarado, lo dictaminado o ambos. Cuánto vale un grupo sin cierre (P20): lo declarado, cero, o todavía nada.

## Resultado

- **Hacia afuera se publica el valor dictaminado**: el dictamen si existe y lo declarado si no. Dentro de la plataforma la IES y la CIGU siguen viendo los dos, y las exportaciones internas llevan los dos. Propuesta del coordinador; Ricardo, P19: «sí tu propuesta, obvio».
- **Un eje no se publica hasta que todos sus grupos estén cerrados** («Aprobado», «Resuelto por dictamen» o «Sin la medida»). La dictaminación final es el mecanismo para forzar ese cierre, así que la pregunta de cuánto vale un grupo sin cierre desaparece. El grupo que la IES nunca contestó, sin respuesta y sin dictamen, vale cero. Propuesta del coordinador (opción 3); Ricardo, P20: «La opción 3, pero ya funciona así el motor y todo, no?». El catálogo ya marca «Aprobado» como publicable y «Resuelto por dictamen» lleva la misma marca.

El porqué es del coordinador, aceptado por Ricardo: para eso existe la revisión, y publicar los dos valores expone el desacuerdo.

### Consecuencias

- **Bueno:** la publicación lee una sola regla; nada a medias se publica.
- **Malo:** un eje que nadie cierra no se publica nunca.
- **Rubén:** validó que el bloque nunca contestado vale cero; no consta si la regla de publicación fue parte de lo que Ricardo le planteó.

### Cómo se comprueba

Cuando exista el cálculo: la función única de valor otorgado de `api/answer/rulings.py` y la marca de publicable del catálogo en `api/flow/seed.py`.

## Más información

[[task-165]], [[adr-0038]], [[2026-12-04-sesion-implementacion-dictaminacion-final]].
