---
type: decision
id: adr-0037
title: «Parcialmente» está en todas las preguntas de institucionalización, sin marca por pregunta
state: accepted
date: 2026-12-05
origin: ricardo
deliberation: unilateral
rationale: recorded
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
supersedes: "[[adr-0033]]"
affects: ["api/question/models.py", "api/answer/models.py", "api/answer/services.py", "nuxt/app/utils/cp_capture.js"]
related: ["[[task-204]]", "[[task-213]]"]
---

# «Parcialmente» está en todas las preguntas de institucionalización, sin marca por pregunta

## Contexto y planteamiento del problema

[[adr-0033]] abrió «Parcialmente» a la IES en institucionalización y en la pregunta inicial, con una marca por pregunta de si la admite, habilitada por defecto, y una clasificación con IA de las admisibles ([[task-213]]). En la sesión de implementación la clasificación se hizo sobre las 280 preguntas de producción: 249 la admiten, 12 no y 19 son dudosas. Con ese resultado delante, Ricardo revirtió la marca. Este ADR reescribe [[adr-0033]] completo con lo vigente.

## Criterios de decisión

- Los que dio [[adr-0033]]: que la IES pueda decir «no lo tengo completo» desde el principio, un solo desarrollo y .5 fijo.
- Menos estructura en un instrumento cerrado a edición.

## Opciones consideradas

- **Marca por pregunta, apagada en las 12 que no admiten** (recomendación del coordinador, P14 a P16: migración con las 12 y campo editable para lo que Rubén conteste). Descartada.
- **Pedir evidencia obligatoria para «Parcialmente».** El coordinador lo preguntó como regla; Ricardo: «la respuesta en principio es sí, pero siento que no tiene sentido tu pregunta porque según yo eso es tema de las revisoras, no del código».

## Resultado

- La escala de las preguntas de institucionalización (`AOption`) tiene tres opciones: Sí (1), Parcialmente (.5), No (0). El valor es decimal y no se muestra. «Parcialmente» es el tercer radio, en medio.
- **Todas las preguntas admiten «Parcialmente».** No hay marca por pregunta; nunca se construyó, así que no hubo nada que migrar ni borrar. La clasificación de las 280 queda sin uso.
- Si «Parcialmente» procede en un caso concreto, y con qué evidencia, es criterio humano de las revisoras, sin regla en el código.
- La pregunta inicial del observable es `init_answer` con CHOICES (sí, parcialmente, no; nulo sin responder). «Parcialmente» sigue la rama del «Sí». La pregunta inicial no se dictamina (P35: «No, no se dictamina porque no tiene valor, es solo para abrir las preguntas»).
- En transversalidad no hay medios puntos.
- La escala no se edita desde el dashboard: solo su texto. Antes cualquier revisora podía crear, borrar y cambiar el valor de las opciones.

El porqué es de Ricardo (17:25 del 4 de diciembre, hora de México):

> Son tan poquitas que no admiten parcialmente que voy a revertir una decisión mía: ahora quiero que todas y cada una puedan tener "Parcialmente", el análisis de si "Parcialmente" es posible será de las revisoras, de forma humana. Eso implica posiblemente nuevas migraciones y borrar todo rastro de que "pueden no tener esa opción".

### Consecuencias

- **Bueno:** sin marca que mantener en un instrumento cerrado, y sin la pregunta para Rubén sobre «Parcialmente» en preguntas no admisibles.
- **Malo:** una IES puede elegir «Parcialmente» en una pregunta donde no tiene sentido (por ejemplo, si una disposición es jurídicamente vinculante); lo resuelve la revisora con un dictamen. Una IES ya usó la entrega por partes para todo, por confusión de nombres; el riesgo de que «todo el mundo ponga parcial en todos lados» (23 de septiembre) sigue vivo.

### Cómo se comprueba

`AOption.value` decimal en `api/question/models.py`; `init_answer` en `api/answer/models.py`; pruebas en `PartialAndInitAnswerTests` de `api/answer/test_final_ruling.py`.

## Más información

[[adr-0033]] (versión anterior), [[task-213]], [[2026-12-04-sesion-implementacion-dictaminacion-final]].
