---
type: decision
id: adr-0030
title: "Ninguna institución precarga «¿es centralizada?» en las encuestas: la IES la contesta siempre"
state: accepted
date: 2026-11-27
origin: ricardo
deliberation: dialogued
rationale: not-recorded
source: ["[[2026-11-27-sesion-mantenimiento-del-grafo]]"]
affects: ["api/ies/models.py", "api/survey/tests.py", "api/answer/management/commands/provision_cp_responses.py"]
related: ["[[task-148]]", "[[adr-0012]]"]
---

# Ninguna institución precarga «¿es centralizada?» en las encuestas: la IES la contesta siempre

## Contexto y planteamiento del problema

`Institution.save` corría `_preload_centralized`, que en cada encuesta de la institución llenaba la respuesta general «forma de gobierno centralizada» con el valor del catálogo cuando estaba vacía. Nunca pisaba una respuesta capturada, pero escribía en encuestas que ya estaban en manos de la IES: si la había dejado vacía a propósito, un guardado del catálogo se la llenaba sin aviso. Por eso el deploy del 10 de septiembre se corrió sin `--sync-institutions`, y Ricardo dijo entonces: «No deberíamos modificar is_centralized en ningún sentido, ya hay IES que han respondido» ([[task-148]]).

## Criterios de decisión

- No escribir en encuestas vivas.
- Si se pierde o no un dato que el catálogo ya conoce.

## Opciones consideradas

- **Precargar solo cuando la encuesta nace** (periodo o institución nueva): unas cinco líneas; la IES recibe el dato sugerido y no se tocan encuestas vivas. Era la recomendación del coordinador.
- **No precargar nunca y borrar el método**: la IES lo contesta siempre; se pierde el dato sugerido.

## Resultado

Se eligió **no precargar nunca**: Ricardo, «D6. Opción 2», en contra de la recomendación. Se borró `_preload_centralized` y su llamada; `load_questionnaire --sync-institutions` se quedó, porque también rellena estructura faltante de Generales. No se tocó ningún dato: las respuestas existentes se quedan como están.

**Porqué no registrado**: Ricardo eligió la opción 2 sin decir por qué; la frase de septiembre explica por qué no tocar encuestas vivas, que las dos opciones cumplían.

### Consecuencias

- **Bueno:** ningún guardado del catálogo escribe en una encuesta.
- **Malo:** las encuestas nuevas nacen sin el dato que el catálogo ya conoce; la IES lo captura a mano.

### Cómo se comprueba

`NoCentralizedPreloadTests` en `api/survey/tests.py`: crear y volver a guardar una institución con `is_centralized=True` no crea respuesta.
