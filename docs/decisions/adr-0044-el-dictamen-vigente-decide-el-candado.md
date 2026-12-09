---
type: decision
id: adr-0044
title: La dictaminación final es una fase del eje, y el «dictamen vigente» decide qué ve la IES, cuándo nada le regresa y cuándo la fase se revierte
state: accepted
date: 2026-12-07
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]"]
supersedes: "[[adr-0035]]"
affects: ["api/flow/seed.py", "api/answer/final_ruling.py", "api/answer/flow_rules.py", "api/answer/rulings.py", "api/answer/group_validation.py", "nuxt/app/composables/flowRules.js", "nuxt/app/components/dashboard/answer/capture/CpAxisCapture.vue"]
related: ["[[task-204]]", "[[task-218]]", "[[adr-0036]]", "[[adr-0045]]", "[[adr-0046]]", "[[adr-0047]]"]
---

# La dictaminación final es una fase del eje, y el «dictamen vigente» decide qué ve la IES, cuándo nada le regresa y cuándo la fase se revierte

## Contexto y planteamiento del problema

[[adr-0035]] fijó la fase de dictaminación final el 5 de diciembre. En la sesión del 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]), abierta para el deploy, Ricardo pidió cerrar todo lo que quedaba del flujo antes de desplegar, y tres cosas cambiaron partes de ese texto:

- **El candado se decidía con tres criterios parecidos.** «Requiere ajustes» se rechazaba si algo del eje estaba en «Resuelto por dictamen» (por el nombre del estatus actual), la IES veía dictámenes de grupos que «llegaron alguna vez» a ese estatus (por la historia), y al cerrar un hueco del único bloque dictaminado se agregó un tercer caso. Ricardo, P11 (19:57 del 7 de diciembre, hora de México): «Cuál es la solución menos "harcodeada"? La solución realmente definitiva y la que debe ser, cuál? No dejemos NADA pendiente de Flow, nada nada (aunque no alcancemos a hacer el deploy en esta sesión)».
- **«Aprobar» dentro de la fase no revisaba topes ni respuestas faltantes**, y como borra los dictámenes publicaría lo declarado aunque rebasara un tope o estuviera incompleto.
- **La auditoría del seed (quinta corrida) encontró dos familias de estados** en las que, tras revertir una fase iniciada sobre un eje que ya tenía un cierre por dictamen, un dictamen vigente quedaba en manos de la IES. La causa: la reversión regresa los estatus pero conserva los dictámenes a medio modificar.

Este ADR reescribe [[adr-0035]] completo con lo vigente.

## Criterios de decisión

- Los de [[adr-0035]]: aprobar lo que está bien cuesta un clic, el dictamen no convive con una respuesta que la IES edita, ningún estado sin salida, y la fase no se lee como castigo (Rubén).
- Una sola definición para cada concepto, no listas de nombres de estatus ni casos especiales (P11).
- Lo dictaminado nunca está en manos de la IES. Ricardo, P6 (16:24): «la revisora es la única que puede modificar los valores de la dictaminación, esos valores nunca se borran, una vez que algo entra como dictaminación, no importa qué haga la IES o qué cambie, la dictaminación es la que manda y se puede cambiar».
- «Aprobado» significa lo mismo por cualquier puerta.

## Opciones consideradas

Las de [[adr-0031]] y [[adr-0035]] siguen descartadas por las mismas razones. Lo nuevo:

- **Candado permanente tras cualquier cierre por dictamen** (opción 1 de P11, recomendada por el coordinador porque era lo construido y auditado). Descartada: Ricardo pidió la solución «menos hardcodeada» y el coordinador propuso leer un solo hecho, si el eje tiene algún dictamen vigente; P11 (20:33): «De acuerdo».
- **«Aprobar» en la fase validando solo topes** (P10, «Sí», 17:48). Extendida por P15: la opción 2, que la revisora pudiera aprobar un bloque incompleto dentro de la fase, se descartó.
- **Que la reversión restaure los dictámenes a como estaban al iniciar la fase** (opción 2 de P18): la revisora perdería lo editado y es código nuevo sobre el historial. **Aceptar el defecto como raro** (opción 3). Descartadas; P18 (21:44): «opción 1».
- **Aceptar que, tras revertir una segunda dictaminación, la IES vea los valores modificados en la fase revertida** (P6 de la primera ronda, opción 1). Quedó absorbida por la regla de la reversión: esa fase ya no se revierte.

## Resultado

- **«Aprobado» sobrevive** como cierre normal de grupo, observable y eje, y significa que se acepta lo declarado tal cual.
- **La dictaminación final es una fase del eje**, «En dictaminación final», en eje, observable y grupo, en turno de la revisora; acción «Iniciar dictaminación final». Cualquier revisora la inicia desde cualquier estatus del eje, sin requisito de fecha límite, con aviso claro y motivo obligatorio, protegido contra borrado. Se entra por una acción de dominio que mueve a la fase el eje y cada observable y grupo no resuelto; «Aprobado», «Resuelto por dictamen» y «Sin la medida» no se tocan. La IES recibe correo con el motivo.
- **Dictamen vigente**, el único criterio: un grupo tiene dictamen vigente si guarda algún dictamen distinto de lo declarado y llegó a «Resuelto por dictamen» en una fase que ninguna reversión deshizo, sin una aprobación posterior que lo borrara. Es la misma definición para lo que ve la IES y para el candado.
- **Dos salidas del grupo en la fase**, las dos con el bloque completo y dentro de los topes por cualquier puerta (menú o válvula de administración): «Aprobar» → «Aprobado» exige lo declarado completo y dentro de topes, borra los dictámenes del grupo y advierte solo si alguno difiere de lo declarado; «Dictaminar» → «Resuelto por dictamen» exige al menos un dictamen distinto, un valor otorgado (declarado o dictaminado) en cada pregunta y dentro de topes, y comentario obligatorio protegido. Ricardo, P15 (20:33): «1». El menú de la revisora muestra ambas bloqueadas de antemano con su motivo. Observable y eje quedan «Resuelto por dictamen» solo si al menos un hijo lo está. **Nota (2026-12-08):** hasta ese día la válvula de administración se saltaba las revisiones de «Dictaminar»; las exige desde `f50d70c` (rama `valvula-reglas-de-entrada`), por decisión de Ricardo anotada en [[adr-0023]].
- **Mientras algún grupo del eje tenga dictamen vigente, nada regresa a la IES**: «Requiere ajustes» se rechaza (regla de entrada `nothing_ruled_in_axis`). La IES puede pedir nueva revisión desde un bloque, y la revisora tiene tres respuestas: mantener el cierre, aprobar lo declarado en ese bloque (su dictamen se descarta y, si ya no queda ningún dictamen vigente, el eje se comporta como cualquier eje aprobado) o volver a iniciar la dictaminación final. Solo la revisora levanta el candado, al aprobar. Un eje que cerró en «Aprobado», sin dictamen vigente, conserva su reajuste normal ([[adr-0036]]).
- **Lo que ve la IES:** los dictámenes de un grupo solo si tiene dictamen vigente, y nunca mientras el grupo esté en la fase.
- **Revertir la fase:** solo cuentas de administración, desde el menú de estatus del eje, mientras el eje sigue en la fase, y **solo si ningún grupo del eje tenía dictamen vigente al iniciarla**. Sirve para deshacer una dictaminación iniciada por error sobre un eje nunca cerrado por dictamen; una fase iniciada tras un reajuste se cierra desde la fase, con «Dictaminar» o «Aprobar». Deshace todo lo que el inicio movió, leyendo sus eventos; los dictámenes capturados se conservan. Cuando no procede, administración ve la acción bloqueada con el motivo: «Este eje ya tenía respuestas con un dictamen vigente cuando se inició la dictaminación final, así que no se revierte. Ciérrala desde la fase: «Dictaminar» para mantener el cierre por dictamen o «Aprobar» para aceptar lo declarado.»
- **Cómo lee el código «dictamen vigente al iniciar la fase»** (convención del ejecutor, no decisión de Ricardo): la regla revisa si el dictamen estaba formalizado antes del inicio de la fase, no si estaba formalizado y además era distinto de lo declarado. Las filas no conservan lo que estaba vigente al inicio, porque dentro de la fase la revisora puede vaciar el dictamen. La búsqueda HR de la auditoría del seed no encontró ningún estado alcanzable en que las dos lecturas den resultados distintos.
- **Sin rojo ni símbolos negativos en los estatus de la fase**, como en [[adr-0035]]: azul con `rate_review` para «En dictaminación final» y verde oscuro con `verified` para «Resuelto por dictamen». El texto de ayuda de «Resuelto por dictamen» le habla a la IES de «tú», como el resto del catálogo: «Resuelto por dictamen. No te preocupes por no haberlo cerrado: …». Ricardo, P3 (15:28): «Alinearlo al resto de mensajes, tú resuelve».

El porqué de la fase y de que nada regrese a la IES es el de [[adr-0035]] (P42 de la sesión de implementación: «La IES realmente no tiene "en sus manos" lo que tiene dictamen»). El porqué del dictamen vigente es P11. El porqué de la reversión condicionada lo dio el coordinador y Ricardo lo eligió (P18): ataca la causa con una regla, no borra nada y respeta que los dictámenes capturados se conserven.

### Consecuencias

- **Bueno:** un solo concepto decide tres cosas. La sexta corrida de la auditoría dio cero estados sin salida y cero ejes que no puedan cerrarse en los nueve escenarios, incluidos los tres con reversiones (el mayor, 2 975 732 estados), cero casos de dictamen vigente en manos de la IES en las 12 búsquedas, y cero diferencias entre modelo y motor en 21 860 estados.
- **Malo:** una IES en desacuerdo con un dictamen depende de que la revisora apruebe o reinicie la fase. Una dictaminación iniciada tras un reajuste ya no se puede revertir aunque se haya iniciado por error: se cierra desde la fase.
- **Sin validar por Rubén:** quitar la devolución a la IES, el dictamen vigente, las tres respuestas ante un reajuste y la reversión condicionada se decidieron después de su validación del 4 de diciembre ([[task-165]]).
- **No verificado a mano:** la reversión bloqueada solo está probada con el backend simulado en Playwright, no en navegador contra el API real.

### Cómo se comprueba

`ruling_in_force` y `rulings_visible` en `api/answer/rulings.py`; `nothing_ruled_in_axis` en `api/answer/flow_rules.py` y su gemela en `nuxt/app/composables/flowRules.js`; `revert_rule_errors` en `api/answer/final_ruling.py` y `revert_errors` en el payload del eje. Pruebas en `RevertFinalRulingTests`, `RulingHooksTests` y `StuckAxisRegressionTests` de `api/answer/test_final_ruling.py`, en `api/answer/test_flow_dead_ends.py` y en `nuxt/e2e/cp-final-ruling.test.ts`; la auditoría, en `api/.claude/seed-audit/` (corrida 6).

## Más información

[[adr-0035]] (versión anterior), [[adr-0031]], [[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]], [[task-204]].
