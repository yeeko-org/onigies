---
type: decision
id: adr-0041
title: Editar algo completado lo regresa a captura, en las tres secciones
state: accepted
date: 2026-12-05
origin: ricardo
deliberation: confirmed
rationale: recorded
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
affects: ["api/flow/models.py", "api/flow/seed.py", "api/flow/services.py"]
related: ["[[task-204]]"]
---

# Editar algo completado lo regresa a captura, en las tres secciones

## Contexto y planteamiento del problema

El catálogo de estatus marca «Completado» y «Ajustes atendidos» como editables para la IES mientras la raíz no se haya enviado, en cuestionario, buenas prácticas e información base. Está a propósito: si la IES marca completado por error, no tiene otro camino para corregir, porque desde «Completado» solo se mueve la revisora. El hueco, que reportó un ejecutor: la IES podía vaciar un grupo ya «Completado» y enviar el eje, porque la completitud solo se revisa al marcar.

## Criterios de decisión

Ricardo, P50 (22:02 del 4 de diciembre, hora de México): «La IES no debería poder modificar de ninguna manera algo completado».

## Opciones consideradas

- **Quitar la edición** de lo completado y darle a la IES una acción para regresarlo a captura antes de enviar (opción 1 del coordinador).
- **Volver a revisar la completitud al enviar el eje** (primera pregunta del coordinador, P50).

## Resultado

**Editar algo completado lo regresa a captura**, en las tres secciones: al guardar un cambio real, el grupo (o la práctica, en buenas prácticas) vuelve solo a «En llenado», «En ajustes» o «Borrador», según la ronda, y la IES tiene que volver a marcarlo completado, momento en que se revisa otra vez que esté completo. Propuesta del coordinador (opción 2), elegida por Ricardo, P55: «Me gusta la 2».

Se implementó con un campo del catálogo, `on_save`, que dice a qué estatus pasa un objeto al guardarse, y que también hace automático el paso a «En ajustes» al primer guardado de una ronda de ajustes (P49, «Sí hazlo automático»). El campo anterior, `auto_on_first_save`, se retiró. Subir un adjunto no regresa a captura.

El porqué es del coordinador, aceptado por Ricardo: no agrega botones, y lo completado nunca queda distinto de lo que se revisó al marcarlo.

### Consecuencias

- **Bueno:** lo completado siempre es lo que pasó la revisión de completitud.
- **Malo:** un retoque menor obliga a volver a marcar. Cambia lo que la IES vive en la pantalla: va en el aviso a las IES.

### Cómo se comprueba

`Status.on_save` en `api/flow/models.py` y su valor por estatus en `api/flow/seed.py`; `SaveStatusTests` en `api/answer/test_flow_dead_ends.py`.

## Más información

[[2026-12-04-sesion-implementacion-dictaminacion-final]].
