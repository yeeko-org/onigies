---
type: decision
id: adr-0047
title: El «No» de la pregunta inicial pasa siempre con el eje abierto y en turno de la IES, con advertencia cuando había una respuesta previa
state: accepted
date: 2026-12-07
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]"]
affects: ["api/answer/services.py", "nuxt/app/components/dashboard/answer/capture/CpObservablePanel.vue"]
related: ["[[task-218]]", "[[adr-0036]]", "[[adr-0046]]"]
---

# El «No» de la pregunta inicial pasa siempre con el eje abierto y en turno de la IES, con advertencia cuando había una respuesta previa

## Contexto y planteamiento del problema

Cuando la IES contesta «No» a la pregunta inicial de un observable, el observable y sus bloques pasan a «Sin la medida» y el observable vale cero. Hasta el 7 de diciembre el servidor rechazaba ese «No» cuando algo del observable «ya había pasado por revisión» (bandera de catálogo `review_started`), y eso dejaba dos casos en [[task-218]]:

- **Punto 1:** por un camino de nueve pasos (reabrir en una ronda de ajustes un bloque aprobado, posponerlo, posponer el observable) la IES llegaba al «No» y anulaba lo aprobado.
- **Punto 9:** con el observable «En revisión preliminar», la IES tenía que editar un bloque para cancelar la solicitud antes de poder contestar «No», con un mensaje confuso.

Ricardo preguntó primero por el punto 1 (15:28 del 7 de diciembre, hora de México): «No debería poder posponer algo aprobado, hoy lo permite? En todo caso pasar de "aprobado" a "en llenado" o algo así». Con la explicación del coordinador cambió el planteamiento (P3 de la segunda ronda, 16:24): «No es más fácil simplemente permitir siempre el "no" con una advertencia clara que si la IES acepta, pues ya es su problema?».

El coordinador verificó tres hechos en el código antes de recomendarlo: el «No» no borra nada (respuestas, adjuntos y comentarios se conservan; solo cambian los estatus y el observable vale cero); volver a «Sí» recupera las respuestas pero no los estatus (los bloques con captura regresan a «En llenado», incluidos los que la revisora ya había aprobado); y no existía ninguna advertencia.

## Criterios de decisión

- Menos candados y menos mensajes confusos.
- Que la IES sepa lo que pierde antes de hacerlo.
- Lo cerrado sigue cerrado: con el eje enviado o cerrado, la respuesta inicial no cambia ([[adr-0036]]).

## Opciones consideradas

- **Que el rechazo del «No» lea el historial de eventos** (opción a del punto 1). No se eligió.
- **Prohibir posponer un bloque aprobado que se reabrió** (opción c del punto 1, recomendada por el coordinador como «un bloque que alguna vez fue aprobado no se puede posponer»). Ricardo, P1 de la segunda ronda: «Dejémoslo así». El coordinador lo leyó como «sin candado para posponer» y le pidió corregirlo si era al revés; Ricardo no lo corrigió y aprobó el alcance (P7).
- **Quitarle al estatus de revisión preliminar la marca de «ya pasó por revisión»** (opción b del punto 9). Absorbida por esta decisión.
- **El «No» siempre, con advertencia** (idea de Ricardo, P3). Elegida.

## Resultado

- **Con el eje abierto y en turno de la IES, el «No» pasa siempre**, aunque haya bloques ya aprobados o el observable espere su revisión preliminar. Ricardo, P7 (17:48): «Correcto, pero algo más: la advertencia debe aparecer solo si el valor previo no era "null"».
- **Con el eje enviado o cerrado sigue sin poder cambiarse**, como fijó [[adr-0036]].
- **Advertencia antes de mandar el «No», solo cuando la pregunta ya tenía respuesta.** Su texto, aprobado por Ricardo (P8, «De acuerdo»): «Al indicar que no cuentas con la medida, el observable y todos sus bloques pasan a «Sin la medida» y el observable vale cero. Tus respuestas se conservan, pero dejan de contar. Si después vuelves a «Sí», los bloques regresan a «En llenado» y la revisión tendrá que aprobarlos de nuevo. ¿Quieres continuar?»
- **Sin candado para posponer un bloque reabierto** (punto 1): el camino deja de importar porque el «No» ya no depende de lo revisado.
- **Un bloque «Pospuesta» no tiene regreso a «En llenado»:** sí se edita, y guardar no lo mueve; la IES lo marca completado. Ricardo lo preguntó en P1 de la segunda ronda y quedó como estaba.

### Consecuencias

- **Bueno:** se van tres candados y dos mensajes confusos; los puntos 1 y 9 de [[task-218]] dejan de existir.
- **Malo:** la IES puede anular con un «No» lo que la revisora ya aprobó, mientras el eje esté en su turno; si vuelve a «Sí», todo se revisa de nuevo. La advertencia es la única protección.

### Cómo se comprueba

`set_init_value` en `api/answer/services.py`; la confirmación en `nuxt/app/components/dashboard/answer/capture/CpObservablePanel.vue`. Pruebas en `NoDoorAndPreliminaryTests` de `api/answer/test_flow_dead_ends.py` e `InitValueTests` de `api/answer/tests.py`.

## Más información

[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]], [[task-218]], [[adr-0036]].
