---
type: decision
id: adr-0012
title: El contenido de las generales se escribe contra Survey con sincronización total de poblaciones, y la existencia de cada población se captura como tri-estado en PopulationQuantity
state: accepted
date: 2026-08-11
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-08-04-sesion-seccion-informacion-base]]", "[[2026-08-11-reunion-con-ruben-sobre-la-informacion-base]]"]
affects: ["api/api/views/survey/serializers.py", "api/survey/models.py", "nuxt/app/composables/useGeneralSurvey.js"]
related: ["[[task-56]]", "[[task-112]]"]
---

# El contenido de las generales se escribe contra Survey con sincronización total de poblaciones, y la existencia de cada población se captura como tri-estado en PopulationQuantity

## Contexto y planteamiento del problema

Al rehacer la captura de la sección de información base (flujo `gen`) espejando Buenas Prácticas, el 4 de agosto de 2026 había que decidir dónde escribe la IES el contenido ([[2026-08-04-sesion-seccion-informacion-base]]). A diferencia de bp, las respuestas de gen no viven en el wrapper de flujo: están repartidas en columnas de `Survey`, el M2M `sectors` y filas de `PopulationQuantity`; los `GeneralGroupResponse` solo llevan flujo.

La primera versión dejó la existencia de una población en el M2M `Survey.sectors` y persistía solo las filas de `PopulationQuantity` con algún conteo. Funcionó mientras la respuesta fuera binaria. En la reunión del 11 de agosto ([[2026-08-11-reunion-con-ruben-sobre-la-informacion-base]]), `[29:38]`–`[30:41]`, Ricardo planteó el problema: con una casilla no se puede saber si la persona la dejó sin tocar o si de verdad contestó que no. Rubén señaló el riesgo inverso —quien no sabe la respuesta la deja pasar y queda registrada como «no» cuando en realidad es «no sé»— y Ricardo lo aceptó como parte del diseño del módulo. En la llamada quedó pospuesto; se resolvió el mismo día en diálogo posterior.

La distinción no es cosmética: para el observable 1.7, «cero», «sin dato» y «no existe» son tres cosas distintas en los denominadores. Es la misma preocupación que abrió [[task-56]].

## Opciones consideradas

- **Dónde se escribe el contenido**: (A) siempre contra `Survey`, con un PATCH; (B) un serializer por grupo con campos virtuales que traduce grupo→destino en el backend.
- **Dónde vive la existencia de una población**: (A) dejarla en el M2M `Survey.sectors`, a cero costo, pero «no contestado» y «no» siguen siendo indistinguibles; (B) reusar el `no_apply` que `PopulationQuantity` ya trae, sin migración, pero ese campo tiene otra semántica —el opt-out de excepción rara que [[task-56]] destina a las autoridades— y mezclarlos dejaría dos significados en una sola columna; (C) columna propia de tres estados.
- **Pre-sembrar la matriz completa de poblaciones en nulo** (la idea original de `no_apply`) para facilitar la lectura pública.

## Resultado

1. **El contenido se escribe siempre contra `Survey`** (PATCH a `/survey/{id}/`): escalares y `population_quantities` anidadas (`sectors` es de solo lectura, ver el punto 4). El wrapper por grupo no acepta contenido; el flujo va por los endpoints genéricos de `/flow/`. Se descartó el serializer por grupo: más código y la traducción grupo→destino metida en el backend, cuando el espejo de bp que importa es el ciclo de flujo y la UX, no el destino físico del save.
2. ~~**`population_quantities` tiene semántica de sincronización total**: si la clave viaja, la lista ES el estado final (upsert por `(survey, sector)`, borrado por omisión); si no viaja, no se toca nada — por eso el frontend guarda con PATCH, nunca PUT.~~

   **Corrección (2026-12-05).** Este punto dejó de ser cierto el 12 de agosto, un día después de escrito: el código pasó a upsert puro y nunca borra por omisión; una fila que no viaja se queda como estaba ([[2026-08-12-sesion-orquestada-a-b-captura-correcta]]: «el backend deja de borrar por omisión (upsert puro)»). El documento no se actualizó entonces. Ricardo confirmó el 4 de diciembre que la regla vigente es no borrar (P22, «Confirmo», [[2026-12-04-sesion-implementacion-dictaminacion-final]]). Hoy la regla vive en el guardado compartido de listas anidadas, `api/api/views/keyed_upsert.py`, para generales y cuestionario. Lo que sigue en pie: el frontend guarda con PATCH, y si la clave no viaja no se toca nada. Por lo mismo, en «Cómo se comprueba» deja de valer que un PATCH que omite una población la borre.
3. **La existencia vive en una columna propia** (C): `PopulationQuantity.is_present`, booleano que admite nulo. Verdadero es «está presente», falso es un «no» explícito, y nulo es la fila que nadie tocó. **La fila se persiste en cuanto hay respuesta, sí o no, aunque no lleve ningún conteo.**
4. **`Survey.sectors` es derivado**: una propiedad calculada sobre las filas con `is_present` verdadero. Se conserva porque hay código que lo consume, no porque sea la fuente de verdad.
5. **No se pre-siembra la matriz en nulo**: la fila nula de un sector no marcado no significaría nada ~~y chocaría con el borrado por omisión del punto 2~~. La lectura uniforme se resuelve en la capa de lectura del sitio público.
6. **`no_apply` conserva su propia semántica** y no se usa para la existencia de poblaciones; su destino depende de Rubén ([[task-56]]).

### Consecuencias

- **Bueno:** un solo endpoint de escritura; el guardar de cualquier grupo persiste la sección entera (los grupos comparten recurso).
- **Bueno:** «no contestado» y «no» dejan de confundirse, y la lectura de composición deja de exigir cruzar dos fuentes: la respuesta y el conteo viven en la misma fila.
- **Malo:** hubo que barrer los usos de `Survey.sectors` —el serializer de generales, el composable del frontend y el cálculo del observable 1.7—, y cualquiera que quede sin migrar lee un M2M que ya no se escribe.
- **Malo, y lo señaló Rubén:** un «no» sigue sin distinguirse de un «no sé». Esta decisión resuelve el primer nivel de ambigüedad, no el segundo.
- `PopulationQuantity.name` pasó a opcional (migración 0008 de survey) para capturar filas de sectores estándar sin inventar nombres.
- El riesgo de que proliferen filas sin conteo es real pero acotado: es una fila por población estándar por survey.

### Cómo se comprueba

Una fila marcada «No» y sin ningún conteo sobrevive a un guardado y vuelve como «No» al recargar; ~~un PATCH que omite una población de la lista la borra~~, y uno que no manda la clave no toca ninguna.

## Más información

La implementación del tri-estado es [[task-112]]. La primera pregunta de [[task-56]] —si «existe pero sin dato» debe ser capturable, distinto de no marcar el sector— queda absorbida por el tri-estado en lo que toca a poblaciones.
