---
type: record
id: 2026-11-12-reunion-ruben
title: Reunión con Rubén, 12 de noviembre — transcripción limpia
date: 2026-11-12
source: ["[[2026-11-12-reunion-ruben_raw]]"]
offline_minutes: 17
---

# Transcripción limpia: reunión con Rubén, 12 de noviembre

Versión editada de la llamada de 17 min 4 s entre Ricardo (desarrollador de la plataforma ONIGIES) y Rubén (CIGU, responsable del ONIGIES), grabada el 12 de noviembre de 2026 a las 19:00 hora de la Ciudad de México. Fuente: [[2026-11-12-reunion-ruben_raw]], donde vive la salida sin tocar del pipeline y la URI del audio en el bucket privado.

**Qué se hizo aquí y qué no.** No se resumió: se conserva todo lo que se dijo sobre el proyecto, en el orden en que se dijo. Hablantes: A es Ricardo y B es Rubén. Los titubeos y las repeticiones se acortaron, y las colas de una o dos palabras que el pipeline abrió como turno ajeno con su propio timestamp («Porque», «El», «porque», «¿no?», «tengo.», «de una vez», «ejemplo.», «a poner», «OK,», «Sí,») volvieron a la frase a la que pertenecen. **Los timestamps son los ids de párrafo**: cada uno apunta a su párrafo en la cruda y al minuto del audio; un párrafo fundido de varios lleva todos sus timestamps, el primero como cabeza; un párrafo de la cruda partido entre dos hablantes lleva su timestamp en las dos mitades.

**Reasignaciones de hablante** (la cruda las conserva como salieron): «No» de `[02:40]` es de Rubén, que se corrige a sí misme, no de Ricardo; «¿Y cómo les ha» de `[03:19]` es de Ricardo, que sigue en `[03:20]` con su propia pregunta; «¿no?» al inicio de `[05:03]` es de Rubén; «lo tengo» de `[06:49]`–`[06:51]` es de Ricardo; «de una vez» de `[07:25]` es de Ricardo; «Oye,» al final de `[10:25]` y de `[12:00]` es de Ricardo; «No», «no» y «poquitas?» de `[11:01]`–`[11:02]` son de la pregunta de Ricardo («¿cuarenta no son poquitas?»); «ejemplo.» de `[13:11]` y «a poner» de `[14:46]` son de Ricardo.

**Correcciones de lectura aplicadas aquí.** Los pasajes dudosos se volvieron a transcribir con Whisper large-v3 local sobre el audio original (`[01:55]`–`[02:45]`, `[06:40]`–`[07:10]`, `[08:55]`–`[09:35]`, `[10:45]`–`[11:10]`, `[11:40]`–`[12:05]`, `[12:45]`–`[13:15]`, `[13:55]`–`[14:20]`, `[15:55]`–`[16:35]`); lo que esa segunda escucha cambia: en `[02:02]`–`[02:40]` la cruda dice «la fecha nueva límite para subir la información de la UNAM es limitada. La información vacía está subida», y lo dicho es «la fecha nueva, límite para subir la información base. No, la información base ya está subida» —«la UNAM es limitada» viene de una alucinación de Whisper en el pipeline, y la fecha nueva no llega a decirse—; «el cocinado completo» → «el cuestionario completo» en `[09:09]`; «las preguntas que no se dice» → «que no se dicen» en `[09:09]`; «¡Bah!» → «Va» en `[07:09]` (AssemblyAI y la segunda escucha); «yo tengo libre en la mañana como de 10 a 1, pero después de eso no tengo nada» → Rubén tiene algo de 10 a 1 y está libre después en `[14:13]` (AssemblyAI: «tengo ruido»; Whisper del pipeline: «estoy corriendo»; segunda escucha: «tengo regreso»; la frase siguiente y la propuesta de Ricardo «¿A la una podría ser?» solo cuadran con la mañana ocupada); «junto con el federal» se quita de `[11:45]` (solo lo trae el Whisper del pipeline, que en este audio alucina «UNAM» y «Universidad de México» una docena de veces; ni AssemblyAI ni la segunda escucha lo tienen); «porque no sabes qué va a pasar en la universidad» → pregunta en `[11:42]` (AssemblyAI y la segunda escucha); «eso es lo que quiero decirles» se añade en `[06:51]` (solo la segunda escucha lo trae); «la ayuda» → «la IA ayuda» en `[12:48]` (véase Dudas de lectura); «el CIGU» → «la CIGU» en `[14:51]` y `[15:08]`. El párrafo `[09:45]` de la cruda repite dos veces la misma frase («al mismo tiempo que vea estos puntos… mentalmente preparados para cómo van a ser todos estos temas»); aquí va una vez.

**Lo que se quitó por ajeno al proyecto**, y solo esto: `[00:03]`–`[00:52]`, la charla de arranque (el viaje de Ricardo a Guatemala y dos congresos, el cierre de año pesado de Rubén, la broma de Ricardo de que se inventa trabajo «que me pagan y que no me pagan»); y `[01:20]`–`[01:27]`, la pausa en que Ricardo pide un segundo («dame un segundito… Hola. Ya, perdona, acá andamos»), con la nota del pipeline sobre alucinaciones geográficas.

**Lo que quedó sin resolver está listado al final**, en «Dudas de lectura»; la 6 quedó resuelta por Ricardo el 2026-11-26. Lo que salió de la reunión está en [[2026-11-26-sesion-meeting-reunion-ruben-del-12-de-noviembre]].

---

## Transcripción

**Rubén**

`[00:55]` Pues si te parece, lo que podríamos hacer al principio es identificar en qué momento estamos del proceso. Yo te cuento de este lado qué ha pasado.

**Ricardo**

`[01:12]` `[01:14]` Sí, cuéntame, cuéntame, porque de este lado no ha pasado mucho, honestamente.

**Rubén**

`[01:46]` Ya, buenísimo. De nuestra parte logramos que la mayoría de las instituciones, entre 30 y 40, ya terminaran de subir la información base, y ya está validada.

**Ricardo**

`[01:59]` Ah, muy bien.

**Rubén**

`[02:02]` `[02:40]` El periodo límite para subir toda la información era el viernes 6 de noviembre. Evidentemente no logramos la fecha como lo habíamos previsto; es una tristeza, pero al mismo tiempo así es la realidad, y ya sabíamos que era una posibilidad. Entonces se definió que la fecha nueva, límite para subir la información base… No: la información base ya está subida. Lo que no ha terminado de subir es la información de los ejes.

**Ricardo**

`[02:45]` Bueno, pero eso va a tardar un montón, ¿no? Eso es como más lento.

**Rubén**

`[02:49]` `[03:03]` Es variable, porque hay instituciones que, al haber hecho el checklist, van poniendo «no, no, no», y eso les reduce mucho el tiempo de llenado. Creo que las que tienen más desafíos son las que tienen más trabajo, porque si tienen más trabajo tienen más cosas que probar, y se tardan mucho más en generar la información. Pero ya incluso hay unas tres o cuatro instituciones que terminaron de llenar la información de los ejes.

**Ricardo**

`[03:16]` Órale.

`[03:19]` `[03:20]` ¿Y cómo les ha ido con la plataforma? Este error, que por cierto era un error de nombres, porque los nombres estaban muy largos: había nombres tan largos que no podían compactarse —era un poco raro—, pero ya lo pude arreglar, justo antier, no sé.

**Rubén**

`[03:40]` Ajá. Eso todavía no lo verifico; las personas nos volvieron a escribir y ahí fue que te mandé el mensajito, pero lo checo. Lo que quería saber es si la función para que las revisoras puedan ponerles medios puntos a los avances ya la tenemos. Porque ahorita salí de… «no vayan a revisar todavía nada; métanse, chequen cosas, pero déjenme hablar con Ricardo», porque lo que habíamos conversado con él es que en la revisión iba a existir esa posibilidad, sobre todo porque las instituciones luego declaran cosas que se parecen mucho, y se acercan incluso mucho a lo que ahí se solicita, pero no necesariamente al punto en el que se está planteando. Y bueno, este era un tema que habíamos…

**Ricardo**

`[04:34]` Sí, habías… No, no está. Según yo no está. Estoy casi seguro de que no está, pero lo checo; asumamos que no está, porque es lo más probable.

**Rubén**

`[04:49]` Ajá. Entonces no sé si le pueda echar un ojo a eso, por favor.

**Ricardo**

`[04:51]` Sí.

**Rubén**

`[04:56]` `[05:03]` Y creo que es lo único que faltaría, porque todo lo demás de la revisión es igualito que como se revisa la información base, ¿no?

**Ricardo**

`[05:03]` Sí, es muy parecido; de hecho me tardé bastante menos en eso, casi nada.

**Rubén**

`[05:11]` Y creo que sería el único punto que tal vez sí sea más necesario atender.

**Ricardo**

`[05:18]` `[06:22]` Y creo que de una vez voy a hacer lo del forzar. ¿Te acuerdas de la respuesta de tu lado? Creo que habíamos dicho que íbamos a tener un estatus que fuera algo así como «rechazado», pero no puede ser por estatus, porque era por respuesta: que hubiera una forma de que tú pudieras poner que la institución dijo eso, pero no fue esa respuesta en específico. Porque no es a nivel de todo el observable, de todo el grupo —el grupo de preguntas, que es donde está el estatus—, sino que puede ser que tres sí las tengan bien y una no, y no quieran. Entonces, esta cosa de ustedes forzarlo: de una vez lo hago como forzar «no lo acreditaste», ni modo. Creo que era «no acreditado» o algo por el estilo, ¿no?

**Rubén**

`[06:22]` Ajá. Sí, es «no acreditado». Solo, si puedes, no ponerle una cosa así tan roja, como de tache de primaria; estaría muy bueno. Luego esas cosas, aun cuando son muy cuidadosas, la gente las puede leer como medio mala onda. Entonces sí, sí se necesita, porque en realidad eso nos va a ahorrar muchísimo tiempo; si no, lo que vamos a tener casi casi es que reunirnos con las instituciones y rogarles: «por favor, cambia tu…».

**Ricardo**

`[06:49]` `[06:51]` Sí, sí, sí, justo, sí, lo tengo.

**Rubén**

`[06:51]` Eso es lo que quiero decirles: si tienes algo, mándalo; pero como no está acreditado, ya te lo puse como «no hay comprobable, no está acreditado», y ya, ahí se acabó la historia. Ya estuvo. Eso va a ayudar mucho.

**Ricardo**

`[07:09]` Va. Creo que es algo relativamente corto y puedo trabajarlo mañana mismo, para que ya arranque la revisión.

**Rubén**

`[07:19]` Si quieres lo podríamos dejar así, porque lo otro que yo quería hablar contigo era…

**Ricardo**

`[07:25]` `[07:26]` Dime; no, sí, dime: de una vez hablemos, porque esto creo que es un trabajo relativamente corto. La otra parte, la del forzado, lleva un poco más, porque hay que ver en qué estatus está y no sé qué; hay más cositas. Pero lo del no acredita… o sea, lo de los medios puntos, creo que va a ser un poco más fácil. Pero conversemos, conversemos de una vez.

**Rubén**

`[07:53]` Bueno, si quieres no lo agotamos; nada más lo dejamos para ver si lo hablamos la próxima semana. Pero yo creo que ya llegó el momento de hablar de cómo se va a sistematizar la información, cómo…

**Ricardo**

`[08:07]` …se va a visualizar, ¿no? ¿Así, o cómo?

**Rubén**

`[08:10]` Sí, pero ves que nunca hemos cerrado el tema de finalmente cuánto va a valer.

**Ricardo**

`[08:18]` Ah, sí, eso es un tema largo.

**Rubén**

`[08:21]` Por eso no quise hablarlo ahorita, porque no tengo tanta energía, la verdad.

**Ricardo**

`[08:25]` Y además creo que está bien recopilar la información que necesitamos para eso, tenerla clara: qué sí está definido, qué no, qué hemos dicho cada uno, que es algo que yo tengo registrado. Entonces puedo preparar algo muy claro para la conversación: genero yo un guioncito para que tengamos muy claro qué tenemos que decidir, y tomar las decisiones. Y sugiero que esa discusión sea presencial, porque es un poco más compleja; estando presencialmente es más fácil.

**Rubén**

`[09:09]` Yo también me preparo. Incluso, ¿te acuerdas que tú me habías preguntado qué va a pasar con las preguntas que no se dicen, por ejemplo, la de la distribución de las poblaciones? Hay cosas que hay que resolver. Pero bueno, voy a revisar el cuestionario completo a la luz del índice, de cómo se agregaría la información para generar el índice, y si quieres lo vemos la próxima semana, un día que quizás podamos vernos presencialmente unas dos horas.

**Ricardo**

`[09:45]` Si quieres acordar de una vez, lo que puedo hacer es, mañana, al mismo tiempo que vea estos puntos —los puntos que acordamos que libero—, preparar al menos una lista de temas que implican esa discusión, no muy extensa: una hojita con los puntos principales que hay que discutir, para que lleguemos al menos mentalmente preparados para cómo van a ser todos estos temas. ¿Va?

**Rubén**

`[10:25]` Y por lo mismo también estaría el tema de las visualizaciones, que lo vayamos también conversando para que, una vez que esté validada toda la información, estemos ya en condiciones de publicar los resultados.

**Ricardo**

`[10:25]` `[10:49]` `[11:01]` `[11:02]` Oye, me preocupa un poco lo del número: es poquito, ¿no? Fueron poquitas, ¿no? ¿Cuarenta no son poquitas?

**Rubén**

`[11:02]` No. Lo más a lo que hemos llegado fue como a 70, pero eso fue como en 2018, y después fueron 40. Y mira, te digo una cosa: yo tampoco quise forzarlo tanto, porque la verdad sí está siendo bien pesado. Creo que lo más valioso de este primer ejercicio es afinar todo el circuito, todo lo que tiene que afinarse, y una vez que esté listo, ya podemos hacer un siguiente levantamiento más adelante —que no sabemos qué va a pasar en la universidad—, pero por lo menos dejar listo todo.

**Ricardo**

`[11:42]` ¿Por qué no sabes qué va a pasar en la universidad?

**Rubén**

`[11:45]` Porque el año que viene hay cambio de gobierno; se va a modificar también algo, pero no lo sabemos, y por eso yo lo que quiero… Pero eso es hasta octubre del año que viene.

**Ricardo**

`[11:58]` Falta mucho.

**Rubén**

`[12:00]` Yo quisiera que la plataforma tuviera resultados en febrero; enero, si fuera posible.

**Ricardo**

`[12:00]` `[12:10]` Oye, ¿y cómo han tomado esto de la amplitud del cuestionario y todo eso? ¿Va bien? ¿Sirvió el esquema como lo puse?

**Rubén**

`[12:20]` Nadie me reclamó. Nadie me reclamó.

**Ricardo**

`[12:23]` OK, mira.

**Rubén**

`[12:24]` Incluso ya tuve una asesoría el viernes pasado: les pregunté si tenían dudas respecto de los ejes temáticos, y ni una sola pregunta. La preocupación era la prórroga, tener más tiempo, porque lo que hicieron fue agarrar el cuestionario y mandar oficios, solicitudes a las áreas, para aglutinar la información y poder reportarla; pero no parece que tengan dudas.

**Ricardo**

`[12:48]` `[13:11]` Además, yo creo que en este tipo de cosas —contestar algunas preguntas, mandar esas cosas— justo la IA ayuda, así como «ayúdame a mandar un oficio a estas cosas»; son cosas burocráticas que luego pesan mucho, y siento que ahora son más fáciles, por ejemplo.

**Rubén**

`[13:11]` Sí. Entonces, pues eso: si podemos, en esta reunión presencial de la semana que viene hablamos del índice, y lo que alcancemos a hablar de la visualización.

**Ricardo**

`[13:24]` OK. ¿Qué día te queda bien?

**Rubén**

`[13:27]` `[13:34]` Vamos a ver. Está pesada la semana que viene, pero sí hay que vernos. Creo que podría ser el jueves, porque el miércoles no puedo.

**Ricardo**

`[13:32]` `[13:44]` Sí, el jueves queda. ¿A qué hora?

**Rubén**

`[13:47]` Después de las… casi, si pudiera ser en la tarde, me saldría muy bien.

**Ricardo**

`[13:56]` ¿Sí? ¿A qué hora? Déjame ver, porque estoy casi seguro de que iba a ir a la Ibero en la mañana, y luego en la tarde tengo… ¿A qué hora tú planteabas?

**Rubén**

`[14:13]` En la mañana, como de 10 a 1, tengo algo; después de eso no tengo nada.

**Ricardo**

`[14:19]` ¿A la una podría ser? De 1 a 3, o de 2 a 4.

**Rubén**

`[14:29]` Me queda mejor.

**Ricardo**

`[14:32]` `[14:46]` OK… ¿o el miércoles? No, sí, está bien: de 2 a 3:45, porque me tengo que ir 15 minutos antes para llegar a la del Valle a las 4. Pero creo que sí lo logro. Me lo voy a poner como de 1:45 a 2:45, ¿cómo ves?

**Rubén**

`[14:51]` OK. ¿Quieres ahí en la CIGU, verdad?

**Ricardo**

`[14:58]` Sí, o donde tú quieras… si quieres vernos en el…, y podemos aprovechar y comer.

**Rubén**

`[15:08]` Creo que por esta ocasión sí está bien en la CIGU, porque ya tengo una reunión previa; chance, si no acaba a tiempo, llego tarde.

**Ricardo**

`[15:16]` Pero la reunión previa acaba a la una, ¿no?

**Rubén**

`[15:20]` `[15:25]` Sí, pero si se extiende, puede que llegue tarde a verte. A las dos estoy libre, pero no sé si a la una, una y media, me desocupo.

**Ricardo**

`[15:25]` `[15:29]` OK. Pues mira, ¿te parece si lo ponemos como que, si te desocupas antes, nos vemos allá, y aprovechamos y comemos? ¿Qué te parece?

**Rubén**

`[16:00]` Sí, sí, está bien. Si quieres nos vamos escribiendo. De todos modos nos apartaríamos de dos a tres, ¿verdad?

**Ricardo**

`[16:03]` Bueno, yo puse un poquito antes: te mandé la invitación de 1:45 a 3:45.

**Rubén**

`[16:16]` Lo voy a poner a la una y media.

**Ricardo**

`[16:18]` Yo te mandé la invitación.

**Rubén**

`[16:21]` Ya está. Muy bien.

**Ricardo**

`[16:23]` Pues ya estamos. Muchas gracias. Estamos en ruta, y sí puedo avanzar no solo mañana: espero poder avanzar al menos un par de días de la siguiente semana para la visualización o algo con eso.

**Rubén**

`[16:40]` `[16:46]` Si mañana tienes noticias de estos dos ajustes, ¿me podrías mandar un mensajito, para reunirme con las revisoras y explicarles?

**Ricardo**

`[16:44]` `[16:48]` Sí, perfecto, claro que sí. Vale, pues.

**Rubén**

`[16:51]` Muchas gracias, Ricardo. Que descanses.

**Ricardo**

`[16:53]` Bonita noche. Bye.

---

## Dudas de lectura

Lo que no quedó resuelto al limpiar, o se resolvió con una lectura que conviene poder auditar. Cada entrada lleva el timestamp, el fragmento como salió del pipeline y la lectura tomada.

**1. `[02:02]`–`[02:40]` — la fecha nueva no se dice.** Cruda: «Entonces se definió que la fecha nueva límite para subir la información de / la UNAM es limitada. La información vacía está subida.» La segunda escucha oye que Rubén empieza a decir la fecha nueva para la información base y se corrige («No, la información base ya está subida»); ninguna de las tres transcripciones tiene la fecha nueva de los ejes. Se queda así: en el audio no hay fecha.

**2. `[03:19]`–`[03:20]` — quién pregunta «¿Y cómo les ha ido con la plataforma?».** AssemblyAI parte la frase: «¿Y cómo les ha» a Rubén, «ido con la plataforma?» a Ricardo, que sigue hablando del error de nombres. Tomada como de Ricardo entera: Rubén acababa de informar el avance y la pregunta encadena con la explicación de Ricardo. Lectura alternativa: Rubén pregunta y Ricardo contesta con el error.

**3. `[03:40]` — «ahorita salí de… no vayan a revisar todavía nada».** No se dice a quién se lo dijo Rubén; por `[16:46]` («para reunirme con las revisoras y explicarles») lo más probable son las revisoras. No se añadió el destinatario.

**4. `[06:51]` — «no hay comprobable».** Así en las tres transcripciones; puede ser «no hay comprobante». Conservado.

**5. `[07:26]` — cuál de los dos ajustes es el corto.** Cruda: «La otra parte del forzado lleva un poco más… pero lo del no acredita, o sea, lo de los medios puntos creo que va a ser un poco más fácil.» Ricardo empieza a decir «no acredita» y se corrige a «medios puntos»; en `[05:18]`–`[06:22]` el forzado y el «no acreditado» son la misma cosa. Lectura tomada: los medios puntos son lo corto y el forzado a «no acreditado» lleva más.

**6. `[09:09]` — «las preguntas que no se dicen» (resuelta).** Así en la segunda escucha («que no se dice» en la cruda). El sentido no se fija: el ejemplo es «la de la distribución de las poblaciones», sobre la que Ricardo había preguntado «qué va a pasar». **Aclaración de Ricardo, 2026-11-26** (añadida después de la limpieza; el párrafo `[09:09]` no se tocó): son las preguntas sin regla de puntaje, como la distribución de poblaciones del 1.7 ([[task-111]]).

**7. `[11:45]` — «cambio de gobierno».** No se dice de qué gobierno. El Whisper del pipeline añade «junto con el FEDERAL» y luego «sobre UNAM»; la segunda escucha oye «Seguramente se va a modificar también algo el asilo» (sic, ininteligible) y «pero eso es hasta octubre del año que viene, o sea, no creas que es enero». Se conservó la forma de AssemblyAI sin «junto con el federal».

**8. `[12:48]` — «justo la IA ayuda».** Cruda: «como que justo la ayuda»; AssemblyAI: «como que justo la idea como que ayuda»; segunda escucha: «justo la guía como que ayuda». Tomada «la IA» por lo que sigue («así como “ayúdame a mandar un oficio a estas cosas”… ahora son más fáciles»). Lectura alternativa: «la guía» del cuestionario.

**9. `[14:13]` — qué tiene Rubén de 10 a 1.** Cruda: «tengo libre»; AssemblyAI: «tengo ruido»; Whisper del pipeline: «estoy corriendo»; segunda escucha: «tengo regreso». Fijado solo que está ocupade en esa franja.

**10. `[14:29]`, `[14:46]`, `[16:00]`–`[16:16]` — la hora del jueves.** «Me queda mejor» no dice cuál de las dos opciones («de 1 a 3, o de 2 a 4»). Después Ricardo dice «de 2 a 3:45», luego «como de 1:45 a 2:45», y la invitación que dice haber mandado es «de 1:45 a 3:45»; Rubén dice «nos apartaríamos de dos a tres» y «lo voy a poner a la una y media». En el audio no queda una sola franja acordada; sí el día (jueves de la semana siguiente) y el lugar (la CIGU).
