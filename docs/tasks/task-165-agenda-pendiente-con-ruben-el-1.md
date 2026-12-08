---
type: task
id: task-165
title: "Agenda con Rubén: lo que espera su respuesta, su texto o su gestión, por tema"
state: open
date: 2026-09-22
owner: ricardo
parent: "[[task-5]]"
source: ["[[2026-09-22-cierre-cuestionario-principal-captura-y-borrado]]"]
related: ["[[task-135]]", "[[adr-0017]]", "[[task-28]]", "[[task-15]]", "[[2026-09-23-reunion-ruben]]", "[[2026-11-12-reunion-ruben]]", "[[adr-0016]]", "[[task-173]]", "[[task-111]]", "[[task-204]]", "[[task-55]]", "[[task-75]]", "[[task-89]]", "[[task-90]]", "[[task-103]]", "[[task-154]]", "[[task-160]]", "[[task-172]]", "[[task-191]]", "[[task-51]]", "[[task-210]]", "[[task-211]]", "[[task-213]]", "[[task-214]]", "[[adr-0031]]", "[[task-218]]", "[[adr-0035]]", "[[adr-0042]]"]
---

# Agenda con Rubén: lo que espera su respuesta, su texto o su gestión, por tema

Desde el 2026-11-27 ([[task-207]], criterio acordado, regla 2) esta task es **la agenda con Rubén**: todo lo que espera que Rubén responda, valide, escriba o gestione vive aquí como una línea con casilla, por tema, y no como casilla de una task de trabajo. Cada línea trae el contexto para plantearla en una reunión y enlaza la task que destraba, si la hay. Se marca cuando Rubén responde, y la respuesta se anota en la task destrabada (o aquí, si no destraba ninguna). La task no se cierra mientras la relación con Rubén siga viva; se vacía reunión a reunión.

Las operativas entre Rubén y las IES (ritmos de revisión, plazos por sección) no entran: quedan fuera de la plataforma y del grafo (CLAUDE.md del monorepo).

## Índice y ponderación: la reunión presencial

La reunión presencial de unas dos horas en la CIGU, acordada el 12 de noviembre para el 19, no ocurrió y hay que reagendarla (detalle en «Reunión presencial sobre el índice y su guion», abajo). Ricardo estimó la ponderación en unas 3 horas de reunión más unas 3 de pensarlo él ([[task-28]]).

- [ ] La reunión presencial sobre el índice tiene fecha nueva con Rubén, y sus acuerdos quedaron en [[task-28]], [[task-15]], [[task-111]] y [[task-173]]
- [ ] El guion de una hoja existe y Rubén lo tiene antes de esa reunión
- [ ] **Unidad de análisis en IES no autónomas** (campus del TecNM, Normales, unidades de la UPN): ¿responde el campus por sí mismo, contestando «No» donde no tiene la palanca (presupuesto etiquetado, promoción docente, licencias laborales, perfiles de puesto), o reporta la normatividad de su sistema? No se tocó el 23 de septiembre
- [ ] **Alcance sectorial obligatorio, el 1.12 y la simulación.** Si el alcance sectorial es obligatorio (lo tienen 35 de 41; sin ella 1.1, 1.12, 1.14, 1.15, 4.1, 4.7); el 1.12 sin pregunta B; simular calificaciones antes de fijar la ponderación (pesos propios siguen nulos, [[task-15]]). Conversado el 23 de septiembre sin cerrar ([[task-173]] (b) y (c))

Temas que el guion ya tiene nombrados, sin casilla propia porque los cierra la misma reunión:

- **Pesos y agregación del índice.** Fijado: de 0 a 10, y dentro de cada batería todo promedia sin jerarquía ([[adr-0016]]). Abierto: los pesos propios por observable siguen nulos, con la ponderación tentativa 5 / 2.5 / 2.5 ([[task-15]]); la agregación de observable a componente, eje e índice global ([[task-28]]); «todo lo activo suma 10», el reparto dentro del 5 y la sectorial frente a la orgánica ([[task-173]] (c)); si el sí/no inicial pesa en el ponderador ([[task-173]] (e)).
- **Las condiciones base del índice**: cuáles de las ~40 variables son mínimos que una IES debe cumplir y qué implica no cumplirlas ([[task-28]], antes [[task-29]]).
- **Las preguntas sin regla de puntaje** (Rubén, `[09:09]` del 12 de noviembre: «las preguntas que no se dicen, por ejemplo, la de la distribución de las poblaciones»), que según aclaró Ricardo el 2026-11-26 son las que no tienen regla de puntaje, como la distribución de poblaciones del 1.7 ([[task-111]]).
- **Para cuando exista cálculo:** las reglas 0/0 (especial del 1.14 con cero proyectos; parte administrativa de B con cero instancias) y la herencia gen → cp de los denominadores (`is_present`, `no_apply`).

## Revisión de ejes

La dictaminación final se diseñó del 2 al 4 de diciembre de 2026 ([[task-204]], [[2026-12-04-sesion-diseno-dictaminacion-final]]), después de la reunión del 3 de diciembre ([[2026-12-03-acta-revision-rapida-ruben]]), y se implementó el 4 y 5 de diciembre ([[2026-12-04-sesion-implementacion-dictaminacion-final]]). A media implementación Ricardo habló con Rubén y le validó el diseño (relatado a las 17:25 del 4 de diciembre): «Ya hablé con Rubén, validó y confirmó todo el diseño que le plantee, tal cual (con todo y nombres, que después de una dictaminación final, la IES **sí** puede pedir una nueva revisión", "Un bloque que la IES nunca contestó vale cero", **sí** se pueden subir números, etc.)». Con eso se marcaron las líneas de abajo que cubre esa validación. Lo que sigue vivo es lo que Ricardo le avisa tras el deploy ([[task-218]]).

- [x] **Avisarle que las revisoras ya pueden empezar la primera ronda.** La primera ronda es pedir ajustes y eso ya existe en producción; no necesita nada nuevo. El dictamen solo hace falta al cerrar (Ricardo en la reunión, `[04:42]`: «ahorita podrían empezar a revisar y no pasa nada»). Elle detuvo la revisión hasta tener los medios puntos (12 de noviembre, `[03:40]`). No consta en la sesión del 4 de diciembre si se le dijo; con el deploy cerca, puede ir en el mismo aviso. **2026-12-08:** la frase va en el párrafo de entrada del mensaje de [[task-218]], que no se mandó; Ricardo le avisó por WhatsApp solo «los primeros 8 puntos» ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]), y ninguno de los ocho lo dice — cumplida: a la pregunta de si Rubén sabe que ya está en producción y que las revisoras pueden empezar, Ricardo contestó «Sí sabe» (P16 del mensaje de cierre, 8 de diciembre)
- [x] **Que no anuncie «Parcialmente» a las IES hasta que la dictaminación final esté en producción.** En la reunión quedó que Rubén les avisaría que la opción les aparecerá (`[29:08]`–`[29:22]`). El aviso a las IES tiene borrador en [[task-218]]. Al avisar, una salvedad: las IES que ya enviaron su eje no pueden cambiar nada hasta que la revisión se lo devuelva — cumplida: está en producción desde el 8 de diciembre, y ese día Ricardo le mandó a Rubén el borrador del aviso, sin su punto 4 ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]])
- [x] **Cuando exista publicación, ¿se publica lo declarado por la IES, lo acreditado por la revisión, o ambos?** — lo decidió Ricardo en la sesión de implementación: hacia afuera, el valor dictaminado ([[adr-0042]]). No consta si fue parte de lo que validó Rubén
- [x] **¿Qué vale un grupo que nunca se dictaminó al cierre del periodo?** — lo decidió Ricardo: un eje no se publica hasta que todos sus grupos cierren, así que la pregunta desaparece ([[adr-0042]]). No consta si fue parte de lo que validó Rubén
- [x] **«Aprobado» sobrevive y «Resuelto por dictamen» queda para la dictaminación final** — validado por Rubén, «con todo y nombres». Rubén cree que la dictaminación ocurrirá la mayoría de las veces; el argumento de «medida extraordinaria» se quitó ([[adr-0035]])
- [x] **El apellido «final»** de «En dictaminación final» — validado por Rubén, «con todo y nombres»
- [x] **Que la IES pueda pedir nueva revisión después de la dictaminación final** — validado por Rubén. Después de su validación Ricardo decidió que esa revisión ya no devuelve nada a la IES: la revisora mantiene el cierre o reinicia la fase ([[adr-0035]]); va en la línea de cambios posteriores, abajo
- [x] **En lo numérico (instancias, planes, proyectos), ¿la revisora puede subir el número, o solo bajarlo?** — Rubén: sí puede subir (Ricardo, P7 y la validación)
- [x] **Sectorial: ¿puede quedar una medida sin ningún sector acreditado? ¿Se dictamina también «Cubierto por la planeación general»?** — Rubén: sí puede quedar sin sectores (Ricardo, P7). La planeación general se dictamina: lo decidió Ricardo (P18, «De acuerdo»)
- [x] **¿Una IES que elige «Parcialmente» debe sustentarlo con evidencia?** — Ricardo: «la respuesta en principio es sí, pero siento que no tiene sentido tu pregunta porque según yo eso es tema de las revisoras, no del código». Criterio de las revisoras, sin regla en la plataforma ([[adr-0037]])
- ~~**Si una IES eligió «Parcialmente» en una pregunta que luego se marque como no admisible, ¿lo resuelve la revisora con Sí o No, o se le devuelve?**~~ — ya no aplica: todas las preguntas admiten «Parcialmente» ([[adr-0037]])
- [x] **El grupo que la IES nunca contestó** vale cero sin respuesta y sin dictamen, y la revisora puede fijarle valores — validado por Rubén («Un bloque que la IES nunca contestó vale cero»)
- ~~**La lista de las preguntas dudosas para «Parcialmente»**, que Rubén responde~~ — ya no aplica: no hay marca por pregunta ([[adr-0037]], [[task-213]])
- [x] **Avisar a Rubén cuando la dictaminación final esté en producción**, con las dudas concretas que queden (`[29:38]` del 3 de diciembre; antes, `[16:40]` del 12 de noviembre: pidió noticias de «estos dos ajustes» para reunirse con las revisoras). Se plantea al terminar [[task-218]], que desde el 7 de diciembre lleva el borrador del mensaje con todo lo de este bloque — 2026-12-08: el mensaje no se mandó; Ricardo: «solo le avisé en whatsapp de los primeros 8 puntos» ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]). Lo que no le llegó sigue en la línea «Contarle lo que se decidió después de su validación» y en la de duplicados y erratas. Que sabe que ya está en producción lo confirmó Ricardo: «Sí sabe» (P16)
- [ ] **El aviso a las IES y la nota a UNAM, CIAD y UAZ** (viene de [[task-218]], cerrada; los borradores siguen allá): si el aviso llegó ya a las IES —Ricardo se lo mandó a Rubén el 8 de diciembre, sin su punto 4— y si la nota aparte a las tres instituciones se manda o basta con los 100 comentarios que dejó la reparación en la línea de tiempo de cada bloque
- [ ] **Contarle lo que se decidió después de su validación**, que no ha visto: tras un cierre por dictamen nada regresa a la IES, y ante una nueva revisión la revisora mantiene el cierre, aprueba lo declarado o reinicia la fase; la IES nunca borra un dictamen; «Aprobar» y «Dictaminar» exigen el bloque completo; la reversión solo sobre ejes nunca cerrados por dictamen ([[adr-0044]], [[adr-0045]], decididos el 7 de diciembre); el «No» de la pregunta inicial con advertencia mientras el eje esté abierto ([[adr-0047]]); la revisión preliminar exige un bloque pospuesto ([[adr-0046]]); las revisoras ya no editan fechas límite ni la apertura del cuestionario ([[adr-0043]]); la entrega por partes pasó a «En revisión preliminar» y vive solo en el observable ([[adr-0040]]); editar algo completado lo regresa a captura ([[adr-0041]]); con el eje cerrado, «Sin la medida» ya no se cambia y el reajuste se pide por bloque ([[adr-0036]]); y confirmar que vio lo que decidió Ricardo sobre la publicación: hacia afuera se publica el valor dictaminado y un eje no se publica hasta que todos sus grupos cierren ([[adr-0042]]). **2026-12-08:** le llegaron por WhatsApp los ocho puntos numerados del mensaje de [[task-218]], que cubren casi todo lo de arriba; no le llegaron los dos cambios para las revisoras (las fechas límite y la apertura del cuestionario, solo de administración, [[adr-0043]]; los bloques reparados de UNAM, CIAD y UAZ), y falta su respuesta al punto 7 («Quiero confirmar que estás de acuerdo»)

## Textos del instrumento que Rubén corrige o escribe en el dashboard

Desde el retiro del seed ([[adr-0015]]) el dashboard es la única fuente del instrumento, y desde el 2026-11-27 el instrumento está cerrado (`content_open=False`): los textos se siguen editando, la estructura no. Rubén terminó sus correcciones y las mandó a las IES el 23 de septiembre (`[11:34]`); lo que se detecte de aquí en adelante se corrige como errata desde el dashboard ([[task-157]], cierre). Ninguna de estas líneas deja trabajo de código detrás salvo donde se dice.

- [ ] **Duplicados, erratas y preguntas que piden más que Sí o No en institucionalización**, que encontró de paso la clasificación de diciembre: la lista completa, con los ids de base, está en [[task-213]] (sección «Cierre»). **Urgente antes del deploy de la dictaminación final ([[task-218]]):** la 1.12-5 dice «Existen asignaturas que parcialmente incorporan… (al menos en un 50%)», y la IES la verá junto a la nueva opción «Parcialmente». Pasarle la lista para que corrija en el dashboard lo que proceda. **2026-12-07:** Ricardo decidió que no bloquea el deploy (P2: «1»): la lista va en el mensaje a Rubén tras el deploy, cuyo borrador está en [[task-218]]. **2026-12-08:** el mensaje no se mandó y la lista no le llegó ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]); la 1.12-5 ya se ve junto a «Parcialmente» en producción
- [ ] **Errata del 4.4** (personas de primer contacto especializadas en violencias de género): sus preguntas de alcance están copiadas de las de armonización normativa («¿A qué poblaciones se consideró este proceso de armonización?» / «a cuántas instancias académicas se consideró para este proceso») y a la pregunta inicial le falta el «¿» de apertura. Rubén aceptó la corrección dos veces (28 de julio y 4 de septiembre, `[17:34]` «esta que encontraste yo la puedo corregir sin problema») y quedó en hacerla él en el dashboard; el maquetado final no la trae. Preguntarle si ya la aplicó; si no, que la aplique (viene de [[task-16]])
- [ ] **Alcance del 2.1 y el 2.2: ¿solo instancias académicas?** Su pregunta de alcance por instancias menciona solo académicas, pero la tabla del instrumento original incluye una fila de administrativas y los otros ~30 observables con alcance por instancias dicen «académicas y administrativas». Rubén razonó la duda sin cerrarla (4 de septiembre, `[19:06]` «No sé si esto quedó en "académicas" porque nada más es para procesos académicos»). Si define que también administrativas: corregir el texto y activar `includes_admin` de los dos observables desde el editor del dashboard (viene de [[task-17]])
- [ ] **«Existen» → «se atiende» en el cuestionario por observable.** En la revisión con Fernanda del 6 de agosto Ricardo señaló que «existen» en una de las preguntas de cp no es la mejor redacción y decidió «se atiende», con la anotación de corroborarlo con Rubén porque es tema metodológico. En generales el mismo tema ya se cerró con «Está presente» ([[task-112]]); en cp nunca se le preguntó, y el cambio no llegó a hacerse antes del retiro del seed. Preguntarle si la redacción de cp cambia y que la aplique en el dashboard (viene de [[task-88]])
- [ ] **Descripciones de los ejes Inclusión y no discriminación, y Cuidados.** El 23 de septiembre (`[13:52]`) Rubén quedó en escribirlas: solo Igualdad y No violencia tienen descripción. Que el segundo sea Cuidados es deducción por descarte, no algo dicho. Destraba en [[task-172]] la descripción del eje más grande y arriba (viene de [[task-171]])
- [ ] **Revisar los seis borradores de `QuestionType.description`** (Armonización e institucionalización, Transversalidad orgánica, Transversalidad sectorial, Planes de estudio, Pregunta especial, Distribución de población). Los escribió la IA y los sembró `question.0011`; aparecen como tooltip junto al título del grupo en la captura cp. Ricardo, `[38:32]` del 23 de septiembre: «Tienen una descripción que se inventó la IA y que mejor tú revisa» (viene de [[task-171]])
- [ ] **La salida «planeación general» de las preguntas de alcance**: hoy tiene tres redacciones (Word y maquetado: «Planeación general sin focalizar un sector específico»; editor: «cubierto por la planeación general»; modelo: «No focalizado en sectores específicos»). Que Rubén fije una; destraba [[task-160]], que la guarda en un solo lugar
- [ ] **Avisarle que el cuestionario quedó cerrado a edición** (2026-11-27, `content_open=False`; [[task-143]]). Lo da Ricardo: «le aviso a Rubén que lo cerré». El borrador que se le dio en la sesión ([[2026-11-27-sesion-mantenimiento-del-grafo]]) afirma solo lo que dice [[adr-0015]]: «Hola, Rubén. Te aviso que hoy cerré el cuestionario a edición en la plataforma. Desde ahora ya no se pueden crear ni borrar preguntas, ni cambiar a qué tipos responde cada observable, desde el dashboard. La captura de las IES sigue igual y sus respuestas no cambian en nada. Si hace falta algún ajuste al instrumento, dime y lo reabro yo. Saludos.»

## Información base (generales)

Preguntas que nacieron al construir la sección el 3 y 4 de agosto ([[task-57]]); la del registro (tú o usted) ya la respondió la reunión del 4 de septiembre y su verificación es [[task-156]].

- [ ] **¿Las revisoras necesitan corregir directamente datos de las generales?** Hoy el backend deja a la revisora calificar y transicionar pero no editar el contenido del Survey (403 deliberado, coherente con buenas prácticas). Si el equipo espera corregir datos durante la validación, hay que ampliar el permiso. Destraba la casilla «la revisora conserva la capacidad de corregir» de [[task-55]] (viene de [[task-57]])
- [ ] **Tres textos de generales con carga de medición** (viene de [[task-57]]): la instrucción de poblaciones «Si no cuenta con el dato exacto, registre su mejor estimación» (invitar a estimar es decisión de medición, y que el texto sea editable no la decide); los textos introductorios de los cinco grupos, que redactó la IA y que Rubén acordó revisar antes de publicar; y el radio de la persona titular, que dice «Mujer / Hombre» mientras el resto del instrumento pregunta por sexo-género
- [ ] **Sector de alumnado ↔ pregunta de planes de estudio: ¿se ligan, y como señal o como regla?** Hoy una IES puede declarar que no atiende medio superior y aun así tiene que marcar «No aplica» en sus planes de medio superior, y nada avisa si reporta planes de un nivel que dijo no tener. Propuesta del modelo: señal, no prohibición (hay planes vigentes sin matrícula y alumnado remanente de planes en extinción). Segundo uso, solo si Rubén lo quiere: prellenar «No aplica» en los planes del nivel declarado ausente. Destraba [[task-191]]

## Flujo y estatus

- [ ] **Taller de configuración de estados.** Definir con Rubén, estado por estado, si lleva comentario, confirmación y qué mensaje muestra; hoy esos valores los fijó el equipo técnico por criterio propio, y son insumo de la nomenclatura (§2 de la reunión del 26 de junio). Entra al taller el nombre del estatus terminal para lo que quedó abierto tras el cierre del periodo («cerrado», «finalizado», «descartado»), que destraba [[task-75]] (viene de [[task-26]])
- [ ] **¿Comentario obligatorio cuando la IES marca «atendido»?** Cuando la institución marca que atendió las correcciones, ¿debe explicar qué cambió? Hoy el comentario es opcional en `*_adjusted`; si Rubén lo quiere obligatorio, es un flag del catálogo de estatus. Va dentro del taller (viene de [[task-30]])

## Buenas prácticas

- [ ] **Criterio de agregación y orden de las buenas prácticas en el dashboard.** Qué se suma, qué pondera y en qué orden salen; Rubí quedó de conversarlo el 28 de julio (`[40:29]` «Te falta conversar cómo vamos a...»). Destraba [[task-51]]

## Extras por cotizar

Acuerdo de presupuesto del 11 de agosto: en propuestas no cotizadas, Ricardo le dice a Rubén si está en la cotización entregada o si implica costo adicional, y Rubén decide caso por caso.

- [ ] **Recordatorio automático antes del cierre del periodo**, solo a las IES que ya empezaron a capturar. Rubén la conoce desde el 11 de agosto y no la aprobó ni la rechazó: falta que Ricardo la cotice y que Rubén decida con el costo delante. Destraba [[task-89]]
- [ ] **Autenticación de doble factor** (código de seis dígitos por correo además de la contraseña). Misma situación que el recordatorio; Ricardo la considera la más importante de las dos. Destraba [[task-90]]

- [ ] **La dictaminación final y el presupuesto.** Rubén pidió saber si algo se sale de lo presupuestado antes, no «a posteriori» (`[27:40]`–`[28:12]` del 3 de diciembre); el alcance creció después de la reunión. Destraba [[task-215]]

## Administración y pagos

- [ ] **Cuadre por escrito de lo pagado y lo que falta** contra la cotización vigente. Las cifras y las discrepancias por aclarar están en [[task-154]] y en [[estado-administrativo-y-de-pagos]]; al acordarlo, la reference se actualiza en [[task-154]] (viene de [[task-154]])

## Infraestructura

- [ ] **Reunión con Cómputo UNAM para el servidor de ONIGIES.** Falta que Rubén cree el vínculo con Carlos Gutiérrez, titular del área TIC de la CIGU, para que abra el ticket en la plataforma de la DGTIC ([[interlocucion-con-la-cigu]]); al 4 de septiembre Rubén «ni siquiera lo había cuestionado» (`[41:24]`). Para ONIGIES no hay trámite iniciado: lo de Sandy y la máquina virtual son de STIG. Las preguntas que se llevan (procedimiento, dominio durante la transición, capacidad de disco) están en [[task-103]], que la reunión destraba (viene de [[task-102]])

## Agenda heredada del 11 de septiembre

La reunión del 11 de septiembre ([[task-135]]) no ocurrió; su agenda pasó aquí y se trató en parte el 23 de septiembre. Lo que sigue abierto está arriba, en «Índice y ponderación».

1. **El 1.14 en una IES sin función de investigación** — respondido el 23 de septiembre: se queda sin «no aplica» ([[adr-0017]]).
2. **Unidad de análisis en IES no autónomas** — abierta, arriba.
3. **Alcance sectorial obligatorio, el 1.12 y la simulación** — abierta, arriba.
4. **Reglas 0/0 y herencia de denominadores** — para cuando exista cálculo, arriba.
5. **Ritmo de aprobación de generales** — fuera del grafo por operativo (Ricardo, 2026-09-28: «eso no se registra acá, eso es operativo»; dónde vive esa regla fue [[task-183]]).

## Criterios de aceptación

Las casillas de esta task son las de cada tema, arriba. Las dos que ya estaban resueltas al reorganizarla:

- [x] Respuesta de Rubén sobre el 1.14 registrada
- [x] ~~Ritmo de aprobación de generales acordado de cara a la apertura del 25~~ Fuera del alcance del grafo (Ricardo, 2026-09-28: «eso no se registra acá, eso es operativo»); dónde guardar esa regla es [[task-183]]

## Reunión con Rubén, 2026-09-23

Fuente: [[2026-09-23-reunion-ruben]].

**Punto 1, respondido: el 1.14 se queda sin «no aplica».** Rubén, `[28:06]`–`[28:16]`: «¿si nos dicen que no tienen la información…? […] hay algún número de indicadores que luego no tienen la información». Ricardo, `[28:14]`: «¿Cómo?»; `[28:24]`: «es solo la 1.14 […] ¿funciona el no aplica? Yo digo que la respuesta no, pues es ausencia: todas las IES deberían tener investigación». Rubén, `[29:02]`: «Es un debate […] Lo que hemos hecho hasta ahora es que le pongan, y pues les baja la puntuación; por lo general eso le afecta a instituciones que no tienen área 3 de conocimiento, o área social». Ricardo, `[29:46]`–`[29:58]`: «Yo digo que lo dejamos en sí, ¿no?» (duda T5 de la limpia). Rubén, `[30:02]`, su criterio para el no aplica: «cuando la metodología se hizo de una forma que afecta a alguien que no tiene algo, pero se entiende, es razonable que no lo tenga» (su ejemplo: una política para menores de 18 años en una instancia de posgrado). Ricardo, `[30:51]`: «Aquí yo creo que a nivel de observable no». Rubén, `[31:22]`: «siempre que hay un no aplica también tenemos que tomar una decisión metodológica: por ejemplo, se descuenta del promedio […] Bueno, dejémoslo así por ahora, dejémoslo así». Ricardo, `[32:00]`: «si contestan no aplica tendríamos que promediar con un componente menos, y eso complica muchas cosas». Rubén, `[32:49]`: la pregunta «está bastante amplio para quienes no se dedican a estudios sociales» (grupos académicos para igualdad y no discriminación, aun en un área de física). Ricardo, `[33:28]`: «Sí, yo creo que sí aplica». Confirma [[adr-0017]] para el 1.14: el «No» vale cero.

**Punto 3, conversado sin cerrar.** El 1.12 sin transversalidad orgánica y los planes de estudio como transversalidad curricular, `[44:47]`–`[48:56]`: detalle en [[task-173]] punto (b). La simulación: Rubén, `[1:16:52]`, propone «hacer algunos casos para ver cómo se comportaría el índice», y `[1:17:33]`, «lo resolvemos la próxima» ([[task-173]] punto c). Del alcance sectorial obligatorio solo quedó que no todos lo tienen: Ricardo, `[41:23]`, «no todas tienen transversalidad sectorial»; Rubén, `[41:37]`, «eso no va a tener, porque es una pregunta enfocada en un solo sector, como formación docente».

**Punto 5, un dato de Rubén.** `[37:59]`: «funcionó un montón que dimos fecha límite para el viernes para subir la información base: yo creo que como el 60 % de las IES ya subieron la información»; Ricardo, `[38:25]`: «Perfecto, genial»; Rubén, `[38:30]`: «Nos está funcionando mucho esa estrategia». Es el envío de las IES, no el ritmo de revisión: el ritmo de aprobación de generales no se acordó.

Los puntos 2 y 4 no se tocaron.

## Reunión presencial sobre el índice y su guion, 2026-11-26

Fuente: [[2026-11-12-reunion-ruben]]. En la llamada del 12 de noviembre, Rubén (`[08:10]`: «nunca hemos cerrado el tema de finalmente cuánto va a valer») y Ricardo (`[08:25]`: «sugiero que esa discusión sea presencial») acordaron una reunión presencial de unas dos horas en la CIGU sobre el índice, y lo que alcance de la visualización (`[09:09]`, `[13:11]`, `[10:25]`). Se fijó el jueves 19 de noviembre de 2026 (`[13:34]`, `[13:44]`, `[14:51]`, `[15:08]`), con la franja horaria sin cerrar: Ricardo propuso de 1 a 3, de 2 a 4 y de 1:45 a 3:45 (`[14:19]`, `[14:46]`, `[16:03]`, `[16:18]`) y Rubén habló de dos a tres y de la una y media (`[16:00]`, `[16:16]`), con una reunión previa que podía extenderse (`[14:13]`, `[15:20]`); detalle en la duda 10 de la limpia, y la agenda completa va de `[13:24]` a `[16:18]`. **No ocurrió** (Ricardo, 2026-11-26): hay que reagendarla. Rubén se comprometió a prepararse revisando «el cuestionario completo a la luz del índice, de cómo se agregaría la información para generar el índice» (`[09:09]`). Para medir el tiempo: Ricardo estimó la ponderación en unas 3 horas de reunión con Rubén más unas 3 de pensarlo él ([[task-28]], sección «Estimación de esfuerzo, 2026-09-25»).

Ricardo lleva un guion de una hoja: qué está definido, qué no y qué ha dicho cada quien (`[08:25]`, `[09:45]`); se comprometió a hacerlo «mañana», el 13 de noviembre, junto con los dos ajustes de la revisión ([[task-204]]), y el grafo no registra que se haya preparado. Los temas que el guion ya tiene nombrados están arriba, en «Índice y ponderación».

Esta sección y sus dos casillas nacieron el 2026-11-26 como dos tasks aparte; Ricardo pidió fundirlas aquí el mismo día porque no debían ser tasks.
