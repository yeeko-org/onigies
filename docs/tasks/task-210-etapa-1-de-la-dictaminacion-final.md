---
type: task
id: task-210
title: "Etapa 1 de la dictaminación final: estatus y acción de dominio, «Parcialmente» y dictamen en institucionalización, pregunta inicial"
state: closed
date: 2026-12-04
owner: ai
parent: "[[task-204]]"
depends-on: ["[[task-209]]"]
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]", "[[2026-12-03-acta-revision-rapida-ruben]]"]
related: ["[[adr-0031]]", "[[adr-0033]]", "[[adr-0034]]", "[[adr-0017]]", "[[adr-0023]]"]
---

# Etapa 1 de la dictaminación final: estatus y acción de dominio, «Parcialmente» y dictamen en institucionalización, pregunta inicial

Lo que Rubén anunciará por correo a las IES y lo que las revisoras necesitan para cerrar. El diseño está en [[adr-0031]] (la fase), [[adr-0033]] («Parcialmente») y [[adr-0034]] (el guardado); aquí solo lo que hace falta para construirlo. Depende del arreglo del motor, [[task-209]].

**Lo que entra:**

- **Catálogo de estatus (seed):** «En dictaminación final» (turno de la revisora, con la bandera que abre los campos de dictamen, gemela de la que marca qué estatus edita la IES) y «Resuelto por dictamen» (turno de la IES, con comentario obligatorio fijo), los dos en eje, observable y grupo. Aristas: «Aprobar» y «Dictaminar» desde la fase; «Resuelto por dictamen» → «Reajuste solicitado» (la nueva revisión que la IES puede pedir después del cierre, [[adr-0031]]); desde «Reajuste solicitado», además de devolver, hacia «Aprobado» y «Resuelto por dictamen». Reglas de hijos: «Resuelto por dictamen» se agrega como hijo válido en todas las reglas donde hoy figura `cp_approved` como hijo, **excepto en la regla del propio `cp_approved`**, que se queda en {`cp_approved`, `cp_not_present`}: así un padre con un hijo resuelto por dictamen no puede quedar «Aprobado». La regla del estatus nuevo «Resuelto por dictamen» es {`cp_approved`, «Resuelto por dictamen», `cp_not_present`}, más el gancho de al menos un hijo resuelto por dictamen.
- **Acción de dominio «Iniciar dictaminación final»:** una sola puerta (consecuencia técnica señalada por el coordinador, no decisión de Ricardo: la acción tiene que mover a los hijos no resueltos y una transición del menú no lo hace, así que se usa también cuando el eje ya está en turno de la revisora), desde cualquier estatus del eje y para cualquier revisora; aviso claro antes de aceptar y motivo obligatorio; mueve a la fase el eje y cada observable y grupo que no esté «Aprobado», «Resuelto por dictamen» o «Sin la medida» (incluye «Pospuesta», «Por iniciar» y «En llenado»); deja un evento por objeto movido con su estatus anterior; correo a la IES con el motivo.
- **«Revertir dictaminación final»:** solo administración, en el mismo menú de estatus del eje; lee esos eventos y regresa todo lo que el inicio movió, también los grupos ya resueltos en la fase; los dictámenes capturados se conservan ocultos; correo si el turno vuelve a la IES.
- **Ganchos:** observable y eje solo quedan «Resuelto por dictamen» con al menos un hijo así; «Dictaminar» exige al menos un dictamen distinto a lo declarado; «Aprobar» borra los dictámenes del grupo, con advertencia solo si alguno difiere (botón llamativo = cancelar, discreto = reemplazar y aprobar). Los dos ganchos valen en cualquier llegada a «Aprobado» o a «Resuelto por dictamen», no solo desde la fase: también desde «Reajuste solicitado», para que un grupo dictaminado no regrese a «Aprobado» con sus dictámenes vivos.
- **Qué cuenta como «distinto a lo declarado»** (lectura del coordinador, no contestada por Ricardo): un dictamen igual a lo declarado se normaliza a vacío al guardarse (el coordinador, 3 de diciembre: «Fijar el mismo valor que la IES equivale a aceptar»; Ricardo lo leyó sin objetar); un dictamen explícito sobre una pregunta sin respuesta cuenta como distinto, aunque los dos valgan cero.
- **Comentario de «Resuelto por dictamen»** protegido contra borrado, como el motivo de un cambio administrativo (P65: «Sí»).
- **Escala:** `AOption` con «Parcialmente» (.5, valor no mostrado), tercer radio en medio; marca por `AQuestion` de si lo admite, habilitada por defecto; el valor pasa a decimal.
- **Pregunta inicial:** `ObservableResponse.value` booleano → `init_answer` con CHOICES; el serializer acepta verdadero/falso durante el cambio.
- **Dictamen en institucionalización:** campo de dictamen en la fila de `AResponse`; `selected_option` anulable; unicidad por grupo y pregunta en la misma migración, verificando antes los duplicados en producción; dictamen borrado cuando la IES guarda un valor distinto; una función única de valor otorgado (sin respuesta y sin dictamen vale cero).
- **Lo que ve la IES:** sus radios como siempre y, en las filas dictaminadas distinto, «Valor acreditado»; la revisora ve «Valor declarado» junto a su control. La IES no ve los dictámenes hasta que el grupo se resuelve. Si las etiquetas resultan largas en la fila, se afinan en la sesión de interfaz.
- **Correo del eje:** sin conteo de respuestas dictaminadas (P66: «Hagamos algo simple, ya que entren que revisen»).
- **Textos de ayuda del cuestionario principal** que hoy usan «dictaminar» para la revisión común: se limpian para que la palabra nombre solo el acto extraordinario. El caso conocido es el `hint` de `cp_sent` en `api/flow/seed.py` («Inicia la revisión cuando vayas a dictaminarlo»). Los textos de buenas prácticas **no se tocan**: ahí «dictaminar» nombra el dictamen propio de bp («Dictamina cada práctica…» en el seed, «prácticas dictaminadas» en `GoodPracticePackageEditSimple.vue`).

**La rama de partida.** La implementación arranca de `mantenimiento-grafo`, que no está fusionada ni desplegada y lleva las correcciones de código de `0b41306`. Qué hacer con ella se decide al llegar al deploy.

**Lo que espera decisión de Ricardo antes de construir la pantalla:** la interfaz y UX de la revisora, [[task-214]].

**Hipótesis a verificar de paso:** las opciones Sí/No (`AOption`) parecen editables desde el dashboard por cualquier revisora, incluido su valor (coordinador, 2 de diciembre; no confirmado). Con la escala nueva eso importa más.

**Orden con la clasificación:** el coordinador recomendó clasificar las preguntas admisibles antes de abrir «Parcialmente» a las IES, para no tener «Parcialmente» en preguntas que luego se apaguen; Ricardo no lo contestó. Ver [[task-213]].

## Criterios de aceptación

- [x] Los dos estatus nuevos, sus aristas y sus reglas de hijos están en el seed, con tests del grafo
- [x] «Iniciar dictaminación final» funciona desde cualquier estatus del eje, mueve solo lo no resuelto y deja un evento por objeto movido
- [x] «Revertir dictaminación final» solo la ve administración, en el mismo menú, y regresa cada objeto a su estatus anterior, con test
- [x] El gancho de «al menos un hijo resuelto por dictamen» y el de «al menos un dictamen distinto» tienen test
- [x] «Aprobar» en la fase borra los dictámenes del grupo, con la advertencia solo cuando alguno difiere
- [x] El comentario de «Resuelto por dictamen» es obligatorio y no se puede borrar
- [x] La IES recibe correo al iniciarse la fase, con el motivo — la prueba en navegador los mandó de verdad (ver el incidente en [[2026-12-04-sesion-implementacion-dictaminacion-final]])
- [x] «Parcialmente» aparece como tercer radio en medio y vale .5 sin mostrarlo — ~~y respeta la marca por pregunta~~: no hay marca, todas las preguntas lo admiten ([[adr-0037]])
- [x] init_answer reemplaza al booleano de la pregunta inicial y «Parcialmente» sigue la rama del «Sí»
- [x] La migración agrega el dictamen en AResponse, deja selected_option anulable y la unicidad por grupo y pregunta — ~~con los duplicados de producción verificados antes~~: verificado en la base local; la consulta en producción pasa a [[task-218]]
- [x] El dictamen de una respuesta se borra cuando la IES guarda un valor distinto
- [x] La IES ve el dictamen solo en las filas dictaminadas distinto y solo en los grupos que llegaron a «Resuelto por dictamen» — la etiqueta es «Dictamen», no «Valor acreditado» ([[adr-0038]], [[adr-0035]])
- [x] Se verificó si AOption es editable desde el dashboard, y si lo es quedó resuelto o con task propia — lo era, incluido su valor; ahora solo se edita el texto
- ~~Desplegado en producción y Rubén avisado (casilla en [[task-165]])~~ — pasa a [[task-218]]

## Cierre (2026-12-05)

Se implementó junto con [[task-211]] como un solo trabajo, como pidió Ricardo («debieron ser una sola»), en la sesión [[2026-12-04-sesion-implementacion-dictaminacion-final]] (`c6b2b83`, `6d5c68e` y las correcciones posteriores). Lo vigente del diseño está en [[adr-0035]], [[adr-0037]] y [[adr-0038]], que superan a [[adr-0031]], [[adr-0033]] y [[adr-0034]]. Los textos de ayuda del cuestionario se limpiaron para que «dictaminar» nombre solo la fase. La rama de partida `mantenimiento-grafo` sigue sin fusionar: se decide en [[task-218]].
