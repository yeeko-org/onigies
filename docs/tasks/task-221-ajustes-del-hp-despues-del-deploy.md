---
type: task
id: task-221
title: "Ajustes del HP después del deploy de la dictaminación final: hallazgos del auditor, contradicciones pendientes y lo que evite las confusiones del flujo"
state: closed
date: 2026-12-07
owner: ricardo
source: ["[[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]", "[[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]"]
related: ["[[task-218]]", "[[task-219]]", "[[task-167]]"]
---

# Ajustes del HP después del deploy de la dictaminación final: hallazgos del auditor, contradicciones pendientes y lo que evite las confusiones del flujo

Sesión del harness del proyecto que va **después** del deploy de [[task-218]]. Ricardo, en la sesión del 7 de diciembre ([[2026-12-07-sesion-cierre-del-flujo-antes-del-deploy]]), 15:28, hora de México: «Todo lo del HP, después del deploy hacemos todos los ajustes que hagan falta». Y a las 17:48:

> Al final, cuando modifiquemos el HP, deberíamos hacer las modificaciones necesarias para que no existan de nuevo esas confusiones.

Las correcciones de hecho de las skills `flow`, `cp-questionnaire` y `deploy-api` y de `api/TESTING.md` ya se hicieron en esa sesión (P19: «Sí ahora por un fork con brief mínimo», más lo que aplicó el auditor de congruencia). Lo de aquí son cambios de regla: cada uno se describe en el mensaje y aterriza con el ok de Ricardo.

## 1. «Esas confusiones»

La frase de arriba llegó en el mismo mensaje que la idea de «En llenado» como comodín para «desatorar varios de estos embrollos» y que la duda sobre si un grupo aprobado es editable. Admite dos lecturas, y la sesión no la aclaró:

- **(a)** Las confusiones del flujo para quien lo usa: UNAM usó «Parcialmente respondido» como «Completado» y quedó atorada, y las reglas de «ya pasó por revisión», revisión preliminar y dictámenes eran difíciles de seguir.
- **(b)** Las confusiones del coordinador al explicarle el flujo a Ricardo: la explicación del punto 2 que él no entendió («Me confundes! Seguro que así está la cosa?»), afirmada sin verificar en el código, y las skills que describían reglas que ya no existían.

Preguntarle cuál era antes de proponer nada.

## 2. Lo que quedó del punto 6 de [[task-218]] (contradicciones del auditor de la sesión de implementación)

- **Un comando que escribe nombres de estatus dentro de `api/flow/`.** ~~`api/flow/management/commands/repair_sent_at.py`~~ escribe `bp_sent`, `gen_sent` y otros, contra la regla de `api/flow/` sin nombres de estatus, y la skill `deploy-api` lo cita como patrón a copiar. Opciones: moverlo a `api/survey/` o `api/example/` y corregir la cita; declarar la excepción para comandos de reparación; o borrarlo y citar en su lugar `repair_preliminary_groups`, que vive en `answer/` y sigue el mismo patrón.
- **Comentarios de código con ids del grafo**, contra la regla global. Persisten los previos (`api/flow/services.py` con adr-0023, `api/flow/permissions.py` con adr-0032) y la sesión del 7 de diciembre agregó más (`api/ies/tests.py` con adr-0043; `api/answer/test_flow_dead_ends.py` y `api/TESTING.md` con «task-218 punto 4»). Opciones: quitar los nuevos, quitarlos todos, o declarar la excepción del proyecto.
- **El «no rojo» de Rubén no está escrito en el HP**: solo vive en un comentario de `nuxt/app/components/dashboard/answer/capture/CpRulingSelect.vue`. El recoloreo ya está hecho («No acreditada» en café, el 7 de diciembre), así que el seed no tiene estatus rojos; falta la línea en `nuxt/CLAUDE.md` con el alcance que dio Ricardo («los colores de estatus y calificaciones, no la interfaz en general»). De paso, `nuxt/app/components/dashboard/flow/FlowTransitionDialogs.vue` dice «terminales rojos/cafés» en un comentario desactualizado.

## 3. Hallazgos del auditor de congruencia del 7 de diciembre, reservados para esta sesión

- **La regla del gancho de completitud está escrita tres veces** (`commits_content` o `clears_rulings`): en la skill `cp-questionnaire` y en las referencias `cp.md` y `permissions.md` de la skill `flow`. Coinciden hoy y se desviarían. Lo mismo el alcance de `is_admin`, en la skill `flow` y en `nuxt/CLAUDE.md`. Propuesta del auditor: `permissions.md` como casa y las otras dos apuntando a ella.
- **«Four doors write a status»** de la skill `flow` no nombra los comandos de reparación, que llaman a `record_status` directo (`repair_preliminary_groups`, `repair_sent_at`).
- **`nuxt/CLAUDE.md` presenta `nuxt/app/components/dashboard/common/dialog/DialogDelete.vue` como el diálogo de confirmación reutilizable**, y existe `nuxt/app/components/dashboard/common/dialog/ConfirmActionDialog.vue`, usado en siete archivos (entre ellos la confirmación del «No» del 7 de diciembre), sin mencionar. Choca con su propia línea de reusar antes de construir.
- **Un docstring de código que dice de más:** `Status.commits_content` en `api/flow/models.py` se describe como «la compuerta de contenido completo de cada sección», y solo la usan cuestionario e información base (buenas prácticas valida con su regla de entrada `practice_complete`). La skill ya se corrigió, y el coordinador corrigió el docstring el 7 de diciembre: hoy dice «de cp y gen». Hecho.
- ~~**`cp.md` de la skill `flow` ronda los 12 000 caracteres**, el umbral de alerta de `create-skill`.~~ — medido el 8 de diciembre: 11 568 caracteres tras mover la regla de completitud a `permissions.md` (antes, 11 821); por debajo del umbral

## 4. Otros puntos de [[task-218]] que no se trataron

- **Punto 12, el catálogo de estatus de las pruebas del frontend.** Hoy se genera con `python manage.py dump_flow_catalog` (desde `api/`) y una prueba del backend falla si quedó atrás del seed. Ricardo había pedido (sesión de implementación): «El catálogo para pruebas de frontend debería actualizarse automáticamente cada vez que se toca algo de las pruebas o de algún otro lado». Opciones: (a) dejarlo así, la prueba que falla es el aviso; (b) que el hook de pre-commit lo regenere cuando cambia el seed; (c) que las pruebas del frontend lo armen desde el seed al correr.
- **Punto 7, la línea de depuración del panel genérico** («Acá estarán los campos de edición: {json}» en `nuxt/app/components/dashboard/common/generic/EditGeneric.vue`, declarada intencional por la skill `dashboard-collections`; el ejecutor creó `nuxt/app/components/dashboard/indicator/sector/SectorEdit.vue` vacío para que sectores no caiga ahí). El coordinador lo agrupó con los asuntos del HP al proponer qué dejar para después, y Ricardo contestó «Todo lo del HP, después del deploy»; no es seguro que lo contara como HP. Opciones: dejarlo así, o quitar la línea y cambiar la skill.
- **La presentación del plan de deploy.** La skill `deploy-api` (§Data-writing management commands) pide que el inventario de escrituras de cada comando de datos se presente «before Ricardo approves it». Ricardo, P14 del 7 de diciembre: «Espera (FB: creo que no aporta mucho valor que me des el plan de deploy, no estoy seguro)», y para la sesión de deploy: «según yo ya no me tendría que preguntar nada». El lado global quedó como feedback en `~/.claude`; aquí, decidir si la skill sigue pidiendo su aprobación o basta con dejar el inventario y las cifras esperadas en la task del deploy.
- **Los doce patrones de código sin acuerdo de Ricardo** viven en [[task-219]], sección «Propuestos, sin acuerdo de Ricardo». No son HP: el 8 de diciembre se sacaron de esta ronda y esperan presentarse a Ricardo desde task-219.

## 5. Lo que verificó o contradijo el deploy del 8 de diciembre — hecha

Propuestas del cierre de esa sesión ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]). **Hecha el 8 de diciembre:** Ricardo aprobó las cinco que quedaban («P21. Sí») y se aplicaron ese día: en la skill `deploy-api`, el paso 1 pide limpio solo lo versionado (`--untracked-files=no`), `<target-ref>` es la rama que se despliega, la recarga va justo después de `migrate` y las semillas, antes de los comandos de datos sueltos, y el smoke trae la fila del log de accesos de nginx con los 5xx; en el `CLAUDE.md` raíz, el párrafo de los dos admins (el viejo y el nuevo, con cuentas distintas) y la orden de confirmar en cuál está Ricardo.

- **El árbol «limpio» del servidor solo lo es en lo versionado.** La skill `deploy-api` (paso 1 del runbook del servidor) pide `git status --short` con el árbol limpio. En el servidor salen sin versionar `api/_backups/`, `api/files/`, `api/migrate_s3_report.json`, `api/migrate_s3_upload.json` y `api/onigies`, y el coordinador usó `git status --short --untracked-files=no`. Propuesta: que la skill diga «limpio en lo versionado» y nombre esos cinco como esperados. <!-- nopath: rutas del servidor -->
- **La revisión de migraciones compara contra la rama que se despliega, no contra `main` antes del fast-forward.** La skill escribe `<deployed-ref>..<target-ref>`; el runbook de [[task-218]] (paso 2) lo concretó como `a0ea527..main`, y antes del fast-forward el `main` local solo llevaba commits de documentación, así que el diff habría salido limpio con 8 migraciones fuera. El coordinador corrió `a0ea527..dictaminacion-final`. Propuesta: que la skill diga que `<target-ref>` es la rama que se va a desplegar, o que la revisión va después del fast-forward local.
- **«El admin» es ambiguo para Ricardo.** La skill `deployment` ya dice que `onigies.unam.mx/admin` es el Django viejo, y el coordinador la tenía cargada; aun así le contestó sobre el admin nuevo cuando Ricardo hablaba del viejo («Ya está y ya estaba, no entendí por qué dices que no»), y solo su captura lo resolvió. Ricardo tiene cuenta en los dos sistemas, con datos distintos. Propuesta: una línea en el CLAUDE.md del proyecto o en la skill `deployment`: cuando Ricardo hable del admin o de su cuenta, preguntar o comprobar en cuál de los dos sistemas (`onigies.unam.mx/admin` el viejo, `apionigies.yeeko.org/admin` el nuevo) antes de afirmar nada.
- **Reiniciar en cuanto el esquema cambia.** En la skill `deploy-api` el reinicio va al final, después de los comandos de datos, y lo mismo el runbook de [[task-218]] (paso 13). El 8 de diciembre el código viejo sirvió unos dos minutos sobre el esquema migrado (12:11:17–12:13:28), y el log de accesos de nginx registra dos 500 a las 12:12:26: `GET /api/flow/statuses/ 500` y `GET /api/login/ 500`. Propuesta: reiniciar justo después de `migrate` y `seed_flow`, antes de los comandos de reparación y de foto.
- **Un chequeo de 5xx en el log de accesos dentro del smoke.** La fila «`tail ~/unam/logs/onigies_api/error.log` → no new tracebacks» no puede ver los 500 de Django. Es inferencia: el proyecto no define `LOGGING` y en producción `DEBUG=False`, así que los 500 de las peticiones no llegan al `error.log` de gunicorn. Propuesta: agregar al smoke posterior al deploy un grep de respuestas 5xx de onigies en el log de accesos de nginx, desde el `migrate` hasta el final del smoke. <!-- nopath: ruta del servidor -->
- ~~**Una frase de la skill `flow` que `674431c` dejó desactualizada**, en `.claude/skills/flow/references/comments.md` y en el comentario de `eventSide` de `nuxt/app/store/flow.js`~~ — corregidas el mismo 8 de diciembre en `e90d6c4`, con el recorte del catálogo; Ricardo, P18: «Basta corregir, sin auditor».

**2026-12-08, tras el primer cierre:** Ricardo pidió que estos ajustes se le ofrezcan en la misma sesión y no se estacionen aquí: «los ajustes al HP que se encuentren en la sesión deberían ser ofrecidos para corregir en la misma sesión, ya si los pido yo modificar después, pues hacer la tarea». Las cinco que quedan se le ofrecen en el mensaje final de esa sesión.

**Cierre (2026-12-08).** Todo lo de las secciones 1 a 5 quedó aplicado o decidido ese día, y el auditor de `flow` que pidió Ricardo corrió. Lo que el auditor dejó para su decisión no abre casillas aquí: está en [[2026-12-08-sesion-deploy-de-la-dictaminacion-final]], «Lo que espera a Ricardo».

## Criterios de aceptación

- [x] Lo que queda de las «confusiones»: Ricardo contestó, el 8 de diciembre, «Hablaba de tus confusiones, no las de las IES» —la lectura (b)— y anunció que estos cambios hacen necesario un nuevo auditor que vea a fondo `flow` y su documentación «para asegurarnos que todo está bien alineado y dice la verdad», «(aún no)». — el auditor de congruencia corrió sobre `flow` el 8 de diciembre en la noche, a pedido de Ricardo («P44. Todo, también el auditor que pedí, hoy mismo»). Verificó como ciertos todos los cambios al HP de ese día y corrigió cuatro frases falsas de la skill `flow` (detalle en [[2026-12-08-sesion-deploy-de-la-dictaminacion-final]], «El auditor de `flow`»). Sus hallazgos que son decisión de Ricardo (A, C1, C2, C4) no se estacionan aquí: viven en ese registro y se le presentan en el mensaje de cierre; C3 (el comentario de `nuxt/app/store/auth.js`) y C5 (los ids del grafo de `api/TESTING.md`, que §2 ya nombraba) se aplicaron tras el crítico
- [x] Ricardo decidió el comando `repair_sent_at.py` y la cita de `deploy-api` — borrado el 8 de diciembre; la skill `deploy-api` cita ahora `repair_preliminary_groups` como patrón re-ejecutable
- [x] Ricardo decidió los ids del grafo en comentarios de código — quitados el 8 de diciembre; 77 comentarios reescritos en 51 archivos; el grep de ids sobre el código da cero
- [x] La línea del «no rojo» está en `nuxt/CLAUDE.md` con su alcance, o Ricardo la descartó — agregada el 8 de diciembre por el coordinador, con el alcance de Ricardo
- [x] Ricardo decidió la casa única de la regla del gancho de completitud y del alcance de `is_admin` — la regla de completitud vive en `flow/references/permissions.md` (la skill `cp-questionnaire`, `cp.md` y el cuerpo de la skill `flow` apuntan a ella); el alcance de `is_admin`, en el cuerpo de la skill `flow`, con dos acciones que le faltaban (escribir los catálogos sin `permission = "editor"`, borrar una invitación); `admin-override.md` y `nuxt/CLAUDE.md` apuntan ahí
- [x] La skill `flow` nombra los comandos de reparación entre las puertas que escriben un estatus, o Ricardo lo descartó — quinta puerta agregada el 8 de diciembre, con `repair_preliminary_groups` como instancia
- [x] `nuxt/CLAUDE.md` nombra `ConfirmActionDialog.vue` — 8 de diciembre: Ricardo decidió dejar los dos diálogos como están («deja así ambos diálogos, como están. Solo la linea que dijiste») y la línea que dice cuál usar y cuándo ya está en «Shared building blocks»
- [x] El docstring de `Status.commits_content` dice «de cp y gen»
- [x] Ricardo decidió el punto 12 (catálogo de las pruebas del frontend) — 8 de diciembre: «Ciérralo». Se deja así: la prueba del API que falla cuando el catálogo queda atrás es el aviso
- ~~Ricardo decidió el punto 7 (línea de depuración del panel genérico)~~ — descartado: Ricardo aceptó «dejarlo así» el 8 de diciembre
- [x] Ricardo decidió si `deploy-api` sigue pidiendo su aprobación del inventario de escrituras — ya no: basta que el inventario y las cifras esperadas queden escritos en la tarea del deploy antes de correr el comando; aplicado en la skill el 8 de diciembre
- [x] Ricardo decidió las cinco propuestas que quedan del deploy del 8 de diciembre (árbol limpio del servidor, rama de la revisión de migraciones, los dos admins, reinicio tras `migrate`, 5xx en el log de accesos); la sexta, la frase desactualizada de `flow`, se corrigió en `e90d6c4` — aprobadas («P21. Sí») y aplicadas el 8 de diciembre en la skill `deploy-api` y el `CLAUDE.md` raíz
