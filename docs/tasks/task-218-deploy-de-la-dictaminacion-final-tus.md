---
type: task
id: task-218
title: "Deploy de la dictaminación final: runbook sin preguntas abiertas, el aviso a las IES y el mensaje a Rubén"
state: closed
date: 2026-12-05
owner: ricardo
parent: "[[task-204]]"
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]", "[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]", "[[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]"]
related: ["[[task-165]]", "[[task-169]]", "[[task-186]]", "[[task-219]]", "[[task-220]]", "[[task-221]]", "[[adr-0001]]", "[[adr-0044]]", "[[adr-0045]]", "[[adr-0046]]", "[[adr-0047]]", "[[adr-0043]]"]
---

# Deploy de la dictaminación final: runbook sin preguntas abiertas, el aviso a las IES y el mensaje a Rubén

La dictaminación final del cuestionario principal ([[task-204]]) está implementada en la rama `dictaminacion-final` y no tiene push ni deploy. Nació el 5 de diciembre como la lista de lo que Ricardo tenía que decidir antes de desplegar ([[2026-12-04-sesion-implementacion-dictaminacion-final]]). El 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]) se decidió todo, y Ricardo dejó el deploy para la sesión siguiente: «el deploy no será en esta sesión, para que tenga el cierre bien antes del deploy, para que nada se nos escape». Y su instrucción para esa sesión: «Que la sesión de deploy sea muy agil, según yo ya no me tendría que preguntar nada».

**Estado al 8 de diciembre ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]):** desplegada. API y frontend en producción desde las 12:14 (hora de México), sin ninguna condición de paro, y un segundo deploy chico a las 15:21 (`f354bc7`) para que los comentarios de la reparación muestren el nombre de quien los firmó, y un tercero a las 16:38 (`e90d6c4`) que recorta lo que el catálogo de personas usuarias le entrega a una IES. **Cerrada el 8 de diciembre:** lo que quedaba abierto no era del deploy. Ricardo: «que la task-218 que es de deploy se quede abierta por una casilla que no propiamente del deploy, es una absoluta estupidez acumulativa». El aviso a las IES y la nota a UNAM, CIAD y UAZ pasaron a [[task-165]], y las bases locales con copia de producción y las capturas del smoke a [[task-219]]. Los borradores se quedan aquí, abajo.

**Cómo se usa:** la sesión de deploy ejecuta los pasos de abajo y regresa a Ricardo solo por una condición de paro escrita en el paso (una cifra que no coincide, una prueba roja, un error del servidor) o por la única pregunta que puede quedar, la de abajo. El procedimiento general del servidor y del build vive en la skill `deploy-api`; aquí va lo propio de este deploy.

**La única pregunta que puede quedar: la aprobación de los comandos que escriben datos.** La skill `deploy-api` (§Data-writing management commands) exige la aprobación de Ricardo de cada comando que escribe filas, con su inventario de escrituras. La reparación (`repair_preliminary_groups --apply --user 1`) la tiene explícita: P12 y P13, «Sí, a mi nombre y con mi usuario». La de `seed_flow` y `snapshot_answer_history --apply` no: con el inventario de abajo a la vista contestó «Espera» (P14). Se le preguntó en el mensaje de cierre del 7 de diciembre (P21). Si su respuesta no está anotada aquí, la sesión de deploy le hace esa sola pregunta antes del paso 10.

Respuesta de Ricardo a P21 (8 de diciembre, al contestar el mensaje de cierre): «P21. Sí apruebo». Con eso `seed_flow` y `snapshot_answer_history --apply` quedan aprobados con el inventario de abajo, y la sesión de deploy no tiene ninguna pregunta que hacerle.

## Lo decidido (una línea por punto, con su cita)

Horas de México, 7 de diciembre salvo que se diga otra cosa. «Primera» y «segunda ronda» distinguen las P# que el coordinador repitió ese día.

- **Commits:** push sin colapsar, como están. Ricardo, P1 de la primera ronda: «Opción 2», cuando se le dijo que eran 13 (contados sobre el `main` local). Contra `origin/production` son 16: esos 13 más tres commits de solo documentación del `main` local que nunca tuvieron push, `c43bfea` (10 de noviembre), `ef7579e` (23 de noviembre) y `ec0467b` (26 de noviembre). A esos 16 se suma el commit, o los commits, del cierre del 7 de diciembre. Los tres se le nombraron en el mensaje de cierre del 7 de diciembre.
- **El ícono de «No acreditada»** pasa de la cruz en círculo (`cancel`) a la palomita tachada (`unpublished`), contraparte de la palomita de «Recibida para dictamen». Ricardo, 8 de diciembre: «"No acreditada", otro ícono, de una vez» y «P24. Opción 1». Llega a producción con `seed_flow`.
- **La pregunta 1.12-5 no bloquea el deploy**; Ricardo le pasa la lista a Rubén con el mensaje de abajo. P2 de la primera ronda: «1».
- **Las migraciones borran los tres porcentajes sin pérdida.** Ricardo: «Ojo: no hay nada de datos en porcentajes».
- **Punto 1** (el «No» tras reabrir y posponer un bloque aprobado) y **punto 9** (el «No» con la revisión preliminar pendiente): el «No» pasa siempre con el eje abierto y en turno de la IES, con advertencia solo si había respuesta previa ([[adr-0047]]). P3 de la segunda ronda: «No es más fácil simplemente permitir siempre el "no" con una advertencia clara que si la IES acepta, pues ya es su problema?»; P7: «Correcto, pero algo más: la advertencia debe aparecer solo si el valor previo no era "null"»; P8: «De acuerdo».
- **Punto 2:** la revisora aprueba directo un observable en revisión preliminar con todo aprobado, y pedir la revisión preliminar exige un bloque pospuesto ([[adr-0046]]). P2 de la segunda ronda: «opción 1» y «sí».
- **Punto 3:** la reparación manda 95 bloques a «En llenado» (UNAM 91, CIAD 4) y 5 de UAZ a «Pospuesta», firmados con `--user 1` (`rickrebel`) y con los dos motivos aprobados ([[adr-0046]]). P4 de la segunda ronda: «Opción 1»; P12 y P13: «Sí, a mi nombre y con mi usuario».
- **Punto 4** (dictámenes tras una reversión) y las microdecisiones del **punto 10:** el dictamen vigente como criterio único, la IES nunca borra un dictamen, «Aprobar» y «Dictaminar» exigen el bloque completo y dentro de topes, y la reversión solo sobre ejes sin dictamen vigente al iniciar la fase ([[adr-0044]], [[adr-0045]]). P9: «Lo de hoy»; P10: «Sí»; P11: «De acuerdo»; P15: «1»; P18: «opción 1».
- **Punto 5** (candado por fecha de información base): fuera del deploy, en [[task-220]] con las dos fechas que pidió Ricardo (P17).
- **Punto 6:** `GeneralGroupPanel.vue` ya decide por el catálogo (`commitsContent`) y «No acreditada» ya es café (P5 de la segunda ronda: «Café»). Lo demás va a la sesión del HP después del deploy, [[task-221]]: «Todo lo del HP, después del deploy hacemos todos los ajustes que hagan falta».
- **Punto 7** (línea de depuración del panel genérico) y **punto 12** (catálogo de las pruebas del frontend): a [[task-221]].
- **Punto 8** (pruebas): «Tú decide por completo, te lo dejo a ti, pero cerramos eso». Están escritas las seis que fijó el coordinador y la regresión de cada regla posterior; el resto de la lista quedó descartado.
- **Punto 11** (doce patrones de código): siguen en [[task-219]], para la sesión del HP.
- **Punto 13** (los cuatro correos a la usuaria externa): P4 de la primera ronda: «No hace falta, déjalo así, cierra el tema».
- **Punto 14** (tono de «Resuelto por dictamen»): en «tú». P3 de la primera ronda: «Alinearlo al resto de mensajes, tú resuelve».
- **Las explicaciones debidas** (la corrección de [[adr-0012]] y P28 de la sesión de implementación) se le dieron en el primer mensaje del 7 de diciembre.
- **El comodín de administración hacia «En llenado»:** «la respuesta es no, descartado por completo».
- **El plan de deploy** no se le vuelve a presentar. P14: «Espera»; y su FB: «creo que no aporta mucho valor que me des el plan de deploy, no estoy seguro».

## Estado verificado el 7 de diciembre

- **Producción:** el clon del servidor está en `production` = `a0ea527`; su `.env` tiene `DJANGO_DEBUG=False` y no define `CORS_ALLOWED_ORIGINS` ni `EMAIL_SEND_REAL` (grep del coordinador a las 15:28). Con eso el correo real queda encendido (`EMAIL_SEND_REAL` vale lo contrario de `DEBUG`) y CORS toma los dos hosts del código.
- **Rama:** `dictaminacion-final` va 13 commits por delante del `main` local y 16 por delante de `origin/production` (los 13 más `c43bfea`, `ef7579e` y `ec0467b`, que están en el `main` local sin push), y 0 por detrás; `main` y `production` avanzan por fast-forward ([[adr-0001]]). `mantenimiento-grafo` ya está contenida y entra completa.
- **Dump del 7 de diciembre:** `~/databases/onigies-prod-2026-12-07-antes-dictaminacion.dump`, con copia en el servidor en `api/_backups/`. No sirve de respaldo del deploy: se toma uno nuevo. <!-- nopath: ruta del servidor -->
- **Bases locales de ensayo:** `onigies_prod_20261207` (producción tal cual), `onigies_prod_20261207_migrated` (migrada y sembrada, sin reparar) y `onigies_prod_20261207_ensayo2` (ensayo completo con una versión intermedia del código).
- **Ensayo del 7 de diciembre** sobre la copia de producción, con código intermedio (las cifras de datos no dependen de los cambios posteriores): 10 migraciones aplicadas (8 del proyecto y 2 de `reversion`); `makemigrations --check` limpio; `seed_flow` «creados: 2, actualizados: 33», sin mover el estatus de ningún objeto; reparación 95 → «En llenado» y 5 → «Pospuesta»; bloques por estatus antes y después: `cp_partial` 100 → 0, `cp_filling` 243 → 338, `cp_postponed` 13 → 18; eventos 11 542 → 11 642; foto inicial del historial, 5 404 revisiones y 10 888 versiones; segunda corrida de reparación y de foto, sin cambios. Con el código final, la simulación de la reparación sobre `onigies_prod_20261207_migrated` dio 95 / 5 / 0.
- **Suites con el código final:** 320 pruebas de API (322 antes del recorte de P22), 56 unitarias y 44 de Playwright en verde; build de Netlify emulado, bien. Auditoría del seed, corrida 6, en cero.
- **No verificado:** la reversión bloqueada de la dictaminación final solo está probada con el backend simulado, no en navegador contra el API real; y el coordinador no leyó el diff del 7 de diciembre línea por línea (lo revisó el crítico del cierre).

## Inventario de escrituras

Leído del código por el coordinador el 7 de diciembre (mensaje «Inventario de escrituras del deploy» de la sesión) y confirmado por el auditor de congruencia para la reparación. La regla de la skill `deploy-api` pide releerlo del código antes de aplicar: si el código cambió desde el commit del cierre, se relee.

- **Migraciones (8 del proyecto y 2 de `reversion`).** Borran las tres columnas de porcentaje (sin datos), `ObservableResponse.value` (se copia antes a `init_answer`) y la bandera `Status.auto_on_first_save`; agregan la unicidad por grupo y pregunta en las respuestas, pasan los conteos a `PositiveSmallIntegerField`, hacen obligatorio el estatus en buenas prácticas e información base, y agregan campos del catálogo de estatus, del periodo y de las opciones («Parcialmente»).
- **`seed_flow`.** Reescribe el catálogo de estatus: 33 actualizados y 2 creados («En dictaminación final» y «Resuelto por dictamen»), con sus transiciones, reglas de hijos y reglas de entrada. No mueve el estatus de ningún objeto. En el cuestionario pisa las ediciones a mano de Ricardo de la semana del 30 de noviembre a los hijos válidos de «Parcialmente respondido» y «Requiere ajustes» ([[task-169]]), que el catálogo nuevo sustituye; trae también el gris de «Por iniciar». En buenas prácticas e información base cambian textos de ayuda de 7 estatus, el color de «No acreditada» y la regla de que el paquete de buenas prácticas no se envía sin una práctica activa.
- **`repair_preliminary_groups --apply --user 1`.** Escribe el estatus de los bloques (`cp_filling` con el eje del lado de la IES; `cp_postponed` con el eje en turno de la revisora y el observable en un estatus de la IES), el `on_save` del observable cuando corresponde (0 en el ensayo) y un `FlowEvent` de dominio por cambio, firmado por la cuenta 1 con el motivo como comentario. No manda correos ni mueve ejes.
- **`snapshot_answer_history --apply`.** Escribe solo en las tablas nuevas de `reversion` (revisiones y versiones). Una segunda corrida no agrega nada.

## Pasos

### A. Al abrir la sesión, en local

1. **Rama y suites.** El árbol limpio en el commit de cierre del 7 de diciembre (o posterior). `pytest` en `api/`, `pnpm run test:unit` y `pnpm run test:e2e` en `nuxt/`, y la emulación del build de Netlify (skill `deploy-api`). Paro: cualquier rojo.
2. **Revisión de migraciones**, de la skill `deploy-api`: `git diff --stat a0ea527..main -- '*/models.py' '*/migrations/*'` sin `models.py` huérfanos ni migraciones existentes modificadas (el 7 de diciembre: 8 archivos nuevos, ninguna modificada).
3. **Dump nuevo de producción**, en solo lectura, a `api/_backups/` del servidor y copia a `~/databases/onigies-prod-<fecha>-antes-dictaminacion.dump`. Es el punto de regreso: las migraciones borran columnas. <!-- nopath: ruta del servidor -->
4. **Ensayo completo con el código final** sobre ese dump restaurado en una base local nueva: `migrate`, `makemigrations --check --dry-run`, `seed_flow`, `repair_preliminary_groups` en simulación y luego `--apply --user 1`, `snapshot_answer_history` en simulación y luego `--apply`, y una segunda corrida de los dos comandos. Antes y después, los conteos por estatus de los bloques del cuestionario (`GroupResponse` agrupado por `status_id`) y el total de eventos. Las cifras esperadas son las del 7 de diciembre (arriba); si alguien movió datos desde entonces, las del ensayo nuevo pasan a ser las esperadas en producción. Paro: un error, bloques «no tocados» distintos de 0, o una segunda corrida que cambie algo.

### B. Push

5. Anotar el id del build publicado (`curl -s https://onigies.netlify.app/_nuxt/builds/latest.json`).
6. `main` avanza por fast-forward a `dictaminacion-final` y se hace push de `main` y de `production` (16 commits por delante de `origin/production`, los 13 de la rama más `c43bfea`, `ef7579e` y `ec0467b` del `main` local, más el commit o los commits del cierre). El push a `production` dispara el build de Netlify (2 a 3 minutos): el paso C va en seguida, en una sola secuencia, para que la ventana de frontend nuevo con API viejo dure un par de minutos.

### C. Servidor (runbook de la skill `deploy-api`)

7. Árbol limpio; `git pull origin production`; `venv/bin/pip install -r requirements.txt` (entra `django-reversion`).
8. Conteos previos en producción, los mismos del ensayo.
9. `migrate` y `makemigrations --check --dry-run` («No changes detected»). Paro si no.
10. `seed_flow`, sin pausa después de las migraciones (la aprobación de P21 ya tiene que estar anotada arriba, junto a «Cómo se usa»): hasta sembrar no existen la regla `nothing_ruled_in_axis` (el catálogo viejo usa otro nombre), la regla `has_postponed_group` ni la arista de «En revisión preliminar» a «Aprobado».
11. `repair_preliminary_groups` en simulación; si da lo esperado, `--apply --user 1`. Paro si las cifras no coinciden con las del ensayo.
12. `snapshot_answer_history` en simulación y después `--apply`.
13. Conteos posteriores contra los esperados; recargar con HUP o `sudo supervisorctl restart apionigies` (nunca `all`).

### D. Smoke

14. La tabla de la skill `deploy-api` completa, y el id del build nuevo en `onigies.netlify.app` y en `onigies.unam.mx`.
15. Los flujos tocados, en producción: como revisora, un eje abre y el menú muestra «Aprobar» y «Dictaminar» bloqueados con su motivo cuando falta algo; como IES de prueba («De prueba»), el «No» de la pregunta inicial pide confirmación cuando ya había respuesta; los bloques de UNAM 2025 aparecen «En llenado» y editables (lectura desde `manage.py shell`, sin tocar nada); `tail` del log de errores sin trazas nuevas.
16. Si algo falla: se corrige hacia adelante, o `git checkout a0ea527` más HUP y restaurar el dump del paso 3 (las migraciones borran columnas, así que volver atrás exige el dump).

### E. Después del deploy

17. Ricardo manda el aviso a las IES, la nota a UNAM, CIAD y UAZ, y el mensaje a Rubén (borradores abajo). Se marcan las líneas de [[task-165]] y el criterio de producción de [[task-204]]; la casilla del gris de «Por iniciar» de [[task-169]] queda cumplida con `seed_flow`.

## Fuera del deploy, abierto en su tarea

- La rama `mantenimiento-grafo`: el coordinador preguntó si se borra, local y remota, una vez en `main`, y Ricardo no contestó ([[task-186]]). No se borra en el deploy.
- La corrección de la 1.12-5 por Rubén ([[task-165]]).
- Las sondas `api/.claude/probe_migrations_dictamen.py` (rota desde antes del 7 de diciembre por un dato de prueba desactualizado) y `api/.claude/smoke_cp_capture.py` (afirma un bloqueo del «No» que ya no existe): [[task-219]].
- Los ajustes del HP: [[task-221]]. Las dos fechas de información base: [[task-220]].
- El recorte de las pruebas que se agregaron el 7 de diciembre sin habérselas propuesto (pasadas 2 a 4 del ejecutor): se le preguntó en el mensaje de cierre del 7 de diciembre (P22) y eligió «Opción 1»: se borraron `CommitsContentTests`, `test_no_passes_over_an_approved_block` y la mitad repetida (eje enviado) de la prueba del «No» con el eje cerrado; el resto se queda. Resuelto.

**Datos locales que cambió la prueba en navegador del 4 de diciembre:** institución FP (76), eje 294 «Inclusión» cerrado por dictamen y grupo 2974 del eje 296 en «En revisión preliminar»; institución AUNIDOS, eje 246 iniciado y revertido. El respaldo previo está en `~/databases/onigies-local-2026-12-04-antes-dictaminacion.dump`.

## Borrador del aviso a las IES

**BORRADOR; lo manda Ricardo y él decide quién lo firma.** Va a todas las IES; lo de los bloques reparados va en la nota aparte de abajo, porque solo toca a tres instituciones.

> **Asunto:** Cambios en la plataforma del ONIGIES: la opción «Parcialmente», la revisión preliminar y el cierre de la revisión
>
> Estimadas personas responsables de la captura:
>
> Les compartimos los cambios que ya están disponibles en el cuestionario principal.
>
> 1. **Nueva opción «Parcialmente».** Las preguntas de institucionalización tienen ahora tres opciones: Sí, Parcialmente y No. Úsenla cuando la medida existe pero no cumple por completo con lo que se pregunta. También está en la pregunta inicial de cada observable. El equipo de revisión valorará cada caso.
> 2. **«Parcialmente respondido» ahora se llama «En revisión preliminar», y «Parcialmente aprobado», «Preliminar aprobado».** Se usa solo en el observable, cuando tiene bloques completados y al menos uno pospuesto: la revisión aprueba lo completo cuando el eje se envía, y lo pospuesto lo terminan ustedes después. Si antes de enviar el eje modifican uno de sus bloques, la solicitud se cancela y el observable vuelve a «En llenado». Para avisar que un bloque está terminado, márquenlo como «Completado».
> 3. **Editar algo completado lo regresa a captura.** Si modifican un bloque que ya marcaron como completado, vuelve a «En llenado» y hay que marcarlo como completado otra vez.
> 4. **La respuesta «No» en la pregunta inicial.** Mientras el eje esté abierto y en su turno, pueden cambiar a «No» aunque haya bloques ya revisados; la plataforma les pedirá confirmar. Sus respuestas se conservan pero dejan de contar, y si después vuelven a «Sí», los bloques regresan a «En llenado» y la revisión tendrá que aprobarlos de nuevo. Con el eje enviado o cerrado, la respuesta inicial ya no se puede cambiar.
> 5. **El reajuste se pide por bloque.** Con el eje ya cerrado, si necesitan corregir algo, soliciten el reajuste desde el bloque de preguntas que quieren modificar. Mientras el eje esté en ajustes, pueden retomar directamente un bloque aprobado.
> 6. **Dictaminación final.** Cuando una respuesta no queda cerrada en las rondas de revisión, el equipo de revisión termina de resolverla: fija el valor final donde haga falta y el bloque queda «Resuelto por dictamen». Junto a lo que ustedes declararon verán la columna «Dictamen» con el valor final. No se preocupen de que no se cerró: nosotras terminamos de resolverlo para que pueda publicarse la información. Si necesitan una nueva revisión, pueden solicitarla desde el bloque; la revisión decide si mantiene el dictamen, acepta lo que ustedes declararon o vuelve a dictaminar.

**8 de diciembre:** Ricardo le mandó a Rubén este borrador sin el punto 4: «Borrador envíado a Rubén sin El punto 4 (no lo vi necesario)». Sobre el punto 5 preguntó si podía agregar «aunque su status se pasará a 'en llenado'»; el coordinador contestó, por `api/flow/seed.py`, que el bloque pasa a «En ajustes», y propuso: «Mientras el eje esté en ajustes, pueden retomar directamente un bloque aprobado: pasará a «En ajustes» y, cuando lo terminen, la revisión tendrá que aprobarlo de nuevo.» No consta qué texto quedó ni si ya llegó a las IES.

Notas para Ricardo: quién firma el aviso y en qué voz va lo decides tú al mandarlo. La frase de calma del punto 6 es la de Rubén, con su «nosotras», y solo funciona si firma la CIGU; si firmas tú, esa frase cambia. El texto de ayuda de la plataforma ya va en «tú» (P3 de la primera ronda), y aquí el aviso les habla de «ustedes». El punto 4 resume la advertencia que aprobaste (P8).

## Borrador de la nota aparte a UNAM, CIAD y UAZ

**BORRADOR; la manda Ricardo, a cada una con su variante.** Los motivos que la reparación deja en la línea de tiempo de cada bloque dicen lo mismo. **8 de diciembre:** los 100 comentarios ya están en producción, firmados por `rickrebel`, y desde el segundo deploy muestran su autor. Ricardo preguntó «La nota a UNAM, CIAD y UAZ, no eran comentarios a mi nombre que debían estar ya en producción?»; se le contestó que la nota es un correo opcional que dice lo mismo, y no dijo si la manda.

> **Asunto:** Sus bloques en «Parcialmente respondido» ya se pueden trabajar
>
> Estimadas personas responsables de la captura:
>
> Con el cambio de hoy, «Parcialmente respondido» dejó de usarse en los bloques de preguntas: ahora solo existe en el observable, con el nombre «En revisión preliminar». Los bloques de su institución que estaban en ese estatus ya se movieron:
>
> - **UNAM y CIAD:** regresaron a «En llenado». Ya pueden editarlos; cuando un bloque esté terminado, márquenlo como «Completado», marquen el observable y envíen el eje a revisión.
> - **UAZ:** pasaron a «Pospuesta», porque su eje está con el equipo de revisión. Los retoman cuando el eje les regrese.
>
> En la línea de tiempo de cada bloque verán el motivo del cambio. Sus respuestas no se modificaron.

## Borrador del mensaje a Rubén

**BORRADOR; lo manda Ricardo.** Rubén es persona no binaria: las palabras con género en «-e». **8 de diciembre:** no se mandó. Ricardo: «El mensaje a Rubén no se lo envié, solo le avisé en whatsapp de los primeros 8 puntos». Los dos cambios para las revisoras y las correcciones de texto del instrumento siguen pendientes en [[task-165]].

> Hola, Rubén:
>
> Ya está en producción la dictaminación final del cuestionario principal, con «Parcialmente» en todas las preguntas de institucionalización. Las revisoras ya pueden empezar: la primera ronda es pedir ajustes, y la dictaminación final queda para cerrar lo que no se resuelva en las rondas.
>
> Después de que validaste el diseño el 4 de diciembre decidí algunas cosas más, para que nada quede atorado y para que el dictamen siempre mande:
>
> 1. **Mientras un bloque conserve su dictamen, nada regresa a la IES.** Si la IES pide una nueva revisión de un bloque dictaminado, la revisora tiene tres respuestas: mantener el cierre, aprobar lo que la IES declaró (el dictamen de ese bloque se descarta) o volver a iniciar la dictaminación final y corregir ella. Cuando la revisora aprueba el último bloque con dictamen de un eje, ese eje se comporta como cualquier eje aprobado.
> 2. **La IES nunca borra un dictamen.** Solo la revisora lo cambia o lo descarta al aprobar.
> 3. **«Aprobar» y «Dictaminar» exigen el bloque completo**, con un valor en cada pregunta (declarado o dictaminado) y sin rebasar los topes; si falta algo, la revisora lo ve antes de intentarlo, con el motivo.
> 4. **Revertir una dictaminación final** (solo desde administración) sirve para deshacer una iniciada por error sobre un eje que nunca se cerró por dictamen. Si ya había un cierre por dictamen, la fase se termina desde ella misma, con «Dictaminar» o «Aprobar».
> 5. **La revisión preliminar vive solo en el observable** y exige al menos un bloque pospuesto; si todo queda aprobado, la revisora aprueba el observable directo. Editar algo completado lo regresa a captura.
> 6. **El «No» de la pregunta inicial** se puede marcar mientras el eje esté abierto y en turno de la IES, con una advertencia clara; con el eje enviado o cerrado ya no cambia, y el reajuste se pide por bloque.
> 7. **Lo que se publica:** el valor dictaminado, y un eje no se publica hasta que todos sus grupos cierren. Quiero confirmar que estás de acuerdo.
> 8. **Ningún estatus en rojo**, como pediste: «No acreditada» de buenas prácticas pasó a café.
>
> Dos cambios que afectan a las revisoras:
>
> - **Ya no editan fechas límite ni la apertura del cuestionario.** El catálogo de periodos y el interruptor de apertura del cuestionario quedaron solo para administración (tu cuenta y la mía).
> - **Tres instituciones tenían bloques atorados** en «Parcialmente respondido», que la plataforma ya no usa en los bloques: UNAM (91 bloques) y CIAD (4) regresaron a «En llenado» y ya pueden trabajarlos; UAZ (5) pasaron a «Pospuesta» porque su eje está en revisión, y los retoma cuando se lo devuelvan. Les mando una nota aparte.
>
> Por último, unas correcciones de texto del instrumento que puedes hacer desde el dashboard; la más importante es la 1.12-5, que dice «Existen asignaturas que parcialmente incorporan… (al menos en un 50%)» y ahora se verá junto a la opción «Parcialmente»:
>
> - **Duplicados:** 4.13-7 y 4.14-3 son idénticas; 1.2-6 y 1.3-5 son idénticas; 1.2-4 y 1.3-4 son casi idénticas, y la segunda escribe «Explícita» donde va el verbo «Explicita».
> - **Preguntas que piden más que Sí o No:** 2.5-9 («Otra (mencione cuál o cuáles)»); 1.16-1 y 1.16-2 piden especificar; 1.10-5 es condicional («Los recursos etiquetados (si existen)…»); 3.2-6 remite a otras («(de entre los anteriores)»).
> - **Erratas:** «Análisis específico la normatividad», «subrrepresentada», «personas pertenecientes las poblaciones», «Se tratan de», «Las credenciales… usa», «cuál es alcance», «atención a las violencia de violencias» (dos veces), «atendidas» frente a «atendidos» en sus hermanas, «durante proceso»; en el observable 1.16 la pregunta principal dice «tales los mecanismos», y en el 2.1 el subtítulo está vacío.
>
> Saludos,
> Ricardo

Notas para Ricardo: la lista sale de la clasificación de diciembre ([[task-213]], sección «Cierre», donde están los ids de base de cada errata). Lo que Rubén conteste se registra en [[task-165]].

## Criterios de aceptación

- [x] Ricardo decidió el punto 1 — sin candado; el «No» pasa con advertencia ([[adr-0047]])
- [x] Ricardo decidió el punto 2 — salida directa a «Aprobado» y bloque pospuesto obligatorio ([[adr-0046]])
- [x] Ricardo decidió el punto 3 — UAZ a «Pospuesta», motivos y cuenta aprobados ([[adr-0046]])
- [x] Ricardo decidió el punto 4 — dictamen vigente ([[adr-0044]])
- [x] Ricardo decidió el punto 5 — a [[task-220]], con dos fechas
- ~~Ricardo decidió los cuatro hallazgos del punto 6~~ — dos se resolvieron el 7 de diciembre (`GeneralGroupPanel.vue` decide por el catálogo y «No acreditada» es café); el comando `repair_sent_at.py`, los ids del grafo en comentarios y la línea del «no rojo» se mudan a [[task-221]]
- ~~Ricardo decidió el punto 7 (línea de depuración del panel genérico)~~ — se muda a [[task-221]]
- [x] Ricardo fijó la lista de pruebas del punto 8 y las acordadas existen y pasan — delegó la lista al coordinador; 320 de API en verde tras el recorte de P22
- [x] Ricardo decidió el punto 9 — absorbido por [[adr-0047]]
- [x] Ricardo revisó las microdecisiones del punto 10
- ~~Ricardo vio los doce patrones del punto 11 y decidió cada uno~~ — siguen en [[task-219]], para la sesión del HP ([[task-221]])
- ~~Ricardo decidió el punto 12 (catálogo de las pruebas del frontend)~~ — se muda a [[task-221]]
- [x] Ricardo decidió el punto 13 — «déjalo así»
- [x] Ricardo decidió el punto 14 — en «tú»
- [x] Ricardo recibió la explicación de la corrección de [[adr-0012]] — 7 de diciembre
- [x] Suites, revisión de migraciones y ensayo completo con el código final sobre un dump nuevo, con las cifras esperadas — 8 de diciembre: 320 de API, 56 unitarias y 44 de Playwright en verde, build de Netlify emulado; dump `~/databases/onigies-prod-2026-12-08-antes-dictaminacion.dump`; ensayo en `onigies_prod_20261208_ensayo` sin condición de paro. Los datos se habían movido desde el 7 de diciembre: `cp_filling` 234 → 329, eventos 11 571 → 11 671, 5 411 revisiones y 10 909 versiones; lo demás, igual
- [x] `main` y `production` con push por fast-forward, sin colapsar los commits: 16 por delante de `origin/production` (13 de la rama, más `c43bfea`, `ef7579e` y `ec0467b`) más los del cierre — 8 de diciembre: 17 commits, `a0ea527..bd8d37e`
- [x] API desplegado: `pip install`, `migrate`, `seed_flow`, `repair_preliminary_groups --apply --user 1` y `snapshot_answer_history --apply`, con los conteos antes y después iguales a los esperados — 8 de diciembre: conteos previos y posteriores idénticos a los del ensayo del mismo día (reparación 95 / 5 / 0 no tocados); `apionigies` reiniciado
- [x] Netlify publicado (id del build nuevo en los dos hosts) y smoke completo — 8 de diciembre: build `3369e7ff` en `onigies.netlify.app` y en `onigies.unam.mx` (antes `9d01ac92`); smoke sin navegador en verde (catálogos y raíz del API 200, descarga anónima de adjunto 404, URL firmada de S3 200, log sin trazas nuevas, UNAM 2025 con 91 bloques en «En llenado», «No acreditada» con `unpublished` café). En navegador, con la cuenta de administración de Ricardo y en solo lectura: los ejes abren, «Aprobar» y «Solicitar ajustes» aparecen bloqueados con su motivo, los bloques reparados de UNAM, CIAD y UAZ muestran el motivo en su línea de tiempo y no hubo respuestas 4xx ni 5xx. Sin verificar: «Dictaminar» (ningún eje está en dictaminación final) y la confirmación del «No» (exige una cuenta de IES «De prueba»; con cuenta de revisión la pregunta inicial es de solo lectura); que los bloques de UNAM 2025 sean «editables» (solo se contaron desde el shell); `/respuestas` como IES; un paquete de buenas prácticas; una IES «De prueba» con el mensaje de la compuerta. Hallazgo: el evento de la reparación está firmado por `rickrebel` en la base, pero la línea de tiempo lo muestra como «Revisora», porque el catálogo de personas usuarias solo trae revisoras y personas de IES. Ricardo dio por no necesaria la verificación del «No» (P4: «Déjalo así. No es necesario»); «Dictaminar» no se puede verificar hasta que un eje entre a la fase. El hallazgo se corrigió con el segundo deploy (`674431c`, catálogo con las cuentas de administración, y `f354bc7`), build `048dd28d` en `onigies.unam.mx`
- ~~Ricardo mandó el aviso a las IES y la nota a UNAM, CIAD y UAZ~~ — no es del deploy: se muda a [[task-165]], sección «Revisión de ejes» (8 de diciembre)
- [x] Rubén está avisade ([[task-165]]) — 8 de diciembre: le llegaron por WhatsApp los ocho puntos numerados del mensaje y el borrador del aviso a las IES sin su punto 4, y sabe que ya está en producción (Ricardo, P16 del mensaje de cierre: «Sí sabe»); lo que no le llegó (los dos cambios para las revisoras y las correcciones de texto) sigue en [[task-165]]
- ~~Ricardo decidió qué se hace con las cinco bases locales con copia de producción, las capturas del smoke y las capturas de Playwright del 8 de diciembre~~ — las de Playwright se borraron (P15: «Sí»), incluida la que guardaba la contraseña; las bases y las capturas del smoke no son del deploy: se mudan a [[task-219]] (8 de diciembre)
