---
type: decision
id: adr-0040
title: La revisión preliminar aplica solo al observable, con los nombres «En revisión preliminar» y «Preliminar aprobado»
state: superseded
date: 2026-12-05
origin: ricardo
deliberation: dialogued
rationale: recorded
superseded-by: "[[adr-0046]]"
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
affects: ["api/flow/seed.py", "api/answer/services.py", "api/answer/management/commands/repair_preliminary_groups.py"]
related: ["[[task-204]]", "[[task-218]]"]
---

# La revisión preliminar aplica solo al observable, con los nombres «En revisión preliminar» y «Preliminar aprobado»

## Contexto y planteamiento del problema

La «entrega por partes» del cuestionario (`cp_partial`, «Parcialmente respondido», y `cp_partial_approved`, «Parcialmente aprobado») aplicaba a grupo y observable. Tres hechos de la sesión de implementación ([[2026-12-04-sesion-implementacion-dictaminacion-final]]):

- Una IES usó «Parcialmente respondido» para todo lo que puso, la confusión que el crítico de la sesión de diseño preveía con la opción nueva «Parcialmente» (lo contó Ricardo el 4 de diciembre).
- La prueba en navegador mostró que la revisora no puede actuar sobre una «revisión preliminar» antes de que el eje se envíe: con la raíz gobernando en los dos sentidos ([[adr-0032]]), el texto del estatus prometía algo que ya no pasa.
- La segunda corrida de la auditoría encontró que la entrega por partes abría el único callejón que quedaba: editar un grupo lo regresaba a captura, pero el observable seguía en revisión preliminar, y tras el envío la revisora no tenía movimiento.

## Criterios de decisión

- El nombre no debe leerse como «respondido con Parcialmente».
- El estatus solo vive donde significa algo.
- Ningún callejón.

## Opciones consideradas

- **Nombres «Parte entregada» / «Parte aprobada»** (crítico de la sesión de diseño). Ricardo: «los nombres que me propusiste están horribles».
- **Familias «Con pendientes», «Revisión anticipada», «Adelanto», «Sin terminar», «Corte», «Consulta»** (coordinador). Ricardo propuso «preliminar».
- **Retirar la entrega por partes** (recomendación del coordinador, P58). Ricardo propuso en su lugar acotarla al observable; el coordinador lo tomó.
- **Que aplique solo al grupo** (segunda idea de Ricardo en P58). Descartada: en el grupo no significa nada, porque la revisora no aprueba medio grupo.
- **Renombrarlos al nuevo sentido**, por ejemplo «Enviado con pospuestos» (coordinador, P67). Ricardo: «Lo mantengo así».

## Resultado

- **Los dos estatus aplican solo al observable**, cuando tiene grupos completados y otros pospuestos. El grupo es «Completado» o «Pospuesta», y el eje se envía normal. Idea de Ricardo, P58 (00:17 del 5 de diciembre, hora de México): «que ese status y en de "llenado provisionalmente" no aplique a nivel de grupo ni para eje, solo para observable (cuando tiene grupos pospuestos + completados), el eje queda como "enviado a revisión"». P66: «Va».
- **Se revisa con el eje enviado**, como todo lo demás, y los textos lo dicen así.
- **Si la IES edita un grupo de ese observable, la petición se cancela** y el observable regresa a «En llenado».
- **Nombres:** estatus «En revisión preliminar» y «Preliminar aprobado»; acciones «Pedir revisión preliminar» y «Aprobar respuestas preliminares». Ricardo propuso «preliminar» (P17, P29) y dejó el ajuste al coordinador («Cómo lo dejarías tú?»); el coordinador eligió el estatus corto y la acción larga. P67: «Lo mantengo así».
- **Mientras el observable espera su revisión preliminar, la IES no puede contestar «No»** en la pregunta inicial; primero cancela la petición editando un bloque. Lo construyó el ejecutor; su texto es una pregunta abierta en la task de deploy.
- **Datos de producción:** el comando `repair_preliminary_groups` regresa a captura los grupos que hoy están en esos estatus, con su lista de casos que no toca.

### Consecuencias

- **Bueno:** desaparece el callejón y el uso indebido a nivel de grupo; la tercera corrida de la auditoría dio cero callejones.
- **Malo:** el nombre «preliminar» ya no describe una revisión previa al envío. Un observable en revisión preliminar con todos sus grupos aprobados solo puede pasar a «Preliminar aprobado»; cerrarlo cuesta un viaje del eje por la IES (pregunta abierta en la task de deploy). Hay que reparar datos de producción.

### Cómo se comprueba

`cp_partial` y `cp_partial_approved` en `api/flow/seed.py`; el comando en `api/answer/management/commands/repair_preliminary_groups.py`; regresiones en `AuditRun2Tests` de `api/answer/test_flow_dead_ends.py`.

## Más información

[[2026-12-04-sesion-implementacion-dictaminacion-final]], [[adr-0032]].
