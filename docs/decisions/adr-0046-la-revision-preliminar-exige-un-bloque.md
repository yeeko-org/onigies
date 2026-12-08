---
type: decision
id: adr-0046
title: La revisión preliminar aplica solo al observable, exige al menos un bloque pospuesto y se cierra directo en «Aprobado»; los bloques de producción se reparan a captura o a «Pospuesta»
state: accepted
date: 2026-12-07
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]"]
supersedes: "[[adr-0040]]"
affects: ["api/flow/seed.py", "api/answer/flow_rules.py", "api/answer/services.py", "api/answer/management/commands/repair_preliminary_groups.py", "nuxt/app/composables/flowRules.js"]
related: ["[[task-204]]", "[[task-218]]", "[[adr-0047]]", "[[adr-0032]]"]
---

# La revisión preliminar aplica solo al observable, exige al menos un bloque pospuesto y se cierra directo en «Aprobado»; los bloques de producción se reparan a captura o a «Pospuesta»

## Contexto y planteamiento del problema

[[adr-0040]] acotó la revisión preliminar al observable y renombró los estatus («En revisión preliminar», «Preliminar aprobado»). Dejó dos preguntas en [[task-218]]: un observable en revisión preliminar con todos sus bloques aprobados no podía pasar directo a «Aprobado», y qué hacer con los bloques de producción que la reparación no tocaba.

El 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]) Ricardo pidió analizar UNAM 2025 en producción: «es un desmadre porque están prácticamente atorados, hay que analizarlo bien y dame propuestas de solución. No sé si cosas así puedan seguir ocurriendo» (15:28, hora de México). El análisis, sobre una copia local del dump de ese día:

- UNAM movió a mano sus 91 bloques de captura a «Parcialmente respondido», con comentarios como «.» o «completo»: lo usó como si fuera «Completado». Después pospuso sus 31 observables con respuesta «Sí» y envió los cuatro ejes. El 4 de diciembre una cuenta de administración abrió cada eje y lo devolvió en segundos con «Requiere ajustes», sin tocar ningún bloque.
- El candado: en el catálogo de producción ese estatus es de turno de la revisora y no editable, así que la IES no podía editar ni mover sus bloques; la revisora tampoco, porque los ejes estaban del lado de la IES, y la válvula de administración se negaba por la misma razón. Salir por el flujo normal costaba 366 movimientos.
- CIAD tenía 4 bloques con el mismo candado en chico; UAZ, 5 bloques en el mismo estatus pero con sus ejes enviados, del lado de la revisora, y comentarios que dicen que no cuentan con el dato.

## Criterios de decisión

- Los de [[adr-0040]]: el nombre no debe leerse como «respondido con Parcialmente», el estatus solo vive donde significa algo, ningún callejón.
- Frenar el mal uso desde el origen, no solo repararlo.
- Que la reparación afirme lo que la IES declaró, no algo que no dijo.

## Opciones consideradas

Las de [[adr-0040]] siguen descartadas. Lo nuevo:

- **Dejar sin salida directa** el observable en revisión preliminar con todo aprobado (opción 2 del punto 2). Descartada; Ricardo, P2 de la segunda ronda (16:24): «opción 1».
- **Que pedir la revisión preliminar no exija nada.** Descartada: el coordinador propuso exigir al menos un bloque pospuesto, que es la definición que ya estaba escrita; Ricardo: «sí, o para el eje, que tenga al menos un observable en "revisión preliminar" para que el eje entre allí, eso supongo que ya estaba, cierto?». El coordinador aclaró que a nivel eje no existe nada de revisión preliminar: el eje se envía con «Enviar a revisión», que acepta observables en revisión preliminar.
- **Para los 5 bloques de UAZ:** «En llenado», como los otros 95 (mismo efecto práctico), o «Completado», la sugerencia original del ejecutor (afirma algo que UAZ no dijo, y uno de los cinco no pasa la validación de completo). Descartadas; P4 de la segunda ronda: «Opción 1», «Pospuesta».
- **El candado del «No» mientras el observable espera su revisión preliminar** (punto 9 de [[task-218]]) desaparece con [[adr-0047]].

## Resultado

- **Los dos estatus aplican solo al observable**, cuando tiene grupos completados y otros pospuestos; el grupo es «Completado» o «Pospuesta», y el eje se envía normal ([[adr-0040]], P58 y P66 de la sesión de implementación).
- **Pedir la revisión preliminar exige al menos un bloque pospuesto** con captura (regla de entrada `has_postponed_group`).
- **La solicitud se hace con el eje todavía del lado de la IES.** Entre «Pedir revisión preliminar» y «Enviar a revisión» la IES sigue trabajando: si edita un bloque del observable la solicitud se cancela y el observable vuelve a «En llenado»; si solo marca como «Completado» un bloque pospuesto, la solicitud sobrevive. Después del envío la IES no puede mover nada del eje. (Ricardo, 16:24: «si está esperando, no debería poder mover nada del eje... Me confundes!»; el coordinador lo verificó en el código y corrigió su explicación anterior.)
- **La revisora aprueba el observable directo** cuando todos sus bloques están aprobados o «Sin la medida» (arista `cp_partial` → `cp_approved`, que decide la regla de hijos); si quedan pospuestos, lo lleva a «Preliminar aprobado» y regresa a la IES con el eje.
- **Nombres:** estatus «En revisión preliminar» y «Preliminar aprobado»; acciones «Pedir revisión preliminar» y «Aprobar respuestas preliminares» ([[adr-0040]], P67).
- **Reparación de producción** con `repair_preliminary_groups --apply --user 1` (la cuenta de Ricardo, `rickrebel`), que escribe un evento de dominio por bloque con su motivo y no manda correos:
  - Eje del lado de la IES y sin cerrar → «En llenado». Motivo: «Ajuste de datos: la revisión preliminar ya solo se pide sobre el observable completo, no sobre cada bloque de preguntas; el bloque vuelve a «En llenado».»
  - Eje en turno de la revisora con el observable en un estatus de la IES → «Pospuesta». Motivo: «Ajuste de datos: la revisión preliminar ya solo se pide sobre el observable completo, no sobre cada bloque de preguntas; el bloque pasa a «Pospuesta» y se retoma cuando el eje vuelva a la institución.»
  - Si el observable del bloque que vuelve a captura está en un estatus de la revisora que declara `on_save`, recibe ese `on_save`. Los demás casos (observable en estatus de la revisora, o eje cerrado) se listan y no se tocan.
  - Ricardo, P12 y P13 (19:57): «Sí, a mi nombre y con mi usuario».
  - En el ensayo sobre la copia de producción del 7 de diciembre: 95 bloques a «En llenado» (UNAM 91, CIAD 4), 5 a «Pospuesta» (UAZ), 0 sin tocar.

Sobre si lo de UNAM puede repetirse: el mecanismo ya no existe en el catálogo nuevo, porque no queda ningún estatus al que la IES entre por su cuenta, que solo la revisora pueda dejar y que le bloquee el contenido; la auditoría no encuentra estados sin salida.

### Consecuencias

- **Bueno:** UNAM queda en una primera ronda normal (259 movimientos en total para cerrar sus cuatro ejes, contra 453 sin la reparación); el mal uso de UNAM se frena en el origen y el caso que queda, completar lo pospuesto antes de enviar, lo cierra la salida directa.
- **Malo:** el nombre «preliminar» ya no describe una revisión previa al envío. La reparación deja 100 eventos firmados por Ricardo en la línea de tiempo que ven la IES y la revisora.

### Cómo se comprueba

`cp_partial`, `cp_partial_approved`, la arista y la regla en `api/flow/seed.py`; `has_postponed_group` en `api/answer/flow_rules.py` y su gemela en `nuxt/app/composables/flowRules.js`; el comando en `api/answer/management/commands/repair_preliminary_groups.py`. Pruebas en `AuditRun2Tests`, `NoDoorAndPreliminaryTests` y `RepairPreliminaryGroupsTests` de `api/answer/test_flow_dead_ends.py`. La reparación se aplica en el deploy ([[task-218]]).

## Más información

[[adr-0040]] (versión anterior), [[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]], [[adr-0032]].
