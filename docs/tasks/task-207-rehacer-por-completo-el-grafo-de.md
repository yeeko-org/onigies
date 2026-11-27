---
type: task
id: task-207
title: Rehacer por completo el grafo de tasks de ONIGIES
state: closed
date: 2026-11-26
owner: ricardo
---

# Rehacer por completo el grafo de tasks de ONIGIES

Pedida por Ricardo el 2026-11-26, al cierre de la sesión que llevó al grafo la reunión con Rubén del 12 de noviembre ([[2026-11-26-sesion-meeting-reunion-ruben-del-12-de-noviembre]]):

> No manches, siento que estamos pulverizando las tareas a un nivel sin sentido (anotarlo como FB pero también abrir una task para rehacer completamente el grafo de tasks, me preocupa demasiado que haya tantas y que algunas sean como estas de hoy, que no deberían ser tareas como tal)

Las «de hoy» fueron tres: [[task-204]] y dos que el mismo día se fundieron en [[task-165]] (reagendar la reunión presencial con Rubén y preparar su guion de una hoja). El alcance y el método de la reconstrucción se definen en su propia sesión; aquí solo queda la petición.

## Residuos del árbol de trabajo a resolver en la misma pasada

Añadido el 2026-11-26 a petición de Ricardo; no son tasks, son restos sin rastrear o sin commit que la sesión de limpieza dejó sin tocar:

- En `docs/records/assets/`, los dos archivos de bloqueo de LibreOffice (los `.~lock…docx#` de la cotización del 2 de octubre y del maquetado 2025) están rastreados en git y borrados en disco: falta el commit que los quite, y evitar que vuelvan a entrar. <!-- nopath -->
- La carpeta `.claude/scratch/`, sin rastrear, guarda cuatro restos: el JSON del lote de tasks del 2026-11-26 (incluye los cuerpos de las dos tasks que se fundieron en [[task-165]]), el triaje de memorias del 28 de septiembre (ya no aplica: las memorias se borraron el 2026-11-26), un borrador de UX de la válvula de admin del 2 de octubre y la carpeta `cotiz`. Decidir qué se borra y qué merece vivir en el grafo. <!-- nopath -->

## Criterio acordado, 2026-11-27

Acordado con Ricardo en diálogo el 2026-11-27. Son lineamientos que se aplican con juicio, no reglas rígidas; en sus palabras: «son lineamientos, no fijos».

1. **Qué es una task.** Trabajo con condición de cierre propia, cuyas casillas se pueden verificar todas dentro de la sesión que lo trabaja (código, tests, una comprobación local). Ricardo: «una tarea debería cerrarse en una sesión o dos máximo y excepcionalmente, solo si requiere, dos, en ese caso mejor tener hijas». No hay mínimo de casillas (una basta); pasadas las diez, preguntarse si son dos tasks.
2. **Los pasos externos no son casillas de una task de trabajo.** Lo que espera a Rubén (avisarle, que valide, que responda, que escriba un texto) va como línea con casilla en la agenda con Rubén, [[task-165]], ordenada por tema, cada línea con contexto suficiente para plantearla en una reunión y con el enlace a la task que destraba, si la hay. Los pasos de deploy van a la task de deploy de su tema. Medido en este repo: las tasks con una casilla que depende de alguien fuera de la sesión son las que se arrastran tres sesiones o más (indicio, 34 cierres).
3. **Fusionar tasks chicas** solo cuando una misma sesión las tomaría juntas **y** el título de la task receptora nombra el tema (por ejemplo, una «Rótulos y redacción de la UI» que reúne los cambios de texto que quedan). Nada de listas cajón («correcciones varias», «pendientes»): la evidencia de otro repo muestra que esas listas acumulan y nunca se vacían.
4. **Las decisiones pendientes de Ricardo** (tasks que son solo una pregunta esperando su respuesta): la mezcla que aprobó. Si existe una task de trabajo abierta que la respuesta destraba, la pregunta pasa a ser una casilla dentro de esa task, redactada como pregunta a Ricardo, con su contexto mínimo y sus opciones. Las que no tienen dónde colgarse van a una ronda fechada por tema (p. ej. «Decisiones de Ricardo sobre la captura del cuestionario — ronda de noviembre de 2026», owner `ricardo`): una task que se vacía en una sesión de diálogo y se cierra, nunca una lista permanente.
5. **Las ideas de producto no comprometidas** (asignar revisoras, directorio público de buenas prácticas, exportar puntuaciones a Excel, doble factor, recordatorio automático antes del cierre y similares) **se quedan como tasks**. Ricardo: «sí son tareas, no las descarto». No se abandonan; solo se agrupan según la regla 3.
6. **Regla de cierre** (ya vigente): una task se cierra cuando su resultado central está entregado; las colas van a la task que tiene su tema; ninguna hija queda colgando de un padre cerrado; lo rebasado o absorbido se cierra `abandoned` con una sección fechada `## Abandonada, AAAA-MM-DD` que nombra a quien lo absorbió; `closed` solo cuando la sustancia se hizo. `doc.mjs close` se niega a `closed` con casillas sin marcar: se marca lo hecho, se tacha con su razón lo que perdió objeto (`- ~~texto~~ — por qué`) y se muda lo heredado.
7. **Lo barato y de un solo camino se arregla, no se vuelve task.**

## Cierre, 2026-11-27

Los tres criterios se cumplieron: el criterio quedó acordado, el grafo rehecho con él y los residuos resueltos. Ese mismo día una ronda de decisiones de Ricardo vació buena parte de [[task-169]] y [[task-175]] y cerró varias tasks.

## Criterios de aceptación

- [x] Ricardo definió qué merece ser task y qué no en este repo — criterio de arriba, acordado el 2026-11-27
- [x] El grafo de tasks quedó rehecho con ese criterio — pasada del 2026-11-27: de 125 tasks abiertas a 104; 21 absorbidas (`abandoned`, cada una con su sección fechada que nombra a la receptora), los pasos que esperan a Rubén reunidos por tema en la agenda [[task-165]], y las preguntas sueltas de Ricardo en dos rondas fechadas, [[task-169]] y [[task-175]]
- [x] Los residuos del árbol de trabajo quedaron resueltos — verificado el 2026-11-27: ningún archivo de bloqueo de LibreOffice está rastreado y `.gitignore` los ignora (`.~lock.*#`); `.claude/scratch/` está vacía <!-- nopath -->
