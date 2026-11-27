---
type: decision
id: adr-0029
title: La calificación de buenas prácticas sigue el turno de revisión en el servidor, también para las cuentas admin
state: accepted
date: 2026-11-27
origin: ricardo
deliberation: confirmed
rationale: recorded
source: ["[[2026-11-27-sesion-mantenimiento-del-grafo]]"]
affects: ["api/api/views/example/serializers.py", "api/example/tests.py"]
related: ["[[adr-0026]]", "[[adr-0023]]", "[[task-198]]"]
---

# La calificación de buenas prácticas sigue el turno de revisión en el servidor, también para las cuentas admin

## Contexto y planteamiento del problema

[[adr-0026]] puso bajo turno la escritura de contenido de buenas prácticas en el servidor y la nota privada por criterio, pero dejó fuera la calificación: entre sus consecuencias malas dice que `final_option` y `final_value` no se bloquean por turno y que una revisora puede recalificar un envío finalizado. La pregunta llegó a la ronda de decisiones de una línea del 2026-11-27: «¿La calificación de buenas prácticas se bloquea por turno, igual que la nota privada de la revisora?».

## Criterios de decisión

- Que una calificación cerrada no cambie sin rastro.
- Que haya una salida para corregir fuera de turno.

## Opciones consideradas

- **Bloquear por turno**, como la nota privada.
- **Dejarla libre**, como estaba.

## Resultado

Se eligió **bloquear**. Recomendación del coordinador, «Bloquear; para corregir fuera de turno está la válvula de admin», y Ricardo la pasó tal cual. `check_review_turn` (`api/api/views/example/serializers.py`) extiende el candado de la nota privada a `final_option` y `reviewers` del criterio y a `final_value` de la práctica: fuera del turno de revisión, 403; reenviar el mismo valor pasa, porque el formulario reenvía campos sin cambio. Aplica también a las cuentas admin, igual que la nota privada; lo fuera de turno se corrige con la válvula de [[adr-0023]].

En el mismo diff, sin decisión aparte porque era de un solo camino: el campo `survey` del paquete de buenas prácticas pasó a solo lectura, que es el otro hueco que [[adr-0026]] nombraba (una IES podía mover su paquete a otra encuesta por API).

### Consecuencias

- **Bueno:** una calificación de un envío fuera de revisión ya no cambia desde el dashboard ni por API.
- **Malo:** un admin que quiera corregir una calificación fuera de turno tiene que pasar por la válvula; el mensaje de error es uno solo para calificación y nota.
- **Malo:** el paquete sigue sin candado de turno para la IES en sus demás campos ([[task-198]], segunda casilla).

### Cómo se comprueba

`GradingTurnLockTests` en `api/example/tests.py`: `final_option` y `final_value` fuera de turno dan 403 y reenviar el mismo valor pasa. El ejecutor neutralizó el candado, vio fallar las pruebas (también la existente de la nota) y lo restauró.
