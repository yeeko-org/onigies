---
type: decision
id: adr-0036
title: El reajuste se pide solo desde el grupo y con el eje cerrado, a media ronda la IES reabre directo, y «Sin la medida» es final con el eje cerrado
state: accepted
date: 2026-12-05
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
affects: ["api/flow/seed.py", "api/answer/flow_rules.py", "api/answer/services.py", "nuxt/app/composables/flowRules.js"]
related: ["[[task-204]]", "[[adr-0032]]", "[[adr-0035]]"]
---

# El reajuste se pide solo desde el grupo y con el eje cerrado, a media ronda la IES reabre directo, y «Sin la medida» es final con el eje cerrado

## Contexto y planteamiento del problema

Al cerrar el hueco del motor ([[adr-0032]], la raíz gobierna las transiciones en los dos sentidos) se reprodujo con pruebas un atasco que antes la IES destrababa por ese mismo hueco: con el eje en «Requiere ajustes», la IES empieza a corregir un grupo y pide «Solicitar reajuste» sobre otro ya aprobado; el reajuste sube, el eje pasa a «Reajuste solicitado» en turno de la revisora, y su única salida («Solicitar ajustes») la rechaza la regla de hijos porque hay un observable «En ajustes». Nadie puede moverlo. La primera corrida de la auditoría del seed encontró además otros dos callejones ligados al reajuste y a la pregunta inicial con el eje cerrado ([[2026-12-04-sesion-implementacion-dictaminacion-final]]).

## Criterios de decisión

- Pedir reajuste no puede voltear el turno de un eje que la IES está corrigiendo.
- No tocar el núcleo del motor con casos especiales; usar el punto de extensión que ya tiene, las reglas de entrada del catálogo.
- Ninguna ronda extra si no hace falta.

## Opciones consideradas

- **Aceptar «En ajustes» como hijo válido cuando el eje vuelve a «Requiere ajustes»** (recomendación inicial del coordinador, P10). Ricardo: «Igual sí me gusta tu opción 1, pero siento que no resuelve el problema de fondo».
- **Un estatus nuevo para observable y eje, tipo «Con peticiones de reajuste», con propagación condicional** (idea de Ricardo en P10). El coordinador respondió que «Reajuste solicitado» ya cumple ese papel, y que la propagación condicional costaría una ronda extra y tocaría el motor.
- **A media ronda la petición espera en el grupo hasta el reenvío** (opción 1 de P27). Descartada.
- **Para cambiar la pregunta inicial con el eje cerrado, que el eje pase a «Reajuste solicitado»** (recomendación del coordinador, opción 2 de P41). Ricardo propuso en su lugar que «Sin la medida» sea final: «Mmmh, no funcionaría que "sin la medida" sea un "status final"?».

## Resultado

- **«Solicitar reajuste» se pide solo desde un grupo y solo con el eje cerrado** («Aprobado» o «Resuelto por dictamen»). Sube como siempre y el turno pasa limpio a la revisora. En observable y eje no se elige a mano. Regla de entrada `readjust_closed_axis` en el catálogo. Idea de Ricardo, P10: «que sea invocable solo desde un "Grupo"».
- **A media ronda la IES reabre directo un grupo aprobado** a «En ajustes», sin pedir permiso (P27, «Opción 2»). La revisora lo vuelve a ver en el reenvío. Regla de entrada `reopen_approved_group`. No aplica mientras algún bloque del eje conserve un dictamen vigente ([[adr-0044]], que el 7 de diciembre sustituyó el criterio «un eje que cerró por dictamen» de [[adr-0035]]).
- **«Reajuste solicitado» ya no es hijo válido de «Requiere ajustes»** (P37, «De acuerdo»): obliga a devolver en orden grupo, observable, eje, y evita que el reajuste quede varado bajo un eje que ya es de la IES.
- **«Sin la medida» es final cuando el eje está cerrado**; mientras el eje esté abierto del lado de la IES, la respuesta inicial puede cambiar (P41, «Así. Aunque tengo la misma preocupación de hardcoding»). Una IES que marcó «No» por error y lo nota tras el cierre necesita el cambio administrativo.
- **«Pospuesta» es editable y es hija válida de «Ajustes atendidos»** (P38 y P39, «Sí a ambas»), para que un observable con un grupo atendido y otro pospuesto pueda avanzar.

El porqué de la opción 2 de P27 es del coordinador, aceptado por Ricardo: ahorra la ronda que costaría esperar el reenvío, y el eje abierto no está cerrado ni publicado. Lo que se pierde es que la revisora no autoriza esa reapertura; solo la revisa después. A la preocupación de Ricardo por el hardcoding el coordinador respondió que ninguna de estas reglas toca el núcleo de `flow`: son reglas de entrada que el catálogo nombra y que viven en el dominio del cuestionario.

### Consecuencias

- **Bueno:** los cuatro callejones de la primera corrida dejaron de ser alcanzables (segunda y tercera corridas).
- **Malo:** la reapertura a media ronda no pasa por la revisora; un «No» por error después del cierre requiere administración.

### Cómo se comprueba

`readjust_closed_axis` y `reopen_approved_group` en `api/answer/flow_rules.py` y su gemela en `nuxt/app/composables/flowRules.js`; reglas de hijos en `api/flow/seed.py`; regresiones en `api/answer/test_flow_dead_ends.py`.

## Más información

[[2026-12-04-sesion-implementacion-dictaminacion-final]], [[adr-0032]], [[adr-0035]].
