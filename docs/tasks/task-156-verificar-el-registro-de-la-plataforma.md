---
type: task
id: task-156
title: "Rótulos y redacción de la UI: registro (tú y tercera persona), «criterios» en buenas prácticas y el hint de «Completada»"
state: open
date: 2026-09-11
owner: ai
parent: "[[task-3]]"
source: ["[[2026-09-04-reunion-con-ruben]]", "[[2026-07-28-reunion-flujo-bp-e-informacion-base]]", "[[2026-10-02-comentarios-editables-y-valvula-de-admin]]"]
related: ["[[2026-09-04-reunion-con-ruben]]", "[[task-165]]", "[[2026-09-04-correcciones-de-redaccion-del-instrumento]]"]
---

# Rótulos y redacción de la UI: registro (tú y tercera persona), «criterios» en buenas prácticas y el hint de «Completada»

Los cambios de texto de la interfaz que quedan, reunidos el 2026-11-27 ([[task-207]], criterio acordado, regla 3) porque una misma sesión los barre juntos: el registro de la plataforma (esta task), el renombrado de «características» y «aspectos» a «criterios» (viene de [[task-52]]) y el hint del status «Completada» de buenas prácticas (viene de [[task-194]]). Solo texto visible: ningún identificador de código cambia de nombre. Los textos del instrumento no entran aquí: los corrige Rubén en el dashboard (agenda de [[task-165]]).

## El registro de la plataforma

La reunión del 4 de septiembre fijó el criterio que [[task-57]] daba por «sin tocar», y la frontera **no es el documento sino la superficie**. Falta verificar que la plataforma lo cumpla en todos lados.

**Las preguntas del cuestionario van en tercera persona.** `[56:13]` Rubén: «es que está en tercera persona la IES»; `[56:39]` Ricardo: «las del cuestionario sí tienen que estar en tercera persona».

**Los mensajes de la plataforma van en tú**, incluidos los de estatus. `[56:39]` «yo me refiero a los mensajes de la plataforma, y sobre todo a la parte que tiene que ver con los estatus»; `[56:50]` «Está bien en "tú"». Rubén lo ratificó con el estado actual, `[56:52]`: «Todas están en "tú" y se ven re bien. Sí, ya la gente se acostumbró a usarlo así».

Ojo: el punto C.3 del documento de correcciones enviado a Rubén ([[2026-09-04-correcciones-de-redaccion-del-instrumento]]) proponía unificar en «usted», y quedó resuelto en la reunión al revés (`[56:52]`); si Rubén aplicó ese punto tal como se lo mandaron, hay que deshacerlo.

**El caso que fijó la frontera** es un diálogo de confirmación, `[56:27]`: «cuando eliminas: "¿Estás seguro de eliminar?"», y `[56:32]` Rubén: «Ahí sí puedes tutear».

**Por qué hace falta verificar y no basta con el dicho de Rubén.** El hallazgo original fue del asistente, no de una revisión sistemática, y era una mezcla: `[56:58]` «eso es algo que notó Clau, no es algo que yo haya notado. Me dijo: "Hay cosas en 'tú' y hay cosas en 'usted'". O más bien, me propusieron la redacción de "usted" y le dije "cámbialo a tú", y me dice "no, pero hay unas cosas en usted y en tú"». Rubén afirma que «todas están en tú» sobre la parte que él usa, el dashboard; queda sin comprobar `/respuestas`, los correos y los textos sembrados.

Alcance a barrer: textos del cuestionario en la base, mensajes de flujo y estatus, diálogos de confirmación, snackbars, textos de formulario, plantillas de correo.

## «Criterios», nunca «características» ni «aspectos» (viene de [[task-52]])

El mismo concepto se llama de tres maneras según dónde se mire. Reunión del 28 de julio ([[2026-07-28-reunion-flujo-bp-e-informacion-base]]), `[41:34]` «En el menú dice aspectos buenas prácticas y cuando te metes dice características». El nombre canónico lo fijó Rubí en la reunión: `[45:32]` «Criterios» → `[45:33]` «Criterios. Sí, criterios. Lo voy a cambiar a criterios».

De paso quedó fijada la composición: son **10 criterios — 2 obligatorios, 7 opcionales y 1 abierto** para que la institución agregue algo no listado (`[43:15]` «Son 8 y los 2 obligatorios» → `[43:23]` «son 10 porque son 2 obligatorios, 7 opcionales y 1...»).

**Alcance: solo la capa de presentación.** Los identificadores de código (`Feature`, `FeatureOption`, `FeatureGoodPractice`, `feature_values`, `feature_good_practice`) **no se tocan** — el costo de renombrar el modelo no se justifica y rompería el contacto con el histórico. Lo que cambia es:

- `api/example/catalog_schema.py`: `name` y `plural_name` de `FeatureSchema`, `FeaturesFilterGroup` y `FeatureGoodPracticeSchema`.
- Los `verbose_name` / `verbose_name_plural` de los modelos en `api/example/models.py`.
- Los textos del frontend en `nuxt/app/components/dashboard/example/good_practice/`: `GoodPracticeCard.vue`, `FeatureItem.vue`, `FeatureList.vue`, `GoodPracticeEditSimple.vue` y `GoodPracticeIntro.vue` (este último no estaba en la lista original; el 2026-11-27 aún dice «Características»).
- Los textos de catálogo en `api/example/initial_data.py`.
- El rótulo del menú del dashboard.

La otra mitad de la revisión terminológica de aquella acta —«información base» frente a «datos generales»— ya se cerró: ganó «Información base» ([[task-195]], 2026-11-27).

## El hint de «Completada» cuando el paquete ya se envió (viene de [[task-194]])

Visto en la pasada en navegador del 2026-10-02 ([[2026-10-02-comentarios-editables-y-valvula-de-admin]]): con el paquete de buenas prácticas ya en revisión, el hint del status `bp_completed` sigue leyendo «en espera de que se envíe el paquete para revisarla». Es texto de la seed de `flow`, bajo el candado de `seeded_at` (los textos se editan en el admin, no se re-siembran), así que corregirlo es de Rubén o de Ricardo en el admin; si se quiere un hint distinto según el estado del paquete, eso sí es cambio de código.

## Criterios de aceptación

- [ ] Barridos el frontend, las plantillas de correo y los textos sembrados
- [ ] Cada desviación quedó corregida o, si es del instrumento, anotada para que la corrija Rubén
- [ ] El criterio quedó escrito donde lo vea quien redacte el próximo texto
- [x] En toda la interfaz el concepto de buenas prácticas se llama «criterio», nunca «característica» ni «aspecto», sin que cambie ningún identificador de código (viene de [[task-52]]) — avance del 2026-11-27: cambiados los textos del frontend (`GoodPracticeIntro`, `GoodPracticeCard`, `GoodPracticeEditSimple`, `FeatureList`, `FeatureItem`, `flowRules.js`, `good_practice_validation.js`, el rótulo del menú «Criterios de buenas prácticas» en `layouts/dashboard.vue`) y los `name`/`plural_name` de `api/example/catalog_schema.py` (que ahora también fijan nombre propio al catálogo de criterios y al de sus opciones). Quedan: los `verbose_name` de `Feature`, `FeatureOption` y `FeatureGoodPractice` (se ven en el admin de Django; cambiarlos crea una migración sin SQL que no está aprobada) y el texto «Característica adicional» del criterio abierto, que vive en la base (`initial_data.py` solo siembra) y se edita en el admin. No visto en navegador. — 2026-11-27, más tarde: Ricardo, «sí puedes cambiarlo de una vez»; ~~«Característica adicional» pasa a «Criterio adicional» en `api/example/initial_data.py` y en la base por la migración de datos `api/example/migrations/0011_rename_other_feature_complement.py` (solo donde el texto sigue siendo el sembrado; reversible), que llega a producción con el próximo `migrate`.~~ — revertido en 91a4e27, ver casilla siguiente. Sigue abierta: además de los `verbose_name`, el mismo criterio abierto conserva «característica» en dos textos sembrados que la IES sí ve en `FeatureItem.vue`: la descripción «Puedes agregar otra característica relevante.» y el rótulo «Describe la característica adicional que consideras importante.» (casilla siguiente). — 2026-11-27, cerrado con la respuesta de la casilla siguiente.
- [x] Pregunta a Ricardo: ¿se cambian también a «criterio» la descripción y el rótulo del criterio abierto (dos textos sembrados que la IES ve, misma migración de datos condicional que «Criterio adicional»), y los `verbose_name` de `Feature`, `FeatureOption` y `FeatureGoodPractice` en el admin (crea una migración sin SQL)? Opciones para cada uno: cambiarlo o dejarlo — Ricardo, 2026-11-27: «Sí cambiarlas también» (los dos textos) y «Sí de una vez» (los `verbose_name`). Hecho: ~~`api/example/initial_data.py` siembra «Puedes agregar otro criterio relevante.» y «Describe el criterio adicional que consideras importante.»; `api/example/migrations/0011_rename_other_feature_complement.py` se extendió en el lugar (nunca salió a producción) para cambiar los tres textos, cada uno solo donde sigue siendo el sembrado, reversible~~ — revertido en 91a4e27, ver casilla siguiente; los `verbose_name` pasan a «Criterio a calificar», «Opción de criterio» y «Valor de criterio de Buena Práctica» con sus plurales, en la migración sin SQL `api/example/migrations/0011_alter_feature_options_and_more.py`. Ojo: en la base local el criterio abierto tiene otra descripción y otro rótulo («Razones adicionales para ser una buena práctica» / «Por favor, describa cualquier otra razón…», que no vienen de la seed actual); ahí la migración no los toca, por diseño. Quedan fuera del cambio, a propósito, las «características» del instrumento (preguntas sembradas en `api/question/seed_data/`, que corrige Rubén) y las del documento de metodología `api/utils/prompts/description.txt`: no nombran los criterios de buenas prácticas.
- ~~Textos sembrados del criterio abierto a «criterio» (`complement`, `description`, `reason_text`)~~ — cancelado por Ricardo el 2026-11-27: «el seeder puede generar problemas, mejor un error menor que un riesgo de reemplazo». Se revirtieron el seed y la migración de datos; en producción se queda «Característica adicional», y sus otros dos textos ya estaban editados a mano en el admin. Los nombres de los modelos en el admin sí cambiaron (migración `example` 0011, sin SQL).
- [ ] Pregunta a Ricardo: ¿basta reescribir en el admin el hint de «Completada» con un texto que valga antes y después del envío, o el hint debe depender del estado del paquete (cambio de código)? (viene de [[task-194]])
- [ ] El hint de «Completada» ya no dice «en espera de que se envíe el paquete» cuando el paquete se envió, en producción (viene de [[task-194]])
- [x] Pregunta a Ricardo: ¿se unifica también el nombre del modelo en el admin, «Pregunta general (Información de base)» (`verbose_name` en `api/question/models.py`), a «Información base»? Crea una migración sin SQL, como la de «criterio». Recomendación del coordinador: sí. — Ricardo, 2026-11-27: «Sí». Hecho: «Pregunta general (Información base)» / «Preguntas generales (Información base)», migración `question.0012_alter_generalquestion_options` (sin SQL, sin aplicar en producción)
