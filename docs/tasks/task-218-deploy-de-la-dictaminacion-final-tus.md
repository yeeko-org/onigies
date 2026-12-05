---
type: task
id: task-218
title: "Deploy de la dictaminación final: tus decisiones pendientes, los pasos del deploy y el aviso a las IES"
state: open
date: 2026-12-05
owner: ricardo
parent: "[[task-204]]"
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
related: ["[[task-165]]", "[[task-55]]", "[[task-166]]", "[[task-169]]", "[[task-219]]", "[[adr-0012]]", "[[adr-0035]]", "[[adr-0040]]"]
---

# Deploy de la dictaminación final: tus decisiones pendientes, los pasos del deploy y el aviso a las IES

La dictaminación final del cuestionario principal ([[task-204]]) está implementada en la rama `dictaminacion-final` y no tiene push ni deploy. Esta task junta, en un solo lugar, lo que Ricardo tiene que decidir antes del deploy, los pasos del deploy y el aviso a las IES. Ricardo, al dejar la sesión de implementación (01:35 del 5 de diciembre, hora de México): «si aparecen preguntas o cosas que yo tenga que decidir (lo que de verdad sea mío) guárdalo junto a la tarea de deploy, así en la sesión donde haga deploy, lo primero que ocurrirá será dialogar para resolver esas dudas (e intentar lo que haya quedado pendiente) y luego el deploy». La sesión: [[2026-12-04-sesion-implementacion-dictaminacion-final]].

## Decisiones de Ricardo antes del deploy

Cada punto está escrito para leerse sin haber visto la sesión.

### 1. Un bloque aprobado que la IES reabre y pospone deja de contar como «revisado»

Cuando la IES contesta «No» a la pregunta inicial de un observable, el observable y sus bloques pasan a «Sin la medida» y el observable vale cero. Las respuestas capturadas se quedan guardadas, pero ya no cuentan. Por eso el sistema rechaza ese «No» cuando algo del observable ya pasó por la revisora: la IES no debe poder anular lo que la revisora ya vio. Hoy el sistema decide si algo «ya pasó por revisión» mirando el estatus actual de cada bloque y del observable, no su historia. Ese es el hueco:

1. La IES contesta «Sí» en un observable, llena un bloque de preguntas y lo marca «Completado».
2. Pospone el observable.
3. Envía el eje a revisión.
4. La revisora aprueba ese bloque.
5. La revisora devuelve el eje con «Requiere ajustes».
6. La IES reabre el bloque aprobado, que queda «En ajustes» (es la reapertura directa que decidiste para una ronda de ajustes).
7. La IES pospone ese bloque.
8. La IES pospone otra vez el observable.
9. La IES contesta «No»: el sistema lo acepta, y el bloque que la revisora había aprobado pasa a «Sin la medida».

Nadie queda atorado: es un camino por el que la IES deshace lo aprobado. En el motor real son once movimientos, reproducidos en `api/.claude/seed-audit/test_repro3.py` (prueba `test_f3_approved_block_negated`). Opciones:

- **(a)** Que el rechazo del «No» lea el historial de eventos: si la revisora decidió alguna vez sobre el observable o sus bloques, el «No» se rechaza.
- **(b)** Aceptarlo: reabrir y posponer un bloque lo «des-revisa», y la IES puede llegar al «No».
- **(c)** Prohibir posponer un bloque aprobado que se reabrió.

La sesión no dejó recomendación.

### 2. Cerrar un observable en revisión preliminar cuyos bloques ya están todos aprobados

«En revisión preliminar» es ahora el estatus de un observable que la IES manda a revisión con unos bloques completos y otros pospuestos ([[adr-0040]]). La revisora aprueba lo completo y el observable pasa a «Preliminar aprobado»; regresa a la IES para terminar lo pospuesto. La auditoría encontró estados en que el observable sigue «En revisión preliminar» y todos sus bloques ya están aprobados. Ahí la revisora solo puede llevarlo a «Preliminar aprobado», no a «Aprobado». Para cerrarlo:

1. La revisora lo pasa a «Preliminar aprobado».
2. Devuelve el eje con «Requiere ajustes».
3. La IES marca el observable y reenvía el eje.
4. La revisora abre la revisión y aprueba el observable y el eje.

Cuesta de 2 a 9 movimientos más que una salida directa, y nadie queda atorado. ¿Se agrega la transición directa de «En revisión preliminar» a «Aprobado»? Es una línea del catálogo y obliga a volver a correr la auditoría. La propuso el ejecutor de la última ronda; la sesión no dejó recomendación del coordinador.

### 3. Qué hacer con los bloques de producción que hoy están en revisión preliminar

El catálogo nuevo ya no admite esos estatus en los bloques, solo en el observable ([[adr-0040]]). En producción hay bloques así: una IES usó «Parcialmente respondido» para todo. El comando `repair_preliminary_groups` (en `api/answer/management/commands/repair_preliminary_groups.py`) corre en simulación por defecto y con `--apply --user <id>` escribe. Lo que hace:

- **Regresa a «En llenado»** los bloques cuyo eje está del lado de la IES y no está cerrado, con un evento y su motivo, sin mover el eje y sin mandar correo.
- **No toca, y los lista**, los bloques cuyo eje está del lado de la revisora: llevarlos a captura dejaría a la revisora sin salida. El ejecutor sugirió como alternativa «Completado», que en la práctica es «esperando revisión».
- **No toca, y los lista**, los bloques cuyo eje está cerrado: no hay ronda que los reciba.

En una ronda de ajustes usa «En llenado» y no «En ajustes», por el mismo criterio que ya sigue «Completado». La decisión: qué hacer con los dos grupos que no toca, al ver la lista real de la simulación en producción.

### 4. Los dictámenes de un grupo resuelto dentro de una fase que después se revirtió

La regla que pediste: la IES ve los dictámenes de un grupo solo si ese grupo llegó alguna vez a «Resuelto por dictamen» ([[adr-0035]]). El caso:

1. La revisora inicia la dictaminación final de un eje y resuelve un grupo por dictamen.
2. Administración revierte la fase: el grupo regresa a su estatus anterior.
3. Leída al pie de la letra, el grupo sí llegó alguna vez a «Resuelto por dictamen», así que la IES ve sus dictámenes, aunque la reversión deshizo ese cierre.

Opciones: **(a)** la regla literal, que es lo construido; **(b)** que solo cuente si ningún evento administrativo posterior deshizo esa llegada. La sesión no dejó recomendación.

### 5. El candado de periodo para editar información base

Desde esta entrega, el servidor rechaza la edición de información base cuando no es turno de la IES o el grupo no es editable. Lo que sigue solo en la pantalla es el cierre por fecha: después de la fecha límite de información base, el servidor veta el envío del paquete, pero una petición directa que edite contenido pasaría si es turno de la IES. Opciones:

- **(a)** Dejarlo para [[task-55]], como está.
- **(b)** Agregar ahora el rechazo por periodo, decidir si las instituciones de prueba quedan exentas, y aplicar el mismo candado a los adjuntos (lo decidiste así el 9 de agosto). Con eso se cierra [[task-55]]; queda su pregunta a Rubén sobre si las revisoras corrigen después del cierre.

### 6. Cuatro contradicciones que encontró el auditor de congruencia

- **Un comando que escribe nombres de estatus dentro de `api/flow/`.** El HP dice que en `api/flow/` no se escribe ningún nombre de estatus, y `api/flow/management/commands/repair_sent_at.py` (reparación de una task ya cerrada) los escribe. Además la skill `deploy-api` lo cita como ejemplo a copiar. Opciones: moverlo a `api/survey/` o `api/example/` y corregir la cita; que la regla declare la excepción para comandos de reparación; o borrarlo y darle a `deploy-api` otro ejemplo (`repair_preliminary_groups` sigue el mismo patrón).
- **Comentarios de código que citan ids del grafo.** La regla global dice que los comentarios no llevan ids del grafo: un ADR apunta al código por su `affects`, no al revés. Esta sesión agregó unos 20 (`adr-0031` a `adr-0034` y otros) y había unos 37 previos. Los de esta sesión apuntan además a ADR que el cierre ya dio por superados ([[adr-0031]], [[adr-0033]], [[adr-0034]]); por ejemplo, `api/flow/seed.py` todavía dice «Fase extraordinaria por eje (adr-0031)». Opciones: quitar los de esta sesión, quitarlos de todo el repo, o dejarlos y declarar la excepción del proyecto.
- **Un componente decide por nombre de estatus.** La skill `flow` dice que la interfaz decide por el rol del estatus, nunca por su nombre, y `nuxt/app/components/dashboard/survey/GeneralGroupPanel.vue` tiene `VALIDATED_TRANSITIONS = ['gen_completed', 'gen_adjusted']`. Es anterior a la sesión. Opciones: una bandera de catálogo (o reusar las reglas de entrada), o que la regla admita la excepción.
- **El «no rojo» de Rubén no está escrito en el HP.** Solo existe como comentario en un componente. Y el estatus de buenas prácticas «No acreditada» (`bp_rejected`) sigue en rojo. Opciones: una línea en `nuxt/CLAUDE.md` con tu alcance («los colores de estatus y calificaciones, no la interfaz en general») y recolorear `bp_rejected`, que llega a producción con `seed_flow`; o la misma línea limitada al cuestionario, dejando fuera buenas prácticas.

### 7. La línea de depuración del panel genérico de edición

La prueba en navegador vio en el panel de sectores una línea «Acá estarán los campos de edición: {json}». Sale del panel genérico (`EditGeneric.vue`) cuando una colección no tiene editor propio. La skill `dashboard-collections` la declara intencional: es la señal de que una colección está mal conectada. El ejecutor no la quitó y creó un editor vacío, `nuxt/app/components/dashboard/indicator/sector/SectorEdit.vue`, para que sectores no caiga ahí. Opciones: dejarlo así, o quitar la línea del panel genérico y cambiar la skill.

### 8. Pruebas propuestas y no escritas, y lo que la prueba en navegador no alcanzó

La regla es que las pruebas se proponen y tú fijas la lista. En la sesión dijiste «Solo las indispensable, tú decide» (P46); esas ya están escritas. Las demás, para recortar o aceptar:

- **API:** que un guardado ordinario no agregue versión al historial y cada cambio de estatus agregue una, con quién y qué estatus; la forma del endpoint del historial y lo que la IES no ve; que la foto inicial (`snapshot_answer_history --apply`) sea idempotente; el comando `repair_preliminary_groups`; que la válvula de administración hacia «Aprobado» borre los dictámenes; que revertir la fase no mande correo cuando el eje vuelve a la revisora; las etiquetas de la línea de tiempo (el inicio de la fase no se marca como administrativo, la reversión sí); el número de consultas al leer un eje con dictámenes; la forma del error por filas duplicadas en las listas anidadas; en buenas prácticas, que un cambio real regrese la práctica a borrador y un guardado sin cambios no; en información base, que solo regrese el grupo que cambió; que la válvula no ofrezca «En dictaminación final»; que una revisora reciba 403 al escribir en un catálogo de administración.
- **Frontend:** una prueba Vitest de que el menú oculta las transiciones que las reglas esconden; pruebas Playwright de que un dictamen numérico se guarda al salir del campo, que marcar un sector manda la lista correcta, lo que ve la IES tras el cierre, «Sin respuesta» en solo lectura, y que iniciar la fase exige motivo.
- **Una regresión del punto 1**, cuando lo decidas.
- **No alcanzado en navegador:** el dictamen de «Cubierto por la planeación general» (solo existe en las preguntas sectoriales de los observables 1.4 y 1.9, y el eje probado no las tiene); el rechazo en el servidor de cambiar la pregunta inicial con el eje cerrado (la pantalla nunca manda esa petición).

Las e2e del cuestionario que esperan tu acuerdo desde septiembre están en [[task-166]].

### 9. El «No» mientras el observable espera su revisión preliminar

No estaba en la lista que el coordinador te presentó; lo devolvieron los dos últimos ejecutores. Lo construido: mientras un observable está «En revisión preliminar», la IES no puede contestar «No»; primero cancela la petición editando un bloque. El mensaje que ve:

> No puedes indicar que no cuentas con la medida mientras el observable espera su revisión preliminar. Primero cancela la solicitud modificando uno de sus bloques de preguntas.

El ejecutor lo había escrito con una segunda salida, «o retoma uno aprobado», y advirtió que no lleva al «No»: retomar un bloque aprobado cancela la petición, pero el «No» sigue rechazado, porque el bloque retomado cuenta como revisado. El coordinador quitó esa segunda salida por su cuenta, ya sin ti en la sesión, para que el texto nombre solo el camino que sí deja pasar el «No». Opciones: **(a)** dejarlo así; **(b)** dejar pasar el «No» antes de que la revisora haya visto el observable (quitarle al estatus la marca de «ya pasó por revisión»).

### 10. Microdecisiones de los ejecutores que no se te presentaron

Tomadas por convención y reportadas al coordinador; ninguna llegó a tu mensaje. Si alguna no te convence, se cambia:

- Revertir la dictaminación final solo se puede mientras el eje sigue en la fase, no después de cerrado.
- Cuando la IES cambia una respuesta dictaminada, se borra el dictamen de toda la fila, no campo por campo. Importa en instancias (dos conteos) y en la pregunta especial (total y dirigidos por mujeres).
- Los topes bloquean «Dictaminar» revisando todos los valores del grupo, incluidos los declarados sin dictamen que ya estuvieran por arriba del tope.

### 11. Doce patrones de código que quedaron en la limpieza general sin que los vieras

Pediste en la sesión que no se acumulara deuda sin contarte antes qué se iba a guardar: «al menos deberías contarme qué pensabas agregar allá, para validarlo antes de acumular». El coordinador te presentó entonces la lista completa y tú aceptaste dejar como tarea solo cinco reestructuras. Después, los ejecutores de las últimas rondas reportaron doce patrones más que no se atendieron, y el cierre los anotó en [[task-219]], en una sección aparte marcada «sin acuerdo de Ricardo». Nunca llegaron a un mensaje tuyo. No son deuda todavía: esperan que los veas y decidas, uno por uno, si se resuelven, se vuelven tarea propia o se descartan.

Una corrección a lo que se te dijo. El coordinador te escribió que la bandera de «ya pasó por revisión» que aprobaste (P48) quitaba los nombres de estatus escritos a mano que quedaban. Quitó los de las listas que dicen «eje cerrado» y «ya pasó por revisión», pero siguen escritos a mano otros: los estatus de envío del eje en el modelo del eje (`api/survey/models.py`), los de «resuelto por dictamen» y «aprobado» en las reglas del cuestionario (`api/answer/rulings.py` y `api/answer/flow_rules.py`), los de descartar y reabrir en buenas prácticas, y los de envío del paquete de información base. Ninguno está dentro del motor (`api/flow/`); todos están en el código de cada sección. Es el primer patrón de la lista de [[task-219]].

### 12. El catálogo de estatus de las pruebas del frontend no se actualiza solo

Pediste: «El catálogo para pruebas de frontend debería actualizarse automáticamente cada vez que se toca algo de las pruebas o de algún otro lado». Lo construido es un archivo generado desde el seed con un comando (`python manage.py dump_flow_catalog`, desde `api/`), más una prueba del backend que falla si el archivo quedó atrás del seed y dice qué comando correr. Nadie tiene que acordarse, porque la suite lo avisa, pero alguien tiene que correr el comando a mano. Opciones:

- **(a)** Dejarlo así: la prueba que falla es el aviso.
- **(b)** Que el commit lo regenere solo cuando cambia el seed (un paso más en el hook de pre-commit del repo).
- **(c)** Que las pruebas del frontend armen el catálogo desde el seed al correr, sin archivo guardado.

### 13. Los cuatro correos que le llegaron a una usuaria externa

La prueba en navegador mandó correos reales desde tu entorno local: dieciséis en total, a tres alias tuyos y a una dirección externa de una usuaria de la institución de prueba FP. A ella le llegaron cuatro, con los asuntos «Requiere ajustes», «En dictaminación final» y dos veces «Resuelto por dictamen». Ya no puede repetirse (el correo local va a consola). Lo que falta decidir: ¿le avisas que esos correos salieron de una prueba y puede ignorarlos, o lo dejas así?

### 14. El tono del texto de ayuda de «Resuelto por dictamen»

El texto que ve la IES en ese estatus habla en «ustedes» y en voz de la CIGU: «No se preocupen de que no se cerró: nosotras terminamos de resolverlo para que pueda publicarse la información. Si necesitan modificar un bloque…». Todos los demás textos del catálogo le hablan a la IES de «tú» («Si necesitas modificar un bloque…», «no necesitas hacer nada por ahora»). La frase sale casi literal de lo que dijo Rubén sobre el sentido del mensaje. Opciones:

- **(a)** Dejarlo así, con las palabras de Rubén.
- **(b)** Reescribirlo de «tú», con el mismo tono tranquilo, por ejemplo: «Resuelto por dictamen. No te preocupes por no haberlo cerrado: la revisión terminó de resolverlo para que pueda publicarse la información.»

## Pendiente de explicarte: la corrección de adr-0012

Pediste la explicación «después del cierre» (P22). Va en llano:

1. En información base, la IES llena una tabla de poblaciones: una fila por población, con «Sí», «No» y sus conteos.
2. Cuando la IES guarda, la pantalla manda todas las filas de población que tienen alguna respuesta; solo se queda fuera una fila que nadie ha tocado.
3. El documento de decisión del 11 de agosto ([[adr-0012]]) decía: una fila que ya está en la base y no viaja en el guardado se borra.
4. El código, desde el 12 de agosto, dice lo contrario: lo que no viaja se queda como estaba, así que nada se borra por quedarse fuera.
5. En la práctica la pantalla siempre manda todas las filas contestadas, así que ninguna IES vio nunca una diferencia. Lo único desactualizado era el texto del documento, y ya está corregido.

Confirmaste que la regla buena es la del código, «no se borra».

**También quedó sin explicarte P28**, a la que contestaste «No entendí bien». Preguntaba si, para cambiar la respuesta inicial de un observable con el eje ya cerrado, la IES tendría que pedir el reajuste desde cualquiera de sus bloques. Tu decisión de P41 la volvió innecesaria: con el eje cerrado, «Sin la medida» ya no se puede cambiar.

## Pasos del deploy

**Antes de migrar, en producción y en solo lectura:**

- Buscar respuestas duplicadas por grupo y pregunta: la migración agrega una restricción de unicidad y fallaría.
- Buscar conteos fuera de 0 a 32 767: los conteos pasan a `PositiveSmallIntegerField`. En la base local las dos consultas salieron limpias.
- Verificar que el `.env` de producción no ponga `DJANGO_DEBUG=True`: el envío real de correo depende de eso (`EMAIL_SEND_REAL` vale lo contrario de `DEBUG`).
- Comparar el catálogo de estatus de producción con el seed. `seed_flow` es obligatorio en este deploy, porque trae los estatus nuevos, y reescribe 35 estatus: pisa lo editado a mano en el admin, incluidas tus ediciones de esta semana a los hijos válidos de «Parcialmente respondido» y «Requiere ajustes», que el seed nuevo ya resuelve a su manera. Ver [[task-169]].

**Orden:**

1. Colapsar en un commit los nueve commits de la sesión y hacer push; decidir qué pasa con `mantenimiento-grafo`, que no está fusionada a `main` y cuyo último commit (`13920ec`, el diseño) tampoco tiene push.
2. API: `pip install -r requirements.txt` (entra `django-reversion`), `migrate`, `seed_flow`. Entre el código nuevo y `seed_flow`, la regla `nothing_ruled_in_axis` no se aplica, porque el catálogo viejo usa otro nombre: que esa ventana sea corta.
3. `repair_preliminary_groups` en simulación, decidir el punto 3 con la lista real, y después `--apply --user <id>`.
4. `snapshot_answer_history` en simulación y después `--apply`: es la primera foto de cada historial.
5. Netlify, después del API. Si el frontend sale antes, los eventos viejos no traen su tipo y el botón de guardar dice «Guardar y mantener» hasta que el catálogo traiga `on_save`.
6. Mandar el aviso a las IES (borrador abajo) y avisar a Rubén ([[task-165]]).

**Datos locales que cambió la prueba en navegador:** institución FP (76), eje 294 «Inclusión» cerrado por dictamen y grupo 2974 del eje 296 en «En revisión preliminar»; institución AUNIDOS, eje 246 iniciado y revertido, con sus eventos en la historia; UNIPRUEBA y AIES quedaron como estaban. El respaldo previo a todo está en `~/databases/onigies-local-2026-12-04-antes-dictaminacion.dump`.

## Borrador del aviso a las IES

**BORRADOR para que Ricardo lo revise; no se ha mandado.** Pediste un mensaje breve con lo que cambia para las IES. Falta decidir quién lo firma.

> **Asunto:** Cambios en la plataforma del ONIGIES: la opción «Parcialmente» y el cierre de la revisión
>
> Estimadas personas responsables de la captura:
>
> Les compartimos los cambios que ya están disponibles en el cuestionario principal.
>
> 1. **Nueva opción «Parcialmente».** Las preguntas de institucionalización tienen ahora tres opciones: Sí, Parcialmente y No. Úsenla cuando la medida existe pero no cumple por completo con lo que se pregunta. También está en la pregunta inicial de cada observable. El equipo de revisión valorará cada caso.
> 2. **«Parcialmente respondido» ahora se llama «En revisión preliminar», y «Parcialmente aprobado», «Preliminar aprobado».** El nombre anterior se confundía con la nueva opción «Parcialmente». Ahora se usa solo en el observable, para enviar a revisión uno que tiene unos bloques completos y otros pospuestos; la revisión lo atiende cuando el eje se envía. Si después modifican uno de sus bloques, la solicitud se cancela y el observable vuelve a «En llenado».
> 3. **Editar algo completado lo regresa a captura.** Si modifican un bloque que ya marcaron como completado, vuelve a «En llenado» y hay que marcarlo como completado otra vez.
> 4. **El reajuste se pide por bloque.** Con el eje ya cerrado, si necesitan corregir algo, soliciten el reajuste desde el bloque de preguntas que quieren modificar. Mientras el eje esté en ajustes, pueden retomar directamente un bloque aprobado.
> 5. **Dictaminación final.** Cuando una respuesta no queda cerrada en las rondas de revisión, el equipo de revisión termina de resolverla: fija el valor final donde haga falta y el eje queda «Resuelto por dictamen». Junto a lo que ustedes declararon verán la columna «Dictamen» con el valor final. No se preocupen de que no se cerró: nosotras terminamos de resolverlo para que pueda publicarse la información. Si necesitan una nueva revisión, pueden solicitarla desde el bloque.

Notas para Ricardo: la frase de calma es la de Rubén, con su «nosotras». No se incluyó que, con el eje cerrado, la respuesta «No» de la pregunta inicial ya no se puede cambiar ([[adr-0036]]); si quieres, va como punto 6.

## Criterios de aceptación

- [ ] Ricardo decidió el punto 1 (el «No» tras reabrir y posponer un bloque aprobado)
- [ ] Ricardo decidió el punto 2 (salida directa de «En revisión preliminar» a «Aprobado»)
- [ ] Ricardo decidió el punto 3 con la lista real de la simulación de `repair_preliminary_groups`
- [ ] Ricardo decidió el punto 4 (dictámenes tras una reversión)
- [ ] Ricardo decidió el punto 5 (candado de periodo de información base)
- [ ] Ricardo decidió los cuatro hallazgos del punto 6
- [ ] Ricardo decidió el punto 7 (línea de depuración del panel genérico)
- [ ] Ricardo fijó la lista de pruebas del punto 8 y las acordadas existen y pasan
- [ ] Ricardo decidió el punto 9 (el «No» con la revisión preliminar pendiente)
- [ ] Ricardo revisó las microdecisiones del punto 10
- [ ] Ricardo vio los doce patrones del punto 11 y decidió cada uno
- [ ] Ricardo decidió el punto 12 (catálogo de las pruebas del frontend)
- [ ] Ricardo decidió el punto 13 (aviso a la usuaria externa)
- [ ] Ricardo decidió el punto 14 (tono de «Resuelto por dictamen»)
- [ ] Ricardo recibió la explicación de la corrección de [[adr-0012]]
- [ ] Las dos consultas previas salieron limpias en producción y el `.env` de producción no pone `DJANGO_DEBUG=True`
- [ ] Los commits de la sesión están colapsados y con push, y se decidió qué pasa con `mantenimiento-grafo`
- [ ] El API está desplegado con `pip install`, `migrate`, `seed_flow`, `repair_preliminary_groups` y `snapshot_answer_history` aplicados
- [ ] Netlify está desplegado después del API
- [ ] Ricardo aprobó y mandó el aviso a las IES
- [ ] Rubén está avisade ([[task-165]])
