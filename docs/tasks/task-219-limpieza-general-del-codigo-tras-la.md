---
type: task
id: task-219
title: "Limpieza general del código tras la dictaminación final: cinco reestructuras acordadas y los patrones que reportaron los ejecutores"
state: open
date: 2026-12-05
owner: ai
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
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

- **Nombres de estatus escritos en código de dominio** fuera de lo que ya resolvieron las banderas `review_started` y de publicable: las acciones `discard` y `reopen` de buenas prácticas buscan `bp_discarded` y `bp_draft` por nombre; `GeneralPackage.save` revisa `gen_sent` y `gen_resent`; `CP_SEND_STATUSES` en `api/survey/models.py`; la validación de información base nombra los grupos «poblaciones» y «autoridades»; las constantes `RULED` en `api/answer/flow_rules.py` y `api/answer/rulings.py`. Alternativa: banderas de catálogo (por ejemplo, de envío). No trivial: cambia el esquema del catálogo. El caso de `GeneralGroupPanel.vue` está aparte, como decisión de Ricardo en [[task-218]].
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

## Criterios de aceptación

- [ ] Las cinco reestructuras acordadas están hechas, con las suites en verde
- [ ] Cada patrón propuesto se le presentó a Ricardo y quedó resuelto, movido a su propia task o descartado con su razón
