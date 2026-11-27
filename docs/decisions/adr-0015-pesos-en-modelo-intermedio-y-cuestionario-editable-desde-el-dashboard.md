---
type: decision
id: adr-0015
title: La aplicabilidad y los pesos de los tipos de pregunta viven en un modelo intermedio con QuestionType como fuente de nombres y defaults; el dashboard es la única fuente del instrumento, bajo un interruptor de edición que cierra de ida
state: accepted
date: 2026-09-10
origin: ricardo
deliberation: dialogued
source: ["[[2026-09-07-rediseno-edicion-observables-pesos-y-nomenclatura]]", "[[2026-09-10-editor-por-bloques-cuestionario-abierto-y-retiro-del-seed]]"]
rationale: recorded
supersedes: null
superseded-by: null
affects:
  - api/question/models.py
  - api/indicator/models.py
  - api/question/initial_data.py
  - api/question/management/commands/load_questionnaire.py
  - api/question/catalog_schema.py
  - api/question/admin.py
  - api/api/views/content_gate.py
  - api/api/views/indicator/serializers.py
  - api/api/views/question/serializers.py
  - nuxt/app/components/dashboard/common/generic/EditCommonFields.vue
  - nuxt/app/components/dashboard/indicator/observable/ObservableEditSimple.vue
  - nuxt/app/components/dashboard/question/questionnaire_settings/QuestionnaireGate.vue
related: ["[[adr-0003]]", "[[adr-0005]]", "[[task-15]]", "[[task-42]]", "[[task-131]]", "[[task-132]]", "[[task-133]]", "[[task-135]]", "[[task-139]]", "[[task-141]]", "[[task-143]]", "[[2026-09-07-clasificacion-armonizacion-institucionalizacion]]"]
---

# La aplicabilidad y los pesos de los tipos de pregunta viven en un modelo intermedio con QuestionType como fuente de nombres y defaults; el dashboard es la única fuente del instrumento, bajo un interruptor de edición que cierra de ida

## Contexto y planteamiento del problema

Hasta el 7 de septiembre de 2026 el observable tenía seis columnas nullable de peso (`a_weight` … `pop_weight`) que replicaban por convención de nombre la tabla `QuestionType` (`weight_name`), y «qué tipos de pregunta aplican a un observable» solo se infería de que existieran filas de pregunta. El nombre público de cada tipo vivía en cuatro lugares que divergían (`QuestionType.public_name`, que nadie leía; `verbose_name` del modelo; `name` del `CatalogSchema`; etiquetas fijas en Nuxt), y el seed de `QuestionType` pisaba nombre y peso en cada `migrate_initial_data`. Además, dos textos escritos se contradecían: el docstring de `load_questionnaire` («los ajustes hechos por admin se pierden a propósito») y el del catálogo de observables («la superficie donde se corrige el instrumento»). Ricardo quería pesos globales editables con override por observable, saber qué tipos tiene cada observable, y que el equipo de la CIGU corrija textos desde el dashboard sin que un deploy los revierta. Rubén fijó por WhatsApp la nomenclatura ([[2026-09-07-rediseno-edicion-observables-pesos-y-nomenclatura]]).

El 7 de septiembre la estructura (qué preguntas existen, a qué observable cuelgan, qué tipos aplican, banderas de sectorial y orgánica) quedó todavía en manos del seed. Tres días después el contexto cambió: Rubén hace la edición final del cuestionario desde el dashboard antes de compartirlo a las IES, y hay un observable sin pregunta de transversalidad orgánica (1.12) y seis sin sectorial que él mismo debe poder completar. Ricardo lo planteó así ([[2026-09-10-editor-por-bloques-cuestionario-abierto-y-retiro-del-seed]]):

> Ya el control total debe estar de lado de Rubén hasta que él decida que ya está terminado.

Con la restricción de que el seed no vuelva a correr después del deploy que entrega esto: «`load_questionnaire` no debería correrse más que una vez, y esta única vez, hoy, antes de que Rubén toque el contenido del cuestionario». Y con una garantía de datos que hacía todo esto seguro: no había respuestas ni ediciones previas del cuestionario principal, solo de Generales y Buenas Prácticas.

## Criterios de decisión

- Un solo lugar por cada dato: nombre público, peso default, aplicabilidad y peso propio.
- Agregar un tipo de pregunta no debe exigir columnas nuevas en `Observable`.
- Lo que el cliente edita no lo pisa un deploy ni ningún proceso automático.
- Rubén completa y corrige el instrumento sin intervención técnica, y cuando lo da por terminado la estructura queda congelada.
- El cierre no se revierte por accidente desde la misma pantalla en la que se edita.
- Los pesos default reflejan la ponderación tentativa acordada con Rubén y no fingen un valor donde no lo hay.
- Nada de importación circular ni referencias por string que la disimulen.

## Opciones consideradas

- **Aplicabilidad y pesos**: (A) M2M simple `Observable↔QuestionType` y conservar las seis columnas; (B) modelo intermedio `ObservableQuestionType(observable, question_type, weight)` que reemplaza las columnas; (C) flag booleano «pesos personalizados» en `Observable`.
- **Distinción armonización/institucionalización**: (A) campo en `Observable`; (B) campo por opción en `AQuestion`; (C) dos `QuestionType`; (D) no almacenarla y nombrar el bloque con las dos palabras.
- **Textos del instrumento**: (A) el seed manda (como [[adr-0003]] para `flow.Status`); (B) el dashboard manda y el seed escribe solo al crear.
- **Instrucción del bloque A**: (A) fidelidad literal, campo `a_main_subtitle` por observable con las tres redacciones del instrumento; (B) una sola instrucción en `QuestionType`.
- **Dónde vive el interruptor de edición**: (A) variable de entorno, rápida pero cerrar exige entrar al servidor y recargar el API; (B) fila única en base de datos expuesta como catálogo, con el cierre a un clic desde el dashboard.
- **Quién reabre**: (A) el mismo interruptor en ambos sentidos; (B) cerrar desde el dashboard y reabrir solo en el admin de Django, a mano.
- **Cómo completar el 1.12 y los reach faltantes**: (A) por el seed, con una última corrida en el deploy de cierre; (B) por el dashboard, abriendo la creación de preguntas y de tipos.
- **Pesos default de planes, especial y población**: (A) 0, que el editor mostraría como «usa 0 del tipo»; (B) nulo, que dispara el aviso de captura.
- **Herencia del default**: (A) siempre que el peso propio esté vacío; (B) solo cuando el observable tiene exactamente los tres tipos para los que se calibró la ponderación.

## Resultado

1. **Modelo intermedio** `ObservableQuestionType` en la app `question` (`question` ya importa `indicator`; no hay ciclo). Una fila por (observable, tipo) = «el tipo aplica»; `weight` nullable = peso propio. Las seis columnas de `Observable`, `QuestionType.weight_name` y los `final_*_weight` desaparecen. No se declara `ManyToManyField(through=…)`: las dos FK bastan y el M2M solo inflaba el payload. Los pesos reales siguen pendientes del cliente ([[task-15]]).
2. **Pesos** (B en las dos últimas opciones): defaults 5 (armonización e institucionalización), 2.5 (sectorial), 2.5 (orgánica), nulo en planes, especial y población. El peso efectivo es el propio; el default de `QuestionType` se hereda solo cuando el observable tiene exactamente ese trío. Con cualquier otro conjunto, cada fila puente lleva peso propio y mientras falte alguno el observable avisa, sin bloquear ningún guardado. Ricardo: «El ponderador normal debería incluir los tres tipos (aunque los 3 no sean obligatorios) … Si el observable no tiene exactamente esos tres, entonces se deben establecer los ponderadores customizados».
3. **`QuestionType` es la fuente de verdad** de `public_name` (el frontend lo lee de `cats.question_type`, nunca lo hardcodea), `default_weight`, `order` (orden de bloques: A, sectorial, orgánica, planes, especial, población), `required` (A y orgánica), `icon` y `color` (para que un tipo sin colección propia, como población, o cualquier tipo futuro no necesite un mapa a mano en el frontend). Desde el dashboard se editan rótulos y ponderaciones (`public_name`, `default_weight`, `icon`, `color`, `description`); los tipos no se crean ni se borran ahí, porque el código los busca por `name`. `migrate_initial_data` siembra nombre y peso solo al crear (`create_defaults`) y re-afirma la estructura.
4. **Nomenclatura**: «Armonización e institucionalización» (bloque A; el instrumento lo rotula «contenido armonizado e institucionalizado» en los 41 observables), «Transversalidad sectorial» (reach) y «Transversalidad orgánica» (B), por decisión de Rubén. La distinción por opción entre armonización e institucionalización **no se almacena** (opción D); la clasificación a mano se conserva en [[2026-09-07-clasificacion-armonizacion-institucionalizacion]]; el criterio «norma que obliga a una práctica» quedó sin decidir.
5. **El dashboard manda sobre el instrumento** (opción B de textos, extendida a la estructura): `load_questionnaire` escribe `name`, `description`, `init_question`, `a_main_question`, `a_main_subtitle` y los `text` de las cinco familias solo al crear; `--overwrite-texts` restaura el pisado para un resembrado explícito y nunca toca `Axis` ni `Component`. Es la política contraria a [[adr-0003]], deliberadamente: el catálogo de estados es intrincado y no se delega; el contenido del cuestionario es del cliente.
6. **El seed se retira**: `load_questionnaire` corrió por última vez en el deploy que entregó esto ([[task-139]]) y escribe `seeded_at`; desde entonces aborta salvo `--force`, y el dashboard es la única fuente del instrumento, estructura incluida. Con `--force` el seed sigue podando preguntas de A y planes que no estén en sus listas ([[task-133]]).
7. **Interruptor de edición en base de datos** (B): `QuestionnaireSettings`, fila única con `content_open` y `seeded_at`, catálogo «Ajustes del cuestionario» y barra con `v-switch` arriba de la vista «Cuestionario: ejes, observables y preguntas».
8. **Mientras está abierto**, el dashboard crea y borra preguntas en las cinco familias y filas puente de tipo, y edita `includes_academic`/`includes_admin` de orgánica y `has_main_sectors`/`others_sectors`/`has_general_planning` de sectorial. Crear una pregunta crea sola la fila puente de su tipo; borrar la última pregunta no borra la fila. Las preguntas nuevas nacen con el texto «Nueva pregunta», preseleccionado, porque las columnas `text` rechazan el vacío y Ricardo prefirió no tocar el esquema ([[task-141]]). **Cerrado**, solo textos y pesos: POST y DELETE responden 403 y las banderas estructurales se ignoran en PATCH. El catálogo de sectores no está bajo el interruptor.
9. **Lo que nunca se edita**, abierto o cerrado: `number`, `order` y `component` del observable, y el `observable` y el `order` de las preguntas. `Observable.reach_instances_question` se eliminó: el texto vive en `BQuestion.text`. En el motor genérico del dashboard, la llave primaria solo se captura al crear un elemento (una llave de texto hay que teclearla) y queda bloqueada después; nunca se edita sobre una fila existente.
10. **Cerrar es de ida** (B): la API rechaza `content_open: True` sobre una fila cerrada; reabrir es acto manual de Ricardo en el admin. Ricardo: «una vez cerrado no debería ser editable, solo vía el admin y manualmente por mí, para no generar caos».
11. **`a_main_subtitle`** con fidelidad literal (opción A): la instrucción es llave explícita del seed, con sus tres redacciones y sin subtítulo en 2.1, como en el instrumento.

### Consecuencias

- **Bueno:** un séptimo tipo de pregunta es una fila de `QuestionType` y filas puente, sin migración de `Observable`; el editor por bloques ([[task-131]]) lee todo de un solo catálogo; los nombres cambian desde el dashboard sin deploy; el dashboard muestra qué tipos aplican (chips) sin inferirlo.
- **Bueno:** Rubén termina el instrumento solo, y los huecos de estructura se resuelven desde su pantalla, no desde el seed ni desde un deploy.
- **Bueno:** el cierre es un acto explícito y reversible solo por quien administra: no hay carrera entre dos pestañas ni cierre accidental sin diálogo de confirmación.
- **Malo:** la aplicabilidad tiene dos fuentes posibles (fila puente y existencia de preguntas) que pueden divergir. El caso conocido fue el 1.12, con fila de orgánica sin pregunta ([[task-135]]), resuelto a mano en producción el 2026-10-30 ([[2026-10-30-hotfix-en-produccion-organica-retirada-del]]).
- **Malo:** desde el retiro del seed, un observable o pregunta borrado por error no tiene de dónde restaurarse salvo un respaldo de la base; los respaldos previos al deploy y al cierre pasan a ser obligatorios. `--overwrite-texts` y `--force` son armas que hay que usar a conciencia.
- **Malo:** los observables sin el trío estándar abren con «ponderación pendiente» (al 10 de septiembre: 1.1, 1.12, 1.14, 1.15, 4.1 y 4.7 sin sectorial, más el 1.7 por su tipo de población) hasta que Rubén capture sus pesos; es lo esperado por el punto 2, pero se ve como aviso.
- **Malo:** `QuestionType.public_name` y el `verbose_name`/`CatalogSchema.name` siguen coexistiendo como nombre técnico y nombre público.
- **Malo:** `/catalogs/all/` es `AllowAny`, así que la fila de `questionnaire_settings` (`content_open`, `seeded_at`) la ve cualquier llamada anónima, como el resto de los catálogos; las escrituras siguen protegidas.
- **Malo:** con el cuestionario abierto, la API permite borrar la fila puente de un tipo `required`; solo la interfaz lo impide.
- **Malo:** `seeded_at` se escribe fuera del bloque atómico del seed: una falla después de cargar la estructura deja el candado sin poner.
- **Malo:** cualquier usuario del dashboard con permiso de escritura en catálogos puede cerrar el cuestionario ([[task-143]]).

### Cómo se comprueba

Migraciones `question` 0005–0010 e `indicator` 0010 aplicadas; `ObservableQuestionType` sin las seis columnas de peso en `Observable`; `QuestionType` sin `weight_name`, con `order`/`required`, defaults 5 / 2.5 / 2.5 / nulo / nulo / nulo e ícono y color; `questionnaire_settings` con una sola fila; tests `SeedTextOwnershipTests`, `TypeWeightSyncTests`, `FinalWeightTests` en `api/question/tests.py`; la sonda `api/.claude/smoke_content_gate.py` con 13 comprobaciones (alta y baja abiertas, 403 cerradas, orden y fila puente automáticos, banderas abiertas y congeladas, cierre de ida, 405 del catálogo de ajustes).

## Más información

[[2026-09-07-rediseno-edicion-observables-pesos-y-nomenclatura]] (incluye la conversación de WhatsApp con Rubén), [[2026-09-10-editor-por-bloques-cuestionario-abierto-y-retiro-del-seed]], [[2026-09-04-prototipo-edicion-cuestionario-deploy-e-incidente-netlify]], [[task-42]], [[task-135]] (reunión del 11 de septiembre, donde Rubén decide si sectorial se vuelve requerida).
