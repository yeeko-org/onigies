---
type: decision
id: adr-0039
title: El historial de las respuestas usa django-reversion y toma una foto después de cada cambio de estatus
state: accepted
date: 2026-12-05
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
affects: ["api/answer/history.py", "api/answer/history_serializer.py", "api/answer/management/commands/snapshot_answer_history.py"]
related: ["[[task-212]]", "[[adr-0038]]"]
---

# El historial de las respuestas usa django-reversion y toma una foto después de cada cambio de estatus

## Contexto y planteamiento del problema

Las respuestas del cuestionario principal no tenían historia: cada guardado sobrescribía, y un dictamen borrado no dejaba rastro ([[task-212]]). El historial entró a la entrega de la dictaminación final, y de él dependía que [[adr-0034]] no agregara columnas de autor y fecha. El coordinador había propuesto `django-simple-history`; Ricardo pidió entenderla antes de decidir.

## Criterios de decisión

Los puso Ricardo (13:16 del 4 de diciembre, hora de México):

> Un posible problema de `django-simple-history` es que solo debería contarse cuando se cambia el status (respecto a lo anterior guardado), no cada "guardado" intermedio que se realice.

> Creo que está bien guardar el histórico, pero no incluiría nunca el histórico en ninguna vista de forma "pretederminada", solo a "petición" […] esto del "histórico" es solo una característica de soporte y de consulta muy ocasional, así que no me detendría en ello para no usar tiempo en algo tan secundario.

## Opciones consideradas

- **`django-simple-history`**: hecha para registrar en cada guardado, sin modo manual documentado. Descartada por el criterio de arriba.
- **`django-auditlog`**: guarda diferencias contra el guardado anterior, no contra el corte anterior. Descartada.
- **`django-pghistory`**: triggers de PostgreSQL; la más robusta y la más pesada.
- **Un paquete de frontend para mostrar el historial.** Un explorador no encontró ninguno vivo para Vuetify ni para Vue 3. Ricardo aceptó un diálogo propio (P9, «De acuerdo»).
- **La foto antes del cambio de estatus, más una foto extra justo antes de que «Aprobar» borre dictámenes** (propuesta del coordinador). Ricardo corrigió el momento y aceptó perder ese caso.

## Resultado

- **`django-reversion`** sobre las cinco respuestas tipadas y la respuesta inicial del observable. Ricardo dejó la elección al coordinador (P1, «tú decídelo») y la aceptó: «Ok `django-reversion`». No registra nada hasta que el código abre una revisión, y con `ignore_duplicates` se salta las filas sin cambio.
- **Una foto después de cada cambio de estatus** de un grupo o un observable (manual, propagado, por la válvula de administración o por una acción de dominio), firmada por quien actuó. Nunca en un guardado ordinario. Ricardo:

  > Ok `django-reversion`, pero en "Cómo quedaría" pusiste que harías la foto previa al guardado del status, te corrijo: creo que es mejor "después", porque pudieron existir cambios guardados sin cambio de status, es correcto lo que digo o no estoy entendiendo bien? (obvio, en cuanto se haga deploy se debería tomar una foto de lo que hay ahora y sería el primer elemento de los historiales)

- **Sin foto extra antes de «Aprobar».** Los dictámenes que la revisora escribe y «Aprobar» borra sin un cambio de estatus intermedio no quedan registrados. Ricardo: «Acepto que se pierda el registro en la excepción del historial que señalas».
- **A petición, nunca por defecto:** un botón con el ícono `history` en el encabezado de la tarjeta del grupo abre un diálogo propio con el historial ya armado por el API (fecha, persona, estatus y «campo: antes → después»). La IES no ve los dictámenes que todavía no le son visibles ([[adr-0038]]).
- **Foto inicial al hacer deploy** con el comando `snapshot_answer_history` (simulación por defecto, `--apply` para escribir).

### Consecuencias

- **Bueno:** sin tablas gemelas ni migraciones dobles; el historial cubre quién y cuándo de cada dictamen formalizado, y [[adr-0034]] no necesita columnas de autor y fecha.
- **Malo:** dependencia nueva; las versiones son JSON en dos tablas genéricas, incómodas de consultar a mano; el caso de «Aprobar» no deja rastro.

### Cómo se comprueba

`api/answer/history.py`, `api/answer/history_serializer.py` y `api/answer/management/commands/snapshot_answer_history.py`; `HistoryTests` en `api/answer/test_final_ruling.py`.

## Más información

[[task-212]], [[adr-0038]], [[2026-12-04-sesion-implementacion-dictaminacion-final]].
