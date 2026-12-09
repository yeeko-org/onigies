---
type: task
id: task-219
title: "Limpieza general del código tras la dictaminación final: cinco reestructuras acordadas y los patrones que reportaron los ejecutores"
state: open
date: 2026-12-05
owner: ai
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]", "[[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]"]
related: ["[[task-204]]", "[[task-218]]"]
---

# Limpieza general del código tras la dictaminación final: cinco reestructuras acordadas y los patrones que reportaron los ejecutores

Tarea de limpieza general del código que dejó la implementación de la dictaminación final ([[2026-12-04-sesion-implementacion-dictaminacion-final]]). Los ejecutores reportaron los patrones que copiaron o rodearon; la mayoría se resolvió en la misma sesión, porque Ricardo pidió no acumular (21:23 del 4 de diciembre, hora de México):

> Intentemos no acumular más cosas a limpieza en general, seguro allí hay cosas sencillas y triviales que se pueden resolver de una vez

Y después (22:02): «creo que no está mal tener una tarea de limpieza general en los proyectos, pero creo que también deberíamos agregar la instrucción para que el coordinador sea más proactivo al ir proponiendo su resolución en las sesiones, para ir aprovechando y liberando la deuda, en lugar de acumularla sin parar». Así que esta task no es un depósito: cada sesión que toque estos archivos propone resolver la parte que le quede cerca.

## Acordado por Ricardo: cinco reestructuras

El coordinador las presentó como «lo único que sí dejaría como tarea, porque es reestructura y no arreglo»; Ricardo, P53: «Sí me parece».

1. **Partir `api/answer/tests.py`** (885 líneas) y crear fábricas de datos compartidas. Hoy cada archivo de pruebas reconstruye su árbol de cuestionario (`FinalRulingTestCase`, `DeadEndTestCase`, `flow/tests/base`, `survey/tests`), y `CpCatalogTestCase` nombra `obs_plan` y `obs_special` a objetos `Observable` cuando las pruebas casi siempre necesitan `ObservableResponse`. De paso, `force()` no escribe `FlowEvent`, y todo lo que lee eventos necesita una transición real: una opción `force(..., event=True)`.
2. **Una clase base de solo lectura para las vistas** de colecciones. Hoy son `ModelViewSet` limitados por `http_method_names`, y agregar una acción POST obliga a anular `create` para que responda 405 (`AxisValueViewSet` en `api/api/views/answer/__init__.py`).
3. **Que el frontend deje de releer el eje completo tras cada cambio** (`sync` / `refreshAxis` en `CpAxisCapture.vue`): que el PATCH y las transiciones devuelvan los estatus de los ancestros, como ya hace el PATCH del grupo.
4. **Que el ancho se decida por tarjeta** y no con un tope fijo de 900 px por observable ensanchado por clase (`CpObservablePanel.vue`).
5. **Orden explícito del catálogo de estatus**: hoy `order` sale de la posición en la lista de `api/flow/seed.py`, y meter un estatus renumera a sus vecinos en cada resiembra.

## Propuestos, sin acuerdo de Ricardo: patrones que los ejecutores reportaron y no se atendieron

Cada uno con su alternativa; se presentan a Ricardo antes de tocarlos.

- **Nombres de estatus escritos en código de dominio** fuera de lo que ya resolvieron las banderas `review_started` y de publicable: las acciones `discard` y `reopen` de buenas prácticas buscan `bp_discarded` y `bp_draft` por nombre; `GeneralPackage.save` revisa `gen_sent` y `gen_resent`; `CP_SEND_STATUSES` en `api/survey/models.py`; la validación de información base nombra los grupos «poblaciones» y «autoridades»; las constantes `RULED` en `api/answer/flow_rules.py` y `api/answer/rulings.py`. Alternativa: banderas de catálogo (por ejemplo, de envío). No trivial: cambia el esquema del catálogo. El caso de `GeneralGroupPanel.vue` ya se resolvió el 7 de diciembre: decide por `commitsContent`, gemela de la propiedad `Status.commits_content` del servidor, que también sustituyó las listas `VALIDATED_TARGETS` de cuestionario e información base. Siguen escritos a mano, según el último ejecutor de ese día: `('bp_sent', 'bp_resent')` en `GoodPracticePackage.save` para `sent_at`; `cp_not_present` y `cp_pre_start` en `CpObservablePanel.vue`; y `CP_APPROVED`, `CP_RULED` y similares en `nuxt/app/composables/flowRules.js`.
- **`CHILD_REGISTRY` en `nuxt/app/store/flow.js`** es una copia a mano del registro del backend. Alternativa: exponer `children_field` desde el API.
- **Contexto de las reglas del frontend:** el núcleo no tenía cómo pasarles el modelo o la raíz a las reglas y se agregó `ruleContext`. Alternativa: un solo objeto de contexto para todas las funciones de flujo.
- **Rótulos fijos en `CpQuestionsSpecial.vue`** («Total proyectos»). Alternativa: tomarlos del catálogo.
- **Las migraciones importan código de la app** (`flow.migration_helpers`), siguiendo un precedente. Alternativa: copiar el ayudante en cada migración, para que un cambio futuro no altere la historia.
- **El PATCH del grupo del cuestionario no revisa si algo cambió**: depende de que el frontend mande solo diferencias (buenas prácticas ya lo revisa). Alternativa: comparar las filas guardadas. Chico.
- **El correo arma a mano la conexión SMTP de cada perfil** (`api/email_send/service.py`). Alternativa: un `EMAIL_BACKEND` propio que lea `EmailProfile`, con lo que el interruptor de correo real sería configuración plana. No trivial.
- **`EditCommon.vue` muestra los errores de campo como JSON crudo**; los de `detail` ya salen como frase. Chico.
- **Tres modelos repiten `root_*_message`** (`AxisValue` y `GeneralPackage` en `api/survey/models.py`, y el paquete de `api/example/models.py`). Alternativa: un mixin con la tabla cerrado / devuelto / no enviado. Chico, pero toca tres apps.
- **`InstitutionFullSerializer`** (`api/api/views/ies/serializers.py`) lee el estatus de cada paquete de forma perezosa: una consulta por paquete. Menor.
- **Textos de respaldo en `GoodPracticeList.vue`** que duplican el catálogo. Trivial.
- **Copias duplicadas en `api/.claude/seed-audit/`** (`test_repro2.py` y su copia en `out/run2_scripts/`; `test_repro.py` y `run1/test_repro.py`; tres `test_differential.py`), y `test_repro3.py` afirma un 500 en los casos de buenas prácticas que `33d29cc` ya corrigió, así que hoy falla por diseño. Ordenar la carpeta y decir en `api/TESTING.md` qué es cada script.

## Agregado el 7 de diciembre

De la sesión del 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]), fuera del deploy:

- **Dos sondas desactualizadas en `api/.claude/`.** `probe_migrations_dictamen.py` falla desde antes de ese día por un dato de prueba desactualizado (el coordinador: «la corrijo después del deploy»); `smoke_cp_capture.py` fuerza un bloque a «Aprobado» y espera que el «No» se bloquee, lo que dejó de pasar con [[adr-0047]]. Corregirlas o retirarlas, y que `api/TESTING.md` diga lo que hace cada una.
- **`api/answer/rulings.py` llegó a 301 líneas**, en el umbral de unas 300 de las reglas globales del backend; el ejecutor no lo partió.

Hallazgos del crítico del cierre del 7 de diciembre, que **todavía no tienen el acuerdo de Ricardo**:

- **Las gemelas de «Dictaminar» no muestran la misma lista.** `groupRulingReady` en `nuxt/app/composables/flowRules.js` muestra todos los errores de `ruling.errors`, mientras que el servidor (`group_ruling_ready` en `api/answer/flow_rules.py`) los recorta con `listed()`: muestra 8 y agrega «… y N pendientes más». Así, el menú puede mostrar una lista más larga que el rechazo del POST.
- **Trabajo repetido en los serializadores de respuestas** (`api/api/views/answer/serializers.py`), sin medir. Para la IES, `ruling_in_force` se calcula dos veces por grupo: una dentro de `rulings_visible` y otra para `in_force`. `group_completion` corre dos veces por grupo, una sobre lo declarado y otra sobre lo otorgado, y lee los sectores de cada fila con un `.all()` aparte. `revert_errors` se calcula en cada lectura completa de un eje que está en la fase, también para la IES.
- **Una referencia vieja en la auditoría del seed:** `api/.claude/seed-audit/cp_model.py:23` todavía cita `answer.rulings.group_was_ruled`, que se borró.
- **`test_repro.py` y `test_repro2.py`** de `api/.claude/seed-audit/` fallan a propósito (4 y 5 fallos): afirman huecos que se cerraron hace tiempo. Esto se suma a lo de `test_repro3.py` de la lista de arriba.

## Agregado el 8 de diciembre

De la sesión del 8 de diciembre ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]), para el siguiente cambio de código:

- ~~**Docstrings de pruebas con historial** en `UserCatalogAdminTests` y `UserFullnameTests` (`api/ies/tests.py`)~~ — hecho el mismo 8 de diciembre en `e90d6c4`: ya dicen solo qué garantiza cada prueba.
- **Copias locales de datos de producción** (viene de [[task-218]], cerrada): cinco bases en el PostgreSQL de Ricardo (`onigies_prod_20261207`, `onigies_prod_20261207_ensayo2`, `onigies_prod_20261207_migrated`, `onigies_incident_0812`, `onigies_prod_20261208_ensayo`) y las capturas del smoke del 8 de diciembre en `.claude/tmp/deploy-2026-12-08/smoke/`, con datos de producción. Borrarlas es decisión de Ricardo; casilla abajo.

Los doce patrones de arriba esperan presentarse a Ricardo, uno por uno; no tienen fecha. El 8 de diciembre se sacaron de la ronda del HP ([[task-221]], cerrada) porque son cambios de código, no de HP.

## Criterios de aceptación

- [ ] Las cinco reestructuras acordadas están hechas, con las suites en verde
- [ ] Cada patrón propuesto se le presentó a Ricardo y quedó resuelto, movido a su propia task o descartado con su razón
- [ ] Las dos sondas de `api/.claude/` corregidas o retiradas, y `api/TESTING.md` al día
- [ ] Ricardo decidió qué se hace con las cinco bases locales con copia de producción y las capturas del smoke del 8 de diciembre
