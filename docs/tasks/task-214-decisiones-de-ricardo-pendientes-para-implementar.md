---
type: task
id: task-214
title: Decisiones de Ricardo pendientes para implementar la dictaminación final
state: closed
date: 2026-12-04
owner: ricardo
parent: "[[task-204]]"
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]"]
related: ["[[adr-0031]]", "[[adr-0034]]", "[[task-165]]"]
---

# Decisiones de Ricardo pendientes para implementar la dictaminación final

Lo que la sesión de diseño del 2 al 4 de diciembre dejó abierto y espera la respuesta de Ricardo. Cada línea dice qué destraba.

- **La interfaz y la UX de la revisora en la fase.** Ricardo, P60: «en la otra sesión debemos afinar la interfaz del usuario y el UX, una idea para cuando ocurra ese diálogo: que la calificación "acreditar la respuesta de la IES" sea en realidad el valor "null", así todo nace "acreditado" y solo se cambia lo que de verdad se requiera cambiar». El coordinador coincidió: dictamen vacío = se acepta lo declarado ([[adr-0034]]). Abierto: dónde van los controles, cómo se distribuyen botones y selects en la tarjeta (Ricardo, 3 de diciembre: «habrá que ver cómo tendríamos que modificar la distribución de esos botones o selects una vez decidido el flujo de UI/UX»). Destraba la pantalla de la etapa 1.
- **El renombre de la entrega por partes** (`cp_partial` «Parcialmente respondido» / «Enviar avance parcial», y `cp_partial_approved` «Parcialmente aprobado»). Ricardo rechazó «Avance enviado» y en general sustituir «parcialmente» por «avance». El coordinador propuso no renombrar en esta entrega; Ricardo, P67: «Mmmmh, no estoy del todo seguro (que el crítico cuando toque lo evalúe y nos dé su recomendación)».
  - **Recomendación del crítico (4 de diciembre): renombrar dentro de [[task-210]].** Con «Aprobado» vivo, «Parcialmente aprobado» sigue siendo congruente; el problema es que [[adr-0033]] pone «Parcialmente» como respuesta de la IES en la misma tarjeta, y un grupo «Parcialmente respondido» se lee como «respondido con Parcialmente». Es la misma confusión que Ricardo le señaló a Rubén por WhatsApp, en sentido inverso, y la crea la propia etapa 1. Propuesta con el vocabulario que el catálogo ya usa en sus textos de ayuda («Corrobora la parte entregada», «La parte entregada fue validada»), sin «parcial», sin «avance» y sin «acreditado»: `cp_partial` → **«Parte entregada»**, acción **«Entregar una parte»**; `cp_partial_approved` → **«Parte aprobada»**, acción sin cambio («Aprobar parte entregada»). Los `hint` que dicen «avance parcial» se reescriben igual. Costo: texto del seed (`seed_flow` usa `update_or_create`); el frontend no tiene los rótulos escritos a mano.
  - **Alternativas:** «Entregado en parte» / «Parte aprobada»; «Enviado por partes» / «Aprobado por partes» (desaconsejada: «Aprobado por partes» se lee como crédito parcial); o retirar la entrega por partes si no se usa.
  - **Antes de decidir:** saber si la entrega por partes se usa en producción (P25, sin respuesta), consultándolo en producción (Ricardo, P17: «tú solito»). [[task-209]] lleva además la hipótesis de que `cp_partial_approved` bloquea la devolución del eje.
- **¿«Parcialmente» para la IES sale antes que la fase?** Rubén en la reunión: «lo apremiante es habilitar los puntos medios en la batería de institucionalización» (`[01:08]`). En el plan, [[adr-0033]] va dentro de [[task-210]], que depende de [[task-209]] (el arreglo del motor en las tres secciones y el registro gemelo de `entry_rules`), y [[task-204]] exige además [[task-212]]; la opción para la IES no necesita que la raíz gobierne los dos lados, solo la fase. Opciones: (a) separar [[adr-0033]] en una task propia sin dependencias y desplegarla primero; (b) mantener el orden actual; (c) separarla, pero después de [[task-213]] (la clasificación de admisibles).
- **Clasificar las admisibles antes o después de abrir «Parcialmente» a las IES.** El coordinador recomendó antes, para no tener «Parcialmente» en preguntas que luego se apaguen; Ricardo no lo contestó ([[task-210]], [[task-213]]). Se cruza con la decisión anterior.
- **Cuándo decirle a Rubén lo del presupuesto.** El coordinador recomendó avisarle antes de implementar; Ricardo no fijó el momento ([[task-215]]).
- **Cuántas revisoras tienen cuenta de administración** (P20, sin respuesta). Importa para «Revertir dictaminación final», que solo puede usar administración ([[adr-0031]]).
- **La librería del historial de cambios:** [[task-212]].
- **El mensaje para Rubén.** El coordinador entrega un borrador en el mensaje de cierre de esta sesión (lo comprometió en el plan que Ricardo aceptó en P58: «Antes de cerrar, el mensaje para Rubén»), con que las revisoras ya pueden empezar la primera ronda, el diseño nuevo y sus preguntas ([[task-165]]). Queda abierta hasta que Ricardo lo mande.

## Criterios de aceptación

- [x] Ricardo decidió la interfaz de la revisora en la fase de dictaminación final — [[adr-0038]]
- [x] Ricardo decidió si se renombra la entrega por partes, con la recomendación del crítico delante y P25 contestada — sí, con otro sentido: «En revisión preliminar» y «Preliminar aprobado», solo en el observable ([[adr-0040]]); P25 la contestó un hecho, una IES la usó para todo
- [x] Ricardo decidió si «Parcialmente» para la IES sale antes que la fase, y en qué orden respecto a la clasificación — P3: la clasificación en la misma sesión y sin deploy en ella; después todo salió junto y la clasificación quedó sin uso ([[adr-0037]])
- ~~Ricardo decidió cuándo se le dice a Rubén lo del presupuesto~~ — superado por el acuerdo que Ricardo relató: él hace lo necesario y lo asume si Rubén no consigue más presupuesto; «Olvida lo del presupuesto, es de otra sesión» ([[task-215]])
- ~~Se sabe cuántas revisoras tienen cuenta de administración~~ — Ricardo, P8: «No, para qué la ocupas? No la veo necesaria»
- ~~Ricardo mandó a Rubén el mensaje con el borrador del coordinador~~ — Ricardo habló con Rubén directamente y Rubén validó el diseño (P6: «él validará cuando tenga espacio para atenderme»; validación relatada a las 17:25 del 4 de diciembre)

## Cierre (2026-12-05)

Las decisiones se tomaron en la sesión de implementación ([[2026-12-04-sesion-implementacion-dictaminacion-final]]). Lo que quedó para Ricardo antes del deploy está en [[task-218]].
