---
type: task
id: task-204
title: "Dictaminación final del cuestionario principal: plan de implementación de los medios puntos y el «no acreditado»"
state: open
date: 2026-11-26
owner: ai
parent: "[[task-2]]"
source: ["[[2026-11-12-reunion-ruben]]", "[[2026-12-03-acta-revision-rapida-ruben]]", "[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[2026-11-12-reunion-ruben]]", "[[task-173]]", "[[adr-0017]]", "[[adr-0019]]", "[[task-190]]", "[[adr-0023]]", "[[adr-0031]]", "[[adr-0032]]", "[[adr-0033]]", "[[adr-0034]]", "[[task-165]]", "[[task-215]]"]
---

# Dictaminación final del cuestionario principal: plan de implementación de los medios puntos y el «no acreditado»

Los dos ajustes que Rubén pidió para la revisión de los ejes —medios puntos y «no acreditado» por respuesta, sin que la IES cambie lo que declaró— se diseñaron del 2 al 4 de diciembre de 2026, con una reunión con Rubén a media sesión ([[2026-12-03-acta-revision-rapida-ruben]]). El diseño creció: ya no son dos ajustes sino una fase extraordinaria del flujo, una opción nueva de respuesta para la IES y un dictamen sobre cinco tipos de pregunta. Esta task es el plan; la sesión de implementación arranca de aquí y de sus hijas, sin leer la bitácora. Registro de la sesión: [[2026-12-04-sesion-diseno-dictaminacion-final]].

**Las revisoras ya pueden empezar.** La primera ronda es pedir ajustes y eso ya existe en producción; el dictamen solo hace falta al cerrar. Ricardo en la reunión, `[04:42]`: «ahorita podrían empezar a revisar y no pasa nada». Falta decírselo a Rubén ([[task-165]]).

## Lo decidido (no se rediscute)

- **[[adr-0031]] La fase.** «Aprobado» sigue siendo el cierre normal. El dictamen es extraordinario: fase por eje «En dictaminación final», acción «Iniciar dictaminación final», que cualquier revisora inicia desde cualquier estatus del eje, sin requisito de fecha límite, con aviso claro y motivo obligatorio, por una acción de dominio que mueve también cada observable y grupo no resuelto. Salidas del grupo: «Aprobar» (borra los dictámenes del grupo) y «Dictaminar» → «Resuelto por dictamen» (comentario obligatorio protegido; exige un dictamen distinto). Revertir: solo administración, deshace todo lo que el inicio movió. Tras el cierre, la IES puede pedir nueva revisión.
- **[[adr-0032]] El motor.** La raíz gobierna las transiciones de los dos lados, en el núcleo de `flow`, en cp, gen y bp; supera a [[adr-0019]].
- **[[adr-0033]] «Parcialmente».** La IES lo elige en institucionalización (.5, valor no mostrado, tercer radio en medio, marca de admisibilidad por pregunta habilitada por defecto) y en la pregunta inicial (`init_answer` con CHOICES).
- **[[adr-0034]] El guardado.** Dictamen en la misma fila que la respuesta, libre sobre cualquier respuesta y también en instancias, sectorial, planes y especial (población fuera); vacío = se acepta lo declarado; nulo vale cero y se puede dictaminar; unicidad por grupo y pregunta; si la IES cambia la respuesta, su dictamen se borra; etiquetas «Valor declarado» y «Valor acreditado».

## Hijas

| Orden | Task | Qué |
|---|---|---|
| 1 | [[task-209]] | Motor: la raíz gobierna los dos lados; `entry_rules` exigidas en el servidor; hipótesis del motor a verificar |
| 2 | [[task-210]] | Etapa 1: estatus, acción de dominio y su reversión, «Parcialmente», dictamen en institucionalización, pregunta inicial |
| 3 | [[task-211]] | Etapa 2: dictamen en instancias, sectorial, planes y especial |
| — | [[task-212]] | Historial de cambios de respuestas, dentro de la entrega; librería por decidir |
| — | [[task-213]] | Clasificación con IA de las preguntas que admiten «Parcialmente» y lista para Rubén |
| — | [[task-214]] | Decisiones de Ricardo: interfaz de la revisora, renombre de la entrega por partes, cómo plantearle las preguntas a Rubén |

Fuera del plan, ligadas: el presupuesto ([[task-215]]) y las preguntas para Rubén en su agenda ([[task-165]], sección «Revisión de ejes»).

## Lo que sigue abierto

- **Interfaz y UX de la revisora** en la fase, con la idea de Ricardo de que «acreditar la respuesta de la IES» sea el valor nulo ([[task-214]]).
- **Renombre de la entrega por partes** (`cp_partial`, `cp_partial_approved`): Ricardo no está seguro y pidió la recomendación del crítico; la recomendación y sus alternativas están en [[task-214]].
- **Librería del historial:** `django-simple-history` propuesta, no aceptada ([[task-212]]).
- **Hipótesis leídas en código y no ejecutadas:** reajuste a media ronda que atora el eje y `cp_partial_approved` que bloquea la devolución del eje ([[task-209]]); `AOption` editable desde el dashboard ([[task-210]]).
- **Tres puntos que el coordinador señaló el 3 de diciembre y no se discutieron:** cuando exista publicación, si se publica lo declarado, lo acreditado o ambos; qué vale un grupo que nunca se dictaminó al cierre del periodo; y que dos revisoras (de IES distintas) pueden dictaminar distinto lo mismo, sin un listado por pregunta con el que Rubén pueda auditarlo. Los dos primeros son metodológicos y están también en [[task-165]].
- **Lo que Rubén valida o contesta** está en [[task-165]]: que «Aprobado» sobrevive, el apellido «final», el reajuste posterior, subir o solo bajar en lo numérico, sectorial sin sectores y «planeación general», evidencia para «Parcialmente», el «Parcialmente» en pregunta luego no admisible, el grupo que la IES nunca contestó.

## ADR

El 2026-11-26 Ricardo decidió no escribir ADR hasta la sesión de implementación, «con el diseño del campo a la vista». En la sesión de diseño el coordinador propuso escribirlos al cierre, ya con el diseño completo, y Ricardo aceptó el plan (P58: «Ok, pero aún falta un poco más de diálogo para lo del motor»): son [[adr-0031]] a [[adr-0034]].

## Antecedentes

Lo que Rubén pidió el 12 de noviembre y cómo se llegó aquí. Rubén detuvo la revisión por los medios puntos: `[03:40]`, «Lo que quería saber es si la función para que las revisoras puedan ponerles medios puntos a los avances ya la tenemos. Porque ahorita salí de… «no vayan a revisar todavía nada; métanse, chequen cosas, pero déjenme hablar con Ricardo»». El forzado a «no acreditado» lo propuso Ricardo (`[05:18]`) y Rubén lo respaldó (`[06:22]`, «sí se necesita»); Rubén pide noticias de «estos dos ajustes» para reunirse con las revisoras (`[16:40]`). Ricardo se comprometió a trabajarlo «mañana mismo» (13 de noviembre) y en la reunión del 3 de diciembre dijo «hoy mismo lo saco» (`[27:02]`); ninguna de las dos se cumplió, porque la sesión fue de diseño.

### Reunión con Rubén, 2026-11-12

Fuente: [[2026-11-12-reunion-ruben]].

### (a) Medios puntos

Rubén, `[03:40]`: «Lo que quería saber es si la función para que las revisoras puedan ponerles medios puntos a los avances ya la tenemos […] lo que habíamos conversado con él es que en la revisión iba a existir esa posibilidad, sobre todo porque las instituciones luego declaran cosas que se parecen mucho, y se acercan incluso mucho a lo que ahí se solicita, pero no necesariamente al punto en el que se está planteando». Ricardo, `[07:26]`: «lo de los medios puntos, creo que va a ser un poco más fácil» (empieza diciendo «no acredita» y se corrige: duda 5 de la limpia; lectura tomada: los medios puntos son lo corto).

Lo conversado antes es el «parcialmente» de la reunión del 23 de septiembre, en [[task-173]] (a) y su candidato C1 (solo la revisora, .5 fijo, sin slider, solo en preguntas marcadas como admisibles), que no se confirmó como ADR. La reunión del 12 de noviembre no dice la granularidad de los medios puntos ni resuelve el choque de nombre con `cp_partial` («Parcialmente respondido») y `cp_partial_approved` («Parcialmente aprobado»); los dos siguen abiertos en [[task-173]] (a).

### (b) Forzar «no acreditado»

La revisora marca una respuesta como no acreditada sin que la IES la cambie. Ricardo, `[05:18]`: «de una vez voy a hacer lo del forzar […] habíamos dicho que íbamos a tener un estatus que fuera algo así como «rechazado», pero no puede ser por estatus, porque era por respuesta: que hubiera una forma de que tú pudieras poner que la institución dijo eso, pero no fue esa respuesta en específico. Porque no es a nivel de todo el observable, de todo el grupo —el grupo de preguntas, que es donde está el estatus—, sino que puede ser que tres sí las tengan bien y una no […] Creo que era «no acreditado» o algo por el estilo, ¿no?». Ricardo, `[07:26]`: «La otra parte, la del forzado, lleva un poco más, porque hay que ver en qué estatus está y no sé qué; hay más cositas».

Rubén, `[06:22]`: «Sí, es «no acreditado». Solo, si puedes, no ponerle una cosa así tan roja, como de tache de primaria; estaría muy bueno. Luego esas cosas, aun cuando son muy cuidadosas, la gente las puede leer como medio mala onda. Entonces sí, sí se necesita, porque en realidad eso nos va a ahorrar muchísimo tiempo; si no, lo que vamos a tener casi casi es que reunirnos con las instituciones y rogarles». Rubén, `[06:51]`, lo que les dirá a las IES: «si tienes algo, mándalo; pero como no está acreditado, ya te lo puse como «no hay comprobable, no está acreditado», y ya, ahí se acabó la historia» («comprobable» puede ser «comprobante»: duda 4 de la limpia). Ricardo, `[06:49]`: «Sí, sí, sí, justo, sí, lo tengo».

**Acuerdos de la reunión que esta task toma como fijados:**

- El nombre es «no acreditado», ya no «no cumple» (Rubén, `[06:22]`).
- Va por respuesta, no por estatus, ni por grupo de preguntas, ni por observable (Ricardo, `[05:18]`).
- Requisito de diseño de Rubén: que no sea «tan roja, como de tache de primaria» (`[06:22]`).

### Con qué se cruza

- [[task-173]] (a): la discusión del 23 de septiembre sobre «no cumple» sin que la IES cambie su respuesta y sobre «parcialmente»; ahí siguen abiertos la granularidad de los medios puntos y el choque con `cp_partial`/`cp_partial_approved`.
- [[adr-0017]]: el «No» a la pregunta inicial vale cero y lleva observable y grupos al estatus `cp_not_present`, que vive en observable y grupo. El «no acreditado» va por respuesta, por debajo del grupo, así que no es ese estatus; el diseño tiene que decir cómo puntúa frente a ese «No» que vale cero. El 23 de septiembre Ricardo lo planteó como «que eso lleve al no, que cambie al no aunque la institución haya puesto que sí» ([[task-173]] (a), `[56:39]` de aquella reunión).
- [[adr-0019]]: la revisión actúa sobre observables y grupos solo cuando el eje está en su turno. El diseño dice si el dictamen por respuesta obedece la misma regla; Ricardo, `[07:26]`, «hay que ver en qué estatus está».
- [[task-190]] y [[adr-0023]]: la válvula de admin lleva un hijo o nieto a cualquier estatus de revisión, solo con `is_admin` y con comentario obligatorio. Es otro mecanismo: opera sobre estatus de grupos y lo usa un admin; el «no acreditado» lo pone la revisora sobre una respuesta. Comparten la necesidad de que la IES vea la marca y su motivo.

## Criterios de aceptación

- [ ] [[task-209]], [[task-210]] y [[task-211]] cerradas: la revisora puede dictaminar (incluido el medio punto y el «no acreditado») en producción, con un diseño que no sea «tan rojo, como de tache de primaria»
- [ ] [[task-212]] y [[task-213]] cerradas
- ~~Ricardo avisó a Rubén para que se reúna con las revisoras y les explique (`[16:40]`)~~ — es un paso externo: pasó a la agenda con Rubén, [[task-165]], sección «Revisión de ejes» (2026-11-27)
