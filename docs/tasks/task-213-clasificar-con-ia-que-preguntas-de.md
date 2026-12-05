---
type: task
id: task-213
title: Clasificar con IA qué preguntas de institucionalización admiten «Parcialmente» y pasar a Rubén la lista de dudosas
state: closed
date: 2026-12-04
owner: ai
parent: "[[task-204]]"
source: ["[[2026-12-03-acta-revision-rapida-ruben]]", "[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[adr-0033]]", "[[task-173]]", "[[task-165]]"]
---

# Clasificar con IA qué preguntas de institucionalización admiten «Parcialmente» y pasar a Rubén la lista de dudosas

Compromiso de la reunión del 3 de diciembre ([[2026-12-03-acta-revision-rapida-ruben]], `[22:41]`, `[26:22]`, `[29:08]`): una IA recibe criterios claros de cuándo se permite «Parcialmente», analiza cada pregunta y marca las dudosas; Rubén responde esa lista. Criterio de Ricardo: ante la duda, habilitar; negarlo solo cuando sea muy claro que no aplica (ejemplo de septiembre: «¿La disposición es jurídicamente vinculante y de observancia obligatoria?»). Es la mitad «parcialmente» de los casos excepcionales de [[task-173]] (f).

**Los textos se sacan de producción, sin preguntar.** Rubén editó el instrumento en el dashboard y la base local está desactualizada. Ricardo, P17: «En la sesión aparte, tú solito».

Ricardo dijo de esta etapa: «siento que es ultra simple y un SAG lo saca en chinga, pero ok en otra sesión» (P16).

**Abierto:** la marca por pregunta es estructura del instrumento, cerrado a edición desde el 27 de noviembre (`content_open=False`); hay que declararla editable con el instrumento cerrado o aplicarla por migración. El orden respecto a abrir la opción a las IES (antes o después) no lo decidió Ricardo.

## Criterios de aceptación

- [x] Los textos de las preguntas de institucionalización vienen de producción
- [x] Cada pregunta tiene clasificación (admite, no admite, dudosa) con su razón — 280 preguntas: 249 admiten, 12 no, 19 dudosas
- ~~Rubén tiene la lista de las dudosas (casilla en [[task-165]]) y sus respuestas quedaron aplicadas en la marca~~ — superado: «Parcialmente» va en todas las preguntas y no hay marca ([[adr-0037]])

## Cierre (2026-12-05)

Se hizo en la sesión de implementación ([[2026-12-04-sesion-implementacion-dictaminacion-final]]), por la decisión de Ricardo en P3: «mi decisión es que hagamos ahora la task-213». Con el resultado delante, Ricardo revirtió la marca por pregunta: «Son tan poquitas que no admiten parcialmente que voy a revertir una decisión mía: ahora quiero que todas y cada una puedan tener "Parcialmente"». La clasificación queda sin uso. Sus borradores (`clasificacion.json`, `dudosas-para-ruben.md`, `no-admiten.md`) quedaron en la carpeta temporal del repo, sin versionar.

El clasificador encontró, de paso, problemas en el texto del instrumento de producción. Nadie decidió todavía si van a Rubén; se anotan aquí para no perderlos (número de observable-orden, con el id de base cuando el clasificador lo dio):

- **Duplicados:** 4.13-7 y 4.14-3 (ids 270 y 273) idénticos; 1.2-6 y 1.3-5 (ids 13 y 18) idénticos; 1.2-4 y 1.3-4 (ids 11 y 17) casi idénticos, y la segunda escribe «Explícita» donde va el verbo «Explicita».
- **Texto que choca con «Parcialmente»:** 1.12-5 (id 72), «Existen asignaturas que parcialmente incorporan… (al menos en un 50%)».
- **Preguntas que piden más que Sí o No:** 2.5-9 (id 137), «Otra (mencione cuál o cuáles)»; 1.16-1 y 1.16-2 (ids 91 y 92) piden especificar; 1.10-5 (id 60) es condicional, «Los recursos etiquetados (si existen)…»; 3.2-6 (id 158) remite a otras, «(de entre los anteriores)».
- **Erratas** (ids de base): 2, «Análisis específico la normatividad»; 39, «subrrepresentada»; 94, «personas pertenecientes las poblaciones»; 111, «Se tratan de»; 126, «Las credenciales… usa»; 193, «cuál es alcance»; 231 y 232, «atención a las violencia de violencias»; 262, «atendidas» frente a «atendidos» en sus hermanas; 266, «durante proceso»; en el observable 1.16 la pregunta principal dice «tales los mecanismos»; en el observable 2.1 el subtítulo es nulo.
