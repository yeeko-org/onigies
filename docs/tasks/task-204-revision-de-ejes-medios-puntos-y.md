---
type: task
id: task-204
title: "Dictaminación final del cuestionario principal: plan de implementación de los medios puntos y el «no acreditado»"
state: closed
date: 2026-11-26
owner: ai
parent: "[[task-2]]"
source: ["[[2026-11-12-reunion-ruben]]", "[[2026-12-03-acta-revision-rapida-ruben]]", "[[2026-12-04-sesion-diseno-dictaminacion-final]]", "[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
related: ["[[2026-11-12-reunion-ruben]]", "[[task-173]]", "[[adr-0017]]", "[[adr-0019]]", "[[task-190]]", "[[adr-0023]]", "[[adr-0031]]", "[[adr-0032]]", "[[adr-0033]]", "[[adr-0034]]", "[[task-165]]", "[[task-215]]", "[[task-218]]", "[[task-219]]", "[[adr-0035]]", "[[adr-0036]]", "[[adr-0037]]", "[[adr-0038]]", "[[adr-0039]]", "[[adr-0040]]", "[[adr-0041]]", "[[adr-0042]]", "[[adr-0043]]"]
---

# Dictaminación final del cuestionario principal: plan de implementación de los medios puntos y el «no acreditado»

Los dos ajustes que Rubén pidió para la revisión de los ejes —medios puntos y «no acreditado» por respuesta, sin que la IES cambie lo que declaró— se diseñaron del 2 al 4 de diciembre de 2026, con una reunión con Rubén a media sesión ([[2026-12-03-acta-revision-rapida-ruben]]), y se implementaron el 4 y 5 de diciembre. El diseño creció: ya no son dos ajustes sino una fase del flujo, una opción nueva de respuesta para la IES y un dictamen sobre cinco tipos de pregunta. Registros: diseño, [[2026-12-04-sesion-diseno-dictaminacion-final]]; implementación, [[2026-12-04-sesion-implementacion-dictaminacion-final]].

**Estado (2026-12-05):** implementado en la rama `dictaminacion-final`, con las suites en verde y la auditoría del seed en cero callejones. Falta el deploy, que abre con las decisiones que quedaron para Ricardo: [[task-218]]. Rubén validó el diseño a media implementación; lo decidido después de su validación está en su agenda ([[task-165]]).

**Estado (2026-12-08):** en producción desde el 8 de diciembre ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]): migraciones, `seed_flow`, reparación de los bloques en «Parcialmente respondido» y foto del historial aplicados con las cifras del ensayo, y el frontend publicado. Ese día ningún eje de producción estaba en la fase, así que «Dictaminar» no se ha visto en producción. [[task-218]] se cerró ese mismo día; los avisos pasaron a la agenda con Rubén ([[task-165]]). Lo único que esta task seguía llevando era el punto de las dos revisoras; se mudó a [[task-165]] y la task se cerró el 8 de diciembre.

## Lo decidido

- **[[adr-0035]] La fase** (supera a [[adr-0031]]). «Aprobado» sigue siendo el cierre normal. Fase por eje «En dictaminación final», que cualquier revisora inicia desde cualquier estatus del eje con aviso y motivo protegido; salidas del grupo «Aprobar» (borra sus dictámenes) y «Dictaminar» → «Resuelto por dictamen». Tras un cierre por dictamen nada regresa a la IES: la revisora mantiene el cierre o reinicia la fase. La IES ve los dictámenes de un grupo solo si llegó a «Resuelto por dictamen». Revertir: solo administración. Rubén cree que la fase ocurrirá la mayoría de las veces, así que no se presenta como medida extraordinaria; sin rojo en sus estatus.
- **[[adr-0032]] El motor.** La raíz gobierna las transiciones de los dos lados, en el núcleo de `flow`, en cp, gen y bp; supera a [[adr-0019]].
- **[[adr-0036]] El reajuste.** Solo desde el grupo y con el eje cerrado; a media ronda la IES reabre directo un grupo aprobado; «Sin la medida» es final con el eje cerrado.
- **[[adr-0037]] «Parcialmente»** (supera a [[adr-0033]]). En todas las preguntas de institucionalización, sin marca por pregunta, y en la pregunta inicial (`init_answer`).
- **[[adr-0038]] El guardado y la interfaz del dictamen** (supera a [[adr-0034]]). Misma fila en los cinco tipos; la revisora sube o baja con los topes de la captura; columnas «Declarado» y «Dictamen a aplicar», con «Se acepta» como valor nulo.
- **[[adr-0039]] El historial**, con `django-reversion`, una foto después de cada cambio de estatus.
- **[[adr-0040]] La revisión preliminar**, solo en el observable: «En revisión preliminar» y «Preliminar aprobado».
- **[[adr-0041]] Lo completado vuelve a captura** al editarse, en las tres secciones.
- **[[adr-0042]] Lo publicable** es el valor dictaminado, y un eje no se publica hasta cerrar.
- **[[adr-0043]] Los catálogos** nacen solo para administración.

## Hijas

| Orden | Task | Qué | Estado |
|---|---|---|---|
| 1 | [[task-209]] | Motor: la raíz gobierna los dos lados; `entry_rules` exigidas en el servidor | cerrada |
| 2 | [[task-210]] | Etapa 1: estatus, acción de dominio y su reversión, «Parcialmente», dictamen en institucionalización, pregunta inicial | cerrada, junto con la 211 |
| 3 | [[task-211]] | Etapa 2: dictamen en instancias, sectorial, planes y especial | cerrada, junto con la 210 |
| — | [[task-212]] | Historial de cambios de respuestas | cerrada |
| — | [[task-213]] | Clasificación con IA de las preguntas que admiten «Parcialmente» | cerrada, sin uso |
| — | [[task-214]] | Decisiones de Ricardo para implementar | cerrada |
| 4 | [[task-218]] | Deploy: decisiones de Ricardo antes, pasos, aviso a las IES | desplegada y cerrada el 2026-12-08; los avisos, a [[task-165]] |

Fuera del plan, ligadas: el presupuesto ([[task-215]]), la agenda con Rubén ([[task-165]], sección «Revisión de ejes») y la limpieza general que dejaron los ejecutores ([[task-219]]).

## Lo que sigue abierto

- ~~**Los avisos tras el deploy** (a las IES y la nota a UNAM, CIAD y UAZ)~~ — en la agenda con Rubén, [[task-165]], desde el cierre de [[task-218]] (2026-12-08).
- ~~**Un punto que el coordinador señaló el 3 de diciembre y nunca se discutió:** dos revisoras (de IES distintas) pueden dictaminar distinto lo mismo, sin un listado por pregunta con el que Rubén pueda auditarlo.~~ — mudado a la agenda con Rubén, [[task-165]], sección «Revisión de ejes» (2026-12-08), al cerrar esta task.
- **Lo que se le avisa a Rubén** tras el deploy, incluidos los cambios posteriores a su validación: [[task-165]].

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

- [x] [[task-209]], [[task-210]] y [[task-211]] cerradas: la revisora puede dictaminar (incluido el medio punto y el «no acreditado») en producción, con un diseño que no sea «tan rojo, como de tache de primaria» — las tres cerradas el 2026-12-05; en producción desde el 2026-12-08 ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]])
- [x] [[task-212]] y [[task-213]] cerradas
- ~~Ricardo avisó a Rubén para que se reúna con las revisoras y les explique (`[16:40]`)~~ — es un paso externo: pasó a la agenda con Rubén, [[task-165]], sección «Revisión de ejes» (2026-11-27)
