---
type: decision
id: adr-0045
title: El dictamen va en la misma fila en los cinco tipos, la revisora sube o baja, y nada que guarde la IES borra un dictamen
state: accepted
date: 2026-12-07
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]"]
supersedes: "[[adr-0038]]"
affects: ["api/answer/models.py", "api/answer/rulings.py", "api/answer/group_validation.py", "api/api/views/answer/serializers.py", "nuxt/app/composables/useCpRulings.js"]
related: ["[[task-204]]", "[[adr-0044]]", "[[adr-0039]]"]
---

# El dictamen va en la misma fila en los cinco tipos, la revisora sube o baja, y nada que guarde la IES borra un dictamen

## Contexto y planteamiento del problema

[[adr-0038]] fijó dónde se guarda el dictamen y la interfaz de la revisora. Una de sus reglas venía de la sesión de diseño: si la IES cambia una respuesta dictaminada, el dictamen de esa fila se borra. Ricardo la había aprobado entonces (P52 de la sesión de diseño, [[2026-12-04-sesion-diseno-dictaminacion-final]]): «Sí, aunque sí se queda guardado eso en el historial, cierto?».

El 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]), al revisar las microdecisiones de los ejecutores, Ricardo dijo lo contrario (P6, 16:24, hora de México): «yo digo que a pesar de que la IES pida revisión, la revisora es la única que puede modificar los valores de la dictaminación, esos valores nunca se borran, una vez que algo entra como dictaminación, no importa qué haga la IES o qué cambie, la dictaminación es la que manda y se puede cambiar». El coordinador le puso las dos respuestas lado a lado (P9) y aclaró que el borrado solo podía ocurrir tras una reversión de la fase, el único momento en que la IES vuelve a tener en sus manos algo dictaminado. Este ADR reescribe [[adr-0038]] completo con lo vigente.

## Criterios de decisión

- Los de [[adr-0038]]: lo declarado no se pierde, un solo mecanismo para los cinco tipos, declarado y dictamen legibles lado a lado, todo nace aceptado y solo se toca lo que cambia.
- Una regla sin excepciones: el trabajo de la revisora no desaparece por algo que haga la IES.

## Opciones consideradas

Las de [[adr-0034]] y [[adr-0038]] siguen descartadas. Lo nuevo:

- **Lo de antes: cambiar la respuesta borra el dictamen de esa fila** (P52 de la sesión de diseño). Descartada; P9 (17:48 del 7 de diciembre): «Lo de hoy».
- **Que «Dictaminar» exija solo al menos un dictamen y los topes**, como estaba. Descartada con P15 (20:33): «1», para que «Aprobado» y «Resuelto por dictamen» signifiquen siempre bloque completo.

## Resultado

- **Campos de dictamen en la misma fila que la respuesta**, en los cinco tipos: institucionalización, instancias, sectorial (incluida la casilla «Cubierto por la planeación general»), planes y especial. La distribución de población queda fuera. El valor otorgado es el dictamen si existe y lo declarado si no, calculado en un solo lugar.
- **Vacío = se acepta lo declarado.** Un dictamen igual a lo declarado se guarda como vacío al escribirlo la revisora; un dictamen explícito sobre una pregunta sin respuesta cuenta como distinto. Nulo vale cero y se puede dictaminar.
- **Nada que guarde la IES borra un dictamen**, aunque cambie lo declarado. Si tras una reversión la IES cambia su respuesta, el dictamen se conserva, oculto para ella mientras no sea vigente ([[adr-0044]]), y la revisora lo ve junto al valor nuevo y decide. Un dictamen que queda igual a lo declarado deja de contar como dictamen: decisión del coordinador por la misma regla que la advertencia de «Aprobar» (solo cuenta lo que difiere), bajo el mandato de P11, «No dejemos NADA pendiente de Flow».
- **Al «Aprobar» un grupo se borran sus dictámenes**: lo hace la revisora y significa «lo declarado queda como bueno» (P56 de la sesión de diseño, «Sí que borre todo»).
- **La revisora puede subir o bajar** el número y quitar o agregar sectores; una medida sectorial puede quedar sin ningún sector (Rubén, relatado por Ricardo, P7 de la sesión de implementación). Topes: los mismos de la captura de la IES (no más instancias ni planes que lo declarado en información base; «cumplen» no mayor que el total). Un valor por arriba del tope se guarda, pero bloquea «Dictaminar» y «Aprobar» hasta corregirlo, y también los bloquea una pregunta sin valor otorgado (P10 y P15). Los topes no se validan al guardar, solo al marcar «Completado», «Aprobar» o «Dictaminar»; por eso las salidas de la fase revisan todo el grupo.
- **Interfaz de la revisora en la fase**, como en [[adr-0038]]: «Declarado» con un solo encabezado arriba, y a la derecha «Dictamen a aplicar», con un select por fila cuyo valor nulo dice «Se acepta»; en los tipos numéricos el dictamen va en una segunda fila; en sectorial, «☑ Agregar» / «☐ Quitar»; la tarjeta se ensancha; los dictámenes se guardan solos.
- **Lo que ve la IES** con dictamen vigente: la columna «Dictamen» junto a «Declarado», con «Se aceptó» en gris en las filas sin cambio.
- **Etiquetas** «Declarado» y «Dictamen»; **unicidad por grupo y pregunta**; **sin columnas de autor y fecha**, porque el historial guarda quién y cuándo ([[adr-0039]]).

### Consecuencias

- **Bueno:** el dictamen manda sin excepciones; la IES no puede deshacer el trabajo de la revisora ni por accidente.
- **Malo:** tras una reversión la revisora puede encontrar dictámenes viejos junto a respuestas nuevas y tiene que decidir sobre ellos. Los dictámenes que «Aprobar» borra no quedan en el historial ([[adr-0039]]).

### Cómo se comprueba

Campos de dictamen en `api/answer/models.py`; valor otorgado, normalización y vigencia en `api/answer/rulings.py`; topes y valor por pregunta en `api/answer/group_validation.py`; interfaz en `nuxt/app/composables/useCpRulings.js`. Pruebas en `RulingWritesTests` y `RulingHooksTests` de `api/answer/test_final_ruling.py` y en `nuxt/e2e/cp-final-ruling.test.ts`.

## Más información

[[adr-0038]] (versión anterior), [[adr-0034]], [[adr-0044]], [[adr-0039]], [[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]].
