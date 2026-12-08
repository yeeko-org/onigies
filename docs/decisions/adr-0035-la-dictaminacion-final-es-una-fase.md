---
type: decision
id: adr-0035
title: La dictaminación final es una fase del eje y tras un cierre por dictamen nada regresa a la IES
state: superseded
date: 2026-12-05
origin: ricardo
deliberation: dialogued
rationale: recorded
superseded-by: "[[adr-0044]]"
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
supersedes: "[[adr-0031]]"
affects: ["api/flow/seed.py", "api/answer/final_ruling.py", "api/answer/flow_rules.py", "api/answer/rulings.py", "nuxt/app/composables/flowRules.js"]
related: ["[[task-204]]", "[[adr-0036]]", "[[adr-0038]]"]
---

# La dictaminación final es una fase del eje y tras un cierre por dictamen nada regresa a la IES

## Contexto y planteamiento del problema

[[adr-0031]] fijó el diseño de la dictaminación final el 4 de diciembre, en la sesión de diseño. En la sesión de implementación del 4 y 5 de diciembre ([[2026-12-04-sesion-implementacion-dictaminacion-final]]) pasaron tres cosas que cambian parte de ese texto: Rubén validó el diseño y matizó su porqué, la auditoría exhaustiva del seed encontró callejones sin salida después de un cierre por dictamen, y Ricardo decidió qué pasa con la nueva revisión que la IES pide tras ese cierre. Este ADR reescribe [[adr-0031]] completo con lo vigente.

Rubén, según lo relató Ricardo (17:25 del 4 de diciembre, hora de México):

> Ya hablé con Rubén, validó y confirmó todo el diseño que le plantee, tal cual (con todo y nombres, que después de una dictaminación final, la IES **sí** puede pedir una nueva revisión", "Un bloque que la IES nunca contestó vale cero", **sí** se pueden subir números, etc.). También le comuniqué y estuvo ok con que ya casi no usaremos "acreditación" en favor de "dictaminación".

> Otra cosita más, él piensa que lo de entrar a "Dictamen" sucederá la mayoría de las veces, no ocasionalmente como yo había dicho, aún así, creo que eso no tiene mayores implicaciones en el diseño de todo este cambio, pero está bien quitar ese argumento que había dado si está en alguna parte del grafo.

## Criterios de decisión

- Aprobar lo que está bien sigue costando un clic, en cualquier ronda.
- El dictamen no convive con una respuesta que la IES todavía edita.
- Ningún estado del flujo queda sin salida normal (auditoría del seed).
- Las IES no deben leer la fase como castigo (Rubén).

## Opciones consideradas

Las de [[adr-0031]] siguen descartadas por las mismas razones (diseño 1, «Dictaminado» para todos los cierres, cierres terminales sin reajuste, solo administración inicia la fase, revertir solo lo pendiente). Lo nuevo de esta sesión:

- **Tres salidas para la nueva revisión pedida tras un cierre por dictamen** (devolver a la IES, mantener el cierre, reiniciar la fase), como decía [[adr-0031]]. La auditoría mostró que devolver a la IES deja callejones: un observable con un bloque dictaminado y otro aprobado no puede volver a cerrar, porque «Aprobado» rechaza a un hijo dictaminado y «Dictaminar» solo existe dentro de la fase. El coordinador propuso ofrecer «Dictaminar» también desde la revisión normal (P40); Ricardo aceptó con reservas, «me preocupa irle aumentando hardcoding a casos específicos», y en el mismo mensaje dijo algo más fuerte (P42), que el coordinador leyó como quitar la salida «devolver». Descartada la versión de tres salidas.
- **Que el veto a «Requiere ajustes» cuente también los dictámenes guardados sin resolver.** Tras una reversión administrativa la revisora ya no podía devolver nada (segunda corrida de la auditoría). Descartada: P59, «De acuerdo» a que la regla mire solo lo que está «Resuelto por dictamen».
- **Que la IES vea los dictámenes de un grupo siempre que esté fuera de la fase y tenga alguno** (P43, «De acuerdo, que lo siga viendo»). Superada por P60 en la misma sesión: tras una reversión la IES vería dictámenes a medias.

## Resultado

- **«Aprobado» sobrevive** como cierre normal de grupo, observable y eje, y significa que se acepta lo declarado tal cual.
- **La dictaminación final es una fase del eje**, «En dictaminación final», en eje, observable y grupo, en turno de la revisora; acción «Iniciar dictaminación final». No se presenta como medida extraordinaria: Rubén espera que ocurra la mayoría de las veces. Cualquier revisora la inicia desde cualquier estatus del eje, sin requisito de fecha límite, con aviso claro y motivo obligatorio; el motivo queda como comentario protegido contra borrado (P44, «Sí proteger»). Se entra por una acción de dominio que mueve a la fase el eje y cada observable y grupo no resuelto; «Aprobado», «Resuelto por dictamen» y «Sin la medida» no se tocan. La IES recibe correo con el motivo.
- **Dos salidas del grupo:** «Aprobar» → «Aprobado», que borra los dictámenes del grupo, con advertencia solo si alguno difiere de lo declarado; y «Dictaminar» → «Resuelto por dictamen», que exige al menos un dictamen distinto y lleva comentario obligatorio protegido. Observable y eje quedan «Resuelto por dictamen» solo si al menos un hijo lo está.
- **Tras un cierre por dictamen nada regresa a la IES.** La IES puede pedir nueva revisión desde un bloque (validado por Rubén), y la revisora tiene dos respuestas: mantener el cierre o volver a iniciar la dictaminación final y corregir ella. «Requiere ajustes» se rechaza en un eje que tenga algo en «Resuelto por dictamen» (regla de entrada `nothing_ruled_in_axis`). Un eje que cerró en «Aprobado», sin dictamen, conserva su reajuste normal ([[adr-0036]]).
- **Lo que ve la IES:** los dictámenes de un grupo solo si ese grupo llegó alguna vez a «Resuelto por dictamen»; los escritos en una fase que se revirtió antes de resolver el grupo se quedan ocultos (P60, «Sí ocultarlos»).
- **Revertir la fase:** solo cuentas de administración, desde el mismo menú de estatus del eje; deshace todo lo que el inicio movió, leyendo los eventos que dejó en la bitácora. Los dictámenes capturados se conservan.
- **Sin rojo ni símbolos negativos en los estatus de la fase.** Petición de Rubén, en palabras que Ricardo le atribuye: «Prefiero que las IES lo tomen con calma y el mensaje sea: 'no se preocupen de que no se cerró, nosotras teminamos de resolverlo para que pueda publicarse la información'». Quedó azul con el ícono `rate_review` para «En dictaminación final» y verde oscuro con `verified` para «Resuelto por dictamen». Alcance, aclarado por Ricardo (21:23 del 4 de diciembre): «Lo de los colores en rojo eran solo para los status o "las calificaciones" a las IES, no se refería a la interfaz en general».

El porqué de la fase es el de [[adr-0031]] menos su argumento de frecuencia: aprobar lo que está bien sigue siendo un clic y el dictamen no convive con una respuesta en edición. El porqué de quitar la devolución es de Ricardo, P42 (21:53 del 4 de diciembre):

> La IES realmente no tiene "en sus manos" lo que tiene dictamen, la idea es que ya es prácticamente final y no se debería poder poner "requiere ajustes" a un eje que tiene elementos "dictaminados". Siento que eso de "reabrir a media ronda" no aplica ni siquiera para lo aprobado si el eje ya quedó dictaminado.

Y su confirmación de la lectura del coordinador, P54 (22:19): «No es tal cual lo que había pensado, pero me gusta muchísimo lo que entendiste y lo mantengo como decisión, tiene todo el sentido y resuelve muchos problemas».

### Consecuencias

- **Bueno:** desaparecen los callejones de la ronda devuelta tras un dictamen, y no hace falta ofrecer «Dictaminar» fuera de la fase. La tercera corrida de la auditoría no encontró estados sin salida, tampoco tras una reversión administrativa.
- **Malo:** una IES que no está de acuerdo con un dictamen ya no corrige ella misma; depende de que la revisora reinicie la fase. Mientras exista la nueva revisión, «final» no es del todo final.
- **Sin validar por Rubén:** quitar la devolución a la IES se decidió después de su validación.

### Cómo se comprueba

Los estatus `cp_final_ruling` y `cp_ruled` en `api/flow/seed.py`; la acción y su reversión en `api/answer/final_ruling.py`; la regla `nothing_ruled_in_axis` en `api/answer/flow_rules.py`; la visibilidad en `api/answer/rulings.py`. Pruebas en `api/answer/test_final_ruling.py` y `api/answer/test_flow_dead_ends.py`; la auditoría, en `api/.claude/seed-audit/`.

## Más información

[[adr-0031]] (versión anterior), [[2026-12-04-sesion-implementacion-dictaminacion-final]], [[task-204]].
