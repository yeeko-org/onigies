---
type: decision
id: adr-0032
title: La raíz gobierna las transiciones de los dos lados, en el núcleo del motor de flujo y en las tres secciones
state: accepted
date: 2026-12-04
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
supersedes: "[[adr-0019]]"
affects: ["api/flow/permissions.py", "api/flow/services.py", "api/answer/models.py", "api/survey/models.py", "api/example/models.py", "nuxt/app/composables/useFlowActions.js", "nuxt/app/store/flow.js"]
related: ["[[task-204]]", "[[adr-0023]]"]
---

# La raíz gobierna las transiciones de los dos lados, en el núcleo del motor de flujo y en las tres secciones

## Contexto y planteamiento del problema

[[adr-0019]] hizo que la revisora no transicione hijos mientras la raíz (eje, paquete de generales o de buenas prácticas) esté en turno de la IES. Se escribió en una sola dirección: `root_turn_errors` no objeta cuando quien actúa es la IES, así que la IES puede transicionar un grupo con la raíz del lado de la revisión. El coordinador lo leyó en el código el 3 de diciembre y no lo ejecutó. Para el diseño de la dictaminación final había propuesto cerrarlo con un veto en los ganchos del cuestionario.

Ricardo, 3 de diciembre, 17:48 (hora de México):

> ¿cómo es que haya grupos que "queden de lado de la IES" si según yo, en teoría o según mi memoria, quien determina el turno es el nivel mas alto, que en este caso es el "Eje"? En el mismo sentido, creo que actualmente exista "El veto a la IES" es un error que se me fue y no debería existir.

Y en P50, a la pregunta de si cerrarlo parejo en las tres secciones o solo en el cuestionario:

> Si, cuando implementamos la solución al error, que ya no quede como "parche", sino como parte del core del motor de flow, bien hecho y revisando con detalle si había parches que esto soluciona.

## Criterios de decisión

- El turno lo determina la raíz, para los dos lados.
- Una sola regla en el motor, no parches por sección.

## Opciones consideradas

- **Veto a la IES en los ganchos del cuestionario**, solo para la dictaminación final (propuesta del coordinador). Descartado por la cita de arriba.
- **Cerrar el hueco solo en el cuestionario principal.** Descartado: Ricardo respondió «Si» a la recomendación de hacerlo parejo.
- **Cerrarlo en el núcleo del motor para cp, gen y bp**, revisando qué parches existentes resuelve. Elegida.

## Resultado

La raíz gobierna las transiciones de los hijos en los dos sentidos: ni la revisora ni la IES transicionan un hijo mientras la raíz esté en el turno del otro rol. Vive en el núcleo de `flow`, no en los ganchos de cada sección, y aplica a las tres secciones. Absorbe la regla de [[adr-0019]], que queda superada. La implementación revisa los parches existentes que esto vuelve innecesarios (empezando por `root_turn_errors` y sus llamadas en cada `validate_flow_transition`) y lleva un test que reproduce el hueco antes de cerrarlo.

Lo que no cambia, según el análisis del coordinador del 3 de diciembre: la regla del rol propio de cada objeto sigue; la raíz es una restricción adicional. Por eso la acción de dominio de la dictaminación final ([[task-204]]) tiene que mover a la fase los grupos que quedaron en estatus de rol IES.

Las excepciones que ya existen siguen siendo excepciones: la válvula de admin ([[adr-0023]]) y las acciones de dominio (el «No» de la pregunta inicial, el «No tengo buenas prácticas», la dictaminación final).

### Consecuencias

- **Bueno:** el turno se lee igual para las dos partes; durante la dictaminación final la IES no transiciona nada sin regla especial.
- **Malo:** toca el núcleo compartido por las tres secciones: hay que verificar antes que ningún flujo de generales o de buenas prácticas dependa del hueco. La hipótesis de que una IES que pide reajuste a media ronda atora el eje (leída en el seed, no ejecutada) se revisa en la misma implementación.

### Cómo se comprueba

Un test por sección en que la IES intenta transicionar un hijo con la raíz en turno de la revisora y el motor lo rechaza; los tests de [[adr-0019]] siguen pasando.

## Más información

[[2026-12-04-sesion-diseno-dictaminacion-final]], [[task-204]].
