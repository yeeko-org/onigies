---
type: decision
id: adr-0033
title: «Parcialmente» entra a la escala de institucionalización como opción de la IES, y a la pregunta inicial del observable
state: superseded
date: 2026-12-04
origin: meeting
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-03-acta-revision-rapida-ruben]]", "[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
superseded-by: "[[adr-0037]]"
affects: ["api/question/models.py", "api/answer/models.py", "api/answer/services.py", "nuxt/app/components/dashboard/answer", "nuxt/app/utils/cp_capture.js"]
related: ["[[task-204]]", "[[task-173]]", "[[adr-0017]]", "[[adr-0016]]"]
---

# «Parcialmente» entra a la escala de institucionalización como opción de la IES, y a la pregunta inicial del observable

## Contexto y planteamiento del problema

Desde el 23 de septiembre ([[task-173]] (a), candidato C1) el «parcialmente» era un medio punto que solo pondría la revisora, en preguntas marcadas como admisibles. El 2 de diciembre Ricardo pensó resolverlo con una `AOption` con algo como `only_reviewer`. La reunión del 3 de diciembre ([[2026-12-03-acta-revision-rapida-ruben]]) lo cambió: la IES puede declarar «parcialmente» desde su respuesta.

## Criterios de decisión

- Que la IES pueda decir «no lo tengo completo» desde el principio, sin esperar la revisión (Rubén, `[08:18]`–`[09:32]`; Ricardo: «es mejor que la IES pueda hacerlo»).
- Un solo desarrollo, no dos según el año (Ricardo, `[09:40]`).
- Sin arbitrariedad en el valor: .5 fijo (Rubén, 23 de septiembre, `[1:05:44]`; Ricardo confirmó el 3 de diciembre, P9: «Confirmo» a que «no acreditado» vale 0 y el medio punto .5 dentro del promedio simple).

## Opciones consideradas

- **Opción solo para la revisora** (`AOption` con `only_reviewer`, idea de Ricardo del 2 de diciembre; candidato C1 de [[task-173]]). Superada en la reunión: «Acuerdo: se pone de una vez» (`[10:17]`).
- **Activarlo para las IES hasta el año siguiente** (Rubén, `[09:37]`). Descartado en la misma reunión.
- **Nombres:** «Parcialmente acreditado», «Acreditado en parte», «Avance parcial» (choca con la acción «Enviar avance parcial» de `cp_partial`). Quedó «Parcialmente», sin mostrar que vale la mitad, porque la fórmula del índice no está cerrada (`[14:23]`–`[15:10]`).
- **Un select en lugar de radios.** Ricardo lo planteó; el coordinador recomendó el tercer radio en medio y Ricardo respondió «Va» (P33).
- **Dejar fuera la pregunta inicial** (sugerencia del coordinador, por el booleano y el «No» que lleva a «Sin la medida»). Ricardo, P15: «Dentro […] siento que debería ser un CHOICES».
- **Conservar el nombre `value`** del campo de la pregunta inicial. Ricardo eligió `init_answer` (P34).

## Resultado

- La escala de las preguntas de institucionalización (`AOption`) pasa de dos a tres opciones: Sí (1), Parcialmente (.5), No (0). El valor deja de ser entero. La interfaz muestra «Parcialmente» sin el valor, como tercer radio en medio; si la pregunta no lo admite, el hueco se conserva vacío.
- Cada `AQuestion` lleva una marca de si admite «Parcialmente», habilitada por defecto. Una IA clasifica las preguntas con criterios claros y las dudosas van en lista a Rubén; ante la duda se habilita (Ricardo, `[26:22]`).
- La pregunta inicial del observable deja de ser booleana: un campo con CHOICES llamado `init_answer` (sí, parcialmente, no; nulo sin responder). «Parcialmente» sigue la rama del «Sí» y no toca la de «Sin la medida» ([[adr-0017]]). Durante el cambio el serializer acepta también verdadero/falso, porque API y frontend se publican por separado (micro-decisión del coordinador, de un solo camino).
- En transversalidad no hay medios puntos (Rubén, `[15:24]`).

### Consecuencias

- **Bueno:** la IES declara lo parcial desde el principio y la revisora solo confirma; la pregunta inicial deja de forzar un «No» a quien tiene la medida a medias.
- **Malo:** reabre el riesgo nombrado el 23 de septiembre, «se presta a que todo el mundo ponga parcial en todos lados» (`[1:01:53]`); el dictamen libre lo mitiga, pero cada «Parcialmente» es revisión. Habrá IES con «Parcialmente» en preguntas que luego se marquen no admisibles si la opción se abre antes de clasificar (pregunta para Rubén en [[task-165]]). La marca vive en la estructura del instrumento, cerrado a edición desde el 27 de noviembre.

### Cómo se comprueba

Migración aplicada: `AOption` con valor decimal y la tercera opción; la marca por pregunta; `init_answer` con CHOICES en `ObservableResponse`. Tests del servicio de la pregunta inicial con las tres respuestas.

## Más información

[[2026-12-03-acta-revision-rapida-ruben]], [[2026-12-04-sesion-diseno-dictaminacion-final]], [[task-204]].
