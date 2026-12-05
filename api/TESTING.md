# Testing — api

## Niveles montados

Solo backend: `pytest` + `pytest-django` sobre `TestCase` / `APITestCase`. Toda clase toca base de datos porque lo que se prueba son reglas de flujo, permisos y serialización. Los e2e viven en `nuxt/` (ver `nuxt/TESTING.md`).

## Comandos

Intérprete del virtualenv (`venv/bin/python` en `api/`); configuración en `pytest.ini`.

Correo: fuera de producción (`DJANGO_DEBUG` encendido) ningún correo sale por SMTP; va a la consola del `runserver` (y a `mail.outbox` dentro de las pruebas). Para probar el envío mismo se enciende con `EMAIL_SEND_REAL=1` en el `.env` o en la línea del comando; producción lo trae encendido por omisión. Cuándo encenderlo: skill `send-mail`.

```bash
pytest                                        # suite completa
pytest flow/tests/test_notifications.py       # un archivo
pytest flow/tests/test_notifications.py::TurnNotificationTests   # una clase
pytest -q -k periodo                          # por nombre
```

Desde un worktree paralelo (otra copia del repo corriendo tests a la vez) hay que separar la base de pruebas, o las dos corridas se pisan `test_<base>`: `TOX_PARALLEL_ENV=<sufijo> pytest` hace que `pytest-django` le agregue el sufijo (`test_<base>_<sufijo>`). El worktree no trae el `.env` de la API: se enlaza el del checkout principal, parado en la carpeta de la API del worktree (`ln -s ~/dev/unam/onigies/api/.env .env`), y se usa el `venv/bin/pytest` del checkout principal; el enlace se borra al terminar.

Fuera de la suite, desde la raíz del monorepo: `api/venv/bin/pytest -c api/pytest.ini api/.claude/smoke_content_gate.py -q` — sonda de la compuerta del cuestionario (13 comprobaciones contra los endpoints reales: alta y baja abiertas, 403 cerradas, orden y fila puente automáticos, banderas, cierre de ida, 405 del catálogo de ajustes).

Dos sondas de la dictaminación final, desde `api/` (no entran a la suite: viven en `.claude/`):

- `venv/bin/pytest .claude/probe_migrations_dictamen.py -q -p no:cacheprovider` — baja `answer` a 0008 y `question` a 0012 en la base de pruebas, siembra filas con la forma vieja (booleano inicial, opciones enteras), vuelve a subir y comprueba lo que escribe cada paso de datos; también la vuelta atrás y la re-corrida.
- `venv/bin/pytest .claude/probe_history_dictamen.py -q -s -p no:cacheprovider` — imprime el historial de un grupo (`GET /group_response/<id>/history/`) para la revisora y para la IES, y corre `snapshot_answer_history` en simulación y dos veces con `--apply`.

Más sondas, contra la base local, desde `api/`:

- `venv/bin/python manage.py shell -c "exec(open('.claude/smoke_cp_capture.py').read())"` — recorre el contrato real con una IES y una revisora (compuerta cerrada por fecha y por generales, lectura del eje, «Sí», PATCH por tipo, transición con faltantes, «No» con revisión activa y vuelta a «Sí», la revisora solo lee) e imprime los JSON; corre en una transacción que se revierte.
- `venv/bin/python manage.py shell -c "exec(open('.claude/gen_reviewer_transitions.py').read())"` — una revisora sin `is_staff` (como las reales) transiciona grupos y paquetes de generales por HTTP: aprobar y solicitar ajustes con el paquete enviado (201), aprobar con el paquete en borrador (400); corre en una transacción que se revierte.
- `venv/bin/python manage.py shell -c "exec(open('.claude/gap_usage_task209.py').read())"` — solo lectura: cuenta las transiciones manuales de hijos hechas con la raíz en turno del otro rol, reconstruyendo el status de la raíz con sus eventos (task-209).
- `venv/bin/python .claude/measure_axis_queries.py [axis_value_id] [user_id] [-v]` — consultas y tiempo de `GET /axis_value/<id>/`; los ids por defecto (293, 80) son de la base local.

## Qué cubre cada clase

| Archivo · clase | Cubre |
|---|---|
| `flow/tests/test_ownership.py` · `TransitionOwnershipTests` | una IES ajena no transiciona objetos de otra institución |
| `flow/tests/test_ownership.py` · `EventOwnershipTests` | el mismo cerco sobre comentarios y timeline |
| `flow/tests/test_ownership.py` · `PackageActionOwnershipTests` | `discard` y listado no filtran paquetes ajenos |
| `flow/tests/test_status_wiring.py` · `InitialStatusWiringTests` | status default al crear; `assign_auto_status` promueve en la primera captura y no revierte |
| `flow/tests/test_status_wiring.py` · `SentAtPersistenceTests` | regresión: el reenvío no pisa `sent_at` |
| `flow/tests/test_period_lock.py` · `TestInstitutionPeriodLockTests` | periodo cerrado (bp, gen y el envío del eje de cp): bloquea a la IES real, exime a la `is_test`, deja dictaminar a la revisora |
| `flow/tests/test_notifications.py` · `TurnNotificationTests` | correo a la IES cuando el turno vuelve a ella o llega a status final; nunca a revisoras ni por hijos |
| `flow/tests/test_attachments.py` · `AttachmentTests` | tope de 30 MB, borrado del archivo físico, y la descarga vía endpoint (permisos, `is_public`, 404 anti-enumeración, `?redirect=false`) |
| `flow/tests/test_comments.py` · `CommentEditTests` | edición y borrado de comentarios del timeline: cualquiera del mismo lado mientras la raíz esté en su turno; borrar un comentario puro quita la fila, el de una transición solo vacía el texto |
| `flow/tests/test_comments.py` · `CommentRoundTests` | editar y borrar solo en la ronda en curso: en la segunda vuelta la revisión ya no toca su comentario de la primera (403) y sí el nuevo; lo mismo para la IES; un movimiento dentro del mismo lado no abre ronda |
| `flow/tests/test_comments.py` · `CommentRootTurnTests` | regresión: el alta de comentarios sigue el turno de la raíz, no el rol del status propio |
| `flow/tests/test_admin_override.py` · `AdminOverrideTests` | válvula de admin: solo `is_admin`, nunca sobre la raíz ni con la raíz del lado de la IES, solo destinos de la revisión, rechaza un destino legal (400, va por el menú), comentario obligatorio; el motivo no se borra (403) y solo `is_admin` lo corrige; `transitions/` sigue rechazando lo que sale del grafo; el comentario de una transición dentro del grafo no es cambio administrativo |
| `flow/tests/test_admin_override.py` · `AdminTargetCatalogTests` | `admin_target_names` derivado del grafo y viajando como `admin_targets` en cada fila del catálogo |
| `flow/tests/test_admin_override.py` · `AdminOverrideChildrenRuleTests` | la válvula salta `next_statuses` pero no la regla de hijos |
| `answer/tests.py` · `ProvisioningTests` | `Institution.save` aprovisiona ObservableResponse y GroupResponse (idempotente, backfill); `approve_groups_without_capture` lleva a `cp_approved` los grupos sin captura en `cp_pre_start`/`cp_filling`, no toca `cp_not_present` ni los grupos con captura |
| `answer/tests.py` · `InitValueTests` | pregunta inicial: el «No» lleva el árbol a `cp_not_present`, la vuelta a «Sí» reabre, bloqueos con bloques ya pasados por la revisión (bandera `review_started`), eje fuera de turno y revisora |
| `answer/tests.py` · `ObservableFlowRulesTests` | ganchos del observable y del grupo: pregunta inicial sin responder, `cp_not_present` como hijo válido, pospuesta con grupos resueltos, el turno del eje en los dos sentidos (la revisión espera a que la IES envíe el eje; la IES no mueve un grupo devuelto mientras el eje está en revisión, ni por POST), el grupo sin captura aprobado no frena `cp_completed` y rechaza el reajuste voluntario |
| `answer/tests.py` · `GroupValidationTests` | reglas de completitud por tipo (A, B, alcance, planes, especial) |
| `answer/tests.py` · `CaptureGateTests` | compuerta de respuesta (fecha + generales validadas), solo cierra a la IES |
| `answer/tests.py` · `CaptureApiTests` | endpoints `/axis_value/`, `/observable_response/`, `/group_response/`: cerco por institución, revisora solo lee, upsert y promoción, `completion` embebido; el alcance no ofrece los sectores que la IES declaró ausentes en generales (`is_present=False`) y los «No aplica» de autoridades (`no_apply`), sí los nulos |
| `answer/tests.py` · `InstrumentProtectionTests` | regresión: `confirm-delete` de una pregunta con respuestas da 409 (manejador global de `ProtectedError`/`RestrictedError` en `api/exception_handler.py`) y la respuesta sobrevive |
| `answer/test_final_ruling.py` · `StatusCatalogTests` | «En dictaminación final» y «Resuelto por dictamen»: rol, banderas, aristas (ninguna entra a la fase), reglas de hijos (`cp_ruled` solo vale en la regla del propio `cp_ruled`); todo nombre de `entry_rules` del seed tiene implementación en `flow.entry_rules.RULES`; la revisión preliminar sin «parcial», «avance» ni «parte» |
| `answer/test_final_ruling.py` · `StartFinalRulingTests` | «Iniciar dictaminación final»: desde cualquier status del eje, mueve solo lo no resuelto con un evento por objeto, el motivo en el evento del eje (`kind='domain'`), que se corrige y no se borra (403) aun con la fase iniciada desde el lado de la IES, rechazos (IES 403, sin motivo, ya en la fase) y el correo a la IES con el motivo |
| `answer/test_final_ruling.py` · `RevertFinalRulingTests` | la reversión: solo administración y solo con el eje en la fase; cada objeto movido vuelve a su status anterior (también lo resuelto dentro de la fase), el dictamen se conserva —la IES no lo ve, ni en el grupo ni en el historial, porque el grupo nunca se resolvió por dictamen; la revisión sí— y la IES recibe el correo |
| `answer/test_final_ruling.py` · `RulingHooksTests` | «Dictaminar» exige un dictamen distinto (el igual a lo declarado se normaliza; el explícito sobre una pregunta sin respuesta cuenta); observable y eje, un hijo resuelto por dictamen; «Aprobar» borra los dictámenes desde la fase y desde el reajuste; comentario de «Resuelto por dictamen» obligatorio, corregible y no borrable |
| `answer/test_final_ruling.py` · `RulingWritesTests` | la revisora escribe el dictamen solo en la fase (fuera, 403 `not_editable`) y su escritura de lo declarado se descarta; la IES no lo escribe ni lo ve durante la fase; el dictamen se borra cuando la IES cambia lo declarado; valor otorgado por tipo (A con «Parcialmente», B, planes, especial, sectorial con y sin planeación general); topes sobre los valores finales; una fila por grupo y pregunta |
| `answer/test_final_ruling.py` · `PartialAndInitAnswerTests` | la escala Sí / Parcialmente / No en ese orden; el catálogo de opciones solo corrige el texto (valor de solo lectura, sin alta ni baja); «Parcialmente» en la pregunta inicial sigue la rama del «Sí»; el PATCH acepta `init_answer` y el `value` booleano de antes |
| `answer/test_final_ruling.py` · `StuckAxisRegressionTests` | regresiones de task-209: sin reajuste a media ronda (la IES retoma directo el grupo aprobado con el eje en ajustes), reajuste solo sobre un grupo y con el eje cerrado, y `cp_partial_approved` ya no frena la devolución del eje |
| `answer/test_flow_dead_ends.py` · `AuditDeadEndTests` | regresiones de los cuatro callejones de la auditoría del seed (2026-12-04): el reajuste se devuelve de abajo hacia arriba y la ronda cierra (el eje no baja primero); un bloque ajustado y otro pospuesto no atoran al observable (el pospuesto es editable); con algo resuelto por dictamen no se devuelve nada a la IES y se mantiene el cierre; «Sin la medida» no cambia con el eje cerrado |
| `answer/test_flow_dead_ends.py` · `AuditRun2Tests` | regresiones de la segunda corrida de la auditoría (2026-12-05, reproducciones de `.claude/seed-audit/test_repro2.py`): la revisión preliminar es solo del observable y editar un bloque la cancela; con el eje enviado la revisión aprueba lo entregado con lo pospuesto pendiente; el dictamen que deja una reversión ya no impide devolver a la IES (envío nuevo y reajuste); el «No» se niega con el observable ya revisado, y con la revisión preliminar pedida se niega con su propio mensaje y pasa en cuanto editar un bloque cancela la solicitud (tercera corrida); un grupo que llegó a «Resuelto por dictamen» sigue mostrando su dictamen a la IES en un reajuste |
| `answer/test_flow_dead_ends.py` · `SaveStatusTests` | lo que el guardado de la IES hace con el status (`Status.on_save`): la respuesta inicial cambia solo con el eje abierto; el primer guardado en «Requiere ajustes» pasa bloque, observable y eje a «En ajustes»; un bloque completado que se modifica vuelve a «En llenado» con su observable, sin mover al eje |
| `flow/tests/test_catalog_fixture.py` · `CatalogFixtureTests` | el fixture de Vitest (`nuxt/tests/unit/fixtures/flow_catalog.json`) es idéntico al volcado del seed y tiene la forma de `GET /flow/statuses/`; si falla, `python manage.py dump_flow_catalog` |
| `answer/test_final_ruling.py` · `HistoryTests` | el historial (django-reversion) no fabrica versiones cuando cambia el orden de los sectores |
| `survey/tests.py` · `GeneralValidationTests` | reglas de completitud de las generales: qué cuenta como respuesta y cuándo exime «No aplica» |
| `survey/tests.py` · `GeneralReviewTurnTests` | el turno del paquete en los dos sentidos: la revisión no transiciona un grupo `gen_completed` con el paquete en `gen_draft` (sí con `gen_sent`), y la IES no lleva a `gen_adjusted` un grupo devuelto con el paquete en `gen_sent` (sí con `gen_need_changes`) |
| `example/tests.py` · `PracticeReviewTurnTests` | lo mismo en bp: la revisión con la práctica `bp_completed` y el paquete en `bp_draft` contra `bp_sent`; la IES con la práctica `bp_need_changes` y el paquete en `bp_sent` (400 en el POST) contra `bp_need_changes` |
| `example/tests.py` · `CriterionCommentsLockTests` | la nota privada por criterio (`FeatureGoodPractice.comments`): la revisión la cambia solo con el paquete en su turno, un valor sin cambios pasa fuera de turno, y el `''` que reenvía la IES se descarta sin perder su guardado |
| `example/tests.py` · `GradingTurnLockTests` | la calificación (`final_option` del criterio, `final_value` de la práctica) sigue el turno de la revisión: fuera de turno 403 sin cambios; reenviar el mismo valor, 200 |
| `example/tests.py` · `GoodPracticeFenceTests` | cerco de `/good_practice/`: sin sesión 401, otra IES no lee ni borra (404, la fila sigue), no crea ni mueve prácticas al paquete ajeno (403); la dueña edita, crea y borra; la revisora lista las de todas |
| `example/tests.py` · `CriterionFieldsTests` | `/feature_good_practice/`: la IES no califica (`final_option` se descarta), el criterio no cambia de práctica; el alta suelta solo para la IES dueña (otra IES y la revisora, 403) |
| `example/tests.py` · `PracticeContentTurnTests` | el contenido de bp sigue el turno en el servidor: la IES no edita criterio ni práctica ni la borra con el envío en `bp_sent` (403, sin cambios), sí en `bp_draft`; su `final_value` se descarta; la revisión califica con el envío enviado y su escritura de contenido se descarta |
| `example/tests.py` · `EntryRulesServerTests` | el motor exige en el POST las `entry_rules` del destino: `practice_complete` (faltantes por campo) y `features_rated` (ignora el criterio «otro») y `has_active_practice` (un paquete sin práctica viva no se envía ni se reenvía); 400 sin cambio de status, también cuando el destino es de otro nivel («no aplica») |
| `example/tests.py` · `AdminBpExemptionTests` | el admin (`is_admin`) queda fuera de las tres reglas de bp de la revisión: con el envío ya enviado crea y borra prácticas y criterios, y su contenido no se descarta ni topa con el candado de turno |
| `survey/tests.py` · `GeneralContentTurnLockTests` | el PATCH del Survey sigue el turno del paquete de generales: con el envío en revisión, 403 `not_editable` sin cambios ni status movido; un grupo aprobado no se modifica con el paquete devuelto; la IES escribe en su turno; la administración no pasa por el candado |
| `survey/tests.py` · `GeneralQuestionResponseSyncTests` | upsert de `question_responses` anidado: columna por `q_type`, normalización del `''`, sin duplicar |
| `survey/tests.py` · `NoCentralizedPreloadTests` | el `is_centralized` del catálogo de instituciones nunca se escribe en la respuesta de la IES |
| `indicator/test_add_tsu_sector.py` · `AddTsuSectorTests` | `add_tsu_sector` idempotente: la segunda corrida no duplica sector, presencia, pregunta ni respuesta; no pisa lo que la IES ya capturó y pasa a «No» la presencia nula |
| `question/tests.py` · `SeedTextOwnershipTests` | de los textos manda el dashboard; `--overwrite-texts` los repone, salvo `Axis.name` |
| `question/tests.py` · `TypeWeightSyncTests` | el re-seed repone la fila puente borrada, no pisa un `weight` capturado, y deja los conteos 2026 (41/41/35/1/1/1) |
| `question/tests.py` · `FinalWeightTests` | ponderación efectiva: la propia; la del tipo solo cuando el observable tiene exactamente el trío estándar (A + orgánica + sectorial); `None` sin fila puente |
| `ies/tests.py` · `LoginPayloadInstitutionTests` | `is_test` viaja en el payload de `/login/` |
| `ies/tests.py` · `InvitationEmailUniquenessTests` | alta de invitación: un correo ya registrado o con invitación sin usar da 400 en `email`; uno cuya invitación ya se usó, 201 |
| `ies/test_recovery.py` · `PasswordRecoveryTokenModelTest` | token de recuperación: expiración automática, validez (nuevo, expirado, usado), `mark_used` |
| `ies/test_recovery.py` · `PasswordRecoveryRequestViewTest` | solicitud: siempre 200 sin revelar si el correo existe, usuarias inactivas ignoradas, correo sin distinguir mayúsculas, la nueva solicitud invalida los tokens previos, 400 sin `email` |
| `ies/test_recovery.py` · `PasswordRecoveryValidateViewTest` | validación del token: 200 con datos de la persona, 400 expirado o usado, 404 inexistente; validar no consume el token |
| `ies/test_recovery.py` · `PasswordRecoveryConfirmViewTest` | confirmación: cambia la contraseña, marca el token usado y devuelve la respuesta de login (auto-login); contraseñas distintas o cortas, token expirado, usado o reusado |
| `email_send/tests.py` | perfiles y plantillas, `send_template_email` / `send_simple_email`, `EmailRecord`; `RealSendSwitchTest`: con `EMAIL_SEND_REAL` apagado nada toca SMTP y el correo queda en `mail.outbox`, encendido la conexión es la SMTP del perfil |

## Fixtures y credenciales

No hay credenciales compartidas: cada clase construye sus datos en `setUpTestData`.

- `FlowSecurityTestCase` (`flow/tests/base.py`) — base reutilizable: catálogo de status, periodo abierto, dos instituciones con paquetes y usuarios.
- `CpCatalogTestCase` (`answer/tests.py`) — catálogo cp mínimo a mano (un eje, tres observables), periodo con `cp_open_at` pasado, dos IES con generales en `gen_finished` y una revisora; helper `force()` fija un status sin pasar por el motor.
- `FinalRulingTestCase` (`answer/test_final_ruling.py`) — sobre `CpCatalogTestCase`: los tres observables con «Sí», una cuenta de administración, la opción «Parcialmente» (la siembra la migración `question` 0013, no el fixture) y los helpers `start()`, `rule()` y `phase_group_b()`.
- `GeneralQuestionTestCase` (`survey/tests.py`) — catálogo mínimo a mano en vez de `load_questionnaire`. Los grupos y preguntas se crean **antes** que la institución: `Institution.save` aprovisiona los `GeneralGroupResponse` sobre lo que exista en ese momento.
- `seed_questionnaire()` (`question/tests.py`) — `InitQuestionTypes()` + `load_sectors` + `load_questionnaire` completo; el contrato del re-seed solo se ve con el cuestionario entero. Su helper `run_seed()` pasa `--force`: desde el candado de siembra, `load_questionnaire` aborta si `QuestionnaireSettings.seeded_at` ya tiene fecha.
- `TestInstitutionPeriodLockTests` no hereda de `FlowSecurityTestCase` a propósito: necesita el periodo ya cerrado antes de crear las instituciones.
