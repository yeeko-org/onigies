---
type: decision
id: adr-0038
title: El dictamen va en la misma fila en los cinco tipos, la revisora sube o baja, y la tarjeta muestra «Declarado» y «Dictamen a aplicar»
state: superseded
date: 2026-12-05
origin: ricardo
deliberation: dialogued
rationale: recorded
superseded-by: "[[adr-0045]]"
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
supersedes: "[[adr-0034]]"
affects: ["api/answer/models.py", "api/answer/rulings.py", "api/api/views/answer/serializers.py", "nuxt/app/composables/useCpRulings.js"]
related: ["[[task-204]]", "[[adr-0035]]", "[[adr-0039]]"]
---

# El dictamen va en la misma fila en los cinco tipos, la revisora sube o baja, y la tarjeta muestra «Declarado» y «Dictamen a aplicar»

## Contexto y planteamiento del problema

[[adr-0034]] fijó dónde se guarda el dictamen de la revisora: en la misma fila que la respuesta, con vacío como «se acepta lo declarado». Dejó tres cosas por cerrar en la implementación: la interfaz de la revisora, los límites en los tipos numéricos y sectorial (esperaban a Rubén), y las columnas de autor y fecha, provisionalmente fuera mientras se decidía el historial. Este ADR reescribe [[adr-0034]] completo con lo vigente.

## Criterios de decisión

- Los de [[adr-0034]]: lo declarado no se pierde, un solo mecanismo para los cinco tipos, declarado y dictamen legibles lado a lado.
- En la tarjeta, que todo nazca aceptado y solo se toque lo que cambia (idea de Ricardo del 3 de diciembre).

## Opciones consideradas

Las de [[adr-0034]] siguen descartadas (sobrescribir la respuesta, segunda fila de la revisora, tabla aparte, nulos a cero, valoración obligatoria). Lo nuevo:

- **El mismo control editable para la revisora durante la fase**, con la fila cambiada teñida y una etiqueta «Declarado: Sí» (propuesta del coordinador, P23). Ricardo: «no me gusta tu propuesta para Institucionalización», y propuso el select a la derecha.
- **Botones «Quitar» o «Agregar» por sector en lugar del select** (P32). Ricardo: «Mantener el select».
- **Guardar los dictámenes con un botón por grupo** (P33). Ricardo: «Que se guarden solos».
- **Nombre del valor nulo:** «Acreditado» (idea de Ricardo), «Sin cambio» o «Se acepta lo declarado». Ricardo, P30: «"Se acepta"».
- **Columnas de autor y fecha en la fila.** Ya no hacen falta: el historial guarda quién y cuándo ([[adr-0039]]).

## Resultado

- **Campos de dictamen en la misma fila que la respuesta**, en los cinco tipos: institucionalización, instancias, sectorial (incluida la casilla «Cubierto por la planeación general»), planes y especial. La distribución de población queda fuera. El valor otorgado es el dictamen si existe y lo declarado si no, calculado en un solo lugar.
- **Vacío = se acepta lo declarado.** Un dictamen igual a lo declarado se guarda como vacío; un dictamen explícito sobre una pregunta sin respuesta cuenta como distinto (P4, «Sí confirmo»). Nulo vale cero y se puede dictaminar.
- **La revisora puede subir o bajar** el número y quitar o agregar sectores; una medida sectorial puede quedar sin ningún sector. Lo contestó Rubén y Ricardo lo recordó (P7): «sí se puede "subir", no solo bajar; una medida sectorial **sí** puede quedar sin ningún sector acreditado». Topes: los mismos de la captura de la IES (no más instancias ni planes que lo declarado en información base; «cumplen» no mayor que el total). Un valor por arriba del tope se guarda, pero bloquea «Dictaminar» hasta corregirlo (decisión del coordinador, para no romper el guardado automático).
- **Interfaz de la revisora en la fase** (P23 y P30 a P34): la columna «Declarado» con un solo encabezado arriba, y a la derecha la columna «Dictamen a aplicar», con un select por fila cuyo valor nulo dice «Se acepta» y siempre está en la lista para deshacer. Las opciones excluyen el valor declarado. «Sin respuesta» en gris oscuro cuando el control está en solo lectura y vacío. En los tipos numéricos el dictamen va en una segunda fila bajo lo declarado. En sectorial, «☑ Agregar» / «☐ Quitar». La tarjeta se ensancha para la revisora en la fase (P31). Los dictámenes se guardan solos.
- **Lo que ve la IES** con el grupo resuelto: la columna «Dictamen» junto a «Declarado», con «Se aceptó» en gris en las filas sin cambio (P34).
- **Etiquetas:** «Declarado» y «Dictamen», en lugar de «Valor declarado» y «Valor acreditado». Ricardo le dijo a Rubén que «acreditación» casi desaparece en favor de «dictaminación».
- **Unicidad por grupo y pregunta**, en la misma migración.
- **Si la IES cambia una respuesta dictaminada**, el dictamen de esa fila se borra al guardar un valor distinto; si solo sube evidencia, se conserva. **Al «Aprobar»** un grupo se borran sus dictámenes.
- **Sin columnas de autor y fecha:** el punto provisional de [[adr-0034]] se cierra con el historial de [[adr-0039]].

### Consecuencias

- **Bueno:** un solo mecanismo de lectura; la revisora solo toca lo que cambia.
- **Malo:** los dictámenes que «Aprobar» borra no quedan en el historial ([[adr-0039]]).

### Cómo se comprueba

Campos de dictamen en `api/answer/models.py`; valor otorgado y visibilidad en `api/answer/rulings.py`; interfaz en `nuxt/app/composables/useCpRulings.js`. Pruebas en `RulingWritesTests` y `RulingHooksTests` de `api/answer/test_final_ruling.py` y en `nuxt/e2e/cp-final-ruling.test.ts`.

## Más información

[[adr-0034]] (versión anterior), [[adr-0035]], [[adr-0039]], [[2026-12-04-sesion-implementacion-dictaminacion-final]].
