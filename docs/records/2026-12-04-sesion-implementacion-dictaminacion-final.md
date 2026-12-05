---
type: record
id: 2026-12-04-sesion-implementacion-dictaminacion-final
title: Sesión de implementación de la dictaminación final, 4 y 5 de diciembre de 2026
date: 2026-12-04
session: 506a9e0a-9b9e-4911-9db7-41291f11f5d5
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[task-204]]", "[[task-218]]", "[[task-219]]", "[[task-165]]"]
---

# Sesión de implementación de la dictaminación final, 4 y 5 de diciembre de 2026

Sesión de implementación de [[task-204]] y sus hijas. Corrió del 4 de diciembre (11:44, hora de México) a la madrugada del 5 (cerca de las 02:00); las horas de abajo son de México y «P#» son las preguntas numeradas del coordinador, que siguieron la numeración desde P1. Rama `dictaminacion-final`, salida de `mantenimiento-grafo`, que no está fusionada a `main`. Nueve commits: `bed5cd0`, `41a7bfb`, `c6b2b83`, `6d5c68e`, `7329bcc`, `2a01453`, `36bb04e`, `33d29cc` y `adce379`. Sin push y sin deploy. Bitácora: `506a9e0a-9b9e-4911-9db7-41291f11f5d5`.

## Cómo empezó

Ricardo abrió con: «Sesión de implementación de task-204 (dictaminación final del cuestionario): faltan resolver decisiones pendientes de task-214 y me gustaría entender y dialogar cómo solucionar lo del historial de acciones, entiendo que habías propuesto `django-simple-history`, pero la verdad nunca lo he usado y me gustaría entender bien cómo funciona (task-212); creo que también hay que implementar las tasks task-209, task-210 y task-211 en esta sesión».

A las 01:35 del 5 de diciembre dejó la sesión al coordinador: «sigue tú solo con lo que ya está acordado y claro. Luego van las ediciones al HP, luego todo el cierre, con los 3 agentes del cierre. Ya no estaré presente (tengo que dormir), pero si aparecen preguntas o cosas que yo tenga que decidir (lo que de verdad sea mío) guárdalo junto a la tarea de deploy, así en la sesión donde haga deploy, lo primero que ocurrirá será dialogar para resolver esas dudas (e intentar lo que haya quedado pendiente) y luego el deploy, va?». Esa tarea es [[task-218]].

## Lo decidido

Los ADR de la sesión:

- [[adr-0035]] supera a [[adr-0031]]: la fase sin el argumento de «medida extraordinaria»; tras un cierre por dictamen nada regresa a la IES; la IES ve los dictámenes solo de los grupos que llegaron a «Resuelto por dictamen»; sin rojo en los estatus de la fase.
- [[adr-0036]]: «Solicitar reajuste» solo desde el grupo y con el eje cerrado; a media ronda la IES reabre directo un grupo aprobado; «Sin la medida» es final con el eje cerrado; «Pospuesta» editable.
- [[adr-0037]] supera a [[adr-0033]]: «Parcialmente» en todas las preguntas, sin marca por pregunta.
- [[adr-0038]] supera a [[adr-0034]]: el dictamen en los cinco tipos, la revisora sube o baja, la interfaz de la revisora y las etiquetas «Declarado» y «Dictamen».
- [[adr-0039]]: historial con `django-reversion`, una foto después de cada cambio de estatus.
- [[adr-0040]]: la revisión preliminar aplica solo al observable, «En revisión preliminar» y «Preliminar aprobado».
- [[adr-0041]]: editar algo completado lo regresa a captura, en las tres secciones.
- [[adr-0042]]: se publica el valor dictaminado y un eje no se publica hasta cerrar.
- [[adr-0043]]: los catálogos nacen solo para administración; periodos también.

Lo demás, con sus palabras:

- **Rubén validó el diseño** (17:25 del 4 de diciembre): «Ya hablé con Rubén, validó y confirmó todo el diseño que le plantee, tal cual (con todo y nombres, que después de una dictaminación final, la IES **sí** puede pedir una nueva revisión", "Un bloque que la IES nunca contestó vale cero", **sí** se pueden subir números, etc.)». Rubén piensa que la dictaminación «sucederá la mayoría de las veces»; pidió que «En dictaminación» y «Resuelto por dictamen» no tengan «referencias o símbolos negativos o muy rojos». Lo que se decidió después de esa validación —quitar la devolución a la IES tras un dictamen, la revisión preliminar solo en el observable, lo completado que regresa a captura— no lo ha visto Rubén.
- **El alcance del «no rojo»** (21:23): «Lo de los colores en rojo eran solo para los status o "las calificaciones" a las IES, no se refería a la interfaz en general». Con eso «Cancelar» en los diálogos de confirmación sigue en rojo; el coordinador lo había propuesto neutro (P47).
- **Las etapas 1 y 2 como un solo trabajo** ([[task-210]] y [[task-211]]): Ricardo, «debieron ser una sola»; P7, Rubén ya había contestado lo de la etapa 2: «sí se puede "subir", no solo bajar; una medida sectorial **sí** puede quedar sin ningún sector acreditado».
- **Orden y clasificación** (P3): «mi decisión es que hagamos ahora la task-213 (el deploy no lo dejaría para esta sesión, eso sí)». La clasificación se hizo y después quedó sin uso por [[adr-0037]].
- **Presupuesto** (13:16): «Olvida lo del presupuesto, es de otra sesión». Y el acuerdo con Rubén, que pidió guardar en el HP: «yo haré todo lo que haga falta para que la plataforma esté operando como debe ser y él intentará conseguir más presupuesto, si no le aprueban el presupuesto, el acuerdo es que yo lo asumo, pero me interesa (por mi "ética" y mi misión de vida) que quede lo mejor posible». P24: «Ok en Claude.md, pero algo mucho más corto». Quedó como sección `## Budget` del `CLAUDE.md` raíz.
- **Limpieza de las respuestas tipadas** (P21): «Sí hagamos la limpieza de esto ahora, las 3. Borremos de los modelos los campos de "porcentaje"»: se borraron los tres porcentajes, los conteos pasaron a `PositiveSmallIntegerField`, se corrigieron los `verbose_name`, los cinco serializadores heredan de una clase base, y un solo guardado de listas anidadas (`api/api/views/keyed_upsert.py`) con transacción y unicidad. Y: «La limpieza de "información base" de una vez».
- **Más reglas del flujo:** bandera de catálogo «ya pasó por revisión» (`review_started`) en lugar de listas de nombres de estatus (P48, «Sí agregarla»); el estatus del flujo es obligatorio en la base (P52, «De una vez»); en buenas prácticas, una práctica descartada es hija válida de «Finalizado» y «Reenviado», y un paquete sin práctica viva no se envía ni se reenvía (P51, P56 y P62); el motivo de «Iniciar dictaminación final» va protegido (P44); el candado de turno de información base en el servidor (P61, «No lo veo necesario, pero decide tú»: el coordinador lo agregó); los textos de buenas prácticas a nivel de práctica se reescribieron neutros (P64, «Tú decide»).
- **El catálogo de estatus de las pruebas del frontend** (22:02): «debería actualizarse automáticamente cada vez que se toca algo de las pruebas o de algún otro lado, no crees?». Quedó generado desde el seed con un comando, y una prueba del backend falla si no coincide.
- **Correo local a consola** (P57): «Sí, cómo hacemos para que las pruebas acá no manden correos (a menos que se trate justo de probar el envío de correos)?». En local el correo se imprime y no sale; `EMAIL_SEND_REAL=1` lo enciende; producción depende de que su `.env` no ponga `DJANGO_DEBUG=True`.
- **Pruebas** (P46): «Solo las indispensable, tú decide». Las que quedaron propuestas están en [[task-218]].
- **La regla de [[adr-0012]]** (P22): «Confirmo aunque la verdad sigo sin entender (me lo explicas después del cierre, tal vez al crítico se le ocurre una forma de explicarlo más claro)». En información base una población que no viaja en el guardado nunca se borra; el ADR quedó corregido y la explicación espera en [[task-218]].
- **La tercera corrida de la auditoría** (00:50 del 5 de diciembre): «Que la tercera corrida la haga el mismo SAG mejor porfa».
- **Partir la skill `cp-questionnaire`** (P65, «Sí»): bajó a 10.5 mil caracteres con tres referencias nuevas.

## Lo hecho

- **Motor** (`bed5cd0`): la raíz gobierna las transiciones en los dos sentidos dentro del núcleo, y el servidor exige las `entry_rules`. Se reprodujeron con pruebas los dos atascos previstos en [[task-209]]; el de «Parcialmente aprobado» se corrigió en el seed (`41a7bfb`) y el del reajuste a media ronda con [[adr-0036]].
- **Clasificación** de las 280 preguntas de institucionalización de producción: 249 admiten «Parcialmente», 12 no y 19 dudosas. Sin uso desde [[adr-0037]].
- **Backend** (`c6b2b83`) y **frontend** (`6d5c68e`) de la dictaminación final completa; correcciones tras las auditorías (`7329bcc`, `2a01453`, `33d29cc`). Al final: 303 pruebas del API, 50 unitarias y 41 de Playwright en verde.
- **Hallazgo de seguridad corregido:** cualquier revisora podía crear, borrar y cambiar el valor de las opciones Sí/No desde el catálogo.
- **Auditoría exhaustiva del seed**, pedida por Ricardo («un SAG con xhigh en thinking debería evaluar exhaustivamente todas las combinaciones y configuraciones del seed»), con scripts en `api/.claude/seed-audit/`. Un programa recorre todos los estados alcanzables de un árbol chico y representativo, busca los que no pueden llegar a un cierre y compara una muestra contra el motor real:
  - Primera corrida: cuatro familias de callejones sin salida en el cuestionario (el reajuste varado bajo un eje devuelto, «Ajustes atendidos» junto a «Pospuesta», la ronda devuelta tras un dictamen, y cambiar «No» a «Sí» con el eje cerrado), en hasta 1.6 millones de estados; 1,725 comparados contra el motor real sin diferencias.
  - Segunda corrida: los cuatro, en cero; una familia nueva (la revisión preliminar sobre un grupo en captura) más la que aparece tras una reversión administrativa (un dictamen guardado que impedía devolver); hasta 2.3 millones de estados y 7,300 comparados sin diferencias.
  - Tercera corrida, por el mismo delegado: cero callejones en cuestionario, buenas prácticas e información base, también tras una reversión, en hasta 4 millones de estados (4,028,913 en el árbol más grande); 11,764 estados comparados contra el motor real sin diferencias. Dejó dos hallazgos que no son callejones y que esperan a Ricardo en [[task-218]], y uno de robustez (una petición a mano hacia un estatus de otro nivel en buenas prácticas respondía 500) que se corrigió en `33d29cc`.
- **Base local:** migrada y resembrada; respaldo previo en `~/databases/onigies-local-2026-12-04-antes-dictaminacion.dump`.
- **Prueba en navegador contra el Django real**: diez puntos de punta a punta, todos funcionaron. No alcanzó el dictamen de «Cubierto por la planeación general», porque ninguna pregunta del eje probado la ofrece. Encontró que la revisión preliminar no podía atenderse antes del envío, lo que llevó a [[adr-0040]]. Cambió datos locales que siguen así: institución FP, eje 294 «Inclusión» cerrado por dictamen y grupo 2974 del eje 296 en «En revisión preliminar»; institución AUNIDOS, eje 246 iniciado y revertido (los eventos quedan en su historia).
- **Incidente: la prueba en navegador mandó 16 correos reales.** El entorno local enviaba por SMTP de verdad y cada cambio de estatus del eje que devolvía el turno a la IES escribía a sus usuarios. Destinatarios: tres alias de Ricardo y una dirección externa de una usuaria de la institución de prueba FP, a la que llegaron cuatro. Asuntos: «Requiere ajustes», «En dictaminación final» y dos veces «Resuelto por dictamen». El coordinador no revisó, antes del encargo, si el entorno local enviaba correo; el delegado lo notó tras la primera tanda y siguió con una institución sin usuarios. De ahí salió el correo local a consola (P57).
- **HP al día:** dos forks pusieron al día las skills (`flow`, `cp-questionnaire` partida, `send-mail`, `playwright-e2e`, `manage-collections`, `gen-general-info`) y los tres `CLAUDE.md` (`36bb04e`); el auditor de congruencia encontró seis contradicciones, cuatro textos desactualizados y cuatro repeticiones, y aplicó las de un solo arreglo (`adce379`). Las cuatro que son de Ricardo están en [[task-218]].
- **Feedback:** un fork guardó a media sesión, a petición de Ricardo, catorce nodos globales, [[global:fb-1904]] a [[global:fb-1917]]; el cierre agregó los posteriores.

## Lo que queda abierto

- Las decisiones de Ricardo antes del deploy, los pasos del deploy y el borrador del aviso a las IES: [[task-218]].
- Las cinco reestructuras acordadas y los patrones que reportaron los ejecutores: [[task-219]].
- Lo que se le avisa a Rubén tras el deploy, incluidos los cambios posteriores a su validación: [[task-165]].
- El candado de periodo de información base en el servidor: [[task-55]], con la pregunta en [[task-218]].
- El presupuesto: [[task-215]].

## Correcciones de Ricardo y desviaciones

Las anteriores a las 22:23 del 4 de diciembre están en [[global:fb-1904]] a [[global:fb-1917]]. El complemento de [[global:fb-1915]] sobre proponer la resolución de la deuda en cada sesión ya está citado ahí. El del humor no se guardó, por decisión de Ricardo: «Mejor no crees el FB de "seguirme el juego"». Las posteriores, y las desviaciones que la bitácora muestra, quedaron como feedback global en el cierre:

- Dos explicaciones más que Ricardo no entendió: «No entendí lo del "Hallazgo real"» y «No entendí lo de "«No» que borra trabajo revisado"» ([[global:fb-1922]]).
- El incidente de los correos ([[global:fb-1923]]).
- La extensión del «no rojo» de Rubén a los botones «Cancelar» ([[global:fb-1924]]).
- La tercera corrida pedida al mismo delegado, contra la regla de un delegado nuevo por encargo ([[global:fb-1925]]).
- Los ejecutores escribieron unos 20 ids del grafo en comentarios de código ([[global:fb-1926]]).
- Un ejecutor no comprobó que cada prueba de regresión nueva falle sin su arreglo ([[global:fb-1927]]).
- El coordinador explicó que contestar «No» borra lo capturado; la skill `cp-questionnaire` dice que las respuestas sobreviven a un «No» ([[global:fb-1928]]).
