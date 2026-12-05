---
type: decision
id: adr-0031
title: La dictaminación final es una fase extraordinaria por eje; «Aprobado» sigue siendo el cierre normal
state: superseded
date: 2026-12-04
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]", "[[2026-12-03-acta-revision-rapida-ruben]]"]
superseded-by: "[[adr-0035]]"
affects: ["api/flow/seed.py", "api/flow/services.py", "api/answer/models.py", "api/answer/services.py", "nuxt/app/composables/useFlowActions.js", "nuxt/app/store/flow.js"]
related: ["[[task-204]]", "[[adr-0017]]", "[[adr-0020]]", "[[adr-0023]]"]
---

# La dictaminación final es una fase extraordinaria por eje; «Aprobado» sigue siendo el cierre normal

## Contexto y planteamiento del problema

Rubén pidió que las revisoras puedan dar medio punto y marcar «no acreditado» sin que la IES cambie su respuesta ([[task-204]], [[2026-11-12-reunion-ruben]]). En la reunión del 3 de diciembre ([[2026-12-03-acta-revision-rapida-ruben]]) quedó que la calificación de la revisora solo ocurre «cuando ya es la definitiva» (`[06:03]`, `[21:09]`) y que «Aprobado» pasaría a llamarse «Dictaminado» para todos los cierres, con una notita de cuántas respuestas se dictaminaron distinto (`[25:13]`–`[25:54]`). Hacía falta decidir cómo entra ese acto al motor de flujo, donde cambiar un estatus significa «acabé» y determina los turnos.

Ricardo replanteó el problema en su «Diseño 4» (3 de diciembre, 17:09, hora de México):

> la mayoría de las veces las revisoras no tendrán que "dictaminar" el grupo o el observable completo, el status de "Aprobado" y "Requiere ajustes" va a funcionar bien para la mayoría de los casos, "aprobado" es una "salida fácil y natural" cuando no hay problema con lo que puso la IES y pensar en un paso extra de dictaminación no tiene, creo, ningún sentido de ser, solo complicaría todo. La "dictaminación" que implica de alguna manera "cambiar el valor final" es una medida muchas veces **extraordinaria** que ocurre cuando ya las IES se ponen *necias* de cambiar sus valores y cuando ya no hay un deadline ocurriendo.

## Criterios de decisión

- Aprobar lo que está bien sigue costando un clic, en cualquier ronda.
- El dictamen solo existe cuando la revisión decide no dar más vueltas a la IES, y no convive con una respuesta que la IES todavía edita.
- Alcanza también a la IES que nunca reenvía o que ya no puede reenviar por la fecha límite (el hueco 9a que señaló el coordinador).
- Respetar la lógica del motor: un cambio de estatus es un acto terminado y define el turno.

## Opciones consideradas

- **Diseño 1, el dictamen viaja con el cierre del grupo** (tres salidas del turno de la revisora: solicitar ajustes, dictaminar como se declaró, dictaminar con cambios; sin estatus nuevo). Propuesta del coordinador. Ricardo, P19: «la verdad no me convence nada el diseño 1. Además, hacerlo en otro paso y en una ventana aparte, es agregar otra vista, otro pinche diálogo y más complejidad para las revisoras».
- **Diseño 2, estatus «En dictaminación» por grupo** con acción «Comenzar a dictaminar», idea de Ricardo del 3 de diciembre. Lo fundió él mismo en el diseño 4.
- **Diseño 3, fase de dictamen por eje con las rondas como regla de plataforma.** Propuesta del coordinador; el diseño 4 toma de ella la fase por eje.
- **«Dictaminado» en lugar de «Aprobado» para todos los cierres, con notita** (acuerdo de la reunión, `[25:13]`–`[25:54]`). Descartado por el diseño 4: «Lo que planteo implica que sí debe sobrevivir "Aprobado" como status».
- **Un estatus propio para el grupo aprobado con dictámenes distintos** («Aprobado con ajustes», P3 del 3 de diciembre) o **«Aprobado» con una marca derivada**. Los sustituye «Resuelto por dictamen». La línea de conteo en la tarjeta también se descartó: «"la línea de conteo en la tarjeta" no la veo ya necesaria, la verdad, porque ya tenemos en el status la claridad de que algo "se dictaminó"».
- **Cierres terminales, sin reajuste después del dictamen.** Ricardo, P41: «por ahora sí permitiría "pedir una nueva revisión" ya que el eje quede completamente "dictaminado"»; P46: «Yo sí daría chance por ahora, ya si no funciona eso, lo quitamos, es simple hacerlo».
- **Que solo administración inicie la fase, o exigir la fecha límite vencida.** Ricardo, P44: «Sí a revisoras sin el requisito del límite, hay que ponerle su aviso muy claro antes de aceptar».
- **Ganchos espejo que impidan «Aprobar» mientras haya dictámenes guardados** (propuesta del coordinador). Ricardo, P56: «Sí que borre todo».
- **Revertir solo lo pendiente** al deshacer la fase. Ricardo, P61: «Opción 1» (deshacer todo).
- **Apellidos de la fase:** «especial» (de Ricardo, el coordinador lo objetó por chocar con «Pregunta especial»), «directa» y «de cierre». Ricardo: «Dejemos «En dictaminación final», el apellido final aplica acá» y P62: «Sí preguntarle pero para que valide, la implementación hagámosla con el apellido "final"».

## Resultado

Se eligió **el diseño 4 de Ricardo**, que queda así:

- **«Aprobado» sobrevive** como cierre normal de grupo, observable y eje, en cualquier turno de la revisora, y significa que se acepta lo declarado tal cual.
- **Fase nueva «En dictaminación final»** en eje, observable y grupo, en turno de la revisora. Acción del eje: «Iniciar dictaminación final». Cualquier revisora la inicia desde cualquier estatus del eje, sin requisito de fecha límite, con aviso claro antes de aceptar y motivo obligatorio. Se entra siempre por una acción de dominio (una sola puerta, también cuando el eje ya está en turno de la revisora; consecuencia técnica señalada por el coordinador, no decisión de Ricardo: la acción tiene que mover a los hijos no resueltos y una transición del menú no lo hace), que mueve a la fase el eje y cada observable y grupo no resuelto; «Aprobado», «Resuelto por dictamen» y «Sin la medida» no se tocan. La IES recibe correo con el motivo al iniciarse.
- **En un grupo en la fase** los campos de dictamen están abiertos en la tarjeta y se guardan a medias; la IES no ve esos valores hasta que el grupo se resuelve. No es obligatorio valorar cada pregunta.
- **Dos salidas del grupo:** «Aprobar» → «Aprobado», que borra los dictámenes del grupo, con advertencia solo si alguno difiere de lo declarado (el botón llamativo cancela, el discreto reemplaza); y «Dictaminar» → **«Resuelto por dictamen»** (nombre de Ricardo, P54), que exige al menos un dictamen distinto y lleva comentario obligatorio fijo, protegido contra borrado (P65).
- **Observable y eje** quedan «Resuelto por dictamen» solo si al menos un hijo lo está; lo exige un gancho («Para el punto **g**, que sí exista un gancho que lo exija»). La regla de hijos de «Aprobado» ya impide aprobar un padre con un hijo resuelto por dictamen, y se conserva así: la regla del propio `cp_approved` se queda en {`cp_approved`, `cp_not_present`}. En todas las demás reglas donde hoy vale `cp_approved` como hijo, valdrá también «Resuelto por dictamen». La regla del estatus nuevo «Resuelto por dictamen» es {`cp_approved`, «Resuelto por dictamen», `cp_not_present`}, más el gancho de al menos un hijo resuelto por dictamen.
- **Los ganchos del grupo valen en cualquier llegada**, no solo desde la fase: «Aprobar» borra los dictámenes (con la advertencia) y «Dictaminar» exige al menos uno distinto también cuando el grupo llega desde «Reajuste solicitado».
- **Revertir la fase:** solo cuentas de administración, como opción del mismo menú de estatus del eje («Revertir dictaminación final»; P57: «debería ser un solo botón/select para todo»). Deshace todo lo que el inicio movió, leyendo los eventos que dejó en la bitácora, también los grupos ya resueltos dentro de la fase; los dictámenes capturados se conservan ocultos. Si el turno vuelve a la IES, le llega su correo.
- **Después del cierre** la IES puede pedir nueva revisión («Solicitar reajuste»; arista nueva «Resuelto por dictamen» → «Reajuste solicitado»). Desde «Reajuste solicitado» la revisora puede, además de devolver, mantener el cierre anterior (aristas nuevas hacia «Aprobado» y «Resuelto por dictamen») o volver a iniciar la dictaminación final (P51). Se consulta a Rubén si quiere quitar esa posibilidad.

El porqué es el de Ricardo, citado arriba: aprobar es lo normal y el dictamen es la herramienta extraordinaria para las IES que no corrigen.

### Consecuencias

- **Bueno:** el caso común no cambia; el dictamen a medias se guarda en la misma tarjeta, sin vista ni diálogo aparte; la IES que no reenvía deja de atorar el eje; los grupos sin captura siguen «Aprobado» ([[adr-0020]]).
- **Malo:** todo cambio de valor espera a la fase; subir un «Parcialmente» por «autoexigencia» (Rubén, `[12:09]`) ya no se hace en primera ronda sino pidiéndoselo a la IES. La fase cierra todos los observables del eje a la vez. Mientras exista el reajuste posterior, «final» no es del todo final (observación del coordinador, 4 de diciembre).
- **Pendiente de Rubén:** que «Aprobado» sobrevive, el apellido «final» y el reajuste posterior están en su agenda ([[task-165]]); si los rechaza, esta decisión se supera.

### Cómo se comprueba

Los estatus `En dictaminación final` y `Resuelto por dictamen` existen en el seed para eje, observable y grupo; la acción de dominio y su reversión tienen tests que cubren el movimiento de los hijos no resueltos y la reversión por eventos; el gancho de «al menos un hijo» y el borrado al aprobar tienen test. Detalle en las hijas de [[task-204]].

## Más información

[[2026-12-04-sesion-diseno-dictaminacion-final]], [[2026-12-03-acta-revision-rapida-ruben]], [[task-204]].
