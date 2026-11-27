---
type: task
id: task-50
title: Revisión humana del cuestionario pregunta por pregunta
state: closed
date: 2026-08-03
owner: ricardo
parent: "[[task-2]]"
source: ["[[2026-07-28-reunion-flujo-bp-e-informacion-base]]", "[[2026-07-03-dudas-del-instrumento-con-el-cliente]]", "[[2026-07-03-reduccion-del-cuestionario]]"]
related: ["[[2026-09-04-reunion-con-ruben]]"]
---

# Revisión humana del cuestionario pregunta por pregunta

Acuerdo de la reunión: el instrumento sembrado nunca lo ha leído completo una persona con la versión final del cuestionario en la cabeza, y eso tiene que pasar antes de abrir el cuestionario a las IES. `[33:11]` «no estaría mal hacer una validación humana como de leer pregunta por pregunta para asegurarse que neta todo tenga congruencia. Eso sí tiene que pasar por un humano consciente con la versión final y que tenga muy presente cómo es el cuestionario real, para que pueda identificar cualquier cosa que se escape».

Quien la ejecuta es Rubí con su grupo de trabajo, no Ricardo. `[37:37]` «nosotras acá con mi grupo de trabajo haríamos la revisión de todos esos errores humanos que pueda... A ver, me pones un ejemplo para corregirlo y tú nos explicas cómo corregirlo nosotras mismas». Por eso la task queda con `owner: ricardo`: lo que él debe es habilitarla, no ejecutarla.

Dos partes:

1. **Enseñarle a Rubí a corregir los textos ella misma** desde el dashboard, sobre la base de producción. Depende de [[task-42]], que es la superficie donde se editan las preguntas.
2. **Acompañar la revisión** y resolver lo que ella detecte.

Se trabaja sobre la base real, no sobre un documento suelto — decisión explícita de la reunión, por trazabilidad: `[36:41]` «Mejor el lunes. El lunes para que ya se haga directo sobre la base final, o sea, porque si te la mando yo voy a tener que meterme al script y no sé qué, y se va a perder, como que es más difícil trazabilidad. Y ya si lo hacemos con la base real real pues no va a haber problema, no se va a volar».

Esta task absorbe los hallazgos previos detectados con asistencia de IA sobre los textos del instrumento (`[33:11]` «he encontrado typos... lo hice asistido con la IA y se dio cuenta de algunas cositas muy simples»):

- El documento que se leyó en pantalla durante la reunión es [[2026-07-03-dudas-del-instrumento-con-el-cliente]]. Su §1 ya es [[task-16]] y su §2 es [[task-17]]; **su §3, «Otras dudas detectadas en el documento original», no tiene task propia y entra aquí**.
- Las erratas ortográficas y las discrepancias de título de [[2026-07-03-reduccion-del-cuestionario]] (§2 y §3) figuran como resueltas el 2026-07-03; conviene confirmarlo contra la base sembrada durante esta revisión.

## Hallazgo adelantado (2026-08-06)

En la revisión con Fernanda ([[2026-08-06-temas-reunion-fer]], §6 `[12:17]`–`[13:07]`) salió el primer caso de este tipo sin esperar a la revisión formal: la palabra **«existen»** en una de las preguntas no es la mejor redacción. Ricardo decidió implementar ya «Se atiende» —[[task-88]]— y dejó anotado que igual hay que corroborarlo con **Rubén**, porque es tema metodológico. Sirve como muestra del tipo de hallazgo que esta revisión va a producir en volumen.

## Acuerdos de la reunión con Rubén (2026-09-04)

**La revisión arrancó, y Rubén la asumió como suya.** `[10:04]` «Está bien, porque es mi responsabilidad». Lo que en esta task era «enseñarle a Rubí a corregir los textos ella misma» ocurrió en la reunión: Ricardo le recorrió el dashboard —catálogos, componente, observable— y Rubén confirmó que ahí trabajaría (`[41:08]` «Sí, porque en ese yo trabajaría»).

**Alcance que Rubén se puso:** los hallazgos del documento de correcciones ([[task-116]]) más los nueve observables con doble título, `[20:28]` «me voy a tardar como un día, yo creo».

**Calendario acordado:** Rubén corrige el viernes (`[38:05]` «Creo que es mejor que sea viernes»), reconociendo que puede no alcanzar: `[38:32]` «es posible que el jueves que nos veamos, si no alcanzo, no tenga listo eso […] yo le daría prioridad a más tardar el viernes o el lunes».

**Segunda vuelta antes de las IES:** Rubén pasará el resultado a sus compañeras. `[32:48]` «se lo voy a pasar también a mis compañeras. Si encuentran algo hacemos correcciones, descargamos, y ya con base en eso nada más toca avisarles a las IES que ya está listo».

## Cierre, 2026-11-27

Ricardo la dio por terminada: Rubén completó la revisión pregunta por pregunta y mandó sus correcciones en septiembre. El instrumento se cerró a la edición el 2026-11-27.

## Criterios de aceptación

- [x] Rubí sabe corregir los textos de las preguntas desde el dashboard sin intermediación — ocurrió en la reunión del 2026-09-04 (arriba)
- [x] Se recorrió el instrumento completo pregunta por pregunta — Ricardo, 2026-11-27: Rubén la completó y mandó sus correcciones en septiembre
- [x] La §3 de [[2026-07-03-dudas-del-instrumento-con-el-cliente]] está resuelta o descartada — cubierta por la revisión de Rubén, según Ricardo (2026-11-27); no se verificó punto por punto
- [x] Los hallazgos quedaron corregidos en la base de producción — Ricardo, 2026-11-27, la dio por terminada; no se cotejó contra la base
