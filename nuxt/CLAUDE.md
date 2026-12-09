# onigies nuxt

SPA for managing educational institution (IES) data. Two user flows:

- **Dashboard** (`/dashboard/[group]`): admin/staff managing collections and catalogs
- **Respuestas/IES** (`/respuestas/[period]`): institution-facing survey submission

## Commands

```bash
pnpm run dev              # HTTPS dev server on :3018
pnpm run dev:test         # HTTPS test server on :3019 (uses .env.test)
pnpm run test:unit        # Vitest unit tests (tests/unit/)
pnpm run test:e2e         # Run Playwright tests (mocked backend)
pnpm run test:e2e:ui      # Interactive UI mode — best for debug
pnpm run test:e2e:debug   # Step-through debug with inspector
pnpm run test:e2e:report  # Open last HTML report
```

Dev server requires `localhost-key.pem` and `localhost.pem` in `nuxt/`.

## Environment

```
NUXT_API_URL=https://...     # Django REST API base URL
NUXT_ADMIN_URL=https://...   # Django admin URL (sidebar link)
```

## Tests

Test levels, covered flows, fixtures and mock users: `TESTING.md`. E2E run against a mocked Django backend; load the `playwright-e2e` skill before writing or debugging one.

## Catalog-driven UI

The dashboard is schema-driven by `/catalogs/all/` (loaded via `middleware/dashboard.js` → `fetchCatalogs()` into `useMainStore`); writes route to `/{snake_name}/` or `/catalogs/{snake_name}/` by `is_category` (`composables/save_elements.js`).

- Files named `{Model}{Header|Sheet|Edit|EditSimple|Card}.vue` under `app/components/dashboard/{app_label}/{snake_name}/` are loaded by name convention (`app/composables/useDynamicComponent.js`, an `import.meta.glob`): **nothing imports them, and that is normal**.
- **Warning**: a grep with zero importers on those files does NOT mean dead code. Never rename, move, delete or refactor them without reading the `dashboard-collections` skill first, which holds the full detail (suffixes, fallbacks, props, emits, child lists, filters).

## Stores (`app/store/`)

- `index.js` (`useMainStore`) — central: `cats`, `schemas`, `all_nodes`, `current_collection_data`, all CRUD actions. **Contract:** every CRUD action returns `{data}` on success or `{errors}` on failure (helpers `ok`/`fail` in `utils/api.js`). Pass an optional `error_msg` as the **last** arg to auto-show the error snackbar; omit it to handle the error inline (e.g. `EditCommon`).
- `auth.js` (`useAuthStore`) — `user_onigies`, `is_logged`, token; role getters `is_staff`, `is_full_editor`, `is_reviewer` (the one that picks the audience), `is_admin` (only the admin-only actions, listed in the `flow` skill; never the audience)
- `ies.js` (`useIesStore`) — `ies_data`, `surveys`, `current_period`
- `dash.js` — dashboard ephemeral state

## Shared building blocks

- `composables/usePermissions.js` — `USER_PERMISSIONS` / `INVITATION_PERMISSIONS` constants; single source of truth.
- `composables/useApiError.js` — `notifyApiError(err, fallback?)` for DRF error → snackbar (used by `$api`-direct callers like `flow/` and by `fail`).
- `utils/log.js` — `devWarn`/`devLog`: dev-only logging (no-op in prod). Use instead of bare `console.*` for diagnostics.
- `composables/useDates.js` — `formatDate(dateStr)` (dayjs, locale `es`).
- `composables/useQuestionTypes.js` — `QuestionType` rows from `cats` indexed by `name` and by `model_question`; the source of block labels, never hardcode them.
- `utils/cp_capture.js` + `components/dashboard/answer/capture/` — the cp questionnaire (IES capture in `/respuestas`, reviewer mode via the `review` prop from `AxisValueEditSimple`; the reviewer's rulings autosave through `composables/useCpRulings.js`); see the `flow` and `cp-questionnaire` skills.
- `tests/unit/fixtures/flow_catalog.json` — the flow catalog the unit tests and e2e mocks read; generated, never edited by hand (`manage.py dump_flow_catalog` in `api/`).
- `dashStore.showSnackbar(message, action?)` — the optional action button: see the `snackbar` skill.
- Two confirm dialogs in `components/dashboard/common/dialog/`, kept apart on purpose: `DialogDelete.vue` for destructive deletes (subtitle, optional type-«eliminar» field, red confirm button with fixed text); `ConfirmActionDialog.vue` for any other confirmation (configurable labels and icon, optional or required comment, `comment-history` slot).

## Layouts

| Layout | Routes | Middleware |
|---|---|---|
| `dashboard.vue` | `/dashboard/**` | `dashboard.js` (auth + `fetchCatalogs` + `current_collection`) |
| `ies.vue` | `/respuestas/**` | `dashboard.js` (applied per-page; needs catalogs too) |
| `login.vue` | `/login`, `/register`, `/forgot-password`, `/recover-password` | — |
| `default.vue` | anything that declares no layout | — |

## Gotchas

- **Icons:** Material Symbols Outlined, NOT MDI. Use strings like `"search"`, `"close"`, `"add"` directly. Icon set `ms` registered in `plugins/vuetify.ts`.
- **Axios `$api`:** injected via `plugins/api.ts`, attaches `Authorization: Token <value>` from the `auth_onigies` cookie.
- **Session token** lives only in the `auth_onigies` cookie, never `localStorage`.
- **Vuetify theme:** `primary #2C2F6E` (indigo, institutional chrome), `accent #14A8A0` (turquoise — buttons and user actions MUST use accent, not primary). Source of truth: `app/plugins/vuetify.ts` and `design-system/`.
- **Cross-cutting visual conventions** live in `defaults`/`aliases` of `app/plugins/vuetify.ts`. Never replicate them by repeating props at each usage, nor by wrapping a single Vuetify element in a component just to fix its props.
- Generic CRUD primitives in `common/generic/` and dialogs in `common/dialog/`.
- **Reuse before building:** before implementing a control or layout (a Sí/No input, a header, a save button, an evidence block), search for the component that already solved it in gen, bp or the dashboard and adapt it; a fresh implementation repeats the mistakes those already fixed.
- **No red in status and score colors:** Rubén asked that no status nor calificación reads as punitive. It covers the colors of statuses and scores, not the interface in general (errors and destructive actions keep theirs).
- **No side stripes:** no `border-left`, `v-alert border="start|end"` nor colored bars as accents. Only exception: the type blocks of `ObservableEditSimple` (`.type-block.border-s-lg`).
