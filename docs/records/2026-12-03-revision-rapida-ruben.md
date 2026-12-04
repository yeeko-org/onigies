---
type: record
id: 2026-12-03-revision-rapida-ruben
title: Revisión rápida con Rubén, 3 de diciembre — transcripción limpia
date: 2026-12-03
source: ["[[2026-12-03-revision-rapida-ruben_raw]]"]
---

# Transcripción limpia: revisión rápida con Rubén, 3 de diciembre

Versión editada de la llamada de 30 min 5 s entre Ricardo (desarrollador de la plataforma ONIGIES) y Rubén (CIGU, responsable del ONIGIES), grabada con el celular el 3 de diciembre de 2026 a las 13:08, sobre los medios puntos y el «no acreditado» en la revisión de los ejes del cuestionario. La grabación empieza con la conversación ya en curso. Fuente: [[2026-12-03-revision-rapida-ruben_raw]], donde vive la salida sin tocar del pipeline y la URI del audio en el bucket privado.

**Qué se hizo aquí y qué no.** No se resumió: se conserva todo lo que se dijo sobre el proyecto, en el orden en que se dijo. Hablantes: A es Ricardo y B es Rubén. Los titubeos y las repeticiones se acortaron, y las colas de una o dos palabras que el pipeline abrió como turno ajeno con su propio timestamp volvieron a la frase a la que pertenecen. **Los timestamps son los ids de párrafo**: cada uno apunta a su párrafo en la cruda y al minuto del audio; un párrafo fundido de varios lleva todos sus timestamps, el primero como cabeza; un párrafo de la cruda partido entre dos hablantes lleva su timestamp en las dos mitades. Cuando la cruda tiene dos o tres párrafos con el mismo timestamp, aquí se escribe una sola vez en cada lado donde cae.

**Audio.** El original (AAC 256 kbps estéreo, 58 MB) se comprimió antes de transcribir a AAC mono 64 kbps (14.9 MB), el formato de las grabaciones anteriores; esa copia es la que está en el bucket.

**Segunda escucha.** Todo el audio se volvió a transcribir con faster-whisper large-v3-turbo local, y las atribuciones dudosas se midieron con embeddings de voz (wespeaker) contra tramos largos de cada hablante; las cifras de similitud van entre paréntesis donde decidieron algo.

**Reasignaciones de hablante** (la cruda las conserva como salieron): «O sea, yo» de `[01:51]` es de Rubén; «una postura» de `[02:42]` es de Rubén («tengo una postura así como súper neutra»); «y» de `[05:47]` es de Rubén; «nombres» de `[06:01]` es de Rubén («Pero no sé los nombres, nada más»: Rubén 0.51, Ricardo 0.12); «Pero» de `[09:03]`, «que» de `[09:31]` y «entonces» de `[09:32]` son de Rubén; «Está» al final de `[10:17]` es de Rubén («Está bien, porque si no…»); «todas.» al inicio de `[10:58]` es de Rubén («eso hay que validarlo todo»); «si no creas muchas reglas,» de `[14:11]` y «hay» de `[14:13]` son de Rubén; la última frase de `[14:23]` y «¿No» de `[15:07]` son de Rubén («Y eso ya se explica en la metodología…»: Rubén 0.77, Ricardo 0.23); «y sin darles muy complicado» de `[15:35]` se parte: «darles» cierra la frase de Rubén y «muy complicado» es de Ricardo (Rubén 0.65 / Ricardo 0.69 en cada mitad); «y no» de `[16:21]`, «y» de `[18:16]` y «¿y...» al final de `[20:46]` son de Rubén; «ya.» de `[23:09]` es de Ricardo; «quieres...?» de `[25:24]` es de Rubén («¿O tú quieres…?»); «pero» de `[28:24]` abre la frase de Rubén de `[28:28]`; «vamos» de `[28:57]` es de Rubén; «Ah no, los» al final de `[29:08]` es de Rubén («Ah, no, los correos los tenemos»). Comprobadas y sin cambio: «creo que es mejor que la IES pueda hacerlo» de `[09:32]` es de Ricardo (0.76 contra 0.18); «Yo digo que lo pongamos libre» de `[13:28]` es de Ricardo (0.77); «¿Beneficios?» de `[02:53]` es de Ricardo (0.57); «O sea, no tenga la posibilidad» de `[22:40]` es de Rubén (0.57).

**Correcciones de lectura aplicadas aquí** (segunda escucha y AssemblyAI contra el Whisper del pipeline): en `[05:48]` Rubén termina «ponerles medio punto o ponerle cero» (la cruda corta en «ponerle…»; «cero» solo lo trae la segunda escucha); en `[06:03]` «se multiplica por 0.5» («punto cinco» en la segunda escucha); en `[08:18]` «una distinción entre instituciones», no «entre estos ejes», y «si te aprobamos todo», no «si te probamos»; en `[12:29]` se quita «Yo preferiría que se escuche», que solo trae el Whisper del pipeline; en `[14:23]`–`[15:07]` lo dicho por Rubén es una afirmación, «Y eso ya se explica en la metodología, porque como no hemos hecho todavía la fórmula, no vaya a ser que luego decidamos otra cosa y ya comunicamos», no la pregunta «¿No hemos hecho todavía la fórmula?»; en `[15:38]` se restituye «Pero lo que sí requerimos es»; en `[16:24]` se restituye «lo mismo habría que hacer con transversalidad orgánica… perdón, la sectorial»; en `[17:09]` se quita «la información de la salud», que solo trae el Whisper del pipeline, y el ejemplo queda «la política de licencias de maternidad»; en `[18:47]` «esa sí está bien que no se le ponga esa opción»; en `[19:04]` «No tengo el dato»; en `[19:12]` «tanto de institucionalización» (AssemblyAI y la segunda escucha: «distritalización»); en `[21:14]` «déjame pensarlo», no «deja de pensarlo»; en `[22:41]` «las IA lo hacen bastante bien», no «las guías»; en `[25:54]` «muy claro, como una cosa final»; y en `[26:22]` **«negar el parcialmente solo cuando sea muy claro que no aplica»**: la cruda dice «El parcialmente solo cuando sea muy claro que no aplica», que invierte la frase (AssemblyAI y la segunda escucha traen «negar el parcialmente»). En la cruda hay dos notas de Gemini (en `[00:48]` y en `[23:39]`) y una cabecera de participantes con «Nombres probables: Rubén, Ale»; «Ale» no aparece en el audio.

**Lo que se quitó por ajeno al proyecto**, y solo esto: en `[04:42]`, el corte de internet de Ricardo («Hola, hola… Mi internet se fue por un segundo. Perdón, ¿quién está hablando? Ya me perdí, perdón»), tras el cual Rubén repite lo que estaba diciendo en `[05:22]`; y el «Mmm-hmm» de Rubén dentro de `[13:28]`.

**Lo que quedó sin resolver está listado al final**, en «Dudas de lectura».

---

## Transcripción

**Ricardo**

`[00:03]` O sea, para los puntos medios existen como… no sé si me lo dijiste para las preguntas estas que son un chingo, que son entre 4 y 10, de institucionalización, o para la pregunta general. Te decía que no afectaba nada que pusiera… o sea, justo esa pregunta de sí o no, la pregunta de los observables, no impacta en nada, no genera: alguien puede tener cero a pesar de que ponga «sí» (las tres fuentes: «ponga así»), como bien lo dijiste, porque ninguna de las preguntas de institucionalización ni transversalización aplicaban.

**Rubén**

`[00:45]` Son unas preguntas como de cortesía. Exacto.

**Ricardo**

`[00:48]` Como para ver qué sí vas a completar y qué no. Entonces no sé si ahí valga la pena poner esto de parcialmente, porque da igual. No sé si todas las preguntas como…

**Rubén**

`[01:08]` Sí, creo que el tema más apremiante, o lo que es más importante, es que esa opción de dar puntos medios se habilite para la batería de institucionalización, porque…

**Ricardo**

`[01:25]` Sí, sí, está bien, va. O sea, si me dices que no va el tema del parcialmente en la pregunta observable, pues no va y todo bien.

**Rubén**

`[01:39]` `[01:51]` `[01:52]` O sea, si por la forma como estás programando es más fácil hacer que aparezca también ahí y te ahorra tiempo, esa puede ser una buena razón para que se quede, porque de todos modos no va a afectar. Digo, no, no te quiero pedir trabajo que no va a…

**Ricardo**

`[01:55]` `[02:19]` Eso es súper, súper simple, porque en realidad, como te digo, no afecta nada; es solo una opción que es muy fácil agregar. Lo agregaría, o mi interés de agregarlo es para que alguien nos diga: «Ah, es que no tengo esto completo», ¿no? Como están redactadas las preguntas, podría ser que sea como de «pues es que cuenta, pero más o menos», ¿sabes? Para que lo abran, para que se pueda explorar por dentro. Pero bueno, si no es problema y crees que suma, lo agrego. Si crees que no suma, no lo agrego. Tú dime.

**Rubén**

`[02:41]` `[02:42]` Yo creo que tengo una postura así como súper neutra, porque no alcanzo a identificar que cause algún problema. Va, pero tampoco…

**Ricardo**

`[02:53]` ¿Beneficios?

**Rubén**

`[02:56]` Ajá. Pero puede que sí; realmente no lo he pensado.

**Ricardo**

`[02:58]` `[03:40]` Pues mira, lo agrego, yo creo que está bueno. Ahora sí, el punto importante, ¿no?: ¿qué nombre le ponemos al no acreditado? Son como tres posibilidades, o tal vez dos: una es dejar en blanco, si queda igual; poner punto medio o parcialmente o lo que sea —vemos ahorita qué frase o qué palabra—; o poner no acreditado. Cualquiera de esas tres posibilidades por cada pregunta. Esa es la idea. Solamente lo van a tener las preguntas de institucionalización. Pero bueno, primero definamos el nombre, que eso es sencillo.

**Rubén**

`[04:02]` A ver, ¿te puedo preguntar una cosa antes? ¿Cómo podríamos manejar la cuestión de la revisión? ¿Te acuerdas que antes lo que hacíamos era plantearle a las instituciones que no estaba suficientemente acreditado el ítem…

**Ricardo**

`[04:21]` …y que lo movieran, ¿no?

**Rubén**

`[04:23]` Y entonces nos decían: «Ah, sí, es cierto, me faltó adjuntar este documento, donde está». Y ya: «Ah, bueno, nomás faltaba evidencia». Entonces lo que le devolvíamos era, como le hicimos con buenas prácticas, la solicitud de cambios, o como ya le hicimos con la información base, ¿verdad? Yo creo que sí hay que darles en primer lugar esa opción.

**Ricardo**

`[04:42]` Claro, es como la primera vuelta al menos, ¿no? Una vuelta; no al primer putazo. Como ahorita podrían empezar a revisar y no pasa nada, ¿no?

**Rubén**

`[05:22]` Yo estaba diciendo el tema de que quizás hay que dejar la ruta que incluso ya habías trabajado, que ya habíamos conversado, de en primer lugar agotar la cuestión de la revisión.

**Ricardo**

`[05:34]` Sí, sí, sí. Claro.

**Rubén**

`[05:36]` `[05:47]` `[05:48]` Entonces ahí yo creo que le voy a decir a mis compañeras que les demos nada más dos rondas. Una para pedirles que cambien, y si ya subsanan, pues ya se le da acreditado. Si no lo cambian, hay que insistir, y si en esa segunda vuelven a mandar lo mismo o se nota claro que no tienen, pues ya entonces tendrían la opción de ponerles medio punto, o ponerle cero.

**Ricardo**

`[05:59]` Ajá, sí, exacto, exacto.

**Rubén**

`[06:00]` `[06:01]` Pero no sé los nombres, nada más.

**Ricardo**

`[06:03]` `[06:23]` Ajá. La idea es que no cambias la respuesta: la respuesta sigue siendo la respuesta de la IES, y tienes una segunda cosa, que es esta cosa de acreditado. Entonces, si es parcialmente, eso se multiplica por 0.5, y si es no acreditado, se multiplica por cero. Y ya: no pierdes la respuesta de la IES y sabes cuál fue la calificación. Ahora, yo creo que esa calificación solo debería ocurrir cuando ya es la definitiva; no tendría sentido poner eso y mandarla de regreso a la IES, ¿me explico?

`[06:51]` `[07:22]` Y entonces, como lo estoy elaborando, hay un nuevo estatus que es «aprobado con ajustes», o no sé si es la palabra correcta: con ajustes, con validación, con correcciones o algo así. Hay que pensar bien la palabra; todavía no llego a esa parte de cuál palabra podría funcionar. Algo que le quede claro a la IES: que sí está aprobado, que ya está en un estatus final, pero que sí hubo cosas que se modificaron. O lo ponemos simplemente en «aprobado» y que aparezca una lista: en este observable, tantas se pusieron como no acreditadas y tantas se pusieron parcialmente acreditadas, o lo que sea. No sé, ¿cuál opción te gusta más?

**Rubén**

`[08:00]` La segunda la veo bien, porque finalmente sí está aprobada: su información se va a publicar, y lo que no se aprobó fueron ítems particulares, por las razones que correspondan, ¿no?

**Ricardo**

`[08:10]` Entonces no le ves sentido a poner uno que diga «aprobado con ajustes» o algo así.

**Rubén**

`[08:18]` No, va a confundir. Tenemos como una distinción entre instituciones, pero no sabríamos… no nos orientamos a dividir nada. No pasa nada si te aprobamos todo o nada más algunas cosas; de todos modos, el resultado es lo que va a importar, ¿no?

`[08:18]` `[09:03]` `[09:31]` `[09:32]` Lo que te quería preguntar, Ricardo: pensemos en el escenario de una institución que subió todo bien, subió bien sus probatorios, e incluso pone, por ejemplo, imagínate: «No tenemos una sala de lactancia, pero tenemos un espacio de lactancia», ¿no? Quién sabe, pero tal vez es algo parcial. Entonces, desde el principio ya te están diciendo que es parcial; no te están diciendo que tienen todo. Pero no les habíamos dado la opción —hubiera estado bueno que sí tuvieran ese botoncito desde el principio; no se nos ocurrió, a mí particularmente no se me ocurrió—. Entonces, ya están declarando que es parcial, y básicamente lo que harían las revisoras es confirmar que es un avance parcial y modificar el sí al no; no habría que solicitarle que haga ajustes en ese caso. Entonces, nada más.

**Ricardo**

`[09:32]` Sí, yo creo que es mejor que la IES pueda hacerlo.

**Rubén**

`[09:37]` Sí, la verdad es que para el año que viene…

**Ricardo**

`[09:40]` Podemos aplicarlo ahora ya. Podemos mandar un correo a la gente —te puedo mandar la lista de correos de todas las personas que están registradas— y decir: «Habilitamos esto porque nos dimos cuenta de que había instituciones que lo requerían, porque no entra aquí ni allá», y no pasa nada. Eso es lo que se me ocurre. Y ya, para que no tengamos dos desarrollos dependiendo de la temporalidad, sino uno solo.

**Rubén**

`[10:12]` Sí, las IES ya saben, porque yo ya se lo he dicho muchas veces, que va a haber posibilidad de…

**Ricardo**

`[10:17]` Pues lo ponemos de una vez; yo digo que lo pongamos de una vez.

**Rubén**

`[10:17]` `[10:21]` Está bien, porque si no también va a ser raro que no les aparezca el botón a las IES y luego con la revisión aparezca el botón, no sé qué pasaría.

**Ricardo**

`[10:26]` Exacto, exacto. Justo era una de las preguntas: si la IES ve la calificación de… Entonces, a ver: tendríamos sí completo; el parcialmente, que ahorita vemos qué nombre le ponemos; y no. Si ponen que no, eso ya no se califica.

**Rubén**

`[10:55]` `[10:58]` Valida ya. Eso hay que validarlo todo.

**Ricardo**

`[10:58]` Eso no necesita una revisión, una acreditación, pues, ¿no? Luego están los que pusieron parcialmente: sí puedes poner no acreditado. Aunque la IES dice «yo esto lo hice parcialmente», es ni siquiera parcialmente. Y en el sí te puedo decir: «Sabes qué, te voy a regresar a parcialmente o a no acreditado». Creo que esas serían las posibilidades. Entonces sí, así lo podríamos hacer.

**Rubén**

`[11:36]` Y la revisora puede confirmar lo que plantearon las IES, y para el caso de sí y parcialmente, puede determinar que no se cumple con ese nivel de avance y asignarle el valor que correspondería conforme…

**Ricardo**

`[12:07]` Sí, que es 0 o 0.5, sí.

**Rubén**

`[12:09]` Y si pusieran parcialmente, también podrían, si las revisoras ven que hubo mucha autoexigencia y en realidad sí estaba cumplido, pasarlo a uno. Van a ser pocos casos, pero ¿se podría también?

**Ricardo**

`[12:20]` Lo estoy diseñando en este momento, así que es un buen momento para agregarlo, sí.

**Rubén**

`[12:29]` Porque como no conozco la casuística, hasta que empiecen a llegar los casos me voy a dar cuenta de cómo están contestando las IES, y es la primera vez que lo hacemos; así que mejor tener la solución antes de que se presente el problema, ¿no?

**Ricardo**

`[12:39]` De acuerdo, sí. Entonces, de alguna forma, la calificación final de la IES depende prácticamente… casi casi la revisora la pone.

**Rubén**

`[12:56]` Casi casi casi.

**Ricardo**

`[12:57]` Sí: pone todo bien, pone mitad o pone no; o pone sí. Exacto. OK, va. Veo cómo lo resuelvo, porque ya no es una multiplicación simple, sino como dos cositas, pero creo que no va a ser complicado, porque además yo ya no voy a hacer esa parte: la hace la IA. Lo que yo tengo que hablar con la IA es la definición, la base de datos. Entonces, bien, perfecto, me parece bien.

`[13:28]` Ahora, si alguien puso que no, yo no lo regresaría a parcial: si pone que no, es no y ya. ¿O permitirías algo libre? Que la revisora pueda, a cualquier pregunta, no importa si puso sí, parcialmente o no, poner una calificación final: si es no, decir «OK, no»; o si la IES puso que no, que la revisora pueda poner «ah, pues sí», «parcialmente». Yo digo que lo pongamos libre y ya.

**Rubén**

`[14:11]` `[14:12]` `[14:13]` Sí, mejor, porque si no creas muchas reglas, y mejor hay que plantear lo que tú acabas de decir: la revisora tiene que tener todos los elementos para saber cuál es el puntaje de la institución, independientemente de lo que la institución haya dicho de sí misma.

**Ricardo**

`[14:23]` Ahora, ¿qué nombre le ponemos? Y también ahora me pregunto si ponemos el 0.5 o no. ¿Ponemos «parcialmente», ponemos «mitad»? ¿Qué palabra ponemos para esa respuesta, que ya cambia, ¿no? Porque ya no es solo la calificación de la acreditación; ya no es «parcialmente acreditado», sino tal vez «parcialmente». Yo creo que la palabra «parcialmente» funciona. No sé si pongamos algo como «vale la mitad», o no hace falta explicar eso.

**Rubén**

`[14:23]` `[15:05]` `[15:07]` Y eso ya se explica en la metodología, porque como no hemos hecho todavía la fórmula, no vaya a ser que luego decidamos otra cosa y ya comunicamos.

**Ricardo**

`[15:10]` Sí, está bien. Va, va, va. Bien. Oye, en un mensaje pusiste lo de tanto transversalización como…

**Rubén**

`[15:24]` Ah, lo de transversalidad: no necesitamos puntos medios, porque ahí, con que hayan hecho una cosa en las estructuras que declararon, o una acción para los sectores, con eso se valida, ¿no? Sería dificilísimo darles…

**Ricardo**

`[15:35]` Sí, está como muy complicado.

**Rubén**

`[15:38]` `[16:21]` Pero lo que sí requerimos es que se pueda validar el número. Por ejemplo, nos pasa que dicen: «Tengo 20 áreas académicas y en las 20 hicimos cursos», y luego vemos la lista y fue un área que lo ofreció a quien quisiera ir; pues esa es un área, no son 20. Entonces ahí sí necesitamos que las revisoras puedan pedir ajustes para que el número corresponda con lo que efectivamente hicieron las instituciones a nivel de transversalidad. Y si se niegan a hacer el cambio después de dos rondas, que las propias revisoras puedan poner: «No, pues aquí puso 20, pero es 1». Porque lo que pasa es que en la experiencia pasada —creo que te había contado, ¿no?— se niegan a hacer los cambios y no podemos meternos a su user a hacer el ajuste.

**Ricardo**

`[16:24]` `[16:50]` Ah, eso no lo tenía contemplado: que la revisora pudiera cambiar también el número de instancias académicas y administrativas. No lo tenía contemplado, pero lo agrego. Y bueno, reviso los otros tipos de preguntas, porque hay unas preguntas… Yo creo que lo mismo habría que hacer con transversalidad orgánica… perdón, la sectorial: estos sectores sí y estos sectores no, que puedas validar. O «valido todo» o «quiero hacer ajustes»: algo así, muy simple, para que las revisoras puedan hacer los ajustes.

**Rubén**

`[17:09]` `[18:16]` Por ejemplo, en la sectorial te pueden decir que es para todos los sectores, por ejemplo, la política de licencias de maternidad: «Eso es para todos los sectores». Y lo analizas y es una política laboral; entonces, de entrada, excluye al sector estudiantil, al alumnado. ¿Sí me explico? Y lo que pasa es que si no generamos este mecanismo, las IES pueden negarse a modificar el dato, tardarse mucho en hacerlo, decir que no les autorizan hacer ese cambio áreas más altas. Y entonces ahí lo que sí tenemos por nuestra parte es la posibilidad de decir: «Bueno, entendemos que no pudiste obtener la información o la aprobación para hacer ese cambio, y ya nosotras asumimos la responsabilidad. No te pusimos el punto completo porque no tienes el probatorio; no fue culpa tuya, es una responsabilidad nuestra». Porque si no, en serio se atoran. La vez pasada tuvimos que hacer zooms con cada una de las instituciones que no acababa para pedirles por favor «dale aquí»; casi así, como de «hazlo, porque yo no te puedo validar». Y nos atrasa un montón.

**Ricardo**

`[18:18]` De acuerdo, de acuerdo, ajá. Va. Entonces también lo contemplo, por ejemplo, en planes de estudio; o sea, realmente en todos lados. La única donde no voy a poner eso es la de la distribución de género de la población, porque eso es una cosa que es sí o no; ahí no…

**Rubén**

`[18:44]` Eso ya está validado.

**Ricardo**

`[18:45]` Sí, eso ya está validado, además.

**Rubén**

`[18:47]` Ahí, por ejemplo, agotamos la opción que tú generaste de pedirles cambios, cambios, cambios, cambios; a veces les pedimos diez cambios y hasta que no hicieran el cambio no les validábamos. Y esa sí no se puede… esa sí está bien que no se le ponga esa opción.

**Ricardo**

`[19:01]` Sí, porque tú no puedes adivinar la población.

**Rubén**

`[19:04]` Yo no puedo decir «no tienes 100, tienes 1000». No tengo el dato. Incluso sería una responsabilidad muy tremenda que luego causaría problemas.

**Ricardo**

`[19:12]` OK, entonces también lo haría. Solo falta la pregunta especial, que es la del total de proyectos de investigación financiados por la IES: ¿cuántos son dirigidos por mujeres? Igual, que se pueda cambiar. Lo que se me ocurre —y si hay algún detalle, te aviso— es que podríamos tener casi casi algo binario para las revisoras: «¿valido todo como está, o quiero hacerle un ajuste?»; «valido como está y todo bien, o quiero cambiar la respuesta». ¿Me explico? Y así, para cada elemento, tanto de institucionalización como de todas las transversalizaciones, sectorial y orgánica, que la IES… perdón, que la revisora pueda decir: «OK, esta pregunta: doy por buena la respuesta de la IES», o «quiero modificar la respuesta de la IES», y entonces modificas la respuesta de la IES. Y eso no es modificarla tal cual, sino que generas… No sé si modificarla literal; yo te he dicho que no modificarla. Lo vuelvo a pensar, porque ya son todas, entonces es repetir tal vez muchos campos, pero lo pienso.

**Rubén**

`[20:41]` ¿No serían tres, Ricardo? ¿La doy por buena, le pido cambios o le modifico?

**Ricardo**

`[20:46]` No, porque si pides cambios… estos estados son solo al final, ya que pediste los cambios. Lo de pedir cambios es a nivel de todo el observable o de todo el grupo de…

**Rubén**

`[20:46]` `[20:58]` ¿Y cómo sería el paso de cambios a calificación? Si necesitan cambios las IES, hasta que la institución devuelve, ¿tú puedes ya proceder a calificar?

**Ricardo**

`[21:09]` Sí. O sea, tú no puedes calificar algo…

**Rubén**

`[21:12]` …que está en proceso de ajustes.

**Ricardo**

`[21:14]` `[22:01]` Sí, que está en proceso de ajustes, porque no sabes si algo van a modificar. Entonces lo ideal sería… déjame pensarlo, para no complicar demasiado a las revisoras. Porque una de las cosas de las que me di cuenta justo en estos dos días que he estado haciendo esto es que no tenemos un historial de cambios de las respuestas. Sí hay historial de cambios de estatus, pero no historial de si la IES cambia alguna respuesta; no tenemos ese histórico. Entonces no sé si valga la pena agregarlo; es parte de lo que estoy viendo. Tengo que pensarlo bien para que no haya confusión cuando validas cachitos de la pregunta —secciones o preguntas específicas— respecto al grupo; tiene que ser muy claro. Entonces lo sigo revisando ya con esta conversación y con estas decisiones que tomamos ahorita.

`[22:01]` Sí, perfecto. Ah, hay una pregunta importantísima. Habíamos dicho que no todo tenga la posibilidad de ser parcial.

**Rubén**

`[22:40]` O sea, no todo tenga la posibilidad.

**Ricardo**

`[22:41]` `[23:09]` Como hay preguntas que sí son sí o no, que no admiten el parcialmente. Entonces, lo que había pensado es… las IA lo hacen bastante bien: decirle muy claros los criterios de cuándo se permite el parcialmente, y que la IA nos ayude a ver, haga un análisis y nos diga cuáles son los dudosos, y esos dudosos te paso la lista, me mandas la respuesta y ya.

`[23:10]` ¿Estás de acuerdo?

**Rubén**

`[23:12]` Sí, me parece una buena idea, no lo había pensado.

**Ricardo**

`[23:14]` Sí. Y tal vez… a ver, voy a insistir en una cosa, perdón, que ya viste que no, pero insisto porque creo que sí podría ser de la… Creo que sí está bien que la IES sepa: «OK, ya aprobaron esto, pero alguna cosa cambió». Que sepan que cambió o que no lo sepan. Yo creo que sí es…

**Rubén**

`[23:38]` Sí, claro, es transparente.

**Ricardo**

`[23:39]` Sí. Entonces creo que tal vez sí un estatus claro, pero no sé cuál nombre, por eso insisto en eso. O una notita o algo así: tú dices el estatus «aprobado» y una notita de que cambiaron cosas, para que no inventemos nuevos estatus de… lo que ya es complejo. ¿Qué opinas?

**Rubén**

`[24:00]` En cada ítem, por ejemplo, pensemos que la IES puso que sí y nosotras definimos que parcialmente. Entonces ahí les aparecería, ¿no?, la puntuación que finalmente le asignamos, que fue en este caso la de parcialidad.

**Ricardo**

`[24:19]` Sí, y tendría que ver ambas: la que puso la IES y la que puso la revisora. Sí, claro. Ahora, yo me refiero al estatus a nivel de observable, por ejemplo: en el observable debería decir «aprobado con modificaciones», para que sepan que se modificó, para que sea claro. Ah, ya. No solo «aprobado», porque «aprobado» suena como que todo estuvo perfecto, pero no estuvo perfecto: hubo modificaciones, y es como una llamada para que identifiques qué es lo que se modificó.

**Rubén**

`[24:52]` Sí, estoy de acuerdo con lo que estás planteando; solo no le pondría «con modificaciones», porque técnicamente no les modificamos su valoración: lo que hicimos es dictaminar que, con los probatorios que está entregando, hasta eso alcanza a demostrar la institución. Entonces creo que la palabra podría ser «aprobado con…»

**Ricardo**

`[25:13]` O en lugar de «aprobado» cambiamos la palabra, y el estatus tendría que ser «dictaminado».

**Rubén**

`[25:23]` `[25:24]` ¿Y «dictaminado» podría ser para todas? ¿O tú quieres…?

**Ricardo**

`[25:24]` Para todas, sí, sí, sí. Entonces, «dictaminado», y justo ponemos una notita tal vez a nivel observable, que diga: «Se modificaron» o «se dictaminaron diferente» tantas preguntas. ¿Ya?

**Rubén**

`[25:40]` Sí, está muy bien. Puede ser «dictaminado» o «revisado», lo que sea, está muy bien.

**Ricardo**

`[25:44]` Sí, «dictaminado», porque revisión… tú puedes revisar algo y aprobarlo.

**Rubén**

`[25:50]` Claro: «revisión» incluye pedir cambios; «dictaminado» es «acabamos».

**Ricardo**

`[25:54]` Sí, exacto. Y es mejor que «aprobado», porque es mucho más claro: ya está dictaminado, ya se puso, es muy claro, como una cosa final. Sí, me gusta ese cambio: en lugar de «aprobado», «dictaminado», y la notita en lugar de hacer un nuevo estatus. Pero si lo cambio tampoco pasa nada: si digo «no, pues ya analicé y es un nuevo estatus», pues lo vemos. Pero bien, eso es todo.

`[26:22]` Entonces te mando la lista de todas, todas, todas: cuáles sí y cuáles no, y te marco cuáles son… te hago una lista filtrada y cuáles son un poco dudosas. Yo creo que frente a la duda es mejor que parcialmente se pueda, pero igual te lo mando. Ante la duda de si es válido poner parcialmente, mejor sí habilitar parcialmente; negar el parcialmente solo cuando sea muy claro que no aplica.

**Rubén**

`[26:57]` Perfecto, Ricardo, pues muchas gracias, la verdad es que lo veo muy bien.

**Ricardo**

`[27:02]` Va. Pues hoy mismo lo saco, porque ya avancé un montón de este diálogo; por eso justo te pude hacer las preguntas.

**Rubén**

`[27:09]` Y una última pregunta de mi parte, por lo que hemos conversado en otras ocasiones: ¿aquí seguimos en presupuesto, o hay algo de lo que vas a hacer que no está contemplado dentro de lo que hemos conversado?

**Ricardo**

`[27:24]` Creo que en el presupuesto no contemplé esto, pero no pasa… pero no me acuerdo. Es una buena pregunta. Te puedo responder ahorita si quieres.

**Rubén**

`[27:40]` Es que el año que viene vamos a estar en cierre, Ricardo, entonces quisiera que todo fuera muy claro, porque en otras ocasiones, ya ves, ha pasado que me comentas «bueno, es que hice esto», y yo no te pregunté en su momento si eso implicaba algo que estuviera fuera de lo presupuestado. Entonces, si quieres, échale un ojito, y si ves algo que se salga de lo que tú habías contemplado en los presupuestos, si me puedes decir, para tomar decisiones. ¿Vale?

**Ricardo**

`[28:10]` Te voy a avisar a posteriori.

**Rubén**

`[28:12]` No, por favor, porque con el presupuesto…

**Ricardo**

`[28:16]` `[28:24]` O sea, te voy a avisar a posteriori con esta lógica de: si se puede, chingón, y si no, no pasa nada, pero que quede bien. Que sepas que esa es mi postura ética.

**Rubén**

`[28:24]` `[28:28]` Pero nada más decirte que yo pedí presupuesto para el año que viene otra vez.

**Ricardo**

`[28:31]` Va, perfecto. Sí, ese es el compromiso, entonces está perfecto. Si tú pediste, tú hiciste tu parte; mi parte es que la plataforma quede chingona. Si llega el presupuesto, pues chingón; si no llega, es un riesgo que yo asumo y no hay pierde. De todas maneras, tampoco es que sea como «ah, perdí dinero».

**Rubén**

`[28:52]` `[28:57]` `[28:58]` Vale, pero quizás sí decirte que si en enero, que yo lo veo muy posible, terminamos de revisar, vamos a tener toda la legitimidad para pedir ese dinero que falta, porque «a ver, miren el manso observatorio que hicimos». Ya saldemos la deuda que tenemos con Ricardo.

**Ricardo**

`[29:08]` Va. Entonces te mando la lista de las que sí son parcialmente, y te mando la lista de correos para que puedas mandar, si quieres, un borrador de más o menos qué es lo que se habilitó, para que…

**Rubén**

`[29:08]` `[29:19]` Ah, no, los correos los tenemos.

**Ricardo**

`[29:20]` ¿Sí?

**Rubén**

`[29:22]` Les mandamos casi cada semana un recordatorio, materiales, grabaciones. Entonces no te preocupes por eso, eso lo tenemos. Pero sí les vamos a avisar que les va a aparecer ese valor, por si quieren hacer cualquier modificación.

**Ricardo**

`[29:38]` Vientos. Perfecto, muy bien. Vale, bueno, entonces te aviso cuando acabe, y si tengo alguna dudita, ya te la pongo muy, muy concreta, pero creo que con esto que conversamos está perfecto.

---

## Dudas de lectura

1. `[01:52]` Rubén: la cruda dice «Le quiero pedir es trabajo que no va a.» y la segunda escucha «Digo, no, no. Yo te quiero pedir el trabajo que no va a…». Aquí se lee «no te quiero pedir trabajo que no va a…», que es lo que cuadra con «de todos modos no va a afectar»; la frase se corta antes de su verbo.
2. `[08:18]` Rubén: «Tenemos como una distinción entre instituciones, pero no sabríamos… no nos orientamos a dividir nada». «Entre instituciones» lo traen AssemblyAI y la segunda escucha (el Whisper del pipeline: «entre estos ejes»); qué distinción es y qué no se divide no se alcanza a decir.
3. `[10:12]` y `[10:21]` Rubén: el audio dice «ellas ya saben… que va a haber posibilidad de…» y «raro que no les aparezca el botón a ellas». **Resuelta por Ricardo el 2026-12-04: «ellas» son las IES**, no las revisoras («mis compañeras», `[05:36]`); arriba se escribe «las IES» en los dos párrafos. Sigue abierto solo el corte de `[10:12]` en «posibilidad de…».
4. `[10:26]` Ricardo: «si la IES ve la calificación de…»; la frase se corta (AssemblyAI: «la calificación de base al menos»; la cruda: «la calificación de parcialmente»).
5. `[15:24]` Rubén: «Sería dificilísimo darles…» se corta: no se dice qué sería difícil darles (la cruda: «¿sería difícil?» como pregunta; AssemblyAI: «Sería dificilísimo.»; segunda escucha: «No, sería difícil de sumudarle»).
6. `[23:14]` Ricardo: «insisto porque creo que sí podría ser de la…» — la palabra final no se entiende (cruda: «de la venta»; segunda escucha: «de la mente»; AssemblyAI: «de la»).
7. `[23:39]` Ricardo: «para que no inventemos nuevos estatus de… lo que ya es complejo» — la palabra tras «estatus de» no se entiende (cruda: «policía»; AssemblyAI: «producción»; segunda escucha: «posibilidad»).
8. `[24:00]` Rubén: «ahí les aparecería» (AssemblyAI y la cruda) contra «ahí desaparecería» (segunda escucha). Se tomó «les aparecería», porque Ricardo responde «tendría que ver ambas».
9. `[24:52]` Rubén: «creo que la palabra podría ser "aprobado con…"» — Ricardo interrumpe antes del final.
10. `[28:58]` Rubén: «Ya saldemos la deuda que tenemos con Ricardo» — la cruda dice «por Ricardo» y AssemblyAI igual; la segunda escucha, «la deuda que tenemos por recorrer, ¿no?». Se tomó la lectura de las dos fuentes del pipeline, con «con» por «por».
11. `[12:29]` Rubén: el arranque del turno no se entiende (segunda escucha: «O sea, yo creo que diría que es…»; el Whisper del pipeline: «Yo preferiría que se escuche»); aquí empieza en «Porque», como en AssemblyAI.
