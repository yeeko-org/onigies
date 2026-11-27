---
type: record
id: 2026-11-26-sesion-meeting-reunion-ruben-del-12-de-noviembre
title: Acta y sesión meeting de la reunión con Rubén del 12 de noviembre
date: 2026-11-26
source: ["[[2026-11-12-reunion-ruben]]"]
related: ["[[2026-11-12-reunion-ruben_raw]]", "[[task-204]]", "[[task-165]]", "[[task-173]]", "[[task-152]]", "[[task-203]]", "[[task-111]]"]
---

# Acta y sesión meeting de la reunión con Rubén del 12 de noviembre

Llamada de 17 min 4 s entre Ricardo y Rubén, el 12 de noviembre de 2026 a las 19:00. Este record es a la vez el acta (qué se acordó, qué compromisos tomó cada quien, qué datos se dieron) y el registro de la segunda vuelta de la sesión `meeting`, escrita el 2026-11-26. Los ids de contenido son los timestamps de la limpia, [[2026-11-12-reunion-ruben]].

## Pipeline, records y método

- Cruda: [[2026-11-12-reunion-ruben_raw]], audio en `s3://meetings-audio-032892915740-us-west-2/meetings/unam/onigies/2026-11-12-reunion-ruben.m4a`. Limpia: [[2026-11-12-reunion-ruben]], 69 párrafos y 10 dudas de lectura. Hablantes: A = Ricardo, B = Rubén; el mapa no cambió en esta vuelta y el `speakers:` de la cruda no se tocó. El cuerpo de la cruda nunca se edita.
- **Desviación de método, pedida por Ricardo:** el primer ejecutor escribió la cruda y la limpia pero no entregó lista de ideas con destino; el coordinador leyó la limpia directo, presentó su mensaje consolidado a Ricardo y, con sus respuestas, le pasó al segundo ejecutor (el que escribe este record) una lista ya decidida. No hubo lista de ideas con destino para triage idea por idea; el coordinador hizo cinco preguntas (abajo).
- La limpia se corrigió en un punto: la duda 6, resuelta (abajo). El párrafo `[09:09]` no se tocó.

## Lo acordado en la reunión

- **Dos ajustes a la revisión de los ejes**: medios puntos para lo que se acerca a lo solicitado sin llegar, por los que Rubén detuvo la revisión (`[03:40]`; `[04:56]`, «lo único que faltaría»; `[05:11]`), y forzar «no acreditado» sin que la IES cambie su respuesta, que propuso Ricardo (`[05:18]`–`[06:51]`) y Rubén respaldó (`[06:22]`, «sí se necesita»). Rubén pide noticias de «estos dos ajustes» antes de reunirse con las revisoras (`[16:40]`). Fijado en la reunión: el nombre «no acreditado», ya no «no cumple» (Rubén, `[06:22]`); va por respuesta, no por estatus, grupo ni observable (Ricardo, `[05:18]`); que no sea «tan roja, como de tache de primaria» (Rubén, `[06:22]`). Ricardo considera los medios puntos lo más corto (`[07:25]`–`[07:26]`). Implementación: [[task-204]]; lo fijado, anotado en [[task-173]] (a).
- **Una reunión presencial sobre el índice**, y lo que alcance de visualización (`[08:25]`, `[09:09]`, `[13:11]`), de unas dos horas (`[09:09]`), el jueves de la semana siguiente en la CIGU (`[13:34]`, `[13:44]`, `[14:51]`, `[15:08]`); la franja horaria no quedó una sola (duda 10 de la limpia). **No ocurrió** (Ricardo, 2026-11-26). Reagendarla quedó en [[task-165]].
- **Un guion de una hoja** para esa discusión: qué está definido, qué no, qué ha dicho cada quien (`[08:25]`, `[09:45]`). Quedó en [[task-165]].

Ninguna decisión se escribió como ADR. Ricardo decidió el 2026-11-26 que el ADR del dictamen por respuesta nace en la sesión de implementación de [[task-204]], con el diseño del campo a la vista.

## Compromisos

**Ricardo:**

- Revisar si los medios puntos ya existen: `[04:34]`, «lo checo; asumamos que no está». Rubén, `[04:49]`: «no sé si le pueda echar un ojo a eso, por favor»; Ricardo, `[04:51]`: «Sí».
- Trabajar los dos ajustes «mañana mismo, para que ya arranque la revisión» (`[07:09]`), es decir el 13 de noviembre. En git no hay commits de código posteriores al 2026-11-10: [[task-204]] asume que ninguno está hecho.
- Preparar la hoja del guion «mañana», junto con los ajustes (`[09:45]`): [[task-165]].
- Avisar a Rubén cuando tenga noticias de los dos ajustes, para que se reúna con las revisoras y les explique: Rubén, `[16:40]`; Ricardo, `[16:44]`, «Sí, perfecto, claro que sí». Es un criterio de cierre de [[task-204]].
- La invitación a la reunión presencial, que dijo haber mandado (`[16:03]`, `[16:18]`).

**Rubén:**

- Verificar el arreglo de los nombres largos de los adjuntos: `[03:40]`, «Eso todavía no lo verifico […] pero lo checo».
- Revisar «el cuestionario completo a la luz del índice, de cómo se agregaría la información para generar el índice» (`[09:09]`).
- Reunirse con las revisoras para explicarles los ajustes cuando Ricardo le avise (`[16:40]`).

## Datos de la reunión

- **Información base:** entre 30 y 40 instituciones terminaron de subirla «y ya está validada» (Rubén, `[01:46]`). Lo que no ha terminado de subirse es la información de los ejes (Rubén, `[02:02]`–`[02:40]`).
- **Ejes:** el tiempo de llenado es variable; las que marcan «no» en el checklist tardan menos y las que tienen más que probar tardan más (Rubén, `[02:49]`); ya hay «unas tres o cuatro instituciones que terminaron de llenar la información de los ejes» (Rubén, `[03:03]`). Ricardo, `[02:45]`, esperaba que tardara «un montón».
- **Arreglo de nombres largos:** Ricardo contó que el error era de nombres demasiado largos y que ya lo había arreglado «justo antier» (`[03:19]`–`[03:20]`; la pregunta «¿Y cómo les ha ido con la plataforma?» se tomó como suya, duda 2 de la limpia). Es el record [[2026-11-10-hotfix-adjuntos-con-nombre-largo-y-punto]]. Rubén no lo había verificado (`[03:40]`).
- **La revisión de ejes frente a la de información base:** Rubén, `[04:56]`, «todo lo demás de la revisión es igualito»; Ricardo, `[05:03]`, «es muy parecido; de hecho me tardé bastante menos en eso».
- **Cuántas IES:** Ricardo preguntó si cuarenta no eran pocas (`[10:49]`–`[11:01]`). Rubén, `[11:02]`: no; lo más a lo que han llegado fue como 70, en 2018, y después 40; no quiso forzarlo porque está siendo pesado, y «lo más valioso de este primer ejercicio es afinar todo el circuito» para dejar listo un siguiente levantamiento.
- **El siguiente levantamiento:** Rubén, `[11:02]`, «no sabemos qué va a pasar en la universidad»; Ricardo preguntó por qué (`[11:42]`); Rubén, `[11:45]`, «el año que viene hay cambio de gobierno; se va a modificar también algo, pero no lo sabemos […] Pero eso es hasta octubre del año que viene» (de qué gobierno no se dice: duda 7). Ricardo, `[11:58]`: «Falta mucho».
- **Resultados en la plataforma:** Rubén, `[12:00]`, «en febrero; enero, si fuera posible». Anotado como dato en [[task-203]], frente al fin del compromiso el 11 de diciembre de 2026.
- **Visualizaciones:** Rubén, `[10:25]`, que se vayan conversando para que, validada la información, se puedan publicar los resultados. Ricardo, `[16:23]`, esperaba avanzar «al menos un par de días de la siguiente semana para la visualización o algo con eso».
- **La amplitud del cuestionario:** Ricardo preguntó cómo la tomaron y si sirvió el esquema (`[12:10]`). Rubén, `[12:20]`: «Nadie me reclamó»; `[12:24]`: en una asesoría del viernes anterior preguntó si tenían dudas sobre los ejes temáticos «y ni una sola pregunta»; las IES mandaron oficios a sus áreas para reunir la información. Ricardo, `[12:23]`: «OK, mira».
- **Un comentario de Ricardo, sin acuerdo:** `[12:48]`, en las tareas burocráticas como mandar oficios «justo la IA ayuda» (la lectura «la IA» frente a «la guía» es la duda 8 de la limpia).

## Fuera del grafo

Por la regla del CLAUDE.md del repo (los asuntos operativos entre Rubén y las IES no se registran en el grafo), lo que `[02:02]` dice del plazo de entrega y lo que `[12:24]` dice de la preocupación de las IES por tener más tiempo viven solo en la transcripción; no pasan a ninguna task ni a este acta como acuerdo.

## Respuestas de Ricardo (2026-11-26) y dudas resueltas

El coordinador leyó la limpia y preguntó cinco cosas; las respuestas literales de Ricardo:

> P1. No ocurrió
> P2. Correcto
> P3. Cerrarla
> P4. Ok tu recomendación.
> P5. Sí capturadora

Las preguntas eran: P1, si ocurrió la reunión presencial del 19 de noviembre; P2, si «las preguntas que no se dicen» de `[09:09]` son las que no tienen regla de puntaje, como la del 1.7 ([[task-111]]); P3, si [[task-152]] se cerraba como abandonada o se reorientaba a la revisión de ejes (la recomendación del coordinador era reorientarla); P4, la recomendación de no escribir ahora el ADR del «no acreditado» por respuesta y dejarlo para la sesión de implementación; P5, si el coordinador capturaba en `written.django` los cuatro feedbacks del pipeline que el primer ejecutor no pudo capturar (quedaron como fb-92 a fb-95 de ese repo). Lo que aterrizó:

- Los dos ajustes van en una task nueva con owner ai ([[task-204]]), sin ADR por ahora.
- [[task-173]] (a) recibe el nombre y la granularidad del «no» forzado; su casilla del dictamen no se marca, porque la granularidad de los medios puntos y el choque con `cp_partial`/`cp_partial_approved` siguen sin decirse.
- La reunión presencial del jueves 19 de noviembre no ocurrió. Reagendarla y preparar el guion nacieron como dos tasks nuevas, con owner ricardo y `parent` [[task-5]]; el mismo día Ricardo pidió fundirlas en [[task-165]] (la agenda pendiente con Rubén), porque no debían ser tasks ([[task-207]]). Viven ahí como una sección fechada 2026-11-26 y dos casillas.
- [[task-152]] (la sesión de acompañamiento con las becarias) se cerró como abandonada: según Rubén (`[01:46]`) la información base ya está validada, así que la ventana pasó.
- [[task-203]] recibe como dato el «febrero; enero, si fuera posible» de `[12:00]`, sin resolver nada.

**Duda 6 de la limpia, resuelta.** «Las preguntas que no se dicen» de `[09:09]` son, según aclaró Ricardo el 2026-11-26, las preguntas sin regla de puntaje, como la distribución de poblaciones del 1.7 ([[task-111]]). La aclaración quedó en la limpia marcada como tal y entra en el guion, que vive en [[task-165]].

Las dudas 1–5 y 7–10 de la limpia siguen como estaban: ninguna cambia el destino de lo que se aterrizó. La 5 (cuál de los dos ajustes es el corto) se usó con su lectura tomada, los medios puntos.

## Cobertura de la limpia

Todos los párrafos de la limpia quedan citados en una task o en este record. Los que no llevan contenido de proyecto quedan aquí, nombrados:

- Apertura y acuses, sin contenido: `[00:55]` (Rubén propone empezar por en qué momento del proceso están), `[01:12]`–`[01:14]`, `[01:59]`, `[03:16]`, `[07:19]` (Rubén ofrece dejar ahí los ajustes para pasar a otro tema), `[07:53]` y `[08:07]` (el paso a cómo se va a sistematizar y visualizar la información, que lleva a `[08:10]`), `[16:21]`, `[16:48]`, `[16:51]`, `[16:53]`.
- La agenda de la reunión presencial, en [[task-165]]: `[13:24]`, `[13:27]`, `[13:32]`, `[13:47]`, `[13:56]`, `[14:13]`, `[14:19]`, `[14:29]`, `[14:32]`, `[14:51]`, `[14:58]`, `[15:08]`, `[15:16]`, `[15:20]`, `[15:25]`, `[16:00]`, `[16:03]`, `[16:16]`, `[16:18]`. Ricardo iba a la Ibero en la mañana y tenía algo en la tarde (`[13:56]`) y debía estar en la del Valle a las 4 (`[14:46]`); Ricardo, `[15:16]`, preguntó si la reunión previa de Rubén acababa a la una.
