# Testing — nuxt

## Niveles montados

- **Unitario con Vitest** (`vitest.config.ts`, tests en `tests/unit/`): lógica pura sin Nuxt ni DOM. Hoy cubre `app/utils/sections.js` — `sectionOfTab`, `visibleSections`/`isSectionVisible` para IES real y de prueba, cp ya publicada para la IES real, y el fallback de un deep-link no visible a la primera sección publicada— y `saveThenTransition` de `app/utils/cp_capture.js`: si el guardado de un grupo cp ya lo dejó en el destino elegido, no sale el POST de transición (task-174). `flow_store.test.js` cubre los getters del store de flujo con Pinia real: `auth.is_admin`, `isAdminEvent`, `getAdminTargets`, `canEditComment`/`eventSide` (incluidas la ronda en curso leída de los `flow_events` de la raíz, el respaldo sin ellos y el motivo de un cambio administrativo, que solo corrige `is_admin`) `getAdminRootBlock` y `getRootNotInTurn` (la raíz en turno del otro rol en los dos sentidos —con el mensaje de la raíz o el texto de respaldo—, la raíz terminal y la raíz nula o desconocida, que no bloquea), y las gemelas de cuatro `entry_rules` (`nothing_ruled_in_axis` —bloquea mientras algún grupo del eje tenga un dictamen vigente (`ruling.in_force`, del servidor), nunca por el nombre del status, y deja devolver en cuanto la revisora aprueba el bloque—, `reopen_approved_group` leyendo el status del eje del store, `has_postponed_group` —pedir revisión preliminar exige un bloque «Pospuesta»— y `has_active_practice`, también en el reenvío). `flow_actions.test.js` cubre el kernel `useFlowActions` con los auto-imports de Vue como globales: el menú de la revisora pre-bloquea «Aprobar» con los faltantes de lo declarado (`completion.errors`, opción `blockedBy` con `groupTransitionBlockers` de `app/utils/cp_capture.js`) y abre el diálogo de bloqueo, y «Dictaminar» con lo que falta en los valores otorgados o sin dictamen distinto. Su helper `tests/unit/helpers/flow_store.js` (`setupFlowStore`) arma una Pinia nueva por test con el catálogo del seed y un stub de `~/store/index.js` (`helpers/main_store_stub.js`). El catálogo **nunca se escribe a mano**: `helpers/flow_catalog.js` carga `tests/unit/fixtures/flow_catalog.json`, que vuelca del seed `python manage.py dump_flow_catalog` (desde `api/`); un test del backend (`flow/tests/test_catalog_fixture.py`) falla si el fixture se queda atrás de `api/flow/seed.py`. `pinia` no es dependencia directa (llega por `@pinia/nuxt`): `vitest.config.ts` lo resuelve con un alias a la copia vecina de `@pinia/nuxt` en el almacén de pnpm.
- **End-to-end con Playwright**, contra el backend **mockeado** (`page.route`): la app corre de verdad, la API no. Ver el skill `playwright-e2e` para el flujo de trabajo MCP ↔ tests.

## Comandos

```bash
pnpm run test:unit           # unitarios (Vitest, solo tests/unit/)
pnpm run test:e2e            # suite completa
pnpm run test:e2e:ui         # modo interactivo
pnpm run test:e2e:debug      # paso a paso
pnpm run test:e2e:report     # abre el último reporte HTML
npx playwright test e2e/login.test.ts   # un solo spec
```

Playwright levanta el servidor solo (`pnpm run dev:test`, puerto 3019 sobre HTTPS con certificado local) y reutiliza el que ya esté corriendo.

## Flujos cubiertos

| Spec | Flujo |
|---|---|
| `login.test.ts` | login de staff a `/dashboard` y de IES a `/respuestas`, cookie de sesión, credenciales inválidas, validación de formato |
| `logout.test.ts` | el botón de salir limpia la cookie y redirige a `/login` |
| `protected-routes.test.ts` | `/dashboard` y `/respuestas` redirigen a `/login` sin sesión y se sostienen con ella |
| `register.test.ts` | alta con invitación válida, invitación ya usada, invitación inexistente, validación de contraseña |
| `forgot-password.test.ts` | solicitud de recuperación y error de servidor |
| `recover-password.test.ts` | token válido e inválido, contraseñas que no coinciden, reset exitoso con auto-login, token que expira entre validar y confirmar |
| `respuestas-tabs.test.ts` | chips del card ligados a su `?tab=`, navegación al tab correcto, deep-link que sobrevive a la recarga, y recarga con catálogos lentos que conserva el `?tab=` del eje |
| `gen-capture.test.ts` | «Información base»: tri-estado «Está presente» que gobierna los conteos y su total, poblaciones estructurales sin conteo, el «no» explícito que limpia y viaja como respuesta, el escalar capturado que viaja en la fila de su pregunta (`value_integer`), y el «No aplica» de los planes de estudio (que las instancias no ofrecen) |
| `gen-non-binary.test.ts` | la pregunta previa de la categoría no binaria: agrega o retira la columna en las dos tablas y la tercera opción del radio de la titular, y apagarla borra los conteos ya capturados |
| `cp-final-ruling.test.ts` | cuestionario principal: «Parcialmente» en la pregunta inicial sale como `init_answer: 'partial'` (IES en `/respuestas`), y la revisora, con el eje en dictaminación final, dictamina una pregunta de armonización e institucionalización desde la colección «Ejes del cuestionario» y el PATCH lleva solo `final_option`; con el eje en la fase y `revert_errors` en el payload, administración ve «Revertir dictaminación final» deshabilitado con el motivo |
| `cp-init-no-confirm.test.ts` | cuestionario principal, IES en `/respuestas`: pasar a «No» desde una respuesta dada pide confirmación con el texto aprobado; cancelar deja el radio en su valor previo y no manda nada; continuar manda `init_answer: 'no'`; desde «sin responder» el «No» se guarda sin preguntar |
| `bp-period-closed.test.ts` | buenas prácticas, IES en `/respuestas`: con el periodo de envío cerrado y el Sí/No sin contestar, sale «El periodo de envío ya cerró.» y no aparece ningún radio |
| `gen-validation-gate.test.ts` | la compuerta de completado: bloquea enumerando qué falta y marcando los campos, no estorba al guardar sin transicionar, y deja pasar la transición con el grupo completo |

## Fixtures y credenciales

No hay credenciales reales: todo es mock. Los datos viven en `e2e/mocks/auth.ts` y los interceptores en `e2e/mocks/handlers.ts`; `e2e/fixtures.ts` instala el catch-all en cada test y `e2e/helpers.ts` setea la cookie `auth_onigies` para arrancar ya autenticado.

Dos usuarios de referencia: `mockStaffUser` (sin institución, va a `/dashboard`) y `mockIesRespuestasUser` (institución `UP` con una encuesta 2025 completa). Ese último lleva `is_test: true` a propósito, porque los tests de `/respuestas` recorren las tres secciones y una IES real solo vería las publicadas (`app/utils/sections.js`).

Los del cuestionario principal, en `e2e/mocks/cp.ts`: `makeCpAxis()` arma un eje con un observable y su bloque A en el status que se pida, `mockCpReviewerUser` es una revisora sin `is_staff` y el catálogo de status es el mismo fixture de Vitest (`tests/unit/fixtures/flow_catalog.json`). Los datos de «Información base» viven aparte, en `e2e/mocks/gen.ts`: el catálogo Sector reducido a las filas que ejercitan cada bandera (`is_main`, `is_standard_extra`, `is_authority`, `is_ies_head`), los status del grupo `gen` con `role` y `content_editable`, y `makeGenSurvey()`, que arma el Survey con su `general_package` en borrador — la única combinación en la que los paneles son editables. `completeGenContent` es el contenido que ya satisface la compuerta. El andamiaje de interacción (abrir el tri-estado, el split-button de guardado, llegar a un campo numérico por su `aria-describedby`) está en `e2e/helpers.ts`.

## Propuestos para cp, no escritos

Los once flujos propuestos para la captura de la IES y la revisión (diez de la captura y la revisión, más la visibilidad del enlace de descarga del Word) viven en la task-166 del grafo documenter; se escriben cuando Ricardo acuerde la lista, sobre los mocks de `e2e/mocks/cp.ts`. `cp-final-ruling.test.ts` ya cubre la respuesta inicial «Parcialmente» y el dictamen de la revisora.

## Prueba manual contra el stack local

Los e2e son mockeados; para ejercitar la app contra Django de verdad (`:8018` + `:3018`) hay que usar la base local, hoy una restauración de producción. Qué existe en ella y qué no:

- **Staff**: `smoke-staff@test.local`, contraseña `SmokeStaff2026!` (id 87, `is_staff`). Existe en la base local de hoy; si se restaura otro dump de producción hay que crearla de nuevo.
- **IES de prueba con datos cp**: **FP** («Ferprueba», institución 76, `is_test=True`), persona usuaria `rickrebel+fp@gmail.com` (id 80), contraseña desconocida. Se entra con su token DRF: la cookie `auth_onigies` con el valor de `Token.objects.get(user_id=80).key`, o `Authorization: Token …` contra la API. Sus ejes del periodo 2025 son los AxisValue 293 a 296.
- **Revisora sin `is_staff`**: id 15 (`reviewer=True`, `is_staff=False`), como las 9 revisoras reales de producción; se entra por el mismo token DRF (`Token.objects.get(user_id=15).key`). Es la que ejercita la UI de doble audiencia (`authStore.is_reviewer`); el staff de arriba no la distingue.
- **No existen** en la base restaurada: `rickrebel+ciad@gmail.com` / `SmokeGen2026!` (la IES CIAD sí existe, pero no es de prueba y no tiene esa persona usuaria). Para probar «Información base» con una IES con contraseña conocida hay que crearla.

Ninguna de estas credenciales existe en algún servidor.
