---
type: task
id: task-204
title: "Revisión de ejes: medios puntos y «no acreditado» forzado por respuesta para la revisora"
state: open
date: 2026-11-26
owner: ai
parent: "[[task-2]]"
source: ["[[2026-11-12-reunion-ruben]]"]
related: ["[[2026-11-12-reunion-ruben]]", "[[task-173]]", "[[adr-0017]]", "[[adr-0019]]", "[[task-190]]", "[[adr-0023]]"]
---

# Revisión de ejes: medios puntos y «no acreditado» forzado por respuesta para la revisora

Los dos ajustes a la revisión de los ejes del cuestionario principal. Rubén detuvo la revisión por los medios puntos: `[03:40]`, «Lo que quería saber es si la función para que las revisoras puedan ponerles medios puntos a los avances ya la tenemos. Porque ahorita salí de… «no vayan a revisar todavía nada; métanse, chequen cosas, pero déjenme hablar con Ricardo»» (a quién se lo dijo no se dice; por `[16:46]` lo más probable son las revisoras, duda 3 de la limpia). Rubén, `[04:56]`: «creo que es lo único que faltaría, porque todo lo demás de la revisión es igualito que como se revisa la información base»; `[05:11]`: «sería el único punto que tal vez sí sea más necesario atender». El forzado a «no acreditado» lo propuso Ricardo (`[05:18]`, «de una vez voy a hacer lo del forzar») y Rubén lo respaldó (`[06:22]`, «sí se necesita»); al final Rubén pide noticias de «estos dos ajustes» para reunirse con las revisoras (`[16:40]`).

Observación, sin decidir el orden de entrega: por lo dicho en la limpia, los medios puntos solos podrían bastar para destrabar la revisión, y Ricardo los considera lo corto (`[07:26]`).

**Estado al 2026-11-26.** En git no hay commits de código posteriores al 2026-11-10 (el último es `a0ea527`, el arreglo de adjuntos), así que se asume que ninguno de los dos está hecho. Ricardo, `[04:34]`: «Según yo no está. Estoy casi seguro de que no está, pero lo checo; asumamos que no está». Ricardo se comprometió en `[07:09]` a trabajarlo «mañana mismo, para que ya arranque la revisión» (13 de noviembre).

## Reunión con Rubén, 2026-11-12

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

## Con qué se cruza

- [[task-173]] (a): la discusión del 23 de septiembre sobre «no cumple» sin que la IES cambie su respuesta y sobre «parcialmente»; ahí siguen abiertos la granularidad de los medios puntos y el choque con `cp_partial`/`cp_partial_approved`.
- [[adr-0017]]: el «No» a la pregunta inicial vale cero y lleva observable y grupos al estatus `cp_not_present`, que vive en observable y grupo. El «no acreditado» va por respuesta, por debajo del grupo, así que no es ese estatus; el diseño tiene que decir cómo puntúa frente a ese «No» que vale cero. El 23 de septiembre Ricardo lo planteó como «que eso lleve al no, que cambie al no aunque la institución haya puesto que sí» ([[task-173]] (a), `[56:39]` de aquella reunión).
- [[adr-0019]]: la revisión actúa sobre observables y grupos solo cuando el eje está en su turno. El diseño dice si el dictamen por respuesta obedece la misma regla; Ricardo, `[07:26]`, «hay que ver en qué estatus está».
- [[task-190]] y [[adr-0023]]: la válvula de admin lleva un hijo o nieto a cualquier estatus de revisión, solo con `is_admin` y con comentario obligatorio. Es otro mecanismo: opera sobre estatus de grupos y lo usa un admin; el «no acreditado» lo pone la revisora sobre una respuesta. Comparten la necesidad de que la IES vea la marca y su motivo.

## Sin ADR por ahora

Decisión de Ricardo del 2026-11-26: **no se escribe ADR ahora**. El ADR del dictamen por respuesta nace en la sesión de implementación, con el diseño del campo a la vista.

## Criterios de aceptación

- [ ] La revisora puede calificar con medio punto en producción
- [ ] La revisora puede marcar una respuesta como «no acreditado» sin que la IES la cambie, en producción, con un diseño que no sea «tan rojo, como de tache de primaria»
- ~~Ricardo avisó a Rubén para que se reúna con las revisoras y les explique (`[16:40]`)~~ — es un paso externo: pasó a la agenda con Rubén, [[task-165]], sección «Revisión de ejes» (2026-11-27)
