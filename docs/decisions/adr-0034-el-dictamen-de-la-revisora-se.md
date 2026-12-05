---
type: decision
id: adr-0034
title: El dictamen de la revisora se guarda en la misma fila que la respuesta, y vacío significa que se acepta lo declarado
state: superseded
date: 2026-12-04
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]", "[[2026-12-03-acta-revision-rapida-ruben]]"]
superseded-by: "[[adr-0038]]"
affects: ["api/answer/models.py", "api/answer/services.py", "api/api/views/answer/__init__.py"]
related: ["[[task-204]]", "[[task-176]]", "[[adr-0029]]"]
---

# El dictamen de la revisora se guarda en la misma fila que la respuesta, y vacío significa que se acepta lo declarado

## Contexto y planteamiento del problema

La revisora fija el valor final de una respuesta sin que la IES la cambie («no te obligo a cambiarlo, pero no te lo valido», Rubén, 23 de septiembre). En la reunión del 3 de diciembre ([[2026-12-03-acta-revision-rapida-ruben]]) el dictamen quedó libre sobre cualquier respuesta, hacia arriba o hacia abajo (`[13:28]`–`[14:13]`, que revierte la respuesta de Ricardo del día anterior, P6: «Solo sobre "Sí"»), y extendido a instancias, sectorial, planes de estudio y pregunta especial, sin medios puntos ahí; la distribución de población queda fuera (`[15:24]`–`[19:12]`). La IES ve las dos cosas, lo declarado y lo dictaminado: «es transparente» (`[23:38]`). Hacía falta decidir dónde se guarda.

## Criterios de decisión

- Lo que la IES declaró no se pierde (hoy la respuesta no tiene historial: cada guardado sobrescribe).
- Un solo mecanismo para los cinco tipos, sin que cada lector tenga que filtrar por origen.
- Declarado y acreditado legibles lado a lado para los indicadores.

## Opciones consideradas

- **Sobrescribir la respuesta de la IES** (la `AOption` exclusiva de la revisora). Ricardo, P1: «Sí campo aparte».
- **Una segunda fila de respuesta, de la revisora** (recomendación inicial del coordinador). Ricardo, P11: «Creo que lo estás simplificando demasiado, hay 5 tipos de pregunta donde aplica y casi cada una tiene una lógica distinta de cómo se muestra». El coordinador la retiró: toda lectura tendría que filtrar por origen, y la validación de grupos pisaría en silencio la fila de la IES.
- **Una tabla de dictamen por tipo, uno a uno con la respuesta.** Ricardo eligió la misma fila (P29: «De acuerdo»).
- **Pasar los nulos a 0 o a «No» al iniciar la dictaminación final** (idea de Ricardo en P56, «no estoy seguro»). Ricardo aceptó después que el nulo se quede nulo (P59).
- **Hacer obligatorio valorar cada pregunta.** Ricardo, P60: «Ok la opción 1» (no obligatorio).
- **Columnas de autor y fecha por dictamen.** Ver «Resultado»: no se agregan por ahora.

## Resultado

- **Campos de dictamen en la misma fila que la respuesta,** por tipo: uno en institucionalización (la opción acreditada), y los que correspondan en instancias, sectorial, planes y especial. El valor otorgado es el dictaminado y, si no hay, el declarado, calculado en un solo lugar del código. El porqué es el del coordinador, que Ricardo aceptó con «De acuerdo»: es como el repo ya guarda lo de buenas prácticas, y deja declarado y acreditado lado a lado.
- **Dictamen vacío = se acepta lo declarado.** Solo se llena lo que la revisora cambia.
- **Qué cuenta como distinto** (lectura del coordinador, no contestada por Ricardo): un dictamen igual a lo declarado se normaliza a vacío al guardarse (el coordinador, 3 de diciembre: «Fijar el mismo valor que la IES equivale a aceptar»; Ricardo lo leyó sin objetar); un dictamen explícito sobre una pregunta sin respuesta cuenta como distinto, aunque los dos valgan cero. Esto decide los ganchos de «Dictaminar» y de la advertencia de «Aprobar» ([[adr-0031]]).
- **Nulo se queda nulo** y vale cero en el cálculo; la revisora puede dictaminar una pregunta sin respuesta. Por eso lo declarado tiene que poder quedar vacío en la fila (hoy la opción elegida es obligatoria y la fila nace al primer guardado; ver [[task-176]]).
- **Unicidad por grupo y pregunta** en la misma migración, verificando antes que producción no tenga duplicados (P32: «Sí»).
- **Si la IES cambia una respuesta dictaminada** (solo puede pasar tras un reajuste), el dictamen de esa respuesta se borra al guardar un valor distinto; si solo sube evidencia, se conserva (P52: «Sí»).
- **Al «Aprobar» un grupo en dictaminación final** se borran sus dictámenes ([[task-204]], decisión hermana sobre la fase).
- **Sin columnas de autor y fecha** en la fila, **provisional**: las cubriría el historial de cambios de respuestas, que entra en la misma entrega. Ricardo no dijo que sí: «Creo que podría ser, pero sabes... Me gustaría entender bien y a fondo que es esa librería en la sesión de implementación» (P63). Lo que hace aceptable la espera es el dato que dio en la misma respuesta: «no hay varias revisoras por IES, es una por IES», que quita el argumento principal del coordinador para las columnas (varias revisoras dictaminando el mismo eje). Si el historial no se adopta, este punto se reabre.
- **Etiquetas en la tarjeta:** «Valor declarado» y «Valor acreditado» (P64, propuestas por Ricardo). Si en la fila resultan largas, se afinan en la sesión de interfaz.

### Consecuencias

- **Bueno:** un solo mecanismo de lectura; el cálculo futuro lee dos columnas por tipo con una regla única.
- **Malo:** en total son unas diez columnas y una lista de sectores; en sectorial la forma es más torcida. Sin historial, un dictamen borrado no deja rastro salvo el comentario del cierre.

### Cómo se comprueba

Migración con los campos de dictamen, lo declarado anulable y la restricción de unicidad; una función única de valor otorgado con tests; test del borrado del dictamen cuando la IES cambia la respuesta.

## Más información

[[2026-12-04-sesion-diseno-dictaminacion-final]], [[2026-12-03-acta-revision-rapida-ruben]], [[task-204]].
